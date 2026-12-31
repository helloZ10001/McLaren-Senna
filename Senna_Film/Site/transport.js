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
