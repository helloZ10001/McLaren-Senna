'use strict';
const runFolder=require('./paths.cjs');
// Deterministic local traffic tests. No remote requests and no site changes.
const {chromium}=require('playwright'),{once}=require('node:events');
const {performance}=require('node:perf_hooks');
const {join}=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const {serve}=require(join(process.env.SENNA_FILM,'Site/serve.cjs'));
const dest=process.env.SENNA_DEST,control=process.argv.includes('--baseline');
const register=JSON.parse(fs.readFileSync(join(dest,'release.json'),'utf8'));
assert(register.release&&register.files.length===59);
const table=new Map(register.files.filter(r=>r.file.startsWith('files/stream-')&&r.file.endsWith('.mp4')).map(r=>[register.prefix+r.file,r]));
const results={version:register.version,control,environment:'Edge on loopback, 5.7 Mbps net payload, typical 240 ms response, startup responses delayed.'};
const timer=ms=>new Promise(r=>setTimeout(r,ms));
let browser,base,started=0,log=[],shape=[];
const srv=serve('release'),pass=srv.listeners('request')[0];
srv.off('request',pass);
function advance(from,size){return from+size*8/5700}
srv.on('request',async(req,res)=>{
 const spec=table.get(req.url),m=/^bytes=(\d+)-(\d+)$/.exec(req.headers.range||'');
 if(req.method!=='GET'||!m||!spec)return pass(req,res);
 const offset=Number(m[1]),last=Number(m[2]);
 if(last<offset||last>=spec.bytes){res.writeHead(416).end();return}
 const begin=performance.now(),entry={start:Math.round(begin),requested:last-offset+1,sent:0,done:false};
 log.push(entry);
 try{
   entry.start=Math.round(begin-started);
   entry.wait=shape[log.length-1]||240;
   entry.key=spec.file.split('.')[0].slice(6);
   await timer(entry.wait);if(res.destroyed)return;
   res.writeHead(206,{'Content-Type':'video/mp4','Accept-Ranges':'bytes','Cache-Control':'no-store','Content-Range':'bytes '+offset+'-'+last+'/'+spec.bytes,'Content-Length':entry.requested});
   res.flushHeaders();
   const stream=fs.createReadStream(join(dest,'site',spec.file),{start:offset,end:last,highWaterMark:32768});
   let clock=begin+entry.wait;
   for await(const bytes of stream){
     clock=advance(clock,bytes.length);
     await timer(Math.max(0,clock-performance.now()));
     if(res.destroyed)return;
     res.write(bytes);entry.sent+=bytes.length;
   }
   if(!res.destroyed){entry.done=true;res.end()}
 }catch(e){res.destroy(e)}
});
async function tick(w){
 const edge=w<650;
 const page=await browser.newPage({viewport:{width:w,height:edge?844:900},hasTouch:edge,isMobile:edge,reducedMotion:'reduce'});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 // Reproduce two observed connection profiles without contacting any website.
 shape=edge?[2166,310,2540,2860]:[1346,2301,2150,420];log=[];
 await page.addInitScript(v=>{Object.defineProperty(navigator,'connection',{get:()=>({effectiveType:'3g',downlink:v,saveData:false,rtt:450})})},edge?1.5:1.4);
 started=performance.now();
 await page.goto(base+'#film',{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>{const m=document.getElementById('film');return m.readyState>=3&&m.paused&&!m.seeking&&m.currentTime===0});
 const v=page.locator('#film');
 const initial=await v.evaluate(v=>{
    const s=window.samples={wait:[],seek:[],heights:[[0,v.videoHeight]],ref:v.currentSrc,click:performance.now()};
    v.addEventListener('resize',()=>s.heights.push([v.currentTime,v.videoHeight]));
    v.addEventListener('waiting',()=>s.wait.push(v.currentTime));
    v.addEventListener('seeking',()=>s.seek.push(v.currentTime));
    v.addEventListener('playing',()=>{s.start??=performance.now()});
    return v.videoHeight;
 });
 const ready=performance.now()-started;
 await page.locator('#roll').click();
 await page.waitForFunction(()=>document.getElementById('film').currentTime>=20,null,{timeout:85000});
 const r=await v.evaluate(v=>{
   v.pause();const q=v.getVideoPlaybackQuality(),s=window.samples;
   return {wait:s.wait,seek:s.seek,sizes:s.heights,deficitMs:Math.round(performance.now()-s.start-v.currentTime*1000),same:s.ref===v.currentSrc,bad:q.corruptedVideoFrames,total:q.totalVideoFrames,duration:v.duration};
 });
 const cancelled=log.slice(0,-1).filter(t=>!t.done).length;
 results.tests.push({width:w,readyMs:Math.round(ready),initial,cancelled,shape,...r,log});
 console.log('Link',w,initial,Math.round(ready),'ms, aborted',cancelled,'wait',r.wait,'lost',r.deficitMs,'ms');
 assert.deepEqual(errors,[]);assert.equal(r.seek.length,0);assert(r.same);assert(!r.bad&&Math.abs(108-r.duration)<.01);
 await page.close();
}
(async()=>{
 results.tests=[];
 srv.listen(0,'127.0.0.1');await once(srv,'listening');
 base='http://127.0.0.1:'+srv.address().port+register.prefix;
 browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--disable-background-networking','--no-first-run','--mute-audio']});
 await tick(1440);await tick(390);
 fs.writeFileSync(join(runFolder,'Quality',control?'OpeningLinkBefore.json':'OpeningLink.json'),JSON.stringify(results,null,2)+'\n');
 if(!control)for(const t of results.tests){
   assert.equal(t.cancelled,0);
   assert.deepEqual(t.wait,[]);assert(t.deficitMs<300)
 }
})().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{await browser?.close();srv.closeAllConnections();srv.close()});
