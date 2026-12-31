"""Secondary castings, pressed shields, clipped piping and powertrain fittings."""
def shroud_detail(grid):
    # Sweep the bead dies over the surface in its own two coordinates.
    def f(t,k):
        row=[curve(col,t) for col in zip(*grid)]
        return curve(row,k)
    def frame(t,k):
        a=norm(f(t+.001,k)-f(t-.001,k))
        b=norm(f(t,k+.001)-f(t,k-.001))
        n=a.cross(b).normalized()
        return f(t,k),a,n.cross(a),n
    for t in [0,1]:
        pipe('Thermal  |  folded return',shield,[f(t,k) for k in lin(31)],2.1,7)
    for i,t0 in enumerate([.094,.22,.40,.58,.735,.88]):
        rows=[]
        for k in lin(24,.124,.921):
            t=t0+.019*sin(pi*(k-.17))
            q,a,b,n=frame(t,k)
            depth=3.93*ramp(k,.124,.195)*(1.-ramp(k,.838,.921))
            rows.append([q+a*w+n*(h*depth-.72) for h,w in [(0,-7.1),(.42,-4.5),(.92,-3),(1.,0),(.91,3),(.42,4.5),(0,7.1)]])
        patch('Thermal  |  press rib',shield,rows,face=Y,solid=1.)
    for t in [.021,.303,.661,.964]:
        for k in (.09,.91):
            c,u,v,n=frame(t,k)
            dot('Thermal  |  countersink',bolt,c+n*1.5,n,8.5,3.1,22,bevel=.8)
            dot('Thermal  |  screw',darkmetal,c+n*3.3,n,5.4,2.7,6,bevel=.27)
            dot('Thermal  |  socket',trim,c+n*4.81,n,2.82,.72,6)
    # Oval boss with manufacturing mark, captured by a pair of wire clips.
    c,u,v,n=frame(.495,.644)
    c+=n*4.3
    plate=rounded([c+u*i+v*j for i,j in [(-32,-10),(-32,10),(32,10),(32,-10)]],3.7)
    extrude('Thermal  |  identification plate',darkmetal,plate,n*1.9,.46)
    textobj('Thermal  |  component ID',alloy,'M840TR',c+n*2.3,-u*SIDE,-v,8.4,.48,.09,1.14)
    addbolts('Thermal  |  plate rivets',bolt,[c+u*i+n*1.98 for i in [-27,27]],n,1.34,1.4,10)
def exhaust_detail():
    for side in [-1,1]:
        with section(side=side):
            # The intercooler end is open internally and seats against the
            # associated side cooler when the vehicle is assembled.
            d=norm((26,60,89));q=V((3089,607,431))
            ferrule('Charge  |  band',q-d*19,d,42.,19,bolt,2.1,True)
            bellows('Charge  |  flexible boot',q+d*22,d,42.2,55,5,hoserubber)
            lathe('Charge  |  spigot',alloy,q,d,[(39,35),(56,35),(61,37),(65,37),(68,35),(72,35),(72,32),(39,32)],30,autosharp=.77)
            dot('Charge  |  inner wall',gasket,q+d*47,d,33,3,26)
            ferrule('Charge  |  retainer',q+d*47,d,39,9,bolt,1.08)
            # Controlled exhaust coloration in the HAZ of each weld.
            pipepath=[(3512,423,368),(3597,423,368),(3652,391,419),(3725,330,481),(3885,295,520),(4028,232,546),(4092,152,582)]
            for t in [.208,.32,.416,.721,.812]:
                ctr=curve(pipepath,t)
                n=norm(curve(pipepath,t+.0006)-curve(pipepath,t-.0006))
                ring('Exhaust  |  heat band',heat,ctr,n,47.9,50.1,6.8,detail(39,23),.47)
                torus('Exhaust  |  weld bead',alloy,ctr,n,50.3,1.08,detail(34,23),7)
            # Saddle joints, a high-pressure tapping and its safety wire.
            dir=norm((160,-35,39));c=V((3725,330,481))
            cc=c+dir*54+Y*78
            dot('Exhaust  |  takeoff',darkmetal,cc,Y,12,24,6,bevel=1.)
            dot('Exhaust  |  union',alloy,cc+Y*17,Y,8,15,8,bevel=.7)
            hood=[cc+Y*21,cc+Y*32+Z*4,(3707,435,563),(3636,429,563),(3592,374,580),(3551,301,631)]
            pipe('Exhaust  |  sensor braid',insulate,hood,5.85,10,steps=6)
            for t in [.21,.515,.77]:
                p=curve(hood,t)
                n=norm(curve(hood,t+.001)-curve(hood,t-.001))
                ferrule('Exhaust  |  heat wrap',p,n,6.45,11,bolt,.73)
            # Ribbed band clamp and slotted spindle on each catalytic section.
            for t in [36,131]:
                q=c+dir*t
                ferrule('Exhaust  |  sleeve',q,dir,85.74,11,magnesium,1.42,True)
                dot('Exhaust  |  lock',darkmetal,q+Y*83,Y,6.41,10,6)
            q=V((3713,377,606))
            beam('Exhaust  |  loom standoff',bolt,q-Z*85,q,10,9,1.7,X)
            ring('Exhaust  |  lead clip',darkmetal,q,X,5.3,10.5,9,19,.8)
            # Add an authentic hose-clamp structure around the intake elbows.
            for p,d,r in [((3450,192,832),(.267,1,.15),66.5),((3091,494,536),(-.37,.12,-1),60.5)]:
                ferrule('Induction  |  collar',p,d,r,12,alloy,1.2,True)
            plug=V((3341,264,723));x=norm((1,.2,.08))
            pipe('Induction  |  vacuum',hoserubber,[(3462,238,821),(3482,248,739),plug,(3168,253,722),(3153,275,701),(3141,325,657)],6,10,steps=5)
            ferrule('Induction  |  attenuator',plug,x,13,33,nero,1.3)
            for i in [-16,16]:
                ferrule('Induction  |  quick union',plug+x*i,x,9.4,16,bolt,1.23)
            # Compact control plug on each bank, with coloured lock and cable strain relief.
            for i in (0,1):
                q=V((3518+i*17,208+i*54,663-i*18))
                box('Engine  |  connector shroud',trim,q,(51,31,23),4.2)
                box('Engine  |  plug tab',redtag,q+V((15,0,11.72)),(8.2,22,3),1.4)
                bellows('Engine  |  cable gland',q+X*31,X,9.5,21,4,insulate)
                pipe('Engine  |  signal',insulate,[q+X*40,q+X*54-Z*4,(3570,263+i*22,603),(3540,326,534)],5.94,9,steps=5)
def transmission_detail():
    # Cast, stepped end cap. The bolt circle appears through the rear venturi.
    q=V((4213,0,347))
    ring('SSG  |  machined land',bolt,q,X,43,47,5,52,1.12)
    dot('SSG  |  recess',darkmetal,q+X*.34,X,42.5,4.8,52,bevel=2.4)
    dot('SSG  |  access plug',alloy,q+X*4,X,21,8,12,bevel=1.6)
    dot('SSG  |  key socket',trim,q+X*8,X,10.67,1.4,6)
    for a in ang(8,pi/8,pi/8+tau):
        b=V((0,cos(a),sin(a)))
        beam('SSG  |  end rib',magnesium,q+b*43-X*3,q+b*72-X*3,7,7,1.1,X)
    # Oil, level and clutch lines. Flanged output shafts and axial splines.
    for s in (-1,1):
        with section(side=s):
            h=V((3884,212,340))
            ring('SSG  |  face seal',darkmetal,h,Y,32,78,9,62,.7)
            ring('SSG  |  oil seal',bolt,h+Y*6.8,Y,43,68,8.65,63,1.4)
            ring('SSG  |  dust ring',gasket,h+Y*12,Y,24,43,6.18,48,.74)
            nutsring('SSG  |  output screws',h+Y*12,Y,55.7,10,4.1,5)
            for t in ang(18):
                d=V((cos(t),0,sin(t)))
                a=h+d*27.
                beam('SSG  |  spline',darkmetal,a-Y*24,a+Y*11,2.44,2.8,.52,d)
            for x in (3744,3794,3956,4001):
                y=151.-max(0.,x-3936)*.15
                beam('SSG  |  rib',casting,(x,y-11,265),(x,y+1,463),9.4,14.2,2.38,X)
                for z in (278,432):
                    dot('SSG  |  boss',casting,(x,y+3,z),Y,11,22.9,13,bevel=1.)
                    dot('SSG  |  hex head',bolt,(x,y+14.3,z),Y,6.5,7,6,bevel=.47)
            q=V((3631,136,359))
            dot('SSG  |  oil gallery',magnesium,q,Y,24.,43,34,bevel=4.)
            dot('SSG  |  union nut',alloy,q+Y*24,Y,14,18,6,bevel=1.)
            route=[q+Y*33,(3616,191,350),(3572,191,287),(3580,178,230),(3731,184,221),(3971,188,232),(4014,132,267),(4010,95,285)]
            pipe('SSG  |  oil pipe',bolt,route,6.7,12,steps=5)
            for t in [.077,.37,.65,.915]:
                p=curve(route,t);d=norm(curve(route,t+.001)-curve(route,t-.001))
                ferrule('SSG  |  line union',p,d,9.4,14,darkmetal,1.18)
    # Fitted thermal blanket and retained exhaust casing.
    for x,z,w,h in [(4094,614,236,113),(4198,604,225,97)]:
        loop=ellipse((x,0,z),Y*w,norm((-.18,0,1))*h,61,.64)
        rows=[[p-X*5.,p+X*5.] for p in loop]
        patch('Exhaust  |  silencer strap',darkmetal,rows,closed=True,solid=2.4)
        for s in (-1,1):
            p=V((x,w*s,z))
            box('Exhaust  |  retainer',magnesium,p,(23,14,39),4)
            dot('Exhaust  |  retainer bolt',bolt,p+Y*9*s,Y,8,5,6,bevel=.65)
with section(parent='M840TR',sub='V8  |  Fittings · plumbing'):
    exhaust_detail()
    transmission_detail()


# Alternator bearing housing, vent inserts, B+ cap and support clevis.
def alternator_detail():
    c=origin+V((-179,222,-63))
    n=-X
    o=c+n*83
    dot('Alternator  |  machined face',alloy,o,n,58,6,44,bevel=1.4)
    dot('Alternator  |  recess',darkmetal,o+n*3,n,54,3,44,bevel=.88)
    for a in ang(10):
        d=Y*cos(a)+Z*sin(a)
        t=n.cross(d)
        a1=o+d*26+n*2; b1=o+d*53+n*2-t*2.4
        beam('Alternator  |  end spider',casting,a1,b1,8.4,8.3,2.0,n)
    ring('Alternator  |  collar',casting,o+n*7,n,21.,32.,7.,28,1.)
    dot('Alternator  |  hub',bronze,o+n*9,n,21,10,32,bevel=1.5)
    dot('Alternator  |  hub cap',magnesium,o+n*13,n,18.6,14,31,bevel=1.8)
    dot('Alternator  |  nut',bolt,o+n*22,n,11,10,6,bevel=.63)
    nutsring('Alternator  |  cover screws',o+n*4,n,58,5,4.,5.)
    for x in [-64,31]:
        a=c+X*x-Y*45
        beam('Alternator  |  bracket',casting,a-Z*25,a-Y*64-Z*14,21,18,2.75,X)
        dot('Alternator  |  attachment',alloy,a-Y*28-Z*24,-Z,10,15,6,bevel=.64)
    t=c+X*48+Y*33+Z*29
    dot('Alternator  |  terminal boot',redtag,t+X*8,X,15,34,22,bevel=4.2)
    ferrule('Alternator  |  grommet',t+X*23,X,12,14,trim,1.3)
    cable=[t+X*22,t+X*58,(3198,229,305),(3250,219,371),(3311,239,453)]
    pipe('Alternator  |  cable',insulate,cable,8,10,steps=5)
    dot('Alternator  |  P-clip',darkmetal,cable[2],norm((52,-10,66)),11.9,11.3,14,bevel=1.1)
    beam('Alternator  |  tab',darkmetal,cable[2],(3198,114,289),18,5,.9,X)
def supports():
    for s in (-1,1):
        with section(side=s):
            # The SSG cooler line has a pair of abrasion sleeves at the hard points.
            line=[(4145,109,374),(4202,116,432),(4180,211,496),(4082,339,452),(3960,443,376),(3696,468,308),(3632,436,271),(3485,431,318)]
            for k,anchor in [(3,(4091,186,563)),(5,(3696,223,419))]:
                p=V(line[k]);n=norm(V(line[k+1])-V(line[k-1]))
                ferrule('SSG  |  sleeve',p,n,13.4,40,darkmetal,1.12)
                ring('SSG  |  clipped band',bolt,p,n,13,16,13,20,.5)
                dest=V(anchor)
                beam('SSG  |  formed pipe stay',magnesium,p,dest,13,7,1.2,X)
                dot('SSG  |  nut',alloy,dest,n,6,12,6)
                dot('SSG  |  stay foot',bolt,p+Y*15,Y,4,5,6)
            for i,t in enumerate([.078,.289,.818,.927]):
                p=curve(line,t)
                d=norm(curve(line,t+.0005)-curve(line,t-.0005))
                ferrule('SSG  |  service coupling',p,d,13.9,15,bolt,.87)
            # A threaded lambda probe, boot and stainless strain relief.
            p=V((3725,330,481))+norm((160,-35,39))*98+Z*70
            dot('Lambda  |  boot',gasket,p+Z*26,Z,9,26,16,bevel=1.8)
            ferrule('Lambda  |  boot ring',p+Z*25,Z,10,7,bolt,1)
            bellows('Lambda  |  strain relief',p+Z*43,Z,7.3,20,4,hoserubber)
            p=V((3693,347,706))
            n=norm((248,21,52))
            ferrule('Lambda  |  P-clip',p,n,6.75,17,magnesium,.69)
            beam('Lambda  |  stay',darkmetal,p,(3707,335,516),9,7,1.4,X)
            dot('Lambda  |  bolt',alloy,p+Y*5,Y,4.5,7,6)
            p=V((3601,314,631))
            ferrule('Lambda  |  braid clip',p,norm((1,.1,.26)),6.67,21,bolt,1.)
            beam('Lambda  |  mounting lug',magnesium,p,(3554,295,630),13,7,1.4,Z)
            # Ignition plugs to the heat blanket, and the plenum wiring grommets.
            for k in [1,2,3]:
                q=[V((3538,130,681)),V((3554,295,630)),V((3510,372,515))][k-1]
                d=norm([(47,248,-43),(-28,242,-166),(-142,116,-183)][k-1])
                ferrule('Harness  |  protective sleeve',q,d,16.4,25,trim,1.25)
                ferrule('Harness  |  tie',q,d,17.5,6,darkmetal,.44)
with section(parent='M840TR',sub='V8  |  Fittings · plumbing'):
    alternator_detail()
    supports()

