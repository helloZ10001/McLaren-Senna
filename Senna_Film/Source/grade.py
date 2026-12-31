"""Generate the 3D transforms used for the SDR Rec.709 display master.
These are finishing transforms on AgX / photographic rendered plates."""
import numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
N=41
def lookup(name, curve, shadow, mid, high, sat):
    b,g,r=np.mgrid[:N,:N,:N]/float(N-1)
    rgb=np.stack([r.ravel(),g.ravel(),b.ravel()],axis=1)
    y=rgb@np.array([.2126,.7152,.0722])
    level=np.interp(y,[0,.04,.085,.15,.275,.45,.63,.78,.92,1.],curve)
    shadows=np.maximum(0,1.-y*1.76)**2
    highs=np.clip((y-.47)*1.91,0.,1.)**1.63
    midtones=np.sin(np.pi*y)**2.
    chroma=rgb-y[:,None]
    # Use gentle highlight compression and protect the orange clear coat.
    orange=np.clip((rgb[:,0]-rgb[:,1]-.053)*1.71,0.,1.)*np.clip((rgb[:,1]-rgb[:,2]+.04)*3.,0.,1.)
    s=sat-(.035*orange)-highs*.037
    col=level[:,None]+chroma*s[:,None]+np.outer(shadows,shadow)+np.outer(midtones,mid)+np.outer(highs,high)
    col[:,1]+=orange*.0112
    col[:,0]+=orange*.002
    col=np.where(col>.938,.938+.064*(1.-np.exp(-np.maximum(0,col-.938)/.064)),col)
    out=here/'Data'/('P15_'+name+'.cube')
    np.savetxt(out,np.clip(col,0.,1.),fmt='%.6f',header='TITLE "P15 '+name+' / Rec.709"\nLUT_3D_SIZE '+str(N),comments='')
if __name__=='__main__':
    lookup('Atelier',[.005,.035,.078,.145,.279,.471,.652,.799,.919,.999],
           (-.001,.005,.013),(-.004,.003,.006),(.013,.008,.0),1.023)
    lookup('Macro',[.007,.043,.092,.164,.304,.493,.674,.805,.927,.998],
           (-.002,.003,.009),(.004,.008,.013),(.015,.008,-.005),1.016)
    lookup('Track',[.006,.037,.085,.153,.294,.489,.678,.833,.943,.999],
           (-.001,.007,.014),(.009,.008,-.002),(.018,.006,-.013),1.024)
    lookup('Cut',[.006,.037,.08,.151,.294,.483,.666,.823,.927,.999],
           (.000,.002,.008),(.001,.003,.008),(.012,.007,-.001),1.012)
