"""Quantify continuity at three through-moves in the native 30 fps cut.
Use --raw --original <plates> --work <path> for the ungraded sequences,
or supply the master (default) to check the finished picture including titles.
"""
from pathlib import Path
import os,sys,subprocess,json,math,argparse
import numpy as np
src=Path(__file__).resolve().parent
home=src.parent
P=argparse.ArgumentParser(description=__doc__)
P.add_argument('--work',type=Path,default=home.parent/'Senna_Work')
P.add_argument('--movie',type=Path,default=home/'Senna_4K.mp4')
P.add_argument('--original',type=Path)
P.add_argument('--raw',action='store_true')
P.add_argument('--ready',action='store_true')
P.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
P.add_argument('--take',choices=['Orbit','Profile','Return','all'],default='all')
P.add_argument('--report',type=Path)
args=P.parse_args()
read=lambda p:json.loads(p.read_text(encoding='utf8'))
cut={k['id']:k for k in read(src/'timeline.json')}
pairs=[('Approach','Orbit'),('Orbit','Profile'),('Spread','Return')]
n=5;w,h=960,540
def convert(inputs,count):
    cmd=[args.ffmpeg,'-v','error','-xerror','-nostdin','-threads','2','-filter_threads','2',*inputs,
         '-map','0:v','-an','-sn','-vf','scale=960:540:flags=area,format=rgb24','-frames:v',str(count),
         '-threads','1','-f','rawvideo','pipe:1']
    b=subprocess.check_output(cmd)
    if len(b)!=count*w*h*3:raise IOError('Check frame count.')
    return np.frombuffer(b,np.uint8).reshape(count,h,w,3).astype(np.float32)
def raw(t,first):
    old=args.original and 'from' in t
    root=args.original if old else args.work/'master'
    i=t['from']+first if old else first
    pat='%05d.png' if old else t['id']+'_%04d.png'
    for f in range(i,i+n):
        p=root/(pat%f)
        if not p.exists():
            if args.ready:return None
            raise FileNotFoundError(p)
    return convert(['-start_number',str(i),'-framerate','30','-i',root/pat],n)
def measure(a,b):
    left,right=cut[a],cut[b]
    at=right['start']
    assert left['start']+left['n']==at
    if args.raw:
        x=raw(left,left['n']-n);y=raw(right,0)
        if x is None or y is None:return None
        rgb=np.concatenate([x,y])
    else:
        rgb=convert(['-ss','%.9f'%((at-n)/30),'-i',args.movie],n*2)
    means=np.mean(rgb,axis=(1,2,3),dtype='float64')
    steps=np.mean(np.abs(np.diff(rgb,axis=0)),axis=(1,2,3))
    angles=[];cameras=[]
    for k,start in [(a,left['n']-n),(b,0)]:
        s=read(home/'Project/Scenes'/(k+'.json'))
        for f in range(start,start+n):
            eye=s[str(f)]['eye'];cameras.append(eye)
            angles.append(math.atan2(eye[1],eye[0]))
    speeds=np.linalg.norm(np.diff(np.array(cameras),axis=0),axis=1)*1000
    delta=np.rad2deg(np.diff(np.unwrap(angles)))
    def rounded(v):return [round(float(q),5) for q in v]
    ratio=steps[n-1]/max(.005,float(np.median(np.delete(steps,n-1))))
    return dict(pair=[a,b],frame_zero_based=at,mean_rgb=rounded(means),difference_mean_absolute=rounded(steps),
                join_difference=round(float(steps[n-1]),5),local_ratio=round(float(ratio),4),
                camera_travel_mm=rounded(speeds),azimuth_change_deg=rounded(delta),
                review=bool(ratio<.23 or ratio>3 or steps[n-1]<.01))
report=[]
for a,b in pairs:
    if args.take not in (b,'all'):continue
    r=measure(a,b)
    if not r:continue
    print(a,'>',b,'MAD',r['join_difference'],'ratio',r['local_ratio'],'review',r['review'],flush=True)
    report.append(r)
if args.report:
    args.report.write_text(json.dumps(dict(raw=args.raw,scale=[w,h],join_step_index=n-1,results=report),indent=2)+'\n',encoding='utf8')
