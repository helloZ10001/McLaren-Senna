"""Measure encoding loss using the original UHD frames, grade and alpha layers.

The reference is the full-resolution BT.709 4:2:0 signal immediately before
AVC compression. Compute SSIM on all pixels of each frame, plus average PSNR.
Inspect chapter boundaries separately to check editing continuity.
"""
from pathlib import Path
import json,sys,os,runpy,subprocess as sp,argparse,re,hashlib,statistics,functools,math
src=Path(__file__).resolve().parent
home=src.parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
parser.add_argument('--work',type=Path,required=True)
parser.add_argument('--original',type=Path,help='Original 1164 native plates if not re-rendered')
parser.add_argument('--movie',type=Path,help='Compare the complete final delivery instead of the pre-mux strips')
parser.add_argument('--shots',default='all')
parser.add_argument('--clips',type=Path,help='Alternative graded strips for comparison')
parser.add_argument('--stats',type=Path,default=home/'Quality/Compression')
parser.add_argument('--ready',action='store_true')
args=parser.parse_args()
args.work=args.work.resolve()
if args.original:args.original=args.original.resolve()
args.stats=args.stats.resolve();args.stats.mkdir(exist_ok=True,parents=True)
def encoder():
    argv=sys.argv
    try:
        sys.argv=['encode','--mode','master','--work',str(args.work),'--ffmpeg',args.ffmpeg]
        if args.original:sys.argv+=['--original',str(args.original)]
        return runpy.run_path(str(src/'encode.py'),run_name='grade_functions')
    finally:sys.argv=argv
enc=encoder()
images=json.loads((enc['graphic']/'index.json').read_bytes())
@functools.cache
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(t):
    name=t['id'];n=t['n'];offset=t['start']
    clip=(args.clips or enc['graded'])/(name+'.mp4')
    target=args.movie or clip
    if args.ready and not target.exists():return
    stat=args.stats/(name+'.json')
    sha=digest(target)
    if args.ready and stat.exists():
        old=json.loads(stat.read_bytes())
        if old.get('input_sha256')==sha and old.get('frames')==n:
            print('Already measured',name,n,flush=True);return
    inputs=enc['plates'](name)
    graph='[0:v]trim=end_frame='+str(n)+',setpts=PTS-STARTPTS,'
    idx=1

    graph+=enc['grade'](name)+','
    if name in images:
        inputs.extend(['-threads','1','-i',enc['graphic']/(name+'.mov')])
        graph=graph[:-1]+'[background];[1:v]format=rgba,setpts=PTS-STARTPTS[layer];[background][layer]overlay=alpha=straight:format=rgb:shortest=1,format=rgb24,'
        idx=2
    graph+=enc['to_yuv']+'yuv420p'+enc['standard']+',setsar=1,settb=1/30,setpts=N,split=2[a][b];'
    graph+='['+str(idx)+':v]trim=end_frame='+str(n)+',settb=1/30,setpts=N[decoded];'
    graph+='[decoded][a]ssim=stats_file=-:shortest=1[m];[m][b]psnr=shortest=1[out]'
    if args.movie:inputs+=['-ss',f'{offset/30.:.9f}']
    inputs+=['-threads','2','-i',target.resolve()]
    cmd=[enc['ff'],'-nostdin','-nostats','-hide_banner','-xerror','-filter_threads','3','-filter_complex_threads','3',
         *inputs,'-filter_complex',graph,'-frames:v',n,'-map','[out]','-threads','1','-f','null','-']
    print('Checking',name,n,flush=True)
    p=sp.run(list(map(str,cmd)),capture_output=True,cwd=src)
    err=p.stderr.decode('utf8','replace')
    metrics=re.findall(rb'n:(\d+) Y:([\d.]+) U:([\d.]+) V:([\d.]+) All:([\d.]+)',p.stdout)
    ratio=re.search(r'PSNR y:([0-9.inf]+).*?average:([0-9.inf]+)',err)
    if p.returncode or not ratio or [int(k[0])for k in metrics]!=list(range(1,n+1)):
        raise ValueError((name,p.returncode,len(metrics),p.stdout[:140],err[-700:]))
    values=[float(k[4]) for k in metrics];Y=[float(k[1]) for k in metrics]
    weakest=values.index(min(values))
    result=dict(id=name,input_sha256=sha,frames=n,size=[3840,2160],
                reference='graded YUV420p BT.709 before H.264',
                psnr_db=float(ratio[2]),psnr_y_db=float(ratio[1]),
                ssim_mean=round(statistics.mean(values),7),ssim_min=min(values),luma_ssim_min=min(Y),
                min_edit_frame=offset+weakest+1,frame_ssim=values)
    stat.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n',encoding='utf8')
    print('Measured',name,'PSNR',result['psnr_db'],'SSIM',result['ssim_mean'],'min',result['ssim_min'],'at edit frame',result['min_edit_frame'],flush=True)
def summarize():
    rows=[]
    target=args.movie.resolve();sig=digest(target)
    for take in enc['timeline']:
        ident=take['id']
        row=json.loads((args.stats/(ident+'.json')).read_bytes())
        if (row['input_sha256']!=sig or row['frames']!=take['n'] or row['id']!=ident or
            len(row['frame_ssim'])!=take['n'] or
            not all(math.isfinite(v) and -1<=v<=1 for v in row['frame_ssim'])):
            raise ValueError('Incomplete or stale metrics: '+ident)
        rows.append(row)
    def totals(items):
        # Convert dB back to MSE ratio before merging shots.
        samples=[v for row in items for v in row['frame_ssim']]
        n=len(samples)
        inv=sum(row['frames']*10**(-row['psnr_db']/10.) for row in items)/n
        low=min(items,key=lambda r:r['ssim_min'])
        return dict(frames=n,psnr_db=round(-10*math.log10(inv),5),
                    ssim_mean=round(statistics.mean(samples),7),ssim_min=min(samples),
                    min_shot=low['id'],min_edit_frame=low['min_edit_frame'])
    data=dict(movie=target.name,sha256=sig,whole=totals(rows),
              shots=[{k:v for k,v in row.items() if k not in ('input_sha256','size','frame_ssim','reference')} for row in rows])
    (args.stats/'Summary.json').write_text(json.dumps(data,allow_nan=False,indent=2)+'\n',encoding='utf8')
    title=['# 4K 交付文件的压缩检验','',f'文件 `{target.name}`  ·  SHA-256 `{sig}`','',
           '以原生 3840 × 2160 图像重新合成相同的调色和图形，转换为编码前的 BT.709 YUV 4∶2∶0 信号。逐帧同成片解码结果比较。两项数值越高，说明视频压缩引入的变化越小。这项检验只衡量编码损失，不评价造型准确性或镜头设计。','',
           '| 范围 | 帧数 | 平均 PSNR | 平均 SSIM | 最低 SSIM | 对应剪辑帧 |',
           '| --- | ---: | ---: | ---: | ---: | ---: |']
    def statline(t,r):
        title.append(f"| {t} | {r['frames']:,} | {r['psnr_db']:.2f} dB | {r['ssim_mean']:.6f} | {r['ssim_min']:.6f} | {r['min_edit_frame']:,} |")
    statline('**全片**',data['whole'])
    title += ['','剪辑帧以 1 起算。可在镜头表中定位。下表各镜头均链接到对应的逐帧数值。','',
              '| 镜头 | 帧数 | 平均 PSNR | 平均 SSIM | 最低 SSIM | 对应剪辑帧 |',
              '| --- | ---: | ---: | ---: | ---: | ---: |']
    for i,(t,r) in enumerate(zip(enc['timeline'],rows),1):
        statline(f"{i:02d}　[{t['title']}]({t['id']}.json)",r)
    title+=['','汇总 PSNR 时先对各镜头的均方误差按帧数加权，再换算为分贝。SSIM 取每帧的综合通道值并按帧数平均。','']
    (args.stats/'Report.md').write_text('\n'.join(title),encoding='utf8')
    print('Summary',data['whole'],flush=True)
if __name__=='__main__':
    wanted=None if args.shots.lower()=='all' else set(args.shots.split(','))
    if wanted and not wanted.issubset(enc['takes']):raise ValueError('Unknown take')
    for t in enc['timeline']:
        if wanted is None or t['id'] in wanted:verify(t)
    if wanted is None and args.movie:summarize()

