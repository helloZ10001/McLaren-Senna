'use strict';
const fs=require('node:fs'),path=require('node:path');
const film=path.resolve(__dirname,'../..');
const root=process.env.SENNA_DEST;
if(!root||!fs.existsSync(path.join(root,'release.json')))throw new Error('Set SENNA_DEST to a built Senna web release directory');
process.env.SENNA_FILM=film;
process.env.SENNA_DEST=path.resolve(root);
if(!process.env.CHROMIUM_PATH&&process.platform==='win32'){
  const edge=path.join(process.env['ProgramFiles(x86)']||'C:/Program Files (x86)','Microsoft/Edge/Application/msedge.exe');
  if(fs.existsSync(edge))process.env.CHROMIUM_PATH=edge;
}
const dir=path.resolve(root,'checks','review');
const rel=path.relative(film,dir);
if(!rel.startsWith('..')&&!path.isAbsolute(rel))throw new Error('Choose a website build folder outside Senna_Film');
fs.mkdirSync(path.join(dir,'Quality'),{recursive:true});
module.exports=dir;
