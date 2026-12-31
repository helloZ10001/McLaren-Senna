// node bundle.cjs [path to Senna_web.glb] [path to output HTML]
const {readFileSync:read,writeFileSync:write,existsSync}=require('node:fs');
const {dirname,join,resolve}=require('node:path');
const {gzipSync}=require('node:zlib');
const esbuild=require('esbuild');
const library=dirname(dirname(require.resolve('three')));
const source=process.argv[2]||resolve(__dirname,'../../Senna_web.glb');
const dest=process.argv[3]||resolve(__dirname,'../../McLaren_Senna.html');
const style=read(join(__dirname,'showroom.css'),'utf8');
const license=read(join(library,'LICENSE'),'utf8');
const bundle=esbuild.buildSync({
   bundle:true,format:'iife',minify:true,target:'es2021',write:false,legalComments:'inline',
   nodePaths:[dirname(library)],entryPoints:[join(__dirname,'showroom.js')]
}).outputFiles[0].text;
const gz=gzipSync(read(source),{level:8});
const html=read(join(__dirname,'showroom.html'),'utf8')
  .replace('/*__STYLE__*/',()=>style)
  .replace('/*__SCRIPT__*/',()=>('/*! three.js\n'+license+'\n*/\n'+bundle.replace(/<\/script/gi,'<\\/script')))
  .replace('__PAYLOAD__',()=>gz.toString('base64'));
write(dest,html);
console.log(dest,'file size',Math.round(html.length/10485.76)/100,'MiB. Embedded model',Math.round(gz.length/10485.76)/100,'MiB.');
