// The 53 carriers in this study are independent of the vehicle-wide spread.
// Preserve the existing mesh / material batches except where two carriers
// have to move apart. The piece index still names every Blender object.
import * as THREE from 'three';
import book from '../Powertrain/groups.json';

const essentials=new Set(['case','rotor','bearing','ladder','sump','pump','chain','liners','stud','heads','seal','nuts','plugs','valves','cams','caps','cover']);
const unitFor=new Map();
for(const [id,d] of Object.entries(book)){
  for(const n of d.objects)unitFor.set(n,id);
}

function partition(mesh){
  const source=mesh.geometry;
  const ix=source.index.array, subsets=new Map();
  let first=0;
  for(const [end,name] of mesh.userData.pieces){
    const id=unitFor.get(name);
    if(!id)throw Error('Unassigned V8 part: '+name);
    if(!subsets.has(id))subsets.set(id,[]);
    subsets.get(id).push({name,start:first*3,end:end*3});
    first=end;
  }
  if(subsets.size===1){
    mesh.userData.unit=subsets.keys().next().value;
    return [mesh]
  }
  const result=[];
  for(const [id,items] of subsets){
    // Vertices in the exporter are concatenated in the same order as parts.
    // Retaining complete records also keeps the original hard edges and UVs.
    let numV=0,numI=0;
    for(const p of items){
      let a=Infinity,b=-Infinity;
      for(let j=p.start;j<p.end;j++){a=Math.min(a,ix[j]);b=Math.max(b,ix[j])}
      p.v0=a;p.v1=b+1;numV+=p.v1-p.v0;numI+=p.end-p.start;
    }
    const geo=new THREE.BufferGeometry(),indices=new ix.constructor(numI),pieces=[];
    const dst=mesh.clone(false);
    dst.name=mesh.name+'_'+id;
    dst.geometry=geo;
    dst.userData={...mesh.userData,pieces,unit:id};
    for(const [name,src] of Object.entries(source.attributes)){
      if(src.isInterleavedBufferAttribute)throw Error('Expected plain mesh buffers');
      const out=new src.array.constructor(numV*src.itemSize);
      let pos=0;
      for(const p of items){
        const data=src.array.subarray(p.v0*src.itemSize,p.v1*src.itemSize);
        out.set(data,pos);pos+=data.length
      }
      geo.setAttribute(name,new THREE.BufferAttribute(out,src.itemSize,src.normalized));
    }
    let v=0,i=0;
    for(const p of items){
      for(let j=p.start;j<p.end;j++)indices[i++]=ix[j]-p.v0+v;
      v+=p.v1-p.v0;pieces.push([i/3,p.name])
    }
    geo.setIndex(new THREE.BufferAttribute(indices,1));
    geo.computeBoundingSphere();geo.computeBoundingBox();
    mesh.parent.add(dst);result.push(dst)
  }
  mesh.removeFromParent();
  return result;
}
export function prepareStudy(body){
  const units=new Map(),source=[];
  body.traverse(m=>{
    if(m.isMesh&&['engine','internals'].includes(m.userData.part))source.push(m);
  });
  const anchor=body.getObjectByName('M840TR');
  if(!anchor)throw Error('Missing engine pivot');
  for(const m of source)for(const o of partition(m)){
    const id=o.userData.unit,d=book[id];
    o.userData.core=essentials.has(id.split('.')[0]);
    o.userData.unitName=d.label;
    if(!units.has(id)){
      const [x,y,z]=d.offset;
      units.set(id,{items:[],begin:d.begin,end:d.end,offset:new THREE.Vector3(x,z,-y).multiplyScalar(.001)});
    }
    units.get(id).items.push({o,datum:o.position.clone()})
  }
  const basis=new THREE.Matrix3(),upstream=new THREE.Matrix3();
  const diff=new THREE.Vector3(),delta=new THREE.Vector3();
  function arrange(amount){
    // Transfer an engine-space vector to each animated mesh's parent space.
    // The inverse linear transform accounts for rotation and valve spring scale.
    anchor.updateWorldMatrix(true,true);
    basis.setFromMatrix4(anchor.matrixWorld);
    for(const {items,offset,begin,end} of units.values()){
      const u=THREE.MathUtils.clamp((amount*100-begin)/(end-begin),0,1);
      diff.copy(offset).multiplyScalar(u*u*(3-2*u)).applyMatrix3(basis);
      let parent=null;
      for(const {o,datum} of items){
        o.position.copy(datum);
        if(!u)continue;
        if(parent!==o.parent){
          parent=o.parent;
          upstream.setFromMatrix4(parent.matrixWorld).invert();
          delta.copy(diff).applyMatrix3(upstream)
        }
        o.position.add(delta)
      }
    }
  }
  const catalogue=Object.entries(book).map(([id,d],i)=>{
    const unit=units.get(id),kind=id.split('.')[0];
    if(!unit)return null;
    const count=unit.items.reduce((s,{o})=>s+o.userData.pieces.length,0);
    return {id,title:d.label,number:String(i+1).padStart(2,'0'),count,core:essentials.has(kind),
      moves:['rotor','chain','cams','valves'].includes(kind)}
  }).filter(Boolean);
  function inspectGroup(id){
    const list=units.get(id).items;
    const [type,side]=id.split('.');
    const z=side==='R'?-1:1;
    const box=new THREE.Box3();
    anchor.updateWorldMatrix(true,true);
    for(const {o} of list)box.expandByObject(o,true);
    const centre=box.getCenter(new THREE.Vector3());
    const radius=box.getSize(new THREE.Vector3()).length()*.5;
    let v=[-.69,.74,1.45*z];
    if(['chain','belt'].includes(type))v=[-2.8,.42,.71*z];
    if(['air','guards','headers','turbo','box','pipes','tail'].includes(type))v=[1.5,1.14,2.31*z];
    if(['case','liners','seal','heads','stud','nuts','valves'].includes(type))v=[.86,1.61,1.47*z];
    if(['cams','caps','rotor','plugs','fuel','coils'].includes(type))v=[-.8,.65,2.44*z];
    if(type==='valves')v=[-.38,.45,-1.6*z];
    if(type==='plugs')v=[-.82,.51,-1.83*z];
    if(type==='stud')v=[.68,.3,-1.6*z];
    const eye=centre.clone().add(new THREE.Vector3(...v).setLength(3.22*radius));
    // Frame the geometry at the present crank angle, including the raised
    // ends of pipes and looms. Reserve some room for orbiting and motion.
    const toCamera=new THREE.Matrix4().lookAt(eye,centre,new THREE.Vector3(0,1,0)).setPosition(eye).invert();
    const q=new THREE.Vector3(),m=new THREE.Matrix4();
    let h=.682,vspan=.51;
    for(const {o} of list){
       const pos=o.geometry.attributes.position;
       m.multiplyMatrices(toCamera,o.matrixWorld);
       for(let i=0;i<pos.count;i++){
          q.fromBufferAttribute(pos,i).applyMatrix4(m);
          h=Math.max(h,2*Math.abs(q.x/q.z)/.875);
          vspan=Math.max(vspan,2*Math.abs(q.y/q.z)/.825)
       }
    }
    return {centre,eye,h,vspan}
  }
  return {arrange,catalogue,inspectGroup};
}

