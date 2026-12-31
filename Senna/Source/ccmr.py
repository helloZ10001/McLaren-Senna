"""Carbon ceramic rotors, drive bobbins, pads and opposed-piston monoblocs.
The drilling layout approximates a repeated motif measured on a front wheel photo.
Local tangential, radial and axial dimensions are in mm.
"""
def friction_layers(run):
    # Ten repeating motifs. A cell can be solid, or it can wrap a through
    # bore. The end divisions are shared by adjacent columns before welding.
    slots=[
        (None,None,(181.15,.64)),
        (None,(145.54,.50),(160.21,-.18)),
        ((128.01,-.63),(150.54,.08),(169.43,-.19)),
        ((132.89,.23),(155.89,.72),(177.67,-.26)),
        ((137.36,-.26),(164.24,.54),(186.61,.06)),
        ((141.78,.26),None,(172.46,.73))]
    cuts=[(110.,150.,159.,195.),(110.,132.,151.,195.),(110.,136.,155.,195.),
          (110.,140.,161.,195.),(110.,145.,171.,195.),(110.,151.,170.,195.)]
    n=60
    N=detail(24,12)
    quant=[tan(t) for t in lin(N//4,-pi/4,pi/4)]
    disks=[Batch(),Batch()]
    for j in range(n):
        a=j*tau/n;dh=pi/n
        left,right=cuts[j%6],cuts[(j+1)%6]
        for row,opening in enumerate(slots[j%6]):
            def pt(x,y):
                r0=mix(left[row],left[row+1],y*.5+.5)
                r1=mix(right[row],right[row+1],y*.5+.5)
                return run(a+x*dh,mix(r0,r1,x*.5+.5),0)
            if opening is None:
                flat=[[pt(x,y) for y in quant] for x in quant]
                for k,(y,d) in enumerate([(0,-1),(-34,1)]):
                    for h in [0,10]:
                        disks[k].grid([[p+Y*(y+h*d) for p in rr] for rr in flat],flip=(k==1)^(h==10))
                continue
            mid,off=opening
            def loopc(radius,y):
                return [run(a+rad(off)+cos(t)*radius/mid,mid+sin(t)*radius,y) for t in ang(N)]
            rim=[]
            for t in ang(N):
                dx,dy=cos(t),sin(t)
                h=max(abs(dx),abs(dy))
                rim.append(pt(dx/h,dy/h))
            for k,(y,d) in enumerate([(0,-1),(-34,1)]):
                rows=[[p+Y*y for p in rim],loopc(2.97,y),loopc(2.48,y+.52*d),
                      loopc(2.48,y+9.56*d),loopc(2.84,y+10*d),[p+Y*(y+10*d) for p in rim]]
                disks[k].grid(rows,True,flip=(k==0))
    aa=[a+t*pi/n for a in ang(n) for t in quant[:-1]]
    for k,(y,d) in enumerate([(0,-1),(-34,1)]):
        for rr,m in [(110,-1),(195,1)]:
            disks[k].grid([[run(a,rr,y+step*d) for a in aa] for step in [0,10]],True,flip=(m*d<0))
        ob=weld(disks[k].done('CCM-R  |  '+('outer' if not k else 'inner')+' · 140 bores',rotor),.008)
        ob.data.set_sharp_from_angle(angle=.54 if HD else .76)

def drivebell(run,P):
    lathe('Floating bell',nero,P(0),Y,[(-35,57),(-35,72),(-37,92),(-37,104),(-35,108),(-25,110),
         (-2,110),(.5,108),(1.4,94),(3,91),(5,86),(17,78),(20,73),(20,57),(16,54),(-30,54)],
         detail(160,96),autosharp=.62)
    torus('Bell  |  machined shoulder',bolt,P(1.16),Y,109.32,.86,detail(158,80),7)
    torus('Bell  |  outer chamfer',alloy,P(1.1),Y,110.8,.43,detail(158,80),6)
    ring('Drive flange',darkmetal,P(13),Y,20,65,22,detail(128,64),1.2)
    if HD:
        torus('Drive flange  |  seal',gasket,P(23.8),Y,48.2,1.,88,8)
        ring('Drive flange  |  guide',bolt,P(24.),Y,20.5,37.2,2.,80,.52)
        ring('Drive flange  |  centre bore',nero,P(25.5),Y,19.75,26.6,5.,56,.63)
        torus('Bell  |  inboard register',bolt,P(-36.96),Y,101.,.51,112,6)
    # Folded stainless anti-rattle clips over the ten floating pins.
    clips,heads,stems,locks=Batch(),Batch(),Batch(),Batch()
    for a in ang(10):
        t=V((-sin(a),0,cos(a)));d=V((cos(a),0,sin(a)))
        c=run(a,99.92)
        for side in [1,-1]:
            u=c+Y*(1.5 if side==1 else -37.);n=Y*side
            rows=[]
            for delta,height,w in [(-16.,2.,3.2),(-15.,3.,3.65),(-13.4,3.1,4.2),(-12.,2.6,4.48),
                           (-11.,.6,4.87),(-9.,0.,5.2),(-6.,.13,6.25),(-3.,.69,6.32),(3.,.69,6.32),
                           (6.,.13,6.25),(9.,0.,5.2),(11.,.6,4.87),(12.,2.6,4.48),(13.4,3.1,4.2),(15.,3.,3.65),(16.,2.,3.2)]:
                rows.append([u+t*delta+n*(height+y)+d*(w*x-delta**2/202.) for x,y in [(-1,.1),(1,.1),(1,1.55),(-1,1.55)]])
            clips.grid(rows,True,False,True,flip=side>0)
            heads.grid(lathe_rows(u,n,[(1.,4.),(2.3,5.3),(3.4,5.3),(4.09,4.36),(4.09,2.76),(3.36,2.50),(1.,2.5)],detail(24,12)),True,True,flip=True)
            stems.grid(lathe_rows(u,n,[(-.89,2.83),(3.4,2.83)],6),True,False,True,flip=True)
            locks.grid(lathe_rows(u,n,[(3.4,1.29),(3.61,1.24)],6),True,False,True,flip=True)
    clips.done('Disc  |  floating spring clips',alloy,bevel=.31,weighted=True,autosharp=.67)
    heads.done('Disc  |  bobbin caps',nero,autosharp=.72)
    stems.done('Disc  |  drive dogs',gasket,smooth=False)
    locks.done('Disc  |  witness hex',darkmetal,smooth=False)
    addbolts('Hat  |  drive pins',nero,[run(a,69,20) for a in ang(9)],Y,r=5.5,h=3,m=8)
    if HD:
        studs=Batch()
        for a in ang(9):
            studs.grid(lathe_rows(run(a,69,21.1),Y,[(0,4.8),(2.1,4.2),(2.1,2.9),(1.2,2.55),(0.,2.55)],12),True,True,flip=True)
        studs.done('Hat  |  spline faces',bolt,autosharp=.60)
        for q in (37,45,58):
            torus('Hub  |  turning marks',nero,P(24.05),Y,q,.095,100,5)


def calipers(front,P,run,a0):
    # Local right-handed triad, radial, axle, tangent.
    D=V((cos(a0),0,sin(a0)));T=V((-sin(a0),0,cos(a0)))
    span=rad(46.8 if front else 38.45)
    def K(t,r,y):return P(y)+T*t+D*r
    def W(h,r,y):return run(a0+h*span,r,y)
    def B(h):return norm(W(h,1,0)-P(0))
    n=3 if front else 2
    for side in [1,-1]:
        yy=0 if side==1 else -34
        def S(t,r,y):return W(t,r,yy+side*y)
        # A contoured backing plate, separate from the ceramic and the casting.
        for tag,mat,b0,b1 in [('friction pad',gasket,.35,3.6),('shim',bolt,3.6,4.1),('pad backing',darkmetal,4.1,6.5)]:
            rows=[]
            for f in lin(detail(40,22),-.95,.95):
                x=abs(f)**10
                rows.append([S(f,r,y) for r,y in [(120+27*x,b0),(190-7*x,b0),
                    (191-7*x,b0+.46*(b1-b0)),(191-7*x,b1),(120+27*x,b1)]])
            patch('CCM-R  |  '+tag,mat,rows,wrap=True,caps=True,flip=side>0,autosharp=.5,bevel=.3)
        rows=[]
        for f in lin(detail(72,38),-1,1):
            low=123.5+32*abs(f)**5+4.2*cos((5*f+(1 if front else 0))*pi)
            high=185.+25*abs(f)**7+3*cos(4*f*pi)
            depth=14+4*abs(f)**9+2*cos(4*f*pi)
            rows.append([S(f,r,t) for r,t in [(low+4,5),(low,7.5),(low+1,depth-3),
                (low+6,depth),(high-9,depth),(high-1,depth-2),(high,depth-5),(high,5)]])
        patch(('6 pot' if front else '4 pot')+'  |  sculpted monobloc',blue,rows,wrap=True,caps=True,flip=side<0,autosharp=.6,bevel=1.36)
        for j,h in enumerate(([-.53,0,.53] if front else [-.371,.371])):
            R=(22.7+1.52*j) if front else (23+2*j)
            base=S(h,149,0)
            axis=Y*side
            # Capped pressure chambers, with the dome showing under the eyebrow.
            height=21.73 if side>0 else 29.
            lathe('Caliper  |  pressure chamber',blue,base,axis,[(5.,R-3),(7.,R),(11.,R+1.5),
                  (13.,R+1.5),(height-4,R-.4),(height-2,R-2.6),(height-1,R-5),(height,R-10),
                  (height+.25,4)],detail(42,20),True,False,autosharp=.9)
            if HD:
                torus('Caliper  |  mould line',blue,base+axis*(height-3),axis,R-1.66,1.26,40,7)
                if side<0:
                    dot('Bore  |  circular cap',blue,base+axis*(height-.21),axis,11.24,1.58,30,bevel=.67)
                    torus('Bore  |  gasket',gasket,base+axis*(height+.12),axis,10.95,.44,30,6)
        # Machined shoulder above the exposed cylinder bosses.
        peak=25.61 if side>0 else 22.84
        rows=[]
        for h in lin(detail(55,30),-1,1):
            t=abs(h);e=ramp(t,.44,.76);f=ramp(t,.65,1.)
            low=149.+5.*e+17.*f+7.*(1-ramp(t,0,.45))
            high=195.-4.7*e+9*f+3.1*cos(2*pi*h)
            top=peak-f*8.
            rows.append([S(h,r,y) for r,y in [(low+2,10.2),(low-3,15.2),(low,top-2),
                        (low+1.7,top),(high-2,top),(high,top-2),(high-1,10),(high-4,7)]])
        patch('Caliper  |  enamel bridge land',blue,rows,wrap=True,caps=True,flip=side<0,autosharp=.49,bevel=.97)
    # Three/four individual bridges leave true windows over the ventilation vanes.
    for h in [-.93,-.41,.41,.93] if front else [-.91,0,.91]:
        r=B(h);f=rowframe(r,Y)
        width=28 if abs(h)>.8 else 16
        p=W(h,205,-17)
        box('Caliper  |  arch',blue,p,(15.3,62,width),4.1,f)
        for dz in (7.8,-41.8):
            box('Caliper  |  bridge fillet',blue,W(h,195,dz),(31.,15.,width+8.8),4.48,f)
        if HD:
            box('Caliper  |  cast fillet',blue,p+r*6.25,(6,62,width*.39),2.87,f)
    # A pair of tapering triangular ears per face retain the pins on the outer radius.
    for h in [-.235,.636] if front else [-.52,.52]:
        r=B(h);t=r.cross(Y)
        center=W(h,212,-17)
        for side in (1,-1):
            n=Y*side;q=center+n*28.
            for g in (-1,1):
                beam('Retainer  |  splayed ear',blue,q+t*4.5*g,q+t*10.0*g-r*29.,7.2,10.,2.52,Y)
            dot('Retainer  |  pin seat',blue,q,n,7.65,9.42,20,bevel=1.4)
            ring('Retainer  |  bush',bolt,q+n*4.3,n,2.13,3.54,2.02,16,.38)
            dot('Retainer  |  pin end',nero,q+n*5.6,n,2.16,1.,12,bevel=.28)
        dot('Pad  |  retaining pin',bolt,center,Y,2.43,66,18,bevel=.55)
        ring('Pad  |  circlip',alloy,center-Y*32.89,Y,2.55,4.05,1.15,18,.25)
        if HD:
            rows=[]
            for k,j in [(0,0),(-2,3.55),(-4.9,4.5),(-6.4,9.7),(-5.58,15.),(-3.2,22.6),(-6.,25.)]:
                rows.append([center+Y*j+r*(k-2.3)+t*off for off in [-4.55,4.55]])
            patch('Pad  |  return spring',bolt,rows,solid=.86,face=r,bevel=.28)
            patch('Pad  |  return spring',bolt,[[v-Y*(2*j) for v in row] for row,(_,j) in zip(rows,
                [(0,0),(-2,3.55),(-4.9,4.5),(-6.4,9.7),(-5.58,15.),(-3.2,22.6),(-6.,25.)])],solid=.86,face=r,bevel=.28)
    # Rubber cap and stainless crossover, visible at opposite ends.
    end=1. if front else -1.
    head=W(end*.88,179,17.35)
    axis=B(end*.88).cross(Y)*end*.721+Y*.49;axis.normalize()
    for q,d in [(head,axis),(head-Y*68.7,axis-Y*axis.y*2)]:
        dot('Bleed  |  ferrule',bolt,q,d,5.38,6,6,bevel=.36)
        dot('Bleed  |  dust cap',gasket,q+d*5,d,5.88,6.5,18,bevel=.98)
        dot('Bleed  |  cap tip',gasket,q+d*10.16,d,3.6,5,18,bevel=.64)
        torus('Bleed  |  tether',gasket,q+d*1.3,d,6.3,.64,18,6)
    h=-end
    c=W(h,200.1,-17);v=B(h).cross(Y)*h
    for side in [-1,1]:
        q=c+Y*side*27.
        dot('Balance pipe  |  union',alloy,q+v*3,v,5.1,8.09,6,bevel=.41)
        ring('Balance pipe  |  collar',darkmetal,q+v*6.4,v,2.4,4.73,2.7,16,.51)
    pipe('Balance pipe  |  crossover',bolt,[c+v*s+Y*y for s,y in [(1,27),(11.,27),(16,24),(18,16),(18,-16),(16,-24),(11,-27),(1,-27)]],2.51,detail(13,8),steps=4)
    # The feeding hose is on the inboard side.
    q=W(.26*end,158,-64)
    dot('Hydraulics  |  inlet',darkmetal,q,Y,9.8,22,22,bevel=1.33)
    dot('Hydraulics  |  banjo',bolt,q-Y*9,Y,7.49,9.6,6,bevel=.46)
    ring('Hydraulics  |  washer',bronze,q-Y*9.5,Y,5.48,8.66,1.55,20,.19)
    logotype('Brake',K(-4,175,25.56),(T if front else -T)*(-SIDE),(-D if front else D),89.54 if front else 82.16,white,.42,True,Y)
    if not front:parking_caliper(run)

def parking_caliper(run):
    a=rad(35.)
    d=V((cos(a),0,sin(a)));t=d.cross(Y)
    b=rowframe(d,Y)
    c=run(a,172,-17)
    for side in (-1,1):
        p=c+Y*(side*29.8)
        box('EPB  |  shoulder',darkmetal,p,(56,17,70),6.3,b)
        box('EPB  |  friction pad',gasket,p-Y*(side*10.07),(42,5,57),2.1,b)
        dot('EPB  |  piston cup',nero,p+Y*(side*8),Y,21.,7.,27,bevel=2.72)
        ring('EPB  |  edge',darkmetal,p+Y*(side*10),Y,18.5,22.5,4.35,28,1.12)
        for g in (-1,1):
            q=p+t*27*g+d*11
            dot('EPB  |  flange bolt',bolt,q,Y,4.53,22.,6,bevel=.7)
            box('EPB  |  stiffener',nero,p+t*g*25.,(36,22,4.24),1.91,b)
    for g in (-1,1):
        box('EPB  |  bridge',nero,c+d*33+t*24*g,(14.4,65,17),3.7,b)
    lathe('EPB  |  electric motor',nero,c,-Y,[(33,22),(52,23),(56,17),(79,15),(82,13),(83,6)],30,True,False,autosharp=.56)
    box('EPB  |  plug',gasket,c-Y*62+t*17,(18,25,12),3.1,b)
    if HD:
        for h in [52,58,66]:
            torus('EPB  |  reinforcement',trim,c-Y*h,Y,17,1.57,28,7)
        textobj('EPB  |  compliance',bolt,'EPB',c+Y*41.67,-SIDE*t,-d,5.3,.21)

