// Local development ingress. Fixed destinations; no credentials and no arbitrary proxying.
const http = require('node:http');
for (const [port,hostname,targetPort] of [[8000,'backend',8000],[5173,'frontend',5173],[8025,'mailpit',8025]]) {
 const server=http.createServer((req,res)=>{
  let url;try{url=new URL(req.url,'http://local')}catch{res.writeHead(400);res.end('Bad request');req.resume();return;}
  const upstream=http.request({hostname,port:targetPort,path:url.pathname+url.search,method:req.method,headers:req.headers},response=>{
   res.writeHead(response.statusCode,response.headers);response.pipe(res);
  });
  upstream.setTimeout(30000,()=>upstream.destroy());
  upstream.on('error',()=>{if(!res.headersSent)res.writeHead(502);res.end('Local service unavailable');});
  req.on('aborted',()=>upstream.destroy());req.pipe(upstream);
 });
 server.on('upgrade',(req,socket,head)=>{
  const upstream=http.request({hostname,port:targetPort,path:req.url,method:req.method,headers:req.headers});
  upstream.on('upgrade',(response,remote,remoteHead)=>{
   socket.write('HTTP/1.1 101 Switching Protocols\r\n'+Object.entries(response.headers).map(([k,v])=>k+': '+v).join('\r\n')+'\r\n\r\n');
   if(head.length)remote.write(head);if(remoteHead.length)socket.write(remoteHead);
   remote.on('error',()=>socket.destroy());socket.on('error',()=>remote.destroy());socket.pipe(remote).pipe(socket);
  });
  upstream.on('error',()=>socket.destroy());upstream.end();
 });
 server.listen(port,'0.0.0.0');
}
