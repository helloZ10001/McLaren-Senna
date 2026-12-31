"""Geometry library. Curves are inspectable stations in mm. Patches use a quad lattice."""
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
CENTER=V((2371.5,0,0))
FX,RX=1214.,3884.
FZ,RZ=319.,340.
def world(p): return (V(p)-CENTER)*.001
def mix(a,b,t): return a+(b-a)*t
def lerp(a,b,t): return V(a).lerp(V(b),t)
def clamp(t,lo=0,hi=1): return max(lo,min(t,hi))
def fade(t):
    t=clamp(t)
    return t*t*(3-2*t)
def ramp(x,l,r): return fade((x-l)/(r-l))
def lin(n,a=0,b=1): return [a+(b-a)*i/n for i in range(n+1)]
def ang(n,a=0,b=tau):return lin(n,a,b)[:-1]
def spow(v,p):return copysign(abs(v)**p,v)
def norm(a): return V(a).normalized()
def comb(*parts):
    x=[]
    for seg in parts: x.extend(seg[1:] if x else seg)
    return x
def reflect(p): return V((p[0],-p[1],p[2]))
def both(half): return [reflect(p) for p in half[:0:-1]]+list(half)
def bez(p,t):
    p=list(map(V,p))
    for _ in range(len(p)-1):p=[a.lerp(b,t) for a,b in zip(p,p[1:])]
    return p[0]
def curve(pts,t,closed=False,tension=0.0):
    """Cubic Hermite through control points, with centripetal tangents."""
    N=len(pts)
    h= (t%1)*N if closed else clamp(t)*(N-1)
    i=min(N-1 if closed else N-2,int(h))
    t=h-i
    b,c=V(pts[i]),V(pts[(i+1)%N])
    a=V(pts[(i-1)%N]) if closed or i else b*2-c
    d=V(pts[(i+2)%N]) if closed or i<N-2 else c*2-b
    l1,l2,l3=[max(.0001,sqrt(v.length)) for v in (b-a,c-b,d-c)]
    k=(1-tension)*l2
    u=((b-a)/l1*l2+(c-b)/l2*l1)*(k/(l1+l2))
    v=((c-b)/l2*l3+(d-c)/l3*l2)*(k/(l2+l3))
    return b.lerp(c,t*t*(3-2*t))+u*t*(1-t)**2-v*(1-t)*t*t
def path(pts,n=5,closed=False,tension=0):
    steps=(len(pts) if closed else len(pts)-1)*n
    return [curve(pts,i/steps,closed,tension) for i in range(steps+int(not closed))]
def rail(pts,n=5,tension=0):
    return path(pts,n,False,tension)
def rounded(poly,r=5,n=5):
    """Chamfered control polygon with parabolic corners, variable radius."""
    pts=list(map(V,poly)); out=[]
    for i,b in enumerate(pts):
        a,c=pts[i-1],pts[(i+1)%len(pts)]
        d=r[i] if isinstance(r,(tuple,list)) else r
        d=min(d,.48*(a-b).length,.48*(c-b).length)
        if d<.001:out.append(b);continue
        left,right=b+norm(a-b)*d,b+norm(c-b)*d
        out.extend(bez([left,b,right],t) for t in lin(n))
    return out
def pchip(stations):
    """Shape-preserving cubic in an independent coordinate. Returns scalar or tuple."""
    xs=[p[0] for p in stations];ys=[p[1:] for p in stations]
    N=len(xs);m=len(ys[0])
    h=[b-a for a,b in zip(xs,xs[1:])]
    assert min(h)>0,stations
    d=[[ (ys[i+1][j]-ys[i][j])/h[i] for j in range(m)] for i in range(N-1)]
    g=[list(d[0])]
    for i in range(1,N-1):
        w1=2*h[i]+h[i-1];w2=h[i]+2*h[i-1]
        g.append([(w1+w2)/(w1/a+w2/b) if a*b>0 else 0 for a,b in zip(d[i-1],d[i])])
    g.append(list(d[-1]))
    if N>2:
        for i,j in [(0,1),(-1,-2)]:
            for k in range(m):
                a=d[i][k]; v=a+(a-d[j][k])*h[i]/(h[i]+h[j])
                g[i][k]=clamp(v,min(0,3*a),max(0,3*a))
    from bisect import bisect_right
    def f(x):
        i=clamp(bisect_right(xs,x)-1,0,N-2)
        t=clamp((x-xs[i])/h[i]);s=t*t*(3-2*t);a=t*(1-t)**2*h[i];b=(1-t)*t*t*h[i]
        p=tuple(mix(ys[i][k],ys[i+1][k],s)+a*g[i][k]-b*g[i+1][k] for k in range(m))
        return p[0] if m==1 else p
    return f

def section_curve(stations):
    # cubic path evaluated in relative arc length, useful for asymmetric boundary counts
    pts=list(map(V,stations))
    ds=[0]
    for p,q in zip(pts,pts[1:]): ds.append(ds[-1]+(q-p).length)
    from bisect import bisect_right
    def by_length(t):
        x=clamp(t)*ds[-1]; i=clamp(bisect_right(ds,x)-1,0,len(pts)-2)
        return curve(pts,(i+(x-ds[i])/max(.00001,ds[i+1]-ds[i]))/(len(pts)-1))
    return by_length

def loft(rows,steps=4,cross=4,closed=False,wrap=False,tension=0.0):
    q=[path(row,cross,wrap,tension) if cross>1 else list(map(V,row)) for row in rows]
    if steps==1:return q
    return [list(col) for col in zip(*(path(col,steps,closed,tension) for col in zip(*q)))]
def tween(a,b,num,bow=None):
    return [[lerp(p,q,t)+(V(bow)*sin(t*pi) if bow else O) for p,q in zip(a,b)] for t in lin(num)]
def coons(bottom,top,left,right,nu,nv,bulge=None):
    c00,c10,c01,c11=bottom(0),bottom(1),top(0),top(1)
    def fn(u,v):
        p=lerp(bottom(u),top(u),v)+lerp(left(v),right(v),u)-lerp(lerp(c00,c10,u),lerp(c01,c11,u),v)
        return p+(bulge(u,v)*sin(pi*u)*sin(pi*v) if bulge else O)
    return [[fn(u,v) for v in lin(nv)] for u in lin(nu)]

COLLECTIONS={}; ROOTS={}; ORIGINS={}
SIDE=1; CURRENT=None; PARENT=None; MIRROR_LABEL=False
def coll(name,parent=None):
    if name not in COLLECTIONS:
        c=bpy.data.collections.new(name)
        (parent or scene.collection).children.link(c)
        COLLECTIONS[name]=c
    return COLLECTIONS[name]
GROUPS={'wheels':'02  |  Forged wheels · CCM-R','nose':'03  |  Nose · Aero blades','flanks':'04  |  Doors · Side ducts',
    'canopy':'05  |  Canopy · Glazing','rear':'06  |  Rear clamshell · Diffuser','wing':'07  |  Active wing',
    'cabin':'08  |  Cockpit · Monocage','mechanical':'09  |  V8 · Suspension · Floor','finishing':'10  |  Details'}
@contextmanager
def section(name=None,side=None,parent=None,sub=None):
    global SIDE,CURRENT,PARENT,MIRROR_LABEL
    old=SIDE,CURRENT,PARENT,MIRROR_LABEL
    if name: CURRENT=coll(GROUPS.get(name,name))
    if sub: CURRENT=coll(sub,CURRENT)
    if side!=None:SIDE=side;MIRROR_LABEL=True
    if parent!=None:PARENT=ROOTS[parent] if isinstance(parent,str) else parent
    try: yield
    finally:SIDE,CURRENT,PARENT,MIRROR_LABEL=old
def suffix(s):return '.L' if s<0 else '.R'
def signed(p):return V((p[0],p[1]*SIDE,p[2]))
def empty(name,origin,parent=None,size=45):
    ob=bpy.data.objects.new(name,None)
    CURRENT.objects.link(ob)
    ob.empty_display_type='PLAIN_AXES'
    ob.empty_display_size=size*.001
    ob.parent=ROOTS[parent] if parent else None
    ob.location=(V(origin)-ORIGINS[parent])*.001 if parent else world(origin)
    ob.show_in_front=False
    ORIGINS[name]=V(origin); ROOTS[name]=ob
    return ob

def place(ob,pivot):
    CURRENT.objects.link(ob)
    ob.parent=PARENT
    ob.location=(pivot-ORIGINS[PARENT.name])*.001 if PARENT else world(pivot)
    return ob
def finish_edges(ob,bevel=0,nbev=3,solid=0,subd=0,weighted=False,angle=.60,off=-1):
    if subd:
        m=ob.modifiers.new('Curvature','SUBSURF')
        m.levels=max(1,subd-1);m.render_levels=subd
        m.boundary_smooth='PRESERVE_CORNERS'
    if solid:
        m=ob.modifiers.new('Wall  ·  %.2f mm'%solid,'SOLIDIFY')
        m.thickness=.001*solid;m.offset=off
        m.use_even_offset=False
        m.use_quality_normals=True
    if bevel:
        m=ob.modifiers.new('Fillet  ·  %.2f mm'%bevel,'BEVEL')
        m.width=bevel*.001;m.segments=nbev if HD else 2 if bevel>1 else 1
        m.limit_method='ANGLE';m.angle_limit=angle
        m.use_clamp_overlap=True;m.harden_normals=True
        m.loop_slide=True
    if weighted:
        m=ob.modifiers.new('Face weighted highlights','WEIGHTED_NORMAL')
        m.keep_sharp=True;m.weight=50;m.thresh=.005
    return ob
def mesh(name,mat,vs,fs,smooth=True,flip=False,face=None,bevel=0,nbev=3,solid=0,subd=0,weighted=False,angle=.60,off=-1,uv=None,pivot=None,autosharp=None):
    """face is a preference for the positive normal of an open patch."""
    if not fs:return
    name+=suffix(SIDE) if MIRROR_LABEL else ''
    if face!=None:
        p=V((0,0,0))
        stride=max(1,len(fs)//75)
        for f in fs[::stride]:
            a,b,c=(V(vs[k]) for k in f[:3]);p+=(b-a).cross(c-a)
        flip=p.dot(V(face))<0
    if (SIDE==-1)!=flip:fs=[f[::-1] for f in fs]
    xyz=np.asarray(vs,dtype=np.float64)
    xyz[:,1]*=SIDE
    pos=(xyz.min(axis=0)+xyz.max(axis=0))*.5 if pivot==None else np.array(signed(pivot))
    geom=bpy.data.meshes.new(name)
    geom.from_pydata(((xyz-pos)*.001).tolist(),[],fs,shade_flat=not smooth)
    geom.update()
    if autosharp:geom.set_sharp_from_angle(angle=autosharp)
    if uv is not None:
        ids=np.empty(len(geom.loops),dtype=np.int32)
        geom.loops.foreach_get('vertex_index',ids)
        uvlay=geom.uv_layers.new(name='Surface')
        uvlay.data.foreach_set('uv',np.asarray(uv,dtype=np.float32)[ids].ravel())
    ob=bpy.data.objects.new(name,geom);place(ob,V(pos))
    if mat:geom.materials.append(mat)
    finish_edges(ob,bevel,nbev,solid,subd,weighted,angle,off)
    return ob

def griddata(rows,wrap=False,closed=False,caps=False):
    n,m=len(rows),len(rows[0])
    vs=[p for row in rows for p in row]
    fs=[]
    assert n*m==len(vs) and n>1 and m>1,(n,m,len(vs))
    for i in range(n-1+int(closed)):
        k,l=i*m,(i+1)%n*m
        fs.extend((k+j,l+j,l+(j+1)%m,k+(j+1)%m) for j in range(m-1+int(wrap)))
    if caps:
        if caps!='end':fs.append(tuple(range(m)))
        if caps!='start':fs.append(tuple(range(n*m-1,(n-1)*m-1,-1)))
    return vs,fs
def patch(name,mat,rows,wrap=False,closed=False,caps=False,**kw):
    vs,fs=griddata(rows,wrap,closed,caps)
    return mesh(name,mat,vs,fs,**kw)
def skin(name,mat,rows,steps=4,cross=4,wrap=False,closed=False,caps=False,tension=0,**kw):
    return patch(name,mat,loft(rows,steps,cross,closed,wrap,tension),wrap=wrap,closed=closed,caps=caps,**kw)

class Batch:
    def __init__(self):self.v=[];self.f=[]
    def add(self,vs,fs,flip=False):
        o=len(self.v)
        self.v.extend(vs);self.f.extend(tuple(o+k for k in (f[::-1] if flip else f)) for f in fs)
    def grid(self,rows,wrap=False,closed=False,caps=False,flip=False):
        self.add(*griddata(rows,wrap,closed,caps),flip=flip)
    def done(self,name,mat,**kw):return mesh(name,mat,self.v,self.f,**kw)
    def extend(self,other):self.add(other.v,other.f)
    def remap(self,fn):self.v=[fn(p) for p in self.v];return self

def basis(n,hint=None):
    n=norm(n)
    if hint is None or abs(n.dot(norm(hint)))>.999:hint=X if abs(n.x)<.88 else Y
    v=n.cross(V(hint)).normalized()
    return v.cross(n),v,n
def ellipse(c,u,v,n=48,p=1):
    return [V(c)+V(u)*spow(cos(t),p)+V(v)*spow(sin(t),p) for t in ang(n)]
def lathe_rows(pos,axis,profile,n=64,hint=None,phase=0):
    u,v,w=basis(axis,hint)
    return [[V(pos)+w*h+r*(u*cos(a)+v*sin(a)) for a in ang(n,phase,phase+tau)] for h,r in profile]
def lathe(name,mat,pos,axis,profile,n=64,caps=False,closed=True,hint=None,phase=0,**kw):
    return patch(name,mat,lathe_rows(pos,axis,profile,n,hint,phase),wrap=True,closed=closed,caps=caps,flip=True,**kw)
def cylinder(name,mat,a,b,r,n=36,bevel=0,rb=None,phase=0,**kw):
    d=V(b)-V(a)
    return lathe(name,mat,a,d,[(0,r),(d.length,rb if rb!=None else r)],n,True,False,phase=phase,
                 bevel=bevel,autosharp=.78,**kw)
def torus(name,mat,pos,axis,R,r,n=64,m=10,**kw):
    return lathe(name,mat,pos,axis,[(r*sin(a),R+r*cos(a)) for a in ang(m)],n,**kw)
def ring(name,mat,c,axis,r,R,h,n=64,bevel=0,**kw):
    return lathe(name,mat,c,axis,[(-h*.5,R),(h*.5,R),(h*.5,r),(-h*.5,r)],n,bevel=bevel,autosharp=.78,**kw)
def sphere(name,mat,c,sz,rot=None,n=32,m=14,p=1,**kw):
    rot=rot if rot!=None else M.Identity(3)
    if isinstance(sz,(int,float)):sz=(sz,sz,sz)
    rows=[ [V(c)+rot@V((sz[0]*spow(cos(t)*cos(a),p),sz[1]*spow(cos(t)*sin(a),p),sz[2]*spow(sin(t),p))) for a in ang(n)] for t in lin(m,-pi/2+.012,pi/2-.012)]
    return patch(name,mat,rows,wrap=True,caps=True,flip=True,**kw)
def extrusion(poly,d):
    poly=list(map(V,poly));d=V(d)
    a=sum(((p-poly[0]).cross(q-poly[0]) for p,q in zip(poly,poly[1:])),V((0,0,0)))
    if a.dot(d)>0:poly.reverse()
    return griddata([poly,[p+d for p in poly]],True,False,True)
def extrude(name,mat,poly,d,bevel=0,**kw):
    return mesh(name,mat,*extrusion(poly,d),bevel=bevel,weighted=bool(bevel),autosharp=.70,**kw)
def boxdata(c,sz,rot=None):
    a,b,d=[k*.5 for k in sz];c=V(c)
    if rot==None:rot=M.Identity(3)
    verts=[c+rot@V((i*a,j*b,k*d)) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    return verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(name,mat,c,sz,bevel=0,rot=None,**kw):
    return mesh(name,mat,*boxdata(c,sz,rot),bevel=bevel,weighted=bool(bevel),autosharp=.78,**kw)
def beam(name,mat,a,b,w,h,bevel=0,hint=None,**kw):
    u,v,d=basis(V(b)-V(a),hint)
    return box(name,mat,lerp(a,b,.5),(w,h,(V(b)-V(a)).length),bevel,M((u,v,d)).transposed(),**kw)
def hose_rows(pts,r,m=10,loop=False,hint=None):
    pts=list(map(V,pts)); rows=[];prev=hint
    for i,p in enumerate(pts):
        a,b=pts[i-1] if i or loop else p,pts[(i+1)%len(pts)] if i<len(pts)-1 or loop else p
        d=norm(b-p)+norm(p-a)
        u,v,n=basis(d,prev);prev=u
        radx=r[i] if isinstance(r,(list,tuple)) else r
        rows.append(ellipse(p,u*radx,v*radx,m))
    return rows
def pipe(name,mat,pts,r,m=10,loop=False,steps=1,hint=None,**kw):
    if steps>1:pts=path(pts,steps,loop)
    return patch(name,mat,hose_rows(pts,r,m,loop,hint),wrap=True,closed=loop,caps=not loop,flip=True,**kw)
def dot(name,mat,loc,axis,r,h=1.2,n=20,**kw):
    return cylinder(name,mat,V(loc)-V(axis)*h*.5,V(loc)+V(axis)*h*.5,r,n,**kw)
def rotation(axis,degrees):return M.Rotation(rad(degrees),3,axis)
def rowframe(u,v):return M((V(u),V(v),V(u).cross(V(v)))).transposed()
def textobj(name,mat,string,c,u,v,h,deep=.35,slant=0,spacing=1,width=None,weight=0):
    """Outlined characters. Blender's bundled Bfont is sufficient for the fine engraving."""
    font=bpy.data.curves.new(name,type='FONT')
    font.body=string;font.size=1
    font.align_x='CENTER';font.align_y='CENTER'
    font.resolution_u=5 if HD else 3
    font.shear=slant
    font.space_character=spacing
    font.offset=weight
    font.extrude=deep*.36/h
    ob=bpy.data.objects.new(name,font)
    place(ob,signed(c))
    ob.rotation_euler=rowframe(norm(signed(u)),norm(signed(v))).to_euler()
    ob.scale=(h/.71*.001*(width or 1),h/.71*.001,h/.71*.001)
    ob.data.materials.append(mat)
    return ob

def speedmark(name,mat,pt,u,v,width,depth=.5):
    # Raised, swept speedmark on the wheel hub and steering boss.
    a=[(-.505,-.055),(-.34,.041),(-.121,.126),(.123,.193),(.294,.219),(.438,.207),(.494,.155),(.472,.061),(.39,-.047),(.147,-.25)]
    b=[(.147,-.25),(.193,-.136),(.186,-.058),(.131,-.012),(.024,.013),(-.153,.012),(-.354,-.02),(-.505,-.055)]
    pts=[V(pt)+(V(u)*x+V(v)*y)*width for x,y in rail(a,4)[:-1]+rail(b,4)[:-1]]
    return extrude(name,mat,pts,V(u).cross(V(v))*depth,min(depth*.25,.18))
def cylinder_to(batch,p,n,r,h,count=16):
    batch.grid(lathe_rows(p,n,[(-h*.5,r),(h*.5,r)],count),True,False,True,True)
def addbolts(name,mat,pts,axis,r=4,h=2.5,m=6,washer=False):
    b=Batch();w=Batch()
    for p in pts:
        cylinder_to(b,p,axis,r,h,m)
        if washer:cylinder_to(w,V(p)-V(axis)*(h*.46),axis,r*1.25,h*.25,16)
    if washer:w.done(name+' | washer',darkmetal,autosharp=.75)
    return b.done(name,mat,autosharp=.70,bevel=min(.28,h*.1) if HD else 0)
def hexscreen(name,mat,fn,limits,pitch=18,wall=1.45,depth=2.5,accept=None,stretch=1):
    """Open honeycomb with a returned lip on every cell. fn(u,v,depth) maps to 3D."""
    a,b,c,d=limits;batch=Batch();r=pitch/sqrt(3)
    for i in range(int((d-c)/(r*1.5*stretch))+1):
        for j in range(int((b-a)/pitch)+1):
            u,v=a+(j+.5*(i%2))*pitch,c+i*r*1.5*stretch
            if (accept and not accept(u,v)) or u>b:continue
            # each hexagon has a front land, then returns into the airflow
            rr=[(r,0),(r-wall/sqrt(3),0),(r-wall/sqrt(3),depth)]
            if not HD:rr=rr[:2]
            rings=[[fn(u+cos(t)*s,v+sin(t)*s*stretch,z) for t in ang(6,pi/6,pi/6+tau)] for s,z in rr]
            batch.grid(rings,True)
    return batch.done(name,mat,smooth=False)

def glyphmesh(string,weight=.015,slant=.0,space=1,depth=.02):
    """Temporary font to triangles. Used for curved relief on the tyre."""
    ft=bpy.data.curves.new('relief',type='FONT')
    ft.body=string;ft.align_x='CENTER';ft.align_y='CENTER';ft.resolution_u=4
    ft.extrude=depth;ft.offset=weight;ft.shear=slant;ft.space_character=space
    obj=bpy.data.objects.new('relief',ft);CURRENT.objects.link(obj)
    dg=bpy.context.evaluated_depsgraph_get()
    geo=obj.evaluated_get(dg).to_mesh()
    vs=[tuple(v.co) for v in geo.vertices]
    fs=[tuple(f.vertices) for f in geo.polygons]
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.curves.remove(ft)
    return vs,fs
glyphmesh=functools.lru_cache(None)(glyphmesh)


def weld(ob,tol=.005):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=tol*.001)
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob

