"""Continuous engine deck. Lateral interpolating rails share positions with the
glazing and cooling wells. A shaped open heat shield returns to the three sleeves.
"""
def dhood(x):
    return 827.7-.344*(x-4148)
def aftLip(y):
    t=y/855
    return V((4559-42*t*t,y,686.3+13.1*t*t))
def deck():
    global shieldhalf
    n=detail(7,5);m=detail(24,16)
    B=gutter(3444);C=gutter(3732);E=V(rearSkin[7][0])
    target=[(3620,443,935),(3681,385,921),(3776,332,904),(3890,301,889),(4014,277,861),
            (4139,261,827),(4228,273,802),(4299,303,767),(4345,416,739),
            (4365,634,726),(4384,819,718),aftLip(855)]
    # Right half of the open heat shield finishes on the trailing lip.
    inside=[B,gutter(3591),C,(3845,160,896),(3969,121,870),(4064,102,849),
            (4167,103,dhood(4167)),(4257,177,dhood(4257)),(4343,171,dhood(4343)),(4440,148,dhood(4440)),
            (4514,128,dhood(4514)),aftLip(114)]
    inside=list(map(V,inside));target=list(map(V,target))
    ia=path(inside,n,tension=.1);oa=path(target,n,tension=.12)
    for i in range(n*2+1):ia[i]=gutter(mix(3444,3732,i/(2*n)))
    # Deliberately flat trailing edge. Project centreline data across the plane
    # so both halves have the same tangent at y = 0.
    ctrs=[(3732,0,927),(3849,0,900),(3969,0,871),(4060,0,850),(4148,0,827.7)]
    R=[V(r[0]) for r in rearSkin[4:8]]
    rail=path([r[0] for r in rearSkin],n)[4*n:7*n+1]
    guides=ia[::2]+oa[::2]+rail[::2]+[buttress(1,v) for v in lin(9)]+[roof(3732,v) for v in lin(10)]
    guides+=[(3505,582,928),(3560,537,940),(3677,651,938),(3749,358,914),(3898,232,887),
             (4174,198,816),(4270,217,781),(4385,345,733),(4407,509,724),(4428,669,720),
             (4478,682,711),(4466,460,713),(4498,287,707),(4528,224,698)]
    guides+=[aftLip(y) for y in lin(14,114,855)]
    guides+=[reflect(p) for p in guides if p[1]<=335]+ctrs
    surface=fairer(guides,Z,1.25)
    def bridge(a,b):return [lerp(a,b,t) for t in lin(m)]
    # Painted spar up to the trailing edge, with separate fields across the centre.
    main=[bridge(a,b) for a,b in zip(ia,oa)]
    # The last span fans outward along a curved edge instead of leaving a
    # degenerate triangle by the inner wall of the wing.
    for i in range((len(target)-2)*n,len(main)):
        for j,p in enumerate(main[i]):
            f=ramp(i,(len(target)-2)*n,(len(target)-1)*n)
            p.x+=f*(aftLip(p.y).x-lerp(inside[-1],target[-1],j/m).x)
    main=surface(main,lambda i,j,p:0 if j in (0,m) else 1)
    main[-1]=[aftLip(p.y) for p in main[-1]]
    # A separate fillet closes the sector between the window, roll hoop and shoulder.
    left=[buttress(1,1-q) for q in lin(m)]
    fillet=[]
    for i,f in enumerate(lin(3*n)):
        a=lerp(B,target[0],f)
        b=rail[i]
        row=[lerp(a,b,q)+(1-f)*(left[j]-lerp(B,rail[0],q)) for j,q in enumerate(lin(m))]
        fillet.append(row)
    fillet=surface(fillet,lambda i,j,p:0 if i==0 or j==m else 1)
    # Place the joint exactly on the same fitted chart on both sides of the boundary.
    fillet[-1]=main[0]
    # Centre accessible fastener hatch. The curved glass edge is used verbatim.
    field=[]
    for i,p in enumerate(path(ctrs,n)):
        line=[]
        for j,q in enumerate(lin(m)):
            pt=lerp(p,ia[2*n+i],q)
            delta=roof(3732,q)-lerp(roof(3732,0),C,q)
            pt+=delta*(1-ramp(i,0,n*1.4))
            if i>n*3:pt.x+=ramp(i,n*3,n*4)*(-19*q*(1-q))
            line.append(pt)
        field.append(line)
    field=surface(field,lambda i,j,p:0 if i==0 or j==m or j==0 else 1.)
    field[-1]=[V((p.x,p.y,dhood(p.x))) for p in field[-1]]
    oilHatch(field[:2*n+1])
    pipe('Deck  |  dividing seal',gasket,[p-Z*.6 for p in field[2*n]],2.07,9)
    pipe('Deck  |  side seal',gasket,[p-Z*.95 for p in ia[2*n:4*n+1]],2.1,8)
    # All three adjacent panels welded into one clamshell for each side.
    stitch('Deck  |  rear clamshell',paint,[(fillet,False),(main,False),(field[n*2:],False)],Z,4.7,1.31)
    opening=oa[:-n]
    # Radius the return and build a sealed dark well below the fins.
    depth=[]
    for i,p in enumerate(opening):
        t=i/(len(opening)-1)
        d=norm((.9-2.2*ramp(t,.51,.884),1.-.9*ramp(t,.68,.86),0))
        depth.append([p,p+d*2.6-Z*3,p+d*.22-Z*10,p-d*6-Z*28,p-d*16-Z*108])
    skin('Deck  |  cooling well return',paint,[r[:4] for r in depth],1,4,face=Y,solid=3)
    patch('Deck  |  inside return',satin,[r[3:] for r in depth],face=Y,solid=3)
    edge=main[-1]
    patch('Deck  |  trailing lip',paint,[edge,[p+X*4.8-Z*1.8 for p in edge],[p+X*6.1-Z*5 for p in edge],
        [p+X*4.8-Z*11 for p in edge],[p+X*.3-Z*14 for p in edge],[p-X*42-Z*17 for p in edge]],face=X,solid=3,bevel=.85)
    # Aperture boundary in the same order as the rim of the exhaust insert.
    shieldhalf=field[-1]+ia[6*n+1:]
    # Inner wall from the flared upper rail to the carbon cooling slats.
    outerrail=path([r[0] for r in rearSkin],n)[7*n:]
    wall=[]
    for i,p in enumerate(outerrail):
        f=i/(len(outerrail)-1)
        g=ramp(f,0,.30)
        floor=lerp(E,target[-2],f*.964)+V((-14,9,-28))*sin(pi*f)
        floor.y=mix(p.y-23*g,floor.y,.51)
        floor.x=mix(p.x-27*g,floor.x,.50)
        floor.z=min(p.z-12, floor.z-28*g)
        wall.append([p-Y*4+Z*2,lerp(p,floor,.21)-Y*12,lerp(p,floor,.82)-Y*17,floor-Y*19-Z*76])
    skin('Cooler  |  outer duct',cf,wall,1,4,face=-Y,solid=5.5,bevel=1.35)
    skin('Cooler  |  shroud',cavity,[[(3471,373,891),(3612,536,878),(3850,753,865)],
         [(3693,267,831),(3853,538,805),(3980,809,807)],
         [(4253,232,696),(4236,554,671),(4255,827,680)],
         [(4444,201,683),(4455,542,646),(4456,851,645)]],6,7,face=Z,solid=6)
    # Distinct overlapping blades, their exit slots open to the well below.
    # Coordinates progress from the central spine toward the rear wheel.
    slats=[
        [(3635,438,911,135),(3734,498,923,116),(3768,621,919,117),(3807,737,910,106),(3828,783,908,97)],
        [(3759,345,888,174),(3812,417,903,147),(3866,568,899,152),(3899,694,886,140),(3920,793,885,122)],
        [(3916,297,857,193),(3971,408,874,196),(4020,539,868,197),(4041,698,862,171),(4044,807,862,152)],
        [(4101,272,815,166),(4150,353,829,174),(4193,512,835,157),(4201,676,838,142),(4198,810,828,129)]]
    for j,spec in enumerate(slats):
        # Chord gets slightly narrower at each end. Rounded, rolled trailing edges.
        rows=[]
        for x,y,z,d in spec:
            rows.append([(x+u*d,y,z+v-(.124 if j==0 else .195)*u*d) for u,v in [(0,1),(.04,8),(.36,12),(.92,6.7),(1,1),(.987,-7),(.924,-10),(.30,-16),(.023,-11)]])
        skin('Cooler  |  louvre '+str(j+1),cf if j in [1,3] else satin,rows,5,4,wrap=True,caps=True,tension=.21,autosharp=.78)
    # Corner of the cooling shroud closes the space behind the stop lamp.
    skin('Rear  |  inside cheek',satin,[[(4483,834,710),(4479,853,742),(4440,833,724)],
        [(4522,818,646),(4504,844,648),(4492,849,642)],
        [(4452,799,534),(4445,836,541),(4424,877,543)],[(4377,819,476),(4364,866,485),(4347,915,487)]],5,6,face=(1,-1,0),solid=8)


def exhaust():
    from mathutils.geometry import tessellate_polygon
    # Laid into the actual opening of the deck. No solid sheet behind the tips.
    rim=both(shieldhalf)
    # The open aft edge is independently rolled down above the rear badge.
    rim.extend([aftLip(y) for y in lin(18,114,-114)[1:-1]])
    c=V((4350,0,dhood(4350)));N=norm((.344,0,1))
    def shrink(s,h=0):
        return [lerp(c,p,s)+N*h for p in rim]
    patch('Exhaust  |  lip seal',gasket,[shrink(1.005,-7),shrink(1.,1),shrink(.983,2),shrink(.954,-6)],wrap=True,face=N,solid=2.6)
    patch('Exhaust  |  saddle',darkmetal,[shrink(.997,-3),shrink(.981,3.1),shrink(.953,4.1),shrink(.847,2.6),
           shrink(.821,0),shrink(.813,-6),shrink(.794,-11)],wrap=True,face=N,solid=3.8,bevel=.69)
    outside=shrink(.813,-9.7)
    holes=[]
    for j,(dx,dy,rx,ry) in enumerate([(-56,-61,64,51),(-56,61,64,51),(76,0,66,54)]):
        name='Inconel '+str(j+1)
        def point(k,d=0,h=0):
            q=cos(k);w=sin(k)
            x=dx+(rx+d)*spow(q,.9)
            y=dy+(ry+d)*spow(w,.897)*(1-.06*q)
            return c+V((x,y,-x*.344))+N*h
        def path1(d,h):
            return [point(k,d,h) for k in ang(detail(63,37))]
        holes.append(path1(4.7,-9.7))
        patch(name+'  |  trim',nero,[path1(6.1,-10.8),path1(5.2,-8),path1(1.6,-7.2),path1(-.1,-15)],wrap=True,face=N,solid=1.75)
        patch(name+'  |  collector',heat,[path1(.2,-20),path1(.1,-9.8),path1(.6,-4),path1(1.2,1.4)],wrap=True,flip=True)
        patch(name+'  |  flame cut',bronze,[path1(1.27,1.21),path1(1.58,3.12),path1(.89,4.77),path1(.1,5.1)],wrap=True,flip=True)
        patch(name+'  |  rolled titanium',alloy,[path1(.4,5),path1(-.36,5.4),path1(-1.91,5.05),path1(-2.42,4.1),path1(-2.6,1.44)],wrap=True,flip=True)
        patch(name+'  |  sleeve',darkmetal,[path1(-2.5,1.58),path1(-3,-11),path1(-5,-26),path1(-6,-39)],wrap=True,flip=True)
        deep=path1(-8.3,-71)
        patch(name+'  |  bore',cavity,[path1(-5.9,-38),deep],wrap=True,flip=True)
        mesh(name+'  |  throat',cavity,deep,[tuple(range(len(deep)))],face=N,smooth=False)
        if HD:
            perfs=Batch()
            for row in range(3):
                for k in ang(44):
                    t=k+row*(pi/44)
                    n=norm(X*cos(t)+Y*sin(t)-Z*cos(t)*.344)
                    a=point(t,-3.42-row*.496,-7.5-row*7)
                    cylinder_to(perfs,a,n,1.88,1.38,9)
            perfs.done(name+'  |  perforation',cavity,smooth=False)
    loops=[outside]+holes
    flat=[[V((v.x,v.y,0.)) for v in loop] for loop in loops]
    fs=tessellate_polygon(flat)
    vs=[v for loop in loops for v in loop]
    mesh('Exhaust  |  open insert',black,vs,fs,face=N,solid=3.7,bevel=.35)
    log('Exhaust openings', len(fs),'triangles, expected',len(vs)+4)
    line=[aftLip(y) for y in lin(30,-115,115)]
    patch('Exhaust  |  aft return',darkmetal,[line,[p+X*4.65-Z*1.26 for p in line],[p+X*5.1-Z*6.4 for p in line],[p+X*3.8-Z*16 for p in line],
             [p-X*17-Z*19 for p in line]],face=X,solid=2.1,bevel=.8)
