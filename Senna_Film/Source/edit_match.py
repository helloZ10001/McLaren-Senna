"""Confirm that the saved Blender edit produces the same shots at matching times.

Read RGB PNG probes made by edit.py --review. Probe filenames use zero-based
indices. Compare with frames in the delivered film. Neighbour comparisons
help detect a one-frame offset, including across a cut. The edit uses 4:4:4
intermediates and independent alpha compositing, so small colour differences
versus the 4:2:0 export are expected. This is a timing/composition check.
"""
from pathlib import Path
import os,sys,argparse,json,subprocess as sp,hashlib,statistics
import numpy as np
src=Path(__file__).resolve().parent
home=src.parent
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--probes',type=Path,required=True)
ap.add_argument('--movie',type=Path,default=home/'Senna_4K.mp4')
ap.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
ap.add_argument('--conform',type=Path,help='Optional pre-mux clips, for an in-progress edit')
ap.add_argument('--out',type=Path,default=home/'Quality/EditPictures.json')
args=ap.parse_args()
shots=json.loads((src/'timeline.json').read_bytes())
length=sum(s['n'] for s in shots)
width=960;height=540
def rgb(path,at=None,count=1):
    opts=[]
    if at is not None:opts=['-ss',f'{max(0,at-.1)/30.:.9f}']
    space='in_range=tv:in_color_matrix=bt709:out_range=full:' if at is not None else 'in_range=full:out_range=full:'
    filt='scale=%d:%d:%sflags=area+accurate_rnd+full_chroma_int,format=rgb24'%(width,height,space)
    cmd=[args.ffmpeg,'-hide_banner','-v','error','-xerror','-nostdin','-filter_threads','2','-threads','2',*opts,
        '-i',path,'-map','0:v:0','-vf',filt,'-fps_mode','passthrough','-frames:v',str(count),'-threads','1','-f','rawvideo','-']
    raw=sp.check_output(cmd)
    return np.frombuffer(raw,dtype=np.uint8).reshape(count,height,width,3).astype('f')
def digest(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def compare(p):
    i=int(p.stem.rsplit('_',1)[1])
    sh=next(s for s in shots if s['start']<=i<s['start']+s['n'])
    k=sh['id'];local=i-sh['start']
    if args.conform:
        pos=local;n=sh['n'];video=args.conform/(k+'.mp4')
    else:pos=i;n=length;video=args.movie
    with p.open('rb') as png:
        png.seek(16)
        if png.read(8)!=bytes.fromhex('00000f0000000870'):raise ValueError('Requires UHD probes: '+p.name)
    first=max(0,pos-1);end=min(pos+2,n)
    a=rgb(p)[0];b=rgb(video,first,end-first)
    err=np.abs(b-a);mean=err.mean(axis=(1,2,3),dtype=np.float64)
    j=pos-first;mae=mean[j];delta=float(mae-min(mean))
    high=float(np.percentile(err[j],99.9))
    item=dict(id=k,edit_frame=i+1,local_frame=local+1,mean_abs_rgb=round(float(mae),5),
              p999_abs_rgb=round(high,3),offsets=list(range(-j,end-pos)),
              errors=[round(float(v),5) for v in mean],nearest=int(np.argmin(mean))-j,
              review=bool(mae>2.5 or high>24 or delta>.045))
    print(k,i+1,item['errors'],item['p999_abs_rgb'],'REVIEW' if item['review'] else 'OK',flush=True)
    return item
def main():
    data=[compare(p) for p in sorted(args.probes.glob('Edit_[0-9][0-9][0-9][0-9].png'))]
    if not data:raise ValueError('No probes')
    ids={r['id'] for r in data};times={r['edit_frame'] for r in data}
    cuts=sum(s['start'] in times and s['start']+1 in times for s in shots[1:])
    flags=[r['edit_frame'] for r in data if r['review']]
    report=dict(compared=len(data),shots=len(ids),both_sides_of_cut=cuts,frames_for_review=flags,
        explanation='Blender VSE RGB vs delivery, area downsample to 960 x 540, absolute error on 0-255 RGB. Frame numbers are one-based.',
        max_mean_abs_rgb=max(r['mean_abs_rgb'] for r in data),median_mean_abs_rgb=round(statistics.median(r['mean_abs_rgb'] for r in data),5),items=data)
    if not args.conform:
        report.update(movie_sha256=digest(args.movie),edit_sha256=digest(home/'Project/Senna_Edit.blend'))
    args.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print('Edit pictures:',len(data),'shots',len(ids),'both sides',cuts,'review',flags)
    if flags:raise SystemExit(2)
if __name__=='__main__':main()
