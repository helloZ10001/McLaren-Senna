"""Check the V8 spread and reassembly in Blender camera coordinates.
The source mesh data gives each object an axis-aligned bounding box at rest.
Test all eight corners with the animated group offsets, using the actual
position, Euler angles and focal length in each recorded take.
"""
from pathlib import Path
from itertools import product
from math import sin,cos
import csv,json,argparse
import numpy as np
src=Path(__file__).resolve().parent
data=src/'Data'
root=src.parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def need(value,*info):
    if not value:raise ValueError(str(info))
def axes(angles):
    a,b,c=angles
    rx=[[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]]
    ry=[[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]]
    rz=[[cos(c),-sin(c),0],[sin(c),cos(c),0],[0,0,1]]
    return np.asarray(rz)@ry@rx
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report',type=Path,default=root/'Quality/Framing.json')
    q=p.parse_args()
    groups=read(data/'groups.json')
    path=read(data/'camera_v8.json')
    with (data/'Parts.csv').open(encoding='utf-8-sig',newline='') as f:
        parts={a[1]:list(map(float,a[6:])) for a in list(csv.reader(f))[1:]}
    names=[n for g in groups.values() for n in g['objects']]
    need(len(names)==len(set(names))==3499 and len(groups)==53,'group assignment')
    dims=np.array([parts[n] for n in names])
    need(np.all(dims[:,3:]>=0.) and np.isfinite(dims).all(),'part dimensions')
    corners=np.array(list(product([-.5,.5],repeat=3)))
    initial=dims[:,None,:3]-[3241.,0.,349.]+dims[:,None,3:]*corners
    gindex=[j for j,s in enumerate(groups.values()) for obj in s['objects']]
    offset=np.array([g['offset'] for g in groups.values()])
    limits=np.array([[g['begin'],g['end']] for g in groups.values()])/100.
    history=np.array([r['spread'] for r in path])
    need(history[0]==history[-1]==0 and np.max(history)==1 and len(history)==360,'spread endpoints')
    need((np.diff(history[:172])>=0).all() and (np.diff(history[171:])<=0).all(),'direction')
    global_frame=0;progress=[];margins=[]
    for name,n in [('Spread',172),('Return',188)]:
        tracks=read(root/'Project/Scenes'/(name+'.json'))
        for frame in range(n):
            r=tracks[str(frame)]
            t=np.clip((history[global_frame]-limits[:,0])/(limits[:,1]-limits[:,0]),0.,1.)
            w=t*t*(3-2*t)
            progress.append(w)
            points=initial+(offset*w[:,None])[gindex,None,:]
            relative=points.reshape(-1,3)-1000*np.array(r['eye'])
            cam=relative@axes(r['target'])
            need(cam[:,2].max()<-.1,name,frame,'point behind camera')
            coords=.5-cam[:,:2]/cam[:,[2]]*r['lens']/[36.,20.25]
            x0,y0=coords.min(axis=0);x1,y1=coords.max(axis=0)
            margins.append([x0,1-x1,1-y1,y0])
            global_frame+=1
    progress=np.array(progress);margins=np.array(margins)
    need(np.all(progress[0]==0.) and np.all(progress[-1]==0.) and np.all(progress.max(0)==1.),'group endpoints')
    need(margins.min()>.04,'camera framing',margins.min())
    pixels=margins*[3840,3840,2160,2160]
    order=['left','right','top','bottom']
    report=dict(group_count=len(groups),objects=len(names),frames=global_frame,
        bounds_type='eight corners of each original object AABB, transformed by group and camera',
        corners_projected=len(names)*8*global_frame,
        min_border_fraction=dict(zip(order,margins.min(0).round(7).tolist())),
        min_border_pixels=dict(zip(order,pixels.min(0).round(2).tolist())),
        tightest_frame_one_based=dict(zip(order,(margins.argmin(0)+1).tolist())),
        first_and_last_fully_assembled=True,group_positions_checked=len(groups)*global_frame)
    q.report.parent.mkdir(exist_ok=True,parents=True)
    q.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(json.dumps(report))
if __name__=='__main__':main()
