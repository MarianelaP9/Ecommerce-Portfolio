const fs=require('node:fs'),path=require('node:path'),{spawnSync}=require('node:child_process');
const root=path.resolve(__dirname,'..'), results=[];
for(const file of fs.readdirSync(path.join(root,'tests')).filter(n=>n.endsWith('.cjs')).sort()){
 const source=fs.readFileSync(path.join(root,'tests',file),'utf8');
 // HTTP/browser and historical-baseline programs have distinct infrastructure requirements.
 if(['source-loader.cjs','feedback-http.cjs','store-identity-baseline.cjs'].includes(file)||/playwright|puppeteer|createServer\(|spawnSync\(|spawn\(/.test(source))continue;
 const result=spawnSync(process.execPath,['tests/'+file],{cwd:root,encoding:'utf8',timeout:120000,maxBuffer:8e6});
 results.push({file,exit:result.status,error:result.error?.message});
 console.log((result.status===0?'PASS ':'FAIL ')+file);
 if(result.status!==0)process.stderr.write((result.stdout||'')+(result.stderr||''));
}
fs.mkdirSync(path.join(root,'test-results'),{recursive:true});
fs.writeFileSync(path.join(root,'test-results/unit-suites.json'),JSON.stringify(results,null,2));
console.log(`${results.filter(x=>x.exit===0).length}/${results.length} suites passed`);
process.exitCode=results.some(x=>x.exit!==0)?1:0;
