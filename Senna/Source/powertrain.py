"""Working kinematic study of a flat-plane 90° V8 within the block.
The 93 mm bore and 73.5 mm stroke are reference data. Rod length, journal
dimensions, cam law, index pattern and detail shapes are illustrative. Positive
rotation is about +X. All actuator expressions work without trusted scripting.
"""
prop('Crank',0,7200,0,'曲轴相位（度） / 720° = one four-stroke cycle')
RADIUS=36.75
RODL=157.
FRACTION=RADIUS/RODL
VALVE_LIFT=6.4
CAM_R=16.8
FLOOR_COS=.415
SPRING_LEN=37
BANK_ANGLE=pi/4
VALVE_SPLAY=rad(18.)
def valve_axis(side,kind):
    return side*(BANK_ANGLE+kind*VALVE_SPLAY)
def valve_centre(side,kind):
    u=norm((0,side,1));v=u.cross(X)
    beta=valve_axis(side,kind)
    h=V((0,sin(beta),cos(beta)))
    return origin+u*244+v*(kind*side*22.45)-h*244,h,h.cross(X)
crank_material=material('V01   |   Forged crank','616668',.81,.28)
piston_material=material('V02   |   Turned aluminium','c2c9ca',.85,.31)
rings_material=material('V03   |   Molybdenum','515158',.76,.25)
valve_material=material('V04   |   Nickel steel','babccc',.85,.233)
spring_material=material('V05   |   Spring wire','565965',.75,.232)
race_material=material('V06   |   Bearing bronze','cd9760',.82,.23)
grain(crank_material,1420,.044,.41)
grain(piston_material,2200,.017,.38)
MOTIONS={}
def driver_formula(ob,path,index,formula):
    dr=ob.driver_add(path,index).driver
    v=dr.variables.new();v.name='q';v.type='SINGLE_PROP'
    v.targets[0].id=car;v.targets[0].data_path='["Crank"]'
    dr.expression=formula
def crank_actuator(ob,kind,phase=0.,side=0):
    # Retain both a native driver and its equivalent glTF sampler law.
    a='(q*0.017453292519943295)'
    q=f'({a}+({phase:.14f}))'
    dev=f'asin(-{FRACTION:.14f}*sin({q}))'
    v=f'({VALVE_LIFT}*pow(max(0.0,(cos({q}*0.5)-{FLOOR_COS})/{1-FLOOR_COS}),2.0))'
    base=ob.location.copy()
    MOTIONS[ob.name]=(kind,phase,side,base)
    ob['Kinematics']=kind
    if kind in ('shaft','cam','rod','slide'):
        ex={'shaft':a,'cam':a+'*0.5','rod':dev+'-'+a,'slide':'-('+dev+')'}[kind]
        driver_formula(ob,'rotation_euler',0,ex)
    elif kind=='valves':
        for i,scale in [(1,sin(side)),(2,cos(side))]:
            driver_formula(ob,'location',i,f'{base[i]:.11f}-({scale*.001:.14f})*{v}')
    elif kind=='springs':
        ob.rotation_euler.x=-side
        driver_formula(ob,'scale',2,'1.0-'+v+f'/{SPRING_LEN:.2f}')
    return ob
def motion_sample(cfg,angle):
    mode,add,s,loc=cfg
    if mode=='chain':return chain_sample(cfg,angle)
    a=angle+add
    phi=math.asin(-FRACTION*sin(a))
    d=VALVE_LIFT*max(0.,(cos(.5*a)-FLOOR_COS)/(1.-FLOOR_COS))**2
    if mode=='valves':return 'translation',gl_axis(loc-V((0,sin(s),cos(s)))*(.001*d))
    if mode=='springs':return 'scale',[1.,1.-d/SPRING_LEN,1.]
    t={'cam':.5*angle,'shaft':angle,'rod':phi-angle,'slide':-phi}[mode]
    return 'rotation',[sin(t*.5),0.,0.,cos(t*.5)]
def cylinder_stations():
    for j in range(4):
        x=110*(j-1.5)
        theta=pi if j in (1,2) else 0.
        yield j,x,theta
def machined_crank():
    c=origin
    crank=crank_actuator(empty('Crankshaft',c,'V8 internals'),'shaft')
    with section(parent=crank):
        for j,x,th in cylinder_stations():
            u=V((0,-sin(th),cos(th)));v=u.cross(X)
            a=c+X*x
            pin=a+u*RADIUS
            cylinder('Crank  |  shared crankpin',chrome,pin-X*27.36,pin+X*27.36,21,detail(50,28),.8)
            for sign in (-1,1):
                cheek=[(-16,55),(-23,36),(-29,11),(-45,-27),(-52,-56),(-38,-72),(-23,-78),(0,-81),
                       (23,-78),(38,-72),(52,-56),(45,-27),(29,11),(23,36),(16,55),(0,62)]
                q=a+X*sign*33.55
                web=[q+v*x+u*y-X*7.55 for x,y in rounded(cheek,[12,11,9,18,12,11,14,12,14,11,12,18,9,11,12,14],4)]
                extrude('Crank  |  counterweight',crank_material,web,X*15.1,2.7)
                for y in (-24,24):
                    pos=q+X*sign*7.55+v*y-u*56
                    ring('Crank  |  balance recess',darkmetal,pos,X,7.1,8.5,1.5,22,.28)
                    dot('Crank  |  balance bore',nero,pos+X*sign*.27,X,7.2,1.25,26)
                dot('Crank  |  oil gallery',darkmetal,q+u*RADIUS+X*sign*7.4,X,8,2,18,bevel=.7)
                dot('Crank  |  drill plug',bolt,q+u*RADIUS+X*sign*8,X,5,2,6,bevel=.42)
            for t in [-1,1]:
                torus('Crank  |  fillet',alloy,pin+X*t*25.7,X,21.4,1.3,detail(46,25),7)
        for i in range(5):
            q=c+X*((i-2)*110)
            lathe('Crank  |  main journal',alloy,q,X,[(-15.5,26.18),(-14.66,27.),(-.92,27.),(-.48,26.39),
                 (.48,26.39),(.92,27.),(14.66,27.),(15.5,26.18)],detail(58,32),caps=True,closed=False,autosharp=.78)
            for t in [-1,1]:
                torus('Crank  |  bearing fillet',alloy,q+X*t*13.3,X,27,1.34,detail(48,28),7)
                ring('Crank  |  thrust flange',race_material,q+X*t*11.9,X,26.6,31,2.4,30,.32)
            torus('Crank  |  oil groove',darkmetal,q,X,26.45,.55,detail(56,36),8)
            dot('Crank  |  lubrication hole',gasket,q+Z*26.63,Z,3.4,.9,16)
        dot('Crank  |  drive snout',alloy,c-X*255,X,20,49,46,bevel=1.6)
        dot('Crank  |  drive bolt',crank_material,c-X*281,X,12.1,7,6,bevel=.86)
        box('Crank  |  shaft key',darkmetal,c-X*261+Z*21,(27,6.3,5.7),.93)
        dot('Crank  |  flange hub',crank_material,c+X*241,X,33,22,32,bevel=2.1)
        ring('Crank  |  flywheel drive',crank_material,c+X*254,X,17,60,15,54,1.8)
        nutsring('Crank  |  flywheel fixings',c+X*264,X,45,8,6.4,7,race_material)
    return crank
def conrod(label,x,side,th,crank):
    u=norm((0,side,1));v=u.cross(X);a=origin+X*x+V((0,-sin(th),cos(th)))*RADIUS
    phase=th+side*pi*.25
    ob=crank_actuator(empty('Rod '+label,a,crank.name),'rod',phase,side)
    small=a+u*RODL
    rr=rowframe(X,v)
    with section(parent=ob):
        # Forged I-section, split cap, bronze bushes and two stretch bolts.
        ring('Rod  |  big end shell',race_material,a,X,21.02,22.97,21.6,detail(42,22),.36)
        ring('Rod  |  big end',darkmetal,a,X,22.89,29.93,20.8,detail(48,24),.98)
        ring('Rod  |  small end',darkmetal,small,X,11,17.49,17.4,detail(38,20),.78)
        ring('Rod  |  gudgeon bush',race_material,small,X,9.29,11.23,18.1,detail(38,20),.27)
        outline=[(-19.,20),(-15.9,31),(-10.7,51),(-9.15,116),(-12.2,143),(-7.4,147),(0,142),(7.4,147),(12.2,143),(9.15,116),(10.7,51),(15.9,31),(19,20),(0,25)]
        poly=[a-X*2.15+v*j+u*k for j,k in rounded(outline,3,3)]
        extrude('Rod  |  web',crank_material,poly,X*4.3,1.4)
        for s in [-1,1]:
            rows=[]
            for t,width,h in [(20,18.3,19),(33,14,16.44),(57,10.2,13.2),(108,9.13,12),(126,9.51,12),(145,12.,16.4)]:
                q=a+u*t+v*s*width
                rows.append([q+X*(x*h)+v*y for x,y in rounded([(-.5,-2.2),(-.5,2.2),(.5,2.2),(.5,-2.2)],.3,2)])
            skin('Rod  |  flange',darkmetal,rows,4,1,wrap=True,caps=True,autosharp=.93)
            p=a+v*s*27
            box('Rod  |  bolt boss',darkmetal,p,(18,12,21),2.8,rr)
            box('Rod  |  cap split',gasket,p-u*3,(18.3,12.3,.6),.15,rr)
            dot('Rod  |  cap bolt',alloy,p-u*11,u,5.76,6,12,bevel=.48)
            dot('Rod  |  stud',alloy,p+u*11,u,3.23,5,16,bevel=.34)
        if HD:textobj('Rod  |  die stamp',alloy,label,a+X*2.38+u*79,v,u,5.1,.37)
    return ob,small,phase,u,v

def piston(label,side,rod,c,phase,u,v):
    slider=crank_actuator(empty('Piston '+label,c,rod.name),'slide',phase,side)
    with section(parent=slider):
        N=detail(68,32)
        # Three ring lands and a dished crown with separate compression and oil rings.
        law=[(7.6,45.66),(9.3,46.22),(12.6,46.24),(12.7,43.36),(16.7,43.36),(16.85,46.22),(20.2,46.26),
             (20.3,43.66),(22.1,43.66),(22.2,46.31),(25.1,46.31),(25.2,43.95),(27.,43.95),(27.1,46.32),
             (34.87,46.32),(36.31,45.21),(36.42,38.72),(36.12,35.88),(33.9,32.9),(33.57,30.3),(33.49,15.5),
             (33.46,.99),(26.1,.99),(25.4,28.88),(22.4,35.6),(19.3,39.4),(8.,40.86)]
        lathe('Piston  |  forging',piston_material,c,u,law,N,autosharp=.44)
        dot('Piston  |  dish',piston_material,c+u*30.75,u,1.35,5.46,14)
        for h in [21.18,26.1]:
            ring('Piston  |  compression ring',rings_material,c+u*h,u,44,46.435,1.54,N,.13)
        for h in [13.38,15.94]:
            ring('Piston  |  oil scraper',rings_material,c+u*h,u,44,46.42,.85,N,.15)
        rib=[c+u*(14.61+.51*cos(45*t))+45.97*(X*cos(t)+v*sin(t)) for t in ang(detail(224,110))]
        pipe('Piston  |  expander',race_material,rib,.49,5,True)
        for k in [-1,1]:
            q=c+X*25*k
            ring('Piston  |  pin boss',piston_material,q,X,9.34,16.45,24,32,.97)
            box('Piston  |  undercrown',piston_material,q+u*17,(21.35,27,21),4.6,rowframe(X,v))
            torus('Piston  |  circlip',rings_material,c+X*37.42*k,X,9.44,.85,32,6)
            # Clearance cut on each side of the wrist pin.
            rows=[]
            for h,f,r in [(-20,.566,45.47),(-18,.661,46.18),(-7,.709,46.27),(6,.841,46.26),(9.7,1.02,46.04)]:
                rows.append([c+v*k*r*cos(t)+X*r*sin(t)+u*h for t in lin(detail(21,11),-f,f)])
            skin('Piston  |  slipper skirt',piston_material,rows,2,1,face=v*k,solid=3.4,bevel=.63)
            for l in [-1,1]:
                facepoint=c+u*33.33+X*l*16.7+v*19.45*k
                dot('Piston  |  valve relief',bolt,facepoint,u,10.17,1.15,28,bevel=.43)
        ring('Piston  |  floating pin',chrome,c,X,5.1,9.31,73.22,36,.63)
        dot('Piston  |  index',darkmetal,c+u*33.46+X*12,u,1.3,.23,14)
        if HD:textobj('Piston  |  crown index',crank_material,label,c+u*33.62,X,v,6.3,.34)
def camshaft(bank,kind,u,v,side):
    mount,u,v=valve_centre(side,kind)
    top=mount+u*(311+CAM_R)
    tag=('Intake' if kind<0 else 'Exhaust')+'.'+bank
    cam=crank_actuator(empty('Camshaft · '+tag,top,'V8 internals'),'cam')
    with section(parent=cam):
        cylinder('DOHC  |  camshaft',darkmetal,top-X*239,top+X*232,9.1,detail(34,18),.77)
        for k in range(5):
            c=top+X*((k-2)*110)
            dot('DOHC  |  journal',alloy,c,X,13.84,17,32,bevel=.87)
            torus('DOHC  |  oil track',rings_material,c,X,13.44,.49,32,8)
        hub=top-X*245
        dot('DOHC  |  phaser hub',crank_material,hub,X,20.45,17.82,30,bevel=1.03)
        dot('DOHC  |  drive bolt',bolt,hub-X*10,X,8.4,8.32,6,bevel=1.)
        nutsring('DOHC  |  end screws',hub-X*9.6,-X,14.8,5,3.2,2.8)
        for j,x,th in cylinder_stations():
            x+=side*12.5
            fire=-side*pi*.25+th+(tau if j>=2 else 0)
            center=fire+rad(468 if kind<0 else 247)
            # The cam envelope is h*n + h' * tangent. h is the distance to the flat tappet.
            for sign in [-1,1]:
                c=top+X*(x+17.45*sign)
                ringpts=[]
                for f in ang(detail(62,34)):
                    t=f-center*.5
                    d=cos(f)-FLOOR_COS
                    r=CAM_R+VALVE_LIFT*(max(0,d)/(1.-FLOOR_COS))**2
                    derivative=-2*VALVE_LIFT*max(0,d)*sin(f)/(1.-FLOOR_COS)**2
                    normal=-u*cos(t)+v*sin(t)
                    tangent=u*sin(t)+v*cos(t)
                    ringpts.append(c+normal*r+tangent*derivative-X*6.13)
                extrude('DOHC  |  eccentric lobe',alloy,ringpts,X*12.26,.64)
def poppets(label,x,side,u,v,fire,kind):
    seat,u,v=valve_centre(side,kind)
    tilt=valve_axis(side,kind)
    ct=seat+X*x
    key=label+(' · I' if kind<0 else ' · E')
    phase=-(fire+rad(468 if kind<0 else 247))
    carrier=crank_actuator(empty('Valves '+key,ct,'V8 internals'),'valves',phase,tilt)
    hub=ct+u*259.
    mount=crank_actuator(empty('Springs '+key,hub,'V8 internals'),'springs',phase,tilt)
    for k in [-1,1]:
        c=ct+X*17.45*k
        r=16.1 if kind<0 else 14.32
        with section(parent=carrier):
            law=[(244.42,.65),(244.36,r*.38),(244.18,r*.61),(244.,r-.79),(244.64,r),(245.56,r),(246.91,r-1),(248.52,7.21),(251.63,4.08),(258.6,3.27),
                 (292.,3.19),(293.,2.68),(294.,3.18),(297.,3.18),(297.5,2.99),(297.5,.65)]
            lathe('Valve  |  inlet' if kind<0 else 'Valve  |  exhaust',valve_material,c,u,law,detail(28,17),autosharp=.68)
            dot('Valve  |  face',valve_material,c+u*244.37,u,2.41,.77,12)
            if HD:
                ring('Valve  |  face grind',rings_material,c+u*244.08,u,r-2.91,r-2.58,.25,40,.07)
            ring('Valve  |  spring retainer',race_material,c+u*296.01,u,2.9,11.8,2.4,24,.59)
            dot('Valve  |  bucket',darkmetal,c+u*303.72,u,13.4,14.55,detail(26,16),bevel=.94)
            dot('Valve  |  follower pad',alloy,c+u*310.41,u,12.3,1.18,detail(26,16),bevel=.36)
        with section(parent='V8 internals'):
            ring('Valve  |  spring seat',crank_material,c+u*258.74,u,4.15,11.3,2.22,21,.33)
            ring('Valve  |  stem guide',race_material,c+u*263.7,u,3.24,5.11,16.4,22,.33)
        with section(parent=mount):
            # Authored along +Z, with the bank angle built into the spring mount.
            coil=[]
            for t in lin(detail(85,49)):
                a=t*5.82*tau
                h=1.05+(SPRING_LEN-1.94)*(.64*t+.36*fade(t))
                coil.append(hub+X*(k*17.45+9.04*cos(a))+Y*9.04*sin(a)+Z*h)
            pipe('Valve  |  return spring',spring_material,coil,1.39,detail(9,6))
def mechanical_core():
    inn=empty('V8 internals',origin,'M840TR')
    with section(parent=inn,sub='V8  |  Flat-plane crankshaft'):
        crank=machined_crank()
    for s in (-1,1):
        side_name='L' if s<0 else 'R'
        up=norm((0,s,1));axis=up.cross(X)
        with section(sub='V8  |  Camshafts · '+side_name):
            for b in (-1,1):camshaft(side_name,b,up,axis,s)
        for j,x,theta in cylinder_stations():
            tag=side_name+str(j+1);dx=x+12.5*s
            with section(sub='V8  |  Pistons & rods · '+side_name):
                rod,c,phase,u,v=conrod(tag,dx,s,theta,crank)
                piston(tag,s,rod,c,phase,u,v)
            with section(sub='V8  |  Valvetrain · '+side_name):
                fire=-s*pi*.25+theta+(tau if j>=2 else 0)
                for b in (-1,1):poppets(tag,dx,s,u,v,fire,b)
with section('11  |  Flat-plane V8 · inside'):
    mechanical_core()
    run('timing')

