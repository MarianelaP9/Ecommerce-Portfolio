const fs=require('node:fs'),path=require('node:path');
const {chromium}=require('playwright');
const root=path.resolve(__dirname,'../..');
const env=Object.fromEntries(fs.readFileSync(path.join(root,'.env'),'utf8').split(/\r?\n/).filter(line=>/^[A-Z_]+=/.test(line)).map(line=>{const i=line.indexOf('=');return[line.slice(0,i),line.slice(i+1)];}));
const apiport=env.BACKEND_PORT,port=env.FRONTEND_PORT,password=env.DEMO_ADMIN_PASSWORD;
if(!password)throw Error('Generate local .env and run seed_demo first.');
const out=path.join(root,'docs/capturas');fs.mkdirSync(out,{recursive:true});fs.mkdirSync(path.join(root,'frontend/test-results'),{recursive:true});
(async()=>{
 let browser;const results=[];
 try{
  browser=await chromium.launch({headless:true,...(process.env.BROWSER_CHANNEL ? {channel:process.env.BROWSER_CHANNEL} : {})});
  for(const [width,height]of (process.env.BROWSER_ADMIN_ONLY==='1'?[]:[[390,844],[1440,1000]])){
   const context=await browser.newContext({viewport:{width,height}});
   const login=await context.request.post(`http://127.0.0.1:${apiport}/api/auth/login/`,{data:{username:'demo-owner',password}});
   if(!login.ok())throw Error('Local browser owner authentication failed');
   await context.route('**/*',route=>{let u;try{u=new URL(route.request().url())}catch{return route.abort()};if(['localhost','127.0.0.1'].includes(u.hostname)||u.protocol==='data:')return route.continue();return route.abort();});
   const csrf=await context.request.get(`http://127.0.0.1:${apiport}/api/auth/csrf/`);
   const csrfToken=(await csrf.json()).data.csrfToken;
      const page=await context.newPage();let errors=[];page.on('pageerror',e=>errors.push(e.message));
   for(const template of [1,2,3,4]){
    const name=['editorial','minimal','visual','catalog'][template-1];
    const selection=await context.request.put(`http://127.0.0.1:${apiport}/api/visual-config/plantilla-seleccionada/`,{headers:{'X-CSRFToken':csrfToken},data:{plantilla_seleccionada:name}});
    if(!selection.ok())throw Error('Template selection failed with status '+selection.status());
    await page.goto(`http://localhost:${port}/plantilla/${template}`,{waitUntil:'domcontentloaded',timeout:60000});
    await page.getByRole('heading',{name:'Estudio Nube · DEMO',exact:true}).first().waitFor({timeout:60000});
    const necessary=page.getByRole('button',{name:'Solo necesarias',exact:true});
    if(await necessary.count())await necessary.first().click();
    // Full-page evidence must load the images normally deferred until scrolling.
    await page.evaluate(async()=>{for(const img of document.images)img.loading='eager';await Promise.all([...document.images].map(img=>img.decode().catch(()=>{})));});
    if(await page.locator('[data-institutional-branding]').count())throw Error('Unexpected fixed platform branding');
    const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);
    if(overflow)throw Error(`Horizontal overflow: template ${template}, width ${width}`);
    if(errors.length)throw Error('Browser JavaScript errors: '+errors.join('; '));
    const loadedImages=await page.locator('img').evaluateAll(images=>images.filter(i=>i.complete&&i.naturalWidth>0).length);
    const brokenImages=await page.locator('img').evaluateAll(images=>images.filter(i=>i.getBoundingClientRect().width>0&&i.getBoundingClientRect().height>0&&i.getAttribute('src')&&(!i.complete||i.naturalWidth===0)).length);
    if(brokenImages){const details=await page.locator('img').evaluateAll(images=>images.filter(i=>i.getBoundingClientRect().width>0&&i.getBoundingClientRect().height>0&&i.getAttribute('src')&&(!i.complete||i.naturalWidth===0)).map(i=>({src:i.getAttribute('src').slice(0,140),alt:i.alt})));throw Error(`Visible broken images: ${brokenImages}, template ${template}: ${JSON.stringify(details)}`);}
    const active=await page.locator('[data-storefront-visual]').first().getAttribute('class');
    if(!active.includes('template-'+name))throw Error(`Template mismatch: expected ${name}, observed ${active}`);
    await page.screenshot({path:path.join(out,`plantilla-${template}-${width}.png`),fullPage:true});
    results.push({template,active,width,overflow,loadedImages,brokenImages,errors:[...errors],backend:'real isolated PostgreSQL + MongoDB; no external providers'});
   }
   await context.request.put(`http://127.0.0.1:${apiport}/api/visual-config/plantilla-seleccionada/`,{headers:{'X-CSRFToken':csrfToken},data:{plantilla_seleccionada:'editorial'}});
   await context.close();
  }
  const admin=await browser.newContext({viewport:{width:1440,height:1000}});
  const response=await admin.request.post(`http://127.0.0.1:${apiport}/api/auth/login/`,{data:{username:'demo-owner',password}});
  if(!response.ok())throw Error('Admin browser login failed');
  const credentials=await response.json();
  const exampleCatalog=await (await admin.request.get(`http://127.0.0.1:${apiport}/api/catalog/productos/`)).json();
  const exampleProduct=exampleCatalog.data[0].nombre;
  await admin.addInitScript(({token})=>{localStorage.setItem('token',token);localStorage.setItem('session_is_admin','true');for(const k of ['entrepreneur_session_started_at','session_last_activity_at'])localStorage.setItem(k,new Date().toISOString());},{token:credentials.data.token});
  await admin.route('**/*',route=>{const u=new URL(route.request().url());return ['localhost','127.0.0.1'].includes(u.hostname)||u.protocol==='data:'?route.continue():route.abort();});
  const adminPage=await admin.newPage(),adminErrors=[],apiErrors=[];
  adminPage.on('pageerror',e=>adminErrors.push(e.message));adminPage.on('response',r=>{if(r.url().includes('/api/')&&r.status()>=400)apiErrors.push({path:new URL(r.url()).pathname,status:r.status()});});
  for(const [name,route]of [['dashboard','/emprendedor'],['productos','/emprendedor/productos'],['pedidos','/emprendedor/pedidos']]){
    await adminPage.goto(`http://localhost:${port}${route}`,{waitUntil:'domcontentloaded',timeout:60000});
    if(name==='dashboard')await adminPage.getByRole('link',{name:'Ventas Totales: ver pedidos del período seleccionado'}).waitFor({timeout:60000});
    if(name==='productos')await adminPage.getByRole('row').filter({hasText:exampleProduct}).first().waitFor({timeout:60000});
    if(name==='pedidos')await adminPage.getByRole('button',{name:/^Ver pedido /}).first().waitFor({timeout:60000});
    if(adminErrors.length||apiErrors.length)throw Error('Admin browser errors: '+JSON.stringify({adminErrors,apiErrors}));
    await adminPage.screenshot({path:path.join(out,`administracion-${name}-1440.png`),fullPage:true});
    results.push({admin:name,width:1440,errors:[],apiErrors:[]});
  }
  await admin.close();
 }catch(e){results.push({error:e.message});process.exitCode=1;}
 finally{if(browser)await browser.close();fs.writeFileSync(path.join(root,'frontend/test-results',process.env.BROWSER_ADMIN_ONLY==='1'?'distribution-admin-browser.json':'distribution-browser.json'),JSON.stringify(results,null,2));console.log(JSON.stringify(results));}
})();
