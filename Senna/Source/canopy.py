"""Teardrop greenhouse, T-bar roof, roof intake and glass engine cover."""
# The centreline and the gutter do not have identical curvature or station offsets.
roofrail=pchip([(2075,552,1047,1126),(2158,549,1077,1144),(2270,542,1102,1162),
    (2420,532,1119,1174),(2570,519,1120,1174),(2750,494,1102,1160),(2930,467,1074,1124),
    (3130,427,1032,1078),(3330,381,982,1029),(3515,333,942,982),(3660,272,919,946),(3732,190,904,927)])
def roof(s,q):
    w,e,h=roofrail(s)
    arch=abs(q)
    dx=71*(1-ramp(s,2075,2480))-16*ramp(s,2450,2750)-102*ramp(s,2950,3732)
    x=s+dx*arch**2.5
    return V((x,w*q,mix(h,e,.72*arch*arch+.28*arch**4)))
def gutter(s):return roof(s,1)
def windBase(q):
    x=1117+298*abs(q)**2.38
    y=q*(759-12.4*q*q)
    return V((x,y,720+31*abs(q)**2.25))
def wind(t,q):
    # Convex in both directions, with a wider, more rounded lower corner.
    a,b=windBase(q),roof(2075,q)
    p=lerp(a,b,t)
    p.x-=25*sin(pi*t)*(1-q*q)
    p.y+=q*(22-7*q*q)*sin(pi*t)
    p.z+=(23-14*abs(q)**2)*sin(pi*t)
    return p
def windscreens():
    # Scuttle and wiper pocket between the front diffuser outlet and the windshield.
    if 'surround' in globals():
        qlist=lin(58,-1,1)
        def cowlFront(u):
            outer=surround(1,lipScale)
            x=outer.x-335*(1-u*u)
            return V((x,outer.y*u,hoodpoint(x,outer.y*u).z-1.5+17*(1-u*u)))
        rows=[]
        for u in qlist:
            a,b=cowlFront(u),windBase(u)
            d=1-u**4
            rows.append([a-Z*2,lerp(a,b,.17)-Z*(11*d+2),lerp(a,b,.72)-Z*(19*d+2),b-Z*1])
        patch('Scuttle  |  recessed tray',satin,rows,face=Z,solid=3.4)
        pipe('Scuttle  |  seal',[gasket][0],[windBase(u) for u in qlist],5,9)
    # Frit printed on the two laminated curved panes as an actual opaque perimeter.
    def bottom(q):return .065+.064*abs(q)**9
    def upper(q):return .964-.041*abs(q)**9
    def field(a,b,n,m,lower,higher):
        return [[wind(mix(lower(q),higher(q),t),q) for q in lin(n,a,b)] for t in lin(m)]
    uw=detail(86,50);tw=detail(43,25)
    patch('Screen  |  laminated glass',glassfront,field(-.964,.964,uw,tw,bottom,upper),face=(-1,0,1))
    patch('Screen  |  bottom mask',black,field(-.964,.964,uw,8,lambda q:0,bottom),face=(-1,0,1),solid=3)
    patch('Screen  |  sun band',black,field(-.964,.964,uw,6,upper,lambda q:1),face=(-1,0,1),solid=3)
    for s in [-1,1]:
        with section(side=s):
            patch('Screen  |  side mask',black,field(.964,1,6,tw,lambda q:0,lambda q:1),face=(-1,1,1),solid=3)
            pipe('Screen  |  seal',gasket,[wind(t,1) for t in lin(44)],3,9)
    # Dotted gradient in the ceramic edge.
    if HD:
        dots=Batch()
        for j in [0,1,2]:
            for q in lin(261,-.938,.938):
                r=1.82-.41*j
                p=wind(bottom(q)+.006+.006*j,q)
                side=norm((0,1,-.18*q));normal=norm((-.48,.34*q,1))
                u,v,w=basis(normal,side)
                pts=ellipse(p+w*.48,u*r,v*r,7)
                dots.add(pts,[tuple(range(7))])
        dots.done('Screen  |  ceramic gradient',black,smooth=False)
    # Single offset mechanism with two articulated links and a thin spring blade.
    def wiper(q,h=0):
        return wind(.042+.012*q,q)+V((-4,0,h))
    blade=[wiper(q,3) for q in lin(41,-.609,.702)]
    pipe('Wiper  |  rubber',gasket,blade,3.9,8)
    patch('Wiper  |  spoiler',trim,[[p+V((4,0,2)),p+V((-9,0,2)),p+V((-6,0,8)),p+V((1,0,12))] for p in blade],face=Z,solid=1.2)
    for q in (-.609,.702):
        box('Wiper  |  end cap',trim,wiper(q,7),(16,22,14),4,rotation('Z',-q*32))
    p1=V((1198,-463,737));p2=V((1148,-308,753));p3=wiper(.025,23)
    for p in (p1,p3):
        cylinder('Wiper  |  pivot',trim,p-Z*14,p+Z*8,12,24,2)
        dot('Wiper  |  fastener',bolt,p+Z*9,Z,5.5,3,6)
    beam('Wiper  |  pivot arm',trim,p1,p2,28,16,4,Z)
    beam('Wiper  |  blade arm',trim,p2,p3,14,18,4,Z)
    beam('Wiper  |  return arm',black,p1+V((14,6,8)),p3+V((7,-13,6)),8,12,2,Z)
    box('Wiper  |  coupler',trim,p3,(34,66,24),6)
windscreens()

# The dihedral door includes both the upper side glass and much of the roof.
Acurve=pchip([(1415,746.6,751),(1475,739,765),(1600,719,816),(1790,677,909),(1980,619,997),
              (2146,563,1038),(2222,554,1066),(2346,546,1097),(2480,538,1111),(2615,521,1107),(2734,499,1091)])
def sideWin(t,v):
    xa=mix(1415,2799,t); xb=mix(1415,2734,t)
    a=belt(xa);b=V((xb,*Acurve(xb)))
    return lerp(a,b,v)+V((0,20*sin(pi*v)*ramp(t,0,.38),0))
def sideframe():
    # Integral carbon A-pillar and the inner trim facing the driver.
    outer=[]
    for t in lin(detail(44,26),.001,1):
        p=wind(t,1)
        q=sideWin(t*(2146-1415)/(2734-1415),1)
        outer.append([p,lerp(p,q,.21)+Y*3+Z*3,lerp(p,q,.72)+Y*4+Z*1.5,q])
    skin('MonoCage  |  A-pillar',satin,outer,1,4,face=(-1,1,1),solid=19,bevel=1.3)
    pipe('MonoCage  |  windscreen bond',[black][0],[wind(t,.985)-Z*13-Y*7 for t in lin(35)],13,14)
    pipe('MonoCage  |  suede header',suede,[wind(t,.98)-Z*22-Y*10 for t in lin(35)],16,14)
    pipe('MonoCage  |  leading seal',gasket,[r[-1]-Z*5-Y*6 for r in outer],6.7,12)
def sidewindows():
    def field(a,b,c,d,n=40,m=14):
        return [[sideWin(t,v) for v in lin(m,c,d)] for t in lin(n,a,b)]
    g=.062
    patch('Side  |  main glazing',glassside,field(.082,.962,.018,.961,detail(60,33),detail(24,14)),face=Y)
    patch('Side  |  forward mask',black,field(.001,.082,0,1,8,8),face=Y,solid=3)
    patch('Side  |  rear frame',cf,field(.962,1,0,1,6,18),face=Y,solid=17)
    patch('Side  |  upper mask',black,field(.082,.962,.961,1,48,4),face=Y,solid=4)
    patch('Side  |  lower mask',black,field(.082,.962,0,.018,48,3),face=Y,solid=4)
    pipe('Side  |  waist gasket',black,[sideWin(t,0)+Y*.7 for t in lin(60)],3.5,10)
    pipe('Side  |  upper seal',gasket,[sideWin(t,1) for t in lin(60)],4,10)
    pipe('Side  |  trailing seal',black,[sideWin(1,v) for v in lin(31)],7.5,12)
    # The inset drop glass has a characteristic curved leading edge.
    arc=[(.445,.014),(.484,.177),(.536,.319),(.602,.414),(.687,.469),(.790,.485),(.888,.496),(.963,.515)]
    coords=path(arc,7)
    pts=[sideWin(u,v)+Y*1.2 for u,v in coords]
    pipe('Side  |  drop-glass rail',black,pts,7,12)
    pipe('Side  |  window seam',darkmetal,[p+V((0,4.5,5)) for p in pts],1.45,8)
    rail=[sideWin(.956,v) for v in lin(22,.007,.512)]
    pipe('Side  |  drop channel',trim,rail,6,10)
    for j in range(3):
        dot('Side  |  stop',bolt,sideWin(.957,.083+.15*j)+Y*5,Y,1.65,1.3,10)
    # Side glass-to-roof shoulder.
    rows=[]
    for s in lin(35,2075,2750):
        a=gutter(s);b=sideWin((a.x-1415)/(2734-1415),1)
        rows.append([a,lerp(a,b,.5)+V((0,3,.5)),b])
    skin('Side  |  roof shoulder',cf,rows,1,3,face=(0,1,1),solid=9)
def roofpanels():
    def surface(a,b,c,d,n,m):
        return [[roof(s,q) for q in lin(m,c(s),d(s))] for s in lin(n,a,b)]
    # The fixed roof rail narrows into the central bar.
    seam=pchip([(2118,.665),(2150,.582),(2191,.457),(2245,.310),(2308,.214),(2370,.175),(2480,.160),(2750,.163)])
    def seal(s):return V(roof(s,seam(s)))
    def shoulder(s):return roof(s,1)
    patch('MonoCage  |  header',cf,surface(2075,2118,lambda s:0,lambda s:1,6,27),face=Z,solid=26,bevel=1.7)
    patch('MonoCage  |  T rail',cf,surface(2118,2750,lambda s:0,seam,46,16),face=Z,solid=28,bevel=1.45)
    pipe('MonoCage  |  roof seal',gasket,[seal(s)-Z*4 for s in lin(41,2118,2750)],5,9)
    pipe('MonoCage  |  upper seal',gasket,[roof(2118,q)-Z*2 for q in lin(20,.65,1)],4.5,9)
    with section(parent='Dihedral'+suffix(SIDE)):
        # deep solar glass and black ceramic edges
        inner=lambda s:seam(s)+.043
        patch('Roof  |  door glazing',glassroof,surface(2145,2724,inner,lambda s:.908,40,23),face=Z)
        patch('Roof  |  inner rail',black,surface(2118,2750,seam,inner,40,4),face=Z,solid=14,bevel=1.1)
        patch('Roof  |  glass header',black,surface(2118,2145,inner,lambda s:.908,5,13),face=Z,solid=14)
        patch('Roof  |  rear rail',black,surface(2724,2750,inner,lambda s:.908,5,21),face=Z,solid=14)
        patch('Roof  |  gutter',cf,surface(2118,2750,lambda s:.908,lambda s:1,42,7),face=(0,1,1),solid=16)
        # Corner triangular support and service aperture
        plate=[roof(s,q)+Z*1.2 for s,q in [(2154,.598),(2164,.32),(2192,.22),(2305,.213)]]
        extrude('Roof  |  corner gusset',satin,plate,-Z*6,1.)
        box('Roof  |  insert',black,roof(2203,.287)+Z*3,(41,27,5),2,rotation('Z',-28))
        pipe('Roof  |  joint',gasket,[roof(2749,q) for q in lin(24,.164,1)],2.1,8)


def buttress(t,v):
    # From the rear shutline to the engine bay, between the belt and roof
    a=sideWin(1,v)
    s=2750+t*(3444-2750)
    top=gutter(s)
    x=mix(2799,3375,t)
    base=belt(x)
    p=lerp(base,top,v)+Y*(20-11*t)*sin(pi*v)
    return p+V((0,5,-11))*v*(1-t)
def quarter():
    buttressBay()
    pipe('Quarter  |  glazing bead',black,[buttress(t,0) for t in lin(28)],4.7,10)
    pipe('Quarter  |  roof bead',black,[buttress(t,1) for t in lin(28)],5.4,10)
    # rear header and engine glazing
    def patchR(a,b,c,d,mat,name,wall):
        patch(name,mat,[[roof(s,q) for q in lin(22,a,b)] for s in lin(43,c,d)],face=Z,solid=wall)
    patchR(0,1,2750,2792,black,'Engine cover  |  header',19)
    patchR(.865,1,2792,3630,black,'Engine cover  |  perimeter',16)
    patchR(0,.865,2792,3630,glassroof,'Engine cover  |  curved glazing',0)
    patchR(0,1,3630,3732,black,'Engine cover  |  end frame',19)
    pipe('Engine cover  |  seal',black,[roof(s,.866) for s in lin(35,2792,3630)],2.95,9)
    pipe('Engine cover  |  surround',cf,[gutter(s)-Z*2.2 for s in lin(51,2770,3732)],6,11)
    # Satin panel over the rear roll hoop
    skin('MonoCage  |  rear roll hoop',cf,[[roof(s,q)-Z*18-Y*9 for q in lin(16,0,1)] for s in [2734,2748,2770,2805,2829]],5,1,face=Z,solid=43,bevel=4)
    # Rear bulkhead diagonal
    pipe('MonoCage  |  rear hoop post',satin,[roof(2770,.875)-Z*42,(2750,502,989),(2788,576,817),(2796,616,627)],36,16,steps=5)
def scoop():
    # High scoop rises just above the canopy, tapering into the glass engine lid.
    specs=[(2738,161,1191,1154),(2742,164,1197,1150),(2757,165,1200,1146),(2820,162,1198,1131),(2910,157,1186,1118),
           (3054,143,1147,1069),(3160,114,1104,1042),(3200,86,1086,1029),(3220,44,1066,1016),(3231,33,1048,1012),(3238,26,1023,1001)]
    def hoop(x,w,z,low):
        return both([V((x,w*a,mix(z,low,b))) for a,b in [(0,0),(.38,.012),(.73,.088),(.889,.225),(.975,.55),(1,1)]])
    rows=[hoop(*s) for s in specs]
    skin('Ram air  |  roof intake',cf,rows,steps=5,cross=4,face=Z,solid=6,bevel=1.6)
    skin('Ram air  |  capping',satin,[rows[-1],[p-Z*10+X*4 for p in rows[-1]],[p-Z*45+X*8 for p in rows[-1]]],3,4,face=X,solid=4)
    ob=hoop(*specs[0])
    patch('Ram air  |  inlet lip',cf,[ob,[p+V((5,-.022*p.y,-4)) for p in ob],[p+V((56,-.065*p.y,-13)) for p in ob]],face=-X,solid=3)
    skin('Ram air  |  shadow',cavity,[[p+X*35-Z*6 for p in ob],[p+X*50-Z*61 for p in ob]],3,3,face=-X,solid=2)
    hexscreen('Ram air  |  guard',grille,lambda u,v,d:(2765+d,u,v),(-142,142,1153,1188),detail(9,12),1.05,2,lambda u,v:v<1192-19*(u/147)**4)
    for s in [-1,1]:
        with section(side=s):
            skin('Ram air  |  base',satin,[[r[-1],r[-1]-Y*16-Z*24,r[-1]-Y*min(86,r[-1].y*.92)-Z*57] for r in rows],4,3,face=Y,solid=4)
    skin('Ram air  |  intake box',satin,[[p-Z*45+X*8 for p in r] for r in rows],4,3,face=-Z,solid=13)
for s in (-1,1):
    with section(side=s):
        sideframe()
        with section(parent='Dihedral'+suffix(s)):sidewindows()
        roofpanels()
        quarter()
scoop()
