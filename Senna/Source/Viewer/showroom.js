import * as THREE from 'three';
import {inspectorUI} from './picking.js';
import {prepareStudy} from './powertrain.js';
import {makeBench} from './bench.js';
import {rememberFinish, makeSnapshot} from './pose.js';
let inspect=null,bench=null,surfaceData=null,writing=false;
import {wheelSurface} from './contact.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const $=id=>document.getElementById(id);
const room=$('room'), loading=$('wait');
const vec=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const vWorld=([x,y,z])=>vec((x-2371.5)*.001,z*.001,-y*.001);
const {clamp,degToRad,radToDeg,lerp}=THREE.MathUtils;
const pi=Math.PI;
const motionOK=!matchMedia('(prefers-reduced-motion: reduce)').matches;
const views=[
 ['hero','外观',[-4070,-5360,1860],[2170,0,568],54],
 ['side','侧面',[2371,-12600,784],[2371,0,600],75],
 ['rear','车尾',[8760,-5230,2040],[2570,0,585],54.5],
 ['top','俯视',[2371,-.4,10750],[2371,0,0],67],
 ['inside','座舱',[2576,-117,916],[1764,-141,628],21,'inside'],
 ['base','底盘',[8200,-4780,2980],[2460,0,493],52,'base'],
 ['motor','引擎',[5060,-1750,1510],[3560,-12,501],34.5,'motor'],
 ['innards','曲轴',[1855,-422,777],[3340,6,413],42,'internal'],
 ['split','整车分解',[-5060,-14330,8400],[2290,0,1110],54,'separate'],
 ['spinHub','左前轮组',[3690,-2745,1310],[1256,-1380,319],50,'hub'],
 ['disc','前制动器',[430,-2180,695],[1214,-891,325],56,'disc'],
 ['rcc','左前悬架',[2774,-1410,861],[1214,-579,374],50,'rcc'],
 ['monocoque','驾驶舱总成',[3650,-3610,2760],[2055,-41,550],42,'tub'],
 ['cell','碳纤维单体壳',[-437,-2930,2420],[1904,0,576],43,'cell'],
 ['longsection','整车剖视',[1595,-8020,2631],[2360,0,588],51,'section'],
 ['cutmotor','引擎剖视',[2840,-2610,1097],[3535,0,487],42,'motorSection'],
 ['shortBlock','缸体与活塞',[3715,-937,1375],[3240,-6,357],38.5,'block'],
 ['head','左列缸盖',[3480,-765,1320],[3241,-191,545],39.1,'head'],
 ['strip','V8 总成分解',[10847,-2235,5740],[3412,38,691],48.5,'strip'],
 ['central','V8 核心分解',[-3310,-2294,2265],[3220,-46,415],48.8,'central'],
 ['rim','前轮',[336,-2545,618],[1214,-827,325],52],
 ['pilot','驾驶位',[2465,-356,922],[1820,-356,623],23,'inside'],
 ['exhaust','排气',[5380,-571,1102],[4390,0,744],57],
 ['air','尾翼',[5290,-2120,1425],[4365,-247,1010],46],
 ['front','车头',[-4890,-23,1080],[1280,0,570],63],
 ['lower','车底',[2371,-.4,-10400],[2371,0,90],66,'under'],
 ['cup','加油口',[3575,-1690,1350],[3006,-550,940],62],
 ['bay','前检修舱',[1629,-1490,1630],[636,0,677],46],
 ['oil','机油口',[3371,-865,1551],[3815,0,918],56],
 ['cool','冷却液口',[3575,1690,1350],[3006,550,940],62],
];
const colors=[
 ['炽橙','#ff5d0a','#0570fa'],['远海蓝','#1266dc','#ff5815'],['珍珠白','#faf8ec','#fb4e09'],
 ['钛银','#939ea6','#ff5e16'],['曜石黑','#212630','#f0282d'],['柠檬黄绿','#c2e82a','#1460ed']
];
const toButton=(into,txt,cb,className='')=>{
 const b=document.createElement('button');
 if(className)b.className=className;
 b.textContent=txt;b.addEventListener('click',cb);into.appendChild(b);return b;
};
let toastT;
function tip(str){clearTimeout(toastT);$('toast').textContent=str;$('toast').classList.add('on');toastT=setTimeout(()=>$('toast').classList.remove('on'),2090)}
const actuators=['Door.L','Door.R','Steer','Aero','Airbrake','Race','Roll','Display','FrontService','OilService','Fuel','Coolant'];
const empty=()=>Object.fromEntries(actuators.map(k=>[k,0]));
const values=empty(),target=empty(),buttons={},sliders={},cams={},paints=[];
let renderer,camera,scene,controls,body,studio,rimLight,keyLight,fillLight,dashLight,plane,shadow,isolatedShadow;
const wheelSurfaces=[],travelLimit=3600;
let lastTravel=NaN;
function rollTyres(distance){
 if(distance===lastTravel)return;
 for(const update of wheelSurfaces)update(distance);
 lastTravel=distance;
}
const carriers=[],rackLinks=[],rideLinks=[],systems=['split','spinHub','disc','monocoque','rcc','cell','longsection','cutmotor','shortBlock','head','strip','central'];
const driveMode=()=>mode==='internal'||mode==='block'||mode==='head';
let study,focusUnit=null;
const powerStudy=()=>mode==='strip'||mode==='central';
const separated=()=>mode==='separate'||mode==='hub'||powerStudy();
let amount=0,spreadTo=0;
let cycleMixer=null,cycleClip=null,cycleSpin=motionOK,cycleAngle=0;
let running=false,night=false,lamps=true,choice=0,drag=false,changed=true,settled=false,last=0;
let selected=views[0],mode='',tween=null,focusScale=1,curScale=1,orbitScale=1;
let width=0,height=0,yaw=0,pitch=0,lookZoom=1,dragEye=null;
const matDB=new Set(),skins=[],axes=[],parts=[];
function invalidate(){changed=true}
function envTexture() {
 // Panoramic float environment generated from broad studio sources in azimuth and elevation.
 const W=1024,H=512,tau=2*pi,buf=new Float32Array(W*H*4);
 const boxes=[
  [.11,.83,1.15,.265,4.1,1,.98,.95],[1.53,.56,1.01,.115,10,.89,.963,1],
  [-1.46,.57,1.33,.18,13,.788,.88,1],[2.9,.43,.50,.193,2.85,1,.93,.875],
  [1.63,.13,1.06,.056,1.24,.904,.973,1],[-1.84,.11,.86,.11,1.4,.971,.978,1],
  [-.13,.36,.64,.20,2.8,1,.927,.822],[2.42,.20,.056,.31,2.9,.917,.98,1],
  [-.75,.39,.075,.47,4.,.855,.913,1],[1.27,1.32,2.13,.24,2.7,.94,.965,1]
 ];
 for(let y=0;y<H;y++){
  const el=(y/H-.5)*pi;
  const base=el<-.035?.165+.19*Math.min(1,-el*2.5):.132+.082*Math.cos(el*3.25);
  for(let x=0;x<W;x++){
   const a=(x/W-.5)*tau,i=(y*W+x)*4;
   let r=.954*base,g=.993*base,b=1.104*base;
   for(const [u,v,w,h,k,red,green,blue] of boxes){
      const du=Math.abs(a-u),xx=Math.min(du,tau-du)/w,yy=Math.abs(el-v)/h;
      if(xx>1.05||yy>1.1)continue;
      const p=k*Math.min(1,Math.max(0,1.04-xx)*6.25)*Math.min(1,Math.max(0,1.-yy)*2.4);
      r+=p*red;g+=p*green;b+=p*blue;
   }
   buf[i]=r;buf[i+1]=g;buf[i+2]=b;buf[i+3]=1;
  }
 }
 const m=new THREE.DataTexture(buf,W,H,THREE.RGBAFormat,THREE.FloatType);
 m.mapping=THREE.EquirectangularReflectionMapping;
 m.needsUpdate=true;
 const pm=new THREE.PMREMGenerator(renderer),rt=pm.fromEquirectangular(m);
 m.dispose();pm.dispose();return rt;
}
function shadeMap(engine=false) {
 // Analytic penumbra from the footprint, with four separate contact patches.
 const w=1024,h=512,rgba=new Uint8Array(w*h*4);
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
  const x=(i/w-.5)*7,z=(j/h-.5)*3.5;let s=0;
  if(engine){s=.61*Math.exp(-((x/.94)**2+(z/.62)**2))+.22*Math.exp(-((x/1.35)**4+(z/.84)**4))}
  else{
   s=.485*Math.exp(-((x/2.32)**4+(z/1.09)**4))+.447*Math.exp(-((x/2.181)**8+(z/.867)**6));
   for(const u of [-1.1575,1.5125])for(const v of [-.82,.82]){
     s+=.9*Math.exp(-(((x-u)/.186)**2+((z-v)/.131)**2))+.295*Math.exp(-(((x-u)/.375)**2+((z-v)/.153)**2));
   }
  }
  const k=(j*w+i)*4;rgba[k]=6;rgba[k+1]=10;rgba[k+2]=15;rgba[k+3]=Math.min(250,255*s)
 }
 const m=new THREE.DataTexture(rgba,w,h);m.needsUpdate=true;m.magFilter=THREE.LinearFilter;m.minFilter=THREE.LinearMipmapLinearFilter;m.generateMipmaps=true;
 const q=new THREE.Mesh(new THREE.PlaneGeometry(7,3.5),new THREE.MeshBasicMaterial({map:m,transparent:true,depthWrite:false,toneMapped:false}));
 q.rotation.x=-pi/2;q.position.set(engine?1.18:0,engine?.056:-.001,0);
 q.renderOrder=-3;scene.add(q);return q;
}
function sun(position,col,power){
 const p=new THREE.DirectionalLight(col,power);p.position.copy(position);scene.add(p);return p;
}
function stage(){
 renderer=new THREE.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance'});
 renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.04;
 renderer.setClearColor(0x000000,0);renderer.outputColorSpace=THREE.SRGBColorSpace;
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFShadowMap;renderer.shadowMap.autoUpdate=false;
 room.appendChild(renderer.domElement);
 scene=new THREE.Scene();scene.matrixWorldAutoUpdate=true;
 camera=new THREE.PerspectiveCamera(29,1,.006,77);
 controls=new OrbitControls(camera,renderer.domElement);
 controls.enableDamping=true;controls.dampingFactor=.092;controls.zoomSpeed=1.27;controls.rotateSpeed=.7;controls.panSpeed=.86;
 controls.minDistance=.058;controls.maxDistance=23;controls.maxPolarAngle=pi*.538;controls.screenSpacePanning=true;
 controls.addEventListener('change',invalidate);
 controls.addEventListener('start',()=>{drag=true;tween=null;rotate(false)});
 controls.addEventListener('end',()=>{drag=false;invalidate()});
 shadow=shadeMap();isolatedShadow=shadeMap(true);
 keyLight=sun(vec(-3.8,7.8,3.5),0xfff4eb,1.84);
 keyLight.castShadow=true;
 const sc=keyLight.shadow.camera;
 Object.assign(sc,{left:-3.4,right:3.4,bottom:-2.52,top:2.52,near:4.5,far:14.8});sc.updateProjectionMatrix();
 keyLight.shadow.mapSize.set(2048,2048);keyLight.shadow.normalBias=.0048;keyLight.shadow.bias=-.00024;
 rimLight=sun(vec(1.8,2.5,-4.4),0xd2e5ff,1.3);
 fillLight=new THREE.HemisphereLight(0xe9f2ff,0xafa9a1,.868);scene.add(fillLight);
 dashLight=new THREE.PointLight(0xf8fafc,.46,1.28,1.4);dashLight.position.copy(vWorld([2290,100,942]));scene.add(dashLight);
 plane=new THREE.Mesh(new THREE.PlaneGeometry(12,8),new THREE.ShadowMaterial({transparent:true,opacity:.052,depthWrite:false}));
 plane.rotation.x=-pi/2;plane.position.y=-.0016;plane.receiveShadow=true;plane.renderOrder=-4;scene.add(plane);
 studio=envTexture();scene.environment=studio.texture;scene.environmentIntensity=.83;
 new ResizeObserver(resize).observe(room);resize();
}
function setupCar(gltf){
 body=gltf.scene;
 study=prepareStudy(body);
 if(gltf.animations?.length){cycleMixer=new THREE.AnimationMixer(body);cycleClip=cycleMixer.clipAction(gltf.animations[0]);cycleClip.play();cycleMixer.setTime(0)}
 const aniso=Math.min(8,renderer.capabilities.getMaxAnisotropy());
 body.traverse(o=>{
  if(o.userData.offset){
   carriers.push({o,datum:o.position.clone(),travel:vec(...o.userData.offset)});
  }
  if(o.userData.rack)rackLinks.push({o,s:o.userData.rack,z0:o.position.z});
  if(o.userData.ride){
    const {axis,radians,drop,stroke,curve}=o.userData.ride;
    rideLinks.push({o,axis:axis?vec(...axis).normalize():null,radians,datum:o.position.y,drop,stroke,curve});
  }
  if(o.userData.control){
    const {vector,angle,control}=o.userData;
    axes.push({axis:vec(...vector).normalize(),angle:control==='Roll'?angle*travelLimit:angle,key:control,o});
  }
  if(!o.isMesh)return;
  const m=o.material;
  if(o.userData.contact)wheelSurfaces.push(wheelSurface(o,THREE.DynamicDrawUsage));
  parts.push(o);
  const e=m.userData;
  o.receiveShadow=true;o.castShadow=!m.transparent;
  if(matDB.has(m))return;
  matDB.add(m);
  if(m.map)m.map.anisotropy=aniso;
  if(e.paint){skins.push(m);m.clearcoat=.53;m.clearcoatRoughness=.146;m.roughness=.235;m.metalness=.227;m.specularIntensity=.71}
  if(e.accent){m.envMap=studio.texture;m.envMapIntensity=.153;m.clearcoat=.28;m.metalness=.16}
  if(e.carbon){
    m.roughness+=.044;m.clearcoat*=.48;m.metalness=.155;m.specularIntensity=.43;
    m.envMap=studio.texture;m.envMapIntensity=.114
  }
  if(e.code==='C06'||e.code==='C05'||e.code==='C07'||e.code==='R01'){
    m.envMap=studio.texture;m.envMapIntensity=e.code==='C06'?.005:e.code==='C07'?.31:.14
  }
  if(e.glazing!==undefined){
    m.transparent=true;m.depthWrite=false;m.forceSinglePass=true;
    m.metalness=.38;m.roughness=.068;m.opacity=Math.min(.63,.14+e.glazing*.94)
  }
  if(e.code==='C08'){m.color.setHex(0x454950);m.metalness=.705;m.roughness=.251}
  if(e.code==='M08'){m.envMapIntensity=.77}
  if(e.code==='L01'||e.code==='L02'||e.code==='L03')o.castShadow=false;
 });
 rollTyres(0);scene.add(body);body.updateMatrixWorld(true);
 renderer.shadowMap.needsUpdate=true;
}

function resize(){
 width=room.clientWidth;height=room.clientHeight;if(!width||!height)return;
 camera.aspect=width/height;renderer.setPixelRatio(Math.min(Math.max(window.devicePixelRatio||1,1.37),2.5,Math.sqrt(3530000/(width*height))));renderer.setSize(width,height,false);
 updateLens();invalidate()
}
function updateLens(){
 const wide=camera.aspect;
 const eye=mode==='inside';
 const small=window.innerWidth<=840&&window.innerHeight>590;
 const viewMargin=wide>=1.85?Math.min(1.37,wide/1.84):1;
 const mobile=wide<1?(driveMode()?.92:separated()?.731:.838):1;
 const extra=(separated()||driveMode())&&wide>=1?1+Math.min(.215,(wide-1)*.22):1;
 const frame=eye?Math.min(1.2,Math.max(.63,wide/1.74))*lookZoom:extra*mobile*viewMargin*(small?1.06:1.025);
 let t=curScale*frame/wide;
 if(powerStudy()){
   // Keep a V8 bank clear of the top icons and the oil pan above the slider.
   const top=height>600?74:54;
   const slider=$('assembly').getBoundingClientRect();
   const lower=slider.height?Math.min(height-9,slider.top-room.getBoundingClientRect().top-15):height-24;
   const usable=Math.max(.4*height,lower-top);
   const span=mode==='strip'?[.468,.368,48.5]:[.38,.364,48.8];
   t=focusUnit?Math.max(focusUnit.h/wide,focusUnit.vspan*height/usable):Math.max(span[0]*1.105/wide,span[1]*height*1.05/usable)*curScale*span[2]/36;
   camera.setViewOffset(width,height,0,(height-lower-top)*.5,width,height)
 }else if(camera.view?.enabled)camera.clearViewOffset();
 camera.fov=radToDeg(2*Math.atan(t*.5));camera.updateProjectionMatrix();
}
function setSpread(v,instant=false){
 spreadTo=clamp(v,0,1);
 if(instant||!motionOK)spreadBy(spreadTo);
 $('toggleSpread').setAttribute('aria-pressed',spreadTo>.5);
 $('toggleSpread').textContent=spreadTo>.5?'合拢':'展开';
 $('spread').value=Math.round(spreadTo*100);$('spreadOut').value=$('spread').value+'%';
 invalidate()
}
function spreadBy(v){
 amount=v;
 if(powerStudy())study.arrange(amount);
 else for(const {o,datum,travel} of carriers)o.position.copy(datum).addScaledVector(travel,amount);
 renderer.shadowMap.needsUpdate=true;invalidate()
}
function assemblyView(){
 if(!separated())return showView('split');
 showView('hero')
}
function isolated(){return mode!==''&&mode!=='inside'}
// Keep the cut in model coordinates. The unclipped solids retain their original
// pivots, so steering, valve motion and ride height work at any cut depth.
const sectionPlane=new THREE.Plane(new THREE.Vector3(0,0,-1),0);
const inSection=()=>mode==='section'||mode==='motorSection';
let sectionAxis=0;
const sections=[
 {title:'纵剖',n:vec(0,0,-1),body:[1.085,-1.085,49],motor:[.686,-.686,43]},
 {title:'横剖',n:vec(1,0,0),body:[2.374,-2.374,34],motor:[-.455,-2.11,21.3]},
 {title:'水平',n:vec(0,-1,0),body:[1.25,0,41],motor:[1.01,.107,55]}
];
function cutTo(f){
 inspect?.clear();
 const motor=mode==='motorSection',s=sections[sectionAxis];
 const [from,end,first]=motor?s.motor:s.body;
 const x=f??first;
 $('slicePlane').value=x;
 $('sliceReadout').value=Number(x.toFixed(1))+'%';
 sectionPlane.set(s.n,lerp(from,end,x*.01));
 renderer.shadowMap.needsUpdate=true;invalidate()
}
function cutAxis(index,reframe=true){
 sectionAxis=index;cutTo();$('sliceAxis').textContent=sections[index].title;
 if(!reframe)return;
 const motor=mode==='motorSection';
 const cfg=motor?[
   [[2840,-2610,1097],[3535,0,487],42],
   [[420,-602,1180],[3450,0,468],47.3],
   [[3540,-246,3690],[3532,0,443],37]
 ]:[
   [[1595,-8020,2631],[2360,0,588],51],
   [[-4035,-1522,1866],[1850,0,607],47],
   [[2370,-746,8490],[2371,0,525],48]
 ];
 const [p,t,lens]=cfg[index];
 rotate(false);moveCamera(vWorld(p),vWorld(t),36/lens,true)
}
function unitView(id){
  const entry=study.catalogue.find(k=>k.id===id);
  if(!entry){showView(powerStudy()?selected:'strip',false);return}
  inspect?.close();rotate(false);
  if(!powerStudy()||(mode==='central'&&!entry.core))showView('strip',false);
  setSpread(spreadTo,true);
  for(const o of parts)o.visible=o.userData.unit===entry.id;
  const {centre,eye,h,vspan}=study.inspectGroup(id);
  focusUnit={...entry,h,vspan};
  $('assembly').classList.add('each');
  $('unitOut').value=entry.number+'  '+entry.title;
  $('unitSelect').value=id;
  $('engineRun').hidden=!entry.moves;
  $('exportCaption').textContent='导出当前分组';
  if(innerWidth<=680&&document.body.classList.contains('drawer'))drawer(false);
  controls.minDistance=.004;
  moveCamera(eye,centre,36/50,false);
  renderer.shadowMap.needsUpdate=true;invalidate()
}
function nextUnit(j){
  if(!focusUnit)return;
  const set=study.catalogue.filter(e=>mode!=='central'||e.core);
  const ix=set.findIndex(e=>e.id===focusUnit.id);
  unitView(set[(ix+j+set.length)%set.length].id)
}
function setMode(newMode){
 focusUnit=null;
 controls.minDistance=.058;
 $('assembly').classList.remove('each');
 $('unitSelect').value='';
 const switching=powerStudy()!==(newMode==='strip'||newMode==='central');
 if(switching)spreadBy(0);
 mode=newMode;
 const inside=mode==='inside',motor=mode==='motor',base=mode==='base',under=mode==='under',internal=driveMode();
 const exploded=separated(),hub=mode==='hub',disc=mode==='disc',rcc=mode==='rcc',tub=mode==='tub',cell=mode==='cell';
 const cutting=inSection();
 $('exportCaption').textContent=cutting?'导出当前剖面':(mode===''||inside||under||mode==='separate')?'导出当前整车':'导出当前总成';
 renderer.clippingPlanes=cutting?[sectionPlane]:[];
 $('sectionPanel').hidden=!cutting;
 if(cutting)cutAxis(0,false);
 document.body.classList.toggle('section-view',isolated());
 $('assembly').hidden=!exploded;
 $('engineRun').hidden=!powerStudy();
 $('assembly').classList.toggle('v8',powerStudy());
 $('spread').setAttribute('aria-label',powerStudy()?'V8 分解程度':'总成分解程度');
 $('breakdown').setAttribute('aria-pressed',exploded);
 $('breakdown').querySelector('span').textContent=exploded?'整车':'分解';
 if(exploded)setSpread(1);
 else setSpread(0,true);
 $('cycle').hidden=!internal;
 if(internal||cutting||powerStudy())advanceCycle(cycleAngle);
 document.body.classList.toggle('cockpit',inside);
 for(const o of parts){
   const p=o.userData.part;
   const c=o.userData.collection||'';
   o.visible=powerStudy()?!!o.userData.unit&&(mode==='strip'||o.userData.core):cutting?(mode==='section'||p==='engine'||p==='internals'):hub||disc||rcc?(c.endsWith('.F.L')&&((rcc&&c==='RCC.F.L')||(hub&&c!=='RCC.F.L')||c.startsWith('Caliper')||c.startsWith('CCM-R'))):
      cell?c==='MonoCage':tub?(p==='cockpit'||(p==='structure'&&(c==='structure'||c==='MonoCage'))):
      mode==='block'?c==='V8Block':mode==='head'?c==='V8Head':
      internal?p==='internals':motor?p==='engine':base?['engine','structure','chassis','wheel'].includes(p):p!=='internals';
 }
 controls.enabled=!inside;
 controls.maxPolarAngle=isolated()?pi-.00001:pi*.547;
 // A top view and the inverse view use opposite poles, with the nose to the left.
 controls.minPolarAngle=.00001;
 dashLight.intensity=inside?.49:tub?.265:.096;
 theme(night);
 const groundFree=inside||under||internal||disc||rcc||tub||cell||cutting||powerStudy();
 isolatedShadow.visible=motor;shadow.visible=!groundFree&&!motor&&!exploded;plane.visible=!groundFree;
 keyLight.shadow.camera.left=exploded?-4.97:-3.4;keyLight.shadow.camera.right=-keyLight.shadow.camera.left;
 keyLight.shadow.camera.top=exploded?3.88:2.52;keyLight.shadow.camera.bottom=-keyLight.shadow.camera.top;
 keyLight.shadow.camera.updateProjectionMatrix();
 plane.position.y=motor?.055:-.0016;
 plane.position.x=motor?1.1:0;
 keyLight.position.y=under?-7.8:7.8;
 renderer.shadowMap.needsUpdate=true;
 invalidate();
}
function rotate(f){
 running=!!f&&mode!=='inside';$('spin').setAttribute('aria-pressed',running);
 if(running)tween=null;
 invalidate()
}
function ease(t){return t*t*(3-2*t)}
function moveCamera(end,to,scale,animate){
 if(!animate||!motionOK){
   tween=null;curScale=scale;camera.position.copy(end);controls.target.copy(to);controls.update();camera.lookAt(to);updateLens();invalidate();return;
 }
 const a=new THREE.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
 const b=new THREE.Spherical().setFromVector3(end.clone().sub(to));
 if(b.phi<.0002||b.phi>pi-.0002)b.theta=0;
 while(b.theta-a.theta>pi)b.theta-=pi*2;
 while(b.theta-a.theta<-pi)b.theta+=pi*2;
 const len=Math.max(.54,Math.min(1.23,Math.abs(b.theta-a.theta)*.36+.4));
 tween={a,b,from:controls.target.clone(),to,start:performance.now(),scale0:curScale,scale1:scale,duration:len*1000};
 invalidate()
}
function showView(view,animate=true){
 inspect?.clear();
 if(typeof view==='string')view=views.find(v=>v[0]===view);
 if(!view)return;
 rotate(false);const previous=mode;selected=view;
 const [id,name,pos,center,lens,m='']=view;
 if(mode!==m||!animate||focusUnit)setMode(m);
 const end=vWorld(pos),to=vWorld(center);
 for(const [k,b] of Object.entries(cams))b.setAttribute('aria-current',id===k);
 if(['cup','bay','oil','cool'].includes(id))control({cup:'Fuel',bay:'FrontService',oil:'OilService',cool:'Coolant'}[id],1);
 if(m==='inside'){
    tween=null;const dr=to.clone().sub(end).normalize();
    yaw=Math.atan2(dr.x,dr.z);pitch=Math.asin(dr.y);lookZoom=1;curScale=36/lens;
    camera.position.copy(end);controls.target.copy(to);updateEye();updateLens();
 }else moveCamera(end,to,36/lens,animate&&(previous===m||(previous===''&&m==='separate')));
 if(innerWidth<=680&&document.body.classList.contains('drawer'))drawer(false);
 $('spin').disabled=m==='inside';
 sync();invalidate();
}
function updateEye(){
 const dir=vec(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch));
 controls.target.copy(camera.position).add(dir);
 camera.lookAt(controls.target);invalidate()
}
function paint(n){
 choice=n;const [name,tone,accent]=colors[n];
 for(const m of matDB){
  if(m.userData.paint)m.color.set(tone);
  if(m.userData.accent)m.color.set(accent);
 }
 $('tone').textContent=name;paints.forEach((e,i)=>e.setAttribute('aria-pressed',n===i));
 invalidate()
}
function lights(on){
 lamps=on;
 for(const m of matDB){
   const code=m.userData.code;
   if(!['L01','L02','L03'].includes(code))continue;
   m.emissiveIntensity=on?Math.min(m.userData.power,3.56):0;
   if(!m.userData.savedColor)m.userData.savedColor=m.color.clone();
   m.color.copy(m.userData.savedColor).multiplyScalar(on?1:.25);
 }
 sync();invalidate()
}
function theme(v){
 night=v;document.body.classList.toggle('night',v);
 const k=({disc:1.94,rcc:1.66,hub:1.48,tub:1.45,cell:1.83,block:1.28,head:1.4,section:1.41,motorSection:1.39,strip:1.46,central:1.49,under:1.3,separate:1.19,base:1.18})[mode]||1;
 scene.environmentIntensity=(v?.235:.32)*k;
 fillLight.intensity=(v?.35:.61)*k;keyLight.intensity=(v?1.26:1.53)*k;
 rimLight.intensity=(v?1.55:.91)*Math.sqrt(k);
 renderer.toneMappingExposure=(v?.882:.942)*(1+(k-1)*.19);
 $('light').setAttribute('aria-pressed',v);
 invalidate()
}
function control(k,value){target[k]=value;settled=false;invalidate();sync()}
function changeDoor(){
 const v=target['Door.L']+target['Door.R']>1?0:1;
 if(isolated())showView('hero');
 control('Door.L',v);control('Door.R',v);
 if(v&&selected[0]==='hero')moveCamera(vWorld([-4430,-5880,2400]),vWorld([2180,0,800]),36/54,true);
 if(!v&&selected[0]==='hero')showView('hero')
}
function spoiler(){
 const v=target.Aero+target.Airbrake>1?0:1;
 if(isolated())showView('rear');
 control('Airbrake',v);control('Aero',v);
}
function rest(){if(focusUnit)showView(selected,false);if(separated())setSpread(0);cycleSpin=motionOK;advanceCycle(0);for(const k of actuators)target[k]=0;settled=false;rotate(false);lights(true);sync();invalidate()}
function sync(){
 for(const [k,button] of Object.entries(buttons))button.setAttribute('aria-pressed',k==='light'?lamps:target[k]>.5);
 for(const [k,item] of Object.entries(sliders)){
    if(k==='Roll'){
      item.input.value=String(Math.round(travelLimit*target[k]));
      item.out.value=(travelLimit*target[k]/1000).toFixed(2)+' m';
      continue
    }
    item.input.value=String(Math.round(100*target[k]));item.out.value=k==='Steer'?(target[k]*13).toFixed(1)+'°':Math.round(100*target[k])+'%';
 }
 $('open').setAttribute('aria-pressed',target['Door.L']+target['Door.R']>1);
 $('brake').setAttribute('aria-pressed',target.Airbrake+target.Aero>1);
}
function drawer(open){
 $('panel').hidden=!open;document.body.classList.toggle('drawer',open);$('panelBtn').setAttribute('aria-expanded',open);invalidate()
}
function point(e){
 if(mode==='inside'||tween||!body||bench.active())return;
 const rect=room.getBoundingClientRect(),ray=new THREE.Raycaster();
 ray.setFromCamera(new THREE.Vector2(2*(e.clientX-rect.left)/rect.width-1,1-2*(e.clientY-rect.top)/rect.height),camera);
 const list=ray.intersectObjects(parts.filter(x=>x.visible&&!x.material.transparent),false);
 const hit=inSection()?list.find(i=>sectionPlane.distanceToPoint(i.point)>=-.00001):list[0];
 if(!hit)return;
 const at=hit.point,dir=camera.position.clone().sub(at);
 const distance=dir.length();
 if(!Number.isFinite(distance)||distance<.001)return;
 dir.setLength(clamp(.40*distance,.32,2.6));rotate(false);
 moveCamera(at.clone().add(dir),at,36/54,true)
}
function signal(message,ms=770){
 $('progressText').textContent=message;return new Promise(r=>requestAnimationFrame(()=>r()))
}
function advanceCycle(value){
   cycleAngle=value;const m=Math.round(cycleAngle);
   $('phaseOut').value=m+'°';$('phase').value=m;
   $('runCycle').textContent=cycleSpin?'暂停':'播放';
   $('runCycle').setAttribute('aria-pressed',cycleSpin);
   $('cutRun').textContent=cycleSpin?'暂停':'运转';
   $('cutRun').setAttribute('aria-pressed',cycleSpin);
   $('engineRun').textContent=cycleSpin?'暂停':'运转';
   $('engineRun').setAttribute('aria-pressed',cycleSpin);
   // Preserve the identity of the selected chain pin at exactly 720°.
   if(cycleMixer)cycleMixer.setTime(Math.min(cycleAngle/120,6-1e-9));
   if(powerStudy()){study.arrange(amount);renderer.shadowMap.needsUpdate=true}
   invalidate()
}
function startUI(){
 bench=makeBench({renderer,scene,camera,controls,invalidate});
 inspect=inspectorUI({room,camera,parts,bench,uncover:()=>drawer(false),accept:p=>!inSection()||sectionPlane.distanceToPoint(p)>=-.00001,tip,invalidate,stop:()=>rotate(false)});
 $('exportPose').onclick=()=>saveGeometry(false);
 $('partExport').onclick=()=>saveGeometry(true);
 $('spread').oninput=()=>setSpread(Number($('spread').value)/100,true);
 $('toggleSpread').onclick=()=>setSpread(spreadTo>.5?0:1);
 $('breakdown').onclick=assemblyView;
 $('slicePlane').oninput=()=>cutTo(+$('slicePlane').value);
 $('sliceAxis').onclick=()=>cutAxis((sectionAxis+1)%3);
 $('runCycle').onclick=$('cutRun').onclick=$('engineRun').onclick=()=>{cycleSpin=!cycleSpin;advanceCycle(cycleAngle)};
 $('phase').oninput=e=>{cycleSpin=false;advanceCycle(+e.target.value)};
 const to=(e,f)=>$(e).addEventListener('click',f);
 for(const [i,c] of colors.entries()){
   const b=toButton(document.querySelector('.palette'),'',()=>paint(i),'paint');
   b.style.setProperty('--p',c[1]);b.title=c[0];b.setAttribute('aria-label',c[0]);paints.push(b)
 }
 const picker=$('unitSelect');
 picker.add(new Option('总图与各组零件',''));
 for(const e of study.catalogue)picker.add(new Option(e.number+'   '+e.title+'  ·  '+e.count+' 件',e.id));
 picker.onchange=()=>unitView(picker.value);
 $('unitPrev').onclick=()=>nextUnit(-1);
 $('unitNext').onclick=()=>nextUnit(1);
 $('unitAll').onclick=()=>unitView('');
 for(const v of views)cams[v[0]]=toButton($(views.indexOf(v)<8?'views':systems.includes(v[0])?'structures':'zooms'),v[1],()=>showView(v));
 for(const [key,label,id] of [
   ['Door.L','左门','doorPair'],['Door.R','右门','doorPair'],['Display','仪表翻转','displayPair'],['light','车灯','displayPair'],
   ['FrontService','前检修盖','maint'],['OilService','机油盖','maint'],['Fuel','加油盖','maint'],['Coolant','冷却液盖','maint']
 ]){
   buttons[key]=toButton($(id),label,()=>{
       if(key==='light')return lights(!lamps);
       if(isolated()&&mode!=='section')showView(key==='Display'?'pilot':key==='OilService'?'rear':'hero');
       control(key,1-target[key]);
   })
 }
 for(const [k,label] of [['Steer','前轮'],['Airbrake','尾翼'],['Aero','前翼片'],['Race','赛道车高'],['Roll','车轮滚动']]){
   if(k==='Roll'&&wheelSurfaces.length!==8)continue;
   const item=document.createElement('label');item.className='row';item.append(label);
   const input=document.createElement('input'),out=document.createElement('output');
   input.type='range';input.min=k==='Steer'?-100:0;input.max=100;input.value=0;input.step=1;input.title=label;
   input.setAttribute('aria-label',label);
   if(k==='Roll'){
     input.title='等效滚动距离，车身保持原位。双击归零。';
     input.step=10;input.max=travelLimit;
   }
   if(k==='Race'){
     input.title='车身降低幅度，最大前轴 39 mm、后轴 30 mm';
     input.setAttribute('aria-label','赛道车高');
   }
   input.oninput=()=>control(k,Number(input.value)/Number(input.max));input.ondblclick=()=>control(k,0);
   item.append(input,out);$('sliders').append(item);sliders[k]={input,out}
 }
 to('panelBtn',()=>drawer(true));to('shut',()=>drawer(false));
 to('info',()=>$('manual').showModal());to('dismiss',()=>$('manual').close());
 to('open',changeDoor);to('brake',spoiler);to('spin',()=>rotate(!running));
 to('reset',()=>{inspect.close();rest();paint(0);theme(false);showView('hero')});to('restore',rest);
 to('light',()=>theme(!night));to('save',snap);
 to('full',async()=>{try{if(!document.fullscreenElement)await document.documentElement.requestFullscreen();else await document.exitFullscreen()}catch(e){tip('可以使用 F11 进入全屏')}})
 room.addEventListener('dblclick',point);
 room.addEventListener('contextmenu',e=>e.preventDefault());
 room.addEventListener('pointerdown',e=>{
   if(mode!=='inside'||bench.active())return;
   dragEye={x:e.clientX,y:e.clientY,id:e.pointerId};room.setPointerCapture(e.pointerId)
 });
 room.addEventListener('pointermove',e=>{
   if(!dragEye||dragEye.id!==e.pointerId||mode!=='inside')return;
   yaw+=(e.clientX-dragEye.x)*.0033*lookZoom;
   pitch=clamp(pitch+(e.clientY-dragEye.y)*.0033*lookZoom,-1.524,1.524);
   dragEye.x=e.clientX;dragEye.y=e.clientY;updateEye()
 });
 room.addEventListener('lostpointercapture',()=>dragEye=null);
 room.addEventListener('wheel',e=>{
   if(mode!=='inside'||bench.active())return;
   e.preventDefault();lookZoom=clamp(lookZoom*Math.exp(e.deltaY*.0011),.27,1.44);updateLens();invalidate()
 },{passive:false});
 window.addEventListener('keydown',e=>{
   if(e.repeat||e.altKey||e.metaKey||e.ctrlKey||$('manual').open)return;
   if(e.code==='Escape'){if(inspect.active())inspect.back();else drawer(false);return}
   if(bench.active()&&!['KeyI','KeyR'].includes(e.code))return;
   if(e.target.tagName==='SELECT'||e.target.tagName==='INPUT'||(e.target.tagName==='BUTTON'&&e.code==='Space'))return;
   if(e.key>='1'&&e.key<='8'&&e.key.length===1)showView(views[+e.key-1]);
   switch(e.code){
    case 'Space':e.preventDefault();rotate(!running);break;
    case 'KeyA':spoiler();break;
    case 'KeyI':inspect.toggle();break;
    case 'KeyD':changeDoor();break;
    case 'KeyE':assemblyView();break;
    case 'KeyR':$('reset').click();break;
   }
 });
}

function saveGeometry(single){
 if(!body||writing||!surfaceData)return;
 const only=single?inspect.selection():null;
 if(single&&!only)return;
 writing=true;
 const button=$(single?'partExport':'exportPose');
 button.disabled=true;
 const title=only?only.name:focusUnit?'V8_'+focusUnit.number+'_'+focusUnit.title:selected[1];
 const plane=inSection()&&!only?sectionPlane.clone():null;
 tip(only?'正在提取分件…':plane?'正在计算剖切面…':'正在整理模型…');
 requestAnimationFrame(()=>requestAnimationFrame(()=>{
    try{
      body.updateMatrixWorld(true);
      const pose={version:1,view:selected[0],finish:choice,lamps,
        controls:{...values,Roll:values.Roll*travelLimit,Crank:cycleAngle,Explode:powerStudy()?0:amount},
        ...(powerStudy()?{V8Spread:amount}:{}),
        ...(focusUnit?{V8Unit:focusUnit.id}:{}),
        ...(only?{object:only.name}:{}),
        ...(plane?{section:[...plane.normal.toArray(),plane.constant]}:{})};
      const includeInner=['','inside','separate','base','motor','under'].includes(mode);
      const data=makeSnapshot({finish:surfaceData,parts,only,plane,pose,includeInner});
      if(!data){tip('当前切面没有保留网格');return}
      const url=URL.createObjectURL(data.blob),a=document.createElement('a');
      a.href=url;
      a.download='Senna_'+title.replace(/[:\\/?*"<>| ]+/g,'_')+'_'+colors[choice][0]+'.glb';
      document.body.appendChild(a);a.click();a.remove();
      setTimeout(()=>URL.revokeObjectURL(url),30000);
      tip('GLB 已生成 · '+data.count.toLocaleString('zh-CN')+' 个分件 · '+(data.blob.size/1048576).toFixed(2)+' MiB');
    }catch(error){console.error(error);tip('导出失败，请在电脑上重试')}
    finally{button.disabled=false;writing=false;invalidate()}
 }));
}
function snap(){
 if(!body)return;
 const r=renderer.getPixelRatio();
 try{
    renderer.setPixelRatio(Math.max(1,Math.min(2.7,3200/width,3000/height)));
    renderer.shadowMap.needsUpdate=true;
    bench.render();
    const src=renderer.domElement,c=document.createElement('canvas'),g=c.getContext('2d');
    c.width=src.width;c.height=src.height;
    const grad=g.createLinearGradient(0,0,0,c.height);
    (night?[[0,'#111821'],[.48,'#3b4552'],[.64,'#202932'],[1,'#0d1219']]:[[0,'#c4cbd1'],[.38,'#e6eaec'],[.63,'#d1d7da'],[1,'#e4e7e8']]).forEach(([k,v])=>grad.addColorStop(k,v));
    g.fillStyle=grad;g.fillRect(0,0,c.width,c.height);g.drawImage(src,0,0);
    c.toBlob(blob=>{
       if(!blob)return;
       const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='Senna_'+(focusUnit?'V8_'+focusUnit.number:selected[0])+'_'+colors[choice][0]+'.png';a.click();
       setTimeout(()=>URL.revokeObjectURL(url),15000);
    },'image/png');
    tip('已生成 '+c.width+' × '+c.height+' 截图')
 }finally{renderer.setPixelRatio(r);invalidate()}
}
function frame(now){
 requestAnimationFrame(frame);
 if(document.hidden)return;
 const dt=Math.min(.097,(now-last)*.001);last=now;
 if(bench.active()){bench.update();if(changed){bench.render();changed=false}return}
 if(tween){
    const a=tween,frac=clamp((now-a.start)/a.duration,0,1),f=ease(frac);
    const s=new THREE.Spherical(lerp(a.a.radius,a.b.radius,f),lerp(a.a.phi,a.b.phi,f),lerp(a.a.theta,a.b.theta,f));
    controls.target.lerpVectors(a.from,a.to,f);
    camera.position.setFromSpherical(s).add(controls.target);
    curScale=lerp(a.scale0,a.scale1,f);updateLens();if(frac===1)tween=null;invalidate()
 }
 if(running&&mode!=='inside'){
    camera.position.sub(controls.target).applyAxisAngle(vec(0,1,0),dt*.256).add(controls.target);invalidate()
 }
 let moving=false;
 for(const k of actuators){
   if(target[k]===values[k])continue;
   let tt=target[k],v=values[k],dv=tt-v;
   const d=1-Math.exp(-dt*(k==='Steer'?13:k==='Airbrake'?5.7:k==='Roll'?8.1:4.4));
   values[k]=Math.abs(dv)<(k==='Roll'?.000025:.0015)||!motionOK?tt:v+dv*d;
   moving=true
 }
 if(moving||!settled){
    for(const {o,axis,radians,datum,drop,stroke,curve} of rideLinks){
      if(axis)o.quaternion.setFromAxisAngle(axis,radians*values.Race);
      if(drop)o.position.y=datum+drop*values.Race;
      const v=values.Race;
      if(stroke)o.scale.y=stroke[0]+v*(stroke[1]+v*(stroke[2]+v*stroke[3]));
      if(curve){
         const component=i=>curve[0][i]+v*(curve[1][i]+v*(curve[2][i]+v*curve[3][i]));
         o.quaternion.set(component(0),component(1),component(2),component(3)).normalize();
      }
    }
    for(const {o,s,z0} of rackLinks){
      const a=degToRad(13)*values.Steer,h=values.Race,b=Math.asin(9/2670)*h;
      const px=-1157.5-106*Math.cos(a)+s*78*Math.sin(a),pz=329+h*(39-1157.5*9/2670);
      const x=px*Math.cos(b)+pz*Math.sin(b)+1286.5,z=pz*Math.cos(b)-px*Math.sin(b)-336;
      const y=-106*Math.sin(a)+s*(446-78*Math.cos(a));
      const r=Math.hypot(368,7),lateral=Math.sqrt(r*r-z*z);
      const yaw=s*(Math.atan2(23,lateral)-Math.asin(x/Math.hypot(23,lateral)));
      const roll=s*(Math.asin(z/r)+Math.atan2(7,368));
      o.position.z=z0-(y-s*Math.sqrt(23**2+lateral**2-x*x))*.001;
      o.rotation.set(roll,yaw,0,'YXZ');
    }
    rollTyres(values.Roll*travelLimit);
    for(const part of axes)part.o.quaternion.setFromAxisAngle(part.axis,part.angle*(values[part.key]||0));
    renderer.shadowMap.needsUpdate=true;
    settled=!moving;invalidate()
 }
 if(separated()&&Math.abs(spreadTo-amount)>.00001){
   const diff=spreadTo-amount;
   spreadBy(Math.abs(diff)<.001?spreadTo:amount+diff*(1-Math.exp(-dt*3.31)));
 }
 if((driveMode()||inSection()||(powerStudy()&&(!focusUnit||focusUnit.moves)))&&cycleSpin)advanceCycle((cycleAngle+dt*118)%720);
 if(controls.enabled)controls.update();
 const near=focusUnit?.0012:mode==='inside'?.009:clamp(camera.position.distanceTo(controls.target)*.078,.013,1.4);
 if(Math.abs(near-camera.near)>.002){camera.near=near;camera.updateProjectionMatrix()}
 if(changed){
    bench.render();
    changed=false
 }
}
async function loadCar(){
 const tag=$('data'),raw=tag.textContent.trim();tag.remove();
 const bin=atob(raw);
 const bytes=new Uint8Array(bin.length);
 for(let i=0;i<bin.length;i++)bytes[i]=bin.charCodeAt(i);
 await signal('正在解压三维模型');
 const data=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
 const buffer=await new Response(data).arrayBuffer();
 await signal('正在加载车漆和碳纤维');
 const model=await new GLTFLoader().parseAsync(buffer,'');
 surfaceData=rememberFinish(model,buffer);
 return model
}
async function boot(){
 stage();const model=await loadCar();
 setupCar(model);startUI();paint(0);theme(false);lights(true);showView('hero',false);
 await signal('正在布置展厅灯光');
 renderer.render(scene,camera);
 requestAnimationFrame(frame);
 requestAnimationFrame(()=>{loading.classList.add('out');setTimeout(()=>loading.remove(),580)});
}
boot().catch(e=>{
 console.error(e);
 const el=$('progressText');el.textContent='请在开启硬件加速的新版 Edge 或 Chrome 中打开，或直接查看 GLB 文件。';
 document.querySelector('.loader')?.remove()
})

