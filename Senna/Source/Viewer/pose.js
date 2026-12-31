// Static glTF 2.0 snapshots from the actual interactive mesh buffers. Only the
// current pose is written. No new dependency, external file or network request.
const copy=value=>JSON.parse(JSON.stringify(value));
const four=n=>Math.ceil(n/4)*4;
const append=(list,x)=>list.push(x)-1;
const clamp=x=>Math.max(0,Math.min(1,x));
const normalise=(n,i)=>{
  const len=Math.hypot(n[i],n[i+1],n[i+2]);
  if(len>1e-16){n[i]/=len;n[i+1]/=len;n[i+2]/=len}
  else{n[i]=0;n[i+1]=1;n[i+2]=0}
};

// Keep only a small copy of the paint definitions and the embedded weave.
// Retaining references to the glTF parser would pin the entire decompressed GLB.
export function rememberFinish(model,buffer){
  const doc=model.parser.json,views=doc.bufferViews;
  const offset=28+new DataView(buffer).getUint32(12,true);
  const originals=new WeakMap();
  model.scene.traverse(o=>{
    if(!o.isMesh)return;
    const a=model.parser.associations.get(o);
    const j=doc.meshes[a?.meshes]?.primitives[a?.primitives||0]?.material;
    const def=doc.materials[j]||doc.materials.find(x=>x.name===o.material.name);
    if(def)originals.set(o.material,copy(def));
  });
  const images=doc.images.map(img=>{
     const v=views[img.bufferView],start=offset+(v.byteOffset||0);
     return {info:copy(img),data:new Uint8Array(buffer.slice(start,start+v.byteLength))}
  });
  return {images,originals,textures:copy(doc.textures),samplers:copy(doc.samplers)}
}

// The batch geometry belongs to a moving local frame. Bake the current affine
// transform, applying the inverse transpose for non-uniform strut/spring scales.
function piece(src,start,end){
  const attr=src.geometry.attributes,index=src.geometry.index.array.subarray(start*3,end*3);
  const m=src.matrixWorld.elements;
  let lo=Infinity,hi=-1;
  for(let i=0;i<index.length;i++){lo=Math.min(index[i],lo);hi=Math.max(index[i],hi)}
  if(hi<lo)return;
  const n=hi-lo+1;
  const tri=n<=65535?new Uint16Array(index.length):new Uint32Array(index.length);
  const X=m[5]*m[10]-m[6]*m[9],Y=m[6]*m[8]-m[4]*m[10],Z=m[4]*m[9]-m[5]*m[8];
  const D=m[9]*m[2]-m[10]*m[1],E=m[10]*m[0]-m[8]*m[2],F=m[8]*m[1]-m[9]*m[0];
  const G=m[1]*m[6]-m[2]*m[5],H=m[2]*m[4]-m[0]*m[6],I=m[0]*m[5]-m[1]*m[4];
  const flip=X*m[0]+Y*m[1]+Z*m[2]<0,sign=flip?-1:1;
  for(let i=0;i<tri.length;i+=3){
    tri[i]=index[i]-lo;tri[i+1]=index[i+(flip?2:1)]-lo;tri[i+2]=index[i+(flip?1:2)]-lo;
  }
  const A=attr.position.array,B=attr.normal.array;
  const p=new Float64Array(3*n),q=new Float32Array(3*n);
  for(let i=0,j=lo*3;i<3*n;i+=3,j+=3){
    const x=A[j],y=A[j+1],z=A[j+2],a=B[j],b=B[j+1],c=B[j+2];
    p[i]=m[0]*x+m[4]*y+m[8]*z+m[12];
    p[i+1]=m[1]*x+m[5]*y+m[9]*z+m[13];
    p[i+2]=m[2]*x+m[6]*y+m[10]*z+m[14];
    q[i]=(a*X+b*D+c*G)*sign;q[i+1]=(a*Y+b*E+c*H)*sign;q[i+2]=(a*Z+b*F+c*I)*sign;
    normalise(q,i);
  }
  const uv=attr.uv?.array.subarray(lo*2,(hi+1)*2);
  const rgb=attr.color?.array.subarray(lo*4,(hi+1)*4);
  return {p,q,uv,rgb,tri}
}

// Retain the positive half-space, interpolate UVs, smooth normals and AO at
// shared edge intersections and preserve the open section seen in the viewer.
function slice(g,plane){
  const {p,q,uv,rgb,tri}=g,n=p.length/3,dist=new Float64Array(n);
  const {x,y,z}=plane.normal;
  let keep=0;
  for(let i=0;i<n;i++){
     const s=x*p[3*i]+y*p[3*i+1]+z*p[3*i+2]+plane.constant;
     dist[i]=Math.abs(s)<1e-9?0:s;
     if(dist[i]>=0)keep++;
  }
  if(!keep)return;
  if(keep===n)return g;
  const v=[],u=[],normal=[],color=[],ii=[];
  const emitted=new Int32Array(n).fill(-1),edges=new Map();
  function vertex(i){
     if(emitted[i]!==-1)return emitted[i];
     const k=v.length/3,a=3*i;
     v.push(p[a],p[a+1],p[a+2]);normal.push(q[a],q[a+1],q[a+2]);
     if(uv)u.push(uv[2*i],uv[2*i+1]);
     if(rgb)color.push(rgb[i*4],rgb[i*4+1],rgb[i*4+2],rgb[i*4+3]);
     emitted[i]=k;return k
  }
  function boundary(i,j){
     if(dist[i]===0)return vertex(i);
     if(dist[j]===0)return vertex(j);
     const key=i<j?i*n+j:j*n+i;
     if(edges.has(key))return edges.get(key);
     const k=v.length/3,t=dist[i]/(dist[i]-dist[j]);
     function put(a,b,d,byte=false){
        for(let l=0;l<d;l++){
           const value=a[i*d+l]*(1-t)+a[j*d+l]*t;
           b.push(byte?Math.round(value):value);
        }
     }
     put(p,v,3);put(q,normal,3);normalise(normal,k*3);
     if(uv)put(uv,u,2);
     if(rgb)put(rgb,color,4,true);
     edges.set(key,k);return k;
  }
  const poly=[];
  for(let k=0;k<tri.length;k+=3){
     const a=tri[k],b=tri[k+1],c=tri[k+2];
     if(dist[a]<0&&dist[b]<0&&dist[c]<0)continue;
     if(dist[a]>=0&&dist[b]>=0&&dist[c]>=0){ii.push(vertex(a),vertex(b),vertex(c));continue}
     poly.length=0;
     let prev=c;
     for(let j=0;j<3;j++){
       const now=tri[k+j];
       if((dist[prev]>=0)!==(dist[now]>=0))poly.push(boundary(prev,now));
       if(dist[now]>=0)poly.push(vertex(now));
       prev=now;
     }
     for(let i=2;i<poly.length;i++){
       const [r,s,t]=[poly[0],poly[i-1],poly[i]];
       if(r!==s&&s!==t&&r!==t)ii.push(r,s,t);
     }
  }
  if(!ii.length)return;
  return {p:v,q:new Float32Array(normal),uv:uv&&new Float32Array(u),rgb:rgb&&new Uint8Array(color),
          tri:v.length/3<=65535?new Uint16Array(ii):new Uint32Array(ii)}
}

function centre(p){
  const a=[Infinity,Infinity,Infinity],b=[-Infinity,-Infinity,-Infinity];
  for(let j=0;j<p.length;j+=3)for(let i=0;i<3;i++){
    a[i]=Math.min(a[i],p[j+i]);b[i]=Math.max(b[i],p[j+i]);
  }
  const mid=a.map((x,i)=>(x+b[i])*.5);
  const position=new Float32Array(p.length);
  for(let j=0;j<p.length;j+=3){
    position[j]=p[j]-mid[0];position[j+1]=p[j+1]-mid[1];position[j+2]=p[j+2]-mid[2]
  }
  return {mid,position,min:a.map((v,i)=>Math.fround(v-mid[i])),max:b.map((v,i)=>Math.fround(v-mid[i]))}
}


// Bounded accumulation avoids one giant concatenated array on top of the GLB.
function binaryPackage(doc){
  const blocks=[];
  let chunk=new Uint8Array(4*1024*1024),cursor=0,base=0;
  function flush(){
    if(!cursor)return;
    blocks.push(new Blob([chunk.subarray(0,cursor)]));base+=cursor;cursor=0;
  }
  function put(data,target){
    if(!data.byteLength)throw Error('A GLB view cannot be empty');
    const bytes=new Uint8Array(data.buffer,data.byteOffset,data.byteLength);
    const n=four(bytes.length);
    if(cursor+n>chunk.length)flush();
    if(n>chunk.length)chunk=new Uint8Array(n);
    const loc=base+cursor;
    chunk.set(bytes,cursor);chunk.fill(0,cursor+bytes.length,cursor+n);cursor+=n;
    return append(doc.bufferViews,{buffer:0,byteOffset:loc,byteLength:bytes.length,...(target?{target}:{})})
  }
  function stream(attr,type,options={}){
    const componentType=attr instanceof Uint8Array?5121:attr instanceof Uint16Array?5123:attr instanceof Uint32Array?5125:5126;
    const count=attr.length/({SCALAR:1,VEC2:2,VEC3:3,VEC4:4}[type]);
    const bufferView=put(attr,type==='SCALAR'?34963:34962);
    return append(doc.accessors,{bufferView,componentType,count,type,...options})
  }
  function finish(){
     flush();
     doc.buffers=[{byteLength:base}];
     const utf=new TextEncoder().encode(JSON.stringify(doc)),J=four(utf.byteLength);
     const header=new Uint8Array(20+J+8),v=new DataView(header.buffer);
     [0x46546c67,2,28+J+base,J,0x4e4f534a].forEach((x,i)=>v.setUint32(4*i,x,true));
     header.fill(32,20,20+J);header.set(utf,20);
     v.setUint32(20+J,base,true);v.setUint32(24+J,0x004e4942,true);
     return new Blob([header,...blocks],{type:'model/gltf-binary'})
  }
  return {stream,put,finish}
}

export function makeSnapshot({finish,parts,only,plane,pose,includeInner=false}){
  const doc={asset:{version:'2.0',generator:'P15 / Senna · showroom',extras:{sennaPose:pose}},
    scene:0,scenes:[{name:'McLaren Senna · '+pose.view,nodes:[]}],nodes:[],meshes:[],materials:[],accessors:[],bufferViews:[]};
  const {put,stream,finish:pack}=binaryPackage(doc),used=new Set(),materials=new Map(),definitions=new Map(),groups=new Map();
  function material(mat){
    if(materials.has(mat))return materials.get(mat);
    const source=finish.originals.get(mat);
    if(!source)throw Error('Missing original material '+mat.name);
    const entry=copy(source),e=entry.extras||{},pbr=entry.pbrMetallicRoughness;
    if(e.paint||e.accent||e.code==='C08'||['L01','L02','L03'].includes(e.code)){
      pbr.baseColorFactor=[...mat.color.toArray().map(clamp),1];
    }
    if(e.power&&mat.emissiveIntensity===0){
       entry.emissiveFactor=[0,0,0];
       if(entry.extensions)delete entry.extensions.KHR_materials_emissive_strength;
    }
    if(entry.extensions&&!Object.keys(entry.extensions).length)delete entry.extensions;
    for(const k in entry.extensions)used.add(k);
    if(pbr.baseColorTexture&&!doc.images){
      doc.textures=finish.textures;doc.samplers=finish.samplers;
      doc.images=finish.images.map(it=>({...it.info,bufferView:put(it.data)}))
    }
    const key=JSON.stringify(entry);
    let num=definitions.get(key);
    if(num===undefined){num=append(doc.materials,entry);definitions.set(key,num)}
    materials.set(mat,num);return num;
  }
  let triangles=0;
  function write(src,name,start,end){
    let obj=piece(src,start,end);
    if(!obj)return;
    if(plane&&!only)obj=slice(obj,plane);
    if(!obj)return;
    const {part,collection}=src.userData;
    const {mid,position,min,max}=centre(obj.p);
    const attributes={POSITION:stream(position,'VEC3',{min,max}),NORMAL:stream(obj.q,'VEC3')};
    if(obj.uv)attributes.TEXCOORD_0=stream(obj.uv,'VEC2');
    if(obj.rgb)attributes.COLOR_0=stream(obj.rgb,'VEC4',{normalized:true});
    const primitive={attributes,indices:stream(obj.tri,'SCALAR'),material:material(src.material)};
    const mesh=append(doc.meshes,{name,primitives:[primitive]});
    const node={name,mesh,extras:{part,collection}};
    if(only)node.extras.sourceCenter=mid;
    else node.translation=mid;
    let container=doc.scenes[0];
    if(!only){
        if(!groups.has(part)){
          const group={name:part,children:[]};
          container.nodes.push(append(doc.nodes,group));groups.set(part,group);
        }
        container=groups.get(part);
    }
    (container.children||container.nodes).push(append(doc.nodes,node));
    triangles+=obj.tri.length/3;
  }
  if(only)write(only.src,only.name,only.start,only.end);
  else for(const src of parts){
    if(!src.visible&&!(includeInner&&src.userData.part==='internals'))continue;
    let start=0;
    for(const [end,name] of src.userData.pieces){
       write(src,name,start,end);start=end;
    }
  }
  if(!doc.meshes.length)return null;
  if(used.size)doc.extensionsUsed=Array.from(used);
  return {blob:pack(),count:doc.meshes.length,triangles}
}

