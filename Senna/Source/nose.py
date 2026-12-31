"""Front clamshell: twin tunnels, floating optics, fender blades, exit over the bonnet."""
# Primary longitudinal rails: station, lateral offset, crown height.
ridge=pchip([(132,473,382),(151,486,415),(200,517,456),(300,566,510),(450,636,574),
    (605,703,622),(762,761,665),(945,820,707),(1160,877,741),(1340,912,756),(1428,922,758)])
bon=pchip([(92,380),(98,397),(119,415),(188,454),(314,507),(463,559),(630,604),
           (800,643),(1000,683),(1180,718),(1400,750),(1460,756)])
def ledge(x):return V((x,*ridge(x)))
def hoodpoint(x,y):
    q=abs(y)/ridge(x)[0]
    h=bon(x)
    # The front edge is swept back 40 mm at each end.
    d=40*q*q*(1-ramp(x,132,570))
    h=bon(x-d)
    f=ridge(max(132,x))[1]
    z=mix(h,f,.67*q*q+.33*q**6)-4*sin(q*pi)**2*(1-ramp(x,590,1340))
    # Recess the crown beneath the actual service tray.
    w=mix(56,104,ramp(x,288,487))
    z-=ramp(x,290,321)*(1-ramp(abs(y),w*.64,w))*38
    return V((x,y,z))
def spine_frontal(q):return hoodpoint(92+40*q*q,q*473)
# A single forward patch carries the surface through the centreline.
lipScale=.577
def hoodseam(q):
    # First 58 percent of the section follows the U of the heat-extractor surround.
    q=abs(q)
    return 476+85*(q/lipScale)**3.7 if q<lipScale else 561+120*(q-lipScale)/(1-lipScale)
def fore(t,q):
    x=mix(92+40*q*q,hoodseam(q),t)
    w=mix(473,ridge(x)[0],mix(ramp(t,0,.25),1.,q**4))
    return hoodpoint(x,w*q)
def surround(t,q):
    x=mix(hoodseam(q),mix(1415,1428,(q-lipScale)/(1-lipScale)),t)
    e=ramp(t,0,1)
    a=(q-lipScale)/(1-lipScale)
    frac=q+(.810-lipScale)*(1-a)*(1-(1-t)**3.60)
    return hoodpoint(x,ridge(x)[0]*frac)

def bonnet():
    n=detail(69,34);k=detail(30,16);m=detail(53,29)
    qs=comb(lin(n*2//3,0,.208),lin(n-n*2//3,.208,lipScale),lin(k,lipScale,1))
    crossq=[-x for x in qs[:0:-1]]+qs
    rows=[[fore(t,q) for q in crossq] for t in lin(detail(77,45))]
    shell=Batch()
    shell.grid(rows)
    outer=[[surround(t,q) for q in qs[n:]] for t in lin(m)]
    shell.grid(outer)
    shell.grid([[reflect(p) for p in row] for row in outer],flip=True)
    mon=shell.done('Clamshell  |  leading crown',paint,face=Z,solid=3.1)
    weld(mon)
    # Thin horizontal nose apertures through the painted return.
    def ret(q,t):
        p=spine_frontal(q)
        dx,dz=curve([(0,0),(-1.2,-6),(.1,-12),(4,-18),(14,-36),(25,-59),(29,-65),(37,-68),(57,-68)],t)
        return p+V((dx,0,dz+abs(q)**2*4*t))
    patch('Nose  |  rounded edge',paint,[[ret(q,t) for q in crossq] for t in lin(15,0,.39)],face=-X,solid=3)
    patch('Nose  |  lower edge',paint,[[ret(q,t) for q in crossq] for t in lin(14,.715,1)],face=-X,solid=3)
    patch('Nose  |  centre tongue',paint,[[ret(q,t) for q in lin(28,-(.317+.085*(t-.39)/.325),.317+.085*(t-.39)/.325)] for t in lin(12,.39,.715)],face=-X,solid=3)
    # Side quarter infill and inner lining.
    for s in (-1,1):
        with section(side=s):
            patch('Nose  |  slot outboard lip',paint,[[ret(q,t) for q in lin(12,.91-(t-.39)*.090,1)] for t in lin(12,.39,.715)],face=-X,solid=3)
            border=[ret(q,.39) for q in lin(16,.317,.91)]+[ret(q,.715) for q in lin(16,.88,.402)]
            patch('Nose  |  slot throat',trim,[border,[p+V((125,-4,-12)) for p in border]],wrap=True,face=-Z)
            railU=[fore(1,q) for q in qs[:n+1]]+[surround(t,lipScale) for t in lin(m)[1:]]
            pipe('Bonnet  |  joint',gasket,[p-Z*.25 for p in railU],2.3,8)
            rows=[[surround(t,q) for q in qs[n:]] for t in lin(m)]
            # Top surface already stitched to leading crown
            # Duct mouth in real depth. The rear edge of the front insert drops beneath a curved bridge.
            L=rows[:]
            def channel(t,u):
                outer=surround(t,lipScale)
                start=fore(1,u*lipScale)
                x=outer.x+(start.x-561)*(1-t)**3-335*(1-u**2)*t
                y=outer.y*mix(start.y/fore(1,lipScale).y,u,1-(1-t)**8)
                h=hoodpoint(x,y).z
                lip=ramp(t,0,.093)
                valley=sin(pi*min(1,t*1.09))**1.13
                w=1-ramp(u,.74,1.)
                height=h-1.5-112*valley*w*lip+17*ramp(t,.62,.95)*(1-u*u)
                height-=ramp(x,472,561)*(1-ramp(x,961,1040))*(1-ramp(abs(y),120,150))*74
                return V((x,y,height))
            # continuous peripheral flange
            ts=lin(m)
            def trans(t,u):
                p=channel(t,u)
                return p
            patch('Bonnet  |  outer extractor wall',cf,[[channel(t,u) for u in lin(13,.83,1)] for t in ts],face=Z,solid=3)
            patch('Bonnet  |  leading extractor lip',cf,[[channel(t,u) for u in lin(25,0,.83)] for t in lin(9,0,.158)],face=Z,solid=3)
            # outlet ramps rise from below the driver-facing cowl
            def exitRamp(t,u):
                p=channel(t,u)
                h=ramp(.83-u,0,.20)
                return p+Z*(h*(+74*(1-ramp(t,.28,.85))-1.5)*ramp(t,0,.18))
            patch('Bonnet  |  upswept carbon ramp',cf,[[exitRamp(t,u) for u in lin(26,0,.83)] for t in lin(32,.28,1)],face=Z,solid=3)
            foreline=[channel(.158,u) for u in lin(26,0,.83)]
            aftline=[exitRamp(.28,u) for u in lin(26,0,.83)]
            patch('Bonnet  |  leading radius',cf,[foreline,[p+V((6,0,-3)) for p in foreline],[p+V((14,0,-21)) for p in foreline]],face=X,solid=2.6)
            patch('Bonnet  |  rolled return',cf,[aftline,[p-V((7,0,3)) for p in aftline],[p-V((17,0,13)) for p in aftline],[p-V((26,0,28)) for p in aftline]],face=-X,solid=3)
            patch('Bonnet  |  core',cavity,[[p-Z*20 for p in foreline],[p-Z*86 for p in aftline],[p-Z*22-X*25 for p in aftline]],face=Z,solid=4)
            patch('Bonnet  |  outboard duct seal',cavity,[[channel(t,.831),channel(t,.831)-Z*56] for t in lin(19,.135,.36)],face=-Y)
            for j in range(2):
                idx=round((.39+j*.25)*26)
                beam('Duct splitter',satin,foreline[idx]-Z*9,aftline[idx]-Z*13,4,33,1.1,Y)
    # The visible central bridge is a thin-walled airfoil.
    P=[(303,56,506,4),(309,67,512,6),(341,80,531,9),(411,96,558,12),(498,112,588,14),
       (672,134,629,13),(846,143,669,11),(948,133,700,8),(1012,123,712,5),(1050,118,716,3)]
    rows=[]
    for x,w,h,c in P:
        rows.append([V((x+(max(0,356-x)*.16)*q**6,w*q,h-c*q*q-5*q**8)) for q in lin(28,-1,1)])
    frontBay(P,rows)
    for s in (-1,1):
        with section(side=s):
            skin('Bridge  |  webs',cf,[[(x,w-4,h-c-5),(x,w-13,h-c-13),(x,w-18,h-20-depth)] for (x,w,h,c),depth in zip(P,[0,1,3,7,39,116,77,32,6,0])],5,3,face=Y,solid=3)
    # Raised enamel badge, sitting on the slope of the actual bonnet.
    p=hoodpoint(208,0)+Z*1.8
    u=-Y;v=norm((1,0,.445));a=u.cross(v)
    def plaque(w,h,d,mat,z):
        poly=rounded([p+a*z+u*i*w*.5+v*j*h*.5 for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],5,5)
        extrude('Nose  |  plaque',mat,poly,a*d,.55)
    plaque(125,36,2.8,alloy,-.88)
    plaque(121,32,1.2,black,1.87)
    logotype('Badge  |  enamel',p+a*3.2-u*4-v*.45,u,v,92,white,.68)
bonnet()


# Outer headlight seam and the forward wheel arch are parts of the same compound surface.
eyeTop=[(149,521,375),(158,524,394),(194,547,421),(275,612,465),(385,700,518),
        (501,783,572),(594,850,610),(638,882,622),(663,900,619)]
eyeFlank=[eyeTop[-1],(671,909,605),(647,920,562),(596,926,493),(545,929,431),
          (464,933,350),(365,932,252),(302,920,196),(303,917,187),(323,910,149)]
eyeBase=[(149,521,375),(151,539,363),(180,581,362),(226,639,368),(296,714,378),
         (374,792,392),(453,861,408),(513,910,418),(545,929,431)]
def fender_sections():
    # Tailored rails preserve the crease as it travels from the nose to the mirror.
    xs=[132,155,195,270,373,486,582,625,664,724,808,927,1022,1115,1214,1314,1387,1428]
    ends=eyeTop+[(734,945,610),(811,960,586),(936,970,557),
        (1021,973,620),(1116,974,658),(1214,974,674),(1328,970,656),(1416,963,620),(1476,958,578)]
    # Cubic Bezier controls are measured across each transverse section.
    tang=[(2,10,1),(3,9,-1),(3,10,1),(6,18,2),(11,32,6),(16,44,10),(18,51,13),(23,58,14),(26,64,16),
          (12,82,17),(5,101,22),(2,103,24),(1,92,20),(0,73,18),(0,54,15),(6,39,9),(8,30,7),(8,23,4)]
    last=[(-12,-13,3),(-10,-13,8),(-9,-13,11),(-4,-14,14),(-4,-30,24),(-6,-40,23),(-6,-42,24),(-4,-35,23),
          (-3,-28,31),(0,-20,45),(-6,-12,79),(-3,-4,81),(-1,-3,55),(0,-3,34),(0,-3,30),(-2,-2,36),(-8,1,64),(-16,5,76)]
    ctrl=[[ledge(x),ledge(x)+V(d),V(e)+V(b),V(e)] for x,e,d,b in zip(xs,ends,tang,last)]
    ctrl[0][1]=V((133,483,383));ctrl[0][2]=V((143,508,381))
    return ctrl
fsections=fender_sections()
def fender():
    steps=detail(10,6);nu=detail(25,14)
    rows=[]
    for i in range(len(fsections)-1):
        for j in range(steps):
            t=(i+j/steps)/(len(fsections)-1)
            a,b,c,d=[curve(col,t) for col in zip(*fsections)]
            a=ledge(a.x)
            rows.append([bez([a,b,c,d],q) for q in lin(nu)])
    rows.append([bez(fsections[-1],q) for q in lin(nu)])
    # Front arch return
    rim=[r[-1] for r in rows[steps*11:]]
    # Rolled diagonal blade. First row shared with the wing.
    boundary=[r[-1] for r in rows[8*steps:11*steps+1]]
    spans=[boundary[::steps],
        [eyeFlank[1],(747,950,590),(831,962,567),(908,969,548)],
        [eyeFlank[2],(733,957,544),(790,964,533),(842,966,521)],
        [eyeFlank[3],(674,963,484),(744,968,472),(796,967,466)],
        [eyeFlank[4],(616,966,423),(689,971,404),(755,968,383)],
        [eyeFlank[5],(535,965,342),(626,970,327),(699,969,297)],
        [eyeFlank[6],(426,956,246),(537,966,240),(644,963,229)],
        [eyeFlank[7],(371,948,194),(493,963,194),(625,960,194)],
        [eyeFlank[8],(362,945,185),(494,960,185),(624,959,185)],
        [eyeFlank[9],(392,940,148),(513,952,148),(651,956,148)]]
    flankrows=loft(spans,steps,steps)
    flankrows[0]=boundary
    # Solve the roll from the upper wing into the bridge on a shared chart.
    # The creases at the lamp and the wheel opening are interpolated constraints.
    bounds=[r[0] for r in rows[::2]]+[r[-1] for r in rows[:8*steps+1:2]]+rim[::2]
    bounds+=rows[0][::3]+rows[-1][::2]+[rows[-1][-1]]
    bounds+=[r[0] for r in flankrows[::2]]+[r[-1] for r in flankrows[::2]]+flankrows[-1][::2]
    form=bounds+[r[nu//2] for r in rows[:6*steps:steps]]
    form+=[(516,742,595),(594,776,623),(675,827,653),(733,864,667),(796,902,676),
       (875,914,693),(954,911,713),(1060,919,730),(1180,931,742),(1280,941,750),(1360,944,751),
       (745,927,622),(816,943,623),(884,951,639),(921,954,646),(1010,964,666),
       (1100,970,690),(1214,969,711),(1356,958,714),(1418,956,691),
       (482,959,230),(564,963,306),(616,962,367),(691,961,451),(747,959,504),(791,959,535),
       (652,942,507),(728,947,563),(780,950,586),(875,967,567),(562,946,388),(516,947,342),
       (487,958,271),(409,950,224),(371,945,186)]
    shape=fairer(form,(0,1,.86),.52)
    rows=shape(rows,lambda i,j,p:ramp(p.x,360,555)*(1-ramp(p.x,873,1180)) if i<len(rows)-1 and j!=0 and (j!=nu or 8*steps<i<11*steps) else 0.)
    flankrows=shape(flankrows,lambda i,j,p:1. if j!=0 and j!=len(flankrows[0])-1 and i!=len(flankrows)-1 else 0.)
    rear=[V(r[-1]) for r in flankrows]
    folded=wheel_return(flankrows[:0:-1]+rows[11*steps:],20,3.6,True)
    flankrows[0]=[r[-1] for r in rows[8*steps:11*steps+1]]
    stitch('Front wing  |  flowing arch and blade',paint,[(rows,False),(flankrows,True),(folded,False)],(0,1,1),2.7,.71)
    edge=[r[0] for r in flankrows]
    patch('Front arch  |  blade fold',paint,[edge,[p+V((7,-8,0)) for p in edge],[p+V((32,-15,0)) for p in edge]],face=-X,solid=3)
    # Closing flange inside the gill.
    patch('Front arch  |  blade underside',satin,[[p-Y*14. for p in rear],[p+V((3,-23,-1)) for p in rear],[p+V((51-71*ramp(p.x,735,905),-89,2)) for p in rear]],face=X,solid=3)
    # Exposed wheelhouse and louvres in front of the tyre.
    rows=[[(651,956,148),(699,955,148),(817,949,145),(885,926,147)],
          [(625,960,197),(673,958,201),(775,936,193),(870,917,186)],
          [(662,967,254),(711,956,257),(785,922,266),(851,908,278)],
          [(716,969,320),(753,939,329),(809,912,336),(854,904,346)],
          [(761,968,393),(789,930,391),(838,907,398),(861,903,416)],
          [(815,966,506),(847,933,502),(870,915,504),(906,919,507)],
          [(859,962,528),(886,953,539),(915,949,542),(936,949,554)]]
    # Flow into the underside of the painted edge on a shared rail.
    v0=section_curve(rear[::-1])
    v1=section_curve([r[-1] for r in rows])
    tlist=lin(steps*9)
    def trough(t):
        a=v0(t)-Y*5-Z*1.5
        b=v1(t)-Y*7
        r=1-ramp(t,.70,1)
        b=b.lerp(a+V((1,-26,0)),1-r)
        b.x=max(a.x+2.,b.x)
        ctrl=[a,a.lerp(b,.29)-Y*(37*ramp(t,.03,.42)*r),a.lerp(b,.79)-Y*(16*r),b]
        return [bez(ctrl,f) for f in lin(13)]
    patch('Outwash  |  wheelhouse',satin,[trough(t) for t in tlist],face=Y,solid=3.5)
    for j in range(2):
        k=432+53*j
        x=771+32*j
        skin('Outwash  |  slotted fin',cf,[[(x+6,953,k),(x+14,959,k+3),(864+22*j,958,k+16),(885+22*j,942,k+19)],
                [(x-3,936,k-5),(x+6,934,k-3),(852+21*j,929,k+9),(873+19*j,922,k+12)],
                [(x,886,k-8),(x+12,876,k-7),(848+21*j,882,k+2),(864+17*j,883,k+5)]],3,4,face=Z,solid=7,bevel=1.8)
    # Deep tyre liner, continued into the side sill.
    inner=[]
    for a in lin(detail(72,46),rad(-29),rad(205)):
        dur=sin(a)
        inner.append([(FX+r*cos(a),y,FZ+r*sin(a)) for r,y in [(357+14*max(0.,dur)**3,932),(366+9*max(0.,dur)**3,915),(379,841),(379,679),(371,622)]])
    patch('Arch liner  |  front',lining,inner,face=-Z,solid=3.4)
    out=[V(r[-1]) for r in inner]
    patch('Inner arch  |  end',lining,[out,[V((mix(FX,p.x,.52),p.y,mix(FZ,p.z,.46))) for p in out]],face=Y,solid=3)
    # Central vertical pylons, flared where they join the splitter.
    levels=[
      [(190,473,149),(168,491,149),(165,533,149),(188,556,149),(284,586,149),(482,604,149),(526,474,149),(313,465,149)],
      [(173,467,171),(158,489,171),(156,537,171),(183,562,171),(283,594,171),(475,625,171),(513,459,171),(302,453,171)],
      [(147,459,258),(133,489,258),(136,534,258),(167,557,258),(252,586,258),(470,653,258),(485,451,258),(266,451,258)],
      [(140,453,322),(129,478,322),(131,517,322),(159,547,322),(229,600,322),(409,666,322),(445,447,322),(241,447,322)],
      [(137,451,347),(128,470,347),(130,511,347),(153,537,347),(217,612,347),(396,681,347),(437,444,347),(226,445,347)],
      [(138,452,372),(130,471,372),(135,506,372),(154,528,372),(206,605,366),(356,641,365),(408,441,361),(199,434,360)]]
    levels.append([(139,459,382),(133,473,382),(138,499,379),(151,521,376),(207,599,370),(356,638,368),(408,441,365),(194,433,365)])
    # Keep the aero post's leading edge taut by limiting the rounding near the intake.
    skin('Front  |  aero pylon',paint,levels,steps=4,cross=4,wrap=True,caps=True,flip=True,autosharp=.58,tension=.32)
    pipe('Pylon  |  break line',gasket,path(levels[-3],5,True,.32),1.19,7,True)
    # Carbon plinth contacting the floor.
    lower=[[V(p)+V((k,0,z)) for p in levels[0]] for z,k in [(-28,9),(-25,8),(-4,0),(0,0)]]
    skin('Pylon  |  foot',cf,lower,3,4,wrap=True,caps=True,flip=True,tension=.30,autosharp=.78)


def lights():
    # Ruled headlamp aperture: top / lower / outside boundaries follow the body panels.
    def eye(u,v,k=0):
        p=curve(eyeTop,u);b=curve(eyeBase,u)
        border=curve(eyeFlank,v*4/9)
        arc=border-lerp(eyeTop[-1],eyeBase[-1],v)
        bend=sin(pi*v)*sin(pi*u)
        base=p.lerp(b,v)+arc*u*u+V((15,-18,-4))*bend
        return base+V((-0.72,.69,.05))*k
    U=detail(64,40);W=detail(20,13)
    rows=[[eye(u,v,-7) for v in lin(W)] for u in lin(U,.002,1)]
    patch('Optics  |  carbon scoop',cf,rows,face=(-1,1,0),solid=5)
    # Black perimeter gasket, deep optical base, two sculpted shelves.
    for v in [0,1]:
        pipe('Headlight  |  edge',gasket,[eye(u,v,-1.65) for u in lin(U)],3.6,9)
    pipe('Headlight  |  outboard seal',gasket,[eye(1,v,-1.65) for v in lin(W)],4.2,9)
    patch('Optics  |  outboard return',black,[[eye(1,v,k) for k in (-33,-10,1)] for v in lin(W)],face=Y,solid=4)
    def strip(name,ma,u0,u1,f1,f2,k=0,th=2,n=40,cv=5,bow=0):
        r=[]
        for u in lin(n,u0,u1):
            a,b=f1(u),f2(u)
            r.append([eye(u,mix(a,b,t),k+bow*sin(pi*t)) for t in lin(cv)])
        return patch(name,ma,r,face=(-1,1,.32),solid=th,bevel=min(.8,th*.3))
    def topv(u):return .055+.105*ramp(u,.86,.982)
    def lowv(u):return .108+.245*ramp(u,.486,.857)+.033*exp(-((u-.881)/.074)**2)-.138*ramp(u,.913,.986)
    strip('Optics  |  high beam bezel',black,.363,.996,lambda u:0.,lambda u:lowv(u)+.064,-.1,11,42,9,1.8)
    strip('Optics  |  reflector',chrome,.445,.961,topv,lowv,2.,4.5)
    # Segmented LED modules. The outermost two are larger than the inboard optics.
    points=[.501,.552,.603,.654,.709,.768,.843,.951]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        def arc1(u):return topv(u)+.015+.02*abs((u-a)/(b-a)*2-1)**3
        def arc2(u):return lowv(u)-.028-.013*abs((u-a)/(b-a)*2-1)**3
        strip('Optics  |  projector cell %02d'%(i+1),darkmetal,a,b,topv,lowv,3.7,5,6,4,.6)
        strip('Optics  |  projector emitter %02d'%(i+1),projector,a+.005,b-.004,arc1,arc2,5.5,1.9,6,5,1.7)
        if HD:
            strip('Optics  |  glass collimator',glasslight,a+.001,b-.001,topv,lowv,6.5,0,6,6,5)
    strip('Optics  |  clear upper cover',glasslight,.38,.991,lambda u:.01,lambda u:lowv(u)+.041,7,0,50,9,7)
    # The lower DRL floats on its own carbon support.
    def Lv(u):
        return .711+.022*(u-.55)-.019*ramp(u,.14,.43)+.023*ramp(u,.76,.95)
    def Uv(u):
        return .835+.097*(1-ramp(u,.1,.42))-.021*ramp(u,.58,.91)
    strip('Optics  |  lower blade',cf,.024,.99,lambda u:.44+.04*u,lambda u:1.,1,9,60,9,11)
    strip('Optics  |  lower bezel',black,.101,.973,lambda u:Lv(u)-.027,lambda u:Uv(u)+.05,16,9,44,7,6.7)
    strip('Optics  |  DRL reflector',chrome,.348,.947,Lv,Uv,23,4,55,6,2)
    def rc(u):
        return .028*(1-ramp(u,.368,.388)+ramp(u,.91,.931))
    strip('Optics  |  DRL diffuser',led,.368,.93,lambda u:Lv(u)+.02+rc(u),lambda u:Uv(u)-.024-rc(u),25.1,2,60,6,2.4)
    strip('Optics  |  DRL lens',glasslight,.32,.963,lambda u:Lv(u)-.011,lambda u:Uv(u)+.02,26.5,0,50,9,5.6)
    for u in lin(5,.416,.874):
        a=[eye(u,Lv(u)+.002,25.4),eye(u,Lv(u)+.013,28),eye(u,Lv(u)+.052,29.2)]
        pipe('DRL  |  prism',led,a,1.7,7,steps=3)
    c=eye(.254,.712,22);d=norm((-.72,.69,.04))
    dot('Optics  |  fastener',nero,c,d,8.2,4,23,bevel=.7)
    dot('Optics  |  hex socket',gasket,c+d*2,d,5.2,2,6)
    # lower carbon mast
    skin('Air curtain  |  post',cf,[[(396,782,136),(390,799,136),(444,804,136),(622,805,136),(606,787,136),(463,773,136)],
       [(397,791,193),(392,819,193),(463,825,193),(647,822,193),(629,788,193),(471,782,193)],
       [(384,804,308),(388,825,308),(443,837,308),(686,865,308),(637,787,308),(445,783,308)],
       [(367,806,398),(374,840,398),(448,852,398),(704,885,402),(653,789,406),(453,768,400)]],6,4,wrap=True,caps=True,tension=.45,autosharp=.62)
    with section(parent='Active vane'+suffix(SIDE)):
        # Two cambered shelves on the same active assembly.
        for j in [0,1]:
            for span,lo,hi in [('inner',607+30*j,784),('outer',826+18*j,923)]:
                sections=[]
                for y in lin(9,lo,hi):
                    q=(y-548)/377;h=193+j*85+7*q+4*sin(pi*q)
                    x=307+135*q-26*sin(pi*q)
                    length=256-99*q
                    def xy(u,v):return (x+u*length,y+u*(1.-ramp(y,lo,hi))*21,h+u*(58+j*5)+v*1.07)
                    sections.append([xy(0,1),xy(.023,8),xy(.16,12),xy(.48,13),xy(.95,5),xy(1,0),xy(.96,-5),xy(.54,-5),xy(.18,-5),xy(.02,-3)])
                skin('Active  |  front blade '+str(j+1)+' · '+span,blue,sections,2,3,wrap=True,caps=True,tension=.21,autosharp=.69)
            radz=212+j*82
            cylinder('Vane  |  spar',nero,(474,632+j*24,radz),(474,910,radz),5.2,14,.7)
            beam('Vane  |  arm',darkmetal,(478,719,radz),(398,719,236),7.4,8.1,1.66,Y)
        cylinder('Vane  |  common bearing',cavity,(398,594,236),(398,803,236),5.2,18,1.35)
    skin('Front duct  |  inner wall',trim,[[(431,508,146),(592,507,146),(815,562,146)],[(421,520,273),(632,521,271),(849,568,281)],[(418,548,451),(643,567,470),(874,561,469)]],4,4,face=Y,solid=3)
    # close toward the wheelhouse, leaving the outside slot open
    skin('Front duct  |  outwash floor',satin,[[(412,520,140),(570,526,144),(760,530,145)],[(460,693,139),(611,692,136),(815,699,139)],[(531,906,144),(653,892,146),(862,860,150)]],3,4,face=Z,solid=5)
    skin('Front duct  |  core shadow',cavity,[[(662,505,140),(719,697,141),(797,904,151)],[(679,522,329),(703,705,337),(779,829,352)],[(612,511,542),(665,661,561),(759,839,543)]],5,4,face=-X,solid=6)

def frontfloor():
    outline=[(0,0,115),(4,245,115),(16,378,115),(14,446,115),(24,483,115),(86,622,115),(171,784,115),
             (223,866,115),(266,923,115),(326,957,115),(399,970,115),(566,974.67,115),(792,972,115),
             (842,961,115),(858,899,115),(844,780,115),(789,632,115),(875,557,115),(1276,502,115),(1276,0,115)]
    poly=path(outline,5,tension=.23)
    poly[0].x=0
    vs=poly+[reflect(p) for p in poly[-2:0:-1]]
    for v in vs:v.x=max(v.x,0)
    extrude('Splitter  |  main plane',cf,vs,Z*24,6,nbev=5)
    half=[V((max(p.x,0)+4.1,p.y,130)) for p in poly[:66]]
    pipe('Splitter  |  rolled edge',satin,both(half),4.1,10)
    for s in [-1,1]:
        with section(side=s):
            fender()
            lights()
            # shroud for the back of the headlamp
            inner=[curve(eyeTop,t) for t in lin(34)]
            patch('Lamp  |  shroud',trim,[inner,[p+V((65,-42,-14)) for p in inner],[p+V((130,-77,-71)) for p in inner]],face=-Z,solid=3)
            skin('Front sill  |  lip',satin,[[(284,863,137),(389,917,140),(632,919,140),(796,900,136)],
                    [(291,907,141),(391,953,147),(658,963,151),(818,951,146)],
                    [(313,943,139),(416,973,139),(660,977,139),(817,963,139)]],3,5,face=Z,solid=9,bevel=2)
    # Inner cooling core, radiator fins and a real hexagonal screen.
    core=rotation('Y',19)
    box('Radiator  |  core',cavity,(637,0,342),(105,1140,451),25,core)
    b=Batch()
    for i in range(-54,55):
        b.add(*boxdata((538,i*9,297),(9,2.25,329),core))
    b.done('Radiator  |  fins',grille,smooth=False)
    hexscreen('Radiator  |  stone guard',grille,lambda u,v,d:(457+.32*(v-290)+d,u,v),(-485,485,146,462),detail(13,19),1.3,4)
    for y in [-398,0,398]:
        beam('Radiator  |  alloy stay',trim,(390,y,139),(473,y,430),9,12,2)
    # Crimped core headers, retained grille and two triangular head plates.
    # The screen is mounted forward of the fins, flush with the carbon duct.
    for h in [148,453]:
        x=457+.32*(h-290)
        beam('Radiator  |  stone guard border',trim,(x,-490,h),(x,490,h),11,12,1.7,X)
        box('Radiator  |  header',trim,(x+98,0,h),(48,994,18),4.5,core)
        addbolts('Radiator  |  rivets',nero,[(x-5,y,h) for y in lin(12,-462,462)],-X,3.2,3.3,7)
        for y in [-397,0,397]:
            beam('Radiator  |  tab',darkmetal,(x-6,y,h),(x+83,y,h-6),17,7,2,Y)
    for s in (-1,1):
        y=s*490
        beam('Radiator  |  surround',trim,(411,y,146),(512,y,458),20,12,2,Y)
        c=V((556,y,302));u=core@Z;v=core@X
        box('Radiator  |  side tank',darkmetal,c,(73,32,346),8,core)
        for k in [-143,112]:
            beam('Radiator  |  support shoe',nero,c+u*k-X*107,c+u*k+X*121,19,13,3,Y)
            dot('Radiator  |  locknut',darkmetal,c+u*k-X*96+Y*s*12,Y,5.,7.44,6)
        for k in lin(17,-151,150):
            box('Radiator  |  crimp',trim,c+u*k-v*34,(11,35,5),1.25,core)
        for k in [-158,158]:
            dot('Radiator  |  service plug',bolt,c+u*k+Y*s*16,Y,8.,8.1,6,bevel=.7)
        # The core and stays tie back into the lower crash carrier.
        beam('Radiator  |  lower isolator',trim,c-u*147+v*9,(703,s*451,219),33,27,7,Y)
        beam('Radiator  |  attachment',nero,c+u*165,(769,s*491,413),37,29,7,Y)
    # Floor fasteners recessed in the exposed carbon.
    pts=[(29,0,139)]
    for s in [-1,1]:
        pts.extend([(36,s*337,139),(109,s*607,139),(256,s*861,139),(518,s*961,139)])
    addbolts('Splitter  |  flush rivets',darkmetal,pts,Z,4,1,12)
frontfloor()

