"""Longitudinal V8 installation, running gear and aero floor.
This is a visual model for look development, not a dimensioned engineering design.
"""
casting=material('M09   |   Cast aluminium','82878a',.774,.43)
grain(casting,650,.21,.43,[ (.18,'626064'),(.87,'989b9d') ])
magnesium=material('M10   |   Magnesium housing','605e5b',.65,.45)
grain(magnesium,590,.12,.32)
shield=material('M11   |   Embossed heat shield','b5b3ad',.87,.365)
grain(shield,450,.47,.58,rough=(.26,.43))
goldfoil=material('M12   |   Thermal foil','dbab52',.866,.38)
grain(goldfoil,235,.91,.51,rough=(.232,.478))
insulate=material('M13   |   Harness cloth','252429',.1,.625)
grain(insulate,1090,.096,.42)
hoserubber=material('R06   |   Hose EPDM','22242a',.04,.431)
grain(hoserubber,590,.21,.33)
bodycast=material('M14   |   Cast compressor','9b9d9b',.82,.347)
grain(bodycast,944,.15,.29)
copper=material('M15   |   Winding wire','bd673e',.83,.283)
redtag=material('R07   |   Ignition plug','b63516',.18,.34)
origin=V((3241,0,349))
def ferrule(name,c,d,r,h,mat=bolt,bead=0,clampbolt=False):
    d=norm(d);c=V(c)
    ring(name,mat,c,d,r*.855,r,h,detail(32,19),bevel=min(1.4,h*.18))
    if bead:
        for s in [-1,1]:
            torus(name+'  |  seal',mat,c+d*(s*h*.41),d,r,bead,detail(36,20),7)
    if clampbolt:
        u,v,z=basis(d,Z);q=c+u*r
        beam('Hose  |  clamp',bolt,q+v*10,q-v*10,8,9,3,u)
        cylinder('Hose  |  clamp screw',alloy,q+v*8,q+v*16,4.5,6,.3)
def joint(name,a,b,r,n=22,mat=darkmetal):
    d=norm(V(b)-V(a))
    cylinder(name+'  |  shaft',mat,a,b,r,n,1.)
    for k in [-1,1]:
        p=V(a) if k<0 else V(b)
        p-=d*8*k
        ferrule(name+'  |  sleeve',p,d,r*1.23,19,bolt,.92)
def bellows(label,c,n,r,h,count=6,mat=hoserubber):
    prof=[(-h/2,r*.84)]
    for i in range(count):
        prof.extend([(-h/2+(i+p)*h/count,q*r) for p,q in [(.10,.894),(.41,1),(.65,1),(.94,.9)]])
    prof.extend([(h/2,r*.85),(h/2,r*.727),(-h/2,r*.727)])
    lathe(label,mat,c,n,prof,detail(36,20),autosharp=.85)
def nutsring(name,c,n,R,count,r=5,h=5,mat=bolt):
    u,v,_=basis(n)
    addbolts(name,mat,ellipse(c,u*R,v*R,count),norm(n),r,h,6,HD)
def enginecore():
    # Sump, crankcase and two banks
    a=origin
    def P(x,y,z):return a+V((x,y,z))
    profile=[(-150,-100.5),(-157,-85),(-158,36),(-102,133),(0,153),(102,133),(158,36),(157,-85),(150,-100.5)]
    hull=rounded(profile,12)
    extrude('M840TR  |  crankcase',casting,[P(-234.7,y,z) for y,z in hull],X*480.4,6)
    box('M840TR  |  lower girdle',magnesium,P(0,0,-121.9),(533,287,42.8),6)
    box('M840TR  |  dry sump',darkmetal,P(3,0,-176.4),(520,257,61.2),10)
    box('M840TR  |  sump gasket',nero,P(3,0,-144.55),(519,260,2.5),.86)
    for q in lin(6,-90,90):
        box('Girdle  |  rib',magnesium,P(0,q,-207),(462,9,12),3.7)
    addbolts('Sump  |  tie bolts',bolt,[P(x,s*132,-149) for s in (-1,1) for x in lin(11,-256,256)],-Z,6,7,6)
    for s in [-1,1]:
        with section(side=s):
            # The two heads are staggered slightly along the crank.
            up=norm((0,1,1));side=up.cross(X)
            def B(x,y,z):return a+X*(x+s*12.5)+side*y+up*z
            rr=rowframe(X,side)
            for name,y,z,h,w,l,mat,b in [('Water jacket',0,163.35,134.5,204,474,magnesium,7),
                                      ('Head gasket',0,237.8,3.6,214,482,gasket,1.2),
                                      ('Cylinder head',0,275.8,72.4,220,482,casting,4),
                                      ('Cover gasket',0,313.5,3,219,483,trim,1.1),
                                      ('Cam cover',0,341.5,53,208,481,darkmetal,12),
                                      ('Ignition channel',-12,373,17,72,454,trim,7),
                                      ('Exhaust flange',115,266,60,23,457,bronze,5)]:
                x0=max(-l/2,-233.8-s*12.5);x1=l/2
                box('M840TR  |  '+name,mat,B((x0+x1)/2,y,z),(x1-x0,w,h),b,rr)
            for y in [-77,68]:
                cylinder('M840TR  |  cam tunnel',magnesium,B(-233-s*12.5,y,345),B(238,y,345),27,24,3)
                for x in [-212,-108,0,105,222]:
                    box('Cover  |  rib',casting,B(x,y,350),(10,61,28),3,rr)
                addbolts('Head  |  cover fasteners',alloy,[B(x,y,368) for x in lin(7,-213,224)],up,6,6,6,True)
            for x in [-213,-112,0,112,223]:
                box('Cylinder  |  casting rib',casting,B(x,106,167),(14,19,137),5,rr)
                addbolts('M840TR  |  exhaust studs',bolt,[B(x,132,y) for y in (244,287)],side,6,8,6)
            cable=[]
            for i,x in enumerate([-165,-55,55,165]):
                y=-9
                # Eight coil packs, plugs and their individual flying leads
                cylinder('Ignition  |  coil pack',nero,B(x,y,353),B(x,y,403),24,detail(24,14),2.7)
                box('Ignition  |  connector',trim,B(x-18,y+13,400),(51,30,21),5,rr)
                box('Ignition  |  latch',redtag,B(x-31,y+15,411),(16,15,4),1.2,rr)
                torus('Ignition  |  retainer',bolt,B(x,y,392),up,24.2,1.6,22,6)
                pipe('Ignition  |  pigtail',insulate,[B(x-40,y+11,399),B(x-59,y+34,416),B(x-40,y+52,419),B(x+1,y+66,402)],5.5,8,steps=4)
                cable.append(B(x+1,y+66,402))
                for yc in [-47,44]:
                    box('M840TR  |  keeper',nero,B(x,yc,368),(83,10,14),4,rr)
            cable.extend([B(240,52,389),B(259,37,350),B(276,-31,309),B(287,-89,300)])
            pipe('Ignition  |  loom',insulate,[B(-229,55,392)]+cable,9.5,10,steps=5)
            joint('Injection  |  rail',B(-233,-101,363),B(212,-101,363),12)
            for x in [-165,-55,55,165]:
                cylinder('Injection  |  union',bolt,B(x,-93,310),B(x,-101,369),10,8,1)
            port=B(197 if s==1 else -195,-68,374)
            dot('Service  |  cap base',casting,port,up,31,16,32,bevel=2)
            dot('Service  |  filler cap',nero,port+up*13,up,25,15,32,bevel=2.3)
            beam('Service  |  cap handle',trim,port+up*22-X*23,port+up*22+X*23,13,7,3,side)
            for point in [B(214,80,200),B(-215,80,203)]:
                beam('Engine  |  mount arm',magnesium,point,point+V((0,168,-91)),46,57,8,X)
                q=point+V((0,168,-91))
                dot('Engine  |  mount bush',rubber,q,Z,44,53,28,bevel=5)
                dot('Engine  |  mount washer',bolt,q+Z*26,Z,40,7,28)
                dot('Engine  |  mount pin',alloy,q+Z*33,Z,17,9,6)
    # Front belt drive with pulleys and compact alternator
    S=[(0,5,65),(-119,37,36),(-143,147,31),(-41,221,39),(86,191,42),(144,99,36)]
    belt=[]
    for i,(y,z,r) in enumerate(S):
        c=P(-282,y,z)
        dot('Auxiliary  |  pulley',darkmetal,c,X,r,38,40,bevel=2)
        dot('Auxiliary  |  pulley cap',magnesium,c-X*19,-X,r*.72,6,40,bevel=2)
        dot('Auxiliary  |  centre bolt',bolt,c-X*24,-X,r*.27,8,6)
        if i in (0,2,4):nutsring('Auxiliary  |  bolt circle',c-X*23,-X,r*.49,6,r*.079,4)
        for k in (-14,13):torus('Auxiliary  |  flange',bolt,c+k*X,X,r,2,32,6)
        for t in [-.35,0,.35]:
            d=atan2(z-104,y)+t
            belt.append(c+V((0,(r+1.5)*cos(d),(r+1.5)*sin(d))))
    patch('Auxiliary  |  drive belt',rubber,[[p-X*11,p+X*11] for p in path(belt,6,True)],closed=True,solid=3,off=0)
    alt=P(-179,222,-63)
    cylinder('Alternator  |  body',magnesium,alt-X*83,alt+X*56,61,40,6)
    for h in [-71,24]:
        ring('Alternator  |  frame',casting,alt+h*X,X,36,66,22,36,2)
    for p in ellipse(alt,Y*61,Z*61,18):
        beam('Alternator  |  cage',casting,p-X*65,p+X*34,9,9,1.5,p-alt)
    if HD:
        for t in lin(10,-55,17):
            torus('Alternator  |  coil',copper,alt+X*t,X,59,3.5,32,6)
def airintake():
    # The convex two-piece plenum and twin throttle bodies seen through the engine glazing.
    prof=pchip([(3001,49,815,770),(3023,75,843,748),(3086,90,861,736),
        (3170,97,879,735),(3290,105,894,732),(3390,134,897,730),(3431,139,884,731),(3474,122,852,730),(3504,87,819,747),(3515,56,793,762)])
    def p(x,q):
        w,h,b=prof(x);a=abs(q)
        return V((x,q*w,h-(h-b)*(.146*a*a+.07*a**8+.727*a**17)))
    for s in [-1,1]:
        with section(side=s):
            def rib(x,y,dy=0):
                return p(x,y/prof(x)[0])+Z*dy
            xx=lin(detail(66,33),3001,3515)
            rows=[]
            for x in xx:
                w,h,b=prof(x)
                rows.append([p(x,v) for v in lin(detail(26,15))]+[V((x,.85*w,b-11)),V((x,0,b-29))])
            patch('Induction  |  carbon plenum',cf,rows,face=Z,solid=4,bevel=1.3)
            for k,d in [(0,-1),(-1,1)]:
                ends=rows[k]
                centre=lerp(ends[0],ends[-1],.48)
                cap=[[lerp(q,centre,f)+X*(d*8*sin(f*1.57)) for q in ends] for f in lin(8,0,.999)]
                patch('Induction  |  plenum return',cf,cap,face=X*d,solid=2)
            if s==1:pipe('Induction  |  plenum spine',satin,[p(x,0)-Z*.5 for x in xx],4.4,10)
            for k in range(3):
                for x1,x2 in [(3032,3111),(3205,3476)]:
                    strip=[]
                    for x in lin(48,x1,x2):
                        strip.append([rib(x,33+k*6+(x-3154)*.028+v,1.05) for v in [-1.25,1.25]])
                    patch('Induction  |  silver inlay',alloy,strip,face=Z,solid=1.2)
            centre=rib(3157,39,3.4)
            txtu=norm((1,.026,.174))*s;txtv=norm((-.014,.99,-.15))*s
            textobj('Induction  |  capacity',alloy,'4.0  V8',centre,txtu,txtv,13,1.1,.14,1,1.19,.019)
            # Eight separate intake runners disappear below the two plenum shells.
            for x in [-165,-55,55,165]:
                x+=3241+12.5*s
                pipe('Induction  |  runner',satin,[(x,47,786),(x,76,745),(x,106,687),(x,148,649),(x,171,609)],33,detail(22,14),steps=5)
                ferrule('Runner  |  seal',(x,148,649),(0,1,-1),35,13,nero,1.24)
            d=norm((.267,1,.154))
            a=V((3414,104,818))
            u,v,n=basis(d,Z)
            lathe('Throttle  |  die casting',bodycast,a,n,[(-17,58),(-6,62),(4,65),(7,60),(49,60),(56,64),(62,64),(73,58),(74,52),(-17,49)],detail(52,29),autosharp=.67)
            for h in [-6,6,58,70]:
                torus('Throttle  |  shoulder',alloy,a+n*h,n,62,2.5,40,7)
            for t in ang(4,.53,tau+.53):
                q=a+u*cos(t)*58+v*sin(t)*58
                cylinder('Throttle  |  lug',casting,q-n*10,q+n*63,9.7,15,1.5)
                dot('Throttle  |  bolt',bolt,q-n*12,n,7,6,6,bevel=.67)
                dot('Throttle  |  cap',chrome,q+n*62,n,6,5,8)
            cylinder('Throttle  |  actuator',casting,a+n*31-v*37,a+n*31-v*91,29,28,2)
            dot('Throttle  |  cap',darkmetal,a+n*31-v*94,v,27,12,28,bevel=2.3)
            pipe('Induction  |  temperature lead',insulate,[a+n*30-v*99,(3534,185,792),(3564,229,739),(3570,242,676),(3482,271,641)],5.4,9,steps=5)


            # Large formed carbon charge ducts. Three swept ribs per side.
            guide=[(3431,155,827,55,56,0),(3449,207,833,61,65,-7),
                (3472,249,821,65,75,-21),(3461,299,803,69,89,-48),(3416,342,787,81,117,-65),
                (3345,373,770,98,132,-84),(3264,391,754,102,126,-100),
                (3181,423,713,93,114,-133),(3117,476,644,80,81,-153),(3092,490,548,67,69,-160)]
            gr=[V(t[0:3]) for t in guide];rows=[]
            for i,((x,y,z,w,h,turn),ctr) in enumerate(zip(guide,gr)):
                d=norm(gr[min(i+1,len(gr)-1)]-gr[max(i-1,0)])
                vv=norm(Z-d.dot(Z)*d)
                uu=vv.cross(d)
                rows.append(ellipse(ctr,uu*h,vv*w,detail(40,22),.817))
            duct=loft(rows,5,1,wrap=True)
            patch('Induction  |  charge duct',trim,duct,wrap=True,caps=True,flip=True)
            for j in [23,27,31]:
                pts=[]
                for t in lin(18,-.03,.49):
                    i=j+int(2.25*cos(pi*(t*2))+.5)
                    u=t*len(rows[0]);k=floor(u);m=k%len(rows[0])
                    a=lerp(duct[i][m],duct[i][(m+1)%len(rows[0])],u-k)
                    pts.append(a)
                pipe('Induction  |  strengthening bead',trim,pts,6.4,8)
            joint('Induction  |  rail',(3076,16,704),(3004,294,737),14,mat=bolt)
            pipe('Induction  |  air line',hoserubber,[(3408,185,820),(3354,194,864),(3228,161,863),(3124,133,819),(3020,224,789),(3003,379,757),(3015,414,708),(3071,420,643)],11,10,steps=5)
            for j in range(2):
                pipe('Injection  |  hardline',alloy,[(3502,93+j*29,727),(3527,95+j*29,740),(3508,152+j*26,775),(3342,161+j*27,782),
                    (3099,169+j*29,787),(3048,237+j*23,786),(3048,354+j*25,687),(3084,354+j*25,652)],5,9,steps=3)
            for x in [3091,3284,3378]:
                beam('Injection  |  keeper',darkmetal,(x,152,782),(x,205,782),12,12,2)
                dot('Injection  |  keeper bolt',bolt,(x,178,788),Z,3,3,6)
    # Thin metallic blanket over the rear of the cabin bulkhead.
    halves=[]
    for x,y,z in [(2880,461,666),(2890,472,835),(2945,451,925),(3032,385,972),(3085,293,985)]:
        halves.append(both([(x-34*q*q,y*q,z-44*q*q-16*q**6) for q in lin(18)]))
    skin('Thermal  |  bulkhead',goldfoil,halves,5,1,face=(1,0,-1),solid=5)
    pipe('Thermal  |  welt',satin,halves[-1],7,9)
    for k in [1,2,3]:
        addbolts('Thermal  |  studs',bolt,halves[k][2::8],X,5,4,8,True)
    for y in [-103,111]:
        pipe('Coolant  |  return',hoserubber,[(3057,y,959),(3054,y,894),(3022,y*1.43,851),(3025,y*1.92,798),(3078,y*2.03,738)],11,11,steps=5)
        ferrule('Coolant  |  union',(3056,y,917),Z,15.64,29,alloy,2)
    for s in (-1,1):
        with section(side=s):
            pipe('Coolant  |  rail',bolt,[(3506,111,677),(3534,92,686),(3522,41,700),(3532,0,700)],12.8,13,steps=4)
            pipe('Harness  |  main bundle',insulate,[(3509,47,673),(3538,130,681),(3554,295,630),(3510,372,515),(3412,411,447)],15.2,12,steps=6)
            for y in [91,195]:
                box('Harness  |  plug',trim,(3545,y,671-7*(y>100)),(43,21,25),3.84)
                box('Harness  |  lock',gold,(3566,y,674-7*(y>100)),(10,14,8),.87)


def turbo():
    # Four runners per side converge on a pair of scrolling turbine housings.
    c=V((3437,423,368))
    for i,x in enumerate([3076,3186,3296,3406]):
        x+=SIDE*12.5
        a=V((x,280,443))
        p0=a+V((.4,41,-28))
        end=V((3476+12*i,412,429))
        pts=[a,p0,(x+14,345+i*17,381+11*i),(x+34,377+i*17,349+12*i),(x+78,420+i*15,333+19*i),
             (max(x+95,3399),493,372+21*i),(3454,472,418+20*i),end]
        if i>=2:pts.pop(-4)
        pipe('Header  |  runner %02d'%(i+1),bronze,pts,21.8,detail(18,11),steps=detail(5,3))
        ferrule('Header  |  weld',p0,(0,1,-1),22.83,7,heat,.7)
        dot('Header  |  flange',magnesium,a,norm((0,1,-1)),32,13,21,bevel=2)
    for q in [(3073,404,675),(3348,194,839),(3087,490,548)]:
        l=11.83 if q[1]!=490 else 60
        ferrule('Induction  |  line coupling',q,(1,0,0) if q[1]==194 else Z,l,19,bolt,1.67,True)
    # The cover is intentionally open on its underside.
    h=[]
    for x,q in [(3030,.33),(3078,.68),(3211,.91),(3374,1),(3482,1),(3532,.92),(3573,.62)]:
        h.append([(x,299,473),(x,365,471+61*q),(x,465,432+89*q),(x,478+69*q,389+91*q),(x,478+86*q,345+48*q),(x,455+107*q,307),(x,435+96*q,298)])
    skin('Thermal  |  exhaust shroud',shield,h,4,5,face=Z,solid=2.7,bevel=.9)
    shroud_detail(h)
    for k in [0,-1]:pipe('Thermal  |  hem',shield,[V(r[k]) for r in h],3,8,steps=4)
    addbolts('Header  |  flange screws',darkmetal,[(x,352,531) for x in [3211,3317,3406]],norm((0,.14,1)),5,5,6,True)
    for j,m in enumerate([bodycast,magnesium]):
        sign=2*j-1;ctr=c+X*sign*57
        def pol(t,r,h=0):return ctr+V((h*sign,r*cos(t),r*sin(t)))
        lathe('Turbo  |  scroll back',m,ctr,X*sign,[(-34,22),(-31,75),(-24,81),(-10,83),(15,78),(29,61),(48,48),(58,45),(58,32),(-34,18)],44,autosharp=.68)
        rows=[]
        for a in lin(detail(46,27)):
            th=-pi*.67+tau*a;r=41+34*a
            tangent=V((0,-sin(th),cos(th)))
            rows.append(ellipse(pol(th,r,4),X*(13+20*a),V((0,cos(th),sin(th)))*(12+20*a),detail(17,12)))
        patch('Turbo  |  volute',m,rows,wrap=True,caps=True,flip=True)
        ferrule('Turbo  |  V-band',ctr+X*sign*46,X,52,9,alloy,2,True)
        torus('Turbo  |  clamp',alloy,ctr-X*sign*24,X,79,4.3,detail(46,24),8)
        nutsring('Turbo  |  housing bolts',ctr+X*sign*26,X*sign,65,8,5,5.5)
    ferrule('Turbo  |  oil gallery',c,X,44,77,magnesium,3)
    # Cast actuator, wastegate linkage, oil and water lines
    a=V((3440,497,330))
    dot('Turbo  |  actuator',casting,a,X,31,71,28,bevel=4)
    ferrule('Turbo  |  actuator seam',a+X*19,X,33,7,bolt,1.)
    joint('Turbo  |  actuator arm',a+X*20,a+X*98-Z*19,5)
    dot('Turbo  |  pivot',gold,a+X*99-Z*19,Y,9,25,8)
    pipe('Turbo  |  feed hose',hoserubber,[(3437,436,296),(3420,388,257),(3369,342,229),(3293,216,224),(3319,147,276)],10,10,steps=5)
    pipe('Turbo  |  coolant return',bolt,[(3437,425,318),(3437,399,282),(3383,328,269),(3273,240,261),(3254,153,239)],6,10,steps=5)
    pipe('Turbo  |  hardline',alloy,[(3499,496,325),(3428,542,337),(3351,521,367),(3293,477,401),(3288,427,394)],5,9,steps=5)
    # Intake route and intercooler plumbing
    pipe('Turbo  |  inlet',hoserubber,[(3338,423,368),(3246,423,377),(3159,435,449),(3123,479,511),(3092,490,548),(3097,490,583)],48,detail(29,15),steps=5)
    ferrule('Turbo  |  inlet band',(3280,423,375),X,50,18,bolt,1,True)
    pipe('Turbo  |  cold side',darkmetal,[(3350,379,328),(3334,421,271),(3244,432,247),(3099,451,272),(3063,547,342),(3089,607,431)],37,detail(22,13),steps=5)
    bellows('Turbo  |  coupler',(3300,428,258),norm((1,-.07,.18)),43,67,5,hoserubber)
    # Heat-tinted downpipe and welded canister.
    collector=[(3512,423,368),(3597,423,368),(3652,391,419),(3725,330,481),(3885,295,520),(4028,232,546),(4092,152,582)]
    pipe('Exhaust  |  downpipe',bronze,collector,49,detail(30,18),steps=5)
    ferrule('Exhaust  |  flange',collector[1],X,58,12,heat,2.2,True)
    a=V(collector[3]);b=V(collector[4]);d=norm(b-a)
    lathe('Exhaust  |  catalyst',heat,a,d,[(-20,49),(0,51),(19,81),(31,83),(138,83),(148,79),(171,51),(188,50),(188,46),(-20,46)],36,autosharp=.74)
    for h in [19,38,132,150]:
        torus('Exhaust  |  weld',bronze,a+d*h,d,81,2.9,36,8)
    aa=a+d*98+Z*70
    dot('Exhaust  |  sensor',alloy,aa,Z,14,36,8,bevel=1.3)
    pipe('Exhaust  |  lambda lead',insulate,[aa,aa+Z*53,(3849,335,683),(3693,347,706),(3601,314,631),(3529,300,636)],4,7,steps=5)

def transaxle():
    # A ribbed bellhousing, travelling into a compact rear gearbox.
    axis=V((3510,0,349))
    lathe('SSG  |  bellhousing',casting,axis,X,[(-10,153),(0,177),(23,178),(70,162),(120,158),(179,130),(197,131),(202,117),(227,119),(231,16),(5,16),(-1,63),(-10,65)],detail(62,34),autosharp=.58)
    for th in ang(17):
        u=V((0,sin(th),cos(th)))
        pts=[axis+X*x+u*r for x,r in [(6,182),(62,177),(158,149),(209,126),(190,106),(80,94),(6,137)]]
        extrude('SSG  |  radial web',casting,pts,X.cross(u)*7,1.44)
    for x,r in [(17,179),(114,161),(193,134)]:
        ring('SSG  |  rib',casting,axis+X*x,X,r-11,r+7,12,52,2)
        nutsring('SSG  |  assembly fasteners',axis+X*(x+6),X,r+2,14,6,7)
    shape=[(3677,113,199,478),(3711,141,193,501),(3812,165,176,511),(3884,173,179,512),(3942,155,187,488),(4057,123,219,457),(4157,108,247,453),(4198,91,291,410)]
    rows=[]
    for x,w,h,z in shape:
        rows.append(ellipse((x,0,(h+z)/2),Y*w,Z*(z-h)/2,detail(36,24),.57))
    skin('SSG  |  casing',magnesium,rows,5,1,wrap=True,caps=True,flip=True)
    for q in [-1,1]:
        with section(side=q):
            y=V((3884,0,340))
            lathe('SSG  |  differential',casting,y,Y,[(94,113),(125,138),(153,140),(167,127),(180,98),(193,84),(208,80),(214,74),(214,28),(93,28)],44,autosharp=.7)
            for th in ang(13):
                u=V((cos(th),0,sin(th)))
                beam('SSG  |  reinforcement',casting,y+Y*191+u*71,y+Y*155+u*141,10,12,2,X)
            nutsring('SSG  |  carrier studs',y+Y*183,Y,92,12,5.4,7)
            for z in [277,401,428]:
                pipe('SSG  |  longitudinal rib',casting,[(3680,104,z),(3712,126,z),(3812,155,z),(3884,162,z),(3942,146,z),(4057,115,z),(4131,93,z)],6.8,8,steps=3)
            box('SSG  |  cradle',casting,(4080,117,327),(123,46,170),14)
            for z in lin(5,273,387):
                box('SSG  |  mounting fin',magnesium,(4083,146,z),(100,19,7),2)
            addbolts('SSG  |  mounts',bolt,[(x,159,z) for x in [4040,4122] for z in [273,385]],Y,6,9,6,True)
            pipe('SSG  |  cooler feed',hoserubber,[(4145,109,374),(4202,116,432),(4180,211,496),(4082,339,452),(3960,443,376),(3696,468,308),(3632,436,271),(3485,431,318)],11,10,steps=5)
            pipe('SSG  |  control loom',insulate,[(3603,151,329),(3658,205,316),(3825,209,218),(3926,209,227),(4129,162,308)],8,9,steps=5)
    for i in range(11):
        box('SSG  |  cooling fin',casting,(4015,-62+i*12,222),(203,6,28),2)
    dot('SSG  |  end plate',casting,(4199,0,347),X,72,25,32,bevel=3.5)
    nutsring('SSG  |  studs',(4212,0,347),X,59,8)
    # Compact muffler under the high-level outlets
    skin('Exhaust  |  silencer',heat,[ellipse((x,0,z),Y*w,norm((-.18,0,1))*h,detail(41,25),.67) for x,z,w,h in [(4029,606,166,41),(4054,615,222,94),(4143,609,235,108),(4220,603,209,81),(4265,608,150,55)]],4,1,wrap=True,caps=True,flip=True)
    for x,z,w,h in [(4057,615,222,91),(4176,606,229,99)]:
        pipe('Exhaust  |  silencer seam',bronze,ellipse((x,0,z),Y*w,norm((-.18,0,1))*h,49,.67),3.5,8,True)
    for y in [-61,0,61]:
        dx=-56 if y else 76
        a=V((4350+dx,y,758.2-.344*dx))
        n=norm((.344,0,1))
        rise=path([(4185,y*1.6,571),(4258 if not y else 4232,y*1.3,593),a-n*92,a-n*56],6)
        patch('Exhaust  |  riser',heat,hose_rows(rise,49,28),wrap=True,flip=True,solid=3.7)
        ferrule('Exhaust  |  band',a-n*66,n,53,13,bronze,1.6)

with section(sub='V8  |  M840TR · installation'):
    motor=empty('M840TR',origin,ROOT)
    with section(parent=motor):
        with section(sub='V8  |  Block · heads · ignition'):enginecore()
        with section(sub='V8  |  Induction · fuelling'):airintake()
        run('bay_detail')
        for s in (-1,1):
            with section(side=s,sub='V8  |  Turbos · manifolds'):turbo()
        with section(sub='V8  |  7-speed SSG · exhaust'):transaxle()


run('powertrain')
with section(sub='V8  |  Machined casings',parent=motor):run('block')
run('rcc_detail')
def springunit(name,a,b):
    a,b=V(a),V(b)
    n=norm(b-a);u,v,n=basis(n,X);L=(b-a).length
    joint(name+'  |  telescopic shaft',a,b,13.4,24,chrome)
    lathe(name+'  |  hydraulic body',nero,a,n,[(s,r) for s,r in [(18,22),(24,27),(40,28),(45,32),(61,32),(65,30),(L*.54,30),(L*.566,24),(L*.61,21),(L*.62,15),(19,12)]],30,autosharp=.59)
    bellows(name+'  |  bump stop',a+n*(L*.73),n,23,L*.285,7)
    for h in [52,L-52]:
        dot(name+'  |  spring perch',darkmetal,a+n*h,n,48,12,32,bevel=2)
        torus(name+'  |  retainer',bolt,a+n*h,n,42,6,36,8)
    # Captive, progressively wound coil.
    def w(t):return t*6.74*tau
    def rise(t):
        return (t-.106*sin(t*tau))*(L-110)+55
    pipe(name+'  |  coil',nero,[a+n*rise(t)+39*(u*cos(w(t))+v*sin(w(t))) for t in lin(detail(181,110))],7.5,detail(11,7))
    for h in [34,66,78,86]:
        ring(name+'  |  adjuster',gold,a+n*h,n,26,33,5,32,.6)
    q=b-n*28
    ferrule(name+'  |  top hat',q,n,37,17,bolt,2.5)
    for p in (a,b):
        dot(name+'  |  eye',casting,p,X,27,53,20,bevel=4)
        dot(name+'  |  bush',gasket,p,X,18,56,24)
        dot(name+'  |  bolt',alloy,p,X,11,71,6,bevel=.92)
    joint(name+'  |  accumulator',a+u*68+n*37,a+u*68+n*162,24,28,blue)
    pipe(name+'  |  hydraulic hose',rubber,[a+u*68+n*167,a+u*62+n*204,a+u*25+n*210,a+n*171],6.9,9,steps=4)
    pressure_hardware(a,n,u,v,L)
    for t in (53,136):
        beam(name+'  |  bracket',bolt,a+n*t,a+n*t+u*68,19,19,2.1,n)
LINK_GEOM={}
def corner(front):
    x,y,z=(FX,827,FZ) if front else (RX,809,RZ)
    mark=('.F' if front else '.R')+suffix(SIDE)
    sign=1 if front else -1
    c=V((x,y,z))
    def P(i,j,k):return c+V((i,j-y,k))
    def A(i,j,k):return P(i*sign,j,k)
    travel=39. if front else 30.
    lower_angle=SIDE*math.asin(travel/(761.-312.))
    def rig(name,start,origin,sweep,ax=X,*damper):
        parts=[ob for ob in CURRENT.objects if ob not in start and ob.type in ('MESH','FONT') and not ob.name.startswith(('Subframe  |','Lines  |'))]
        LINK_GEOM['RCC II · '+name+mark]=(parts,signed(origin),ax,sweep,*damper)
    high=P(-13,748,132)
    low=P(11,761,-117)
    with section(parent='Upright'+mark):
        # A substantial, tapered, vertically split upright
        rows=[]
        for i,j,k,w,d in [(10,759,-140,27,18),(10,770,-105,30,23),(1,787,-64,39,36),(0,793,0,46,36),(-12,767,78,38,23),(-17,748,129,27,19),(-18,746,144,23,14)]:
            rows.append(ellipse(P(i,j,k),X*w,Y*d,18,.58))
        skin('Knuckle  |  upright',casting,rows,5,1,wrap=True,caps=True,flip=True)
        y1=821 if front else 838
        cylinder('Knuckle  |  bearing',casting,P(0,764,0),P(0,y1+16,0),73,40,5)
        end=887 if front else 904
        # A stepped spindle and register join the back of the bell to the bearing.
        lathe('Knuckle  |  spindle',bolt,P(0,y1,0),Y,
              [(7,59),(16,69),(21,68),(25,51),(end-y1+1.,51),(end-y1+1.42,39),(end-y1+1.42,18.3),(7,18.3)],detail(56,32),autosharp=.57)
        lathe('Knuckle  |  bearing dust cap',gasket,P(0,y1,0),Y,[(14.,68),(18,69),(20,63),(20,55),(14,55)],detail(54,32),autosharp=.57)
        ring('Knuckle  |  outer race',darkmetal,P(0,774,0),Y,45,79,22,40,2.5)
        nutsring('Knuckle  |  bearing studs',P(0,761,0),-Y,64,6,6,9)
        for i in [-1,1]:
            a=P(sign*23,787,i*52);b=P(sign*151,y1,i*63)
            beam('Knuckle  |  caliper lug',magnesium,a,b,41,27,7,Y)
            dot('Knuckle  |  caliper bolt',bolt,b-Y*15,-Y,13,12,6)
        beam('Knuckle  |  tie arm',magnesium,c-Y*48,A(-106,749,10),42,35,7,Z)
        for pt in (high,low):
            sphere('Knuckle  |  ball joint',magnesium,pt,(26,27,25),n=18,m=10)
            torus('Knuckle  |  dust seal',hoserubber,pt,Z,22,6,20,7)
    for q,(pivot,length,bearing,dy) in enumerate([(low,237,312,-117),(high,183,407,112)]):
        start=set(CURRENT.objects)
        for i in [-1,1]:
            a=P(length*i-19,bearing,dy)
            h=36 if not q else 30
            mid=lerp(a,pivot,.43)+V((i*31,0,4 if not q else -15))
            # Ribbed forged wishbone with outboard ball joint.
            rows=[]
            for t,width in [(0,19),(.12,18),(.42,h*.66),(.8,h*.84),(1,21)]:
                tang=norm(pivot-a);along=norm(Z.cross(tang))
                row=ellipse(bez([a,mid,pivot],t),along*width,Z*(h*.42+1.),16,.63)
                rows.append(row)
            skin('Wishbone  |  arm',magnesium,rows,4,1,wrap=True,caps=True,flip=True)
            edge=[bez([a,mid,pivot],t)+Z*(h*.42) for t in lin(9,.13,.89)]
            pipe('Wishbone  |  forging seam',casting,edge,3.3,6)
            dot('Wishbone  |  pin bearing',casting,a,X,25,68,24,bevel=4.6)
            dot('Wishbone  |  elastomer bush',gasket,a,X,19,73,24)
            dot('Wishbone  |  thru bolt',bolt,a,X,10,91,6,bevel=.95)
            ear_kit(a)
            for k in [-39,39]:
                box('Subframe  |  pivot ear',magnesium,a+X*k-Y*16,(8,88,62),3.3)
        dot('Wishbone  |  joint cup',casting,pivot,Z,30.5,28,24,bevel=4)
        dot('Wishbone  |  lock nut',bolt,pivot+Z*(20 if q else -20),Z,14,13,6,bevel=.73)
        rig('upper' if q else 'lower',start,P(0,bearing,dy),SIDE*math.asin(travel/(pivot.y-bearing)))
    start=set(CURRENT.objects)
    B0=A(90,458,271);F0=A(48,659,-110)
    springunit('RCC II',F0,B0)
    rest=signed(F0)-signed(B0)
    piv=signed(P(0,312,-117))
    # Project the arc traced by the lower eye into a short polynomial
    # for the damper axis and compression. These are plain driver values.
    samples=[]
    # Represent the rotation around a fixed cyclic basis. This keeps each
    # driven component away from the 0/1 thresholds of a Blender F-Curve.
    arm=np.array(signed(F0)-piv,dtype='d')
    fixed=np.array(piv-signed(B0),dtype='d')
    initial=arm+fixed
    L0=np.linalg.norm(initial)
    direction=initial/L0
    for f in lin(16):
        co,si=cos(f*lower_angle),sin(f*lower_angle)
        post=fixed+[arm[0],arm[1]*co-arm[2]*si,arm[1]*si+arm[2]*co]
        L1=np.linalg.norm(post)
        a=post/L1
        # Quaternion taking the unit initial axis to the instantaneous one.
        quat=np.r_[1+direction@a,np.cross(direction,a)]
        quat/=np.linalg.norm(quat)
        w0,x0,y0,z0=quat
        rotated=.5*np.array([w0-x0-y0-z0,w0+x0+y0-z0,w0-x0+y0+z0,w0+x0-y0+z0])
        samples.append((*rotated,L1/L0))
    coeff=np.polynomial.polynomial.polyfit(lin(16),samples,3)
    coeff[0]=[.5,.5,.5,.5,1.]
    rig('damper',start,B0,0.,None,rest.to_track_quat('Z','Y'),coeff)
    start=set(CURRENT.objects)
    beam('RCC II  |  mounting fork',magnesium,A(34,617,-113),A(54,661,-108),42,41,7)
    rig('fork',start,P(0,312,-117),lower_angle)
    sta=A(90,458,271)
    box('RCC II  |  tower',darkmetal,sta-Y*11,(123,82,69),17,rotation('X',28))
    dot('RCC II  |  tower cap',bolt,sta+Z*33,Z,38,14,36,bevel=2)
    nutsring('RCC II  |  mounting studs',sta+Z*42,Z,30,4,6,5)
    start=set(CURRENT.objects)
    joint('Steering  |  tie rod',A(-129,381,17),A(-106,749,10),10)
    bellows('Steering  |  boot',A(-112,464,16),Y,24,120,9)
    dot('Steering  |  tie rod end',casting,A(-106,749,10),Z,19,42,20,bevel=3)
    addbolts('Steering  |  nut',bolt,[A(-106,749,33)],Z,11,10,6,True)
    rig('tie rod',start,A(-129,381,17),SIDE*math.asin(travel/(749.-381.)))
    start=set(CURRENT.objects)
    flex_lines(A,front)
    rig('hoses',start,A(118,398,144),SIDE*math.asin(travel/(809.-398.)))
    if not front:
        start=set(CURRENT.objects)
        # Halfshaft, CV joints and flexible boots connect the rear transaxle to the wheel.
        joint('Drive  |  halfshaft',P(0,178,0),P(0,783,0),23,28,nero)
        for j,phase in [(242,1),(733,-1)]:
            dot('CV  |  joint',magnesium,P(0,j,0),Y,55,79,36,bevel=11)
            ring('CV  |  retainer',darkmetal,P(0,j-21*phase,0),Y,49,61,21,32,2)
            bellows('CV  |  gaiter',P(0,j+62*phase,0),Y,46,87,6)
            for w in [21,102]:torus('CV  |  band',alloy,P(0,j+w*phase,0),Y,40,2.5,32,6)
        rig('drive shaft',start,P(0,178,0),SIDE*math.asin(travel/(783.-178.)))
with section(sub='Running gear  |  RCC II · wishbones'):
    running=empty('Suspension',CENTER,ROOT)
    for s in [-1,1]:
        for front in [True,False]:
            with section(side=s,parent=running,sub='RCC II'+('.F' if front else '.R')+suffix(s)):corner(front)


def frames():
    box('Subframe  |  front crash carrier',magnesium,(800,0,344),(86,1202,91),12)
    box('Subframe  |  front cross brace',magnesium,(1037,0,207),(123,826,74),9)
    box('Subframe  |  front axle support',magnesium,(1417,0,202),(136,835,81),12.6)
    box('Subframe  |  firewall reinforcement',satin,(1312,0,427),(99,729,481),40)
    # The slender beams define the two subframes for the running gear view.
    for s in [-1,1]:
        with section(side=s):
            beam('Subframe  |  crash tube',casting,(767,466,343),(1130,427,384),84,91,9)
            beam('Subframe  |  front lower spar',magnesium,(796,446,357),(1097,323,208),56,67,6)
            beam('Subframe  |  front torque arm',casting,(1003,321,204),(1236,450,587),56,49,6)
            beam('Subframe  |  front tower brace',magnesium,(1116,389,385),(1311,459,583),58,49,7)
            beam('Subframe  |  front longitudinal',casting,(976,305,192),(1460,293,196),55,67,8)
            beam('Subframe  |  upper rail',casting,(949,399,435),(1462,389,435),47,52,6)
            beam('Subframe  |  T spar',satin,(1260,391,213),(1468,589,173),71,67,8)
            beam('Subframe  |  front mount',magnesium,(1295,432,505),(1431,375,205),49,33,6)
            beam('Subframe  |  rear lower spar',casting,(2850,346,213),(3547,312,231),54,84,7)
            beam('Subframe  |  rear cradle',magnesium,(3574,319,223),(4145,318,223),61,66,10)
            beam('Subframe  |  engine mount',casting,(3018,341,195),(3018,387,311),88,78,12)
            box('Subframe  |  engine support',magnesium,(3480,369,268),(87,196,54),7)
            beam('Subframe  |  inner stay',casting,(3492,323,233),(3640,394,439),52,53,8)
            beam('Subframe  |  damper brace',magnesium,(3658,384,422),(3792,448,615),63,49,8)
            beam('Subframe  |  upper fork',casting,(3627,399,446),(4078,395,447),46,44,8)
            beam('Subframe  |  outer brace',magnesium,(3788,451,609),(4107,313,243),45,52,8)
            beam('Subframe  |  tail support',casting,(4052,396,467),(4309,417,519),76,78,10)
            beam('Subframe  |  tail lower',magnesium,(4105,299,235),(4222,426,490),57,76,8)
            beam('Subframe  |  sill elbow',satin,(1467,579,176),(1569,597,186),65,66,8)
            beam('Subframe  |  side rail',satin,(1552,611,187),(2845,621,196),101,111,24)
            beam('Subframe  |  rear shear plate',cf,(2772,613,196),(3112,355,202),89,94,17)
            pipe('Bay  |  top brace',satin,[(2810,523,773),(3018,548,793),(3376,532,769),(3719,469,716),(4085,393,633)],29,14,steps=5)
            joint('Bay  |  diagonal',(4034,403,639),(4238,162,557),22,mat=magnesium)
            joint('Bay  |  tiebars',(3729,415,535),(3665,474,725),24,mat=casting)
            joint('Bay  |  cross stay',(4085,393,633),(3876,111,633),19,mat=magnesium)
            for p in [(1315,458,583),(3790,448,613),(4071,405,458)]:
                dot('Frame  |  mounting pad',casting,p,Z,58,26,30,bevel=6)
                nutsring('Frame  |  pad screws',V(p)+Z*14,Z,46,6,6)
            # Rack, steering bellows and pipes
            dot('Steering  |  rack tie',bolt,(1085,285,336),Y,23,241,26)
            dot('Steering  |  sliding rod',chrome,(1085,389,336),Y,14,115,24,bevel=1.5)
            ferrule('Steering  |  guide',V((1085,374,336)),Y,26.5,24.,darkmetal,1.47)
            if s==-1:
                cylinder('Steering  |  central rack',magnesium,(1085,-277,336),(1085,277,336),30.,34,3.2)
                cylinder('Steering  |  pinion housing',casting,(1085,213,336),(1182,240,407),42.,30,6.)
            joint('Steering  |  hydraulic supply',(1081,11,285),(1081,413,289),8)
            joint('Cooling  |  radiator strap',(640,523,260),(998,462,441),13)
            pipe('Cooling  |  return',hoserubber,[(678,492,288),(812,488,289),(1044,451,282),(1254,437,265),(1420,477,263),(1631,559,173),(2840,592,171),(3038,527,261),(3044,521,511)],15,10,steps=4)
            pipe('Cooling  |  supply',hoserubber,[(645,482,440),(753,524,452),(928,495,318),(1170,481,303),(1364,512,309),(1486,547,275),(1638,592,174),(2785,593,184),(3120,553,226),(3200,506,267)],18,11,steps=4)
            # Ducted side coolers and their vertical aluminium headers
            c=V((3192,656,526));axis=norm((.332,.935,-.12))
            v=norm(Z-axis*Z.dot(axis));u=v.cross(axis)
            p=lambda x,y,z=0:c+x*u+y*v+z*axis
            box('Cooling  |  side matrix',grille,c,(424,401,62),9,rowframe(u,v))
            for i in [-1,1]:
                box('Cooling  |  side tank',magnesium,p(i*211,0),(37,420,75),11,rowframe(u,v))
                box('Cooling  |  tank end',darkmetal,p(0,i*203),(401,21,68),5,rowframe(u,v))
                for j in [-1,1]:
                    dot('Cooling  |  cap',bolt,p(i*211,j*205),v,15,18,12,bevel=1.5)
            fins=Batch()
            for x in lin(detail(116,39),-192,192):
                fins.add(*boxdata(p(x,0,32),(1.2,383,5),rowframe(u,v)))
            fins.done('Cooling  |  side fins',darkmetal,smooth=False)
            for y in lin(8,-175,175):
                beam('Cooling  |  core tubes',nero,p(-198,y,34),p(198,y,34),5,6,.8,v)
            pipe('Turbo  |  intercooler inlet',hoserubber,[(3085,602,421),(3037,607,437),p(-211,-55,-52),p(-211,-55)],35,16,steps=4)
            pipe('Turbo  |  intercooler outlet',hoserubber,[p(211,71),p(211,71,-87),(3375,520,671),(3302,487,703)],37,16,steps=4)
    dot('Steering  |  rack housing',casting,(1085,0,335),Y,44,533,32,bevel=7)
    joint('Steering  |  upper column',(1855,-356,625),(1376,-356,452),22,mat=darkmetal)
    joint('Steering  |  lower column',(1376,-356,452),(1093,-248,333),19,mat=darkmetal)
    for p in [(1382,-358,455),(1110,-254,345)]:
        dot('Steering  |  U-joint',bolt,p,Y,32,60,20,bevel=7)
    box('Frame  |  rear lower beam',casting,(4143,0,227),(82,708,54),11)
    # Fan shrouds at the front of the car.
    for s in [-1,1]:
        with section(side=s):
            r=norm((1,0,-.32));u=Y;v=r.cross(u);ctr=V((733,277,343))
            ring('Cooling  |  fan duct',trim,ctr,r,149,163,93,48,4)
            dot('Cooling  |  fan motor',nero,ctr,r,49,115,28,bevel=9)
            for a in ang(9):
                rows=[]
                for t in lin(7):
                    rows.append([ctr+((34+114*t)*(u*cos(a+t*.46+b)+v*sin(a+t*.46+b)))+r*33*(b-.14) for b in lin(4,0,.38-.20*t)])
                patch('Cooling  |  impeller',trim,rows,face=r,solid=3.5)
            for a in ang(4):
                beam('Cooling  |  fan support',trim,ctr+r*49,ctr+r*49+(u*cos(a)+v*sin(a))*162,14,11,2,r)
with section(sub='Running gear  |  Frames · cooling'):
    frame=empty('Frame',CENTER,ROOT)
    with section(parent=frame):frames()


def underfloor():
    # Flat floor between the splitter and diffuser, with detachable service panels.
    def tray(name,half,h,t,m=satin):
        out=rounded(half[1:-1]+[(x,-y) for x,y in half[-2:0:-1]],24,5)
        extrude(name,m,[V((x,y,h)) for x,y in out],Z*t,min(t*.34,3.5))
    tray('Floor  |  front axle cover',[(850,0),(850,631),(875,645),(987,627),(1368,579),(1501,623),(1608,808),(1765,818),(1765,0)],121,19)
    tray('Floor  |  tub tray',[(1604,0),(1604,828),(2789,828),(3244,830),(3472,789),(3534,604),(3518,0)],122.4,16)
    tray('Floor  |  main bellypan',[(1601,0),(1601,569),(1672,619),(2793,615),(2925,505),(2925,0)],115.1,10.8,cf)
    tray('Floor  |  engine closeout',[(2930,0),(2930,508),(3160,558),(3498,540),(3566,439),(3543,0)],116.8,14,trim)
    # The leading skirt is continuous below the side scoops.
    for s in [-1,1]:
        with section(side=s):
            outline=[(1547,597),(1595,777),(1722,872),(2240,850),(3116,837),(3398,859),(3534,789),(3568,652),(3248,577),(2982,531),(2766,622),(1690,625)]
            extrude('Floor  |  edge strip',satin,[(p.x,p.y,118) for p in rounded(outline,23,5)],Z*17,3)
            runs=[[(1660,567),(1837,589),(2340,581),(2756,582),(2900,468)],[(1680,737),(2135,750),(2822,748),(3221,756),(3447,743)],[(931,586),(1136,565),(1420,565),(1574,604)]]
            for i,pts in enumerate(runs):
                h=[116.1,119.2,122.9][i]
                points=path([(x,y,h+1.4) for x,y in pts],5)
                pipe('Floor  |  bead',trim,points,2.1,7)
                holes=[p+V((0,-20,-2)) for p in points[1::2]]
                addbolts('Floor  |  fasteners',bolt,holes,-Z,4.4,1.35,8,True)
            for x in [1875,2352,2652]:
                c=V((x,494,116))
                ring('Floor  |  jack pad',trim,c,Z,18,39,2.,30,.6)
                dot('Floor  |  insert',darkmetal,c-Z*.4,Z,18,1.1,18)
            # Pair of triangular intake recesses with radiused carbon lips.
            def naca(x0,y0,h0,length,width):
                q=path([(0,0),(.068,.157),(.412,.31),(.693,.697),(.891,.973),(.965,1),(1,.85),(1.01,0)],5)
                half=[V((x0+length*x,y0+width*y,h0)) for x,y in q]
                rim=half+[V((p.x,2*y0-p.y,h0)) for p in half[-2:0:-1]]
                extrude('NACA  |  carbon lip',cf,rim,Z*3.5,.84)
                bed=[V((mix(x0+length*.57,p.x,.97),mix(y0,p.y,.91),h0-.36)) for p in rim]
                mesh('NACA  |  vent',cavity,bed,[tuple(range(len(bed)))],smooth=False,face=-Z)
                pipe('NACA  |  rolled edge',nero,[q+Z*.7 for q in rim],1.2,8,True)
                for i in range(-3,4):
                    beam('NACA  |  tooth',trim,(x0+.81*length,y0+i*width*.21,h0-.32),(x0+.982*length,y0+i*width*.21,h0-.32),1.5,1.2,.4,Y)
            naca(2917,658,116.9,339,63)
            naca(1242,381,118.4,260,54)
            # Drain access, ECS vents and front crash skid
            for x in [3060,3392]:
                c=V((x,429,117))
                dot('Floor  |  access hatch',cf,c,Z,51,2,40,bevel=.7)
                nutsring('Floor  |  hatch screws',c-Z,-Z,43,5,4,1.4)
            for k in range(8):
                x=3112+k*30
                beam('Floor  |  oil-cooler slot',cavity,(x,100,117),(x+38,307,117),19,3.2,1.4,X)
                beam('Floor  |  slot edge',darkmetal,(x+8,100,117.6),(x+46,306,117.6),4.2,4.1,1.5,X)
            for x,y in [(187,315),(426,811),(802,470),(1480,495),(1778,575),(2451,548),(2868,481),(3385,495)]:
                dot('Floor  |  pad',darkmetal,(x,y,118 if x<2900 else 119),Z,11,4.2,16)
    for x,w in [(1310,375),(1650,491),(2894,438),(2954,427),(3480,411)]:
        addbolts('Floor  |  screw row',bolt,[(x,y,(121 if x<1600 else 115.7 if x<2900 else 117.3)) for y in lin(8,-w,w)],-Z,4.5,1.8,6,True)
    for k in [-1,1]:
        beam('Floor  |  central strake',satin,(2240,k*73,118),(2895,k*78,118),12,6,2.8,Y)
with section(sub='Floor  |  Flat bottom · service covers'):underfloor()
if 'roof' in globals():run('monocage')
run('carriers')

