'use strict';
/*
 * Senna   /   P15
 * Typography, projected dimensions and intersection graphics, RGBA straight.
 * All distances on the drawing board are a half-size reference. The vector
 * paths and fonts are rasterised after setting the 2:1 transform, in UHD.
 */
const fs=require('node:fs'), path=require('node:path'), {spawn}=require('node:child_process');
const {once}=require('node:events'), {createCanvas,GlobalFonts,loadImage,Path2D}=require('@napi-rs/canvas');
const {contour}=require('./edges.cjs');
const argv=process.argv.slice(2);
function arg(k,fallback=''){
  const n=argv.indexOf('--'+k);return n<0?fallback:argv[n+1];
}
const ff=arg('ffmpeg',process.env.FFMPEG||'ffmpeg');
const work=path.resolve(arg('work','work')), home=path.resolve(__dirname,'..'), project=path.join(home,'Project');
const graphic=path.join(project,'Graphics'), folder=path.resolve(arg('folder',path.join(work,'master')));
const proof=arg('proof'), plate=arg('original'), replace=argv.includes('--replace');
const rootFonts=arg('fonts','C:/Windows/Fonts');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
const timeline=read(path.join(__dirname,'timeline.json'));
const cut=Object.fromEntries(timeline.map(s=>[s.id,s]));
const W=3840,H=2160, w=1920,h=1080;
const source=arg('shots','ALL');
const shots=['Approach','Orbit','Profile','Dihedral','Display','Seal','Rim','Disc','Suspension','Section','TwinTurbo','ValveTrain','Window','Spread','Return','Airbrake','Hero'];
for(const face of ['msyhbd.ttc','msyh.ttc','segoeui.ttf','seguisb.ttf','bahnschrift.ttf']){
  if(!GlobalFonts.registerFromPath(path.join(rootFonts,face),face.split('.')[0]))throw Error('Missing font '+face);
}
const a=createCanvas(W,H),g=a.getContext('2d');
const snow='#f6f8fa',ice='#d8e3ea',orange='#ff8439',warm='#ffad72';
const sat=v=>Math.max(0,Math.min(1,v));
const smooth=(t,a=0,b=1)=>{const u=sat((t-a)/(b-a));return u*u*(3-2*u)};
const ramp=(t,a=0,b=1)=>1-Math.pow(1-sat((t-a)/(b-a)),3);
const mix=(a,b,k)=>a+(b-a)*k;
const fade=(f,a,b,inN=9,out=9)=>smooth(f,a,a+inN)*smooth(f,b,b-out);
const local=(alpha,action)=>{
  if(!(alpha>0))return;
  g.save();g.globalAlpha*=Math.min(1,alpha);action();g.restore();
};
function radial(x,y,rx,ry,d=.58){
  g.save();g.translate(x,y);g.scale(rx,ry);
  const fill=g.createRadialGradient(0,0,.08,0,0,1);
  fill.addColorStop(0,'rgba(1,7,15,'+d+')');fill.addColorStop(.56,'rgba(1,7,15,'+d*.47+')');fill.addColorStop(1,'rgba(1,7,15,0)');
  g.fillStyle=fill;g.fillRect(-1,-1,2,2);g.restore();
}
function word(str,x,y,size,font='msyh',spacing=0,align='left',ink=snow,depth=.33){
  g.save();g.font=size+'px '+font;g.textAlign='left';g.textBaseline='alphabetic';
  g.fillStyle=ink;
  if(depth){g.shadowColor='rgba(0,5,12,'+depth+')';g.shadowBlur=7;g.shadowOffsetY=1.6;}
  const glyphs=[...str],widths=glyphs.map(z=>g.measureText(z).width);
  const full=widths.reduce((s,m)=>s+m,0)+(glyphs.length-1)*spacing;
  x-=align==='center'?full*.5:align==='right'?full:0;
  for(let i=0;i<glyphs.length;i++){g.fillText(glyphs[i],x,y);x+=widths[i]+spacing}
  g.restore();return full;
}
function pathline(points,t=1,color=snow,width=1.25){
  const p=points;let run=0,l=[];
  for(let i=1;i<p.length;i++){
    const r=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);run+=r;l.push(r)
  }
  let left=sat(t)*run;if(!left)return;
  g.save();g.beginPath();g.moveTo(...p[0]);
  for(let i=1;i<p.length;i++){
    const k=sat(left/Math.max(1e-5,l[i-1]));
    g.lineTo(mix(p[i-1][0],p[i][0],k),mix(p[i-1][1],p[i][1],k));
    left-=l[i-1];if(left<=0)break;
  }
  g.lineCap='round';g.lineJoin='round';g.strokeStyle='rgba(0,6,12,.41)';g.lineWidth=width+1.6;g.stroke();
  g.strokeStyle=color;g.lineWidth=width;g.stroke();g.restore();
}
function dot(x,y,progress){
  local(sat(progress*1.65),()=>{
    g.save();g.translate(x,y);g.scale(progress,progress);
    g.beginPath();g.arc(0,0,8.6,0,Math.PI*2);g.fillStyle='rgba(7,12,18,.63)';g.fill();
    g.lineWidth=1.3;g.strokeStyle=snow;g.stroke();
    g.beginPath();g.arc(0,0,4.2,0,Math.PI*2);g.fillStyle=orange;g.fill();g.restore()
  })
}
function marker(p,k){
  if(!p.markers[k])throw Error('Unknown marker '+k);
  let [x,y,z]=p.markers[k];if(z<=0)throw Error('Behind lens '+k);
  return [x*w,y*h]
}
// Blender world space to projected sensor. Horizontal fit, 36 mm gate.
function projectCar(p,mm){
  const [x,y,z]=mm.map((v,i)=>(v-[2371.5,0,0][i])*.001-p.eye[i]);
  const [A,B,C]=p.target, c=Math.cos,s=Math.sin;
  const a=c(C)*x+s(C)*y,b=-s(C)*x+c(C)*y,d=c(B)*a-s(B)*z,e=s(B)*a+c(B)*z;
  const vy=c(A)*b+s(A)*e,vz=s(A)*b-c(A)*e,m=p.lens*w/(36*vz);
  return [w/2+m*d,h/2-m*vy];
}
function note(f,a,b,point,x,y,cn,en,align='left',size=37,shade=.46){
  const alpha=fade(f,a,b,6,8);if(!alpha)return;
  const sign=align==='left'?1:-1;
  const [u,v]=point;
  const length=Math.max((size+3)*[...cn].length,Math.min(327,(en.length*13.87)));
  const stop=x+sign*(length+12),sweep=Math.min(119,Math.abs(v-y)*.46);
  const elbow=stop+sign*sweep;
  const k=sign*(u-elbow);
  const t=ramp(f,a+1,a+19);
  local(alpha,()=>{
    const line=[[u,v],[k<0?u+(stop-u)*.46:elbow,y],[x,y]];
    pathline(line,t,'rgba(243,247,250,.96)',1.51);
    dot(u,v,ramp(f,a,a+8));
    local(smooth(f,a+4,a+14),()=>{
      const pos=y+8*(1-ramp(f,a+4,a+19));
      radial(x+sign*length*.47,y-21,length*.88+116,167,shade);
      word(cn,x,pos-17,size,'msyhbd',2.2,align);
      word(en,x,pos+34,19,'seguisb',2.3,align,ice);
      pathline([[x,y],[x+sign*37,y]],ramp(f,a+4,a+19),orange,3.2);
    })
  });
}
function caption(f,a,b,x,y,one,two,align='left'){
  const sign=align==='left'?1:-1,move=1-ramp(f,a,a+22);
  local(fade(f,a,b,11,11),()=>{
    radial(x+sign*117,y-27,349,187,.46);
    pathline([[x,y-47],[x+sign*30,y-47]],ramp(f,a,a+18),orange,3);
    word(one,x+sign*5*move,y+10*move,36,'msyhbd',2.4,align);
    word(two,x+sign*13*move,y+40+13*move,19,'seguisb',2.7,align,ice);
  });
}
function digits(str,x,y,size,ink,justify='left'){
  const adv=size*.576,dot=size*.225;
  let cur=x-(justify==='right'?[...str].reduce((n,c)=>n+(c==='.'?dot:adv),0):0);
  for(const c of str){
    const u=c==='.'?dot:adv;
    word(c,cur+u/2,y,size,'bahnschrift',0,'center',ink);cur+=u;
  }
  return cur;
}
function title(f){
  // Original custom-drawn capitals. Both end slits follow the side intake.
  const forms=[
    'M110 0H21Q0 0 0 19Q0 37 21 37H87Q95 37 95 44Q95 51 87 51H0V62H87Q109 62 109 44Q109 26 87 26H21Q14 26 14 19Q14 11 21 11H104Z',
    'M0 0H96L90 11H0ZM0 26H86L81 36H14V51H96L90 62H0Z',
    'M0 62V0H15L93 47V0H106V62H91L13 15V62Z',
    'M0 62V0H15L93 47V0H106V62H91L13 15V62Z',
    'M-2 62L47 0H65L113 62H96L56 10L15 62ZM36 46H75L83 56H28Z'
  ];
  const v=ramp(f,23,101),scale=1.23+.031*v;
  local(smooth(f,21,51),()=>{
    g.save();g.translate(960,149+12*(1-v));g.scale(scale,scale);
    g.transform(1,0,-.187,1,0,0);g.translate(-342,-31);
    const paint=g.createLinearGradient(0,0,0,62);
    paint.addColorStop(0,'#c9d5dc');paint.addColorStop(.66,'#ffffff');paint.addColorStop(1,'#e6e9ed');
    g.fillStyle=paint;
    const offsets=[0,150,286,432,575];
    forms.forEach((outline,i)=>local(smooth(f,19+i*3,51+i*3),()=>{
      g.translate(offsets[i]+(i-2)*4*(1-v),0);g.fill(new Path2D(outline));
    }));g.restore();
  });
  local(smooth(f,39,72),()=>{
    word('McLAREN',960,73,20,'seguisb',6.5,'center',ice);
    word('迈凯伦塞纳',960,253+13*(1-ramp(f,39,78)),29,'msyh',10,'center');
    pathline([[811,241],[846,241]],v,orange,2.3);pathline([[1109,241],[1074,241]],v,orange,2.3);
  });
}

function dimension(p,f,n){
  const l=projectCar(p,[1214,-946,319]),r=projectCar(p,[3884,-968,332]);
  const a=43,b=109,y=858;
  local(fade(f,a,b,7,9),()=>{
    const k=ramp(f,a,a+18),mid=(r[0]+l[0])/2;
    const grad=g.createLinearGradient(0,731,0,1033);
    grad.addColorStop(0,'rgba(0,7,19,0)');grad.addColorStop(.48,'rgba(0,6,15,.46)');grad.addColorStop(1,'rgba(0,7,19,0)');
    g.fillStyle=grad;g.fillRect(0,731,w,302);
    for(const [u,v] of [l,r]){
      const dir=mid>u?1:-1;
      pathline([[u,v+14],[u,y+15]],k,'rgba(236,244,249,.73)',1.15);
      pathline([[u-6,y+11],[u+6,y-11]],k,orange,3);
      pathline([[u,y],[mid-148*dir,y]],ramp(f,a+4,a+19),snow,1.15);
      dot(u,v,k);
    }
    local(smooth(f,a+7,a+15),()=>{
      word('轴距',mid-98,y+10,24,'msyh',1,'center',ice);
      word('2,670',mid-1,y+13,40,'seguisb',1,'center');
      word('mm',mid+93,y+11,24,'segoeui',.7,'center',ice);
    })
  });
}
function frontWheel(f,p){
  const labels=[
    ['tyre','轮胎','TYRE',.14],['alloy','锻造轮圈','FORGED WHEEL',.388],
    ['disk','制动盘','BRAKE DISC',.683],['brake','制动卡钳','CALIPER',.871]
  ];
  labels.forEach(([id,cn,en,u],i)=>{
    const t=f-51-i*3,k=ramp(t,0,16);
    local(fade(t,0,81-i*4,8,10),()=>{
      const [x,y]=marker(p,id),px=u*w,py=151;
      radial(px,103,208,141,.43);
      pathline([[x,y],[x,y-32],[px,py+15],[px,py]],k,'rgba(243,247,250,.93)',1.24);
      dot(x,y,ramp(t,0,9));
      local(smooth(t,3,12),()=>{
        word(cn,px,97+(1-k)*12,36,'msyhbd',2,'center');
        word(en,px,132+(1-k)*12,19,'seguisb',2.35,'center',ice);
        pathline([[px-12,py],[px+12,py]],k,orange,3.1);
      });
    })
  })
}
function section(f,n){
  const t=f/(n-1);
  let y=Math.round(-1091+735*smooth(t,.022,.392)+356*smooth(t,.452,.86));
  local(fade(f,0,n-2,12,12),()=>{
    const k=ramp(f,0,26),x=115;
    radial(x+88,156,387,243,.61);
    word('车身纵剖',x,134,36,'msyhbd',2.6);
    word('Y',x,184,25,'seguisb',0,'left',warm);
    if(y<0)word('−',x+32,184,28,'seguisb');
    digits(''+Math.abs(y),x+139,186,35,snow,'right');
    word('mm',x+153,184,22,'segoeui',1,'left',ice);
    pathline([[x,214],[x+219,214]],k,'rgba(229,241,250,.63)',1.5);
    for(let j=0;j<11;j++){
      const xx=x+21.9*j;
      pathline([[xx,209],[xx,j%5===0?223:217]],k,'rgba(225,236,240,.8)',1.14);
    }
    const p=x+219*k*sat((1091+y)/1091);
    pathline([[p,203],[p,226]],k,orange,4.3);
  })
}
function ratio(f){
  local(fade(f,2,106,11,9),()=>{
    const x=111,y=138,t=f/108;
    radial(x+86,y+75,362,266,.55);
    word('配气机构',x,y,34,'msyhbd',1.85);
    pathline([[x,y+23],[x+259,y+23]],ramp(f,3,20),'rgba(222,237,245,.73)',1.1);
    pathline([[x,y+23],[x+29,y+23]],ramp(f,3,20),orange,3.);
    for(let [label,off,j] of [['曲轴',72,720],['凸轮轴',121,360]]){
      word(label,x,y+off,25,'msyh',1.4);
      digits(''+Math.round(t*j),x+215,y+off,36,snow,'right');
      word('°',x+220,y+off-3,31,'segoeui',0,'left',warm);
    }
    word('2 : 1',x+259,y-1,25,'bahnschrift',1.2,'right',ice);
  });
}
function paint(id,f,p,stem){
  const n=cut[id].n;
  g.resetTransform();g.clearRect(0,0,W,H);
  if(id==='Section'||id==='Window'){
    let file=stem+'.edges';
    if(!fs.existsSync(file))file=path.join(__dirname,'Data','Contours',path.basename(file));
    contour(g,file,id==='Section'?.97:.92,id==='Section'?2.58:2.17);
  }
  g.save();g.scale(2,2);
  const pt=k=>marker(p,k);
  switch(id){
    case 'Approach':
      local(fade(f,4,91,15,14),()=>{
        const k=ramp(f,4,34);
        radial(236,146,381,215,.25);
        word('McLAREN',114,114+9*(1-k),20,'seguisb',5.5,'left',ice);
        pathline([[270,106],[304,106]],k,orange,2.5);
        word('P15',320,114+9*(1-k),22,'bahnschrift',2,'left',ice);
        word('迈凯伦塞纳',111,187+16*(1-k),52,'msyhbd',5.4);
      });break;
    case 'Orbit':
      note(f,50,127,pt('inlet'),112,865,'侧进气口','SIDE INTAKE');break;
    case 'Profile':dimension(p,f,n);break;
    case 'Dihedral':note(f,5,92,pt('hinge'),112,207,'双面角车门','DIHEDRAL DOOR');break;
    case 'Display':note(f,1,53,pt('display'),1807,177,'翻转式仪表','FOLDING DISPLAY','right',33);break;
    case 'Seal':note(f,8,89,pt('lock'),1810,763,'中央锁止','CENTRE LOCK','right');break;
    case 'Rim':frontWheel(f,p);break;
    case 'Disc':note(f,0,48,pt('disc'),112,210,'碳陶制动盘','CARBON CERAMIC','left',32);break;
    case 'Suspension':note(f,0,60,pt('damper'),1808,207,'减振器','DAMPER','right');break;
    case 'Section':section(f,n);break;
    case 'TwinTurbo':caption(f,2,71,112,183,'双涡轮增压','V8   /   TWIN TURBO');break;
    case 'ValveTrain':ratio(f);break;
    case 'Window':
      note(f,7,114,pt('wrist'),1808,199,'活塞销','PISTON PIN','right',37,.68);
      local(fade(f,10,115,12,11),()=>{
        radial(243,826,421,223,.82);
        for(let [y,label,value] of [[811,'缸径','93'],[874,'行程','73.5']]){
          word(label,113,y,27,'msyh',2.);
          digits(value,308,y+2,41,snow,'right');
          word('mm',325,y,22,'segoeui',1.2,'left',snow,.68);
        }
        pathline([[113,749],[147,749]],ramp(f,8,25),orange,3);
      });break;
    case 'Spread':
      local(fade(f,2,94,12,12),()=>{
        radial(221,155,394,252,.48);
        word('动力总成分解',111,136,37,'msyhbd',2.);
        pathline([[114,163],[385,163]],ramp(f,3,23),ice,1.23);
        pathline([[114,163],[153,163]],ramp(f,3,23),orange,3.2);
        word('53',112,218,40,'seguisb',1.);
        word('组',173,215,23,'msyh',0,'left',ice);
        word('3,499',227,218,39,'seguisb',.4);
        word('对象',339,215,23,'msyh',2.,'left',ice);
      });
      note(f,96,n+11,pt('rotor'),115,869,'曲柄连杆机构','CRANK ASSEMBLY');break;
    case 'Return':
      note(f,-76,55,pt('rotor'),115,869,'曲柄连杆机构','CRANK ASSEMBLY');
      note(f,71,159,pt('box'),115,872,'变速箱','GEARBOX');break;
    case 'Airbrake':
      note(f,0,n,pt('flap'),1808,154,'空气制动','AIRBRAKE','right');break;
    case 'Hero':title(f);break;
  }
  g.restore();
}
function movie(filepath){
  return spawn(ff,['-hide_banner','-loglevel','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgba',
    '-video_size',W+'x'+H,'-framerate','30','-i','pipe:0','-threads','2','-an','-c:v','qtrle','-pix_fmt','argb',
    '-video_track_timescale','90000','-movflags','+faststart',filepath],{stdio:['pipe','ignore','inherit'],windowsHide:true});
}
function getTracks(id){
  for(let d of [folder,path.join(work,'tracks'),path.join(project,'Scenes'),path.join(__dirname,'Data','Tracks')]){
    const file=path.join(d,id+'.json');
    if(fs.existsSync(file))return read(file);
  }
}
function pad(n,size=4){return (''+n).padStart(size,'0')}
async function run(id){
  if(!shots.includes(id))throw Error('No graphics for '+id);
  const spec=cut[id],n=spec.n,tracks=getTracks(id);
  const final=path.join(graphic,id+'.mov'),tmp=path.join(graphic,id+'.working.mov');
  if(!proof&&fs.existsSync(final)&&!replace)return;
  let proc,exited;
  if(!proof){
    proc=movie(tmp);exited=once(proc,'close');
    proc.stdin.on('error',e=>{console.error(e);process.exit(2)});
  }
  const frames=proof?proof.split(',').map(Number):Array.from({length:n},(_,i)=>i);
  for(const f of frames){
    const stem=path.join(folder,id+'_'+pad(f));
    const p=fs.existsSync(stem+'.json')?read(stem+'.json'):tracks?.[f];
    if(!p)throw Error('Missing track '+id+' '+f);
    paint(id,f,p,stem);
    if(proof){
      const q=path.join(work,'type');fs.mkdirSync(q,{recursive:true});
      const prefix=path.join(q,id+'_'+pad(f));
      if(argv.includes('--alpha'))fs.writeFileSync(prefix+'.png',a.toBuffer('image/png'));
      let file=stem+'.png';
      if(plate&&'from' in spec)file=path.join(plate,pad(spec.from+f,5)+'.png');
      const pic=await loadImage(file);
      const out=createCanvas(1920,1080),ctx=out.getContext('2d');
      ctx.imageSmoothingQuality='high';ctx.drawImage(pic,0,0,w,h);ctx.drawImage(a,0,0,w,h);
      fs.writeFileSync(prefix+'.jpg',out.toBuffer('image/jpeg',97));
    } else {
      const pix=g.getImageData(0,0,W,H).data;
      if(!proc.stdin.write(Buffer.from(pix.buffer,pix.byteOffset,pix.byteLength)))await once(proc.stdin,'drain');
      if(f%30===0)console.log(id,f,n);
    }
  }
  if(proc){
    proc.stdin.end();let [status]=await exited;
    if(status!==0)throw Error('qtrle '+id+' status '+status);
    const head=Buffer.alloc(32768),fd=fs.openSync(tmp,'r');fs.readSync(fd,head);fs.closeSync(fd);
    if(head.readUInt32BE(head.indexOf('stsz')+12)!==n||head.readUInt32BE(head.indexOf('stts')+16)!==3000)throw Error('Invalid timing '+id);
    fs.renameSync(tmp,final);console.log('COMPOSITE',id,fs.statSync(final).size);
  }
}
async function main(){
  fs.mkdirSync(graphic,{recursive:true});
  fs.writeFileSync(path.join(graphic,'index.json'),JSON.stringify(shots,null,2)+'\n');
  if(argv.includes('--index'))return;
  for(const id of (source==='ALL'?shots:source.split(',')))await run(id);
}
main().catch(e=>{console.error(e);process.exit(1)});

