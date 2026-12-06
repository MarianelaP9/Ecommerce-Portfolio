const assert=require('node:assert/strict');
const {test}=require('node:test');
const {load}=require('./source-loader.cjs');
function client(reply){const calls=[];return{calls,...load('src/shared/services/apiRequest.ts',{}, {Headers,fetch:async(url,init)=>{calls.push({url,init});return reply(url,init)}})}}
const json=(body,status=200)=>new Response(JSON.stringify(body),{status,headers:{'Content-Type':'application/json'}});
test('cookie-only write bootstraps a masked token from the same API origin and forwards it in a header',async()=>{
 const c=client(url=>url.endsWith('/csrf/')?json({exito:true,data:{csrfToken:'masked-test-only'}}):json({exito:true,data:{saved:true}}));
 await c.cookieRequest('https://api.example.test/write/',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
 assert.equal(c.calls.length,2);assert.equal(c.calls[0].url,'https://api.example.test/api/auth/csrf/');assert.equal(c.calls[0].init.cache,'no-store');
 assert.equal(c.calls[0].init.credentials,'include');assert.equal(c.calls[1].init.credentials,'include');assert.equal(c.calls[1].init.headers.get('X-CSRFToken'),'masked-test-only');assert.equal(c.calls[1].init.body,'{}');
});
test('safe reads need no bootstrap and failed bootstrap never sends the write',async()=>{
 const read=client(()=>json({exito:true,data:{}}));await read.cookieRequest('https://api.example.test/read/');assert.equal(read.calls.length,1);
 const failure=client(()=>json({exito:false},403));await assert.rejects(failure.cookieRequest('https://api.example.test/write/',{method:'DELETE'}));assert.equal(failure.calls.length,1);
});
test('write headers and cancellation signal survive the CSRF bootstrap',async()=>{
 const controller=new AbortController();const c=client(url=>url.endsWith('/csrf/')?json({exito:true,data:{csrfToken:'masked-test-only'}}):json({exito:true,data:{}}));
 await c.cookieRequest('https://api.example.test/write/',{method:'PATCH',headers:new Headers({'X-Client':'fixture'}),signal:controller.signal});
 assert.equal(c.calls[0].init.signal,controller.signal);assert.equal(c.calls[1].init.signal,controller.signal);assert.equal(c.calls[1].init.headers.get('X-Client'),'fixture');
});
