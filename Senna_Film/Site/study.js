// Frame-addressable studies. The full WebGL model stays on a separate route.
const study=(()=>{
  const video=$('inspect'),screen=$('screen'),poster=$('cover'),lab=$('lab'),slider=$('labRange'),ro=$('labReadout');
  const tabs=all('#modes button'),button=$('startDemo'),reset=$('resetDemo');
  let active=-1,mode,last=0,drag,raf=0,target=0,want=0,requestAt=-1;
  let feed=null,debounce=0,ready=false,playing=false,compat=false;
  const fps=30;
  function busy(on){
    clearTimeout(debounce);lab.classList.remove('busy');
    if(on)debounce=setTimeout(()=>lab.classList.add('busy'),260)
  }
  function playback(yes){
    playing=yes;
    icon(button,yes?'pause':last===mode.count-1?'again':'play',yes?'暂停演示':last===mode.count-1?'重播演示':'播放演示');
  }
  function update(i){
    last=limit(Math.round(i),0,mode.count-1);
    slider.value=last;
    const portion=last/(mode.count-1);
    slider.style.setProperty('--f',portion*100+'%');
    let read=mode.angles?Math.round(mode.angles[last])+'°':Math.round(portion*100)+'%';
    ro.value=read;ro.textContent=read;slider.setAttribute('aria-valuetext',mode.label+' '+read);
  }
  function available(){
    if(!ready||video.readyState<2)return;
    if(requestAt<0||Math.abs(requestAt-video.currentTime)<.05||!video.seeking){
      poster.hidden=true;busy(false);lab.classList.remove('failed');
    }
  }
  function tick(){
    if(video.paused||!playing)return;
    update(video.currentTime*fps);
    raf=requestAnimationFrame(tick);
  }
  function release(){
    feed?.close();feed=null;
    if(video.hasAttribute('src')){video.removeAttribute('src');video.load()}
    ready=false;requestAt=-1;
  }
  function suspend(){
    stop();release();busy(false);poster.hidden=false;
    if(want){cancelAnimationFrame(want);want=0}
  }
  function fallback(){
    if(!feed||compat)return;
    compat=true;const resume=playing;
    release();load(true);
    if(resume)video.play().catch(e=>{if(e.name!=='AbortError')fail()});
  }
  function load(force=false){
    if(force)lab.classList.remove('failed');
    if(!force&&(feed||video.getAttribute('src')===mode.src))return;
    if(force)release();
    ready=false;requestAt=-1;busy(true);
    if(!compat&&shortStream.supported(mode.fast)){
      try{feed=shortStream.attach(video,mode.fast,(target+.1)/fps,fallback);return}catch(_){compat=true}
    }
    video.preload='auto';video.src=mode.src;video.load();
  }
  function apply(){
    want=0;
    if(!ready||(!feed&&video.seeking)||playing)return;
    requestAt=(target+.10)/fps;
    if(feed)feed.aim(requestAt);
    if(Math.abs(requestAt-video.currentTime)>.0005){busy(true);video.currentTime=requestAt}
    else available();
  }
  function seek(i){
    if(playing)stop();
    lab.classList.add('used');
    update(i);target=last;
    load();feed?.engage();
    if(!want)want=requestAnimationFrame(apply);
  }
  function stop(){
    cancelAnimationFrame(raf);video.pause();target=last;playback(false);
  }
  function play(){
    if(playing)return stop();
    lab.classList.add('used');
    if(last>=mode.count-1){target=0;update(0);if(ready)video.currentTime=0}
    load();playback(true);
    video.play().catch(e=>{if(e.name!=='AbortError'){stop();fail()}});
  }
  function fail(){
    if(!video.hasAttribute('src'))return;
    if(feed&&!compat){fallback();return}
    busy(false);stop();poster.hidden=false;lab.classList.add('failed');
  }
  function choose(i,live=false){
    if(i<0||i>=data.studies.length||i===active)return;
    if(mode){stop();release()}
    compat=false;
    active=i;mode=data.studies[i];
    target=0;ready=false;requestAt=-1;
    if(want){cancelAnimationFrame(want);want=0}
    tabs.forEach((a,j)=>a.setAttribute('aria-pressed',String(i===j)));
    lab.classList.remove('used','failed','busy');busy(false);
    if(i||poster.getAttribute('src')!==mode.poster)poster.src=mode.poster;
    poster.hidden=false;
    slider.max=mode.count-1;update(0);playback(false);
    $('motionText').textContent=mode.desc;
    $('metrics').replaceChildren(...mode.metrics.map(([name,val,unit])=>{
      const group=document.createElement('div'),dt=document.createElement('dt'),dd=document.createElement('dd'),suffix=document.createElement('small');
      dt.textContent=name;dd.textContent=val;suffix.textContent=unit;dd.append(suffix);group.append(dt,dd);return group;
    }));
    $('more3d').href='studio/'+(mode.view?'#'+mode.view:'');
    video.setAttribute('aria-label',mode.label+'演示');
    if(live){
      tabs[i].scrollIntoView({block:'nearest',inline:'nearest',behavior:motion()?'smooth':'instant'});
      load();feed?.engage();
      history.replaceState(null,'','#study/'+mode.key);
    }
  }
  function fromHash(go){
    const key=location.hash.match(/^#study\/([a-z]+)$/)?.[1];
    if(!key)return false;
    const i=data.studies.findIndex(m=>m.key===key);
    if(i<0)return false;
    choose(i);
    if(go)$('study').scrollIntoView({behavior:'instant',block:'start'});
    return true;
  }
  function dragTo(x){
    const d=x-drag.x;
    if(Math.abs(d)<4&&!drag.moving)return;
    drag.moving=true;
    let next=drag.value+Math.round((mode.count-1)*d/Math.max(170,screen.offsetWidth*.81));
    if(mode.angles)next=((next%mode.count)+mode.count)%mode.count;
    seek(next);
  }
  function endDrag(e){
    if(drag&&drag.id===e.pointerId)drag=null;
  }
  video.addEventListener('loadedmetadata',()=>{
    if(!video.hasAttribute('src'))return;
    ready=true;
    if(!playing)apply();
    else if(target>0)video.currentTime=(target+.1)/fps;
  });
  video.addEventListener('seeked',()=>{
    if(!playing&&target!==Math.floor(video.currentTime*fps+.01))apply();
    else available();
  });
  video.addEventListener('loadeddata',available);
  video.addEventListener('canplay',available);
  video.addEventListener('waiting',()=>{if(playing)busy(true)});
  video.addEventListener('error',fail);
  video.addEventListener('playing',()=>{available();cancelAnimationFrame(raf);tick()});
  video.addEventListener('ended',()=>{update(mode.count-1);stop()});
  video.addEventListener('pause',()=>{if(playing&&video.paused&&!video.ended)stop()});
  button.onclick=play;
  reset.onclick=()=>{stop();seek(0)};
  $('labFull').onclick=()=>fullToggle(lab,video);
  $('studyRetry').onclick=()=>{load(true);play()};
  slider.addEventListener('input',()=>seek(Number(slider.value)));
  screen.addEventListener('pointerdown',e=>{
    if(e.target.closest('button')||e.button!==0||!e.isPrimary)return;
    screen.setPointerCapture(e.pointerId);
    drag={id:e.pointerId,x:e.clientX,value:last,moving:false};
  });
  screen.addEventListener('pointermove',e=>{if(drag&&drag.id===e.pointerId)dragTo(e.clientX)});
  screen.addEventListener('pointerup',e=>{
    if(!drag||drag.id!==e.pointerId)return;
    if(!drag.moving)play();endDrag(e)
  });
  for(const k of ['pointercancel','lostpointercapture'])screen.addEventListener(k,endDrag);
  tabs.forEach((t,i)=>t.onclick=()=>choose(i,true));
  if(!fromHash(true))choose(0);
  window.addEventListener('hashchange',()=>fromHash(true));
  const io=new IntersectionObserver(([entry])=>{
    if(entry.isIntersecting&&entry.intersectionRatio>.23&&!playing&&!navigator.connection?.saveData&&!$('player').open){
      if(!video.hasAttribute('src')&&shortStream.supported(mode.fast))load();
    }else if(!entry.isIntersecting&&playing)stop()
  },{threshold:[0,.25,.65]});io.observe(lab);
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)stop()});
  return {stop,suspend};
})();

