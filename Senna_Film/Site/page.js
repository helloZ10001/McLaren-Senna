'use strict';
// Page controls. Everything is self-hosted and works under script-src 'self'.
const data=window.P15,$=id=>document.getElementById(id),root=document.documentElement;
const all=(q,where=document)=>Array.from(where.querySelectorAll(q));
const limit=(n,a,b)=>Math.min(b,Math.max(a,n)),two=n=>String(n).padStart(2,'0');
const motion=()=>!window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const clock=t=>two(Math.floor(t/60))+':'+two(Math.floor(t%60));
const icon=(el,ref,title)=>{el.querySelector('use')?.setAttribute('href','#'+ref);if(title)el.setAttribute('aria-label',title)};
const indexAt=t=>Math.max(0,data.chapters.findLastIndex(ch=>ch.frame<=t*30+.005));
const mast=$('mast'),menu=$('menuBtn'),rail=$('rail'),railPrev=$('railPrev'),railNext=$('railNext');
const railItems=all('.frame-link',rail);
function showNav(state){
  mast.classList.toggle('open',state);menu.setAttribute('aria-expanded',String(state));
  icon(menu,state?'close':'menu',state?'关闭导航':'展开导航');
}
function edges(){
  mast.classList.toggle('solid',window.scrollY>28);
}
function railMeasure(){
  const stepX=railItems[1].offsetLeft-railItems[0].offsetLeft;
  const x=rail.scrollLeft,max=rail.scrollWidth-rail.clientWidth;
  railPrev.disabled=x<4;railNext.disabled=x>max-4;
  $('railNum').textContent=two(limit(Math.round(x/stepX)+1,1,railItems.length));
  return stepX;
}
function scrollClips(dir){
  const stepX=railMeasure();
  rail.scrollBy({left:dir*stepX*Math.max(1,Math.floor(rail.clientWidth*.91/stepX)),behavior:motion()?'smooth':'instant'});
}
railNext.onclick=()=>scrollClips(1);
railPrev.onclick=()=>scrollClips(-1);
rail.addEventListener('scroll',railMeasure,{passive:true});
window.addEventListener('scroll',edges,{passive:true});
window.addEventListener('resize',()=>{railMeasure();if(innerWidth>900)showNav(false)});
menu.onclick=()=>showNav(!mast.classList.contains('open'));
document.addEventListener('click',e=>{if(!menu.contains(e.target))showNav(false)});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&mast.classList.contains('open')){showNav(false);menu.focus()}
});
function lockScroll(){root.classList.toggle('taken',$('player').open||$('lab').classList.contains('fake-full'))}
async function fullToggle(el,video){
  const active=document.fullscreenElement||document.webkitFullscreenElement;
  const ask=el.requestFullscreen||el.webkitRequestFullscreen;
  if(active)return await (document.exitFullscreen||document.webkitExitFullscreen).call(document);
  if(ask)try{await ask.call(el);return}catch(_){}
  if(video=== $('film') && video.webkitEnterFullscreen){
    try{video.webkitEnterFullscreen();return}catch(_){}
  }
  el.classList.toggle('fake-full');lockScroll();paintFull();
}
function paintFull(){
  const active=document.fullscreenElement||document.webkitFullscreenElement;
  for(const [el,btn] of [[$('lab'),$('labFull')],[$('theater'),$('full')]]){
    const inFull=el.classList.contains('fake-full')||el===active;
    icon(btn,inFull?'reduce':'expand',inFull?'退出全屏':'全屏观看');
    btn.setAttribute('aria-pressed',String(inFull));
  }
}
for(const type of ['fullscreenchange','webkitfullscreenchange'])document.addEventListener(type,paintFull);
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&$('lab').classList.contains('fake-full'))fullToggle($('lab'),$('inspect'));
});
edges();railMeasure();

