'use strict';
// Node 22+  |  build.cjs --release   (or --preview with private review files)
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),sharp=require('sharp');
const {resolve,join,dirname,extname}=path;
const preview=process.argv.includes('--preview'),release=process.argv.includes('--release');
if(preview===release)throw Error('Choose one of --release or --preview');
sharp.concurrency(2);sharp.cache(false);
const src=__dirname,model=resolve(process.env.SENNA_MODEL||join(src,'../../Senna'));
const film=resolve(process.env.SENNA_FILM||join(src,'..'));
const cache=resolve(process.env.SENNA_WEB||join(src,'../../output/senna/cache'));
const dest=resolve(process.env.SENNA_DEST||join(src,'../../output/senna'));
const here=preview?join(dest,'preview'):dest,site=join(here,'site');
const inputs=preview?join(cache,'draft'):cache;
const utf=p=>fs.readFileSync(p,'utf8').replace(/^\ufeff/,'');
const read=p=>JSON.parse(utf(p));
const spec=read(join(src,'selection.json'));
const book=read(join(cache,'public/captions.json'));
const namePairs=[],home={};
fs.mkdirSync(join(site,'files'),{recursive:true});fs.mkdirSync(join(site,'studio'),{recursive:true});
const dig=b=>crypto.createHash('sha256').update(b).digest('hex');
function hashfile(p){
 const fd=fs.openSync(p,'r'),h=crypto.createHash('sha256'),buf=Buffer.allocUnsafe(2097152);
 try{for(;;){const n=fs.readSync(fd,buf,0,buf.length);if(!n)break;h.update(buf.subarray(0,n))}}finally{fs.closeSync(fd)}
 return h.digest('hex');
}
function note(file,sha){
 if(!/^((files|studio)\/)?[a-zA-Z0-9._-]+$/.test(file))throw Error('Unexpected path '+file);
 const bytes=fs.statSync(join(site,file)).size;
 if(!bytes)throw Error('Empty asset '+file);
 namePairs.push({file,bytes,sha256:sha});return file;
}
function addIndex(file,html){
 if(/\{\{.+?\}\}|__PAYLOAD__|<script(?![^>]*\bsrc=)/i.test(html))throw Error('Template token or inline script: '+file);
 if(preview)html=html.replace('<head>','<head>\n<meta name="robots" content="noindex"><meta name="build" content="draft">');
 fs.writeFileSync(join(site,file),html,'utf8');return note(file,dig(html))
}
function asset(id,ext,bytes){
 const sha=dig(bytes),rel='files/'+id+'.'+sha.slice(0,16)+'.'+ext,p=join(site,rel);
 if(!fs.existsSync(p)||hashfile(p)!==sha)fs.writeFileSync(p,bytes);
 return note(rel,sha)
}
function media(id,p){
 const sha=hashfile(p),rel='files/'+id+'.'+sha.slice(0,16)+extname(p),file=join(site,rel);
 if(!fs.existsSync(file)){
   // All sources are immutable renders. A new render gets a new filename.
   try{fs.linkSync(p,file)}catch{fs.copyFileSync(p,file)}
 }else if(hashfile(file)!==sha)throw Error('Corrupt cached asset '+rel);
 return note(rel,sha)
}
const pic=k=>join(inputs,'pics',k+'.png');
async function webp(k,width,quality=90,tag=k){
 let im=sharp(pic(k));
 if(width)im=im.resize({width,withoutEnlargement:!preview,kernel:'lanczos3'});
 return asset(tag+(width?'-w'+width:''),'webp',await im.webp({quality,effort:5,smartSubsample:true}).toBuffer());
}
async function set(k,widths){
 let srcset=[],files={};
 for(const w of widths){
   const p=await webp(k,w,w>=1920?93:90);
   files[w]=p;srcset.push(p+' '+w+'w');
 }
 return {files,srcset:srcset.join(', ')};
}
const d2=n=>String(n).padStart(2,'0'),clock=f=>d2(Math.floor(f/1800))+':'+d2(Math.floor(f/30)%60);
const anchor=i=>i===0?'#film':'#film/'+(i+1);
function chapterCard({frame,title,pic},i){
 return '<a class="frame-link" href="'+anchor(i)+'" data-film="'+i+'" aria-label="从 '+clock(frame)+' 播放'+title+'">'+
  '<div class="still"><img width="960" height="540" alt="" src="'+pic+'" loading="lazy" decoding="async"><time datetime="PT'+(frame/30).toFixed(3)+'S">'+clock(frame)+'</time>'+
  '<i><svg aria-hidden="true"><use href="#play"/></svg></i></div>'+
  '<h3><span>'+d2(i+1)+'</span>'+title+'</h3></a>'
}
function angles(samples){
 const full=[];
 for(const [k,n] of samples){
   const a=read(join(film,'Project/Scenes',k+'.json'));
   for(let i=0;i<n;i++){
     const [x,y]=a[i].eye;
     full.push(Math.atan2(-y,-x)*180/Math.PI);
   }
 }
 let pos=0;
 const radians=full.map((d,i)=>{
   if(i)pos+=((full[i-1]-d+540)%360)-180;
   return Math.round(pos*100)/100;
 });
 if(Math.abs(pos-360)>1)throw Error('Unexpected arc '+pos);
 return radians;
}
async function run(){
 const entries=spec.chap;
 const chapters=[];
 for(let i=0;i<entries.length;i++){
   const [f,label]=entries[i],n=book.chapters[i][0];
   if(f<n||f>=(book.chapters[i+1]?.[0]||book.frames))throw Error('Poster outside chapter');
   chapters.push({frame:n,title:label,pic:await webp('chap'+d2(i),960,89)})
 }
 const hero=await set('hero',[960,1440,1920,2560,3840]);
 const interior=await set('studio',[960,1600,2560]);
 Object.assign(home,{small:hero.files[960],medium:hero.files[1920],large:hero.files[2560]});
 const share=asset('senna-cover','jpg',await sharp(pic('hero')).resize(1600,900).jpeg({quality:94,mozjpeg:true}).toBuffer());
 const sprite=await webp('scrub',0,82);
 const streams=[];
 for(const [key,short,label] of [['540','540P','流畅 · 540P'],['720','720P','高清 · 720P'],['1080','1080P','全高清 · 1080P'],['2160','4K','超高清 · 4K'],['2161','4K 原片','4K 原片 · 高码率']]){
    const orig=key==='2161';
    const file=preview?join(inputs,'edit.mp4'):orig?join(cache,'public/Senna_4K.mp4'):join(cache,'web','film-'+key+'.mp4');
    const href=media(orig?'senna-4k-master':'senna-'+key+'p',file);
    streams.push({key,short,label,src:href})
 }
 const studies=[];
 const streamAsset=(key,n,sound=false)=>{
   if(preview)return;
   const file=join(inputs,'stream',key+'.mp4');
   return {src:media('stream-'+key,file),...require('./fragments.cjs').indexMP4(file,n,sound)};
 };
 for(let u of spec.studies){
   const {key,label,desc,metrics,clips,view}=u;
   const src=media('motion-'+key,join(inputs,'study',key+'.mp4'));
   const poster=await webp('study-'+key,1440,90);
   const count=clips.reduce((n,[_,c])=>n+c,0);
   studies.push({key,label,view,desc,metrics,src,poster,count,fast:streamAsset(key,count),angles:key==='orbit'?angles(clips):undefined});
 }
 const fast=streamAsset('feature',book.frames,true);
 if(fast)fast.alternates=['feature-720','feature-540'].map(k=>streamAsset(k,book.frames,true));
 const project={chapters,studies,streams,fast,captions:book.captions,frames:book.frames,sprite};
 const icon=asset('senna','svg',utf(join(src,'senna.svg')));
 const room=require('./studio.cjs').install({modelDir:model,asset,addIndex,icon});
 const style=['base.css','senna.css'].map(k=>utf(join(src,k))).join('\n');
 const js=['page.js','transport.js','study.js','player.js'].map(k=>utf(join(src,k))).join('\n');
 const css=asset('exhibition','css',style),code=asset('screen','js',js);
 const data=asset('catalogue','js','window.P15 = '+JSON.stringify(project)+';\n');
 const sub=asset('zh-hans','vtt',utf(join(cache,'public/Senna.zh-CN.vtt')));
 const tokens={
   SOCIAL:share,ICON:icon,CSS:css,JS:code,DATA:data,HERO:hero.files[1920],HEROSET:hero.srcset,
   CHAPTERS:chapters.map(chapterCard).join('\n'),STUDY:studies[0].poster,MBS:room.mb,
   MODES:studies.map((u,i)=>'<button type="button" aria-pressed="'+(!i)+'" data-mode="'+u.key+'">'+u.label+'</button>').join(''),
   STUDIO:interior.files[1600],STUDIOSET:interior.srcset,SUB:sub,MASTER:streams.at(-1).src,GB:(namePairs.find(f=>f.file===streams.at(-1).src).bytes/1e9).toFixed(2),FALLBACK:streams.find(q=>q.key==='1080').src
 };
 const html=utf(join(src,'index.html')).replace(/\{\{([A-Z]+)\}\}/g,(m,id)=>{
    if(!Object.hasOwn(tokens,id))throw Error(id);return String(tokens[id])
 });
 addIndex('index.html',html);
 const files=namePairs.sort((a,b)=>a.file.localeCompare(b.file,'en'));
 if(new Set(files.map(it=>it.file)).size!==files.length)throw Error('Duplicate asset');
 const bytes=files.reduce((k,f)=>k+f.bytes,0);
 const sum=files.map(({file,sha256})=>sha256+'  '+file+'\n').join('');
 const report={release,prefix:'/cinema/senna/',version:dig(sum).slice(0,16),bytes,files,home,room,catalogue:data};
 fs.writeFileSync(join(here,'release.json'),JSON.stringify(report,null,2)+'\n');
 fs.writeFileSync(join(here,'checksums.sha256'),sum);
 console.log(preview?'LOCAL PREVIEW':'RELEASE',report.version,files.length,bytes+' bytes');
}
run().catch(e=>{console.error(e);process.exit(1)});

