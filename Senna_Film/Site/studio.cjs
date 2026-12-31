'use strict';
// Install the portable mesh and the existing rig in a separate, lazy WebGL room.
// The original Blender project and local export tools are never added to the site.
const {join,dirname}=require('node:path'),fs=require('node:fs'),esbuild=require('esbuild');
const {createHash}=require('node:crypto');
const bytes=p=>fs.readFileSync(p),utf=p=>fs.readFileSync(p,'utf8');
function safeReplace(str,from,to){
  if(!(typeof from==='string'?str.includes(from):from.test(str)))throw Error('Missing viewer hook: '+from);
  return str.replace(from,()=>to)
}
function getModel(modelDir){
  const src=join(modelDir,'Portable','McLaren_Senna.html');
  const raw=bytes(src),tag='<script id="data" type="application/octet-stream">';
  const marker=raw.indexOf(tag),start=marker+Buffer.byteLength(tag),end=raw.indexOf('</script>',start);
  if(marker<0||end<=start)throw Error('No embedded portable model');
  const compressed=Buffer.from(raw.toString('ascii',start,end),'base64');
  if(compressed.readUInt16LE(0)!==0x8b1f||compressed.length<10000000)throw Error('Unexpected model data');
  return compressed;
}
function install({modelDir,asset,addIndex,icon}){
 const src=join(modelDir,'Source','Viewer'),lib=dirname(dirname(require.resolve('three')));
 const files=getModel(modelDir),name=asset('senna-mesh','bin',files),license=utf(join(lib,'LICENSE'));
 let js=utf(join(src,'showroom.js'));
 js=safeReplace(js,"import {rememberFinish, makeSnapshot} from './pose.js';",'');
 js=safeReplace(js,/function saveGeometry\(single\)\{[\s\S]*?(?=function snap\()/,'');
 js=safeReplace(js,/ \$\('exportPose'\).onclick=\(\)=>saveGeometry\(false\);/,'');
 js=safeReplace(js,/ \$\('partExport'\).onclick=\(\)=>saveGeometry\(true\);/,'');
 js=safeReplace(js,/async function loadCar\(\)\{[\s\S]*?(?=async function boot\(\))/,[
  'async function loadCar(){',
  ' const response=await fetch("../'+name+'");',
  ' if(!response.ok||!response.body)throw Error("Mesh response "+response.status);',
  ' if(!window.DecompressionStream)throw Error("No decompressor");',
  ' let n=0,previous=-1;',
  ' const meter=new TransformStream({transform(block,ctrl){',
  '   n+=block.byteLength;let ratio=Math.min(100,Math.floor(n*100/'+files.length+'));',
  '   if(ratio!==previous){previous=ratio;$("progressText").textContent="正在载入三维模型　"+ratio+"%";}',
  '   ctrl.enqueue(block);',
  ' }});',
  ' const stream=response.body.pipeThrough(meter).pipeThrough(new DecompressionStream("gzip"));',
  ' const decoded=await new Response(stream).arrayBuffer();',
  ' if(decoded.byteLength!=='+files.readUInt32LE(files.length-4)+')throw Error("Mesh length mismatch");',
  ' await signal("正在装配车身、座舱和动力总成");',
  // Embedded GLB textures travel through HTMLImageElement, covered by
  // the existing img-src blob: policy. No fetch of a blob: URL is needed.
  ' const reader=new GLTFLoader();',
  ' reader.register(parser=>{parser.textureLoader=new THREE.TextureLoader(parser.options.manager);return {name:"P15_EmbeddedImages"}});',
  ' return reader.parseAsync(decoded,"");',
  '}',
  'function entryView(){',
  ' const mode=location.hash.slice(1);',
  ' if(mode==="doors"){showView("hero",false);changeDoor();return}',
  ' if(["spinHub","strip","longsection","inside","cutmotor","pilot","split","innards","air","rear","side"].includes(mode)){',
  '   showView(mode,false);',
  '   if(["spinHub","strip","split"].includes(mode))setSpread(.84,true)',
  ' }else showView("hero",false)',
  '}',
  ''
 ].join('\n'));
 js=safeReplace(js,"startUI();paint(0);theme(false);lights(true);showView('hero',false);",
      "startUI();paint(0);theme(true);lights(true);entryView();window.addEventListener('hashchange',entryView);");
 js=safeReplace(js,/const el=\$\('progressText'\);el\.textContent=.*?;\s*document\.querySelector\('\.loader'\)\?\.remove\(\)/,
   'const el=$("progressText");el.textContent="展厅未能载入，请检查连接和浏览器的硬件加速设置。";'+
   'document.querySelector(".loader")?.remove();$("retry").hidden=false;$("retry").onclick=()=>location.reload();');
 const code=esbuild.buildSync({bundle:true,minify:true,platform:'browser',format:'iife',write:false,
    target:'es2021',legalComments:'inline',nodePaths:[dirname(lib)],
    stdin:{contents:js,resolveDir:src,loader:'js',sourcefile:'studio.js'}}).outputFiles[0].text;
 const script=asset('studio','js','/*! Three.js\n'+license+'\n*/\n'+code+'\n');
 const css=utf(join(src,'showroom.css'))+String.raw`
#partExport,#exportPose{display:none!important}
#wait{pointer-events:auto;text-align:center;z-index:20}
#wait.out{pointer-events:none;visibility:hidden}
#wait .return3d,#retry{color:#151a21;padding:11px 18px;border:1px solid #0003;border-radius:50px;text-decoration:none;line-height:1.2;font-size:14px}
#wait .loader{max-width:60vw}
#progressText{margin-inline:8vw;line-height:1.7}
#wait #retry[hidden]{display:none}
#mast .identity{pointer-events:auto;gap:11px}
#mast .return3d{pointer-events:auto;color:inherit;cursor:pointer;text-decoration:none;display:flex;align-items:center;gap:9px}
#mast .return3d svg{width:19px;height:19px;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;fill:none}
#mast .identity .emblem{width:27px;height:34px}
#mast .return3d:hover,#mast .return3d:focus-visible{color:#fa682a}
#mast .return3d:focus-visible{outline:1px solid currentColor;outline-offset:6px}
@media(max-width:720px){#mast .return3d>div{display:none}#mast .identity{gap:3px;display:flex}#mast .return3d{gap:4px;min-height:38px}#mast .identity .emblem{display:block;width:21px;height:29px}}
@media(max-width:470px){#mast .identity .emblem{display:none}#mast .return3d{width:34px;justify-content:center}#mast{gap:5px}}
`;
 const style=asset('studio','css',css);
 let html=utf(join(src,'showroom.html'));
 html=safeReplace(html,'<style>/*__STYLE__*/</style>', '<link rel="icon" href="../'+icon+'"><link rel="stylesheet" href="../'+style+'">');
 html=safeReplace(html,'<div class="identity">','<div class="identity"><a class="return3d" aria-label="返回影片与结构演示" title="返回影片与结构演示" href="../#studio"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12H4m7-7-7 7 7 7"/></svg>');
 html=safeReplace(html,'<h1 class="wordmark">SENNA</h1></div>','<h1 class="wordmark">SENNA</h1></div></a>');
 html=safeReplace(html,'<span id="progressText">正在装配模型</span>','<span id="progressText">正在载入三维模型</span><button id="retry" hidden>重新加载</button><a class="return3d" href="../#studio">返回影片</a>');
 html=safeReplace(html,/<dt>导出模型<\/dt><dd>.*?<\/dd>/,'');
 html=html.replace('可单独观察和导出一组零件','可单独观察一组零件').replace('离线展厅','三维展厅');
 html=safeReplace(html,'<script id="data" type="application/octet-stream">__PAYLOAD__</script>','');
 html=safeReplace(html,'<script>/*__SCRIPT__*/</script>','<script src="../'+script+'"></script>');
 addIndex('studio/index.html',html);
 return {mb:Math.round(files.length/1e6),name,bytes:files.length,unpacked:files.readUInt32LE(files.length-4),sha256:createHash('sha256').update(files).digest('hex')};
}
module.exports={install,getModel};
