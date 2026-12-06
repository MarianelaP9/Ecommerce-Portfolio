// Same synthetic handler as Postman; isolated Docker/CI runner, no external provider.
const http=require('node:http');
const state=new Map();
global.pm={state:{get:async key=>state.get(key),set:async(key,value)=>state.set(key,value)}};
const create=http.createServer.bind(http);
http.createServer=handler=>create((req,res)=>{
  if(req.url==='/health'){res.writeHead(200);res.end('ok');return;}
  req.url=req.url.replace(/^\/transbank(?=\/)/,'');
  console.log(JSON.stringify({event:'request',method:req.method,route:req.url.replace(/\/[^/]+$/,'/:id')}));
  return handler(req,res);
});
require('./default.js');
