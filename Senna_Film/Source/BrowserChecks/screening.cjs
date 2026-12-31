'use strict';
const runFolder=require('./paths.cjs');
// Real HTML video, end-of-file range requests beyond 2 GiB and all renditions.
const path=require('node:path'),fs=require('node:fs'),{once}=require('node:events');
const assert=require('node:assert/strict'),{chromium}=require('playwright');
const {serve}=require(path.join(process.env.SENNA_FILM,'Site/serve.cjs'));
const offline=!process.argv.includes('--online'),watch=process.argv.includes('--watch');
const spec=JSON.parse(fs.readFileSync(path.join(process.env.SENNA_DEST,'release.json'),'utf8'));
const master=spec.files.find(f=>f.file.startsWith('files/senna-4k-master.'));
assert(spec.release&&master&&spec.files.length===59);
const results={version:spec.version,environment:offline?'HTTP loopback':'HTTPS',master:master.sha256,states:[],ranges:[]};
let server,browser,page;
const errors=[];
async function check(){
 let origin=(process.env.SENNA_ORIGIN||'http://127.0.0.1:8180');
 if(offline){server=serve('release');server.listen(0,'127.0.0.1');await once(server,'listening');origin='http://127.0.0.1:'+server.address().port}
 browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||undefined,args:['--no-first-run','--disable-background-networking','--mute-audio']});
 page=await browser.newPage({viewport:{width:1460,height:872},reducedMotion:'reduce'});
 page.setDefaultTimeout(offline?24000:145000);
 page.on('pageerror',e=>errors.push(e.message));
 page.on('response',r=>{
  if(r.status()>=400)errors.push([r.status(),r.url().split('/').at(-1)]);
  if(r.url().endsWith(master.file))results.ranges.push([r.status(),r.headers()['content-range']]);
 });
 await page.goto(origin+'/cinema/senna/#film/10',{waitUntil:'domcontentloaded',timeout:60000});
 await page.waitForFunction(()=>{const m=document.querySelector('#film');return m&&m.readyState>=2&&m.paused&&!m.seeking&&Math.abs(m.currentTime-102)<.035});
 await page.locator('#ccBtn').click();
 await page.locator('#soundBtn').click();
 await page.locator('#speedSel').selectOption('1.25');
 await page.locator('#film').evaluate(v=>{v.currentTime=105.12});
 for(const key of ['540','720','1080','2160','2161']){
   await page.locator('#qualitySel').selectOption(key);
   await page.waitForFunction(k=>{
     let film=document.getElementById('film'),selected=window.P15.streams.find(s=>s.key===k);
     return film.currentSrc===new URL(selected.src,document.baseURI).href&&film.readyState>=2&&!film.seeking&&Math.abs(film.currentTime-105.12)<.035&&film.textTracks[0].cues?.length===35&&document.querySelector('#caption').textContent.includes('塞纳');
   },key);
   const state=await page.locator('#film').evaluate(v=>({
     h:v.videoHeight,w:v.videoWidth,paused:v.paused,time:v.currentTime,rate:v.playbackRate,muted:v.muted,len:v.duration,cues:v.textTracks[0].cues.length,caption:document.querySelector('#caption').textContent,
     chapter:document.querySelector('#where').textContent
   }));
   assert.equal(state.h,key==='2161'?2160:+key);assert.equal(state.h*16/9,state.w);assert(state.paused&&state.muted);
   assert.equal(state.rate,1.25);assert.equal(state.len,108);
   results.states.push({key,...state});console.log(key,state.w,state.h,state.time,state.cues,state.caption)
 }
 assert(results.ranges.every(([code])=>code===206||code===200));
 results.lateOffset=Math.max(0,...results.ranges.map(([,r])=>Number(/^bytes (\d+)-/.exec(r)?.[1]||0)));
 if(master.bytes>2**31)assert(results.lateOffset>2**31,'Seek beyond 2 GiB did not request the intended byte range');
 await page.screenshot({path:path.join(runFolder,offline?'all-formats.jpg':'all-https.jpg'),type:'jpeg',quality:94});
 // End the master on the final frame, then test replay in a streaming edition.
 if(offline){
   await page.locator('#roll').click();
   await page.waitForFunction(()=>{const v=document.querySelector('#film');return v.ended&&v.currentTime===108});
   results.masterEnded=true;
 }
 await page.locator('#qualitySel').selectOption('720');
 await page.waitForFunction(()=>{const v=document.querySelector('#film');return !v.seeking&&v.readyState>=2&&v.videoHeight===720});
 await page.locator('#speedSel').selectOption('1');
 await page.locator('#film').evaluate(v=>{v.currentTime=107.30});
 await page.waitForFunction(()=>{const v=document.querySelector('#film');return !v.seeking&&Math.abs(v.currentTime-107.3)<.05});
 await page.locator('#roll').click();
 await page.waitForFunction(()=>document.querySelector('#film').ended);
 await page.locator('#roll').click();
 await page.waitForFunction(()=>{const f=document.querySelector('#film');return !f.paused&&f.currentTime>.05&&f.currentTime<5});
 results.replay=true;
 if(offline&&watch){
   const out=await page.evaluate(()=>new Promise((done,fail)=>{
    const m=document.querySelector('#film'),subs=new Set,chapters=new Set,stalls=[];let last=0;
    const poll=()=>{if(m.ended)return;let t=m.currentTime;
      if(t-last>.3)stalls.push([+last.toFixed(4),+t.toFixed(4)]);
      last=t;
      const text=document.querySelector('#caption').textContent,chapter=document.querySelector('#where').textContent;
      if(text)subs.add(text);if(chapter)chapters.add(chapter);
      requestAnimationFrame(poll)};
    poll();
    m.addEventListener('ended',()=>{let q=m.getVideoPlaybackQuality();done({chapters:[...chapters],cues:[...subs],jumps:stalls,decoded:q.totalVideoFrames,dropped:q.droppedVideoFrames,end:m.currentTime})},{once:true});
    m.addEventListener('error',()=>fail(new Error('playback failed')),{once:true});
    setTimeout(()=>fail(new Error('timeout')),170000)
   }));
   console.log('End to end',out.chapters.length,out.cues.length,out.dropped,out.end);
   results.fullWebPlay=out;assert.equal(out.end,108);assert.equal(out.chapters.length,10);
   const wanted=await page.evaluate(()=>Array.from(new Set(window.P15.captions.map(c=>c[2]))));
   assert.deepEqual(out.cues,wanted);
 }
 await page.locator('#leave').click();
 await page.waitForFunction(()=>!document.querySelector('#player').open&&location.hash!=='#film/10');
 assert.deepEqual(errors,[]);
 console.log('OK',results.environment,results.version,'late request at',results.lateOffset,results.states.length,results.replay);
 fs.writeFileSync(path.join(runFolder,'Quality',offline?'Playback.json':'LivePlayback.json'),JSON.stringify(results,null,2)+'\n')
}
check().catch(async e=>{
 console.error(e.toString(),errors);
 try{console.log(await page.locator('#film').evaluate(v=>({time:v.currentTime,ready:v.readyState,paused:v.paused,ended:v.ended,rate:v.playbackRate,error:v.error?.message,subs:v.textTracks[0].cues?.length,src:v.currentSrc})),results.ranges.slice(-4));await page.screenshot({path:path.join(runFolder,'transport-failure.jpg')})}catch{}
 process.exitCode=1
}).finally(async()=>{await browser?.close();server?.closeAllConnections();server?.close()})

