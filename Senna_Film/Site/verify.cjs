'use strict';
// Check the exact allow-list before staging any files. No network access.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createHash}=require('node:crypto'),{execFileSync}=require('node:child_process');
const sharp=require('sharp');
const {join,resolve}=path;
const preview=process.argv.includes('--preview'),full=process.argv.includes('--decode');
const dest=resolve(process.env.SENNA_DEST||join(__dirname,'../../output/senna'),preview?'preview':'.');
const film=resolve(process.env.SENNA_FILM||join(__dirname,'..'));
const dir=join(dest,'site');
const utf=f=>fs.readFileSync(f,'utf8').replace(/^\ufeff/,'');
const read=f=>JSON.parse(utf(f));
const reg=read(join(dest,'release.json'));
const spec=read(join(__dirname,'selection.json'));
const cache=resolve(process.env.SENNA_WEB||join(__dirname,'../../output/senna/cache'));
const book=read(join(cache,'public/captions.json'));
const unique=new Map(reg.files.map(r=>[r.file,r]));
const digest=b=>createHash('sha256').update(b).digest('hex');
const ff=process.env.FFMPEG||'ffmpeg',fp=process.env.FFPROBE||'ffprobe';
const run=(exe,args)=>execFileSync(exe,args.map(String),{encoding:'utf8',windowsHide:true}).trim();
const checked=[],started=Date.now();
function hash(file){
 const buf=Buffer.allocUnsafe(1<<20),h=createHash('sha256'),fd=fs.openSync(file,'r');
 try{for(;;){const n=fs.readSync(fd,buf,0,buf.length);if(!n)break;h.update(buf.subarray(0,n))}}finally{fs.closeSync(fd)}
 return h.digest('hex');
}
function present(rel) {
 assert.equal(typeof rel,'string');
 assert(unique.has(rel),'Unlisted asset '+rel);
 return join(dir,rel)
}
function jsonCatalogue(){
 const src=utf(present(reg.catalogue));
 assert(src.startsWith('window.P15 = ')&&src.endsWith(';\n'));
 return JSON.parse(src.slice(13,-2));
}
async function validate(){
 assert.equal(reg.release,!preview);assert.equal(reg.prefix,'/cinema/senna/');
 assert.equal(reg.files.length,unique.size);assert.equal(reg.files.length,preview?49:59);
 assert.equal(reg.bytes,reg.files.reduce((a,b)=>a+b.bytes,0));
 const sha=reg.files.map(f=>f.sha256+'  '+f.file+'\n').join('');
 assert.equal(sha,utf(join(dest,'checksums.sha256')));
 assert.equal(reg.version,digest(sha).slice(0,16));
 const files=reg.files.filter(f=>f.file.startsWith('files/'));
 assert.equal(files.length,preview?47:57);
 for(const {file,bytes,sha256} of reg.files){
   const p=present(file);
   if(file.endsWith('.html'))assert(['index.html','studio/index.html'].includes(file));
   else{
     const m=/^files\/[a-z0-9-]+\.([0-9a-f]{16})\.(bin|vtt|webp|svg|mp4|jpg|css|js)$/.exec(file);
     assert(m,file);assert.equal(m[1],sha256.slice(0,16))
   }
   const info=fs.lstatSync(p);
   assert(info.isFile()&&info.size===bytes&&bytes>0,file);
   assert.equal(hash(p),sha256,file);
   if(/\.(webp|jpg)$/.test(file)){
      const {width:w,height:h}=await sharp(p).metadata();
      const want=file.includes('scrub.')?2304:file.includes('.jpg')?1600:Number(/-w(\d+)/.exec(file)[1]);
      if(!preview){assert.equal(w,want,file);assert.equal(w*9,h*16,file)}
   }
   if(/\.(html|js|css|vtt|svg)$/.test(file)){
      const s=utf(p);
      assert(!/\.codex[\\/]|C:[\\/]{1,2}Users[\\/]|file:\/\/\/|\.cache[\\/]astra|__PAYLOAD__|BEGIN (OPENSSH |RSA )?PRIVATE KEY/i.test(s),file);
      if(file.endsWith('html')){
         assert.equal(s.includes('name="build" content="draft"'),preview);
         assert(!/<script(?![^>]*\bsrc=)/i.test(s));
      }
      for(const m of s.matchAll(/files\/[a-z0-9-]+\.[0-9a-f]{16}\.[a-z0-9]+/g))present(m[0]);
   }
 }
 for(const name of ['index.html','studio/index.html',...Object.values(reg.home)])present(name);
 assert.equal(unique.get(reg.room.name).bytes,reg.room.bytes);
 assert.equal(unique.get(reg.room.name).sha256,reg.room.sha256);
 const roomFile=present(reg.room.name);
 const unpacked=await new Promise((ok,fail)=>{
    let size=0;const input=fs.createReadStream(roomFile);input.on('error',fail);
    input.pipe(require('node:zlib').createGunzip()).on('error',fail).on('data',chunk=>{
      if(size===0)assert.equal(chunk.readUInt32LE(0),0x46546c67);
      size+=chunk.length
    }).on('end',()=>ok(size))
 });
 assert.equal(unpacked,reg.room.unpacked);
 const proj=jsonCatalogue();
 assert.equal(proj.frames,3240);assert.equal(proj.chapters.length,10);assert.equal(proj.studies.length,7);
 assert.equal(proj.captions.length,35);assert.deepEqual(proj.captions,book.captions);
 assert.equal(proj.chapters[0].title,'从链轮到灯光');
 assert.deepEqual(proj.chapters.map(r=>r.frame),book.chapters.map(r=>r[0]));
 assert.deepEqual(proj.streams.map(r=>r.key),['540','720','1080','2160','2161']);
 assert.equal(proj.studies[0].angles.length,540);
 assert(Math.abs(proj.studies[0].angles.at(-1)-360)<1);
 const sub=files.find(f=>f.file.endsWith('.vtt'));
 assert.equal(utf(present(sub.file)),utf(join(cache,'public/Senna.zh-CN.vtt')));
 present(proj.sprite);
 for(const chap of proj.chapters)present(chap.pic);
 let adigest;
 for(const s of proj.streams){
   const p=present(s.src);
   if(!preview){
     const n=Number(s.key),master=n===2161;
     if(master)assert.equal(unique.get(s.src).sha256,hash(join(cache,'public/Senna_4K.mp4')));
     checkVideo(p,Math.min(2160,n),3240,true);
     const audio=run(ff,['-v','error','-nostdin','-i',p,'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-']);
     if(!adigest)adigest=audio;
     assert.equal(audio,adigest);
   }
 }
 for(let i=0;i<proj.studies.length;i++){
    const s=proj.studies[i],p=present(s.src);present(s.poster);
    assert.equal(s.key,spec.studies[i].key);
    assert.equal(s.count,spec.studies[i].clips.reduce((a,b)=>a+b[1],0));
    if(!preview)checkVideo(p,1080,s.count,false)
 }
 if(!preview){
   const {indexMP4}=require('./fragments.cjs');
   const {alternates,...feature}=proj.fast;
   let cadence;
   assert.equal(alternates.length,2);
   for(const opt of alternates){
     assert.deepEqual(opt.ranges.map(e=>e[0]),feature.ranges.map(e=>e[0]));
     assert.equal(opt.type,feature.type);
   }
   for(const [s,n,sound,h] of [[feature,3240,true,1080],[alternates[0],3240,true,720],[alternates[1],3240,true,540],...proj.studies.map(t=>[t.fast,t.count,false,1080])]){
     const p=present(s.src);
     assert.deepEqual(s,{src:s.src,...indexMP4(p,n,sound)});
     checkVideo(p,h,n,sound,true);
     if(sound){
       const a=run(ff,['-v','error','-nostdin','-i',p,'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-']);
       assert.equal(a,adigest);
       const packets=JSON.parse(execFileSync(fp,['-v','error','-select_streams','a:0','-show_entries','packet=pos,pts,size,duration','-of','json',p],{encoding:'utf8',windowsHide:true,maxBuffer:8<<20})).packets;
       const audioFrames=packets.map(x=>[s.ranges.findLastIndex(r=>r[1]<=Number(x.pos)),x.pts,x.size,x.duration]);
       if(cadence)assert.deepEqual(audioFrames,cadence,'Audio packet grouping differs across tiers');
       else cadence=audioFrames;
     }
   }
   const html=utf(join(dir,'index.html'));
   assert.ok(html.includes('href="'+proj.streams.at(-1).src+'" download="Senna_4K.mp4"'));
   assert.ok(html.includes('href="'+sub.file+'" download="Senna.zh-CN.vtt"'));
 }
 const audit={release:!preview,version:reg.version,checkedUTC:new Date().toISOString(),bytes:reg.bytes,files:reg.files.length,decoded:!preview&&full,streams:checked,audio:adigest};
 fs.writeFileSync(join(dest,'verification.json'),JSON.stringify(audit,null,2)+'\n');
 console.log('Verified',reg.version,reg.files.length,'assets,',checked.length,'videos in',((Date.now()-started)/1000).toFixed(1),'s');
}
function checkVideo(p,height,n,sound,fragmented=false){
 const meta=JSON.parse(run(fp,['-v','error','-show_streams','-show_chapters','-of','json',p]));
 const video=meta.streams.filter(s=>s.codec_type==='video');
 assert.equal(video.length,1);
 const v=video[0];
 assert.equal(v.codec_name,'h264');assert.equal(v.width,height*16/9);assert.equal(v.height,height);
 assert.equal(v.pix_fmt,'yuv420p');assert.equal(v.avg_frame_rate,'30/1');assert.equal(v.r_frame_rate,'30/1');
 assert.equal(v.color_range,'tv');assert.equal(v.color_space,'bt709');assert.equal(v.color_primaries,'bt709');assert.equal(v.color_transfer,'bt709');
 if(!fragmented)assert.equal(Number(v.nb_frames),n);assert.ok(Math.abs(Number(v.duration)-n/30)<.001);
 assert(Math.abs(Number(v.start_time))<.001);
 const audio=meta.streams.filter(s=>s.codec_type==='audio');
 assert.equal(audio.length,sound?1:0);
 if(sound){
   const a=audio[0];assert.equal(a.codec_name,'aac');assert.equal(a.sample_rate,'48000');assert.equal(a.channels,2);
   assert(Math.abs(+a.duration-n/30)<.023);
   if(!fragmented)assert.deepEqual(meta.chapters.map(x=>Math.round(+x.start_time*30)),book.chapters.map(x=>x[0]));
 }
 const f=fs.openSync(p,'r'),head=Buffer.alloc(256);
 try{fs.readSync(f,head,0,head.length,0)}finally{fs.closeSync(f)}
 assert(head.indexOf('moov')>0&&head.indexOf('mdat')<0,'Fast-start header '+p);
 if(full)run(ff,['-v','error','-nostdin','-xerror','-threads','3','-i',p,'-map','0:v:0','-map','0:a?','-f','null','-']);
 checked.push({file:path.basename(p),height,n,sound,fragmented,bitrate:Number(v.bit_rate)});
 console.log('Checked',path.basename(p),n);
}
validate().catch(e=>{console.error(e);process.exitCode=1});
