"""Deep door air channels. Separate transparent apertures and paint returns travel with each door."""
def belt(x):
    y,z=beltrail(x);return V((x,y,z))
beltrail=pchip([(1415,746.6,751),(1670,746,753),(1990,737,762),(2280,719,781),
                (2545,692,804),(2799,659,831),(2990,632,850),(3310,562,877),(3485,515,888)])
def sidetop(x):
    # lower glass upper edge, distinct from the cabin waist
    y,z=eyebrow(x);return V((x,y,z))
eyebrow=pchip([(1706,799,630),(1860,784,634),(2200,765,645),(2540,738,659),(2687,724,664),(2827,705,681)])
def glassY(x,z):
    return eyebrow(x)[0]+(eyebrow(x)[1]-z)*.026+4.1*sin(clamp((eyebrow(x)[1]-z)/390)*pi)
def sideP(x,z,d=0):return V((x,glassY(x,z)+d,z))
def wedgePoint(x):
    y,z=loweredge(x);return V((x,y,z))
loweredge=pchip([(1710,812,295),(1856,824,294),(2000,854,305),(2180,869,316),(2410,880,331),
                 (2600,891,344),(2733,899,353),(2950,913,364),(3176,935,374)])
doorTail=[(2799,659,831),(2814,689,818),(2826,706,783),(2833,712,734),(2827,705,681),
          (2820,707,611),(2804,714,548),(2781,725,482),(2750,737,427),(2735,746,400)]
glassEnds=[(2678,664),(2687,656),(2671,625),(2616,550),(2550,487),(2474,444),(2370,408),
           (2208,374),(2037,345),(1880,311)]
# Material break on the inside of the lower window
def rearSeam(t):
    return curve(doorTail,t)
def capShoulder():
    # End of the clamshell meets the door at a single rising seam.
    if 'fsections' in globals():
        start=[surround(1,lipScale),surround(1,.728),surround(1,.876),ledge(1428)]
        start+=[bez(fsections[-1],t) for t in (.28,.63,.84,1)]
    else:start=[belt(1415),(1419,820,751),(1424,870,755),(1428,922,758),(1440,943,748),(1457,956,690),(1466,961,629),(1476,958,578)]
    start=[V(p)+X*3.8 for p in start]
    # From the upper edge down to the arch, and across the bridge to the mirror.
    shoulder=[start,
        [belt(1514),(1518,820,751),(1523,878,751),(1526,922,749),(1532,943,743),(1540,959,691),(1546,965,633),(1548,965,601)],
        [belt(1632),(1637,812,747),(1646,869,743),(1652,910,740),(1659,936,730),(1664,955,691),(1669,963,641),(1671,963,624)],
        [belt(1706),(1706,801,743),(1707,852,738),(1708,903,734),(1709,929,724),(1710,951,684),(1710,958,644),(1710,958,630)]]
    cap=loft(shoulder,7,detail(6,4))
    pipe('Front wing  |  shutline',gasket,[p-X*1.9-Z*.34 for p in path(start,7)],2.28,9)
    # Outer blade shields the aft side of the tyre.
    rows=[
       [start[-1],(1548,965,601),(1671,963,624),(1710,958,630)],
       [(1511,961,539),(1571,962,555),(1679,962,586),(1733,955,581)],
       [(1554,967,453),(1622,967,472),(1708,959,494),(1773,951,504)],
       [(1576,967,346),(1662,965,355),(1769,956,370),(1841,946,385)],
       [(1592,964,241),(1717,958,241),(1854,950,260),(1937,940,270)],
       [(1611,957,176),(1748,955,174),(1919,942,175),(2052,929,184)]]
    blade=loft(rows,detail(7,5),7)
    blade[0]=[r[-1] for r in cap]
    rails=[r[0] for r in cap[::3]]+cap[0][::2]+cap[-1][::2]+[r[0] for r in blade[::2]]+[r[-1] for r in blade[::2]]+blade[-1][::3]
    rails+=[(1518,908,756),(1528,951,721),(1538,963,664),(1549,966,610),(1583,965,509),
        (1609,966,416),(1600,955,710),(1606,962,679),(1607,966,599),(1634,965,523),
        (1659,941,727),(1664,959,680),(1673,961,628),(1680,960,566),(1655,968,371),
        (1737,956,355),(1780,953,311),(1742,953,235),(1890,940,239)]
    fit=fairer(rails,(0,1,.84),.47)
    cap=fit(cap,lambda i,j,p:ramp(j/len(cap[0]),.44,.855) if i>0 and i<len(cap)-1 else 0.)
    blade=fit(blade,lambda i,j,p:1. if j>0 and j<len(blade[0])-1 and i<len(blade)-1 else 0.)
    blade[0]=[r[-1] for r in cap]
    stitch('Door  |  shoulder and floating blade',paint,[(cap,False),(blade,True)],(0,1,1),3.9,.84)
    edge=[q[-1] for q in blade]
    patch('Door  |  blade rolled edge',paint,[edge,[p+V((5,-5,0)) for p in edge],[p+V((4,-13,1)) for p in edge],
        [p+V((-21,-38,3)) for p in edge]],face=X,solid=3,bevel=.9)
    arc=[q[0] for q in blade]
    patch('Door  |  arch return',paint,[arc,[p-Y*4 for p in arc],[p-Y*22+X*5 for p in arc]],face=-X,solid=3)
    patch('Door  |  underside of blade',satin,[[p-Y*7 for p in edge],[p-Y*78-X*56+Z*6 for p in edge],[p-Y*166-X*64+Z*10 for p in edge]],face=-Y,solid=4)
    # Wedge behind the wing, blind face of leading jamb.
    skin('Door  |  hinge bucket',satin,[
        [(1479,951,579),(1492,866,640),(1517,760,647),(1564,743,626)],
        [(1555,957,460),(1574,853,470),(1604,769,474),(1620,731,491)],
        [(1587,957,307),(1605,850,308),(1620,770,304),(1651,731,339)],
        [(1613,947,182),(1646,860,181),(1662,781,182),(1685,733,204)]],6,4,face=-X,solid=6)
    # Taut upper rail from the front blade to the rear cooling intake.
    rows=[]
    for x in [1706,1760,1840,2000,2190,2380,2540,2660,2750,2799]:
        a=belt(x);d=sidetop(mix(1706,2827,(x-1706)/(2799-1706)))
        f=(x-1706)/1093
        q=[a,a+V((4*f,18,-5)),lerp(a,d,.28)+V((8*f,15,3)),lerp(a,d,.63)+V((8*f,10,4)),d]
        rows.append(q)
    rows[-1]=list(map(V,doorTail[:5]))
    skin('Door  |  belt panel',paint,rows,5,5,face=Y,solid=3.5,bevel=1.3)
    # Inner surface under shoulder flange and upper rail.
    skin('Door  |  belt closure',satin,[[belt(x)-Z*3,belt(x)-Y*22-Z*12,belt(x)-Y*54-Z*38,belt(x)-Y*43-Z*92,sidetop(x)-Y*2] for x in [1706,1810,2100,2510,2650,2827]],6,4,face=-Y,solid=3.2)
    # Triangular undercut behind the projecting mirror foot.
    skin('Door  |  leading reveal',paint,[
        [(1706,746,753),(1706,797,742),(1708,899,735),(1710,948,701),(1710,958,630)],
        [(1710,766,709),(1723,803,703),(1724,854,682),(1719,908,654),(1722,946,601)],
        [sidetop(1706),(1727,819,634),(1731,841,629),(1738,882,593),(1742,918,558)]],4,5,face=X,solid=4)
    # The real car's release is recessed in the exposed carbon behind the blade.
    skin('Door  |  latch pocket',satin,[
        [(1711,797,632),(1756,791,633),(1808,786,634),(1842,782,635)],
        [(1718,825,613),(1767,817,617),(1807,806,618),(1835,788,626)],
        [(1729,844,587),(1760,819,596),(1780,815,601),(1804,793,611)],
        [(1746,853,551),(1755,834,557),(1766,817,570),(1780,797,582)]],5,5,face=Y,solid=4)
    beam('Door  |  pull',trim,(1735,827,604),(1804,802,617),13,12,5,Z)
    box('Door  |  touch release',darkmetal,(1771,818,611),(33,6,6),2,rotation('Z',-19)@rotation('Y',-10))
    # Bridge leading black area to opaque portion of the door.
    skin('Door  |  inside shoulder',satin,[
        [(1516,758,656),(1600,774,669),(1710,800,636),(1820,786,636)],
        [(1622,758,501),(1695,789,512),(1762,792,515),(1787,779,522)],
        [(1644,762,378),(1720,794,379),(1790,792,367),(1847,787,372)],
        [(1676,775,196),(1786,799,222),(1867,786,242),(1970,779,262)]],7,5,face=Y,solid=4)
def lowerGlass():
    # Transparent inspection aperture. Explicit inner flange surrounds the curved pane.
    outline=[(1720,630),(1960,636),(2210,646),(2515,658),(2657,663),(2678,660),
             (2681,651),(2672,631),(2634,573),(2571,506),(2494,454),(2409,422),
             (2255,383),(2060,349),(1895,318),(1870,322),(1835,376),(1771,491),(1720,595)]
    ring2=path(outline,detail(6,4),True,.12)
    cen=V((2190,504))
    def contour(scale,dy=0):
        return [sideP(*cen.lerp(p,scale),dy) for p in ring2]
    # concentric patches follow the same curved datum, leaving the central glass clear
    def glassloop(f):return [sideP(*cen.lerp(p,f),0) for p in ring2]
    glassrows=[glassloop(t) for t in lin(18,.012,.89)]
    patch('Lower  |  Gorilla Glass',glassside,glassrows,wrap=True,face=Y)
    mesh('Lower  |  centre',glassside,glassrows[0],[tuple(range(len(ring2)))],face=Y)
    patch('Lower  |  frit',black,[contour(t,-.6) for t in (.887,.94,.98,1.007)],wrap=True,face=Y,solid=3)
    pipe('Lower  |  seal',gasket,contour(1,1.2),2.65,9,True)
    patch('Lower  |  interior bevel',satin,[contour(.934,-2),contour(.956,-18),contour(1.035,-46)],wrap=True,face=-Y,solid=4)
    # Curved rear cut-out of painted skin, from the bottom apex to the upper rear corner.
    edge=[(1872,311),(2040,342),(2238,377),(2381,411),(2477,442),(2550,484),(2612,544),(2658,603),(2684,645),(2676,664)]
    back=[(1852,824,294),(2127,824,322),(2365,816,350),(2524,809,372),(2661,801,390),
         (2735,746,400),(2781,725,482),(2804,714,548),(2820,707,611),(2827,705,681)]
    inner=[sideP(x,z,1.25) for x,z in edge]
    surround=[]
    for i,(a,b) in enumerate(zip(inner,back)):
        f=i/(len(inner)-1);bow=sin(f*pi)
        surround.append([a,lerp(a,b,.12)+V((-1,3.6,-1)),lerp(a,b,.53)+V((0,5*bow,-4*bow)),V(b)])
    skin('Door  |  lower glazing surround',paint,surround,7,5,face=(0,1,1),solid=3.5,bevel=1.2)
    # Slim crossover panel closes the inner sill wall.
    lower=[]
    for i,p in enumerate(back[:6]):
        x,y,z=p
        edgepoint=wedgePoint(x)
        lower.append([p,lerp(p,edgepoint,.31)+Y*5,lerp(p,edgepoint,.75)+Z*3,edgepoint])
    skin('Door  |  lower shoulder',paint,lower,7,5,face=(0,1,1),solid=4)
    # Step and the deeply dished lower Venturi.
    def lowerProfile(x):
        e=wedgePoint(x)
        f=clamp((x-1850)/886); h=ramp(f,0,.95)
        return [e,e+V((-6*f,5,-5)),e+V((-13*f,4,-12)),e+V((-36*f,-25,-31)),V((x-97*f,811-53*h,236+14*h)),V((x-144*f,814-29*h,190)),V((x-145*f,871+19*h,164)),V((x-145*f,927-15*h,155))]
    profiles=[lowerProfile(x) for x in [1708,1820,1900,2100,2310,2510,2660,2735]]
    skin('Door  |  venturi undercut',paint,profiles,6,5,face=Y,solid=4.5,bevel=1.25)
    skin('Door  |  sill underside',satin,[[r[-1],V((r[-1].x,788,154)),V((r[-1].x,713,169)),V((r[-1].x,691,223))] for r in profiles],5,4,face=-Z,solid=4.5)
    pipe('Door  |  trailing shutline',gasket,path(doorTail,5)+[V((2735,819,375))]+path(profiles[-1],5),2.1,9)
    return profiles[-1]


def mirrors():
    # Very slender painted stalk hidden in the leading blade.
    skin('Mirror  |  stalk',paint,[
        [(1686,880,719),(1704,872,723),(1731,885,710),(1742,944,685),(1710,957,678),(1694,943,695)],
        [(1705,907,743),(1723,901,757),(1759,920,747),(1756,953,737),(1724,947,731),(1712,937,735)],
        [(1722,925,780),(1739,919,790),(1786,945,784),(1787,960,778),(1762,964,771),(1730,951,777)],
        [(1726,904,803),(1742,903,813),(1814,941,822),(1827,997,818),(1786,996,798),(1745,966,797)]],5,4,wrap=True,caps=True,autosharp=.71)
    poly=[(-85,-30),(-78,26),(-64,59),(-37,64),(26,55),(68,40),(87,9),(91,-20),(73,-47),(11,-55),(-60,-54)]
    o=path(poly,detail(6,4),True)
    def surface(t,q,z=0):
        x=1869-.41*q.x-145*(1-t)
        sc=sin(max(.001,t)**.70*1.61)**.74
        return V((x,981.37+q.x*sc-6*(1-t),847+q.y*sc*.973-13*(1-t)+z))
    rows=[[surface(t,q) for q in o] for t in lin(24,0,1)]
    patch('Mirror  |  teardrop',cf,rows,wrap=True,caps=True,flip=True,autosharp=.7)
    patch('Mirror  |  painted lower fin',paint,[[surface(t,q,(-8-6*sin(t*pi)))+Y*(max(-.3,q.x/100)*4) for q in o[int(len(o)*.60):]] for t in lin(15,.042,.967)],face=-Z,solid=11,bevel=2.3)
    def glassrow(t,dx):return [surface(1,q*t)+X*dx for q in o]
    patch('Mirror  |  rubber return',gasket,[glassrow(1,.1),glassrow(.99,4),glassrow(.933,6),glassrow(.91,4)],wrap=True,face=X,solid=2)
    patch('Mirror  |  silvered glass',mirror,[glassrow(t,4.5-1*t*t) for t in lin(12,.004,.92)],wrap=True,caps=False,face=X)
    sphere('Mirror  |  camera pod',black,(1811,982,780),(22,20,9),n=26)
    dot('Mirror  |  lens',(glasslight),(1811,982,773),-Z,6,4,20)
    pipe('Mirror  |  parting line',gasket,path([(1777,1063,824),(1739,1044,829),(1722,982,832),(1747,924,831),(1819,904,836)],5),1.19,7)
def sill():
    # Long carbon blade with an inboard lower extension
    cross=[(1532,891,127,23),(1564,960,127,35),(1607,975.95,123,41),(1764,972,119,40),
            (2016,957,119,33),(2410,934,119,29),(2785,929,118.16,29),(3140,945,119,33),
            (3405,967,121,50),(3487,966,126,45),(3502,935,128,34)]
    rows=[]
    for x,w,z,h in cross:
        rows.append([(x,w-213,z+2),(x,w-84,z+.8),(x,w-12,z),(x,w-3,z+2),(x,w,z+6),(x,w,z+h-5),(x,w-5,z+h),
           (x,w-21,z+h+3),(x,w-153,z+h+1),(x,w-218,z+h-1)])
    skin('Sill  |  aero fence',cf,rows,4,2,wrap=True,caps=True,flip=True,autosharp=.67,tension=.14)
    pipe('Sill  |  bead',satin,[(x,w-4,z+h-4) for x,w,z,h in cross],2.7,8,steps=5)
    box('Sill  |  reinforcement',satin,(2540,689,145),(1760,154,42),18)
    # Static arch behind the leading blade, visible when the door is open.
    skin('Door post  |  forward',cf,[
        [(1436,748,740),(1496,762,703),(1547,758,658),(1604,745,632),(1641,720,620)],
        [(1479,894,576),(1521,910,567),(1568,904,548),(1591,821,527),(1648,749,511)],
        [(1564,920,411),(1586,930,414),(1600,901,412),(1617,805,391),(1682,727,371)],
        [(1575,924,281),(1608,934,281),(1616,890,273),(1637,827,276),(1702,742,256)],
        [(1589,930,161),(1612,935,161),(1635,874,163),(1681,816,178),(1746,753,173)]],6,5,face=(1,1,0),solid=7)
def intake(last):
    # Cavity between the vertical blade of the door and the rear shoulder.
    top=V((2803,662,833))
    edge=[top,(2881,734,844),(2981,835,834),(3066,916,800),(3094,956,757),
          (3070,960,688),(2995,949,569),(2913,932,463),(2831,918,386),(2797,909,357)]
    seam=[V(q)+X*4 for q in doorTail]
    inner=[]
    for i,(p,q) in enumerate(zip(seam,edge)):
        h=sin(pi*i/9)
        q=V(q)
        inner.append([p,lerp(p,q,.25)+V((17,-3,0))*h,lerp(p,q,.55)+V((61,-36,-3))*h,
                      lerp(p,q,.90)+V((43,-40,-2))*h,q])
    # inboard and outboard walls fold back into the engine radiator
    skin('Side duct  |  throat',paint,[r[:2]+[lerp(r[1],r[2],.8)] for r in inner],6,5,face=Y,solid=3)
    depth=[]
    for i,r in enumerate(inner):
        p=r[-1]
        depth.append([p,p+V((2,-7,-1)),p+V((20,-24,-2)),p+V((97,-60,-10)),p+V((155,-120,-22))])
    skin('Side duct  |  outer return',paint,depth,5,4,face=(-1,-1,0),solid=3.8)
    skin('Side duct  |  blind core',cavity,[[r[0]+V((5,-15,0)),r[2]+V((43,-33,-3)),d[3],d[4]] for d,r in zip(depth,inner)],6,5,face=(-1,1,0),solid=6)
    # A recessed, warped grille traverses the entire duct
    def grilleFn(u,v,d):
        r=[curve(col,v) for col in zip(*inner)]
        p=lerp(r[1],r[3],u)
        return p+V((29+d,-25-d*.52,-5))*sin(pi*clamp(v))
    patch('Side duct  |  plenum',cavity,[[grilleFn(u,v,17) for u in lin(6,-.14,1.14)] for v in lin(31)],face=(-1,1,0))
    hexscreen('Side duct  |  stone guard',grille,lambda u,v,d:grilleFn(u/190,v/563,d),(0,186,25,547),detail(13,18),1.23,3.5)
    # Lower scoop closing under the intake.
    profiles=[last]
    for i,(x,w,z) in enumerate([(2797,909,357),(2920,917,363),(3060,924,368),(3141,935,372)]):
        profiles.append([(x,w,z),(x+7,w+4,z-4),(x+8,w+4,z-11),(x+12,w-12,z-29),(x+7,w-68,z-80),
            (x-20,w-95,196),(x-33,w-38,170),(x-40,w-6,156)])
    profiles[0]=[V(p)+X*4 for p in profiles[0]]
    skin('Side duct  |  lower guide',paint,profiles,6,5,face=Y,solid=4)
    skin('Side duct  |  junction',paint,[[seam[-1],(2737,814,372),(2739,899,353)],
        [(2770,751,389),(2772,848,376),(2764,905,355)],[(2815,834,374),(2814,899,366),edge[-1]]],4,4,face=Z,solid=5)
    return edge
for side in (-1,1):
    with section(side=side,parent='Dihedral'+suffix(side),sub='Dihedral'+suffix(side)+' | Exterior'):
        capShoulder()
        endform=lowerGlass()
        mirrors()
    with section(side=side,sub='Ductwork'+suffix(side)):
        sill()
        intakeedge=intake(endform)

