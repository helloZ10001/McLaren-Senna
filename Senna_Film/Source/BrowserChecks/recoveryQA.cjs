'use strict';
const runFolder=require('./paths.cjs');
const {chromium}=require('playwright'),{once}=require('node:events');
const {join}=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const {serve}=require(join(process.env.SENNA_FILM,'Site/serve.cjs'));
const dest=process.env.SENNA_DEST;
const reg=JSON.parse(fs.readFileSync(join(dest,'release.json'),'utf8'));
assert(reg.release&&reg.files.length===59);
const results={version:reg.version,environment:'Microsoft Edge, controlled HTTP faults, 127.0.0.1 only',cases:[]};
const file=reg.files.find(f=>f.file.startsWith('files/catalogue.')).file;
const text=fs.readFileSync(join(dest,'site',file),'utf8');
const main=JSON.parse(text.slice(text.indexOf('{'),text.lastIndexOf('}')+1)).fast;
const variants=[main,...main.alternates];
const srv=serve('release');
const ordinary=srv.listeners('request')[0];
srv.off('request',ordinary);
let run,browser,base,failed=false,blocked,started;
srv.on('request',(req,res)=>{
 const which=variants.findIndex(t=>reg.prefix+t.src===req.url);
 if(which<0||req.method!=='GET')return ordinary(req,res);
 const spec=variants[which],m=/^bytes=(\d+)-(\d+)$/.exec(req.headers.range||'');
 if(!m)return ordinary(req,res);
 const lo=Number(m[1]),hi=Number(m[2]);
 const at=spec.ranges.find(r=>r[1]===lo)?.[0]/30;
 const log={requested:at,ms:Date.now()-started,resolution:[1080,720,540][which]};
 run.requests.push(log);
 if(failed||((run.id==='stall'||run.id==='interrupted')&&at<9))return ordinary(req,res);
 failed=true;
 if(run.id==='temporaryFailure'){
   log.fault='HTTP 503';res.writeHead(503,{'Content-Type':'text/plain'}).end('Unavailable for this request');return
 }
 // Deliver a correct header and partial content, then interrupt it or stop transmitting.
 log.fault=run.id==='interrupted'?'Body truncated':'No more bytes after first 8192';
 res.writeHead(206,{'Content-Type':'video/mp4','Cache-Control':'no-store','Accept-Ranges':'bytes',
    'Content-Range':'bytes '+lo+'-'+hi+'/'+spec.bytes,'Content-Length':hi-lo+1});
 const data=fs.readFileSync(join(dest,'site',spec.src)).subarray(lo,Math.min(hi,lo+8192));
 res.write(data);
 blocked=res;
 if(run.id==='interrupted')setTimeout(()=>res.destroy(),120);
});
async function check(id){
 run={id,requests:[]};failed=false;started=Date.now();blocked=null;
 const page=await browser.newPage({viewport:{width:1366,height:768},reducedMotion:'reduce'});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 page.setDefaultTimeout(25500);
 const chapter=id==='temporaryFailure'||id==='redirect';
 await page.goto(base+(chapter?'#film/6':'#film'),{waitUntil:'domcontentloaded'});
 if(id==='redirect'){
    await page.waitForFunction(()=>document.getElementById('film').readyState>=1);
    for(let i=0;i<50&&!failed;i++)await new Promise(r=>setTimeout(r,20));
    assert(failed);
    run.moved=Date.now()-started;
    await page.locator('#film').evaluate(v=>{v.currentTime=96.44});
 }
 const wanted=id==='redirect'?96.44:chapter?54.6:0;
 await page.waitForFunction(t=>{const v=document.getElementById('film');return v.readyState>=3&&!v.seeking&&v.paused&&Math.abs(v.currentTime-t)<.005},wanted);
 const video=page.locator('#film');
 run.initial=await video.evaluate(v=>{
    const receipt=window.receipt={waits:[],seeks:[],height:[v.videoHeight]};
    window.initialSrc=v.currentSrc;
    v.addEventListener('waiting',()=>receipt.waits.push(v.currentTime));
    v.addEventListener('seeking',()=>receipt.seeks.push(v.currentTime));
    v.addEventListener('resize',()=>receipt.height.push(v.videoHeight));
    return {time:v.currentTime,stream:v.currentSrc.startsWith('blob:')};
 });
 run.pauseMs=Date.now()-started;
 assert(run.initial.stream);
 if(id==='redirect')assert.ok(run.pauseMs-run.moved<6000,'Old request did not cancel');
 await page.locator('#ccBtn').click();await page.locator('#roll').click();
 await page.waitForFunction(t=>document.getElementById('film').currentTime>t,chapter?wanted+1.1:16.15);
 run.played=await video.evaluate(v=>{
    const q=v.getVideoPlaybackQuality();
    return {...window.receipt,sameStream:v.currentSrc===window.initialSrc,corrupt:q.corruptedVideoFrames||0,subs:v.textTracks[0].cues?.length,seconds:v.currentTime,playing:!v.paused};
 });
 console.log(id,run.pauseMs,run.requests.length,JSON.stringify(run.played));
 assert(failed);assert.deepEqual(errors,[]);
 assert(run.played.playing&&run.played.sameStream);
 assert.equal(run.played.corrupt,0);assert.equal(run.played.subs,35);
 assert.deepEqual(run.played.seeks,[]);assert.deepEqual(run.played.waits,[]);
 if(id!=='redirect'){
   const bad=run.requests.find(q=>q.fault);
   assert(run.requests.some(q=>!q.fault&&q.requested===bad.requested&&q.resolution===540));
   assert(run.played.height.includes(540))
 }
 results.cases.push(run);
 await page.close();blocked?.destroy();
}
(async()=>{
 srv.listen(0,'127.0.0.1');await once(srv,'listening');
 base='http://127.0.0.1:'+srv.address().port+reg.prefix;
 browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--disable-background-networking','--no-first-run','--mute-audio']});
 for(const name of ['temporaryFailure','redirect','interrupted','stall'])await check(name);
 fs.writeFileSync(join(runFolder,'Quality/Recovery.json'),JSON.stringify(results,null,2)+'\n');
 console.log('Recovered from all four faults');
})().catch(e=>{console.log(JSON.stringify(run));console.error(e);process.exitCode=1}).finally(async()=>{blocked?.destroy();await browser?.close();srv.closeAllConnections();srv.close()});

