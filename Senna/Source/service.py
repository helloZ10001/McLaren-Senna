"""Access flaps. Hood and rear oil door pivot on separate transverse hinges.
Fuel and coolant lids pivot on their own inclined axes on the rear buttresses.
"""
prop('FrontService',0,1,0,'前检修盖 / Washer, brake fluid and charger access')
prop('OilService',0,1,0,'后检修盖 / Oil filler access')
prop('Fuel',0,1,0,'左侧盖 / Fuel filler')
prop('Coolant',0,1,0,'右侧盖 / Coolant reservoir')
move_control('Front service',(310,0,505),1,-93,'FrontService')
move_control('Rear service',(3932,0,890),1,80,'OilService')
def planarRings(center,ib,ob):
    """Match samples on two star-shaped loops. Preserve all corners from both."""
    c=V(center)
    def angular(out):
        return [atan2(p[1]-c.y,p[0]-c.x) for p in out]
    nodes=sorted(set(round(a,6) for a in angular(ib)+angular(ob)))
    vals=[t for i,t in enumerate(nodes) if (i==0 or t-nodes[i-1]>.0019)]
    if vals[0]+tau-vals[-1]<.0019:vals.pop()
    def radial(loop):
        ps=list(map(V,loop));points=[]
        for t in vals:
            u=V((cos(t),sin(t)));v=V((-sin(t),cos(t)))
            for a,b in zip(ps,ps[1:]+ps[:1]):
                h=V((a[0],a[1]))-c;g=V((b[0],b[1]))-c
                j=h.dot(v);k=g.dot(v)
                if j*k>0 or abs(j-k)<1.e-7:continue
                f=j/(j-k)
                if h.lerp(g,f).dot(u)>0:
                    points.append(a.lerp(b,f));break
            else:
                points.append(min(ps,key=lambda q:abs((atan2(q[1]-c.y,q[0]-c.x)-t+pi)%tau-pi)))
        return points
    return radial(ib),radial(ob)

def accessCap(label,c,n,r,ma,lever=True):
    n=norm(n);u,v,w=basis(n,X);c=V(c)
    ring(label+'  |  gasket',gasket,c-n*4,n,r*.6,r*1.18,18,32,2)
    dot(label+'  |  cap',ma,c+n*6,n,r,21,36,bevel=3.2)
    torus(label+'  |  rib',ma,c+n*15,n,r*.809,1.74,32,7)
    for a in ang(14):
        d=u*cos(a)+v*sin(a);s=n.cross(d)
        box(label+'  |  flute',ma,c+r*.975*d+n*7,(5,7,16),1.6,rowframe(d,s))
    if lever:
        beam(label+'  |  grip',ma,c+u*r*.91+n*18,c-u*r*.91+n*18,19,12,4.75,v)
    return c+n*16.55
def frontBay(P,rows):
    row=loft(rows,6,1)
    with section(parent='Front service',sub='Service  |  Front lid'):
        top=row[:43]
        skin('Bonnet  |  central bridge',satin,top,steps=1,cross=1,face=Z,solid=8,bevel=2.33)
        for s in (-1,1):
            with section(side=s):
                pipe('Bonnet  |  seal',gasket,[r[-1]-Z*8-Y*3 for r in top],3.6,8)
                beam('Bonnet  |  hinge strap',nero,(311,40,497),(385,57,531),18,22,4,Y)
                addbolts('Bonnet  |  strap bolts',bolt,[(329,44,501),(371,56,520)],-Z,4,6,6,True)
        box('Bonnet  |  clasp',bolt,(912,0,666),(24,31,28),5)
    skin('Bonnet  |  bridge tail',satin,row[42:],steps=1,cross=1,face=Z,solid=12,bevel=2)
    pipe('Bonnet  |  lid joint',gasket,[p-Z*2.7 for p in row[42]],2.55,8)
    with section(sub='Service  |  Wash · brake · charger'):
        # The washer and brake caps sit below the airfoil.
        stations=[(306,53,487),(350,74,508),(423,90,535),(477,99,549),(519,104,549),
                  (594,116,548),(658,123,558),(712,126,573),(806,128,596),(876,123,620),(949,121,663),(1000,111,678)]
        low=[]
        for x,w,h in stations:
            low.append(both([(x,0,h),(x,w*.59,h),(x,w*.82,h+3),(x,w*.97,h+6)]))
        skin('Service  |  charge port well',satin,low,4,4,face=Z,solid=6)
        for s in [-1,1]:
            with section(side=s):
                ledge=[r[-1] for r in row]
                datum=pchip([(x,z) for x,w,z in stations])
                patch('Bridge  |  closing flange',satin,[[p-V((1,2,7)),p-V((1,4,15)),V((p.x,p.y-12,min(datum(p.x)+7,p.z-22)))] for p in ledge],face=Y,solid=3)
                beam('Bonnet  |  hinge bracket',darkmetal,(318,58,498),(357,67,514),26,16,4,Y)
                addbolts('Bonnet  |  bay fasteners',bolt,[(484,71,554),(835,84,611)],Z,4,5,6)
        cylinder('Bonnet  |  pivot barrel',nero,(315,-51,502),(315,51,502),8.5,20,1.5)
        n=norm((-.10,0,1));v=n.cross(Y)
        q=accessCap('Washer',(578,0,551),n,35,blue,False)
        box('Washer  |  tab',blue,q+Y*38-Z*3,(17,21,6),2)
        pipe('Washer  |  pictogram',white,[q+Y*y+v*x+Z*.35 for x,y in [(-6,-10),(5,-16),(8,0),(5,16),(-6,10),(-4,0)]],.68,7,True,steps=2)
        for j in [-1,1]:pipe('Washer  |  jet',white,[q-v*4,q+v*10+Y*j*4,q+v*9+Y*j*8],.63,6,steps=3)
        capYellow=material('I08   |   Brake reservoir yellow','ffcf17',.15,.31)
        q=accessCap('Fluid',(729,0,579),n,31,capYellow,False)
        textobj('Fluid  |  embossing',trim,'DOT 4',q+Z*.37,Y,v,5.8,.34)
        dot('Service  |  locking socket',gasket,(484,-24,551),Z,16,9,20,bevel=1.7)
        dot('Service  |  locking socket bezel',bolt,(484,-24,556),Z,10,4.3,16)
        dot('Service  |  drive',trim,(484,-24,558),Z,5,2.6,6)
        box('Power  |  charger port',trim,(817,0,612),(70,80,58),9,rotation('Y',-15))
        box('Power  |  charger cap',nero,(788,0,616),(17,64,44),6,rotation('Y',-15))
        box('Power  |  charger tab',bolt,(779,0,622),(6,30,11),2)
        box('Service  |  catch',(gasket),(913,0,660),(46,57,25),6,rotation('Y',-19))


def buttressBay():
    # The filler cup is behind an actual opening in the CFRP quarter.
    fuel=SIDE<0
    name='Fuel' if fuel else 'Coolant'
    axis=norm(buttress(.157,.81)-buttress(.157,.127))
    un=norm(buttress(.45,.41)-buttress(.22,.41))
    pivot=buttress(.164,.446)-norm(axis.cross(un))*6.7
    with section(name='01  |  Controls · select SENNA'):
        lid=axis_control(name+' cover',signed(pivot),signed(axis),SIDE*83,name)
    q=rounded([(.145,.127),(.137,.812),(.305,.774),(.535,.631),(.603,.513),(.588,.202),(.545,.129)],
              [.027,.066,.15,.11,.061,.052,.036],7)
    outer=[(t,0) for t in lin(39,.005,1)]+[(1,v) for v in lin(21)[1:]]+[(t,1) for t in lin(39,1,.005)[1:]]+[(.005,v) for v in lin(21,1,0)[1:-1]]
    center=V((.362,.431))
    iris,frame=planarRings(center,q,outer)
    def area(q):return buttress(q.x,q.y)
    local=area(center)
    u=norm(buttress(.45,.41)-buttress(.22,.41))
    axis=norm(axis)
    normal=norm(axis.cross(u))
    v=norm(u.cross(normal))
    rows=[[area(a.lerp(b,f)) for a,b in zip(iris,frame)] for f in lin(detail(16,10))]
    patch('Quarter  |  flying buttress',satin,rows,wrap=True,face=Y,solid=6.2,bevel=1.26)
    pts=rows[0]
    pipe(name+'  |  weatherstrip',gasket,[p-normal*1.13 for p in pts],3.5,8,True)
    def outline(k,h):
        return [area(center.lerp(q,k))+normal*h for q in iris]
    with section(parent=lid):
        outerLid=[outline(f,h) for f,h in [(.91,-9.8),(.962,-5),(.965,-1),(.946,.86),(.88,1.76),(.79,2.12),(.56,2.32),(.24,2.5),(.009,2.6)]]
        patch(name+'  |  service lid',cf,outerLid,wrap=True,caps='end',face=Y,solid=3.25,bevel=.71)
        patch(name+'  |  reverse',trim,[outline(f,-9.) for f in [.93,.8,.5,.14]],wrap=True,caps='end',face=-Y,solid=3)
        for k in [-38,38]:
            p=pivot+axis*k
            beam(name+'  |  hinge arm',darkmetal,p,p+u*55-normal*8,12,9,2,axis)
            dot(name+'  |  hinge eye',nero,p,axis,6.22,24,20,bevel=.93)
        z=local+u*91
        box(name+'  |  latch',trim,z-normal*13,(18,12,21),3,rowframe(u,v))
        if fuel:
            ctr=local-normal*11
            plaquepts=rounded([ctr+u*x+v*y for x,y in [(-49,-23),(-49,23),(49,23),(49,-23)]],3)
            extrude('Fuel  |  tyre label',white,plaquepts,-normal*.66,.26)
            for i,t in enumerate(['McLAREN    SENNA','245/35 R19   |   315/30 R20','P ZERO   TROFEO R']):
                textobj('Fuel  |  decal',trim,t,ctr-v*(11-i*11)-normal*1.24,u,-v,3.62,.15,spacing=1.15)
    boxdepth=72 if fuel else 78
    patch(name+'  |  receiver',trim,[outline(1.01,-2),outline(1,-10),outline(.95,-15),outline(.91,-boxdepth+9),outline(.86,-boxdepth),outline(.21,-boxdepth)],wrap=True,caps='end',face=normal,solid=4,bevel=.92)
    cylinder(name+'  |  hinge pin',bolt,pivot-axis*63,pivot+axis*63,3.5,20,.63)
    for k in [-55,55]:
        pp=pivot+axis*k
        beam(name+'  |  hinge base',nero,pp-normal*3,pp+u*18-normal*54,11,13,2,axis)
    # Hardware on the backplate and the two different filler necks.
    c=local-normal*(boxdepth-8)+u*7
    addbolts(name+'  |  screws',bolt,[c+u*x+v*z for x,z in [(-72,37),(-69,-32),(72,-22),(65,24)]],normal,4,3.5,8,True)
    dot(name+'  |  release',darkmetal,local+u*95-normal*16,normal,8,26,16)
    if fuel:
        lathe('Fuel  |  socket',gasket,c,normal,[(-12,49),(3,51),(14,44),(20,38),(17,32),(5,34),(-5,24)],40)
        ferrule2=c+normal*15
        ring('Fuel  |  filler rim',alloy,ferrule2,normal,26,38,9,42,1.3)
        dot('Fuel  |  capless flap',darkmetal,ferrule2-normal*5,normal,26,5,44,bevel=1.)
        ring('Fuel  |  restrictor',nero,ferrule2-normal*2,normal,16,26,5,36,1.1)
        dot('Fuel  |  flap centre',bolt,ferrule2-normal*4,normal,16,6,28)
        plus=c+u*71+normal*7
        dot('Fuel  |  grade label',white,plus,normal,13,3,24)
        textobj('Fuel  |  grade',trim,'98',plus+normal*1.9,u,v,8.2,.3)
    else:
        accessCap('Coolant',c+normal*26,normal,37,blue,False)
        dot('Coolant  |  bottle',trim,c+normal*9,normal,43,28,36,bevel=5)
        tex=c+normal*43.1
        for off in [-4,0,4]:
            pipe('Coolant  |  symbol',ink,[tex+v*(1.08*sin(t*5)+off)+u*11*t for t in lin(18,-1,1)],.71,6)

def oilHatch(half):
    if SIDE!=1:return
    # Exact perimeter from the engine cover and the two painted rear spars.
    right=half[0]+[r[-1] for r in half[1:]]+half[-1][-2::-1]
    outer=right+[reflect(p) for p in right[-2:0:-1]]
    def hatch(x,y,d=0):return V((x,y,927.3-.222*(x-3732)-.00012*y*y+d))
    ring=rounded([(3764,-119),(3764,119),(3878,99),(3936,84),(3936,-84),(3878,-99)],17,7)
    c=V((3852,0))
    p=[hatch(x,y) for x,y in ring]
    holes,edge=planarRings(c,p,outer)
    patch('Deck  |  service collar',black,[[a.lerp(b,q) for a,b in zip(holes,edge)] for q in lin(12)],wrap=True,face=Z,solid=5,bevel=.81)
    ck=hatch(c.x,c.y);n=norm((.222,0,1))
    def boundary(scale,offset):
        return [lerp(ck,p,scale)+n*offset for p in holes]
    pipe('Oil  |  reveal',gasket,boundary(.995,-1),3.9,9,True)
    patch('Oil  |  well',satin,[boundary(s,h) for s,h in [(1.025,-2),(.998,-10),(.922,-19),(.885,-61),(.813,-68),(.29,-68)]],wrap=True,caps='end',face=Z,solid=4.33)
    with section(parent='Rear service'):
        patch('Deck  |  access cover',satin,[boundary(s,z) for s,z in [(.86,-9.3),(.95,-6.4),(.955,-1.25),(.941,1.5),(.868,3.9),(.63,4.48),(.36,4.95),(.04,5.1)]],wrap=True,caps='end',face=Z,solid=4.6,bevel=1.1)
        patch('Oil  |  cover underside',black,[boundary(s,-8.3) for s in [.90,.66,.35,.11]],wrap=True,caps='end',face=-Z,solid=4.1)
        p=ck-n*12
        box('Oil  |  spring latch',trim,p-X*64+Z*12,(22,17,19),4)
        dot('Oil  |  quarter turn',nero,(3786,0,920),n,11,7,28,bevel=1.76)
        dot('Oil  |  keyway',gasket,(3787,0,923.8),n,5,1.7,6)
    for s in [-1,1]:
        q=V((3932,55*s,890))
        dot('Oil  |  hinge barrel',darkmetal,q,Y,11,29,24,bevel=1.56)
        dot('Oil  |  pin',bolt,q,Y,6,35,16)
        beam('Oil  |  bracket',nero,q,q-X*34-Z*49,22,29,3,Y)
        with section(parent='Rear service'):
            beam('Oil  |  link',bolt,q,q-X*47+Z*2,15,9,3,Y)
    dot('Oil  |  inlet',trim,ck-n*57,n,46,24,44,bevel=4)
    q=accessCap('Oil',ck-n*43,n,37,nero,True)
    textobj('Oil  |  grade',white,'OIL',q+Y*18+n*.37,norm((1,0,-.222)),Y,6,.2)
    addbolts('Oil  |  well sockets',bolt,[ck+Y*61*s-n*56-X*47 for s in [-1,1]],n,r=5,h=6,m=8,washer=True)

