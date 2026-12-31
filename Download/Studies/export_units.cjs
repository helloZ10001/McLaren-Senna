/* Export the public viewer's V8 groups at a shared rest pose.
   Usage: node export_units.cjs /path/to/Senna /path/to/exports [HD|Lite]
   Requires Node.js and Playwright with Chromium. All inputs stay local. */
'use strict';
const {chromium}=require('playwright');
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const assert=require('node:assert/strict'),crypto=require('node:crypto');
const root=path.resolve(process.argv[2]||'Senna'),out=path.resolve(process.argv[3]||'V8_Groups');
const catalog=JSON.parse(fs.readFileSync(path.join(root,'Source','Powertrain','groups.json'),'utf8').replace(/^\uFEFF/,''));
const tiers=process.argv[4]?[process.argv[4]]:['HD','Lite'];
function meta(blob){
  assert.equal(blob.toString('ascii',0,4),'glTF');
  assert.equal(blob.readUInt32LE(4),2);
  assert.equal(blob.readUInt32LE(8),blob.length);
  assert.equal(blob.toString('ascii',16,20),'JSON');
  return JSON.parse(blob.toString('utf8',20,20+blob.readUInt32LE(12)));
}
async function run(browser,tier){
  assert(['Lite','HD'].includes(tier));
  const target=path.join(out,tier),hd=tier==='HD';
  const file=path.join(root,...(hd?[]:['Portable']),'McLaren_Senna.html');
  fs.mkdirSync(target,{recursive:true});
  const errors=[],rows=[],seen=new Set();
  const ctx=await browser.newContext({acceptDownloads:true,viewport:{width:1440,height:940},locale:'zh-CN'});
  try{
    const page=await ctx.newPage();
    page.setDefaultTimeout(75000);
    await page.route('**/*',r=>['file:','blob:','data:'].includes(new URL(r.request().url()).protocol)?r.continue():r.abort());
    page.on('pageerror',e=>errors.push(e.message.slice(0,105)));
    await page.goto(pathToFileURL(file).href,{waitUntil:'load',timeout:110000});
    await page.locator('#wait').waitFor({state:'detached',timeout:105000});
    if(!await page.locator('#panel').isVisible())await page.locator('#panelBtn').click();
    const opts=await page.locator('#unitSelect option').evaluateAll(all=>all.filter(e=>e.value).map(e=>({id:e.value,txt:e.textContent})));
    assert.equal(opts.length,53);
    assert.deepEqual(opts.map(o=>o.id).sort(),Object.keys(catalog).sort());
    for(const [i,opt] of opts.entries()){
      assert(/^[A-Za-z0-9._-]+$/.test(opt.id));
      const n=String(i+1).padStart(2,'0');
      const count=Number(opt.txt.match(/(\d+) 件$/)[1]);
      const label=catalog[opt.id].label;
      await page.locator('#unitSelect').selectOption(opt.id);
      await page.waitForFunction(n=>document.getElementById('unitOut').value.startsWith(n),n);
      await page.evaluate(()=>{
        for(const k of ['phase','spread']){
          const el=document.getElementById(k);
          el.value='0';
          el.dispatchEvent(new Event('input',{bubbles:true}));
        }
      });
      await page.waitForFunction(()=>document.getElementById('runCycle').getAttribute('aria-pressed')==='false');
      const [dl]=await Promise.all([page.waitForEvent('download'),page.locator('#exportPose').click()]);
      const name=n+'-'+opt.id+'.glb',p=path.join(target,name);
      assert.equal(await dl.failure(),null);
      const raw=fs.readFileSync(await dl.path());
      const scene=meta(raw),pose=scene.asset.extras.sennaPose;
      assert.equal(pose.V8Unit,opt.id);
      assert.equal(pose.V8Spread,0);
      assert.equal(pose.controls.Crank,0);
      assert.equal(scene.meshes.length,count);
      const names=scene.meshes.map(m=>m.name);
      const reference=catalog[opt.id].objects;
      if(hd)assert.deepEqual([...names].sort(),[...reference].sort(),n+' '+opt.id);
      else for(const nm of names)assert(reference.includes(nm),'Unknown mesh in '+opt.id);
      for(const nm of names){assert(!seen.has(nm),'Duplicate '+nm);seen.add(nm)}
      if(fs.existsSync(p))assert(raw.equals(fs.readFileSync(p)),'A different export already exists at '+name);
      else fs.writeFileSync(p,raw,{flag:'wx'});
      await dl.delete();
      const sha256=crypto.createHash('sha256').update(raw).digest('hex');
      rows.push({number:i+1,id:opt.id,label,file:name,meshes:count,bytes:raw.length,sha256});
      console.log(tier,n,opt.id,label,count,raw.length);
    }
    assert.equal(seen.size,hd?3499:3345);
    await page.locator('#unitSelect').selectOption('');
    await page.evaluate(()=>{
      for(const k of ['phase','spread']){
        const el=document.getElementById(k);
        el.value='0';el.dispatchEvent(new Event('input',{bubbles:true}));
      }
    });
    const [all]=await Promise.all([page.waitForEvent('download'),page.locator('#exportPose').click()]);
    assert.equal(await all.failure(),null);
    const assembled=fs.readFileSync(await all.path()),reference=meta(assembled);
    const controls=reference.asset.extras.sennaPose;
    assert.equal(controls.V8Spread,0); assert.equal(controls.controls.Crank,0);assert(!controls.V8Unit);
    assert.deepEqual(reference.meshes.map(m=>m.name).sort(),[...seen].sort());
    const complete=path.join(target,'00-V8.glb');
    if(fs.existsSync(complete))assert(assembled.equals(fs.readFileSync(complete)));
    else fs.writeFileSync(complete,assembled,{flag:'wx'});
    await all.delete();
    assert.deepEqual(errors,[]);
    const combined={file:'00-V8.glb',meshes:seen.size,bytes:assembled.length,sha256:crypto.createHash('sha256').update(assembled).digest('hex')};
    const fileName=path.join(target,'Index.json'),body=JSON.stringify({tier,crankDegrees:0,explosion:0,groups:rows,meshes:seen.size,assembled:combined},null,2)+'\n';
    if(fs.existsSync(fileName))assert.equal(fs.readFileSync(fileName,'utf8'),body);
    else fs.writeFileSync(fileName,body,{flag:'wx'});
    console.log('VERIFIED',tier,rows.length,seen.size);
  }finally{await ctx.close()}
}
(async()=>{
 const config={headless:true,args:['--enable-unsafe-swiftshader','--disable-background-timer-throttling','--mute-audio']};
 if(process.env.CHROMIUM_PATH)config.executablePath=process.env.CHROMIUM_PATH;
 const browser=await chromium.launch(config);
 try{for(const tier of tiers)await run(browser,tier)}finally{await browser.close()}
})().catch(e=>{console.error(String(e.stack||e).slice(0,1100));process.exitCode=1});