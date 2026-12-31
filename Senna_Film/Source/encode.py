"""P15 / high bit rate offline conform from 3840 x 2160 Cycles PNGs.
Only `proof` accepts preview frames, which cannot enter the conform.
Run with --mode clean and master, or both to share the grade.
"""
from pathlib import Path
import re,shutil,json,subprocess,os,argparse,sys,time
here=Path(__file__).resolve().parent
root=here.parent;project=root/'Project'
timeline=json.loads((here/'timeline.json').read_text(encoding='utf-8'))
takes={s['id']:s for s in timeline}
parser=argparse.ArgumentParser()
parser.add_argument('--work',type=Path,required=True)
parser.add_argument('--mode',choices=['proof','clean','master','both','finish','poster','preview','orbit'],required=True)
parser.add_argument('--shots',default='ALL')
parser.add_argument('--image',type=Path)
parser.add_argument('--original',type=Path,help='Optional path to the original 1,164 direct 4K frames.')
parser.add_argument('--out',type=Path)
parser.add_argument('--graphics',type=Path)
parser.add_argument('--replace',action='store_true')
parser.add_argument('--use-graded',action='store_true',help='Use the supplied clean VSE clips for a new title or sound edit.')
parser.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
parser.add_argument('--threads',type=int,default=6)
parser.add_argument('--strips',type=Path,help='Custom conform directory for a tested alternate encode')
parser.add_argument('--crf',type=int,default=8,choices=range(1,24),help='AVC quality of 4:2:0 delivery strips')
args=parser.parse_args()
ff=shutil.which(args.ffmpeg) or Path(args.ffmpeg).resolve()
work=args.work.resolve()
clean=project/'Media'
graphic=project/'Graphics'
graded=args.strips.resolve() if args.strips else work/('reedit' if args.use_graded else 'finished')
for p in [clean,graphic,graded]:p.mkdir(exist_ok=True,parents=True)
def run(cmd):
    subprocess.run([ff,'-nostdin','-y','-hide_banner','-loglevel','warning','-stats','-stats_period','30','-filter_threads','3',
        '-filter_complex_threads','3',*map(str,cmd)],check=True,cwd=here)
def inspect_video(path,length):
    # ISO BMFF single-video strips. Reject silent frame-rate fallback,
    # truncation, dropped frames or variable decode timing before replacing.
    with path.open('rb') as stream:
        # This project writes all MP4 outputs with faststart.
        chunk=stream.read(2**20)
    def value(k,n):
        off=chunk.index(k)+n
        return int.from_bytes(chunk[off:off+4],'big')
    timings=(value(b'mdhd',16),value(b'stts',8),value(b'stts',12),value(b'stts',16),value(b'stsz',12))
    if timings!=(90000,1,length,3000,length):
        raise ValueError(f'Invalid clock or length in {path} {timings}, expected {length} at 30 fps')
def subtitle_default_off(path):
    # The MP4 muxer may force the first subtitle track to enabled even when
    # disposition is zero. Clear just track_enabled, preserving track_in_movie,
    # language, all samples, offsets, flags on audio/video and chapter index.
    with path.open('r+b') as f:
        data=f.read(2**20)
        def boxes(first,end,kind):
            while first+8<=end:
                length=int.from_bytes(data[first:first+4],'big')
                if length<8 or first+length>end:break
                if data[first+4:first+8]==kind:yield first+8,first+length
                first+=length
        root=next(boxes(0,len(data),b'moov'))
        changed=0
        for tr in boxes(*root,b'trak'):
            md=next(boxes(*tr,b'mdia'))
            handler=next(boxes(*md,b'hdlr'))[0]
            if data[handler+8:handler+12]!=b'sbtl':continue
            flag=next(boxes(*tr,b'tkhd'))[0]+3
            f.seek(flag);f.write(bytes([data[flag]&254]))
            changed+=1
        assert changed==1,(path,changed)
def codec(kind):
    editing=kind=='edit'
    q='8' if editing else '9' if kind=='ui' else str(args.crf)
    tune='ref=4:bframes=3:open-gop=0:aq-mode=3:aq-strength=0.85:rc-lookahead=20:sync-lookahead=4:scenecut=0:force-cfr=1:colorprim=bt709:transfer=bt709:colormatrix=bt709'
    return ['-c:v','libx264','-pix_fmt','yuv444p' if editing else 'yuv420p','-preset','medium' if editing else 'slow',
        '-threads',4 if editing else args.threads,'-profile:v','high444' if editing else 'high','-level:v','5.1',
        '-maxrate','235M' if editing else '155M','-bufsize','270M' if editing else '205M','-x264-params',tune,
        '-r:v','30','-g','60','-keyint_min','1','-fps_mode','cfr','-video_track_timescale','90000','-color_range','tv','-colorspace','bt709',
        '-color_primaries','bt709','-color_trc','bt709','-crf',q,'-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-movflags','+faststart']
to_yuv='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format='
standard=',setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
def grade(name):
    look='Atelier'
    if name in ('Link','Optic','Foil','Seal','Pilot','Display','Hero'):look='Macro'
    if name in ('Grid','Chase','Pass'):look='Track'
    if name in ('Section','Window','Spread','Return'):look='Cut'
    light=.146 if name in ('Optic','Grid','Airbrake','Hero') else .045 if name in ('Window','Section','Return','Spread') else .085
    falloff=9.64 if name in ('Grid','Chase','Pass','Hero','Link','Optic') else 11.36
    lut='format=gbrp,lut3d=file=Data/P15_'+look+'.cube:interp=tetrahedral,'
    # Threshold in RGB, blur in a reduced light buffer, and screen it in.
    # The untouched full-resolution path retains all geometric detail.
    fn="clip((val-186)*3.42,0,255)"
    transfer="lutrgb=r='"+fn+"':g='"+fn+"':b='"+fn+"'"
    return (lut+'split=2[picture][bright];[bright]scale=960:540:flags=area,format=gbrp,'+transfer+
        ',gblur=sigma=4.7:steps=3,scale=3840:2160:flags=bicubic,format=gbrp[bloom];'+
        '[picture][bloom]blend=all_mode=screen:all_opacity='+str(light)+':shortest=1,'+
        'format=rgb24,vignette=angle=PI/'+str(falloff)+':eval=init:dither=1,format=rgb24,setsar=1')
def plates(name):
    s=takes[name];length=s['n']
    if 'from' in s and args.original:
        d=args.original.resolve();fmt='%05d.png';start=s['from']
    else:
        d=work/'master';fmt=name+'_%04d.png';start=0
    for i in range(start,start+length):
        with (d/(fmt%i)).open('rb') as f:
            f.seek(16)
            assert f.read(8)==bytes.fromhex('00000f0000000870'),(name,i)
            f.seek(-8,2)
            assert f.read(8)==bytes.fromhex('49454e44ae426082'),(name,i)
    return ['-threads','3','-framerate','30','-start_number',start,'-i',d/fmt]
def tmp(p):return p.with_name(p.stem+'.working'+p.suffix)
def encode(name):
    tick=time.monotonic()
    outfile=clean/(name+'.mp4');final=graded/(name+'.mp4')
    length=takes[name]['n']
    editing=args.mode in ('clean','both') and (args.replace or not outfile.is_file())
    render=args.mode in ('master','both') and (args.replace or not final.is_file())
    if not (editing or render):return
    print('CONFORM',name,length,args.mode,flush=True)
    if args.use_graded:
        if editing:raise ValueError('--use-graded expects --mode master')
        inspect_video(outfile,length)
        call=['-threads','3','-i',outfile]
        path='[0:v]trim=end_frame='+str(length)+',setpts=PTS-STARTPTS,scale=in_range=tv:out_range=full:in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=rgb24,setsar=1'
    else:
        call=plates(name)
        path='[0:v]trim=end_frame='+str(length)+',setpts=PTS-STARTPTS,'+grade(name)
    if editing and render:path+=',split=2[edit][output];'
    elif editing:path+='[edit];'
    else:path+='[output];'
    if editing:path+='[edit]'+to_yuv+'yuv444p'+standard+'[clean];'
    if render:
        captions=graphic/(name+'.mov')
        if captions.is_file():
            call+=['-threads','2','-i',captions]
            path+='[1:v]format=rgba,setpts=PTS-STARTPTS[layer];[output][layer]overlay=alpha=straight:format=rgb:shortest=1,format=rgb24,'
        else:
            if name in json.loads((graphic/'index.json').read_text(encoding='utf-8')):raise FileNotFoundError(captions)
            path+='[output]'
        path+=to_yuv+'yuv420p'+standard+'[master];'
    call+=['-filter_complex',path[:-1]]
    if editing:call+=['-map','[clean]','-an','-frames:v',length,*codec('edit'),tmp(outfile)]
    if render:call+=['-map','[master]','-an','-frames:v',length,*codec('deliver'),tmp(final)]
    run(call)
    if editing:inspect_video(tmp(outfile),length)
    if render:inspect_video(tmp(final),length)
    if editing:tmp(outfile).replace(outfile)
    if render:tmp(final).replace(final)
    print('DONE',name,round(time.monotonic()-tick,1),flush=True)
def finish():
    clips=[]
    for t in timeline:
        p=graded/(t['id']+'.mp4')
        assert p.is_file()
        clips.extend(["file '"+p.as_posix().replace("'","'\\''")+"'",'duration %.9f'%(t['n']/30.)])
    files=work/'deliver.ffconcat'
    files.write_text('ffconcat version 1.0\n'+'\n'.join(clips)+'\n',encoding='utf8',newline='\n')
    mp4=args.out.resolve() if args.out else root/'Senna_4K.mp4'
    run(['-f','concat','-safe','0','-i',files,'-i',project/'Audio/Master.wav','-i',root/'Subtitles/Senna.zh-CN.srt',
        '-i',here/'chapters.ffmeta','-map','0:v','-map','1:a','-map','2:s','-map_metadata','3','-map_chapters','3',
        '-c:v','copy','-video_track_timescale','90000','-c:a','aac','-b:a','320k','-ar','48000','-c:s','mov_text',
        '-metadata:s:s:0','language=zho','-metadata:s:s:0','handler_name=简体中文','-disposition:s:0','0',
        '-metadata:s:a:0','handler_name=配乐与音效 · 立体声','-movflags','+faststart',tmp(mp4)])
    subtitle_default_off(tmp(mp4))
    inspect_video(tmp(mp4),sum(s['n'] for s in timeline))
    tmp(mp4).replace(mp4)
def orbit_loop():
    # Separate continuous clean turntable, including the last 0.16 degrees
    # spanned when jumping back from frame 539 to 0. No duplicated endpoints.
    keys=('Approach','Orbit','Profile')
    assert sum(takes[k]['n'] for k in keys)==540
    source=[];graph=''
    for i,k in enumerate(keys):
        n=takes[k]['n']
        if args.use_graded:
            path=clean/(k+'.mp4')
            inspect_video(path,n)
            source+=['-threads','2','-i',path]
        else:
            source+=['-t',str(n/30),*plates(k)]
        graph+=f'[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS[s{i}];'
    graph+='[s0][s1][s2]concat=n=3:v=1:a=0,settb=1/30,setpts=N,'
    if args.use_graded:
        graph+='scale=in_range=tv:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format='
    else:
        assert all(grade(k)==grade('Orbit') for k in keys)
        graph+=grade('Orbit')+','+to_yuv
    graph+='yuv420p'+standard+'[master]'
    out=args.out.resolve() if args.out else root/'Preview/Senna_Orbit_4K.mp4'
    out.parent.mkdir(exist_ok=True,parents=True)
    run([*source,'-filter_complex',graph,'-map','[master]','-frames:v','540','-an','-sn',
         '-metadata','title=迈凯伦塞纳 · 360° 环绕',*codec('deliver'),tmp(out)])
    inspect_video(tmp(out),540)
    tmp(out).replace(out)
def preview():
    # A short 12.8 s screening copy. The native video packets are shared with
    # the feature, with an independent music tail and a two-chapter menu.
    length=384
    subset=timeline[:4]
    assert sum(s['n'] for s in subset)==length
    available=[graded/(s['id']+'.mp4') for s in subset]
    if all(p.is_file() for p in available):
        lines=['ffconcat version 1.0']
        for s,plate in zip(subset,available):
            inspect_video(plate,s['n'])
            lines.extend(["file '"+plate.as_posix().replace("'","'\\''")+"'",'duration %.9f'%(s['n']/30)])
        files=work/'prelude.ffconcat'
        files.write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
        source=['-f','concat','-safe','0','-i',files]
    else:
        # A fresh work directory has no temporary conformed strips. The
        # delivery master has a closed GOP at this cut. Preserve all 384
        # video samples exactly, avoiding the B-frame tail of a -t trim.
        film=root/'Senna_4K.mp4'
        inspect_video(film,sum(s['n'] for s in timeline))
        head=work/'prelude-source.mp4'
        run(['-i',film,'-map','0:v:0','-frames:v',length,'-c:v','copy',
             '-map_metadata','-1','-map_chapters','-1','-movflags','+faststart',tmp(head)])
        inspect_video(tmp(head),length)
        tmp(head).replace(head)
        source=['-i',head]
    meta=work/'prelude.ffmeta'
    meta.write_text(';FFMETADATA1\ntitle=迈凯伦塞纳 · 序章\n'
        '[CHAPTER]\nTIMEBASE=1/30\nSTART=0\nEND=288\ntitle=从链轮到灯光\n'
        '[CHAPTER]\nTIMEBASE=1/30\nSTART=288\nEND=384\ntitle=整车亮相\n',encoding='utf8',newline='\n')
    out=args.out.resolve() if args.out else root/'Preview/Senna_Prelude_4K.mp4'
    out.parent.mkdir(exist_ok=True,parents=True)
    run([*source,'-i',project/'Audio/Master.wav','-i',root/'Subtitles/Senna.zh-CN.srt',
        '-i',meta,'-t','12.8','-map','0:v:0','-map','1:a:0','-map','2:s:0','-map_metadata','3','-map_chapters','3',
        '-c:v','copy','-video_track_timescale','90000','-af','atrim=end_sample=614400,afade=t=out:st=12.02:d=0.78:curve=qsin',
        '-c:a','aac','-ar','48000','-b:a','320k','-c:s','mov_text','-disposition:s:0','0',
        '-metadata:s:s:0','language=zho','-metadata:s:s:0','handler_name=简体中文','-movflags','+faststart',tmp(out)])
    subtitle_default_off(tmp(out));inspect_video(tmp(out),length)
    tmp(out).replace(out)
def poster():
    # Still from the full-resolution native render before video quantisation.
    picture=work/'master/Hero_0174.png'
    with picture.open('rb') as f:
        header=f.read(26)
        if header[16:24]!=bytes.fromhex('00000f0000000870'):raise ValueError(picture)
    out=args.out.resolve() if args.out else root/'Senna_Poster_4K.png'
    run(['-i',picture,'-filter_complex','[0:v]'+grade('Hero')+'[plate]','-map','[plate]',
         '-pix_fmt','rgb24','-frames:v',1,'-update','1',tmp(out)])
    tmp(out).replace(out)
def proof():
    assert args.image and args.out and args.shots in takes
    command=['-i',args.image.resolve()]
    graph='[0:v]scale=3840:2160:flags=lanczos,setsar=1,'+grade(args.shots)
    if args.graphics:
        command+=['-i',args.graphics.resolve()]
        graph+='[main];[1:v]format=rgba[fg];[main][fg]overlay=format=rgb:alpha=straight,format=rgb24'
    run(command+['-filter_complex',graph+'[o]','-map','[o]','-frames:v','1','-r:v','30','-update','1',args.out.resolve()])
if __name__!='__main__':pass
elif args.mode=='proof':proof()
elif args.mode=='finish':finish()
elif args.mode=='poster':poster()
elif args.mode=='preview':preview()
elif args.mode=='orbit':orbit_loop()
else:
    for k in (takes if args.shots=='ALL' else args.shots.split(',')):
        encode(k)
