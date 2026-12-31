"""Active rear wing: double element, bespoke pressure/suction surfaces and top mounts."""
def afoil(y,flap=False):
    t=abs(y)/863
    dihedral=ramp(t,.376,.678)
    # planform with an upswept outer third, a compound curve, and a downturned tip
    front=4258-203*t**2.38
    back=4683+28*exp(-((t-.56)/.135)**2)-162*t**3.3
    root=1013+60*dihedral-16*t**5
    knee=mix(front,back,.694)
    if flap:
        law=[(-.005,10),(.011,21),(.073,26),(.213,29),(.514,44),(.85,72),(1,90),
             (1.006,85),(.90,69),(.741,49),(.515,23),(.28,6),(.09,0),(.018,2)]
        x0=knee-13;x1=back
        z0=root+59.266+8*dihedral
    else:
        law=[(0,5),(.011,17),(.047,23),(.137,23),(.32,22),(.54,25),(.80,36),(.97,53),(1,57),
             (1,51),(.83,27),(.62,7),(.42,-5),(.209,-11),(.091,-11),(.026,-6),(.004,0)]
        x0=front;x1=knee+17;z0=root
    return [(mix(x0,x1,u),y,z0+h) for u,h in law]
def airfoils():
    for flap in (False,True):
        rows=[afoil(y,flap) for y in lin(detail(110,68),-863,863)]
        skin('Airbrake  |  trailing flap' if flap else 'Airbrake  |  inverted main plane',cf,rows,1,detail(5,3),wrap=True,caps=True,tension=.14,flip=False,autosharp=.73)
    for s in (-1,1):
        with section(side=s):
            P=[(4050,1003),(4094,1088),(4144,1123),(4438,1176),(4492,1170),(4511,1144),(4512,1099),
               (4490,997),(4461,974),(4414,968),(4112,981),(4059,991)]
            outside=[V((x,871+.033*(z-1042),z)) for x,z in P]
            plate=skin('Wing  |  end plate',paint,[[p-Y*18 for p in outside],[p-Y*7 for p in outside],[p+Y*2 for p in outside],
                [V((4260,875,1056)).lerp(p,.969)+Y*4 for p in outside],[V((4260,875,1056)).lerp(p,.888)+Y*6 for p in outside],
                [V((4260,875,1056)).lerp(p,.58)+Y*7 for p in outside],[V((4260,875,1056)).lerp(p,.02)+Y*8 for p in outside]],3,5,wrap=True,caps=True,tension=.27,autosharp=.64)
            P2=[(4056,1004),(4094,1086),(4158,1116),(4418,1152),(4463,1137),(4468,1071),(4440,1003),
                (4405,988),(4324,978),(4287,955),(4124,971),(4059,984)]
            vs=[V((x,838+.032*(z-1042),z)) for x,z in path(P2,5,True,.21)]
            extrude('Wing  |  inner sail',satin,vs,Y*23,3.5)
            from mathutils.bvhtree import BVHTree
            mesh0=plate.data
            loc=plate.location*1000+ORIGINS[PARENT.name]
            surf=BVHTree.FromPolygons([signed(v.co*1000+loc) for v in mesh0.vertices],[tuple(f.vertices) for f in mesh0.polygons])
            def outer(q):
                pt=surf.ray_cast(V((q.x,925,q.z)),-Y)[0]
                return pt+Y*.18
            addbolts('End plate  |  screws',darkmetal,[outer(V(p)) for p in [(4091,875,1002),(4152,878,1090)]],Y,4.6,2.8,8)
            with section(sub='Wing  |  Senna Insignia'):
                senna_mark(V((4288,878,1063)),-X*SIDE*1.19,Z,113,white,outer,.45)
            for y0 in (367,754):
                pts=[afoil(y0,True)[k] for k in (0,3,6)]
                base=afoil(y0)[9]
                if y0<600:
                    poly=[(4393,1050),(4440,1057),(4503,1059),(4548,1070),(4555,1097),(4520,1103),(4483,1079),(4412,1071)]
                    extrude('Wing  |  element joiner',nero,[(x,y0-8,z) for x,z in poly],Y*16,3)
                else:
                    beam('Wing  |  element joiner',trim,V(base)-X*34,V(pts[0])+X*6,15,11,3,Y)
def swan():
    # Stationary pedestal. Flow section changes smoothly up to the bend.
    y=383.
    st=[(4137,390,819,94,45,0),(4140,390,854,82,37,0),(4150,389,902,71,29,0),
        (4160,387,985,58,24,9),(4171,385,1054,53,23,12),(4185,383,1091,47,23,28),
        (4203,382,1110,37,22,53),(4228,382,1119,27,20,74),(4242,382,1121,24,20,87),
        (4258,382,1120,23,19,94),(4274,382,1115,22,18,109),(4286,382,1108,22,18,129),
        (4294,382,1094,21,18,151),(4298,382,1082,19,17,169)]
    rows=[]
    for x,y,z,a,b,phi in st:
        axis=V((cos(rad(phi)),0,-sin(rad(phi))))
        rows.append(ellipse((x,y,z),axis*a,Y*b,detail(26,16),.77))
    skin('Wing  |  swan neck pylon',cf,rows,4,1,wrap=True,caps=True,flip=True,autosharp=.68)
    # Three-step plinth and exposed actuator, with machined trunnions.
    c=V((4146,390,834));u=norm((1,0,-.14));v=Y;n=u.cross(v)
    rows=[ellipse(c+n*d,u*a,v*b,40,.74) for a,b,d in [(160,99,-31),(154,98,-11),(151,93,3),(132,79,7),(106,60,12),(87,44,25),(82,40,44)]]
    skin('Wing  |  pedestal',satin,rows,3,1,wrap=True,caps=True,flip=True,autosharp=.67)
    axis=V((4298,382,1082))
    cylinder('Wing  |  pivot',darkmetal,axis-Y*32,axis+Y*32,19,40,2.3)
    for sign in (-1,1):
        a=axis+Y*sign*32
        dot('Wing  |  pivot lock',bolt,a,Y,12,4,16)
        dot('Wing  |  socket',black,a+Y*sign*2.5,Y,6,1.5,6)
    with section(parent='Air brake'):
        for sign in (-1,1):
            poly=[(4254,1032),(4256,1049),(4284,1090),(4292,1097),(4306,1096),(4331,1055),(4336,1036)]
            extrude('Wing  |  pivot ears',nero,[(x,382+sign*26-4,z) for x,z in poly],Y*8,2.6)
    for sign in (-1,1):
        pts=[c+u*72*sign+v*i*64+n*10 for i in (-1,1)]
        addbolts('Pylon  |  fixing',bolt,pts,n,6,3.5,8,True)
    # Hydraulic rod below the top skin
    p=V((4310,391,716));v=V((4219,390,835))
    cylinder('Wing  |  ram',darkmetal,p,lerp(p,v,.57),14,28,2)
    cylinder('Wing  |  actuator',chrome,lerp(p,v,.51),v,8,24,1)
    pipe('Wing  |  line',gasket,[(4316,394,680),(4338,385,716),(4307,383,749),(4294,391,756)],4.7,9,steps=5)
with section(parent='Air brake'):
    airfoils()
for s in (-1,1):
    with section(side=s):swan()

