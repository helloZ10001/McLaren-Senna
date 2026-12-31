"""Check the actual UHD alpha overlays against the projected mesh sections.

For every frame, sample the alpha matte at the visible midpoints of all
non-degenerate segments at least one pixel long. This detects errors in
time, projection, scaling, and the transport of straight-alpha graphics.
"""
import argparse,hashlib,json,os
from pathlib import Path
import subprocess as sp
import numpy as np
src=Path(__file__).resolve().parent
home=src.parent
width,height=3840,2160
spec={s['id']:s['n'] for s in json.loads((src/'timeline.json').read_bytes())}
def need(ok,*args):
    if not ok:raise ValueError(args)
def verify(name,ffmpeg):
    length=spec[name]
    movie=home/'Project/Graphics'/(name+'.mov')
    cmd=[ffmpeg,'-nostdin','-loglevel','error','-xerror','-threads','1','-filter_threads','1',
         '-i',movie,'-map','0:v:0','-an','-vf','alphaextract','-pix_fmt','gray',
         '-fps_mode','passthrough','-threads','1','-f','rawvideo','pipe:1']
    result=dict(width=width,height=height,shot=name,frames=length,alpha_threshold=64,
                minimum_length_px=1,segments=0,checked_midpoints=0,covered_midpoints=0,
                empty_intersections=[],min_fraction=None)
    with movie.open('rb') as fd:result['overlay_sha256']=hashlib.file_digest(fd,'sha256').hexdigest()
    fingerprint=hashlib.sha256()
    ratios=[]
    with sp.Popen(cmd,stdout=sp.PIPE) as task:
        for i in range(length):
            pixels=task.stdout.read(width*height)
            need(len(pixels)==width*height,'matte length',name,i)
            alpha=np.frombuffer(pixels,np.uint8).reshape(height,width)
            edge=src/'Data/Contours'/f'{name}_{i:04d}.edges'
            raw=edge.read_bytes()
            fingerprint.update(hashlib.sha256(raw).digest())
            lines=np.frombuffer(raw,'<f4').reshape(-1,2,2)
            result['segments']+=len(lines)
            if not len(lines):
                need(name=='Section' and i<12,'no intersection data',name,i)
                result['empty_intersections'].append(i)
                continue
            need(np.isfinite(lines).all(),'bad points',name,i)
            mid=(lines[:,0]+lines[:,1])*.5
            span=lines[:,0]-lines[:,1]
            x,y=np.floor(mid).astype(int).T
            use=(x>=0)&(x<width)&(y>=0)&(y<height)&((span**2).sum(axis=1)>=1.)
            hits=alpha[y[use],x[use]]
            total=len(hits)
            if not total:continue
            passed=int((hits>=result['alpha_threshold']).sum())
            result['checked_midpoints']+=total
            result['covered_midpoints']+=passed
            ratios.append(passed/total)
            need(passed>=.995*total,'misregistered matte',name,i,passed,total)
        need(not task.stdout.read(1),'excess frames',name)
        need(task.wait()==0,'decoder exit',name)
    need(len(ratios)>=length-12,'missing coverage',name)
    result['min_fraction']=round(min(ratios),8)
    result['segment_hashes_sha256']=fingerprint.hexdigest()
    result['frames_with_samples']=len(ratios)
    outfile=home/'Quality'/f'Contours_{name}.json'
    outfile.parent.mkdir(parents=True,exist_ok=True)
    outfile.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(name,length,'frames, midpoint samples',result['checked_midpoints'],
          'covered',result['covered_midpoints'],'minimum frame ratio',result['min_fraction'],flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
    ap.add_argument('--shot',choices=['Section','Window'])
    args=ap.parse_args()
    for k in ([args.shot] if args.shot else ['Section','Window']):verify(k,args.ffmpeg)

