"""Bitstream, timebase, caption, image continuity and audio QC for P15.
Normal usage: python build.py qc. No web service or external media is read.
"""
from pathlib import Path
import hashlib,subprocess as sp,argparse,json,re,os,sys,math
import numpy as np
src=Path(__file__).resolve().parent
home=src.parent
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
cli=argparse.ArgumentParser()
cli.add_argument('--work',type=Path,required=True)
cli.add_argument('--movie',type=Path,default=home/'Senna_4K.mp4')
cli.add_argument('--extras',action='store_true',help='Check the short screening copy and clean loop')
cli.add_argument('--takes',action='store_true',help='Check all completed video strips before the final conform')
cli.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
cli.add_argument('--ffprobe',default=os.environ.get('FFPROBE','ffprobe'))
arg=cli.parse_args()
ff=arg.ffmpeg;probe=arg.ffprobe
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
timeline=load(src/'timeline.json')
book=load(src/'captions.json')
fps=book['fps'];work=arg.work.resolve()
qc=home/'Quality'
qc.mkdir(exist_ok=True,parents=True)
work.mkdir(exist_ok=True,parents=True)
def say(*x):print(*x,flush=True)
def digest(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def dump(p,info):
    p.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def probe_json(p,*params):
    return json.loads(sp.check_output([probe,'-v','error',*params,'-of','json',p]))
def require(ok,*note):
    if not ok:raise RuntimeError(str(note))
def layout(p,n,pixel='yuv420p',codec='h264',audio=False,chapters=False):
    info=probe_json(p,'-show_format','-show_streams','-show_chapters')
    def stream(t):return [a for a in info['streams'] if a['codec_type']==t]
    v=stream('video');a=stream('audio');sub=stream('subtitle')
    require(len(v)==1,p,'video tracks',len(v))
    v=v[0];duration=float(v['duration'])
    require(int(v['nb_frames'])==n and abs(duration-n/fps)<.00006,p,v)
    require(v['codec_name']==codec and v['pix_fmt']==pixel,p,'pixel format')
    require(v['width']==3840 and v['height']==2160 and v['avg_frame_rate']=='30/1' and v['r_frame_rate']=='30/1',p,'format')
    require(v['time_base']=='1/90000' and float(v['start_time'])==0.,p,'timebase')
    if codec=='h264':
        require(v['color_space']==v['color_transfer']==v['color_primaries']=='bt709',p,'colour')
        require(v['level']==51 and v['color_range']=='tv',p,'level')
    ticks=probe_json(p,'-select_streams','v:0','-show_entries','packet=pts,dts,duration')['packets']
    require(len(ticks)==n,p,'packet count')
    require(all(t.get('duration')==3000 for t in ticks),p,'packet duration')
    require(sorted(t['pts'] for t in ticks)==list(range(0,3000*n,3000)),p,'presentation order')
    require(all(b['dts']-a['dts']==3000 for a,b in zip(ticks,ticks[1:])),p,'decode order')
    report=dict(name=p.name,bytes=p.stat().st_size,frames=n,seconds=duration,width=v['width'],height=v['height'],
        codec=codec,fps=v['avg_frame_rate'],video_mbps=round(float(v.get('bit_rate',0))/1.e6,3),
        pixel_format=pixel,profile=v.get('profile'),primaries=v.get('color_primaries'),timebase=v['time_base'],step=3000)
    if audio:
        require(len(a)==1 and a[0]['codec_name']=='aac' and a[0]['channels']==2 and a[0]['sample_rate']=='48000',p,'audio')
        require(abs(float(a[0]['duration'])-duration)<=.022 and abs(float(a[0]['start_time']))<.001,p,'A/V sync')
        require(len(sub)==1 and sub[0]['codec_name']=='mov_text' and sub[0]['tags']['language']=='zho',p,'subtitles')
        # A default soft track can be disabled. A forced track may override the player's setting.
        require(not sub[0]['disposition']['forced'],p,'forced subtitles')
        report['subtitle_default']=bool(sub[0]['disposition']['default'])
        report.update(audio={'codec':a[0]['codec_name'],'hz':int(a[0]['sample_rate']),'channels':a[0]['channels'],
            'kbps':round(float(a[0]['bit_rate'])/1000.,2),'seconds':float(a[0]['duration'])})
        report['optional_subtitle']=sub[0]['tags']['language']
        with p.open('rb') as src_file:
            start=src_file.read(2**20)
            require(0<=start.find(b'moov')<start.find(b'mdat'),p,'faststart')
    else:require(not a,p,'audio on a visual-only strip')
    if chapters:
        marks=info['chapters']
        require(len(marks)==len(book['chapters']),p,'missing chapters')
        for c,(frame,title) in zip(marks,book['chapters']):
            require(abs(frame/fps-float(c['start_time']))<=.0011 and c['tags']['title']==title,p,'chapter marker',title,c)
        report['chapters']=[{'title':c['tags']['title'],'seconds':float(c['start_time'])} for c in marks]
    say('Verified',p.name,n,'frames',pixel,report['video_mbps'],'Mb/s')
    return report
def caption_test(p,n):
    def parse(line):
        h,m,s,milli=map(int,re.split('[:,.]',line))
        return (h*60+m)*60+s+milli/1000
    srt=sp.check_output([ff,'-hide_banner','-loglevel','error','-nostdin','-i',p,'-map','0:s:0','-c:s','srt','-f','srt','pipe:1']).decode('utf-8-sig').strip().replace('\r','')
    pairs=re.findall(r'(\d{2}:\d\d:\d\d,\d{3}) --> (\d{2}:\d\d:\d\d,\d{3})\n([^\n]+)',srt)
    wanted=[(a,min(b,n),txt) for a,b,txt in book['captions'] if a<n]
    require(len(pairs)==len(wanted),p,len(pairs),len(wanted))
    for (x,y,text),(a,b,line) in zip(pairs,wanted):
        require(text==line,p,'subtitle body',line,text)
        require(abs(parse(x)-a/fps)<.002 and abs(parse(y)-b/fps)<.002,p,'caption timing',x,y,a,b)
    return len(pairs)
def meter(p):
    result=sp.run([ff,'-hide_banner','-nostdin','-nostats','-xerror','-loglevel','info','-threads','2','-i',p,
        '-map','0:a:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],stderr=sp.PIPE,check=True)
    end=result.stderr.decode('utf8','replace').split('Summary:')[-1]
    values={}
    for name,label in [('I','integrated_lufs'),('LRA','range_lu'),('Peak','true_peak_dbtp')]:
        m=re.search(r'\b'+name+r':\s*(-?[0-9.]+)',end)
        require(m,p,end);values[label]=float(m.group(1))
    require(values['true_peak_dbtp']<-.1,p,'audio overshoot',values)
    require(-28<values['integrated_lufs']<-9,p,'audio level',values)
    say('Audio',values)
    return values
def pictures(p,takes):
    count=sum(s['n'] for s in takes);W,H=320,180
    cmd=[ff,'-v','error','-xerror','-nostdin','-threads','4','-filter_threads','2','-i',p,'-map','0:v:0',
         '-an','-vf',f'scale={W}:{H}:flags=area,format=rgb24','-fps_mode','passthrough','-threads','1','-f','rawvideo','pipe:1']
    selected={};items=[];last=None
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        for s in takes:
            lengths=[];lights=[];peaks=[];same=[];trace=[];incoming=None
            for i in range(s['n']):
                buf=proc.stdout.read(W*H*3)
                require(len(buf)==W*H*3,p,s['id'],i,'early EOF')
                rgb=np.frombuffer(buf,np.uint8).reshape(H,W,3)
                luma=(rgb[:,:,0].astype(np.float32)*.2126+rgb[:,:,1]*.7152+rgb[:,:,2]*.0722)
                top=float(luma.max());level=float(luma.mean())
                pos=s['start']+i
                require(top>13,p,pos,'empty or black')
                lights.append(level);peaks.append(top)
                if last is not None:
                    gap=float(np.mean(np.abs(luma-last)))
                    if i==0:incoming=round(gap,4)
                    else:
                        lengths.append(gap)
                        if gap<.0001:same.append(i)
                last=luma
                if i in (0,s['n']//4,s['n']//2,s['n']*3//4,s['n']-1):selected[pos]=buf
            changes=np.asarray(lengths)
            for j,v in enumerate(changes):
                med=float(np.median(changes[max(0,j-5):j+6]))
                if v>max(4.,6.*med):trace.append([j+1,round(v,4),round(med,4)])
            q={'id':s['id'],'n':s['n'],'start':s['start'],'luma_mean_min_max':[round(min(lights),3),round(max(lights),3)],
               'frame_difference_median':round(float(np.median(changes)),4),'frame_difference_max':round(max(lengths),4),
               'incoming_difference':incoming,'identical_small_previews':same,'local_change_review':trace}
            items.append(q)
            say('Decoded',s['id'],q['n'],'mean Y range',q['luma_mean_min_max'],'review',len(trace),len(same))
        require(not proc.stdout.read(1),'excess output frames',p)
        require(proc.wait()==0,'decode error',p)
    require(count==sum(s['n'] for s in items),'decode length')
    if len(items)>1:
        for k in range(0,len(items),6):
            sheet=work/(p.stem+'-strip-%02d.jpg'%(1+k//6))
            group=list(selected.values())[5*k:5*(k+6)]
            sp.run([ff,'-v','error','-y','-nostdin','-f','rawvideo','-pix_fmt','rgb24','-video_size','320x180',
                '-i','pipe:0','-vf','tile=5x%d:padding=3:color=0x101820'%(len(group)//5),'-q:v','2','-frames:v','1','-update','1',sheet],input=b''.join(group),check=True)
    return items
def movie(p,takes):
    n=sum(s['n'] for s in takes);result=layout(p,n,audio=True,chapters=True)
    result['subtitle_cues']=caption_test(p,n)
    result['audio'].update(meter(p))
    result['sha256']=digest(p)
    result['decode']=pictures(p,takes)
    dump(qc/(p.stem+'.json'),result)
    say('Passed',p.name)
def strips():
    status={};images=load(home/'Project/Graphics/index.json')
    for s in timeline:
        n=s['n'];k=s['id']
        edit=home/'Project/Media'/(k+'.mp4')
        if edit.is_file():status['Media/'+edit.name]=layout(edit,n,'yuv444p')
        ink=home/'Project/Graphics'/(k+'.mov')
        if k in images and ink.is_file():status['Graphics/'+ink.name]=layout(ink,n,'argb','qtrle')
        final=work/'finished'/(k+'.mp4')
        if final.is_file():status['Conform/'+final.name]=layout(final,n)
    say('Conform strips',len(status),'of',len(timeline)*2+len(images))
    dump(work/'conform-status.json',status)
def extras():
    p=home/'Preview/Senna_Prelude_4K.mp4'
    r=layout(p,384,audio=True)
    r['subtitle_cues']=caption_test(p,384)
    r['audio'].update(meter(p))
    r['sha256']=digest(p)
    r['decode']=pictures(p,timeline[:4])
    r['chapters']=[dict(title=t['tags']['title'],seconds=float(t['start_time'])) for t in probe_json(p,'-show_chapters')['chapters']]
    require(len(r['chapters'])==2 and r['subtitle_cues']==4,p,'titles')
    dump(qc/(p.stem+'.json'),r)
    p=home/'Preview/Senna_Orbit_4K.mp4'
    r=layout(p,540)
    r['sha256']=digest(p)
    r['decode']=pictures(p,[{'n':540,'id':'OrbitLoop','start':0}])
    require(not r['decode'][0]['identical_small_previews'],p,'repeated frame')
    def frames(a):
        buf=sp.check_output([ff,'-v','error','-xerror','-nostdin','-threads','2','-filter_threads','2',
            '-ss','%.8f'%(a/30),'-i',p,'-vf','scale=720:405:flags=area,format=rgb24',
            '-frames:v','5','-threads','1','-f','rawvideo','pipe:1'])
        return np.frombuffer(buf,np.uint8).reshape(5,405,720,3).astype('f')
    allframes=np.concatenate([frames(535),frames(0)])
    diffs=np.mean(np.abs(np.diff(allframes,axis=0)),axis=(1,2,3))
    ratio=diffs[4]/np.median(np.delete(diffs,4))
    r['loop_seam']={'delta_mae':[round(float(q),5) for q in diffs],'relative_to_local_median':round(float(ratio),4)}
    require(.13<ratio<3.,p,r['loop_seam'])
    dump(qc/(p.stem+'.json'),r)
    say('Checked both supplementary clips, orbit seam',r['loop_seam'])
if __name__=='__main__':
    if arg.takes:strips()
    elif arg.extras:extras()
    else:
        movie(arg.movie.resolve(),timeline)

