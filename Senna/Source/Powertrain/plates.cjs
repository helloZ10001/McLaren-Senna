// Additional projection definitions loaded by ../line.cjs for the V8 model.
// Like glTF, the local axes are X (axial), Y (up) and Z (driver's left).
const book=require('./groups.json');
module.exports=(iso)=>{
 const views={
    Schematic:{unit:'*',spreadV8:book,datum:[0,0,0],basis:iso([1,.69,.32]),edge:9200},
    FrontDrive:{unit:'*',spreadV8:book,datum:[0,0,0],basis:iso([-1,.18,.29]),edge:8100,core:true}
 };
 const essentials=new Set(['case','rotor','bearing','ladder','sump','pump','chain','liners','stud','heads','seal','nuts','plugs','valves','cams','caps','cover']);
 for(const [i,key] of Object.keys(book).entries()){
    const [type,bank]=key.split('.'),z=bank==='R'?-1:1;
    let v=[-.69,.74,1.45*z];
    if(['chain','belt'].includes(type))v=[-2.8,.42,.71*z];
    if(['air','guards','headers','turbo','box','pipes','tail'].includes(type))v=[1.5,1.14,2.31*z];
    if(['case','liners','seal','heads','stud','nuts','valves'].includes(type))v=[.86,1.61,1.47*z];
    if(['cams','caps','rotor','plugs','fuel','coils'].includes(type))v=[-.8,.65,2.44*z];
    if(type==='stud')v=[.68,.3,-1.6*z];
    if(type==='nuts')v=[.67,1.78,1.27*z];
    if(type==='valves')v=[-.38,.45,-1.6*z];
    if(type==='seal')v=[-.87,1.07,1.36*z];
    if(type==='caps')v=[1.06,.64,1.7*z];
    if(type==='plugs')v=[-.82,.51,-1.83*z];
    if(type==='ladder'||type==='pump'||type==='sump')v=[.82,1.6,1.67];
    if(type==='firewall')v=[1.31,1.21,.6];
    if(type==='alternator')v=[-1.9,.86,1.03];
    if(type==='rotor')v=[-.72,.74,1.6];
    if(type==='charge')v=[-.93,-.42,1.47*z];
    if(type==='mount')v=[-.54,.87,2.69*z];
    views['Part'+String(i+1).padStart(2,'0')]={unit:key,datum:[0,0,0],basis:iso(v),edge:type==='rotor'?5400:3360};
 }
 for(const v of Object.values(views)){
    v.center=[0,0,0];v.show='engine';
    if(v.core)v.allow=essentials;
 }
 return views
};


module.exports.visibility=(data,plan,ids,width,height,dest)=>{
 const slots=Object.keys(plan.spreadV8);
 const lut=new Uint8Array(data.nodes.length+1);
 data.nodes.forEach((n,i)=>{lut[i+1]=slots.indexOf(n.extras?.unit)+1});
 const W=Math.ceil(width/2),H=Math.ceil(height/2);
 const pixels=Buffer.alloc(W*H),header=Buffer.alloc(8);
 header.writeUInt32LE(W);header.writeUInt32LE(H,4);
 for(let y=0;y<H;y++)for(let x=0;x<W;x++)pixels[y*W+x]=lut[ids[2*y*width+2*x]];
 const stream=require('node:zlib').deflateSync(pixels);
 require('node:fs').writeFileSync(dest,Buffer.concat([header,stream]));
};
