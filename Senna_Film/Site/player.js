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
