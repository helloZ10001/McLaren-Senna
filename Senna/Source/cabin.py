"""Two-seat Monocage interior. Dimensions in mm, driver on the left."""
def seam(name,points,r=.65,pitch=6,mat=thread,loop=False):
    if not HD:return
    vs=list(map(V,points))
    if loop: vs.append(vs[0])
    steps=[0]
    for a,b in zip(vs,vs[1:]):steps.append(steps[-1]+(a-b).length)
    L=steps[-1]
    from bisect import bisect_right
    def pos(x):
        j=clamp(bisect_right(steps,x)-1,0,len(vs)-2)
        return lerp(vs[j],vs[j+1],(x-steps[j])/max(.00001,steps[j+1]-steps[j]))
    b=Batch()
    for d in np.arange(0,L-pitch,pitch):
        b.grid(hose_rows([pos(d),pos(d+.58*pitch)],r,5),True,False,True,True)
    b.done(name,mat)
def cushion(name,mat,outline,point,inflate=18,stitch=True,perforate=False):
    # Point maps two design parameters plus a distance from the shell into three-space.
    polygon=path(outline,detail(5,4),True,.16)
    ctr=sum(polygon,V((0,0)))/len(polygon)
    def padpos(t,q,d):
        a=ctr.lerp(q,t);return V(point(a[0],a[1],d*inflate))
    profile=[(.93,-.09),(.994,.08),(1.,.38),(.974,.68),(.925,.828),(.78,.935),(.57,.97),(.26,.996),(.02,1.)]
    rows=[[padpos(t,q,d) for q in polygon] for t,d in profile]
    # Winding by ring orientation
    v0,va,vb=point(*ctr,0),point(ctr.x+1,ctr.y,0),point(ctr.x,ctr.y+1,0)
    n=(V(va)-V(v0)).cross(V(vb)-V(v0))
    sgn=n.dot(V(point(*ctr,1))-V(v0))
    area=sum(a.x*b.y-a.y*b.x for a,b in zip(polygon,polygon[1:]+polygon[:1]))
    patch(name,mat,rows,wrap=True,caps=True,flip=(sgn*area>0),autosharp=.91)
    pipe(name+'  |  piping',leather,[padpos(.992,q,.5) for q in polygon],1.35,7,True)
    if stitch:
        seam(name+'  |  stitch',[padpos(.923,q,.842) for q in polygon],.62,6.7,thread,True)
    if perforate and HD:
        dots=Batch()
        for t in lin(17,.10,.76):
            ring=[padpos(t,q,.95+.05*(1-(t/.76)**3)+.01) for q in polygon]
            stride=3 if t<.27 else 2 if t<.53 else 1
            for i in range(0,len(ring),stride):
                p=ring[i]; axis=norm(V(point(*ctr,1))-V(v0))
                u,v,_=basis(axis)
                dots.add(ellipse(p,.72*u,.72*v,6),[tuple(range(6))])
        dots.done(name+'  |  perforations',gasket,smooth=False)
def bucket():
    cy=356
    # folded shell with a real gap under the headrest
    shape=pchip([(202,184,2472,67),(316,222,2507,116),(416,211,2531,144),(511,197,2553,148),
        (627,221,2587,121),(719,264,2613,99),(780,267,2630,76),(813,246,2641,58),
        (858,189,2654,42),(891,145,2664,29),(944,112,2674,23),(1041,91,2699,18),(1065,76,2705,15),(1076,44,2707,14)])
    def P(y,z,depth=0):
        w,x,arm=shape(z)
        return V((x-arm*(y/w)**2.85 if y>=0 else x-arm*abs(y/w)**2.85,cy+y,z))-X*depth
    def shpt(t,z):return P(t*shape(z)[0],z)
    def shell(ta,tb,za,zb,n,m):
        return [[shpt(t,z) for t in lin(m,ta,tb)] for z in lin(n,za,zb)]
    pan=Batch()
    k=detail(8,5)
    for a,b in [(-1,-.685),(-.685,.685),(.685,1)]:
        count=k if abs(a+b)>.01 else 4*k
        pan.grid(shell(a,b,208,817,detail(44,28),count))
        pan.grid(shell(a,b,862,1076,detail(26,15),count))
        if abs(a+b)>.01:pan.grid(shell(a,b,817,862,6,count))
    shellobj=pan.done('Seat  |  one-piece shell',cf,face=-X,solid=8,bevel=2.5)
    weld(shellobj)
    for a in [-1,1]:
        pipe('Seat  |  rolled carbon edge',cf,[shpt(a,z)+X*2 for z in lin(63,215,1076)],4.5,10)
    # narrow reinforcing spine between the harness slots
    beam('Seat  |  harness divider',cf,P(0,803),P(0,875),22,14,5,Y)
    for z in [817,862]:
        pipe('Seat  |  aperture welt',gasket,[shpt(t,z) for t in lin(31,-.685,.685)],3.7,9)
    cushion('Seat  |  head restraint',suede,[(-94,887),(-103,924),(-79,1038),(-48,1060),(41,1060),(77,1043),(105,927),(89,891),(52,876),(-59,876)],P,54)
    cushion('Seat  |  lumbar',pad,[(-115,372),(-113,446),(-96,493),(-13,521),(15,521),(101,488),(113,444),(111,371),(64,346),(-50,345)],P,46,True,True)
    for a in [-1,1]:
        outline=[(16,563),(17,746),(31,770),(210,810),(245,788),(249,721),(220,672),(172,626),(141,552),(119,508),(81,513),(39,532)]
        cushion('Seat  |  shoulder pad',pad,[(a*x,z) for x,z in outline],P,48,True,True)
    # Long wings extend forward to cup the thighs
    floorrows=[(1976,254,216,305),(2014,258,230,349),(2118,251,223,395),(2251,238,202,457),(2370,226,190,523),(2436,221,189,577),(2500,202,192,590)]
    rows=[]
    for x,w,z,h in floorrows:
        rows.append(both([(x,cy0*w,z+(h-z)*d) for cy0,d in [(0,0),(.4,.018),(.65,.06),(.79,.134),(.885,.31),(.946,.71),(.975,.947),(1,1)]]))
    rows=[[p+Y*cy for p in map(V,row)] for row in rows]
    skin('Seat  |  leg cradle',cf,rows,5,4,face=Z,solid=9,bevel=2.6)
    for a in [-1,1]:
        edge=[r[-1] if a==1 else r[0] for r in rows]
        pipe('Seat  |  tub lip',cf,edge,5.2,9,steps=6)
        def bolster(x,z,d):
            f=clamp((x-1976)/524)
            return V((x,cy+a*(245-45*f-d-11*abs((z-315)/220)),z))
        cushion('Seat  |  side bolster',leather,[(1995,289),(2070,372),(2203,417),(2321,483),(2410,528),(2442,462),(2435,307),(2320,261),(2145,260),(2043,255)],bolster,33)
        def base(x,y,d):
            return V((x,cy+y,195+42*(1-ramp(x,2010,2410))+d+.00048*y*y))
        cushion('Seat  |  thigh pad',suede,[(x,a*y) for x,y in [(1985,23),(2009,12),(2177,14),(2210,52),(2181,171),(2144,197),(2007,204),(1986,170)]],base,52,True,True)
        pipe('Seat  |  contrast stitch line',gasket,[P(a*11,z,6) for z in lin(14,568,755)],2.3,7)
    cushion('Seat  |  base pad',pad,[(2195,-46),(2216,-156),(2260,-178),(2421,-148),(2450,-68),(2450,90),(2402,155),(2262,177),(2219,160)],base,58,True,True)
    for off in (-159,159):
        box('Seat  |  sliding rail',(darkmetal),(2233,cy+off,180),(534,37,29),5)
        box('Seat  |  rail insert',gasket,(2233,cy+off,195),(530,21,10),3)
        addbolts('Seat  |  rail bolts',bolt,[(1992,cy+off,184),(2457,cy+off,188)],Z,6,5,6,True)
    # Lap receiver and shoulder belt webbing with forged tongue.
    box('Belt  |  receptacle',trim,(2360,cy-230,363),(52,35,84),9,rotation('Y',-9))
    box('Belt  |  release',red,(2355,cy-231,405),(39,26,13),4,rotation('Y',-9))
    beam('Belt  |  stalk',gasket,(2425,cy-225,196),(2374,cy-231,348),16,39,4,Y)
    harness=[((2777,580,831),(0,1,0)),((2665,551,860),(0,.86,.32)),((2573,537,854),(0,1,.14)),((2477,541,797),(.16,.98,.04)),
             ((2460,550,698),(.32,.94,.10)),((2445,570,563),(.64,.81,.15)),((2414,602,437),(.91,.32,.1)),((2353,633,245),(1,0,.14))]
    skin('Belt  |  shoulder strap',webbing,[[V(p)+norm(d)*q for q in [-24.,0,24.]] for p,d in harness],5,1,face=-X,solid=2,off=0,bevel=.7)
    for edge in (-1,1):
        seam('Belt  |  edge',path([V(p)+norm(d)*22*edge-X*1.2 for p,d in harness],6),.63,6,trim)
    box('Belt  |  guide',gasket,(2450,557,647),(19,63,26),6,rotation('Z',-22))
    beam('Belt  |  tongue',alloy,(2439,548,651),(2425,547,604),28,4,1.5,Y)
    box('Belt  |  tongue aperture',cavity,(2425,549,623),(4.7,15,18),2)
    dot('Belt  |  upper anchor',bolt,(2737,588,833),-Y,15,7,18)
    torus('Belt  |  anchor washer',darkmetal,(2737,586,833),Y,16,2,28,8)
for side in (-1,1):
    with section(side=side,sub='Bucket'+suffix(side)+'  |  Restraints'):
        bucket()


def tub():
    # Monocoque underbody, bulkhead, inner sill and doors
    # The carbon pan follows the front footboxes and necks down behind
    # the seat mounts. Its edge is independent of the aero floor below.
    def base_plate(outline,height):
        half=[V((x,y,height)) for x,y in outline]
        return rounded(half+[reflect(v) for v in reversed(half)],63.,5)
    pan=base_plate([(1245,374),(1312,442),(1491,556),(1650,640),(1818,677),(2471,677),
           (2675,665),(2833,626),(2900,570)],117.5)
    extrude('Cage  |  floor core',satin,pan,Z*43,9)
    firewall=[]
    for x,z,w in [(1310,141,365),(1304,201,387),(1297,403,430),(1276,585,489),(1267,659,507)]:
        firewall.append(ellipse((x,0,z),X*41,Y*w,36,.35))
    skin('Cage  |  front bulkhead',satin,firewall,4,1,wrap=True,caps=True,flip=True)
    heel=base_plate([(1335,437),(1541,535),(1708,601),(2598,601)],156)
    extrude('Cage  |  heel plate',floorfabric,heel,Z*16,5.6)
    box('Cage  |  rear wall',cf,(2835,0,488),(114,1282,646),43,rotation('Y',6))
    box('Cabin  |  insulation',suede,(2755,0,483),(87,1250,581),39,rotation('Y',6))
    patch('Cabin  |  rear glass',glassroof,[[(2850+50*t,590*q*(1-.27*t),735+342*t-25*q*q) for q in lin(26,-1,1)] for t in lin(9)],face=-X)
    beam('Cabin  |  parcel shelf',satin,(2810,-577,737),(2810,577,737),188,58,23,X)
    for s in (-1,1):
        with section(side=s):
            # Vacuum bagged forward leg with the local buildup around the hinges.
            # The toe box and the sill both key into the larger bottom socket.
            rib=[]
            for x,y,z,w,r in [(1426,715,734,36,23),(1442,708,707,46,26),(1489,697,650,49,28),
                    (1542,688,580,51,31),(1587,683,493,48,36),(1622,675,394,47,37),
                    (1641,671,285,65,42),(1697,651,219,103,32),(1764,649,186,145,33)]:
                rib.append(ellipse((x,y,z),X*w,Y*r,26,.65))
            skin('Cage  |  A-pillar leg',cf,rib,5,1,wrap=True,caps=True)
            pipe('Cage  |  aperture return',gasket,[(1441,737,716),(1501,720,656),(1552,716,585),
                (1606,711,489),(1640,707,373),(1679,698,269),(1743,681,219),(1934,681,217)],6,10,steps=7)
            a=V((1527,708,607));u=norm((.46,-.08,-1))
            beam('Cage  |  lower hinge doubler',bolt,a-u*58,a+u*63,63,13,4,X)
            for m in (-44,44):
                q=a+u*m
                dot('Cage  |  hinge foot',darkmetal,q+Y*5,Y,12,7,19,bevel=.93)
                dot('Cage  |  hinge screw',bolt,q+Y*10,Y,8.5,7,6,bevel=.63)
                dot('Cage  |  screw socket',trim,q+Y*14,Y,4.,1.,6)
            # Stamped footwell closure and cross-car shear box.
            lofts=[]
            for t in lin(19):
                p=V((1297+118*t**2.04,699*t,656+19*t*t))
                lofts.append(ellipse(p,X*44,Z*32,21,.47))
            skin('Cage  |  cowl beam',satin,lofts,2,1,wrap=True,caps=True)
            beam('Cage  |  torque plate',cf,(1334,417,628),(1461,663,656),42,33,8,Z)
            # shell between the front wheel and door aperture
            skin('Cage  |  toe box',satin,[
                [(1095,29,687),(1144,443,711),(1269,602,722),(1420,738,740)],
                [(1140,27,577),(1200,444,596),(1397,609,625),(1492,706,663)],
                [(1250,18,379),(1325,485,379),(1454,595,450),(1616,707,460)],
                [(1342,9,169),(1384,422,168),(1540,528,167),(1761,682,176)]],5,5,face=X,solid=12)
            skin('Cabin  |  kick panel',floorfabric,[
                [(1486,570,182),(1652,627,182),(1820,639,191),(1952,662,198)],
                [(1461,563,359),(1572,595,399),(1746,646,383),(1889,673,317)],
                [(1336,561,581),(1482,618,568),(1632,674,565),(1797,686,546)]],5,5,face=-Y,solid=23)
            # Inner sills have the slimmer profile of the Senna tub.
            rows=[]
            for x,w,h in [(1625,925,201),(1706,937,214),(1854,931,220),(2107,917,225),(2440,915,226),(2574,904,254),(2695,884,318),(2750,824,416),(2804,791,585)]:
                rows.append([(x,600,153),(x,630,177),(x,649-27*ramp(x,2340,2804),h-12),(x,668-25*ramp(x,2340,2804),h),(x,703-57*ramp(x,2340,2804),h+4),(x,min(727,729-45*ramp(x,2310,2810)),h-7),(x,743-66*ramp(x,2270,2804),161),(x,756-44*ramp(x,2270,2804),150),(x,747-44*ramp(x,2270,2804),137),(x,683-35*ramp(x,2270,2804),133),(x,606,145)])
            skin('Cage  |  hollow sill',cf,rows,5,3,face=Z,solid=8)
            pipe('Cage  |  aperture seal',gasket,[(1586,761,488),(1646,759,272),(1719,734,225),
                (1910,708,224),(2255,698,228),(2484,688,236),(2618,672,288),(2735,676,494),(2780,654,810)],8.8,11,steps=6)
            # Rear jamb, latch and side of hoop
            skin('Cage  |  rear jamb',cf,[
                [(2747,453,1068),(2791,545,998),(2800,618,887),(2801,658,824)],
                [(2755,516,812),(2754,589,755),(2772,637,728),(2812,697,677)],
                [(2755,529,546),(2738,602,533),(2750,679,524),(2791,714,520)],
                [(2632,566,314),(2668,630,334),(2693,687,347),(2764,745,406)],
                [(2537,584,191),(2556,665,227),(2617,725,260),(2677,766,335)]],6,4,face=(-1,1,0),solid=15)
            box('Door  |  striker plate',darkmetal,(2741,670,533),(18,62,91),7,rotation('Y',12))
            pipe('Door  |  striker',bolt,[(2748,675,566),(2714,671,563),(2702,672,550),(2701,672,525),(2749,672,529)],5.5,10,steps=4)
            addbolts('Striker  |  mounting bolts',bolt,[(2729,673,507),(2741,674,575)],-X,r=4,h=4,m=10)
            box('Sill  |  insert',nero,(2190,685,229),(379,49,5),2.3)
            textobj('Sill  |  SENNA',alloy,'S E N N A',(2200,686,232),-X*s,-Y,20,.3,-.13,.92,1.4)
            # Speaker at the forward end of the tunnel
            a=V((1716,625,391));u=norm((1,.12,0));v=Z
            face=u.cross(v)
            cap=path([(-93,-29),(-79,34),(-8,85),(53,74),(92,-32),(77,-72),(-54,-76)],5,True)
            extrude('Audio  |  housing',trim,[a+u*p.x+v*p.y for p in cap],-face*43,7)
            pipe('Audio  |  inlay',bolt,[a+u*p.x*.82+v*p.y*.83+face*.8 for p in cap],2.3,7,True)
            hexscreen('Audio  |  mesh',darkmetal,lambda i,j,k:a+u*i+v*j+face*(1.5-k),(-65,63,-54,59),detail(5,9),1.5,1.8,lambda i,j:(i/67)**2+(j/55)**2<1)
            box('Footwell  |  carpet',floorfabric,(1747,330,177),(642,464,8),2)
            # Dihedral hinge and register. Blended end caps on the bearing.
            axis=norm((.5,-.8,.49070548));a0=V((1405,753,748))-axis*79
            cylinder('Door  |  pivot barrel',darkmetal,a0-axis*43,a0+axis*24,17,28,2)
            for c in [-39,19]:ring('Door  |  pivot land',bolt,a0+axis*c,axis,12,20,8,28,1)
            beam('Door  |  hinge bracket',darkmetal,a0,(1552,722,571),39,57,7,Y)
            addbolts('Door  |  hinge bolts',bolt,[a0+X*14+Z*14,a0+X*61-Z*54],Y,6,8,6)
            # Door cards remain open across the lower viewing panel.
            with section(parent='Dihedral'+suffix(s)):
                skin('Door card  |  belt moulding',leather,[
                    [(1588,709,725),(1641,688,706),(1664,671,676),(1680,678,632),(1704,757,620)],
                    [(1774,719,740),(1801,673,724),(1818,657,682),(1827,681,649),(1857,771,634)],
                    [(2086,716,754),(2086,664,728),(2098,647,695),(2113,684,664),(2121,760,644)],
                    [(2419,685,777),(2438,646,753),(2462,640,708),(2497,682,682),(2498,710,665)],
                    [(2671,651,802),(2671,624,753),(2680,609,731),(2690,628,693),(2693,685,670)],
                    [(2776,648,809),(2758,623,770),(2744,621,734),(2766,641,689),(2816,680,669)]],5,5,face=-Y,solid=14,bevel=2)
                pipe('Door card  |  blue pull',blue,[(1705,653,676),(1766,634,678),(1850,631,682),(2001,633,685),(2083,646,684)],9.5,12,steps=4)
                for x in [1720,2064]:
                    beam('Door card  |  handle boss',trim,(x,641,682),(x,694,682),32,37,7)
                skin('Door card  |  lower lining',suede,[
                    [(1807,755,303),(1867,719,266),(1898,712,221),(1921,763,177)],
                    [(2031,751,335),(2021,713,292),(2022,707,235),(2022,777,176)],
                    [(2230,746,362),(2221,701,325),(2214,699,252),(2214,771,175)],
                    [(2455,724,413),(2398,690,357),(2401,688,269),(2390,744,178)],
                    [(2593,696,510),(2527,658,434),(2513,686,330),(2536,718,218)],
                    [(2678,684,660),(2628,647,644),(2630,663,446),(2674,718,318)]],5,5,face=-Y,solid=12)
                skin('Door card  |  rear cap',satin,[
                    [(2677,679,660),(2707,627,671),(2787,652,674),(2824,681,678)],
                    [(2587,689,503),(2645,632,507),(2745,646,496),(2782,695,481)],
                    [(2440,723,414),(2539,684,400),(2666,718,370),(2734,718,400)],
                    [(2430,701,219),(2490,708,233),(2555,704,248),(2634,723,287)]],6,4,face=(1,-1,0),solid=9)
                skin('Door card  |  leading cap',satin,[
                    [(1484,774,631),(1571,712,674),(1713,663,657),(1740,752,624)],
                    [(1561,876,469),(1645,752,531),(1789,703,511),(1835,777,481)],
                    [(1627,864,270),(1718,749,290),(1815,716,327),(1889,760,312)],
                    [(1675,839,181),(1766,739,190),(1865,715,212),(1911,760,208)]],6,5,face=-Y,solid=8)
                pipe('Door card  |  window bead',black,[sideP(x,z,-36) for x,z in glassEnds],6,9,steps=3)
                # threshold warning, hinge cap, latch, handles
                box('Door card  |  latch',trim,(2775,678,546),(36,39,62),6,rotation('Y',12))
                dot('Door card  |  warning lamp',red,(2795,680,556),X,12,7,18)
                cylinder('Door  |  inner hinge',nero,a0-axis*30,a0+axis*8,21,32,3)
                beam('Door  |  inner arm',darkmetal,a0,(1572,757,683),42,27,5)
tub()


run('instruments')
