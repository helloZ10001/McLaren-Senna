'use strict';
const runFolder=require('./paths.cjs');
const {chromium}=require('playwright'),{once}=require('node:events'),fs=require('node:fs'),{join}=require('node:path'),assert=require('node:assert/strict');
const {serve}=require(join(process.env.SENNA_FILM,'Site/serve.cjs'));
const reg=JSON.parse(fs.readFileSync(join(process.env.SENNA_DEST,'release.json'),'utf8'));
assert(reg.release&&reg.files.length===59);
const out={version:reg.version,context:'Local Edge HTTPS-compatible playback via MSE with native fallback',views:[],total:0,fallback:false};
let srv,browser,page,base;
const errs=[];
async function launch(){
 srv=serve('release');srv.listen(0,'127.0.0.1');await once(srv,'listening');
 base='http://127.0.0.1:'+srv.address().port+reg.prefix;
 browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--disable-background-networking','--no-first-run','--mute-audio']});
 page=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});
 page.on('pageerror',e=>errs.push(e.message));
 page.setDefaultTimeout(12500);
 await page.goto(base+'#film',{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>document.querySelector('#film').readyState>=2);
 const modes=await page.evaluate(()=>['feature',...window.P15.studies.map(m=>m.key)]);
 for(const k of modes){
    const film=k==='feature';
    if(!film){
      await page.locator('[data-mode='+k+']').click();
      await page.waitForFunction(()=>document.getElementById('inspect').readyState>=2);
    }
    const result=await page.evaluate(async k=>{
       const feature=k==='feature',spec=feature?window.P15.fast:window.P15.studies.find(t=>t.key===k).fast;
       const v=document.getElementById(feature?'film':'inspect'),slider=document.getElementById('labRange');
       const edges=spec.ranges.map((item,i)=>(spec.ranges[i+1]?.[0]||spec.frames)-1);
       const goals=[...edges.filter((n,i)=>i%2===0),...edges.filter((n,i)=>i%2===1).reverse()];
       const ticks=[],trouble=[];
       const info=()=>({current:v.currentTime,seeking:v.seeking,paused:v.paused,ready:v.readyState,buffers:Array.from({length:v.buffered.length},(_,i)=>[v.buffered.start(i),v.buffered.end(i)]),message:v.error?.message});
       for(const f of goals){
          const t=(f+.1)/30,begin=performance.now();
          if(feature)v.currentTime=t;
          else {slider.value=f;slider.dispatchEvent(new Event('input',{bubbles:true}))}
          let matches=false;
          while(performance.now()-begin<4500){
            await new Promise(r=>requestAnimationFrame(r));
            if(v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-t)<.0005&&(feature||document.getElementById('cover').hidden)){matches=true;break}
          }
          if(!matches||!v.currentSrc.startsWith('blob:')||!v.paused){trouble.push({f,...info()});if(trouble.length>=3)break}
          ticks.push(Math.round(performance.now()-begin));
       }
       return {mode:k,count:ticks.length,expected:goals.length,frames:goals,slowestMs:Math.max(...ticks),errors:trouble};
    },k);
    console.log(result.mode,result.count,'/',result.expected,result.slowestMs,'ms',JSON.stringify(result.errors).slice(0,440));
    out.views.push(result);out.total+=result.count;
    if(film){await page.locator('#leave').click();await page.locator('#study').evaluate(el=>el.scrollIntoView({behavior:'instant',block:'center'}))}
 }
 await page.close();
 // If byte ranges are unavailable, retain the requested position in ordinary MP4.
 page=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,reducedMotion:'reduce'});
 page.on('pageerror',e=>errs.push(e.message));
 page.setDefaultTimeout(13000);
 await page.route('**/files/stream-*.mp4',r=>r.fulfill({status:200,contentType:'video/mp4',body:'missing range'}));
 await page.goto(base+'#film/6',{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>{
   const v=document.getElementById('film');
   return v.readyState>=2&&!v.seeking&&v.videoHeight===720&&Math.abs(v.currentTime-54.6)<.001&&v.paused;
 });
 await page.locator('#roll').click();await page.waitForFunction(()=>document.getElementById('film').currentTime>54.8);
 await page.locator('#leave').click();
 await page.locator('#study').evaluate(el=>el.scrollIntoView({behavior:'instant',block:'center'}));
 await page.locator('[data-mode=section]').click();await page.locator('#labRange').evaluate(el=>{el.value='95';el.dispatchEvent(new Event('input',{bubbles:true}))});
 await page.waitForFunction(()=>{
    const v=document.getElementById('inspect');return v.readyState>=2&&!v.seeking&&v.currentSrc.includes('motion-section')&&Math.abs(v.currentTime-3.17)<.001;
 });
 out.fallback=true;console.log('Compatibility fallback passed');
 assert.deepEqual(errs,[]);
 for(const r of out.views){assert.equal(r.count,r.expected);assert.equal(r.errors.length,0)}
 fs.writeFileSync(join(runFolder,'Quality/Boundaries.json'),JSON.stringify(out,null,2)+'\n');
 console.log('Checked',out.total,'fragment edges and two fallback cases');
}
launch().catch(async e=>{
 console.error(e.stack.slice(0,340),errs);
 try{console.log(await page.evaluate(()=>[...document.querySelectorAll('video')].map(v=>[v.currentSrc,v.currentTime,v.readyState,v.paused,v.seeking,v.error?.message])))}catch{}
 process.exitCode=1;
}).finally(async()=>{await browser?.close();srv?.closeAllConnections();srv?.close()})
