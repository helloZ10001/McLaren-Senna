"""Closed, continuous nine-spoke forging and its diamond-cut raised face."""
def spider(C,H,L,phase):
    faceY=H-5.
    half=pi/9
    # centre rail r, polished-edge r and tangential half-width, cast shoulder r
    # and tangential half-width. The first lip is tangent to its reflected side.
    plan=[(46.0,55.2,55.2*sin(half),61.2,61.2*sin(half)),
          (49.5,55.69,16.05,61.61,18.1),
          (54,57.9,13.55,63.35,16.47),
          (63,64.4,9.8,68.03,14.65),
          (76,76.3,7.45,79.5,12.98),
          (90,90.1,5.92,92.6,11.22),
          (104,104.04,5.24,105.8,10.3),
          (134,134.0,4.47,134.0,8.46),
          (168,168,4.21,168,7.4),
          (199,199,4.02,199,6.56),
          (L-22,L-22,4.27,L-22,6.67),
          (L-9,L-9,4.86,L-9,7.33),
          (L+3,L+3,6.21,L+3,9.33)]
    lift=pchip([(42,-8,28),(50,-7,33),(57,-5.7,36),(67,-4,39),(83,-2.0,37),
                (104,.88,33),(135,3.04,30),(168,3.74,28),(202,3.56,27),
                (L-20,2.8,31),(L-9,1.8,32),(L+5,-1.2,36)])
    stations=[pchip([(p[0],math.asin(p[2]/p[1]),math.asin(p[4]/p[3])) for p in plan]),pchip([(p[0],p[1],p[3]) for p in plan])]
    data=[]
    for r in path([(st[0],0) for st in plan],detail(4,2)):
        b,t=stations[0](r.x);rb,rt=stations[1](r.x)
        data.append((r.x,rb,b,rt,t))
    # Give the ends of the windows continuous curvature where their two halves meet.
    for ib in (1,3):
        r0,r1=data[0][ib],data[4][ib]
        for j in range(4):
            p=list(data[j]);p[ib]=mix(r0,r1,(j/4)**1.86);data[j]=tuple(p)
    shell=Batch();lands=Batch()
    m=detail(6,4)
    for i in range(9):
        a=phase+i*2*half
        for direction in (-1,1):
            def polar(r,t,y):return C+V((cos(a+t*direction)*r,faceY+y,sin(a+t*direction)*r))
            body=[];glint=[]
            for irow,(r,rb,b,rt,t) in enumerate(data):
                front=[];back=[]
                for q in lin(m):
                    f=mix(r,rb,q**1.75)
                    y=lift(f)[0]-.31*q**2
                    front.append(polar(f,b*q,y))
                    g=mix(r,rt,q**1.75)
                    yp,h=lift(g)
                    back.append(polar(g,t*q,yp-h+.93*q*q))
                p=front[-1];q=back[-1]
                shoulder=polar(rt,t,lift(rt)[0]-5.72)
                fl=polar(rb,b,lift(rb)[0]-.9)
                surface=polar(rt,t,lift(rt)[0]-8.2)
                wall=[lerp(p,fl,.68),lerp(fl,shoulder,.13),lerp(fl,shoulder,.83),
                        shoulder,surface,lerp(surface,q,.86),lerp(surface,q,.974)]
                body.append(front+wall+list(reversed(back)))
                glint.append([p+Y*.105 for p in front])
            def join(batch,grid):
                if direction<0:grid=[list(reversed(row)) for row in grid]
                batch.grid(grid)
            join(shell,body)
            # Cap the tip below the barrel. The root shares two walls with the
            # two adjacent compartments, leaving a real centre-lock bore.
            end=body[-1]
            shell.add(end,[tuple(range(len(end)))])
            fi,bi=body[0][:m+1],list(reversed(body[0][-m-1:]))
            ft=[polar(39,half*q,-10) for q in lin(m)]
            bt=[polar(39,half*q,-37) for q in lin(m)]
            shell.grid([fi,ft,bt,bi])
            join(lands,glint)
            lands.grid([glint[0],[p+Y*.1 for p in ft]],flip=(direction>0))
    ob=weld(shell.done('9 spoke  |  continuous forging',nero),.004)
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges), 'Forging has an open seam'
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    ob.data.set_sharp_from_angle(angle=.79)
    land=weld(lands.done('9 spoke  |  diamond-cut face',cutface,face=Y),.004)


def centre_lock(P,cap,phase):
    """Turned locking ring with twelve fluted drive faces and a curved laser legend."""
    lathe('Nut surround',nero,P(cap),Y,[(-9,51),(-5,53),(.91,51),(1.4,46.4),(.69,45),(-3,44.5),(-10,43)],n=120,autosharp=.66)
    n=detail(16,10)
    ringface=[]
    for j in range(12*n):
        a=j*tau/(12*n)+phase
        v=V((cos(a),0,sin(a)))
        scallop=2.91*pow(.5+.5*cos(12*(a-phase)),1.8)
        r=44.21-scallop
        stations=[(-9,36.7),(-9,41.),(-3.,44.),(-.7,44.2),(1.6,r),(10.75,r),
                  (12.5,40.2+(r-42)*.22),(13.75,38.92),(13.75,34.56),(12.83,34.2),
                  (12.83,29.3),(12.46,28.83),(10.,28.83),(9.,36.7)]
        ringface.append([P(cap+y)+v*k for y,k in stations])
    patch('Centre lock  |  fluted spline',darkmetal,ringface,wrap=True,closed=True,flip=True,autosharp=.51)
    ring('Centre lock  |  legend land',nero,P(cap+13.21),Y,28.54,38.14,1.49,detail(144,72),.29)
    torus('Centre lock  |  bevel',alloy,P(cap+13.88),Y,38.74,.392,detail(150,80),7)
    torus('Seat  |  polished',alloy,P(cap+14.34),Y,28.37,.93,96,9)
    torus('Seat  |  annular register',darkmetal,P(cap+13.96),Y,31.4,.24,120,6)
    cylinder('Emblem  |  face',black,P(cap+7),P(cap+14.43),27.8,detail(100,60),1.4)
    speedmark('Speedmark  |  hub',alloy,P(cap+(14.84 if SIDE<0 else 14.48)),-X*SIDE,Z,39,.47)
    if HD:
        def etch(text,angle,arc):
            vs,fs=glyphmesh(text,.003,0,1.164,.018)
            lo=np.min(vs,axis=0);hi=np.max(vs,axis=0)
            out=[]
            for x,z,y in vs:
                t=rad(angle)+SIDE*rad(arc)*((x-lo[0])/(hi[0]-lo[0])-.5)
                r=34.78+2.38*((z-lo[1])/(hi[1]-lo[1])-.5)
                out.append(P(cap+13.964+y*3.4)+V((r*cos(t),0,r*sin(t))))
            mesh('Lock  |  '+text,alloy,out,fs,flip=SIDE==1,smooth=False)
        etch('McLAREN TECHNOLOGY CENTRE',183,113.8)
        etch('CENTRE LOCK',43.5,54.)
        for a in (79.7,255.9):
            poly=[]
            for x,z in [(-3.48,-1.18),(-.7,-1.18),(2.17,1.46),(-.56,1.46),(-1.54,.41),(-3.8,.37)]:
                t=rad(a)+SIDE*x/34.8
                poly.append(P(cap+14.047)+V(((34.8+z)*cos(t),0,(34.8+z)*sin(t))))
            extrude('Lock  |  index',alloy,poly,-Y*.21,.037)
        dots=Batch()
        for t in ang(60):
            a=V((cos(t),0,sin(t)))
            dots.add(*boxdata(P(cap+1.27)+a*48.3,(2.08,.56,.39),rowframe(a,Y)))
        dots.done('Torque vernier',darkmetal,smooth=False)

