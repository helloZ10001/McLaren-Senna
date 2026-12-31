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
const results={version:register.version,control,environment:'Edge on loopback, latency 135 ms per stream request. 9 Mbps with 22 seconds at 0.2 Mbps starting 20 seconds after Play. Study traffic at 9 Mbps throughout.'};
const timer=ms=>new Promise(r=>setTimeout(r,ms));
let browser,base,started=0,log=[],useDip=false;
const srv=serve('release'),pass=srv.listeners('request')[0];
srv.off('request',pass);
function advance(from,size){
  // Compute the arrival time of an entire block, including partial intervals at each rate.
  let amount=size*8;
  for(const [end,rate] of useDip?[[started+20000,9000],[started+42000,200],[Infinity,9000]]:[[Infinity,9000]]){
    if(from>=end)continue;
    const allowed=rate*(end-from);
    if(allowed>=amount)return from+amount/rate;
    amount-=allowed;from=end;
  }
  throw Error('Duration');
}
srv.on('request',async(req,res)=>{
 const spec=table.get(req.url),m=/^bytes=(\d+)-(\d+)$/.exec(req.headers.range||'');
 if(req.method!=='GET'||!m||!spec)return pass(req,res);
 const offset=Number(m[1]),last=Number(m[2]);
 if(last<offset||last>=spec.bytes){res.writeHead(416).end();return}
 const begin=performance.now(),entry={start:Math.round(begin),requested:last-offset+1,sent:0,done:false};
 log.push(entry);
 try{
   await timer(135);if(res.destroyed)return;
   res.writeHead(206,{'Content-Type':'video/mp4','Accept-Ranges':'bytes','Cache-Control':'no-store','Content-Range':'bytes '+offset+'-'+last+'/'+spec.bytes,'Content-Length':entry.requested});
   res.flushHeaders();
   const stream=fs.createReadStream(join(dest,'site',spec.file),{start:offset,end:last,highWaterMark:32768});
   let clock=begin+135;
   for await(const bytes of stream){
     clock=advance(clock,bytes.length);
     await timer(Math.max(0,clock-performance.now()));
     if(res.destroyed)return;
     res.write(bytes);entry.sent+=bytes.length;
   }
   if(!res.destroyed){entry.done=true;res.end()}
 }catch(e){res.destroy(e)}
});
async function testDrag(){
 const page=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(base+'#study/orbit',{waitUntil:'domcontentloaded'});
 await page.locator('#study').evaluate(p=>p.scrollIntoView({block:'center',behavior:'instant'}));
 await page.waitForFunction(()=>document.getElementById('inspect').readyState>=2&&!document.getElementById('inspect').seeking);
 await timer(760);
 log=[];
 const out=await page.evaluate(async()=>{
     const slide=document.getElementById('labRange'),clip=document.getElementById('inspect'),cover=document.getElementById('cover');
     const wait=n=>new Promise(r=>setTimeout(r,n));
     const targeted=f=>{
        slide.value=String(f);slide.dispatchEvent(new Event('input',{bubbles:true}));
     };
     const measured=async f=>{
       const then=performance.now();targeted(f);
       while(clip.seeking||cover.hidden===false||clip.readyState<2||Math.abs(clip.currentTime*30-f)>.2){
          if(performance.now()-then>5000)throw new Error('Unresolved target '+f);
          await new Promise(r=>requestAnimationFrame(r));
       }
       return Math.round(performance.now()-then);
     };
     const begin=performance.now(),goal=367,steps=60,src=clip.currentSrc;
     for(let n=1;n<steps;n++){
        targeted(Math.round(goal*n/steps));
        await wait(26);
     }
     const finalMs=await measured(goal);
     return {steps,frame:goal,finalMs,dragMs:Math.round(performance.now()-begin),sourceKept:clip.currentSrc===src,height:clip.videoHeight};
 });
 out.requestsDuringDrag=log.length;
 await timer(5300);
 out.readsBeforeRetrace=log.length;
 out.nearby=await page.evaluate(async()=>{
   const slide=document.getElementById('labRange'),clip=document.getElementById('inspect');
   const timings=[];
   for(const frame of [329,341,310,404,383,354,392,334,366,396,325,367]){
     const then=performance.now();
     slide.value=frame;slide.dispatchEvent(new Event('input',{bubbles:true}));
     while(clip.seeking||clip.readyState<2||Math.abs(clip.currentTime*30-frame)>.2){
        if(performance.now()-then>4800)throw Error('Target not reached');
        await new Promise(r=>requestAnimationFrame(r));
     }
     timings.push([frame,Math.round(performance.now()-then)]);
   }
   return timings;
 });
 out.extraRequests=log.length-out.readsBeforeRetrace;
 out.maxMs=Math.max(...out.nearby.map(p=>p[1]));
 out.completeRequests=log.filter(t=>t.done).length;
 out.aborted=log.filter(t=>!t.done).length;
 out.sent=log.reduce((sum,rec)=>sum+rec.sent,0);
 assert.deepEqual(errors,[]);assert(out.sourceKept&&out.height===1080);
 console.log('Drag',JSON.stringify(out));
 results.drag=out;await page.close();
}
async function testDip(){
 log=[];
 const page=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(base+'#film',{waitUntil:'domcontentloaded'});
 const v=page.locator('#film');
 await page.waitForFunction(()=>{const m=document.getElementById('film');return m.readyState>=3&&m.paused&&!m.seeking&&m.currentTime===0});
 await v.evaluate(v=>{
    const initial=v.currentSrc;
    const s=window.samples={wait:[],seek:[],data:[],heights:[[0,v.videoHeight]]};
    const t=()=>Math.round(v.currentTime*100)/100;
    v.addEventListener('waiting',()=>s.wait.push(t()));
    v.addEventListener('seeking',()=>s.seek.push(t()));
    v.addEventListener('resize',()=>s.heights.push([t(),v.videoHeight]));
    v.addEventListener('play',()=>{
      const then=performance.now();
      const loop=setInterval(()=>{
        let end=t();
        const r=v.buffered;
        for(let i=0;i<r.length;i++)if(r.start(i)<=t()+.1&&r.end(i)>t())end=r.end(i);
        const dt=(performance.now()-then)/1000;
        s.data.push([+dt.toFixed(2),t(),+(end-t()).toFixed(2)]);
        if(t()>61.5){
          clearInterval(loop);
          s.duration=+dt.toFixed(2);s.time=t();s.same=initial===v.currentSrc;s.corrupt=v.getVideoPlaybackQuality().corruptedVideoFrames||0;v.pause();
        }
      },500);
    },{once:true});
 });
 started=performance.now();useDip=true;
 await page.locator('#roll').click();
 await page.waitForFunction(()=>window.samples?.duration>0,null,{timeout:96000});
 const out=await page.evaluate(()=>window.samples);
 useDip=false;
 out.requests=log.length;out.bufferAtSlowdown=out.data.find(a=>a[0]>=19.4)[2];
 out.nearEndOfSlowdown=out.data.find(a=>a[0]>=41.5)[2];out.lostSec=+(out.duration-out.time).toFixed(2);
 console.log('Dip',JSON.stringify({...out,data:undefined}));
 assert.deepEqual(errors,[]);assert.equal(out.seek.length,0);assert(out.same);assert(!out.corrupt);
 results.dip=out;await page.close();
}
(async()=>{
 srv.listen(0,'127.0.0.1');await once(srv,'listening');
 base='http://127.0.0.1:'+srv.address().port+register.prefix;
 browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--disable-background-networking','--no-first-run','--mute-audio']});
 await testDrag();await testDip();
 const name=control?'TrafficBefore.json':'Traffic.json';
 fs.writeFileSync(join(runFolder,'Quality',name),JSON.stringify(results,null,2)+'\n');
 if(!control){
    assert(results.drag.requestsDuringDrag<=4&&results.drag.extraRequests===0&&results.drag.maxMs<180);
    assert.deepEqual(results.dip.wait,[]);assert(results.dip.lostSec<.55);
 }
})().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{await browser?.close();srv.closeAllConnections();srv.close()});

