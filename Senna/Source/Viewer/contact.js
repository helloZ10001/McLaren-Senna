// Geometry is stored at its free radius. The rig rotates about glTF Z,
// after which the projection onto global up must stay above the floor.
// Spin units are radians, axle height is in metres and travel is in mm.
export function rollPatch(position,normal,freePosition,freeNormal,radius,travel,axleHeight){
 const a=travel/radius,s=Math.sin(a),c=Math.cos(a);
 position.set(freePosition);normal.set(freeNormal);
 for(let i=0;i<position.length;i+=3){
    const h=freePosition[i]*s+freePosition[i+1]*c+axleHeight;
    if(h>=.004)continue;
    // Match the cubic smooth maximum used in the native Geometry Nodes rig.
    const fade=Math.max(0,1-Math.abs(h)*250);
    const lift=Math.max(0,-h)+(.004/6)*fade*fade*fade;
    const slope=.5*fade*fade;
    const blend=h<0?1-slope:slope;
    position[i]+=s*lift;position[i+1]+=c*lift;
    // Differentiate the smooth maximum. Keep the vertical groove walls
    // separate from the rubber that actually touches the road.
    const nx=freeNormal[i],ny=freeNormal[i+1],nz=freeNormal[i+2];
    const nup=nx*s+ny*c;
    if(Math.abs(nup)<.06)continue;
    const x=nx*(1-blend)+blend*nup*s,y=ny*(1-blend)+blend*nup*c,z=nz*(1-blend);
    const k=1/Math.sqrt(x*x+y*y+z*z);
    normal[i]=x*k;normal[i+1]=y*k;normal[i+2]=z*k;
 }
}

export function wheelSurface(o,dynamicUsage){
 const [height,radius]=o.userData.contact;
 const {position:p,normal:n}=o.geometry.attributes;
 p.setUsage(dynamicUsage);n.setUsage(dynamicUsage);
 const free=p.array.slice(),normal=n.array.slice();
 // Compute the bounding sphere on the free, circular tyre.
 o.geometry.computeBoundingSphere();
 return travel=>{
    rollPatch(p.array,n.array,free,normal,radius,travel,height);
    p.needsUpdate=n.needsUpdate=true;
 };
}
