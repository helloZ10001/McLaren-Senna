'use strict';
const {createServer}=require('node:http'),fs=require('node:fs'),path=require('node:path');
function serve(variant){
 const preview=variant==='preview';
 const dest=path.resolve(process.env.SENNA_DEST||path.join(__dirname,'../../output/senna'));
 const root=preview?path.join(dest,'preview'):dest;
 const registry=JSON.parse(fs.readFileSync(path.join(root,'release.json'),'utf8'));
 if(registry.release===preview)throw Error('Release/preview mismatch');
 const list=new Map(registry.files.map(f=>[registry.prefix+f.file,f]));
 const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.vtt':'text/vtt; charset=utf-8','.bin':'application/octet-stream','.webp':'image/webp','.jpg':'image/jpeg','.svg':'image/svg+xml','.mp4':'video/mp4'};
 const csp="default-src 'self'; script-src 'self'; object-src 'none'; style-src 'self' 'unsafe-inline'; media-src 'self' blob:; img-src 'self' blob: data:; frame-ancestors 'none'; connect-src 'self'; base-uri 'self'";
 return createServer((req,res)=>{
   let u=new URL(req.url,'http://127.0.0.1/').pathname;
   if(u==='/'||u==='/cinema/senna'||u==='/cinema/senna/studio'){
     res.writeHead(302,{'Location':u==='/'?registry.prefix:u+'/'});res.end();return;
   }
   if(u.endsWith('/'))u+='index.html';
   let entry=list.get(u);
   if(!entry||!['GET','HEAD'].includes(req.method)){res.writeHead(404);res.end();return}
   const file=path.join(root,'site',entry.file),length=entry.bytes;
   const heads={'Content-Security-Policy':csp,'X-Content-Type-Options':'nosniff','Content-Type':mime[path.extname(file)],'Accept-Ranges':'bytes','Cache-Control':u.endsWith('html')?'no-store':'public, max-age=3600'};
   let status=200,start=0,end=length-1;
   if(req.headers.range){
     const m=req.headers.range.match(/^bytes=(\d*)-(\d*)$/);
     if(m){
       status=206;
       if(!m[1])start=Math.max(0,length-Number(m[2]));
       else {start=Number(m[1]);if(m[2])end=Math.min(Number(m[2]),end)}
       if(start>end){res.writeHead(416,{'Content-Range':'bytes */'+length});res.end();return}
       heads['Content-Range']='bytes '+start+'-'+end+'/'+length;
     }
   }
   heads['Content-Length']=end-start+1;res.writeHead(status,heads);
   if(req.method==='HEAD'){res.end();return}
   const stream=fs.createReadStream(file,{start,end});res.on('close',()=>stream.destroy());stream.on('error',e=>res.destroy(e));stream.pipe(res);
 });
}
module.exports={serve};
if(require.main===module){
 const app=serve(process.argv.includes('--preview')?'preview':'release');
 const port=Number(process.env.PORT||8175);
 app.listen(port,'127.0.0.1',()=>console.log('http://127.0.0.1:'+port+'/cinema/senna/'));
}
