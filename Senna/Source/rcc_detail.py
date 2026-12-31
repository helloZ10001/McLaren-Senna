"""Running-gear hardware. Separate fasteners, end fittings, seals and cable routes."""
def ear_kit(p):
    # Wrap the ear pair with a back plate and an adjustment slot.
    box('Subframe  |  back plate',magnesium,p-58.*Y,(84,8,61),3.4)
    for d in (-1,1):
        n=X*d
        ring('Bearing  |  flange',darkmetal,p+n*31.,n,12.1,19.,6.,24,1.)
        ring('Bearing  |  bushing',gasket,p+n*33.5,n,10.,16.75,4.,26,.72)
        if not HD:continue
        ring('Subframe  |  washer',bolt,p+n*44,n,9.,14.,2.93,24,.54)
        dot('Subframe  |  nut',alloy,p+n*49.41,n,11.27,8.4,6,bevel=.59)
        dot('Subframe  |  stud',darkmetal,p+n*53.6,n,6.1,4.43,19,bevel=.45)
        torus('Subframe  |  lock washer',darkmetal,p+n*45.85,n,10.9,1.,18,6)
        dot('Subframe  |  socket',gasket,p+n*55.71,n,4.15,.612,6,bevel=.1)
        # A dab of inspection paint on each nut.
        beam('Subframe  |  witness mark',gold,p+n*53.88+Z*5.3,p+n*53.88+Z*9.,.57,2.11,0,X)
        q=p-Y*62+n*25.
        dot('Subframe  |  bolt',darkmetal,q,Y,9.3,11,6,bevel=.56)
        ring('Subframe  |  strap',bolt,q-1.*Y,Y,8.5,12.,3.,20,.31)

def pressure_hardware(a,n,u,v,L):
    # Hydraulic accumulator, caps, collars and paired high pressure couplings.
    b=a+u*68.
    axis=norm(-u+v*1.4)
    for pos,sgn in [(37,-1),(162,1)]:
        end=b+n*pos;wand=n*sgn
        ring('RCC II  |  crimp',darkmetal,end-wand*6,n,22.7,26.,3.,32,.62)
        torus('RCC II  |  O-ring',gasket,end-wand*2.9,n,24.,.48,38,6)
        dot('RCC II  |  union foot',darkmetal,end+wand*2.5,n,12.5,7.1,6,bevel=.7)
        dot('RCC II  |  hex',alloy,end+wand*8.74,n,10.28,7.15,6,bevel=.6)
        if sgn==1:ring('RCC II  |  ferrule',bolt,end+wand*16,n,6.29,8.66,12,20,.91)
        else:dot('RCC II  |  valve cap',gasket,end+wand*13,n,8.1,6.,18,bevel=1.2)
    for i in [52.,136.]:
        ring('RCC II  |  canister strap',darkmetal,b+i*n,n,23.67,26.,10.,34,.85)
        ring('RCC II  |  bright lip',alloy,b+(i+3.25)*n,n,25.54,26.16,1.17,36,.34)
    if HD:
        # Curved stencilling follows the surface of the cylinder.
        def print_band(label,h,width,high,ma):
            vs,fs=glyphmesh(label,.007,.057,1.195,.013)
            lo=np.min(vs,axis=0);hi=np.max(vs,axis=0)
            points=[]
            for x,y,z in vs:
                t=SIDE*width/24*((x-lo[0])/(hi[0]-lo[0])-.5)
                length=h+high*((y-lo[1])/(hi[1]-lo[1])-.5)
                angle=u*cos(t)+v*sin(t)
                points.append(b+n*float(length)+angle*(24.047+z*5))
            mesh('RCC II  |  '+label,ma,points,fs,flip=SIDE<0,smooth=False)
        print_band('R C C   I I',101.,47.6,8.,white)
        print_band('HYDRAULIC',91.,41.6,3.86,alloy)
        for h in [82.,112.]:
            ring('RCC II  |  label rule',white,b+n*h,n,23.91,24.154,.82,46,.14)
        for off in range(8):
            dist=57.25+off*3.87
            ring('RCC II  |  thread',bolt,a+n*dist,n,29.3,30.85,1.45,40,.43)
        # Charge hose compression fitting at the damper.
        A=a+n*178+u*17
        dot('RCC II  |  inlet',bolt,A,u,12.,30.,20,bevel=1.)
        dot('RCC II  |  inlet lock',gold,A+u*14,u,11.,9.,6,bevel=.68)
        pipe('RCC II  |  elbow',darkmetal,[A+u*15,A+u*23,A+u*26+n*7,A+u*25+n*16],6.74,12,steps=4)
        for d in [39,L-72]:
            q=a+n*d
            torus('RCC II  |  damper boot clip',alloy,q,n,24.3,1.41,33,6)

def flex_lines(A,front):
    # Both lines terminate at a physical connector on the subframe.
    b0=A(157,818 if front else 834,20)
    b1=A(164,398,143)
    brake=[b0,A(171,781,23),A(198,734,63),A(223,671,128),
           A(228,589,161),A(209,490,177),A(174,430,157),b1]
    pipe('Brake  |  braided line',insulate,brake,5.05,detail(12,8),steps=6)
    for p,t in [(b0,norm(brake[1]-b0)),(b1,norm(brake[-2]-b1))]:
        dot('Brake  |  compression sleeve',bolt,p+t*8.6,t,7.1,21.2,16,bevel=.72)
        dot('Brake  |  union nut',alloy,p+t*1.1,t,9.21,10.7,6,bevel=.67)
        if HD:
            for h in [8,10,12,17]:
                torus('Brake  |  swage',darkmetal,p+t*h,t,7.12,.5,16,6)
    c0=A(32,756,29);c1=A(-123,394,144)
    cable=[c0,A(-25,695,3),A(-80,635,42),A(-136,555,146),A(-153,497,169),A(-143,432,166),c1]
    pipe('ABS  |  harness',insulate,cable,3.39,9,steps=6)
    for p in [b1,c1]:
        box('Lines  |  bulkhead plate',darkmetal,p-Y*9-Z*6,(39,7,54),2.25)
        dot('Lines  |  socket',bolt,p-Y*6,Y,13.7,21.,6,bevel=1.24)
        dot('Lines  |  gasket',gasket,p+Y*6,Y,11.1,6.,16,bevel=1.)
        dot('Lines  |  port',nero,p-Y*14,Y,10.1,9.,18,bevel=.6)
        dot('Lines  |  bore',cavity,p-Y*18,Y,6.8,2.,18,bevel=.5)
        addbolts('Lines  |  mount',alloy,[p+X*k-Y*8-Z*21 for k in (-10,10)],Y,4.7,8.,6,False)
    box('ABS  |  signal plug',nero,c0,(19,27.,16),3.2)
    box('ABS  |  safety lock',redtag,c0-Y*12,(14,6,17),1.3)
    for h in range(5):
        d=norm(cable[1]-c0);p=c0+d*(14+h*2.7)
        torus('ABS  |  strain relief',gasket,p,d,4.1,.99,12,6)
    if HD:
        for seq in (brake,cable):
            pos=seq[4];d=norm(seq[5]-seq[3])
            ring('Line  |  chafe band',gasket,pos,d,3.2,6.,26.,14,.94)
            ring('Line  |  hose index',bolt,pos+d*8,d,5.55,6.22,2.2,15,.51)

