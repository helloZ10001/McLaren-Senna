'use strict';
// Each .edges file is a list of actual triangle / near-plane intersections.
const fs=require('node:fs');
function contour(ctx,source,alpha=1,stroke=2.35) {
  const a=fs.readFileSync(source);
  if(!a.length||alpha<=0)return;
  const points=new Float32Array(a.buffer,a.byteOffset,a.length/4);
  ctx.save();
  ctx.lineCap='round';
  ctx.lineJoin='round';
  ctx.beginPath();
  for(let j=0;j<points.length;j+=4){
    ctx.moveTo(points[j],points[j+1]);ctx.lineTo(points[j+2],points[j+3]);
  }
  for(let [w,color,opacity] of [[9,'#ff7c30',.12],[4.4,'#ff6525',.43],[1,'#ffb25e',.97]]){
    ctx.globalAlpha=alpha*opacity;ctx.strokeStyle=color;ctx.lineWidth=w*stroke;ctx.stroke()
  }
  ctx.restore();
}
module.exports={contour};
if(require.main===module){
  const {createCanvas,loadImage}=require('@napi-rs/canvas');
  (async()=>{
    for(const p of process.argv.slice(2)){
      let bmp=await loadImage(p+'.png');
      const c=createCanvas(1920,1080),g=c.getContext('2d');
      g.drawImage(bmp,0,0,1920,1080);g.scale(.5,.5);
      contour(g,p+'.edges',.94,p.includes('Section')?2.58:2.17);
      fs.writeFileSync(p+'_rim.jpg',c.toBuffer('image/jpeg',94))
    }
  })().catch(e=>{console.error(e);process.exitCode=1});
}
