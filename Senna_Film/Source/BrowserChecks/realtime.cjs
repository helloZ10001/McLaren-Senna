'use strict';
const runFolder=require('./paths.cjs');
const path=require('node:path'),fs=require('node:fs'),{once}=require('node:events');
const {serve}=require(path.join(process.env.SENNA_FILM,'Site/serve.cjs'));
const assert=require('node:assert/strict'),{chromium}=require('playwright');
const release=JSON.parse(fs.readFileSync(path.join(process.env.SENNA_DEST,'release.json'),'utf8'));
const live=process.argv.includes('--online');
const results={version:release.version,environment:'Edge, '+(live?'HTTPS':'local')+', one uninterrupted play per viewport, automatic quality, no user seeking',tests:[]};
let srv,browser;
async function test(mobile) {
 const page=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1440,height:900},deviceScaleFactor:1,hasTouch:mobile,isMobile:mobile});
 page.setDefaultTimeout(live?65000:30000);
 if(process.argv.includes('--trace')){
   const logStart=performance.now();
   const network=new Map();
   const print=(...a)=>console.log(((performance.now()-logStart)/1000).toFixed(2),...a);
   page.on('request',r=>{
    if(!r.url().endsWith('.mp4'))return;
    const name=r.url().split('/').at(-1).split('.')[0];
    const id=[name,r.headers().range||'-'].join(' ');
    network.set(r,{id,start:performance.now()});print('GET',id);
   });
   page.on('response',r=>{
    const item=network.get(r.request());if(!item)return;
    item.head=performance.now();item.total=Number(r.headers()['content-length']);
    print('HEAD',item.id,Math.round(item.head-item.start)+'ms',item.total);
   });
   page.on('requestfinished',r=>{
    const item=network.get(r);if(!item)return;
    const dt=performance.now()-item.start;
    print('END',item.id,Math.round(dt)+'ms',(item.total*.008/dt).toFixed(2)+' Mbps');
   });
   page.on('requestfailed',r=>{
    const item=network.get(r);if(!item)return;
    print('DROP',item.id,Math.round(performance.now()-item.start)+'ms',r.failure()?.errorText);
   });
   page.on('console',m=>{if(m.text().startsWith('FILM '))print(m.text())});
   await page.addInitScript(()=>{
      const gather=(kind)=>{
        const v=document.getElementById('film');
        if(!v||!v.currentSrc)return;
        const t=v.currentTime;
        const r=v.buffered;
        let to=t;for(let j=0;j<r.length;j++)if(r.start(j)<=t+.1&&r.end(j)>=t)to=r.end(j);
        const net=navigator.connection;
        console.info('FILM '+[kind,t.toFixed(2),'ahead='+(to-t).toFixed(2),v.videoHeight+'p',net?.downlink,net?.effectiveType].join(' '));
      };
      for(const kind of ['waiting','stalled','error','playing','seeking','seeked','resize','ended'])document.addEventListener(kind,e=>{if(e.target.id==='film')gather(kind)},true);
      setInterval(()=>gather('clock'),2000);
   });
  
 }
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
 if(process.argv.includes('--trace'))console.log('Totals',run.activeSeconds,run.sameFile,run.dimensions?.map(k=>k.join(':')).join(','));
 assert(!run.failed);assert.equal(run.began,0);assert.equal(run.speed,1);assert.ok(Math.abs(run.end-108)<.00001);assert.equal(run.chapters.length,10);
 assert(run.sameFile);assert.equal(run.seek.length,0);assert.equal(run.after.corrupt,0);assert.equal(run.after.total,3240);
 results.tests.push({view:mobile?'mobile':'desktop',...run});await page.close();
}
(async()=>{
 assert(release.release&&release.files.length===59&&/^[a-f0-9]{16}$/.test(release.version));
 if(!live){srv=serve('release');srv.listen(0,'127.0.0.1');await once(srv,'listening');}
 browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--disable-background-networking','--no-first-run','--mute-audio']});
 await test(false);await test(true);
 fs.writeFileSync(path.join(runFolder,live?'Quality/ContinuousHTTPS.json':'Quality/Continuous.json'),JSON.stringify(results,null,2)+'\n');
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>{browser?.close();srv?.closeAllConnections();srv?.close()})
