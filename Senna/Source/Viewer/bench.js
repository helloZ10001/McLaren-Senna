import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

// Reconstruct one original object in a small independent scene. This keeps the
// active camera, clipping plane, drivetrain phase and original mesh untouched.
function slice({src,start,end}){
 const input=src.geometry,index=input.index.array.slice(start*3,end*3);
 let lo=index[0],hi=index[0];
 for(let v of index){if(v<lo)lo=v;if(v>hi)hi=v}
 for(let i=0;i<index.length;i++)index[i]-=lo;
 const out=new THREE.BufferGeometry();
 out.setIndex(new THREE.BufferAttribute(index,1));
 for(const [k,a] of Object.entries(input.attributes)){
    const n=a.itemSize;
    const array=a.array.slice(lo*n,(hi+1)*n);
    out.setAttribute(k,new THREE.BufferAttribute(array,n,a.normalized));
 }
 src.updateWorldMatrix(true,false);
 out.applyMatrix4(src.matrixWorld);
 out.computeBoundingSphere();
 const {radius,center}=out.boundingSphere;
 const size=out.boundingBox||new THREE.Box3().setFromBufferAttribute(out.attributes.position);
 const delta=size.getSize(new THREE.Vector3());
 const pos=center.clone();
 out.translate(-center.x,-center.y,-center.z);
 out.scale(1/radius,1/radius,1/radius);
 out.computeBoundingSphere();
 return {geo:out,pos,dimensions:[delta.x,delta.z,delta.y].map(x=>+(1000*x).toFixed(2))};
}
export function makeBench({renderer,scene,camera,controls,invalidate}){
 const desk=new THREE.Scene();
 desk.environment=scene.environment;
 const soft=new THREE.HemisphereLight(0xf0f8ff,0xb8b2aa,.84);
 const main=new THREE.DirectionalLight(0xfff4e8,1.47),kick=new THREE.DirectionalLight(0xdaefff,1.36);
 main.position.set(-3,6,4);kick.position.set(3,3,-4);
 desk.add(soft,main,kick);
 const cam=new THREE.PerspectiveCamera(40,1,.0009,68);
 let orbit=null,mesh=null,enabled=false,lastAspect=-1;
 function fit(){
   if(camera.aspect===lastAspect)return;
   const aspect=camera.aspect;lastAspect=aspect;
   cam.aspect=aspect;
   cam.fov=THREE.MathUtils.radToDeg(2*Math.atan(.341/Math.min(1,aspect)));
   cam.updateProjectionMatrix();invalidate()
 }
 function clean(){
   if(!mesh)return;
   mesh.removeFromParent();mesh.geometry.dispose();mesh=null;
   orbit.dispose();orbit=null;
 }
 function open(hit,search=false){
   if(!mesh)enabled=controls.enabled;
   clean();
   controls.enabled=false;
   const {geo,pos,dimensions}=slice(hit);
   mesh=new THREE.Mesh(geo,hit.src.material);desk.add(mesh);
   const delta=camera.position.clone().sub(pos);
   if(search||delta.lengthSq()<.0001)delta.set(-1.1,.56,2.4);
   cam.position.copy(delta.setLength(4.55));cam.lookAt(0,0,0);
   orbit=new OrbitControls(cam,renderer.domElement);
   orbit.minDistance=.014;orbit.maxDistance=15;orbit.enableDamping=true;orbit.dampingFactor=.105;orbit.zoomSpeed=1.19;
   orbit.addEventListener('change',invalidate);
   document.body.classList.add('solo');
   lastAspect=-1;fit();
   const tangent=Math.tan(THREE.MathUtils.degToRad(cam.fov)*.5);
   const q=cam.quaternion.clone().invert(),v=new THREE.Vector3(),p=geo.attributes.position;
   let dist=2.95;
   for(let i=0;i<p.count;i++){
      v.fromBufferAttribute(p,i).applyQuaternion(q);
      dist=Math.max(dist,v.z+Math.abs(v.x)/(.66*camera.aspect*tangent),v.z+Math.abs(v.y)/(.72*tangent));
   }
   cam.position.setLength(dist);
   orbit.update();invalidate();
   return dimensions;
 }
 function close(){
   if(!mesh)return;
   clean();controls.enabled=enabled;document.body.classList.remove('solo');
   renderer.shadowMap.needsUpdate=true;invalidate();
 }
 function render(){
    if(!mesh){renderer.render(scene,camera);return}
    const prev=renderer.clippingPlanes;
    try{
      renderer.clippingPlanes=[];
      desk.environmentIntensity=Math.max(.34,scene.environmentIntensity);
      renderer.render(desk,cam)
    }finally{renderer.clippingPlanes=prev}
 }
 return {active:()=>!!mesh,open,close,render,update(){if(mesh){fit();orbit.update()}}}
}
