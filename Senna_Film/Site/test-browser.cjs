'use strict';
const fs=require('node:fs'),path=require('node:path'),{once}=require('node:events'),assert=require('node:assert/strict');
const {chromium}=require('playwright'),{serve}=require('./serve.cjs');
const mode=process.argv[2]||'poster',tag=process.argv[3]||'a',ver=process.argv[4]||'release';
if(!/^[a-z0-9_-]+$/i.test(tag))throw Error('Invalid test tag');
const dir=path.join(process.env.SENNA_DEST||path.resolve(__dirname,'../../output/senna'),'checks',tag);
fs.mkdirSync(dir,{recursive:true});
const dbg=[],requests=[],errors=[];
let browser,server,base;
const info=(...x)=>{dbg.push(x);console.log(...x)};
const issues=(...e)=>{errors.push(e);console.log(...e)};
const delay=t=>new Promise(r=>setTimeout(r,t));
const capture=async(page,k,full=false)=>page.screenshot({path:path.join(dir,k+'.jpg'),type:'jpeg',quality:93,fullPage:full,animations:'disabled',timeout:30000});
async function visible(page,url=base){
  page.setDefaultTimeout(ver==='online'?35000:17000);
  page.on('pageerror',e=>issues('page',e.message,e.stack?.slice(0,220)));
  page.on('console',m=>{
    const v=m.text();
    if(m.type()==='error')issues('console',v.slice(0,420));
    else if(m.type()==='warning')dbg.push(['warn',v.slice(0,260)])
  });
  page.on('response',r=>{const q=r.url();if(!q.startsWith('http'))return;requests.push([r.status(),q.split('/').at(-1),r.headers()['content-length']]);if(r.status()>=400)issues('response',r.status(),q)});
  await page.goto(url,{waitUntil:'domcontentloaded',timeout:60000});
}
async function view(w,h,kind={},suffix=''){
  let page=await browser.newPage({viewport:{width:w,height:h},deviceScaleFactor:1,...kind});
  await visible(page,base+suffix);
  await page.waitForFunction(()=>window.P15?.studies?.length>0&&document.querySelector('#car').naturalWidth>0,null,{timeout:45000});
  return page;
}
async function poster(page,w,h,tall=false){
  await page.evaluate(()=>Promise.all([document.getElementById('car').decode(),document.fonts.ready]));
  const key=w+'x'+h;
  const u=await page.evaluate(()=>{
    const get=q=>{const {x,y,width,height}=document.querySelector(q).getBoundingClientRect();return [x,y,width,height].map(Math.round)};
    return {scroll:document.documentElement.scrollWidth,buttons:get('.hero-actions'),badge:get('.hero-title'),img:get('#car'),hero:get('.hero'),count:document.querySelectorAll('.frame-link').length};
  });
  info(key,u);assert.equal(u.scroll,w);assert.equal(u.count,10);
  await capture(page,key);
  if(tall){
    for(let el of ['#chapters','#study','#studio']){
      await page.locator(el).evaluate(e=>e.scrollIntoView({behavior:'instant',block:'start'}));await delay(300);
    }
    await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));
    await delay(270);await capture(page,key+'-full',true);
  }
}
async function layouts(){
 for(const [w,h,m,t] of [[1440,900,0,1],[390,844,1,1],[1920,1080,0,0],[768,1024,1,0],[320,640,1,0],[1024,768,0,0],[840,390,1,0]]){
   let page=await view(w,h,m?{isMobile:true,hasTouch:true}:{});
   await poster(page,w,h,t);
   await page.close();
 }
}
async function filmQA(page,mobile=false,pre=''){
 const here=page.url();
 assert.ok(await page.locator('.download').evaluate(el=>el.getAttribute('href')===window.P15.streams.at(-1).src&&el.download==='Senna_4K.mp4'));
 const clock=Date.now();
 const start=page.locator('.playfilm');
 await start.click();
 await page.waitForFunction(()=>{const v=document.querySelector('#film');return !v.paused&&v.currentTime>.1},null,{timeout:45000});
 info(pre+'first frame ms',Date.now()-clock);
 assert.equal(await page.locator('#theater').evaluate(el=>el.classList.contains('quiet')),false);
 await page.locator('#roll').click();
 await page.locator('#ccBtn').click();
 await page.waitForFunction(()=>!document.querySelector('#film').seeking);
 await page.evaluate(()=>{document.querySelector('#film').currentTime=15.8});
 await page.waitForFunction(()=>{const v=document.querySelector('#film');return !v.seeking&&v.currentTime>15});
 await delay(160);
 await capture(page,pre+'orbit');
 await page.locator('#chapBtn').click();await capture(page,pre+'list');
 const beforeJump=Date.now();
 await page.locator('#chapterList li button').nth(5).click();
 await page.waitForFunction(()=>{const v=document.querySelector('#film');return !v.paused&&v.currentTime>54.75&&!v.seeking});
 info(pre+'V8 jump ms',Date.now()-beforeJump);
 assert.equal(await page.locator('#theater').evaluate(el=>el.classList.contains('quiet')),false);
 await page.locator('#roll').click();await delay(130);
 const status=await page.evaluate(()=>[document.querySelector('#film').currentTime,document.querySelector('#film').duration,document.querySelector('#where').textContent,document.querySelector('#qualityLabel').textContent,document.querySelector('#caption').textContent]);
 info(pre+'film',status);assert.ok(Math.abs(status[1]-108)<.00001);assert.equal(status[2],'V8 内部');
 await capture(page,pre+'take');
 await page.locator('#qualitySel').selectOption('540');
 await page.waitForFunction(()=>document.querySelector('#film').currentTime>=54.5&&!document.querySelector('#film').seeking);
 assert.equal(await page.locator('#film').evaluate(e=>e.paused),true);
 await page.locator('#soundBtn').click();assert.ok(await page.locator('#film').evaluate(e=>e.muted));
 await page.locator('#soundBtn').click();assert.ok(!(await page.locator('#film').evaluate(e=>e.muted)));
 const bar=await page.locator('#seek').boundingBox();
 await page.mouse.click(bar.x+bar.width*.864,bar.y+14);
 await page.waitForFunction(()=>{const v=document.getElementById('film');return v.currentTime>91&&v.currentTime<96&&!v.seeking});
 if(!mobile){
   await page.locator('#speedSel').selectOption('1.5');
   await page.locator('#roll').focus();await page.keyboard.press('ArrowLeft');
   assert.equal(await page.locator('#film').evaluate(e=>e.playbackRate),1.5);
   await page.locator('#full').click();await delay(230);
   assert.ok(await page.evaluate(()=>!!document.fullscreenElement||document.getElementById('theater').classList.contains('fake-full')));
   await page.locator('#full').click();await delay(230);
 }
 await page.locator('#leave').click();
 await page.waitForFunction(()=>!document.getElementById('player').open&&!location.hash.startsWith('#film'));
 assert.equal(await page.locator('#film').evaluate(el=>el.hasAttribute('src')),false);
 info(pre+'exit',page.url()===here);
 if(mobile){
   await page.locator('#menuBtn').click();await capture(page,'menu');await page.locator('#menuBtn').click();
 }
 await page.locator('#chapters').evaluate(e=>e.scrollIntoView({behavior:'instant'}));
 await page.locator('#railNext').click();await page.waitForFunction(()=>document.getElementById('rail').scrollLeft>50);
 await page.locator('#railPrev').click();await delay(200);
}
async function scrubs(page,pre=''){
 await page.locator('#study').evaluate(e=>e.scrollIntoView({block:'start',behavior:'instant'}));
 for(const [i,k] of ['orbit','door','wheel','section','cylinder','engine','assembly'].entries()){
   const since=Date.now();
   await page.locator('[data-mode='+k+']').click();
   await page.locator('#labRange').evaluate(el=>{el.value=String(Math.round(+el.max*.64));el.dispatchEvent(new Event('input',{bubbles:true}))});
   await page.waitForFunction(()=>{
     let video=document.getElementById('inspect'),slider=document.getElementById('labRange');
     return video.readyState>1&&document.getElementById('cover').hidden&&!video.seeking&&Math.abs(video.currentTime*30-Number(slider.value))<1.3;
   },null,{timeout:33000});
   const result=await page.evaluate(()=>[document.getElementById('inspect').currentTime.toFixed(3),document.getElementById('labReadout').value,document.getElementById('more3d').getAttribute('href')]);
   info(pre+k,result,'ms',Date.now()-since);
   if(i===0||i===3||i===5)await capture(page,pre+k);
   if(i===2){
    const area=await page.locator('#screen').boundingBox();
    await page.mouse.move(area.x+area.width*.7,area.y+area.height*.52);
    await page.mouse.down();await page.mouse.move(area.x+area.width*.41,area.y+area.height*.52,{steps:8});await page.mouse.up();
    assert.ok(await page.locator('#labRange').evaluate(e=>+e.value/+e.max<.45));
    await page.locator('#startDemo').click();await page.waitForFunction(()=>!document.getElementById('inspect').paused);
    await page.locator('#startDemo').click();await page.locator('#resetDemo').click();
    await page.waitForFunction(()=>document.getElementById('inspect').currentTime<.05);
    await page.locator('#labFull').click();await delay(250);await capture(page,pre+'labfull');await page.locator('#labFull').click();await delay(180);
   }
 }
}
async function viewer(mobile=false){
  const w=mobile?390:1390,h=mobile?844:860,tag=mobile?'mob':'';
  const page=await browser.newPage({viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:mobile,hasTouch:mobile});
  await visible(page,base+'studio/');
  await delay(1400);await capture(page,tag+'loading');
  try{
    await page.waitForFunction(()=>!document.querySelector('#wait')||!document.querySelector('#retry')?.hidden,null,{timeout:180000});
    await delay(800);await capture(page,tag+'viewer');
    const a=await page.evaluate(()=>[document.querySelector('#progressText')?.textContent,!!document.querySelector('canvas'),document.body.innerText.slice(0,158)]);
    info('studio',a);
    assert.ok(!a[0]&&a[1]);
    for(const [k,v] of [['spinHub','hub'],['longsection','cut'],['strip','motor']]){
       await page.evaluate(link=>location.hash=link,k);await delay(1350);
       await capture(page,tag+v);
    }
    await page.locator('#mast .return3d').click();
    await page.waitForURL('**/senna/#studio',{timeout:25000});
  } finally {await page.close()}
}
async function run(){
  if(ver==='online'){base=process.env.SENNA_URL;if(!base)throw Error('Set SENNA_URL');}
  else{server=serve(ver);server.listen(0,'127.0.0.1');await once(server,'listening');base='http://127.0.0.1:'+server.address().port+'/cinema/senna/'}
  const args=['--disable-background-networking','--no-first-run','--mute-audio',...(mode.includes('studio')?['--use-angle=swiftshader','--enable-unsafe-swiftshader']:['--disable-gpu'])];
  browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||undefined,args});
  if(mode==='poster')await layouts();
  if(mode==='actions'||mode==='player'||mode==='motion'){
    for(const mobile of [false,true]){
      let page=await view(mobile?390:1440,mobile?844:900,{isMobile:mobile,hasTouch:mobile,reducedMotion:'reduce'});
      if(mode!=='motion')await filmQA(page,mobile,mobile?'m-':'');
      if(mode!=='player')await scrubs(page,mobile?'m-':'');
      await page.close()
    }
  }
  if(mode==='studio'||mode==='studio-mobile')await viewer(mode==='studio-mobile');
  if(errors.length)throw Error('Browser errors: '+errors.length);
  info('PASSED',mode,ver,requests.length);
}
run().catch(async e=>{
 issues(e.stack);
 try{const page=browser.contexts().flatMap(c=>c.pages())[0];if(page)await capture(page,'failure')}catch{}
 process.exitCode=1;
}).finally(async()=>{
 fs.writeFileSync(path.join(dir,'report-'+mode+'.json'),JSON.stringify({dbg,requests,errors},null,2));
 await browser?.close();server?.closeAllConnections();server?.close()
});
