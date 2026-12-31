import * as THREE from 'three';

// The viewer batches meshes, retaining one [exclusive end triangle, Blender ID]
// record per authored object. Face indices refer to that original index order.
const categories={
  wheel:'车轮与制动',chassis:'底盘与悬架',nose:'车头',wing:'尾翼',engine:'动力总成',
  tail:'车尾',cockpit:'驾驶舱',hatch:'检修与加注',structure:'车体结构',canopy:'座舱外壳',
  internals:'发动机内构',door:'车门',flank:'车身侧面',floor:'车底'
};
const $=name=>document.getElementById(name);
const title=$('pickedName'),group=$('pickedGroup'),inspector=$('inspector');
function pieceAt(hit){
  const src=hit.object,entries=src.userData.pieces;
  if(!entries)return;
  let a=0,b=entries.length;
  while(a<b){
     const k=(a+b)>>1;
     if(entries[k][0]<=hit.faceIndex)a=k+1;else b=k
  }
  if(a===entries.length)return;
  const end=entries[a][0],start=a?entries[a-1][0]:0;
  return {name:entries[a][1],group:categories[src.userData.part]||'分件',src,start,end}
}

const glossary=[
 ['piston','活塞 缸内'],['liner  |','内衬'],['honed sleeve','缸套 气缸套 缸筒'],['bearing  |','主轴承 轴瓦'],['sump','油底壳 机油'],
 ['block  |','缸体 缸面'],['m840tr','缸体 发动机 缸盖'],['rod  |','连杆'],['cam saddle','凸轮轴座'],
 ['dohc','凸轮轴 配气'],['valve  |  inlet','气门 进气门 配气'],['valve  |  exhaust','气门 排气门 配气'],['timing  |','正时链条'],['plug  |','火花塞'],
 ['drive  |','正时 齿轮 链轮'],['crank  |','曲轴 曲柄'],['turbo','涡轮 增压'],['ignition','点火 线圈'],
 ['injection','喷油'],['intake','进气'],['induction','进气'],['alternator','发电机'],['ssg','变速箱 变速器'],
 ['exhaust','排气'],['inconel','排气 尾管'],['radiator','散热 水箱'],['cooling','冷却'],
 ['caliper','卡钳 刹车'],['pot  |','卡钳 制动钳'],['ccm','刹车盘 碳陶 制动盘'],['rotor','制动盘 刹车盘'],
 ['forged','轮圈 轮毂 锻造'],['forge','轮圈 轮毂 锻造'],['rim  |','轮辋 轮圈'],['spoke','轮辐 轮圈'],['forging  |','锻造 轮圈'],
 ['tyre','轮胎'],['trofeo','轮胎'],['semi-slick','胎纹 轮胎'],['centre lock','中央锁止'],['center lock','中央锁止'],['monobloc','制动钳 卡钳'],['steering','转向 方向盘'],
 ['wishbone','摆臂 双叉臂'],['damper','减振器 避震器'],['spring','弹簧'],['rcc','液压减振 悬架'],['knuckle','转向节'],
 ['cage','单体壳 碳纤维'],['door','车门'],['mirror','后视镜'],['roof','车顶'],['screen','玻璃 屏幕'],
 ['optics','车灯 前灯'],['lamp','灯组'],['drl','日行灯'],['diffuser','扩散器'],['airbrake','尾翼 空气制动'],
 ['splitter','前铲 分流器'],['bonnet','前舱盖'],['fender','翼子板'],['vane','翼片'],['clamshell','车壳 前盖'],
 ['seat','座椅'],['pedal','踏板'],['dash','仪表'],['iris','中控'],['display','显示屏'],['belt','安全带'],
 ['coolant','冷却液'],['fuel','加油 燃油'],['oil','机油'],['senna','塞纳 标志'],['logo','车标 标志'],
 ['bolt','螺栓'],['stud','螺柱'],['nut','螺母'],['bolt','固定件'],['vent','通风口'],['mesh','网格 格栅']
];
function indexPieces(parts){
 const all=[];
 for(const src of parts){
   let start=0;
   const group=categories[src.userData.part]||'分件';
   for(const [end,name] of src.userData.pieces||[]){
     const raw=name.toLowerCase();
     const tags=glossary.filter(([word])=>raw.includes(word)).map(x=>x[1]).join(' ');
     const spec=raw.startsWith('valve  |')?(src.userData.part==='wheel'?'气嘴 轮胎 气门嘴':'气门 配气'):'';
     const key=raw+' '+tags+' '+group+' '+(src.userData.unitName||'')+' '+spec+' '+src.material.name.toLowerCase();
     all.push({name,group,src,start,end,key});start=end;
   }
 }
 return all.sort((a,b)=>a.name.localeCompare(b.name));
}
export function inspectorUI({room,camera,parts,bench,uncover,accept,tip,invalidate,stop}){
 let live=false,hits=[],index=0,start=null,glyph=null,queried=false,catalog=null;
 function single(on){
    $('pickSolo').setAttribute('aria-pressed',on);
    $('pickSolo').textContent=on?'返回':'单独看';
    $('pickSize').hidden=!on;
    if(!on){bench.close();return}
    uncover();stop();
    const size=bench.open(hits[index],queried);
    $('pickSize').textContent='当前外包尺寸约 '+size.join(' × ')+' mm';
 }
 function find(v){
    $('pickLookup').hidden=!v;
    $('pickFind').setAttribute('aria-expanded',v);
    if(!v)return;
    if(!catalog)catalog=indexPieces(parts);
    lookup();$('pickTerm').focus();
 }
 function lookup(){
   const pieces=$('pickTerm').value.toLowerCase().trim().split(/\s+/).filter(Boolean);
   const results=catalog.filter(a=>pieces.every(word=>a.key.includes(word)));
   if(pieces.length){
     const priority=o=>o.name.startsWith('Liner  |  honed sleeve')||o.name.startsWith('DOHC  |  camshaft')||o.name.startsWith('Piston  |  forging')||o.name.startsWith('Plug  |  electrode')||o.name.startsWith('Valve  |  inlet')?1:0;
     results.sort((a,b)=>priority(b)-priority(a));
   }
   const list=$('pickResults');list.replaceChildren();
   $('pickCount').textContent=results.length?(results.length.toLocaleString('zh-CN')+' 个分件'+(results.length>50?'，显示前 50 个':'')):'没有找到，请尝试更短的关键词';
   for(const [n,item] of results.slice(0,50).entries()){
      const el=document.createElement('button');el.textContent=item.name;
      el.onclick=()=>{find(false);queried=true;hits=results;index=n;show();if(!bench.active())single(true)};
      list.appendChild(el)
   }
   list.scrollTop=0;
 }
 $('pickTerm').oninput=lookup;
 $('pickTerm').onkeydown=e=>{
    if(e.key==='Enter'&&!e.isComposing){e.preventDefault();$('pickResults').firstElementChild?.click()}
 };
 $('pickFind').onclick=()=>find($('pickLookup').hidden);
 $('pickSolo').onclick=()=>{
   if(bench.active()){
      single(false);if(queried){clear();find(true)}
   }else if(hits.length)single(true);
 };
 const ray=new THREE.Raycaster(),xy=new THREE.Vector2();
 const ink=new THREE.MeshBasicMaterial({color:0x0adeec,side:THREE.DoubleSide,
    transparent:true,opacity:.47,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1.5,
    polygonOffsetUnits:-2,toneMapped:false});
 ink.forceSinglePass=true;
 function remove(){
   if(!glyph)return;
   glyph.removeFromParent();
   // The mesh buffers belong to the original batch, even for deforming tyres.
   glyph.geometry.deleteAttribute('position');glyph.geometry.setIndex(null);
   glyph.geometry.dispose();glyph=null
 }
 function clear(){
   single(false);find(false);remove();start=null;hits=[];index=0;queried=false;
   title.textContent='点选车上的任意部件';
   group.textContent='分件识别';$('partExport').hidden=true;$('pickedActions').hidden=true;invalidate()
 }
 function set(v){
   live=v;clear();inspector.hidden=!v;
   $('pick').setAttribute('aria-pressed',v);
   document.body.classList.toggle('picking',v);
   if(v){stop();uncover()}
 }
 function show(){
   remove();
   const {name,group:label,src,start,end}=hits[index];
   const source=src.geometry,g=new THREE.BufferGeometry();
   g.setAttribute('position',source.attributes.position);g.setIndex(source.index);
   g.setDrawRange(start*3,(end-start)*3);
   // Deeper hits are intentionally visible through occluding surfaces.
   ink.depthTest=index===0;ink.opacity=index===0?.49:.58;
   glyph=new THREE.Mesh(g,ink);
   glyph.renderOrder=9000;glyph.frustumCulled=false;glyph.raycast=()=>{};
   if(!queried)src.add(glyph);
   if(bench.active())single(true);
   $('pickThrough').textContent=queried?'下一个':'下一层';
   $('pickThrough').title=queried?'下一个搜索结果':'沿点选方向，依次查看背后的零件';
   group.textContent=(src.userData.unitName||label)+'   ·   '+(src.material.userData.code||'');
   title.textContent=name;
   $('partExport').hidden=false;$('pickedActions').hidden=false;$('pickThrough').disabled=hits.length<2;
   $('pickedNumber').textContent=(index+1)+' / '+hits.length;
   invalidate()
 }
 function select(e){
   if(!live||bench.active())return;
   find(false);
   const rect=room.getBoundingClientRect();
   xy.set((e.clientX-rect.left)*2/rect.width-1,1-(e.clientY-rect.top)*2/rect.height);
   ray.setFromCamera(xy,camera);
   ray.near=camera.near;ray.far=camera.far;
   const ids=new Set(),all=[];
   for(const hit of ray.intersectObjects(parts.filter(o=>o.visible),false)){
      if(!accept(hit.point))continue;
      const item=pieceAt(hit);
      if(!item||ids.has(item.name))continue;
      ids.add(item.name);all.push(item);
   }
   if(!all.length){clear();return}
   stop();queried=false;hits=all;index=0;show();
 }
 $('pick').onclick=()=>set(!live);
 $('pickOff').onclick=()=>set(false);
 $('pickThrough').onclick=()=>{if(hits.length){index=(index+1)%hits.length;show()}};
 $('pickCopy').onclick=async()=>{
   if(!hits.length)return;
   const value=hits[index].name;
   try{
     await navigator.clipboard.writeText(value);tip('已复制 Blender 对象名')
   }catch(_){
     const r=document.createRange(),s=getSelection();
     r.selectNodeContents(title);s.removeAllRanges();s.addRange(r);
     tip('名称已选中，请手动复制')
   }
 };
 room.addEventListener('pointerdown',e=>{
   start=live&&e.isPrimary&&e.button===0?{id:e.pointerId,x:e.clientX,y:e.clientY}:null;
 });
 room.addEventListener('pointermove',e=>{
   if(start&&Math.hypot(start.x-e.clientX,start.y-e.clientY)>6)start=null;
 });
 room.addEventListener('pointerup',e=>{
   if(start&&start.id===e.pointerId&&Math.hypot(start.x-e.clientX,start.y-e.clientY)<=6)select(e);
   start=null;
 });
 room.addEventListener('pointercancel',()=>start=null);
 function back(){
    if(!$('pickLookup').hidden){find(false);return}
    if(bench.active()){$('pickSolo').click();return}
    set(false)
 }
 return {selection:()=>hits[index],clear,back,close:()=>set(false),toggle:()=>set(!live),active:()=>live};
}
