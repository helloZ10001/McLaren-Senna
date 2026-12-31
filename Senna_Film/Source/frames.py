"""Check UHD sequence integrity, provenance and tracked geometry before encoding.
python frames.py --work ... [--original ...] [--shots Link,Foil]
Only relative IDs, aggregate counters and SHA-256 values enter the receipt.
"""
import json,math,zlib,hashlib,sys,struct,argparse
from pathlib import Path
src=Path(__file__).resolve().parent
home=src.parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
timeline=read(src/'timeline.json')
ap=argparse.ArgumentParser()
ap.add_argument('--shots',default='ALL')
ap.add_argument('--work',type=Path,required=True)
ap.add_argument('--original',type=Path)
ap.add_argument('--receipts',type=Path)
args=ap.parse_args()
work=args.work.resolve()
out=args.receipts or home/'Quality/Sequences'
out.mkdir(exist_ok=True,parents=True)
def need(ok,*detail):
    if not ok:raise ValueError(str(detail))
def png(p):
    raw=p.read_bytes()
    need(raw[:8]==b'\x89PNG\r\n\x1a\n' and raw[12:16]==b'IHDR','signature',p)
    width,height,depth,color=struct.unpack('>IIBB',raw[16:26])
    need((width,height,depth)==(3840,2160,8) and color in (2,6),'unexpected format',p,width,height,depth,color)
    k=8;d=memoryview(raw);end=False;im=False
    while k<len(raw):
        n=int.from_bytes(raw[k:k+4],'big');t=raw[k+4:k+8]
        need(k+12+n<=len(raw) and not end,'bad length',p)
        need(zlib.crc32(d[k+4:k+8+n])==int.from_bytes(raw[k+8+n:k+12+n],'big'),'CRC',p,k)
        if t==b'IDAT':im=True
        if t==b'IEND':end=True
        k+=12+n
    need(im and end,p)
    return hashlib.sha256(d).hexdigest(),len(raw)
def camera(test,ref,name,i,stats):
    def vector(a,b,key,tol,rad=False):
        err=max(abs(math.remainder(x-y,2*math.pi) if rad else x-y) for x,y in zip(a,b,strict=True))
        need(err<tol,name,i,key,err)
        stats[key]=max(err,stats.get(key,0.))
    vector(test['eye'],ref['eye'],'eye_m',1.5e-5)
    vector(test['target'],ref['target'],'camera_radians',2.5e-5,True)
    vector([test['lens']],[ref['lens']],'focal_mm',.0001)
    vector([test['focus']],[ref['focus']],'focus_m',.00005)
    need(test['markers'].keys()==ref['markers'].keys(),'anchor IDs',i)
    for tag,vec in test['markers'].items():
        vector(vec,ref['markers'][tag],'projected_anchors',.00005)
def check_edges(file,shot,index):
    # Native little-endian x0,y0,x1,y1 pixel segments. The plane starts
    # outside the side mirror in Section and crosses the cylinder in Window.
    import numpy as np
    data=file.read_bytes()
    need(len(data)%16==0,'truncated section data',file)
    pts=np.frombuffer(data,'<f4').reshape(-1,2,2)
    need(len(pts)>0 or (shot=='Section' and index<12),'empty section',file)
    need(np.isfinite(pts).all(),'invalid position',file)
    if len(pts):
        need((pts.max(axis=1)>=-5.001).all() and
             (pts.min(axis=1)<=[3845.001,2165.001]).all(),'offscreen section',file)
    return len(pts),hashlib.sha256(data).hexdigest()
def check(s):
    name=s['id'];n=s['n']
    source=args.original is not None and 'from' in s
    origin=('original_render' if source else 'cinema_render')
    track=read(home/'Project/Scenes'/(name+'.json'))
    info=dict(shot=name,origin=origin,frames=n,width=3840,height=2160,bit_depth=8,png_crcs=True,bytes=0)
    sha=[];duplicates=[];stats={};counts=[];contours=[]
    for i in range(n):
        if source:p=args.original/f"{s['from']+i:05}.png"
        else:
            p=work/'master'/f'{name}_{i:04}.png'
            camera(read(p.with_suffix('.json')),track[str(i)],name,i,stats)
            if name in ['Window','Section']:
                edge=p.with_suffix('.edges')
                need(edge.exists(),edge)
                segments,edge_hash=check_edges(edge,name,i)
                counts.append(segments);contours.append(edge_hash)
        digest,size=png(p)
        if sha and sha[-1]==digest:duplicates.append(i)
        sha.append(digest);info['bytes']+=size
    if counts:
        info['plane_intersections']=dict(segments=sum(counts),per_frame=counts,sha256=contours)
        print(name,'visible intersection segments',sum(counts),'empty frames',[i for i,x in enumerate(counts) if not x])
    info['camera_abs_max_error']=stats
    info['identical_to_previous_zero_based']=duplicates
    info['sha256']=sha
    (out/(name+'.json')).write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')
    print(name,n,'UHD / CRC ok. Repeats',len(duplicates),'bytes',info['bytes'],'camera',stats,flush=True)
if __name__=='__main__':
    wanted=set(s['id'] for s in timeline) if args.shots=='ALL' else set(args.shots.split(','))
    for t in timeline:
        if t['id'] in wanted:
            check(t);wanted.remove(t['id'])
    need(not wanted,'unknown shots',wanted)
