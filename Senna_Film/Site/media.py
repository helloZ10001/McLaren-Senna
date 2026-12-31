"""Create web renditions without changing the archive master.

Prerequisites: Python >= 3.10, FFmpeg and ffprobe. SENNA_FILM points to the
finished Senna_Film directory; SENNA_WEB is the site build cache. When the
original render jobs run concurrently, --conform <work>/finished --ready
can precompute each completed take separately. A full build uses that same
frame-accurate path with the final master as input.
"""
import sys,os,subprocess,json,hashlib,shutil,time,argparse,math
from pathlib import Path
here=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--conform',type=Path,help='Folder of finished 4K picture takes')
ap.add_argument('--ready',action='store_true')
ap.add_argument('--replace',action='store_true')
ap.add_argument('--shots',default='ALL')
ap.add_argument('--phase',default='all',choices=['all','streams','studies','join','stills'])
ap.add_argument('--qualities',default='540,720,1080,2160')
ap.add_argument('--threads',type=int,default=5)
args=ap.parse_args()
ff=os.environ.get('FFMPEG','ffmpeg')
probe=os.environ.get('FFPROBE','ffprobe')
out=Path(os.environ.get('SENNA_WEB',here.parent.parent/'output/senna/cache')).resolve()
home=Path(os.environ.get('SENNA_FILM',here.parent)).resolve()
media=home/'Project/Media';movie=out/'public/Senna_4K.mp4'
for sub in ['tracks','study','web','pics','key']: (out/sub).mkdir(exist_ok=True,parents=True)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def say(*a):print(*a,flush=True)
timeline=read(out/'public/timeline.json')
selection=read(here/'selection.json')
byname={s['id']:s for s in timeline}
length=sum(x['n'] for x in timeline)
jobs=[s for s in timeline if args.shots=='ALL' or s['id'] in args.shots.split(',')]
quality=list(map(int,args.qualities.split(',')))
assert length==3240
# Target quality with peak caps in kb/s. The public UHD master preserves the original H.264 samples.
rates={540:(19.5,1900),720:(18.75,3850),1080:(17.75,8600),2160:(17,28800)}
def options(res,study=False):
    crf,maxrate=rates[res]
    if study:crf,maxrate=16,24000
    extras='ref=3:bframes='+('0' if study else '3')+':scenecut=0:open-gop=0:force-cfr=1:aq-mode=3:rc-lookahead=16:sync-lookahead=3'
    return ['-c:v','libx264','-preset','slow','-profile:v','high','-level:v','5.1' if res>1080 else '4.1','-crf',crf,
        '-threads',args.threads,'-maxrate',str(maxrate)+'k','-bufsize',str(2*maxrate)+'k',
        '-pix_fmt','yuv420p','-x264-params',extras,'-g',5 if study else 60,'-keyint_min',1,'-r:v',30,
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-video_track_timescale',90000,'-movflags','+faststart']
def filter_to(res):
    return 'scale=-2:'+str(res)+':in_range=tv:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
def ffmpeg(cmd):
    subprocess.run([ff,'-hide_banner','-loglevel','error','-y','-nostdin','-filter_threads','2','-filter_complex_threads','2',
                    *map(str,cmd)],check=True)
def tmp(p):return p.with_name(p.stem+'.working'+p.suffix)
def check(p,res,n):
    q=json.loads(subprocess.check_output([probe,'-v','error','-select_streams','v:0','-show_entries','stream=codec_name,height,width,nb_frames,avg_frame_rate,duration,codec_tag_string,color_space,color_primaries,color_transfer,color_range','-of','json',p]))['streams'][0]
    assert (q['width'],q['height'],q['avg_frame_rate'],int(q['nb_frames']))==(res*16//9,res,'30/1',n),(p,q)
    assert abs(float(q['duration'])-n/30)<.0005 and q['codec_name']=='h264' and q['color_space']==q.get('color_transfer')==q.get('color_primaries')=='bt709' and q['color_range']=='tv',(p,q)
def source(s,clean=False):
    if clean:return media/(s['id']+'.mp4'),0
    if args.conform:return args.conform.resolve()/(s['id']+'.mp4'),0
    return movie,s['start']
def inputs(p,offset=0):
    return ['-threads','2',*(['-ss','%.8f'%(offset/30)] if offset else []),'-i',p]
def fingerprint(target,files,extra):
    state=[str(target.name),'P15-4',extra]
    for path in files:
        if not path.is_file():
            if args.ready:return None
            raise FileNotFoundError(path)
        st=path.stat()
        state.append([path.name,st.st_size,st.st_mtime_ns])
    sign=hashlib.sha256(json.dumps(state).encode()).hexdigest()
    stamp=(out/'key'/(target.parent.name+'-'+target.name+'.txt'))
    if target.exists() and stamp.exists() and not args.replace and stamp.read_text()==sign:return None
    return lambda:stamp.write_text(sign,encoding='utf-8')
def work(target,cmd,done,res,count):
    t=time.monotonic();say('START',target.name,count)
    ffmpeg(cmd+[tmp(target)])
    check(tmp(target),res,count)
    tmp(target).replace(target);done()
    say('READY',target.name,target.stat().st_size,'bytes',round(time.monotonic()-t,1),'s')
def track(s,q):return out/'tracks'/('%s-%s.mp4'%(s['id'],q))
def compress():
    for s in jobs:
        p,start=source(s)
        for q in quality:
            to=track(s,q);opts=options(q)
            commit=fingerprint(to,[p],[opts,start,s['n'],filter_to(q)])
            if not commit:continue
            work(to,inputs(p,start)+['-map','0:v:0','-vf',filter_to(q),'-an','-frames:v',s['n'],*opts],commit,q,s['n'])
def concat(items,name):
    c=out/(name+'.ffconcat')
    rows=['ffconcat version 1.0']
    for p,n in items:
        rows.extend(["file '"+p.as_posix().replace("'","'\\''")+"'",'duration %.9f'%(n/30)])
    c.write_text('\n'.join(rows)+'\n',encoding='utf8',newline='\n')
    return ['-f','concat','-safe','0','-i',c]
def assemble():
    for q in quality:
        clips=[(track(s,q),s['n']) for s in timeline]
        result=out/'web'/('film-%d.mp4'%q)
        done=fingerprint(result,[p for p,n in clips]+[movie],['mux',q])
        if not done:continue
        work(result,[*concat(clips,'final-'+str(q)),'-i',movie,'-map','0:v:0','-map','1:a:0',
            '-map_chapters','1','-map_metadata','1','-video_track_timescale',90000,'-c','copy','-movflags','+faststart'],done,q,length)
def labs():
    for unit in selection['studies']:
        names=unit['clips'];key=unit['key'];n=sum(c for _,c in names)
        specs=[(byname[k],k0) for k,k0 in names]
        sources=[source(s,unit.get('clean',False)) for s,_ in specs]
        to=out/'study'/(key+'.mp4')
        opts=options(1080,True)
        done=fingerprint(to,[p for p,z in sources],[names,opts,unit.get('clean',False)])
        if not done:continue
        if len(names)>1:
            assert all(c==s['n'] and z==0 for (s,c),(p,z) in zip(specs,sources))
            input_=['-threads','2',*concat([(p,c) for (_,c),(p,z) in zip(specs,sources)],'study-'+key)]
        else:input_=inputs(*sources[0])
        work(to,input_+['-map','0:v:0','-vf',filter_to(1080),'-an','-frames:v',n,*opts],done,1080,n)
def get_shot(frame):return next(s for s in reversed(timeline) if s['start']<=frame)
def pic(name,p,offset,width):
    to=out/'pics'/(name+'.png')
    done=fingerprint(to,[p],[offset,width])
    if not done:return
    graph='scale='+str(width)+':-2:in_range=tv:out_range=full:in_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=rgb24'
    ffmpeg(inputs(p,offset)+['-map','0:v:0','-frames:v',1,'-vf',graph,'-update',1,tmp(to)])
    tmp(to).replace(to);done();say('STILL',to.name)
def covers():
    for k in ('hero','studio'):
        n=selection[k];s=get_shot(n);p,z=source(s,True)
        poster=home/'Senna_Poster_4K.png'
        if k=='hero' and n==3234 and poster.is_file():
            to=out/'pics/hero.png'
            done=fingerprint(to,[poster],['original-still',n])
            if done:
                with poster.open('rb') as f:
                    f.seek(16)
                    assert f.read(8)==bytes.fromhex('00000f0000000870')
                shutil.copyfile(poster,tmp(to));tmp(to).replace(to);done();say('STILL',to.name)
            continue
        pic(k,p,z+n-s['start'],3840 if k=='hero' else 2560)
    for i,(n,_) in enumerate(selection['chap']):
        s=get_shot(n);p,z=source(s,True)
        if s['id'] in ('Section','Window'):p,z=source(s)
        pic('chap%02d'%i,p,z+n-s['start'],1152)
    for lab in selection['studies']:
        pic('study-'+lab['key'],out/'study'/(lab['key']+'.mp4'),0,1600)
    if (out/'web/film-540.mp4').is_file():
        p=out/'web/film-540.mp4'
        to=out/'pics/scrub.png';done=fingerprint(to,[p],'2 seconds')
        if done:
            ffmpeg(inputs(p)+['-vf',"select='not(mod(n,60))',scale=288:162:in_color_matrix=bt709:flags=lanczos,format=rgb24,tile=8x8",
                '-frames:v','1','-update','1',tmp(to)])
            tmp(to).replace(to);done()
if __name__=='__main__':
    if args.phase in ('all','studies'):labs()
    if args.phase in ('all','streams'):compress()
    if args.phase in ('all','join'):assemble()
    if args.phase in ('all','stills'):covers()
