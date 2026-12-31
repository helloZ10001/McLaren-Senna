'use strict';
const runFolder=require('./paths.cjs');
const path=require('node:path'),fs=require('node:fs'),{once}=require('node:events');
const {serve}=require(path.join(process.env.SENNA_FILM,'Site/serve.cjs'));
const assert=require('node:assert/strict'),{chromium}=require('playwright');
const release=JSON.parse(fs.readFileSync(path.join(process.env.SENNA_DEST,'release.json'),'utf8'));
const live=process.argv.includes('--online');

const schedule=[[0,8.2],[16,2.02],[44,3.60],[70,9.1]];
const results={version:release.version,environment:'Edge, local HTTP with time-varying bandwidth. 160 ms per request, streamed in blocks of at most 32 KiB. Full 108 seconds, no input after Play.',schedule,requests:[],tests:[]};
const dir=path.join(process.env.SENNA_DEST,'site');
const cat=release.files.find(r=>r.file.startsWith('files/catalogue.'));
const meta=fs.readFileSync(path.join(dir,cat.file),'utf8');
const main=JSON.parse(meta.slice(meta.indexOf('{'),meta.lastIndexOf('}')+1)).fast;
const variants=[main,...main.alternates];
const wait=ms=>new Promise(r=>setTimeout(r,ms));
function vary(server){
 const general=server.listeners('request')[0];server.off('request',general);
 server.on('request',async (req,res)=>{
   const chosen=variants.findIndex(spec=>release.prefix+spec.src===req.url);
   if(chosen<0||req.method!=='GET')return general(req,res);
   const set=variants[chosen];
   const bounds=/^bytes=(\d+)-(\d+)$/.exec(req.headers.range||'');
   if(!bounds){res.writeHead(400).end();return}
   const low=+bounds[1],high=+bounds[2];
   const piece=set.ranges.find(r=>r[1]===low);
   if(!piece||high>=set.bytes||high<low){res.writeHead(416).end();return}
   const at=piece[0]/30;
   const rate=schedule.findLast(v=>v[0]<=at)[1];
   const length=high-low+1;
   const entry={at,height:[1080,720,540][chosen],rate,length};
   results.requests.push(entry);
   const begin=performance.now();
   try{
     await wait(160);
     if(res.destroyed)return;
     res.writeHead(206,{'Content-Type':'video/mp4','Accept-Ranges':'bytes','Cache-Control':'no-store','Content-Length':length,'Content-Range':'bytes '+low+'-'+high+'/'+set.bytes});res.flushHeaders();
     const file=fs.createReadStream(path.join(dir,set.src),{start:low,end:high,highWaterMark:32768});
     let sent=0;
     for await(const chunk of file){
       sent+=chunk.length;
       await wait(Math.max(0,160+sent*8/(1000*rate)+begin-performance.now()));
       if(res.destroyed)break;
       res.write(chunk);
     }
     if(!res.destroyed)res.end();
     entry.ms=Math.round(performance.now()-begin);
     console.log('at',at,entry.height+'p',rate+' Mbps',length,entry.ms+'ms');
   }catch(e){entry.error=String(e);res.destroy()}
 });
}
let srv,browser;
async function test(mobile) {
 const page=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1440,height:900},deviceScaleFactor:1,hasTouch:mobile,isMobile:mobile});
 page.setDefaultTimeout(live?65000:30000);
 await page.goto((live?(process.env.SENNA_ORIGIN||'http://127.0.0.1:8180'):'http://127.0.0.1:'+srv.address().port)+release.prefix+'#film',{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>{const v=document.getElementById('film');return v&&v.paused&&v.readyState>=3&&v.currentTime===0&&!v.seeking});
 const opened=await page.locator('#film').evaluate(v=>{
   const initialSource=v.currentSrc;
   const stats={dimensions:[[0,v.videoHeight]],waiting:[],stalled:[],seek:[],droppedAt:[],gaps:[],chapters:[],began:v.currentTime,speed:v.playbackRate,source:v.currentSrc.startsWith('blob:')?window.P15.fast.src.split('/').at(-1):v.currentSrc.split('/').at(-1),size:[v.videoWidth,v.videoHeight]};
   const quality=()=>{const q=v.getVideoPlaybackQuality();return {total:q.totalVideoFrames,dropped:q.droppedVideoFrames,corrupt:q.corruptedVideoFrames||0}};
   stats.before=quality();
   let lastT=0,count=stats.before.dropped,startTime,loop;
   const t=()=>Math.round(v.currentTime*1000)/1000;
   window.playReceipt=new Promise(resolve=>{
     const tick=()=>{
       const a=t(),q=quality(),title=document.querySelector('#where').textContent;
       if(title&&stats.chapters.at(-1)!==title)stats.chapters.push(title);
       if(a-lastT>.20)stats.gaps.push([lastT,a]);
       lastT=a;
       if(q.dropped>count){stats.droppedAt.push([a,q.dropped-count]);count=q.dropped}
     };
     v.addEventListener('resize',()=>{if(v.videoHeight>0&&stats.dimensions.at(-1)[1]!==v.videoHeight)stats.dimensions.push([t(),v.videoHeight])});
     v.addEventListener('waiting',()=>stats.waiting.push(t()));
     v.addEventListener('stalled',()=>stats.stalled.push(t()));
     v.addEventListener('seeking',()=>stats.seek.push(t()));
     v.addEventListener('play',()=>{startTime=performance.now();loop=setInterval(tick,80);tick()},{once:true});
     v.addEventListener('error',()=>resolve({failed:v.error?.message}),{once:true});
     v.addEventListener('ended',()=>{
        clearInterval(loop);tick();stats.end=t();stats.activeSeconds=(performance.now()-startTime)/1000;
        stats.after=quality();stats.droppedPlaying=stats.after.dropped-stats.before.dropped;
        stats.sameFile=initialSource===v.currentSrc;
        resolve(stats)
     },{once:true});
     setTimeout(()=>resolve({failed:'timeout',lastT}),170000)
   });
   return [stats.source,stats.size,stats.began];
 });
 console.log(mobile?'Mobile':'Desktop',opened);
 await page.locator('#roll').click();
 const run=await page.evaluate(()=>window.playReceipt);
 console.log(JSON.stringify({timeline:run.dimensions,frame:run.after,sec:run.end,dropped:run.droppedPlaying,waits:run.waiting?.length,gaps:run.gaps?.length,seek:run.seek?.length,problem:run.failed}));
 if(run.waiting?.length||run.failed)console.log('Wait events',run.waiting,run.stalled,run.failed);
 console.log('metrics',JSON.stringify(run));assert(!run.failed);assert.equal(run.began,0);assert.equal(run.speed,1);assert.ok(Math.abs(run.end-108)<.00001);assert.equal(run.chapters.length,10);
 assert(run.sameFile);assert.equal(run.seek.length,0);assert.equal(run.after.corrupt,0);assert.equal(run.after.total,3240);
 assert.ok(run.dimensions.some(d=>d[1]<1080));assert.equal(run.dimensions.at(-1)[1],1080);
 assert.deepEqual(run.waiting,[]);assert.ok(run.activeSeconds<110);
 results.tests.push({view:mobile?'mobile':'desktop',...run});await page.close();
}
(async()=>{
 assert(!live);assert(release.release&&release.files.length===59&&/^[a-f0-9]{16}$/.test(release.version));
 if(!live){srv=serve('release');vary(srv);srv.listen(0,'127.0.0.1');await once(srv,'listening');}
 browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--disable-background-networking','--no-first-run','--mute-audio']});
 await test(false);
 fs.writeFileSync(path.join(runFolder,'Quality/Adaptation.json'),JSON.stringify(results,null,2)+'\n');
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>{browser?.close();srv?.closeAllConnections();srv?.close()})
