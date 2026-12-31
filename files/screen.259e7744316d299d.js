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


// Stream small, independently decodable movie and study ranges. Adjacent
// fragments share one request. During playback the decoder can consume a
// fragment while the following one is in transit. Only a seek cancels work.
const shortStream=(()=>{
  const supported=s=>!!(s&&window.MediaSource&&MediaSource.isTypeSupported(s.type));
  const unpack=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
  function attach(media,spec,start,failed){
    const ms=new MediaSource(),url=URL.createObjectURL(ms);
    const stops=new AbortController(),{signal}=stops,on=(e,fn)=>media.addEventListener(e,fn,{signal});
    const choices=[spec,...(spec.alternates||[])],init=choices.map(s=>unpack(s.init));
    const movie=choices.length>1,lowest=choices.length-1;
    const net=navigator.connection;
    const economy=!!net?.saveData||['2g','slow-2g'].includes(net?.effectiveType);
    const ranges=spec.ranges,last=ranges.length-1,seconds=spec.frames/30;
    const index=t=>Math.max(0,ranges.findLastIndex(r=>r[0]<=t*30+.0001));
    const time=i=>(ranges[i]?.[0]??spec.frames)/30;
    const offset=(q,i)=>choices[q].ranges[i]?.[1]??choices[q].bytes;
    const ready=new Map(),have=new Set();
    const at=()=>index(hint??media.currentTime);
    let active=true,buffer=null,reading=null,writing=null,hint=start,grace=0,watch=0,retry=0;
    // A high-latency link can take several seconds to open a second
    // request, even when the payload transfer itself is quite fast.
    const constrained=movie&&start<.1&&!economy&&(net?.effectiveType==='3g'||(net?.downlink>0&&net.downlink<2.7));
    const initial=economy?lowest:constrained?Math.min(lowest,1):0;
    let configured=initial,level=configured,estimate=0,recovery=0;
    // Use the first completed reads as a throughput sample. On a line
    // below twice the average full-HD rate, accumulate a playable reserve
    // on the middle rendition before resuming 1080p. A seek resets the
    // observation so manual chapter jumps stay instant and precise.
    const nominal=spec.bytes/seconds;
    let samples=0,filling=false,decided=false;
    let lastAim=index(start),settle=movie?0:performance.now()+145,warmAfter=0,retryAt=0;
    function playable(){
      const t=media.currentTime,r=media.buffered;
      for(let j=0;j<r.length;j++)if(r.start(j)<=t+.08&&r.end(j)>t)return r.end(j)-t;
      return 0;
    }
    // While a study is in use, make adjacent positions available at full
    // resolution. Merely scrolling the demo into view does not enable this.
    function engage(){
      if(movie||economy||!active)return;
      warmAfter=performance.now()+680;
      pump();
    }
    function prime(i,t){
      if(movie||!warmAfter||!media.paused||media.seeking||document.hidden||!have.has(i))return;
      const delay=warmAfter-performance.now();
      if(delay>0){watch=setTimeout(pump,Math.ceil(delay));return}
      const bounds=media.getBoundingClientRect();
      if(!bounds.height||bounds.bottom<0||bounds.top>innerHeight)return;
      // Keep a few seconds in each direction. Bound each background read
      // and let a new target pre-empt it immediately.
      const low=index(t-2.3),high=index(t+2.8);
      let a=i,b=i;
      while(a<=high&&have.has(a))a++;
      if(a<=high){
        b=a;
        while(b<high&&!have.has(b+1)&&offset(0,b+2)-offset(0,a)<875000)b++;
      }else{
        while(b>=low&&have.has(b))b--;
        if(b<low)return;
        a=b;
        while(a>low&&!have.has(a-1)&&offset(0,b+1)-offset(0,a-1)<875000)a--;
      }
      download(a,b,0,true);
    }
    function abandon(){
      if(!reading)return;
      const entry=reading;reading=null;entry.cancel.abort();
    }
    function close(){
      if(!active)return;
      active=false;clearTimeout(watch);stops.abort();abandon();ready.clear();
      URL.revokeObjectURL(url);
    }
    function fail(){
      if(!active)return;
      close();failed();
    }
    function starving(){
      if(!active||!movie)return;
      recovery=performance.now()+12000;
      level=Math.min(lowest,level+1);
    }
    function pick(i,lead){
      if(economy||retry)return lowest;
      if(!movie||!estimate||media.paused)return level;
      // Measure payload throughput including first-byte time. Use the actual
      // bytes needed for the next four seconds, not a nominal bitrate.
      const end=Math.min(last+1,index(time(i)+4)+1);
      const budget=estimate*(lead>14?1.04:lead>7 ? .90 : .74);
      let next=choices.findIndex((s,q)=>(offset(q,end)-offset(q,i))/(time(end)-time(i))<=budget);
      if(next<0)next=lowest;
      if(!decided&&samples>=3){
        decided=true;
        filling=lead<10&&estimate<2*nominal&&time(i)+22<seconds;
      }
      if(filling){
        if(lead>=18||estimate>nominal*2.4)filling=false;
        else next=Math.max(next,Math.min(1,lowest));
      }
      if(next<level){
        if(lead<6||performance.now()<recovery)return level;
        next=level-1;
      }
      if(next>level&&lead>16&&estimate>360000)return level;
      return next;
    }
    function pump(){
      if(!active||!buffer||buffer.updating||writing||ms.readyState==='closed'||media.error)return;
      clearTimeout(watch);
      // Append the fragment nearest the playhead first, including for very
      // fast repeated user input. Every moof starts with a closed GOP.
      const t=hint??media.currentTime,i=index(t);
      if(ready.size){
        const k=ready.has(i)?i:ready.keys().next().value;
        const part=ready.get(k);ready.delete(k);
        writing={k,q:part.q};
        let body=part.body;
        if(part.q!==configured){
          const head=init[part.q],both=new Uint8Array(head.length+body.length);
          both.set(head);both.set(body,head.length);body=both;
        }
        try{buffer.appendBuffer(body)}catch(_){fail()}
        return;
      }
      if(reading?.priming&&!media.paused&&reading.b<i)abandon();
      if(reading)return;
      // Decoder queues can span two short GOPs at an edit. While paused,
      // fetch just enough for the requested picture, not a whole next GOP.
      const need=media.paused?Math.min(last,index(t+(movie ? .70 : .36))+grace):index(t+(movie?(economy?8:28):3.2));
      let k=i;
      while(k<=last&&have.has(k))k++;
      if(k<=need){
        // Scrubbing can otherwise start and cancel an HTTP/2 stream for
        // every pointer movement, including an unwanted initial frame.
        if(retry>1&&movie&&media.paused&&!media.seeking&&media.readyState>=2)return;
        if(retryAt>performance.now()){
          watch=setTimeout(pump,Math.max(1,Math.ceil(retryAt-performance.now())));return;
        }
        const quiet=settle-performance.now();
        if(!movie&&media.paused&&!retry&&quiet>0){
          watch=setTimeout(pump,Math.ceil(quiet));return;
        }
        const lead=Math.max(0,time(k)-t),q=pick(k,lead);
        // Fetch a short initial group. Begin appending as each complete
        // fragment arrives so the first macro shot can play immediately.
        let stop=k;
        const first=movie&&k===0&&t<.4;
        const windowSec=first?(constrained&&q>0?5.4:2):media.paused||media.seeking?0:movie?(lead>5?4.5:3.2):1.6;
        const sizeLimit=movie?2300000:1050000;
        while(stop<last&&time(stop+1)-time(k)<windowSec-.001&&!have.has(stop+1)
              &&offset(q,stop+2)-offset(q,k)<=sizeLimit)stop++;
        download(k,stop,q);
      }else{
        if(k>last&&ms.readyState==='open'){
          try{ms.endOfStream()}catch(_){}
        }
        if(media.paused&&media.seeking){
          watch=setTimeout(()=>{
            if(!active||!media.seeking||!media.paused||reading||buffer?.updating)return;
            if(grace>=2){fail();return}
            grace++;pump();
          },900);
        }else prime(i,t);
      }
    }
    async function download(a,b,q,priming=false){
      const from=offset(q,a),to=offset(q,b+1)-1,total=to+1-from;
      const cancel=new AbortController(),entry=reading={a,b,cancel,priming};
      const begin=performance.now(),payload=new Uint8Array(total);
      let bytes=0,next=a,timer,rangeFailure=false;
      const arm=()=>{
        clearTimeout(timer);
        let ms=retry?11500:movie?7200:8700;
        // A silent request at startup can outlast all available frames.
        // Shorten the first-byte deadline only when already playing a movie.
        if(movie&&a>0&&!bytes&&!media.paused&&!media.seeking){
          if(!retry&&playable()<5)ms=constrained&&time(a)<10?5200:3200;
          else if(retry===1)ms=4800;
          else if(retry===2)ms=7800;
        }
        timer=setTimeout(()=>cancel.abort(),ms);
      };
      const flush=()=>{
        while(next<=b&&bytes>=offset(q,next+1)-from){
          // Use the same response to build an initial reserve. Requiring a
          // second network round trip here would delay the first picture.
          // A paused seek always gets its requested picture immediately.
          if(next===0&&constrained&&b>=2&&q>0&&!media.paused&&bytes<offset(q,2)-from)break;
          ready.set(next,{q,body:payload.subarray(offset(q,next)-from,offset(q,next+1)-from)});
          next++;
        }
        pump();
      };
      try{
        arm();
        const r=await fetch(choices[q].src,{signal:cancel.signal,headers:{Range:'bytes='+from+'-'+to},priority:movie&&(!a||media.seeking||playable()<6)?'high':'auto',credentials:'same-origin',cache:'no-store'});
        if(r.status!==206||r.headers.get('content-range')!=='bytes '+from+'-'+to+'/'+choices[q].bytes){
          rangeFailure=r.status===200||r.status===416;
          await r.body?.cancel();throw Error('Missing byte range');
        }
        const reader=r.body.getReader();
        for(;;){
          const {value,done}=await reader.read();
          if(!active||reading!==entry)return;
          if(done)break;
          arm();payload.set(value,bytes);bytes+=value.length;flush();
        }
        if(total!==bytes||next!==b+1)throw Error('Incomplete video response');
        const speed=total*1000/Math.max(1,performance.now()-begin);
        if(movie&&!media.seeking&&total>=200000){
          samples++;
          estimate=estimate?estimate*.55+speed*.45:speed;
          if(q>=level||performance.now()>recovery)level=q;
        }
        retry=0;retryAt=0;reading=null;pump();
      }catch(error){
        if(!active||reading!==entry)return;
        reading=null;
        if(priming){warmAfter=0;pump();return}
        if(rangeFailure){fail();return}
        retry++;
        // HTTP timeouts can come in pairs on one connection. Keep buffered
        // pictures and audio. Changing the media source discards the queue.
        if(retry>1){
          const flowing=movie&&have.size>0&&!media.seeking;
          if(!flowing||(retry>=5&&playable()<.2&&navigator.onLine!==false)){fail();return}
          retryAt=performance.now()+Math.min(3200,350*2**Math.min(4,retry-2));
        }
        level=lowest;recovery=performance.now()+12000;pump();
      }finally{clearTimeout(timer)}
    }
    function aim(t){
      hint=limit(t,0,seconds);grace=0;
      const i=at();
      if(i!==lastAim){
        if(!movie&&media.paused)settle=performance.now()+85;
        samples=0;filling=false;decided=false;
        lastAim=i;retry=0;retryAt=0;
      }
      if(reading&&(i>reading.b||i<reading.a&&!have.has(i)||time(reading.a)-hint>6)){
        abandon();retry=0;retryAt=0;
      }
      pump();
    }
    function onSeek(){
      const i=index(media.currentTime);
      if(have.has(i)&&!buffer?.updating){
        // Some devices evict buffered ranges when memory is scarce.
        const rs=media.buffered,m=(time(i)+time(i+1))/2;
        if(!Array.from({length:rs.length},(_,j)=>rs.start(j)<=m&&rs.end(j)>m).some(Boolean))have.delete(i);
      }
      aim(media.currentTime);
    }
    ms.addEventListener('sourceopen',()=>{
      if(!active)return;
      try{
        buffer=ms.addSourceBuffer(spec.type);
        buffer.addEventListener('error',fail,{signal});
        buffer.addEventListener('updateend',()=>{
          if(!active||!writing)return;
          const {k,q}=writing;writing=null;configured=q;
          if(k<0){
            try{ms.duration=seconds}catch(_){return fail()}
          }else have.add(k);
          pump();
        },{signal});
        writing={k:-1,q:configured};buffer.appendBuffer(init[configured]);
      }catch(_){fail()}
    },{once:true,signal});
    window.addEventListener('online',()=>{if(retry){retryAt=0;retry=1;pump()}},{signal});
    on('seeking',onSeek);
    on('seeked',()=>{hint=null;grace=0;pump()});
    for(const e of ['play','playing','timeupdate','canplay','waiting','pause'])on(e,()=>{
      if(media.readyState>=2&&!media.seeking)hint=null;
      pump();
    });
    media.preload='auto';media.src=url;media.load();
    return {close,aim,starving,engage,url};
  }
  return {supported,attach};
})();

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


// One movie, one frame clock. Changing renditions preserves time, rate and volume.
(()=>{
  const player=$('player'),room=$('theater'),film=$('film'),cue=$('caption'),track=film.textTracks[0];
  const pop=$('chapterList'),list=pop.querySelector('ol'),menu=$('chapBtn'),bar=$('filmTrack');
  const seek=$('seek'),vol=$('volume'),label=$('qualityLabel'),sel=$('qualitySel'),rate=$('speedSel');
  const big=$('bigPlay'),button=$('roll'),cc=$('ccBtn'),mute=$('soundBtn'),tip=$('tip');
  const length=data.frames/30;
  const native=()=>!!film.webkitDisplayingFullscreen;
  const reduced=()=>window.matchMedia('(pointer:coarse)').matches;
  let want=null,source=null,ccOn=false,seeking=false,scrubResume=false,doResume=false;
  let hoverTimer,warningTimer,stallTimer,spinning,correctFrame=0,cutIndex=-1,origin=null,backupTime=0;
  let playingId=0,renderId=0;
  let direct=false,savedVolume=.85,feed=null,buffering=false;
  let previousWait=0,attempts=0;
  const balanced=data.fast&&{...data.fast,key:'balanced',short:'1080P'};
  const findTrack=key=>data.streams.find(r=>r.key===key);
  const seen=new Set();
  const chooseTrack=()=>{
    if(sel.value!=='auto')return data.streams.find(r=>r.key===sel.value);
    const net=navigator.connection;
    if(shortStream.supported(balanced))return balanced;
    if(net?.saveData||['slow-2g','2g','3g'].includes(net?.effectiveType))return findTrack('540');
    return findTrack('720');
  };
  const addOption=(label,key)=>{const opt=new Option(label,key);sel.add(opt)};
  addOption('自动','auto');
  for(const stream of [...data.streams].reverse())addOption(stream.label,stream.key);
  seek.max=length;
  data.chapters.forEach(({frame,title,pic},i)=>{
    const li=document.createElement('li'),a=document.createElement('button'),time=document.createElement('small'),img=new Image(),name=document.createElement('span');
    name.textContent=title;time.textContent=clock(frame/30);
    img.alt='';img.src=pic;img.loading='lazy';img.width=208;img.height=117;
    a.type='button';a.append(img,name,time);
    a.onclick=()=>{showList(false);jump(frame/30);begin();history.replaceState(history.state,'',i?'#film/'+(i+1):'#film')};
    li.append(a);list.append(li);
    if(i){
      const mark=document.createElement('i');
      mark.style.left=frame/data.frames*100+'%';
      $('ticks').append(mark);
    }
  });
  function notify(text,ms=2400){
    clearTimeout(warningTimer);
    const el=$('msg');el.textContent=text;el.hidden=!text;
    if(text&&ms)warningTimer=setTimeout(()=>el.hidden=true,ms)
  }
  function showList(state){
    pop.hidden=!state;menu.setAttribute('aria-expanded',String(state));
    if(state){
      const a=list.querySelector('[aria-current=true]')||list.querySelector('button');
      a?.focus({preventScroll:true});a?.scrollIntoView({block:'nearest'});
    }else if(pop.contains(document.activeElement))menu.focus({preventScroll:true});
    awake();
  }
  function announce(ccState){
    ccOn=ccState;
    cc.setAttribute('aria-pressed',String(ccOn));
    if(track)track.mode=ccOn?(native()?'showing':'hidden'):'disabled';
    paintCaption(film.currentTime);
  }
  function paintCaption(t){
    // Text under the picture on tall displays, above the controls on laptops.
    let line='';
    if(ccOn&&!native()){
      const n=Math.floor(t*30+.001);
      line=data.captions.find(([a,b])=>a<=n&&n<b)?.[2]||'';
    }
    if(line!==cue.textContent)cue.textContent=line;
    cue.hidden=!line;
  }
  function timeInfo(t){
    t=limit(t||0,0,length);if(t>length-.00001)t=length;
    const step=indexAt(t);
    seek.value=t;seek.setAttribute('aria-valuetext',clock(t)+' / '+clock(length));
    $('elapsed').textContent=clock(t);bar.style.setProperty('--progress',t*100/length+'%');
    if(cutIndex!==step){
      cutIndex=step;
      $('where').textContent=data.chapters[step].title;
      all('button',list).forEach((a,j)=>a.setAttribute('aria-current',String(step===j)));
    }
    paintCaption(t);
  }
  function bufferInfo(){
    let t=film.currentTime,end=t;
    const ranges=film.buffered;
    for(let i=0;i<ranges.length;i++)if(ranges.start(i)<=t+.25&&ranges.end(i)>t)end=ranges.end(i);
    bar.style.setProperty('--buffer',limit(end/length,0,1)*100+'%');
  }
  function wakeAfter(){
    clearTimeout(hoverTimer);
    if(film.paused||film.ended||!pop.hidden||seeking||film.seeking||buffering||!player.open)return;
    hoverTimer=setTimeout(()=>{
      if(!film.paused&&!film.seeking&&film.readyState>=3&&pop.hidden&&!seeking&&!buffering)room.classList.add('quiet')
    },reduced()?3250:2750);
  }
  function awake(){room.classList.remove('quiet');wakeAfter()}
  function reflect(){
    const stopped=film.paused||film.ended;
    const type=film.ended?'again':stopped?'play':'pause';
    icon(button,type,film.ended?'重播':'播放');
    if(!stopped)button.setAttribute('aria-label','暂停');
    icon(big,type,film.ended?'重新播放':'播放影片');
    big.hidden=!stopped||seeking||!$('buffer').hidden||!pop.hidden;
    if(stopped)awake();else wakeAfter()
  }
  function waiting(flag){
    buffering=flag;
    if(flag)room.classList.remove('quiet');
    clearTimeout(spinning);clearTimeout(stallTimer);$('buffer').hidden=true;
    if(flag&&!film.ended&&player.open){
      spinning=setTimeout(()=>{if(player.open&&!film.paused){$('buffer').hidden=false;reflect()}},300);
      const now=performance.now();
      if(!film.seeking&&!seeking&&want===null&&film.currentTime>0){
        if(now-previousWait>13000)attempts=0;
        if(now-previousWait>700)attempts++;
        previousWait=now;
      }
      if(source===balanced&&feed){
        if(!seeking&&!film.seeking&&film.currentTime>.1)feed.starving();
      }else if(sel.value==='auto'&&!seeking)stallTimer=setTimeout(()=>{
        if(!player.open||film.paused||film.readyState>=3||!source||sel.value!=='auto')return;
        const slower=data.streams[data.streams.indexOf(source)-1];
        if(slower){
          notify('网络较慢，已切换到 '+slower.short);
          swap(slower,want??film.currentTime,true);
        }
      },film.seeking||want!==null?12000:attempts>=3?600:6500);
    }
    reflect()
  }
  function updateVolume(){
    const silent=film.muted||!film.volume;
    icon(mute,silent?'silent':'sound',silent?'打开声音':'静音');mute.setAttribute('aria-pressed',String(silent));
    vol.value=film.muted?0:film.volume;
    vol.style.setProperty('--f',vol.value*100+'%')
  }
  function sound(){
    if(!film.volume){film.volume=savedVolume;film.muted=false}else film.muted=!film.muted;
    updateVolume()
  }
  function begin(){
    if(!player.open)return;
    if(film.error){
      seen.clear();swap(chooseTrack(),backupTime,true);return
    }
    if(film.ended)jump(0);
    const stamp=++playingId;
    film.play().catch(e=>{
      if(stamp!==playingId||e.name==='AbortError'||!player.open)return;
      waiting(false);
      if(e.name==='NotAllowedError')notify('点按播放，开始放映');
    });
    awake()
  }
  function toggle(){
    if(!pop.hidden){showList(false);return}
    if(film.paused||film.ended)begin();
    else{doResume=false;film.pause();awake()}
  }
  function jump(to){
    const t=limit(to,0,length);
    if(film.readyState&&source){want=null;feed?.aim(t);film.currentTime=t}
    else want=t;
    timeInfo(t);
    if(!film.ended)backupTime=t;
    awake()
  }
  function fallback(){
    if(!player.open||source!==balanced)return;
    notify('已切换到兼容播放');
    swap(findTrack('720'),want??(film.error?backupTime:film.currentTime),!film.paused||doResume)
  }
  function swap(stream,t,resume){
    ++playingId;source=stream;
    feed?.close();feed=null;previousWait=0;attempts=0;
    seen.add(stream.key);label.textContent=(sel.value==='auto'?'自动 · ':'')+stream.short;
    want=limit(t,0,length-.01);backupTime=want;
    doResume=resume;
    film.pause();
    film.preload='auto';
    if(stream===balanced){
      try{feed=shortStream.attach(film,stream,want,fallback)}catch(_){fallback();return}
     }else if(stream.key==='2160'){
      feed=window.openCinemaStream(film,stream.src,want,()=>{
        if(source===stream){
          const t=want??film.currentTime;
          sel.value='1080';notify('已切换到 1080P');
          swap(findTrack('1080'),t,doResume||!film.paused)
        }
      });
    }else{film.src=stream.src;film.load()}
    film.playbackRate=Number(rate.value);
    timeInfo(want);announce(ccOn);
    if(resume){waiting(true);begin()}else{waiting(false);awake()}
  }
  function start(i,write=true){
    const ch=data.chapters[limit(i,0,data.chapters.length-1)];
    if(!player.open){
      origin=document.activeElement;direct=!write;
      if(write)history.pushState({screening:true},'',i?'#film/'+(i+1):'#film');
      study.suspend();player.showModal();lockScroll();
      film.poster=$('car').currentSrc||$('car').src;
      showList(false);seen.clear();notify('');
      cutIndex=-1;seeking=false;
    }
    if(!source||film.error)swap(chooseTrack(),ch.frame/30,write);
    else {jump(ch.frame/30);if(write)begin()}
    awake()
  }
  function leave(byRoute=false){
    if(!player.open)return;
    ++playingId;doResume=false;seeking=false;cancelAnimationFrame(renderId);
    feed?.close();feed=null;film.pause();source=null;want=null;
    film.preload='none';film.removeAttribute('src');film.load();
    waiting(false);notify('');
    const full=document.fullscreenElement||document.webkitFullscreenElement;
    if(full&&player.contains(full))fullToggle(room,film).catch(()=>{});
    room.classList.remove('fake-full');player.close();lockScroll();
    origin?.focus?.({preventScroll:true});
    if(!byRoute){
      if(!direct&&history.state?.screening)history.back();
      else history.replaceState(null,'',location.pathname+location.search);
    }
  }
  function route(){
    const match=location.hash.match(/^#film(?:\/(\d{1,2}))?$/);
    if(match)start(limit(Number(match[1]||1)-1,0,data.chapters.length-1),false);
    else leave(true)
  }
  function autoUpdate(){
    cancelAnimationFrame(renderId);
    const refresh=()=>{
      if(!player.open||film.paused||film.ended)return;
      if(want===null&&!seeking){
        if(Math.abs(film.currentTime-correctFrame)>.023){timeInfo(film.currentTime);correctFrame=film.currentTime}
      }
      renderId=requestAnimationFrame(refresh)
    };refresh();
  }
  all('[data-film]').forEach(a=>a.addEventListener('click',e=>{
    if(e.button!==0||e.ctrlKey||e.altKey||e.shiftKey||e.metaKey)return;
    e.preventDefault();showNav(false);start(Number(a.dataset.film));
  }));
  film.addEventListener('loadedmetadata',()=>{
    if(!player.open)return;
    film.playbackRate=Number(rate.value);
    if(want!==null){let t=want;want=null;jump(t)}
  });
  film.addEventListener('timeupdate',()=>{
    if(seeking||want!==null||!player.open)return;
    timeInfo(film.currentTime);bufferInfo();
    if(!film.ended)backupTime=film.currentTime;
  });
  film.addEventListener('resize',()=>{
    if(source===balanced&&sel.value==='auto'&&film.videoHeight)label.textContent='自动 · '+film.videoHeight+'P';
  });
  film.addEventListener('progress',bufferInfo);
  film.addEventListener('playing',()=>{waiting(false);doResume=false;autoUpdate()});
  film.addEventListener('waiting',()=>waiting(true));
  film.addEventListener('seeked',()=>{if(film.readyState>=3)waiting(false)});
  film.addEventListener('canplay',()=>waiting(false));
  film.addEventListener('volumechange',updateVolume);
  film.addEventListener('play',reflect);
  film.addEventListener('pause',()=>{waiting(false);reflect()});
  film.addEventListener('ended',()=>{timeInfo(length);waiting(false);reflect()});
  film.addEventListener('webkitbeginfullscreen',()=>{if(ccOn&&track)track.mode='showing'});
  film.addEventListener('webkitendfullscreen',()=>announce(ccOn));
  film.addEventListener('error',()=>{
    if(!player.open||!source||!film.error)return;
    if(source===balanced){fallback();return}
    const lower=[...data.streams].reverse().find(r=>Number(r.key)<Number(source.key)&&!seen.has(r.key));
    if(lower){
      notify('当前片源暂时无法播放，切换到 '+lower.short);
      sel.value=lower.key;swap(lower,backupTime,true);
    }else{
      waiting(false);notify('视频暂时无法加载，点按播放重试。',0);
      big.hidden=false;awake();
    }
  });
  film.onclick=()=>{if(reduced()&&room.classList.contains('quiet')){awake();return}toggle()};
  big.onclick=button.onclick=toggle;
  $('leave').onclick=()=>leave();
  $('full').onclick=()=>fullToggle(room,film);
  menu.onclick=()=>{showList(pop.hidden);reflect()};
  $('hideCh').onclick=()=>{showList(false);reflect()};
  mute.onclick=sound;
  vol.oninput=()=>{film.volume=+vol.value;film.muted=film.volume===0;if(film.volume)savedVolume=film.volume;updateVolume()};
  cc.onclick=()=>{announce(!ccOn);notify(ccOn?'已开启中文字幕':'已关闭中文字幕',1250);awake()};
  rate.onchange=()=>{film.playbackRate=+rate.value;$('speedLabel').textContent=Number(rate.value)+'×';awake()};
  sel.onchange=()=>{
    seen.clear();const desired=chooseTrack();
    if(desired.key!==source?.key||film.error)swap(desired,want??film.currentTime,!film.paused||doResume);
    else label.textContent=(sel.value==='auto'?'自动 · ':'')+source.short;
    awake()
  };
  seek.addEventListener('pointerdown',e=>{
    seeking=true;scrubResume=!film.paused;
    if(scrubResume)film.pause();
    seek.setPointerCapture(e.pointerId);awake()
  });
  seek.oninput=()=>{const t=Number(seek.value);timeInfo(t);if(!seeking)jump(t)};
  function put(){
    if(!seeking)return;
    seeking=false;jump(Number(seek.value));
    if(scrubResume)begin();
    reflect();tip.hidden=true;
  }
  for(const key of ['pointerup','pointercancel','lostpointercapture'])seek.addEventListener(key,put);
  bar.onpointermove=e=>{
    const thumb=tip.querySelector('.thumb');
    if(!thumb.style.backgroundImage)thumb.style.backgroundImage='url("'+data.sprite+'")';
    const r=bar.getBoundingClientRect(),v=limit((e.clientX-r.left)/r.width,0,1);
    const t=v*length,k=limit(Math.floor(t/2),0,Math.ceil(length/2)-1);
    bar.style.setProperty('--pointer',v*100+'%');
    tip.querySelector('.thumb').style.backgroundPosition=(k%8)*100/7+'% '+Math.floor(k/8)*100/7+'%';
    tip.querySelector('span').textContent=clock(t)+' · '+data.chapters[indexAt(t)].title;tip.hidden=false;
  };
  bar.onpointerleave=()=>tip.hidden=true;
  room.addEventListener('pointermove',e=>{if(e.pointerType!=='touch')awake()},{passive:true});
  room.addEventListener('focusin',awake);
  room.addEventListener('pointerdown',e=>{
    if(!pop.hidden&&!pop.contains(e.target)&&!menu.contains(e.target)&&e.target!==film)showList(false);
  });
  player.addEventListener('cancel',e=>{
    e.preventDefault();if(!pop.hidden)showList(false);else leave();
  });
  player.addEventListener('keydown',e=>{
    if(e.target.matches('select')||e.altKey||e.ctrlKey||e.metaKey)return;
    const key=e.key.toLowerCase();
    if(e.target.matches('input')&&key.startsWith('arrow'))return;
    if(e.target.matches('button')&&(key===' '||key==='enter')&&e.target.matches(':focus-visible')&&e.target!==$('leave'))return;
    if(key===' '||key==='k')toggle();
    else if(key==='arrowright'||key==='arrowleft'||key==='l'||key==='j')jump((want??film.currentTime)+({arrowleft:-5,arrowright:5,l:10,j:-10})[key]);
    else if(key==='arrowup'||key==='arrowdown'){
      film.muted=false;film.volume=limit(film.volume+(key==='arrowup'?.05:-.05),0,1);updateVolume();
    }
    else if(key==='f')$('full').click();
    else if(key==='c')cc.click();
    else if(key==='m')sound();
    else if(key==='home')jump(0);
    else if(key==='end')jump(length-.1);
    else return;
    e.preventDefault();awake();
  });
  window.addEventListener('hashchange',route);
  window.addEventListener('pagehide',()=>film.pause());
  updateVolume();announce(false);route();
})();
