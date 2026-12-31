// Orthographic projections for the McLaren Senna model. Requires only Node.
'use strict';
const fs=require('node:fs'), path=require('node:path');
const [model,folder,choice='all',spec='auto']=process.argv.slice(2);
if(!model||!folder)throw Error('node line.cjs McLaren_Senna.glb OutputFolder [Side,...|all] [density]');
const buf=fs.readFileSync(model), length=buf.readUInt32LE(12), data=JSON.parse(buf.toString('utf8',20,20+length));
const density={"Side":2,"Right":2,"Section":2,"Centre":2,"Plan":1.85,"Underside":1.85,"Overview":1.85,"Front":1.6,"Tail":1.6,"Open":1.6,"Caliper":1.32,"Wheel":1.32,"Bore":1.32,"Cylinder":1.53,"V8":1.53,"Timing":1.53,"Spread":1.65,"Chassis":1.65,"Tub":1.65,"Suspension":1.65,"WheelSet":1.65};
if(!['auto','probe'].includes(spec)&&!(+spec>0))throw Error('Expected numeric density, auto or probe.');
fs.mkdirSync(folder,{recursive:true});
const begin=performance.now();
const log=(...args)=>console.log(((performance.now()-begin)*.001).toFixed(1),...args);
const X=[1,0,0],Y=[0,1,0],Z=[0,0,1];
const mul=(v,k)=>v.map(x=>x*k),neg=v=>mul(v,-1),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const sub=(v,w)=>v.map((x,i)=>x-w[i]),add=(v,w)=>v.map((x,i)=>x+w[i]),norm=v=>mul(v,1/Math.hypot(...v));
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x];
const side=[X,neg(Y),Z],front=[Z,neg(Y),neg(X)],tail=[neg(Z),neg(Y),X],top=[X,Z,Y];
function iso(cam){const depth=norm(cam),right=norm(cross(Y,depth));return [right,cross(right,depth),depth]}
const plans={
  Side:{basis:side,center:[2371.5,614,0],width:5000,height:1500},
  Right:{basis:[neg(X),neg(Y),neg(Z)],center:[2371.5,614,0],width:5000,height:1500},
  Front:{basis:front,center:[2371.5,614,0],width:2400,height:1500},
  Tail:{basis:tail,center:[2371.5,614,0],width:2400,height:1500},
  Plan:{basis:top,center:[2371.5,0,0],width:5000,height:2400},
  Open:{basis:front,center:[2371.5,908.5,0],width:3200,height:2050,open:1},
  Section:{basis:side,center:[2371.5,614,0],width:5000,height:1500,cut:356},
  Centre:{basis:side,center:[2371.5,614,0],width:5000,height:1500,cut:0},
  Chassis:{basis:iso([.67,.60,1]),center:[2497.1,328.6,46.9],width:4400,height:2300,show:'chassis'},
  V8:{basis:iso([.87,.68,1]),center:[3472.2,610.4,19.9],width:1700,height:1300,show:'engine'},
  Timing:{basis:iso([-.88,.34,.29]),center:[3225.2,466.1,-16.3],width:810,height:600,show:'internals'},
  Cylinder:{basis:front,center:[0,518,0],width:1250,height:900,cut:-3173.5,show:'engine'},
  Wheel:{basis:side,center:[1214,323,827],width:750,height:750,show:'wheel'},
  Suspension:{basis:iso([1,.42,.54]),center:[1243.2,353.7,566.2],width:900,height:650,show:'suspension'},
  WheelSet:{basis:iso([1,.42,.54]),center:[1156.4,220.7,1494.9],width:1400,height:800,show:'wheel',spread:1},
  Tub:{basis:iso([-.76,.75,1]),center:[2012,579.5,-53.2],width:2500,height:1950,show:'tub'},
  Overview:{basis:iso([-.92,.279,1]),center:[2410,662,22],width:4720,height:2190},
  Underside:{basis:[X,neg(Z),neg(Y)],center:[2371.5,0,0],width:5000,height:2400},
  Bore:{basis:iso([.59,.78,1]),center:[3238.8,381,-11.4],width:780,height:780,show:'block'},
  Caliper:{basis:iso([-.63,.40,1]),center:[1221.6,320,878.4],width:455,height:455,show:'brake'},
  Spread:{basis:iso([-.53,.48,1]),center:[2481.1,1416.5,-7.1],width:8450,height:5150,spread:1}
};
const U16=5123,F32=5126;
function stream(ix){
  const a=data.accessors[ix],v=data.bufferViews[a.bufferView],loc=buf.byteOffset+28+length+(v.byteOffset||0)+(a.byteOffset||0);
  const T=a.componentType===U16?Uint16Array:a.componentType===F32?Float32Array:Uint32Array;
  return new T(buf.buffer,loc,a.count*(a.type==='VEC3'?3:a.type==='VEC4'?4:1));
}
const transform=(a,b)=>[0,1,2].map(i=>dot(a[i],b));
function rot([x,y,z,w],[a,b,c]){
  return [[(1-2*(y*y+z*z))*a,2*(x*y-z*w)*b,2*(x*z+y*w)*c],
          [2*(x*y+z*w)*a,(1-2*(x*x+z*z))*b,2*(y*z-x*w)*c],
          [2*(x*z-y*w)*a,2*(y*z+x*w)*b,(1-2*(x*x+y*y))*c]];
}
function combine(a,b){return a.map(row=>[0,1,2].map(j=>row[0]*b[0][j]+row[1]*b[1][j]+row[2]*b[2][j]))}
function collect(plan,scale,W,H){
  const meshes=[];
  const B=plan.basis;
  const start=add(transform(B,sub(plan.datum||[2371.5,0,0],plan.center)),[W/(2*scale),H/(2*scale),0]);
  const P=B.map(r=>mul(r,scale*1000));
  function visit(id,m,pos){
    const n=data.nodes[id],{part,collection,mount,control,offset,vector,angle}=n.extras||{};
    let q=n.rotation||[0,0,0,1],t=n.translation||[0,0,0],s=n.scale||[1,1,1];
    if(plan.unit&&n.extras?.unit&&n.mesh===undefined){
      const k=n.extras.unit;
      if(plan.unit!=='*'&&k!==plan.unit)return;
      if(plan.allow&&!plan.allow.has(k.split('.')[0]))return;
      if(plan.spreadV8){
        const [x,y,z]=plan.spreadV8[k].offset;
        t=add(t,mul([x,z,-y],.001))
      }
    }
    if(plan.open&&control?.startsWith('Door.'))q=[...mul(vector,Math.sin(angle*.5)),Math.cos(angle*.5)];
    if(plan.spread&&offset)t=add(t,mul(offset,plan.spread));
    const r=combine(m,rot(q,s)),o=add(pos,transform(m,t));
    if(n.mesh!==undefined){
      if(plan.show==='tub'&&(!/^(Cage|MonoCage)  \|/.test(n.name)||/heel plate|suede/.test(n.name)))return;
      if(plan.show==='block'&&(!/^(M840TR  \|  (crankcase|lower girdle|Water jacket|dry sump|sump gasket)|Girdle  \||Sump  \||Cylinder  \|  casting rib|Block  \||Bearing  \||Liner  \||Head  \|  tie rod|Casting  \||Crank  \||Rod  \||Piston  \|)/.test(n.name)||/^Bearing  \|  (bushing|flange)/.test(n.name)))return;
      if(plan.show==='suspension'&&!(collection==='RCC II.F.L'||part==='wheel'&&collection?.startsWith('Front.L')&&/(Caliper|CCM-R)/.test(collection)))return;
      if(plan.show==='wheel'&&!(part==='wheel'&&collection?.startsWith('Front.L')))return;
      if(plan.show==='engine' && !['engine','internals'].includes(part))return;
      if(plan.show==='brake' && !(part==='wheel'&&collection?.startsWith('Front.L')&&/(Caliper|CCM-R)/.test(collection)))return;
      if(plan.show==='internals'&&part!=='internals')return;
      if(plan.show==='chassis'&&!['wheel','engine','internals','chassis','structure'].includes(part))return;
      for(const p of data.meshes[n.mesh].primitives){
        const material=data.materials[p.material],glass=material.alphaMode==='BLEND';
        const points=stream(p.attributes.POSITION),ind=stream(p.indices);
        const offset3=o;
        const at=data.accessors[p.attributes.POSITION];
        if(plan.cut!==undefined){
          const min=r[2].reduce((v,k,i)=>v+k*(k<0?at.max[i]:at.min[i]),o[2]);
          if(min>plan.cut*scale+.001)return;
        }
        meshes.push({r,o:offset3,id,points,ind,name:n.name,part,glass,mat:material.name.slice(0,3)});
      }
    }
    if(n.children)for(const child of n.children)visit(child,r,o);
  }
  for(const rt of data.scenes[data.scene||0].nodes)visit(rt,P,mul(start,scale));
  return meshes;
}
function project(m){
  const {r,o,points:a}=m,p=new Float64Array(a.length);
  const [[a0,a1,a2],[b0,b1,b2],[c0,c1,c2]]=r;
  for(let i=0;i<a.length;i+=3){
    let x=a[i],y=a[i+1],z=a[i+2];
    p[i]=a0*x+a1*y+a2*z+o[0];p[i+1]=b0*x+b1*y+b2*z+o[1];p[i+2]=c0*x+c1*y+c2*z+o[2];
  }
  return p;
}
function draw(name,plan){
  log(name);
  if(plan.unit){
    let l=Infinity,r=-Infinity,b=Infinity,t=-Infinity;
    for(const m of collect(plan,1,0,0)){
      const a=project(m);
      for(let i=0;i<a.length;i+=3){
        const x=a[i],y=a[i+1];l=Math.min(l,x);r=Math.max(r,x);b=Math.min(b,y);t=Math.max(t,y);
      }
    }
    if(!Number.isFinite(l))throw new Error('No geometry for '+name);
    plan.center=add(mul(plan.basis[0],.5*(l+r)),mul(plan.basis[1],.5*(b+t)));
    plan.width=Math.ceil((r-l)*1.05+2);plan.height=Math.ceil((t-b)*1.05+2);
    density[name]=plan.edge/5000*Math.min(1,plan.width/plan.height);
  }
  const factor=spec==='probe'?1:spec==='auto'?(density[name]||1.3):+spec;
  const scale=5000*factor/plan.width,W=Math.round(plan.width*scale),H=Math.round(plan.height*scale);
  const C=plan.cut===undefined?Infinity:plan.cut*scale;
  const meshes=collect(plan,scale,W,H);
  if(spec==='probe'){
    let x1=1e9,x2=-1e9,y1=1e9,y2=-1e9;
    for(const m of meshes){
      const p=project(m);
      for(let i=0;i<p.length;i+=3){
        if(p[i+2]>C)continue;
        x1=Math.min(x1,p[i]);x2=Math.max(x2,p[i]);y1=Math.min(y1,p[i+1]);y2=Math.max(y2,p[i+1]);
      }
    }
    const dx=(x1+x2-W)/scale/2,dy=(y1+y2-H)/scale/2;
    const centre=add(add(plan.center,mul(plan.basis[0],dx)),mul(plan.basis[1],dy));
    console.log([name,meshes.length,centre.map(q=>Math.round(q*10)/10).join(','),Math.round((x2-x1)/scale),Math.round((y2-y1)/scale)].join(' '));return;
  }
  const depth=new Float32Array(W*H).fill(-Infinity),who=new Uint16Array(W*H);
  const windowZ=new Float32Array(W*H).fill(-Infinity);
  log('project',meshes.length,W,H);
  for(const m of meshes){
    const p=project(m),I=m.ind,T=m.glass?windowZ:depth;
    for(let j=0;j<I.length;j+=3){
      let a=3*I[j],b=3*I[j+1],c=3*I[j+2];
      const x0=p[a],y0=p[a+1],z0=p[a+2];
      const x1=p[b],y1=p[b+1],z1=p[b+2],x2=p[c],y2=p[c+1],z2=p[c+2];
      if(z0>C&&z1>C&&z2>C)continue;
      const l=Math.max(0,Math.ceil(Math.min(x0,x1,x2))),r=Math.min(W-1,Math.floor(Math.max(x0,x1,x2)));
      if(l>r)continue;
      const top=Math.max(0,Math.ceil(Math.min(y0,y1,y2))),bot=Math.min(H-1,Math.floor(Math.max(y0,y1,y2)));
      if(top>bot)continue;
      let ax=x1-x0,ay=y1-y0,bx=x2-x0,by=y2-y0;
      const den=ax*by-ay*bx;
      if(Math.abs(den)<1e-9)continue;
      const ux=by/den,uy=-bx/den,vx=-ay/den,vy=ax/den,uz=z1-z0,vz=z2-z0;
      const k=m.id+1;
      for(let y=top;y<=bot;y++){
        let u=ux*(l-x0)+uy*(y-y0),v=vx*(l-x0)+vy*(y-y0);
        for(let x=l,i=l+y*W;x<=r;x++,i++,u+=ux,v+=vx){
          if(u>=-1e-8&&v>=-1e-8&&u+v<=1.00000001){
            const z=z0+u*uz+v*vz;
            if(z<=C&&z>T[i]){T[i]=z;if(!m.glass)who[i]=k}
          }
        }
      }
    }
  }
  log('z pass');
  // The atlas uses this visibility index to place callouts on actual
  // projected surfaces. It isn't a rendered bitmap in the delivered PDF.
  if(plan.spreadV8)require('./Powertrain/plates.cjs').visibility(data,plan,who,W,H,path.join(folder,name+'.vis'));


  const layers=Array.from({length:5},()=>[]);
  const cosA=Math.cos(Math.PI*32/180),cosB=Math.cos(Math.PI*62/180);
  let ecount=0,cutCount=0;
  function cutEdge(a,b,c,p){
    let x0=p[a],y0=p[a+1],z0=p[a+2],z1=p[b+2],z2=p[c+2];
    const u=(C-z0)/(z1-z0),v=(C-z0)/(z2-z0);
    const ax=x0+(p[b]-x0)*u,ay=y0+(p[b+1]-y0)*u,bx=x0+(p[c]-x0)*v,by=y0+(p[c+1]-y0)*v;
    if(Math.abs(ax-bx)+Math.abs(ay-by)>.02){layers[4].push([ax,ay,bx,by]);cutCount++}
  }
  function trace(m,p,a,b,style){
    let ax=p[a],ay=p[a+1],az=p[a+2],bx=p[b],by=p[b+1],bz=p[b+2];
    if(az>C&&bz>C)return;
    let dx=bx-ax,dy=by-ay,dz=bz-az;
    if(az>C){const t=(C-az)/dz;ax+=dx*t;ay+=dy*t;dx=bx-ax;dy=by-ay;dz=bz-C;az=C}
    else if(bz>C){const t=(C-az)/dz;dx*=t;dy*=t;dz*=t}
    const len=Math.sqrt(dx*dx+dy*dy);
    if(len<.08*factor)return;
    const n=Math.max(1,Math.ceil(len/1.15));
    const bias=.36+.46*Math.min(Math.abs(dz)/len,2.75),oid=m.id+1;
    let last=-1,from=0;
    for(let j=0;j<=n;j++){
      let color=-1;
      if(j<n){
        const t=(j+.5)/n,x=ax+t*dx,y=ay+t*dy,z=az+t*dz,i=(Math.round(y)*W+Math.round(x));
        const aft=depth[i];
        // Sample the four corners of the pixel footprint as the triangle may
        // point straight at the eye. Avoid leaking creases through near faces.
        if(x>=1&&x<W-1&&y>=1&&y<H-1){
          const k=(y|0)*W+(x|0);
          let test=aft;
          if(z<aft-bias)test=Math.min(depth[k],depth[k+1],depth[k+W],depth[k+W+1]);
          if(z>=test-bias||who[i]===oid&&z>=aft-1.5){
            const glass=windowZ[i];
            if(!m.glass&&glass>z+1.4&&Math.min(windowZ[k],windowZ[k+1],windowZ[k+W],windowZ[k+W+1])>z+.65)color=0;
            else if(m.glass&&glass>z+2)color=0;
            else{
              color=style;
              if(!m.glass&&style>=2&&
                (depth[i-W]===-Infinity||depth[i+W]===-Infinity||depth[i+1]===-Infinity||depth[i-1]===-Infinity))color=3;
              else if(m.mat==='R02'||m.mat==='R03'||m.mat==='C07')color=1;
            }
          }
        }
      }
      if(color!==last){
        if(last>=0)layers[last].push([ax+dx*from/n,ay+dy*from/n,ax+dx*j/n,ay+dy*j/n]);
        last=color;from=j;
      }
    }
    ecount++;
  }
  for(const m of meshes){
    const p=project(m),I=m.ind;
    // Weld identical positions within a single part, including split UV seams.
    const lut=new Map(),ids=new Uint32Array(p.length/3);
    const n=ids.length;
    let minz=Infinity;
    let x0=Infinity,y0=Infinity,z0=Infinity;
    const weld=.005*factor;
    for(let i=0;i<p.length;i+=3){x0=Math.min(x0,p[i]);y0=Math.min(y0,p[i+1]);z0=Math.min(z0,p[i+2])}
    const packxy=2**20,packz=2**12;
    for(let i=0;i<n;i++){
      let k=i*3;
      const x=Math.round((p[k]-x0)/weld),y=Math.round((p[k+1]-y0)/weld),z=Math.round((p[k+2]-z0)/weld);
      // Use the position bits, with a separate bucket for deep meshes.
      const key=((x*packxy+y)*packz + z%packz);
      let q=lut.get(key);
      if(q===undefined||Math.abs(p[3*q+2]-p[k+2])>weld*2){ids[i]=i;lut.set(key,i)}
      else ids[i]=q;
      minz=Math.min(minz,p[k+2]);
    }
    if(minz>C)continue;
    const normal=new Float32Array(I.length);
    const edges=new Map();
    function edge(a,b,j){
      if(a===b)return;
      let key=a<b?a*n+b:b*n+a;
      let k=edges.get(key);
      if(k===undefined){edges.set(key,j);return}
      edges.delete(key);
      let d=normal[j]*normal[k]+normal[j+1]*normal[k+1]+normal[j+2]*normal[k+2];
      let dotcam=normal[j+2]*normal[k+2];
      const silhouette=dotcam< -1e-12||dotcam===0&&(normal[j+2]||normal[k+2]);
      if(silhouette||d<cosA)trace(m,p,3*a,3*b,silhouette||d<cosB?2:1);
    }
    for(let j=0;j<I.length;j+=3){
      const u=ids[I[j]],v=ids[I[j+1]],w=ids[I[j+2]];
      if(u===v||u===w||v===w)continue;
      const a=u*3,b=v*3,c=w*3;
      const az=p[a+2]>C,bz=p[b+2]>C,cz=p[c+2]>C;
      if(az&&bz&&cz)continue;
      if(az||bz||cz){
        if(az!==bz&&az!==cz)cutEdge(a,b,c,p);
        else if(bz!==az&&bz!==cz)cutEdge(b,a,c,p);
        else cutEdge(c,a,b,p);
      }
      const ux=p[b]-p[a],uy=p[b+1]-p[a+1],uz=p[b+2]-p[a+2],vx=p[c]-p[a],vy=p[c+1]-p[a+1],vz=p[c+2]-p[a+2];
      const nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;
      const h=Math.sqrt(nx*nx+ny*ny+nz*nz);
      if(h<1e-13)continue;
      normal[j]=nx/h;normal[j+1]=ny/h;normal[j+2]=nz/h;
      edge(u,v,j);edge(v,w,j);edge(w,u,j);
    }
    for(const key of edges.keys())trace(m,p,3*Math.floor(key/n),3*(key%n),2);
  }
  log('tested',ecount,'cut',cutCount,'segments',layers.map(s=>s.length));
  // Combine incident straight segments into a few thousand vector polylines.
  const ink=['#9ba8b1','#667886','#203748','#0a2033','#ec5616'];
  const sizes=[.80,.98,1.42,2.95,3.05];
  const names=['through-glass','crease','edge','outline','section'];
  const sx=x=>String(Math.round(x/(factor*.01))/100);
  const header='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 5000 '+sx(H)+'" width="'+plan.width+'mm" height="'+plan.height+'mm" fill="none" stroke-linejoin="round" stroke-linecap="round">'+
    '<title>McLaren Senna · '+name+' / model projection, millimetres</title><style>@media screen { :root { width:100%; height:100%; } }</style>';
  const svg=[header];const stats=[];
  const keep=.18*factor,epsilon=.32*factor;
  layers.forEach((segments,color)=>{
    const verts=[],lut=new Map(),adj=[],seen=new Set();
    function key(x,y){
      const k=Math.round(x/keep)*2097152+Math.round(y/keep);
      let id=lut.get(k);
      if(id===undefined){id=verts.length;verts.push([x,y]);lut.set(k,id);adj.push([])}
      return id
    }
    for(const [x,y,u,v] of segments){
      const i=key(x,y),j=key(u,v);if(i===j)continue;
      const h=Math.min(i,j)*8388608+Math.max(i,j);
      if(seen.has(h))continue;
      adj[i].push(j);adj[j].push(i);seen.add(h)
    }
    const polylines=[];
    function follow(a,b){
      const poly=[verts[a]];
      let len=0;
      for(;;){
        let h=Math.min(a,b)*8388608+Math.max(a,b);if(!seen.has(h))break;
        seen.delete(h);
        const A=verts[a],B=verts[b];
        len+=Math.hypot(B[0]-A[0],B[1]-A[1]);poly.push(B);
        if(adj[b].length!==2)break;
        const c=adj[b][0]===a?adj[b][1]:adj[b][0];a=b;b=c;
      }
      if(len<factor*(color===4?.33:color===0?1.65:.9))return;
      const line=[];
      function collapse(a,b){
        if(b-a>1){
          let [x,y]=poly[a],dx=poly[b][0]-x,dy=poly[b][1]-y,mag2=dx*dx+dy*dy;
          let win=epsilon*epsilon,idx=0;
          for(let i=a+1;i<b;i++){
            const u=poly[i][0]-x,v=poly[i][1]-y;
            const t=mag2?Math.max(0,Math.min(1,(dx*u+dy*v)/mag2)):0;
            const err=(u-t*dx)**2+(v-t*dy)**2;
            if(err>win){win=err;idx=i}
          }
          if(idx){collapse(a,idx);collapse(idx,b);return}
        }
        line.push(poly[a]);
      }
      collapse(0,poly.length-1);line.push(poly[poly.length-1]);
      if(line.length>2||line[0]!==line[1])polylines.push(line)
    }
    for(let i=0;i<adj.length;i++)if(adj[i].length!==2)for(const k of adj[i])follow(i,k);
    for(const h of seen)follow(Math.floor(h/8388608),h%8388608);
    let ds=[];
    for(const line of polylines)ds.push('M'+line.map(([x,y])=>sx(x)+' '+sx(y)).join('L'));
    if(ds.length)svg.push('<path id="'+names[color]+'" stroke="'+ink[color]+'" stroke-width="'+sizes[color]+'" d="'+ds.join('')+'"/>');
    stats.push(ds.length);

  });
  svg.push('</svg>');
  log('vectors',stats, 'size',Math.round(svg.join('').length/1024)+' KB');
  fs.writeFileSync(path.join(folder,name+'.svg'),svg.join('\n')+'\n');
}
const study=choice==='powertrain'||choice.startsWith('powertrain:');
let keys=choice==='all'?Object.keys(plans):choice.split(',');
if(study){
  if(data.meshes.length!==3499||!data.nodes.some(n=>n.extras?.unit==='case'))throw Error('Use Senna_V8.glb');
  const plate=require('./Powertrain/plates.cjs')(iso);
  Object.assign(plans,plate);
  keys=choice==='powertrain'?Object.keys(plate):choice.slice('powertrain:'.length).split(',');
}
for(const k of keys){
  if(!plans[k])throw Error('No plane for '+k);
  draw(k,plans[k]);
}

