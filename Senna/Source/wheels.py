"""Trofeo R tyres, centre locks, nine forged spokes, six/four piston CCM-R brakes."""
run('contact')
run('forging')
run('ccmr')
def tyre(front,C,R,H,L):
    # R free radius, H half section, L rim seat. Compress the contact patch.
    N=detail(256,128,96)
    def radial(a,y,r):
        return C+V((cos(a)*r,y,sin(a)*r))
    def stamp(profile,steps=N):
        return [[radial(a,y,r) for a in ang(steps)] for y,r in profile]
    # Smooth, bulging sidewall. The tread base is recessed by the depth of the grooves.
    shoulder=[(H-13,L-2),(H-5,L+1),(H-2,L+7),(H-2,L+11),(H-.8,L+16),
               (H+.12,L+25),(H+.35,L+34),(H-.27,L+44),(H-1.8,R-29),(H-3.5,R-22),
               (H-7,R-15),(H-11,R-10.5),(H-16,R-7.7),(H-20,R-7.1)]
    prof=[(-h,r) for h,r in shoulder]+[(-H+27,R-7.1),(0,R-6),(H-27,R-7.1)]+shoulder[::-1]
    wheelcontact(patch('Trofeo R  |  carcass',rubber,stamp(prof),wrap=True,closed=True,flip=False,autosharp=.89,pivot=C),front)
    # Tyre angle here runs from positive X to positive Z, i.e. around -Y.
    for j,(r,f,y) in enumerate([(L+12,.67,H-1.7),(L+17,.4,H-.67),(L+51,.5,H-1.35),(R-21,.55,H-3.85)]):
        if not DRAFT or j in (0,2):torus('Bead & shoulder ridge',tyreink,C+Y*y,Y,r,f,N,detail(8,5))
    if HD:
        b=Batch()
        yz=pchip([(r,y) for y,r in shoulder])
        # Serrated rubber pads and fine chevrons run between the mould legends.
        for start,end in [(3,14),(39,57),(101,132),(166,185),(229,245),(295,314),(357,361)]:
            for a in lin(max(3,int((end-start)*2.3)),rad(start),rad(end)):
                padwidth=ramp(a,rad(start-1),rad(start+2.5))*(1.-ramp(a,rad(end-2.5),rad(end+1)))
                seq=[]
                for q in lin(7):
                    k=a+.035*sin(q*pi)+.009*q
                    r=L+33+(q-.5)*28*padwidth
                    y=yz(r)
                    seq.append([radial(k+t,y+h,r) for t,h in [(-.0021,-.24),(-.0006,.32),(.0006,.34),(.0021,-.24)]])
                b.grid(seq)
        b.done('Sidewall  |  fine serrations',tyreink,flip=True,autosharp=.78)
        # Mould index, wear-indicator triangles and sidewall mould split.
        for x in range(6):
            a=.19+tau*x/6
            marks=[radial(a+t,yz(L+h)+.26,L+h) for t,h in [(-.008,53.6),(0,58.8),(.008,53.6)]]
            extrude('Shoulder  |  wear index',tyreink,marks,-Y*.87,.18)
        b=Batch()
        for a in ang(138):
            r=R-19.22
            u=X*cos(a)+Z*sin(a);t=-X*sin(a)+Z*cos(a)
            center=radial(a,yz(r),r)
            b.add(*boxdata(center,(.8,.8,1.85),rowframe(t,Y)))
        b.done('Shoulder  |  vent nubs',rubber,smooth=False)
    def textband(string,angle,h,width,y=H+.15,r=L+33,thick=.02,slant=.05):
        vs,fs=glyphmesh(string,thick,slant,1.065,.024)
        xl,yl,_=np.min(vs,axis=0);xh,yh,_=np.max(vs,axis=0)
        out=[]
        for x,z,d in vs:
            a=rad(angle)+SIDE*(x-(xl+xh)*.5)*width/((xh-xl)*r)
            dr=(z-(yl+yh)*.5)*h/(yh-yl)
            out.append(radial(a,y+d*44-.0044*dr*dr,r+dr))
        mesh('Mould  |  '+string,tyreink,out,fs,flip=SIDE==1,smooth=False)
    if not DRAFT:
        textband('P ZERO',78,20.5,160,thick=.021,slant=.12)
        textband('PIRELLI',207,17.,142,y=H+.12,r=L+31.4,thick=.024,slant=.062)
        # A long upper return on the P, laid on the same arc as the letters.
        strip=[]
        for t in lin(39,-69.,71.):
            a=rad(207)+SIDE*t/(L+31.4)
            strip.append([radial(a,H+.84,L+v) for v in [39.25+(4.7*ramp(t,-52,-48)),45.74-.72*ramp(t,68,71)]])
        patch('Tyre  |  long return',tyreink,strip,face=Y,solid=.94,bevel=.22)
        textband('245/35 ZR19' if front else '315/30 ZR20',-25,12,160,thick=.012)
        if HD:
            textband('TROFEO R',-84,13,122,thick=.018,slant=.16)
            textband('RADIAL   TUBELESS',149,7.1,118,thick=.01)
            textband('MC2   93 Y' if front else 'MC   105 Y',26,8.2,81,thick=.01)
            textband('MADE IN ITALY',-122,6.3,84,thick=.008)
    # Modelled transverse cuts with curved lead in, plus three continuous drainage grooves.
    A=H-16
    def crown(y):
        t=abs(y)/A
        return R-1.72*t*t-5.9*t**18
    treadbatch=Batch()
    def band(a,b,nt,skew,cuts,phase=0):
        for i in range(nt):
            start=tau*(i+phase)/nt
            pitch=tau/nt
            left,right=cuts
            bounds=sorted(set([0,.07,.23,.46,.71,.92,1.,left,right])) if HD else sorted(set([0,.30,.72,1.,left,right]))
            if a<=-A+.2:bounds=sorted(set(bounds+[.024,.132]))
            if b>=A-.2:bounds=sorted(set(bounds+[.866,.974]))
            # Split the land in axial strips. Sipes die back into continuous rubber.
            def P(t,s,dr=0,split=0):
                y=mix(a,b,t)
                theta=start+pitch*s+skew*(t-.5)*(1-.24*(t-.5))+split/R
                return radial(theta,y,crown(y)+dr)
            for ta,tb in zip(bounds,bounds[1:]):
                cut=left<tb and right>ta
                width=2.05 if cut else 0.
                keys=[(0,width+.46,-.28),(0,width+1.15,0.),(.33,0,0.),(.67,0,0.),(1,-width-1.15,0.),(1,-width-.46,-.28)] if cut and HD else [(0,width,0),(.5,0,0),(1,-width,0)]
                if cut:
                    keys=[(0,width,-6)]+keys+[(1,-width,-6)]
                rows=[[P(t,s,dr,dt) for s,dt,dr in keys] for t in [ta,tb]]
                treadbatch.grid(rows)
                for t,out in [(ta,-1),(tb,1)]:
                    if t in (0,1) and (t==0 and abs(a)<A or t==1 and abs(b)<A):
                        span=keys[1:-1] if cut else keys
                        treadbatch.grid([[P(t,s,dr,dt) for s,dt,dr in span],[P(t,s,-6.5,dt) for s,dt,dr in span]],flip=out<0)
                    if t in (left,right) and cut and 0<t<1:
                        treadbatch.grid([[P(t,0,z,q) for q in (-2.55,2.55)] for z in [-6,0]],flip=out>0)
    if not DRAFT:
        band(-A,-.52*A-3.4,67,.043,(0.,.93))
        band(-.52*A+3.4,-.14*A-3.,67,.009,(0.,.51),.45)
        band(-.14*A+3.,.135*A-1.8,67,.015,(.62,1.),.31)
        band(.135*A+1.8,.548*A,67,-.022,(.21,.98),.60)
        band(.548*A,A,67,.025,(.035,.86))
        wheelcontact(treadbatch.done('Asymmetric semi-slick  |  335 sipes',tread,autosharp=.58,pivot=C),front)
    else:
        wheelcontact(patch('Tread surface',tread,stamp([(y,crown(y)) for y in lin(32,-A,A)]),wrap=True,pivot=C),front)

def rim(front,C,H,L,phase):
    faceY=H-5.
    cap=H-10
    def P(y):return C+Y*y
    n=detail(192,112,80)
    # Cross-section of a drop-centre forged barrel, including both tyre beads.
    glasslip=[(-H+7,L-11),(-H+4,L-7),(-H+4,L+6),(-H+5,L+9),(-H+11,L+9),
              (-H+13,L+1),(-H+18,L),(-H+49,L),(-H+53,L-1),(-H+67,L-9),
              (H-91,L-10),(H-76,L-1),(H-68,L),(H-14,L),(H-11,L+8),(H-7,L+10),
              (H-4,L+9),(H-3,L+7),(H-3,L+3),(H-6,L+2),(H-9,L-5),(H-13,L-10),
              (H-32,L-11),(H-47,L-9),(H-66,L-10),(H-81,L-15),(-H+63,L-15),(-H+53,L-9),(-H+19,L-8),(-H+13,L-10)]
    lathe('Super-Light  |  barrel',nero,C,Y,glasslip,n,autosharp=.72)
    lathe('Machined  |  lip',cutface,C,Y,[(H-3.03,L+7.6),(H-2.7,L+7),(H-2.69,L+5.6),(H-3.3,L+5.3)],n)
    torus('PVD  |  inside line',darkmetal,P(H-29),Y,L-11,.76,n,8)
    lathe('Centre spider',nero,C,Y,[(cap-43,53),(cap-35,67),(cap-22,68),(cap-11,58),(cap-3,52),(cap-2,45),(cap-18,39),(cap-43,40)],96,autosharp=.63)
    # Nine spokes, arched in depth. A wide fork at each root creates the characteristic star.
    spider(C,H,L,phase)
    # Valve, threaded shank and knurl.
    D=V((cos(phase+pi/9),0,sin(phase+pi/9)))
    cylinder('Valve  |  stem',gasket,P(H-22.5)+D*(L-8),P(H-22.5)+D*(L-26),5,20,1)
    cylinder('Valve  |  cap',alloy,P(H-22.5)+D*(L-24),P(H-22.5)+D*(L-33),4,16,.7)
    # Gland, threaded valve neck, and the knurled cap. Wheel balancing weights
    # are individual tabs bonded to an adhesive carrier on the inboard land.
    torus('Valve  |  gland',gasket,P(H-22.5)+D*(L-12),D,6,1.28,22,6)
    ring('Valve  |  hex foot',darkmetal,P(H-22.5)+D*(L-16),D,2,7,4.5,6,.45)
    if HD:
        for q in [16.6,17.94,19.28,20.62,21.96]:
            torus('Valve  |  thread',bolt,P(H-22.5)+D*(L-4-q),D,5,.45,17,6)
        b=Batch()
        for a in ang(14):
            v=Y*cos(a)+D.cross(Y)*sin(a)
            c=P(H-22.5)+D*(L-28.9)+v*4.
            b.add(*boxdata(c,(.6,.65,6.42),rowframe(v,D.cross(v))))
        b.done('Valve  |  knurl',darkmetal,smooth=False)
        for j in range(5):
            t=phase+pi*1.57+j*.074
            v=X*cos(t)+Z*sin(t)
            f=rowframe(v,Y)
            q=P(-H+39)+v*(L-11.6)
            box('Weights  |  bonded tab',black,q+v*2.76,(1.4,19,16.34),.33,f)
            box('Weights  |  zinc plate',darkmetal,q,(4.85,17.53,15.69),1.34,f)
            textobj('Weights  |  stamp',bolt,'5',q-v*2.54,Y,-v.cross(Y),6.4,.23)
    centre_lock(P,cap,phase)

def brakes(front,C,H,L):
    z=H-62.5
    def P(y):return C+Y*(z+y)
    a0=rad(-5 if front else 182)
    def run(a,r,y=0):return P(y)+V((r*cos(a),0,r*sin(a)))
    if not DRAFT:friction_layers(run)
    else:
        ring('CCM-R  |  friction layer',rotor,P(-5),Y,110,195,10,96,1)
        ring('CCM-R  |  inner layer',rotor,P(-29),Y,110,195,10,detail(144,96),1)
    vane=Batch()
    for a in ang(77):
        vane.grid([[run(a+t*.18+off,r,h) for off,h in [(-.012,-24),(.012,-24),(.012,-10),(-.012,-10)]] for t,r in zip(lin(5),lin(5,110,193))],True,False,True)
    vane.done('CCM-R  |  77 ventilation vanes',rotor,smooth=False)
    drivebell(run,P)
    # The caliper stays fixed on the upright as the drilled rotor and bell spin.
    with section(parent='Upright'+('.F' if front else '.R')+suffix(SIDE),sub=('Front' if front else 'Rear')+suffix(SIDE)+'  |  Caliper'):
        calipers(front,P,run,a0)

def wheels():
    for s in (-1,1):
        for front in (True,False):
            label=('Front' if front else 'Rear')+suffix(s)
            mark=('.F' if front else '.R')+suffix(s)
            C=V((FX,827,FZ)) if front else V((RX,809,RZ))
            H,R,L=(122.5,327.05,241.3) if front else (157.5,348.5,254)
            with section(side=s,parent='Spin'+mark,sub=label+'  |  Tyre'):
                tyre(front,C,R,H,L)
            with section(side=s,parent='Spin'+mark,sub=label+'  |  Alloy'):
                rim(front,C,H,L,rad(15 if front else 22))
            with section(side=s,parent='Spin'+mark,sub=label+'  |  CCM-R'):
                brakes(front,C,H,L)
wheels()
