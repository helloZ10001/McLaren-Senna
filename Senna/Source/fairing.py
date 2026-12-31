"""Polyharmonic interpolation for fairing painted compound surfaces.
A panel is projected into an oblique chart. The degree-three radial basis fit
retains the design rails while removing little islands in the specular highlight.
"""
def fairer(ctrl,axis=(0,1,1),reg=.2):
    n=np.array(norm(axis))
    a=np.array(norm(X.cross(V(n))))
    proj=np.stack([np.cross(n,a),a],axis=1)
    # Drop duplicate sample sites. Units below are in decimetres.
    p=np.array(ctrl,dtype=float)/100.
    uv=p@proj
    idx=np.unique(np.round(uv,3),axis=0,return_index=True)[1]
    p=p[idx];uv=uv[idx];z=p@n
    def kernel(q):
        a=q[:,None,:]-uv[None,:,:]
        return np.power(np.sum(a*a,axis=2),1.5)
    G=kernel(uv)
    np.fill_diagonal(G,(reg/10.)**3)
    B=np.c_[np.ones(len(uv)),uv]
    coeff=np.linalg.solve(np.block([[G,B],[B.T,np.zeros((3,3))]]),np.r_[z,0.,0.,0.])
    def apply(rows,blend=None,limit=1000):
        src=np.array(rows,dtype=float);p=src.reshape((-1,3))/100.
        q=p@proj
        H=np.concatenate([kernel(q[i:i+700])@coeff[:-3] for i in range(0,len(q),700)])
        delta=(H+coeff[-3]+q@coeff[-2:]-p@n)*100.
        if blend:
            delta*=np.array([blend(i,j,a) for i,r in enumerate(rows) for j,a in enumerate(r)])
        xyz=src+np.clip(delta,-limit,limit).reshape(src.shape[:-1]+(1,))*n
        return [list(map(V,r)) for r in xyz]
    return apply

def stitch(name,mat,pieces,normal,thick,bevel=0):
    batch=Batch()
    for k,p in enumerate(pieces):
        rows,rev=p
        batch.grid(rows,flip=rev)
    ob=batch.done(name,mat,face=normal,solid=thick,bevel=bevel)
    weld(ob,.035)
    return ob


def wheel_return(wing,lip=20,rad=4.6,across=False):
    """Roll the edge of a wing into its liner on the same mesh. The first
    and last stations are shared by the boundaries of the neighbouring panel.
    """
    roll=[]
    line=[V(r[-1]) for r in wing]
    for i,row in enumerate(wing):
        p=V(row[-1]);d=V(row[-2])-p
        s=min(rad,d.length*.58)
        if across:
            # The two charts use different directions. Always roll normal to
            # the shared contour in the side elevation across their junction.
            t=line[min(i+1,len(wing)-1)]-line[max(i-1,0)]
            d=norm(V((-t.z,0,t.x)))-Y*.04
            s=min(rad,1.9+(p.z-148)*.025) 
        # Lead into the outermost corner with a very small, finite sweep.
        if i==0 or i==len(wing)-1:s=min(s,.72)
        a=p+d.normalized()*s
        c=p-Y*s
        row[-1]=a
        rounded=[bez([a,p,c],u) for u in lin(detail(5,3))]
        roll.append(rounded+[p-Y*lip+Z*1.47])
    return roll

