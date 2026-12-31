"""Frame every moving V8 group from the bounding boxes in the supplied bill
of materials. Run after any changes in Data/groups.json or Data/Parts.csv."""
import math,json,csv
import numpy as np
from pathlib import Path
from math import sin,cos,pi,radians
base=Path(__file__).resolve().parent/'Data'
def step(x,a=0,b=1):
    x=min(1.,max(0.,(x-a)/(b-a)))
    return x*x*(3.-2.*x)
# The two shots use one continuous motion law across the edit.
def parameters(i):
    t=i/359
    if i<=171:
        e=i/171
        # Linear spread during the sequence, because each assembly uses its own easing.
        amount = min(1.,max(0., (i-9)/145))
    else:
        amount = 1.-min(1.,max(0., (i-185)/159))
    # The second bank is revealed from the other side during reassembly.
    h=22.-10*step(t,0,.374)+18*step(t,.445,.794)-13*step(t,.791,1.)
    a=62.-157*(.72*t+.28*step(t)) - 27.*step(t,.473,.86) + 11.*sin(t*pi)
    lens=56.+4.*sin(pi*t)**2
    return amount,a,h,lens
def fit():
    data=json.loads((base/'groups.json').read_text(encoding='utf8'))
    with (base/'Parts.csv').open(encoding='utf-8-sig',newline='') as stream:
        parts={x[1]:list(map(float,x[6:])) for x in list(csv.reader(stream))[1:]}
    limits=np.array([[spec['begin'],spec['end']] for spec in data.values()])*.01
    delta=np.array([spec['offset'] for spec in data.values()],dtype='float64')
    signs=np.array([(a,b,c) for a in (-1,1) for b in (-1,1) for c in (-1,1)])*.5
    groups=[];centres=[]
    for index,spec in enumerate(data.values()):
        v=np.array([parts[n] for n in spec['objects']])
        groups.extend([index]*(8*len(v)))
        centres.append((v[:,None,:3]-[3241.,0.,349.]+v[:,None,3:]*signs).reshape(-1,3))
    groups=np.array(groups)
    source=np.vstack(centres)
    records=[];axes=[];frustum=[]
    for i in range(360):
        amount,az,el,lens=parameters(i)
        q=np.clip((amount-limits[:,0])/(limits[:,1]-limits[:,0]),0.,1.)
        offset=delta*(q*q*(3.-2.*q))[:,None]
        cloud=source+offset[groups]
        h,a=radians(el),radians(az)
        front=np.array([cos(h)*cos(a),cos(h)*sin(a),-sin(h)])
        right=np.array([sin(a),-cos(a),0.])
        up=np.cross(right,front)
        axes.append(np.stack([right,up,-front]))
        camera=cloud@axes[-1].T
        scale=lens/np.array([36*.438,20.25*.426])
        upper=np.max(camera[:,[2]]+camera[:,:2]*scale,axis=0)
        lower=np.max(camera[:,[2]]-camera[:,:2]*scale,axis=0)
        dist=np.max(.5*(upper+lower))
        centre=(upper-lower)*.5/scale
        frustum.append((camera,scale))
        records.append([*centre,dist])
    p=np.array(records)
    k=np.arange(-28,29)
    soft=np.exp(-.5*(k/9.)**2)
    filt=soft/soft.sum()
    def filtered(a):
        return np.convolve(np.pad(a,28,mode='edge'),filt,mode='valid')
    path=np.stack([filtered(x) for x in p.T],axis=1)
    # Ensure the filtered fit never crops an extremity, even at peak travel.
    minimum=np.array([np.max(c[:,[2]]+np.abs(c[:,:2]-pt[:2])*s)
                      for pt,(c,s) in zip(path,frustum)])
    y=np.maximum(minimum,path[:,2])
    q=np.max(np.stack([np.roll(y,k)-2.4*k*k for k in range(-8,9)]),axis=0)
    q[:8]=y[:8];q[-8:]=y[-8:]
    path[:,2]=filtered(q)
    path[:,2]+=max(14.,float((minimum-path[:,2]).max()))
    out=[];sizes=[]
    for index,(params,mat,(c,s)) in enumerate(zip(path,axes,frustum)):
        target=mat[:2].T@params[:2]
        eye=mat.T@params
        amount,az,el,lens=parameters(index)
        uv=(c[:,:2]-params[:2])/(params[-1]-c[:,[2]])*lens/np.array([36.,20.25])+.5
        assert uv.max()<=.956 and uv.min()>=.044
        sizes.append(uv.max(axis=0)-uv.min(axis=0))
        out.append(dict(eye=(eye+[3241.,0.,349.]).round(5).tolist(),
                     at=(target+[3241.,0.,349.]).round(5).tolist(),
                     lens=round(lens,6),spread=round(amount,8),azimuth=round(az,5)))
    (base/'camera_v8.json').write_text(json.dumps(out,separators=(',',':')),encoding='utf8')
    print(len(source)//8,'parts    occupancy range',np.min(sizes,0),np.max(sizes,0))
    for i in [0,60,90,135,171,202,237,282,336,359]:
        print(i,round(out[i]['azimuth'],1),sizes[i].round(3),params.round(2) if i==359 else '')
if __name__=='__main__':fit()
