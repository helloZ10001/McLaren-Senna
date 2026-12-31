"""Rear body: hollow fenders, layered coolers, high exhaust, grille and venturi floor."""
# Each span runs out from the teardrop cabin, over the rear wheel, to the horizontal crease.
# Inlet points are shared with the carbon intake.
rearSkin=[
    list(intakeedge[:5]),
    [belt(2940),(3002,722,859),(3093,829,852),(3155,930,817),(3180,967,768)],
    [belt(3090),(3147,698,874),(3223,829,873),(3278,937,834),(3307,972,778)],
    [belt(3254),(3304,672,897),(3384,814,893),(3424,939,848),(3444,975,785)],
    [belt(3375),(3451,651,911),(3511,803,910),(3555,937,852),(3570,977,785)],
    [(3482,604,909),(3551,685,921),(3634,826,914),(3681,951,836),(3690,978,772)],
    [(3595,686,928),(3669,769,926),(3782,892,896),(3794,956,817),(3796,978.5,755)],
    [(3745,774,928),(3811,839,915),(3898,931,866),(3900,968,787),(3901,979,740)],
    [(3938,798,909),(3978,877,888),(4024,947,845),(4028,969,758),(4026,973,724)],
    [(4135,809,873),(4157,897,852),(4176,948,817),(4173,960,759),(4165,963,703)],
    [(4308,826,824),(4306,882,811),(4316,923,778),(4319,937,731),(4318,940,686)],
    [(4450,844,778),(4457,882,755),(4458,897,727),(4452,909,696),(4452,913,668)],
    [(4547,861,736),(4558,875,724),(4564,887,708),(4564,890,684),(4562,891,653)]]
tailEdge=[(4562,891,653),(4553,898,618),(4528,909,572),(4489,922,528),(4426,934,494),(4355,941,485)]
archEnds=[(2797,909,357),(2946,936,367),(3134,954,373),(3348,968,381),(3501,971,383),
          (3546,974,516),(3621,976,617),(3739,978,690),(3868,977,716),(4032,968,699),
          (4172,960,597),(4286,950,514),(4355,941,485)]
def rearFender():
    n=detail(10,6)
    crown=loft(rearSkin,n,detail(7,5))
    # Remove waviness over the wheel while retaining the forward character line.
    rails=[r[0] for r in crown[::2]]+[r[-1] for r in crown[::2]]+crown[0][::2]+crown[-1][::2]
    rails+=[(3050,755,852),(3117,881,839),(3232,816,870),(3314,943,830),(3422,861,884),
            (3500,752,911),(3612,805,915),(3688,909,882),(3781,863,910),(3860,930,871),
            (3930,952,834),(3982,893,884),(4139,877,861),(4228,916,821),(4351,896,798),
            (4484,880,750),(3794,959,823),(4055,964,770)]
    crown=fairer(rails,(0,1,1.48),.97)(crown,lambda i,j,p: .95*ramp(p.x,3010,3260)*(1-ramp(p.x,4320,4520)) if i>0 and i<len(crown)-1 and 0<j<len(crown[0])-1 else 0.)
    patch('Quarter  |  rear haunch',paint,crown,face=(0,1,1),solid=4.2,bevel=1.2)
    # Lower face is slightly concave ahead of the wheel opening.
    flank=[]
    for i,((x,y,z),(xx,yy,zz)) in enumerate(zip((p[-1] for p in rearSkin),archEnds)):
        a=V((x,y,z));b=V((xx,yy,zz))
        if i==0:
            flank.append(intakeedge[4:]);continue
        if i==len(archEnds)-1:
            flank.append(tailEdge);continue
        f=1-ramp(i,1,6)
        dr=V((-10*f,-14*f,0))
        if i>7:dr=V((4,-9,1))
        flank.append([a]+[lerp(a,b,t)+dr*sin(pi*t) for t in [.142,.416,.67,.884]]+[b])
    low=loft(flank,n,detail(5,4))
    rails=[r[0] for r in low[::2]]+[r[-1] for r in low[::2]]+low[0][::2]+low[-1][::2]
    rails+=[(2987,940,506),(3035,948,579),(3100,953,687),(3159,943,439),(3212,948,558),
            (3293,954,684),(3377,958,479),(3469,964,591),(3514,970,700),(3608,971,667),
            (3702,974,723),(3820,977,733),(4014,971,712),(4154,957,662),(4250,939,616),
            (4300,943,558),(4399,916,612),(4469,909,627),(4517,903,631)]
    low=fairer(rails,(0,1,.16),1.18)(low,lambda i,j,p:1. if 0<i<len(low)-1 and 0<j<len(low[0])-1 else 0.)
    for row in low:
        for p in row:
            if p.y>978.32:p.y=978.32+.62*(1.-exp(-(p.y-978.32)/.62))
    fold=wheel_return(low[4*n:],18,4.1)
    stitch('Quarter  |  undercut',paint,[(low,False),(fold,False)],Y,2.7,.67)
    # Long lower crease, then swept-back arch approach and the lower sill cleft.
    split=[row[-1] for row in low[:4*n+1]]
    led=[]
    for p in split:
        t=clamp((p.x-2797)/704)
        gate=1-ramp(t,.008,.57)
        a=V((mix(3138,3506,t**1.1),mix(937,965,t),203+20*t))
        m=lerp(p,a,.5)+V((25*gate,5*sin(pi*t),20*gate))
        led.append([p,p+V((7,1,-4)),p+V((18*gate+1,0,-14)),m,lerp(m,a,.78),a])
    skin('Quarter  |  sill cutaway',paint,led,1,4,face=Y,solid=4,bevel=1.4)
    strip=[row[-1] for row in led]
    patch('Quarter  |  lower return',satin,[strip,[V((p.x+4,p.y-4,178)) for p in strip],[V((p.x+24,p.y-45,157)) for p in strip]],face=Y,solid=6)
    # Wheel shadow inside each fender. The contact patches are flat, the liners are concentric.
    line=[]
    for a in lin(detail(78,42),rad(-20),rad(206)):
        r=384+2*(cos(a)**2)
        line.append([(RX+r*cos(a),941,RZ+r*sin(a)),(RX+(r+2)*cos(a),915,RZ+(r+2)*sin(a)),
                     (RX+(r+7)*cos(a),623,RZ+(r+7)*sin(a)),(RX+(r-6)*cos(a),592,RZ+(r-6)*sin(a))])
    patch('Arch liner  |  rear',lining,line,face=-Z,solid=3.5)
    out=[V(r[-1]) for r in line]
    patch('Arch liner  |  end',lining,[out,[V((mix(RX,p.x,.49),p.y,mix(RZ,p.z,.46))) for p in out]],face=Y,solid=4)
    # Rear wheel air fence, with a curved outer edge and recessed vertical reflector.
    cover=[[(3927,966,707),(3986,966,705),(4041,965,696)],
           [(4017,971,681),(4076,970,667),(4126,967,637)],
           [(4114,971,623),(4169,968,590),(4210,966,552)],
           [(4185,971,534),(4236,968,518),(4285,961,500)],
           [(4236,971,424),(4305,959,452),(4359,945,480)]]
    skin('Rear arch  |  air fence',cf,cover,6,6,face=Y,solid=3.86,bevel=1.32)
    pipe('Rear arch  |  reflector recess',gasket,[(4070,970,654),(4121,971,612),(4157,971,566),(4184,972,511)],5.92,10,steps=5)
    pipe('Rear arch  |  red reflector',red,[(4073,973,654),(4124,974,612),(4161,974,566),(4187,974,512)],4.16,11,steps=5)
    # Lacquered carbon face at the rear of the arch follows all the way around the corner.
    edge=[r[0] for r in crown[4*n:]]+crown[-1][1:]+low[-1][1:]
    ret=[]
    for i,p in enumerate(edge):
        t=i/(len(edge)-1)
        d=ramp(t,.22,.5)
        h=3.8*ramp(t,.84,1)
        ret.append([p+Z*.7-Y*h,p+V((d*3,-5-h,1)),p+V((-2,-22,-9)),p+V((-7,-41,-29)),p+V((-28,-65,-60+19*d))])
    skin('Quarter  |  carbon blade edge',cf,ret,1,4,face=(1,-1,0),solid=5,bevel=1.35)


run('deck')
def tail_strip():
    # The rear light sits very deep in its own narrow slot beneath the trailing edge.
    def end(y):
        q=y/855
        return V((4565-48*q*q,y,680+11*q*q))
    rows=[]
    for y in lin(37,0,866):
        a=end(y)
        rows.append([a-X*72-Z*42,a-X*60-Z*85,a-X*26-Z*77,a-X*15-Z*62,a-X*6-Z*11,a-X*5,a-X*24+Z*5])
    skin('Tail  |  smoked plinth',black,rows,1,3,face=X,solid=4)
    a,b=349,831
    def px(y,z,x=0):return end(y)+X*x+Z*(z-39+5*(y-335)/490)
    loops=[]
    for y in lin(49,a,b):
        w=min(1.,sqrt(max(.0001,min(y-a,b-y)/18)))
        loops.append([px(y,dz*w,dx) for dx,dz in [(-41,20),(-22,24),(-8,18),(-3,11),(0,0),(-7,-15),(-23,-18),(-38,-14)]])
    skin('Tail  |  ruby optic',red,loops,1,4,wrap=True,caps=True,autosharp=.7)
    pipe('Tail  |  LED light guide',ledred,[px(y,0,.7) for y in lin(35,363,819)],5.3,12)
    pipe('Tail  |  lens return',red,[px(y,9,-1.6) for y in lin(35,367,815)],1.7,8)
    if HD:
        b1=Batch()
        for y in lin(71,365,817):
            b1.add(*boxdata(px(y,6,-1.5),(1.2,1.1,9)))
        b1.done('Tail  |  optical facets',ledred,smooth=False)
    # packing and lamp mounts
    beam('Tail  |  light mount',trim,px(366,0,-84),px(808,3,-83),62,58,12,Z)
def vf(y,z,d=0):
    return V((4501-61*(y/890)**2-17*((z-550)/94)**2+d,y,z+6*(y/890)**2))
def grille_and_badges():
    hexscreen('Rear grille  |  honeycomb',grille,lambda u,v,d:vf(u,v,-d),(-870,870,474,665),detail(27,32),2.68,5.6,lambda u,v:v<616 or abs(u)<340,.67)
    # Framed honeycomb with a row of small punched holes above the cells
    for s in [-1,1]:
        with section(side=s):
            patch('Rear grille  |  upper land',grille,[[vf(y,604,-4),vf(y,618,2),vf(y,642,-3)] for y in lin(27,301,864)],face=X,solid=4)
            holes=Batch()
            for y in lin(25,322,852):
                cylinder_to(holes,vf(y,616,1),X,3.65,3.4,12)
            holes.done('Rear grille  |  perforations',cavity,smooth=False)
    # Floating McLaren plaque above the net with rear camera and separate speedmark.
    shape=rounded([(-210,670),(-173,604),(-150,600),(124,600),(165,615),(193,670)],12,5)
    extrude('Tail  |  badge carrier',satin,[(4553,p.x,p.y) for p in shape],-X*46,5)
    logotype('Tail',(4554,0,627),Y,Z,221,alloy,2.5)
    cylinder('Camera  |  bezel',black,(4550,-151,636),(4559,-151,636),16,32,2)
    cylinder('Camera  |  lens',(darkmetal),(4559,-151,636),(4560,-151,636),10,32)
    sphere('Camera  |  optic',glassdark,(4560,-151,636),(6,10,10),n=28,m=10)
    center=vf(591,552,12)
    box('Senna  |  plate',black,center,(13,206,48),6,rotation('Z',5.4))
    senna_type(center+V((6.5,24,0)),norm((-.095,1,0)),Z,18.5,white)
    senna_mark(center+V((17,-64,0)),norm((-.095,1,0)),Z,39,white,thickness=.82)
def diffuser():
    # The upper crash bar is interrupted by the short central recess for the plate.
    def rail(y):
        a=abs(y);t=a/957
        lift=20*(1-ramp(a,275,352));drop=18*ramp(a,875,957)
        x=4748.48-53*t*t-151*t**8-26*(1-ramp(a,225,316));h=467+lift-drop
        return V((x,y,h))
    # Carry the bar across the whole width without a shading seam.
    rows=[]
    ys=both([rail(y) for y in lin(56,0,948)])
    for a in ys:
        y=abs(a.y)
        h=ramp(y,847,960)
        p=V((4347-32*h,a.y,481))
        rows.append([p,p.lerp(a,.61)+Z*9,a-X*19+Z*6,a-X*6+Z*4,a,a+V((-1,0,-20)),a-X*6-Z*46,
                     a-X*12-Z*58,a-X*21-Z*62,a-X*87-Z*65,p-Z*65])
    skin('Diffuser  |  bumper beam',cf,rows,1,4,face=X,solid=5,bevel=2,tension=.27)
    # Centre stay, aerodynamic openings and vertical fences.
    outer=[]
    for t in lin(33):
        x=mix(3350,4685,t)
        w=566+290*ramp(t,.53,1)
        h=120+122*t**3.8
        outer.append([V((x-61*abs(q)**5,w*q,h+10*(q*q)+17*ramp(t,.62,.93)*(1-ramp(abs(q),.10,.26)))) for q in lin(46,-1,1)])
    patch('Diffuser  |  main expansion plane',satin,outer,face=-Z,solid=16,bevel=4)
    pipe('Diffuser  |  rounded lip',cf,[p+Z*6 for p in outer[-1]],9.,12)
    for s in [-1,1]:
        with section(side=s):
            # Each fence is cut from its own curved vertical panel.
            for j,y in enumerate([380,555,731]):
                start=3720+128*j
                end=4666-60*(y/857)**5
                rows=[]
                for x in lin(28,start,end):
                    f=(x-start)/(end-start)
                    hh=120+122*((x-3350)/1335)**3.8
                    a=y*(.73+.27*f**1.45)
                    z=116+4*sin(f*pi)+12*f**8
                    rows.append([(x,a,hh+4),(x,a-1,z+.74*(hh-z)),(x,a-6,z+6),(x-5,a-6,z)])
                skin('Diffuser  |  fin '+str(j+1),cf,rows,1,3,face=Y,solid=10,off=0,bevel=2)
            for i,(y,z) in enumerate([(163,279),(392,253),(615,264)]):
                a=rail(y);b=rail(y+29)
                shape=[(4190,y,418),(a.x-50,y,a.z-52),(a.x-27,y+8,332),(a.x-73,y,z),(4396,y,z-20),(4228,y,184)]
                extrude('Diffuser  |  upper vane',cf,shape,Y*(12 if i else 19),3.8)
            # curving spat behind the rear tyre, returning to the diffuser.
            surf=[[(4230,961,423),(4305,956,453),(4359,940,479),(4478,924,475),(4578,905,459)],
                  [(4250,957,349),(4328,955,378),(4413,945,404),(4510,935,422),(4581,911,426)],
                  [(4255,957,268),(4323,953,284),(4392,946,308),(4485,940,352),(4593,923,414)],
                  [(4251,944,217),(4325,945,227),(4397,946,242),(4494,939,286),(4587,929,381)],
                  [(4248,925,187),(4319,931,191),(4396,934,197),(4490,928,241),(4569,909,331)]]
            skin('Diffuser  |  wheel spat',satin,surf,5,5,face=Y,solid=14,bevel=3.5)
            sidewall=[r[-1] for r in surf]
            skin('Diffuser  |  wheel spat return',satin,[sidewall,[(4644,857,469),(4640,863,430),(4633,870,402),(4615,875,361),(4558,863,282)],
                 [(4641,843,435),(4637,851,401),(4624,855,364),(4606,850,307),(4547,819,241)]],4,4,face=X,solid=9,bevel=2.3)
            skin('Diffuser  |  undertray return',satin,[surf[-1],[(4240,844,178),(4312,861,186),(4399,863,204),(4501,859,224),(4575,856,278)],
                [(4245,670,158),(4320,735,166),(4396,770,185),(4490,790,211),(4606,821,237)]],4,4,face=-Z,solid=9)
            # reflector and proximity sensors
            beam('Rear  |  reflector surround',trim,(4660,673,383),(4604,870,389),48,31,10,Z)
            beam('Rear  |  reflector',red,(4674,682,384),(4623,862,389),25,9,4,Z)
            for y in (464,889):
                p=rail(y)-Z*23;u=norm((1,.07+.25*ramp(y,600,891),.06))
                dot('PDC  |  ring',gasket,p-X*2,u,12,5,24)
                dot('PDC  |  sensor',trim,p+X,u,8.3,2.8,24)
            # Inboard shadow wall covers the back face of the tyre.
            box('Rear  |  inner shroud',cavity,(4287,739,349),(49,441,307),21)
    # Small reversing strip and middle tray
    box('Reverse  |  cowl',trim,(4683,0,262),(24,222,42),9)
    box('Reverse  |  lens',glasslight,(4696,0,263),(7,88,14),3)
    for j in range(-3,4):
        box('Reverse  |  emitter',alloy,(4694,j*11,263),(5,7,8),1.7)
    box('Rear  |  crossmember',trim,(4210,0,535),(92,1252,138),22)
for s in (-1,1):
    with section(side=s):
        rearFender()
        deck()
        tail_strip()
exhaust()
grille_and_badges()
diffuser()
