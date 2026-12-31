"""Bounded, independently decodable video fragments for the web viewer.

The five progressive movie encodes and seven full-quality motion studies
remain available. Generate this secondary set directly from the finished
4K frames, not from a previous 1080p encode. The browser fetches only the
fragment containing the playhead, then fills a short look-ahead window.
"""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,time
here=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--threads',type=int,default=8)
ap.add_argument('--only',default='')
ap.add_argument('--replace',action='store_true')
args=ap.parse_args()
ff=os.environ.get('FFMPEG','ffmpeg')
probe=os.environ.get('FFPROBE','ffprobe')
out=Path(os.environ.get('SENNA_WEB',here.parent.parent/'output/senna/cache')).resolve()
film=Path(os.environ.get('SENNA_FILM',here.parent)).resolve()
movie=out/'public/Senna_4K.mp4'
dest=out/'stream'
dest.mkdir(parents=True,exist_ok=True)
load=lambda path:json.loads(path.read_text(encoding='utf-8-sig'))
timeline=load(out/'public/timeline.json')
studies=load(here/'selection.json')['studies']
shots={t['id']:t for t in timeline}
def encode(k,sources,frames,cuts,has_audio,res=1080):
    if args.only and k not in args.only.split(','):return
    target=dest/(k+'.mp4')
    tmp=dest/(k+'.working.mp4')
    begun=time.monotonic()
    inputs=[]
    if len(sources)>1:
        txt=dest/(k+'.ffconcat')
        lines=['ffconcat version 1.0']
        for p,off,n in sources:
            assert not off
            lines.extend(["file '"+p.as_posix().replace("'","'\\''")+"'","duration %.9f"%(n/30)])
        txt.write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
        inputs=['-f','concat','-safe','0','-i',txt]
    else:
        p,off,n=sources[0]
        inputs=([ '-ss','%.8f'%(off/30) ] if off else [])+['-i',p]
    gop=30 if has_audio else 12
    rate={1080:4250,720:2140,540:1120}[res] if has_audio else 4650
    aq='ref=4:bframes=5:b-adapt=2:open-gop=0:scenecut=0:force-cfr=1:aq-mode=3:rc-lookahead=72:sync-lookahead=6:vbv-init=0.88'
    vf=f'scale={res*16//9}:{res}:in_range=tv:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    opts=['-map','0:v:0','-map_chapters','-1','-map_metadata','-1','-vf',vf,
          '-c:v','libx264','-threads',args.threads,'-preset','veryslow','-profile:v','high','-level:v','4.1','-crf',17,
          '-maxrate',str(rate)+'k','-bufsize',str(rate)+'k','-pix_fmt','yuv420p','-x264-params',aq,
          '-g',gop,'-keyint_min',1,'-r:v',30,'-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
          '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
          '-video_track_timescale',90000,'-movflags','+frag_keyframe+delay_moov+default_base_moof+skip_trailer','-use_editlist','1']
    if cuts:opts+=['-force_key_frames',','.join('%.8f'%(n/30) for n in cuts)]
    if has_audio:opts+=['-map','0:a:0','-c:a','copy']
    else:opts+=['-an','-frames:v',frames]
    signature=hashlib.sha256(json.dumps([opts,frames,[(p.name,p.stat().st_size,p.stat().st_mtime_ns,z,n) for p,z,n in sources]]).encode()).hexdigest()
    stamp=dest/(k+'.key')
    if not args.replace and target.is_file() and stamp.is_file() and stamp.read_text()==signature:return
    print('Encoding',k,frames,flush=True)
    subprocess.run([ff,'-v','error','-nostdin','-y','-filter_threads','3','-threads','4',*map(str,inputs+opts),tmp],check=True)
    info=json.loads(subprocess.check_output([probe,'-v','error','-count_packets','-show_streams','-of','json',tmp]))
    v=info['streams'][0]
    print(k,v['nb_read_packets'],v.get('start_time'),v.get('duration'),v.get('avg_frame_rate'),v.get('bit_rate'),flush=True)
    assert int(v['nb_read_packets'])==frames and v['width']==res*16//9 and v['height']==res and v['pix_fmt']=='yuv420p'
    assert v['color_range']=='tv' and v['color_space']==v['color_transfer']==v['color_primaries']=='bt709'
    assert len(info['streams'])==1+int(has_audio)
    tmp.replace(target)
    stamp.write_text(signature,encoding='utf8')
    print('Finished',k,target.stat().st_size,'bytes in',round(time.monotonic()-begun,2),'s',flush=True)
for s in studies:
    pieces=[];cuts=[];total=0
    for k,n in s['clips']:
        original=s.get('clean',False)
        if total:cuts.append(total)
        if len(s['clips'])>1:assert original and shots[k]['n']==n
        pieces.append((film/'Project/Media'/(k+'.mp4') if original else movie,0 if original else shots[k]['start'],n))
        total+=n
    encode(s['key'],pieces,total,cuts,False)
# Identical GOP boundaries and copied AAC for uninterrupted quality changes.
for key,height in [('feature',1080),('feature-720',720),('feature-540',540)]:
    encode(key,[(movie,0,3240)],3240,[t['start'] for t in timeline[1:]],True,height)
