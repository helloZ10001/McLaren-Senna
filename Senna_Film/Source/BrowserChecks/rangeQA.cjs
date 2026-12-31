'use strict';
const runFolder=require('./paths.cjs');
const {chromium}=require('playwright'),{once}=require('node:events');
const path=require('node:path'),assert=require('node:assert/strict'),fs=require('node:fs');
const {serve}=require(path.join(process.env.SENNA_FILM,'Site/serve.cjs'));
const {join}=path,dest=process.env.SENNA_DEST;
const release=JSON.parse(fs.readFileSync(join(dest,'release.json'),'utf8'));
assert(release.files.length===59&&release.release);
const publicTest=process.argv.includes('--online'),slow=process.argv.includes('--shaped');
const local='http://127.0.0.1:',origin=(process.env.SENNA_ORIGIN||'http://127.0.0.1:8180');
const result={version:release.version,network:publicTest?'HTTPS':slow?'Local, delayed film responses at 5.9 Mbit/s + 32 ms per request':'Local',chapters:[],studies:[],errors:[],cancelled:0,bytes:0,fragments:0,first:0};
const wait=ms=>new Promise(r=>setTimeout(r,ms));
let server,browser,page,base,log=Date.now(),last=[];
const print=(...args)=>console.log(((Date.now()-log)/1000).toFixed(2),...args);
const logAction=(...args)=>{last.push(args);if(last.length>14)last.shift()};
async function test(){
 if(!publicTest){
    server=serve('release');server.listen(0,'127.0.0.1');await once(server,'listening')
 }
 base=(publicTest?origin:local+server.address().port)+release.prefix;
 browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--disable-background-networking','--mute-audio','--no-first-run']});
 page=await browser.newPage({viewport:{width:1550,height:920},reducedMotion:'reduce'});
 page.setDefaultTimeout(publicTest?30000:14000);
 if(process.argv.includes('--trace')){
   const telemetry=new Map();
    page.on('request',r=>{
       if(!r.url().endsWith('.mp4'))return;
       const id=r.url().split('/').at(-1).split('.')[0]+' '+(r.headers()['range']||'-');
       telemetry.set(r,{id,start:Date.now()});print('GET',id);
    });
    page.on('response',r=>{
      let q=telemetry.get(r.request());if(!q)return;
      q.first=Date.now();q.total=Number(r.headers()['content-length']);
      print('HEAD',q.id,q.first-q.start,'ms',q.total);
    });
    page.on('requestfailed',r=>{const q=telemetry.get(r);if(q)print('ERR',q.id,Date.now()-q.start,'ms',r.failure()?.errorText)});
    page.on('requestfinished',r=>{const q=telemetry.get(r);if(q)print('DONE',q.id,Date.now()-q.start,'ms',r.timing().responseStart.toFixed(1)+'ms headers')});
    page.on('console',m=>{if(m.text().startsWith('MEDIA '))print(m.text())});
    await page.addInitScript(()=>{
      const net=navigator.connection;
      new PerformanceObserver(batch=>{
        for(const r of batch.getEntries()){
          if(!r.name.includes('/cinema/senna/'))continue;
          const key=r.name.split('/').at(-1).split('.')[0]||'page';
          const code=[r.nextHopProtocol,Math.round(r.duration),Math.round(r.requestStart-r.startTime),Math.round(r.responseStart-r.requestStart),Math.round(r.responseEnd-r.responseStart),r.transferSize].join(' ');
          console.info('MEDIA transfer '+key+' '+code);
        }
      }).observe({type:'resource',buffered:true});
      const report=()=>console.info('MEDIA net '+[net?.effectiveType,net?.downlink,net?.rtt].join(' '));
      report();net?.addEventListener?.('change',report);
      for(const key of ['waiting','seeked','seeking','playing','error','ended','loadedmetadata','stalled']){
       document.addEventListener(key,e=>{const v=e.target;if(!(v instanceof HTMLVideoElement))return;
         const data=[];for(let k=0;k<v.buffered.length;k++)data.push(v.buffered.start(k).toFixed(2)+'-'+v.buffered.end(k).toFixed(2));
         console.info('MEDIA '+[v.id,key,v.currentTime.toFixed(3),v.readyState,v.paused?'paused':'playing',data.join('/'),document.getElementById('qualityLabel')?.textContent].join(' '));
       },true)
      }
    });
 }
 page.on('console',m=>{if(['warning','error'].includes(m.type()))logAction(m.type(),m.text().slice(0,140))});
 page.on('pageerror',e=>result.errors.push(e.message));
 page.on('requestfailed',r=>{if(r.url().includes('/stream-'))result.cancelled++});
 page.on('response',r=>{
   if(!r.url().includes('/stream-'))return;
   logAction('range',r.url().split('/').at(-1),r.status(),r.headers()['content-range']);
   if(r.status()!==206)result.errors.push(['HTTP',r.status()]);
   result.bytes+=+r.headers()['content-length'];result.fragments++;
 });
 if(slow)await page.route('**/files/stream-*.mp4',async route=>{
   const m=/bytes=(\d+)-(\d+)/.exec(route.request().headers().range);
   assert(m);await wait((+m[2]- +m[1]+1)*8/5900+32);
   if(!page.isClosed())await route.continue().catch(()=>{});
 });
 await page.addInitScript(()=>{
   window.transport=[];
   for (let e of ['waiting','error','seeking','seeked','ended','loadedmetadata','loadeddata','playing','stalled','canplay']){
     document.addEventListener(e,ev=>{
        const v=ev.target;if(!(v instanceof HTMLVideoElement))return;
        window.transport.push([v.id,e,v.currentTime,v.readyState,v.error?.message||'',v.paused]);
     },true)
   }
 });
 await page.goto(base+'#film/6',{waitUntil:'domcontentloaded',timeout:68000});
 let start=Date.now();
 const film=page.locator('#film');
 await page.waitForFunction(()=>{const v=document.getElementById('film');return !v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-54.6)<.012});
 const initial=await film.evaluate(v=>[v.currentSrc.startsWith('blob:'),v.duration,v.videoWidth,v.videoHeight,v.paused]);
 result.first=Date.now()-start;print('Open',initial,result.first);assert.deepEqual(initial,[true,108,1920,1080,true]);
 await page.locator('#ccBtn').click();
 const chapters=await page.evaluate(()=>window.P15.chapters);
 for(const i of [0,5,2,9,3,8,4,6,1,7]){
   const t=chapters[i].frame/30+.068;
   const prev=Date.now();await film.evaluate((v,t)=>v.currentTime=t,t);
   await page.waitForFunction(t=>{const v=document.getElementById('film');return !v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-t)<.015},t);
   await page.waitForFunction(label=>document.querySelector('#where').textContent===label,chapters[i].title);
   const m=await film.evaluate(v=>({time:v.currentTime,quality:document.querySelector('#qualityLabel').textContent,ms:v.currentSrc.startsWith('blob:')}));
   assert(m.ms);result.chapters.push({title:chapters[i].title,ms:Date.now()-prev,time:m.time});
   print(chapters[i].title,m.time,Date.now()-prev);
 }
 await film.evaluate(v=>{for(const t of [1.75,74,60,100.5,24,106.5])v.currentTime=t});
 await page.waitForFunction(()=>{const v=document.getElementById('film');return !v.seeking&&v.readyState>=2&&v.currentTime===106.5});
 await page.locator('#roll').click();
 await page.waitForFunction(()=>document.querySelector('#film').ended);
 const end=await film.evaluate(v=>[v.currentTime,v.duration,v.currentSrc.startsWith('blob:'),v.textTracks[0].cues?.length]);
 print('End',end);assert(Math.abs(end[0]-108)<.00001&&Math.abs(end[1]-108)<.00001&&end[2]&&end[3]===35);
 await page.locator('#roll').click();
 await page.waitForFunction(()=>{const v=document.getElementById('film');return v&&!v.ended&&!v.paused&&v.currentTime>.15&&v.currentTime<4});
 await page.locator('#roll').click();
 await page.locator('#leave').click();
 await page.waitForFunction(()=>!document.getElementById('player').open&&!document.querySelector('#film').hasAttribute('src'));
 await page.locator('#study').evaluate(e=>e.scrollIntoView({block:'center',behavior:'instant'}));
 for(const mode of await page.evaluate(()=>window.P15.studies.map(t=>t.key))){
   const before=Date.now();await page.locator('[data-mode='+mode+']').click();
   const tgt=await page.locator('#labRange').evaluate(s=>{
    let n=0;for(const frac of [.04,.39,.51,.33,.93,.68]){
      n=Math.round(+s.max*frac);s.value=n;s.dispatchEvent(new Event('input',{bubbles:true}));
    }
    return n;
   });
   await page.waitForFunction(n=>{
      const v=document.getElementById('inspect');
      return !v.seeking&&v.readyState>=2&&Math.abs(v.currentTime*30-n)<.2&&document.getElementById('cover').hidden;
   },tgt);
   const video=await page.locator('#inspect').evaluate(v=>[v.currentSrc.startsWith('blob:'),v.videoWidth,v.videoHeight]);
   print('seek',mode,tgt,Date.now()-before,video);
   assert.deepEqual(video,[true,1920,1080]);
   result.studies.push({key:mode,frame:tgt,ms:Date.now()-before});
   await page.locator('#startDemo').click();
   await page.waitForFunction(t=>{const v=document.getElementById('inspect');return (!v.paused&&v.currentTime>t/30+.21)||v.ended},tgt);
   if(!await page.locator('#inspect').evaluate(v=>v.paused))await page.locator('#startDemo').click();
 }
 result.maxChapterMs=Math.max(...result.chapters.map(c=>c.ms));result.maxStudyMs=Math.max(...result.studies.map(c=>c.ms));
 assert.deepEqual(result.errors,[]);assert(result.fragments>18);
 result.ended=true;result.repeat=true;
 const file=publicTest?'WebRanges.json':slow?'ShapedRanges.json':'LocalRanges.json';
 fs.writeFileSync(join(runFolder,'Quality',file),JSON.stringify(result,null,2)+'\n');
 print('PASSED',file,'max chapter',result.maxChapterMs,'max motion',result.maxStudyMs,result.fragments);
}
test().catch(async e=>{
 console.error(e.toString(),result.errors);
 if(page)try{
   console.log(JSON.stringify(last));
   console.log(await page.evaluate(()=>[...document.querySelectorAll('video')].map(v=>[v.id,v.currentTime,v.duration,v.currentSrc,v.paused,v.seeking,v.readyState,v.error?.message,Array.from({length:v.buffered.length},(_,i)=>[v.buffered.start(i),v.buffered.end(i)])])));
   console.log((await page.evaluate(()=>window.transport))?.slice(-10));
   await page.screenshot({path:join(runFolder,'range-error.jpg')});
 }catch(_){}
 process.exitCode=1
}).finally(async()=>{await browser?.close();server?.closeAllConnections();server?.close()})
