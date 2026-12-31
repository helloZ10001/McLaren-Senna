"""Instrument panel, switchgear, column and driver controls."""
def rect(w,h,r=2,n=5):
    return rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],r,n)
def plaque(name,mat,ctr,u,v,xy,h=.5,bev=0):
    normal=V(u).cross(V(v))
    return extrude(name,mat,[V(ctr)+x*V(u)+y*V(v) for x,y in xy],-normal*h,bev)
def louvre(name,c,n,r=40):
    n=norm(n);u=norm(Z.cross(n));v=n.cross(u)
    p=lambda x,y,h:V(c)+x*u+y*v+h*n
    lathe(name+'  |  body',trim,c,n,[(-68,r*.78),(-25,r*1.18),(-4,r*1.17),(1,r*1.04),(0,r*.95),(-42,r*.87),(-53,r*.39)],44)
    torus(name+'  |  surround',satin,c,n,r*1.10,r*.114,56,10)
    ring(name+'  |  outer rim',alloy,p(0,0,3),n,r*.9,r*1.015,5,56,.9)
    torus(name+'  |  bezel',chrome,p(0,0,6),n,r*.955,.88,64,6)
    lathe(name+'  |  duct',gasket,c,n,[(-61,0.3),(-24,r*.82),(-4,r*.93),(3,r*.91),(5,r*.875),(2,r*.826),(-5,r*.83),(-29,r*.68),(-38,.3)],40)
    for i in range(-3,4):
        y=i*r*.212;w=sqrt((r*.84)**2-y*y)
        beam(name+'  |  slat',nero,p(-w,y,-8),p(w,y,-8),14,r*.064,.8,n)
    beam(name+'  |  direction',darkmetal,p(-r*.85,0,0),p(r*.85,0,0),11,r*.113,1.55,n)
    box(name+'  |  tab',bolt,p(0,0,4),(8.2,r*.53,r*.155),1.8,rowframe(n,u))
    for j in range(-2,3):
        beam(name+'  |  grip',chrome,p(8.25*j/3.,-2,8.1),p(8.25*j/3.,2,8.1),.88,.51,.24,u.cross(n))
def dashboard():
    # Top and lower parts of the IP use the very same return line at the fascia.
    top=[];bottom=[];edge=[];sides=[]
    for q in lin(56,-1,1):
        a=abs(q);w=664*q;z=766-32*q*q+7*exp(-((q+.57)/.22)**2)
        x=1685+35*a*a-13*exp(-((q+.49)/.29)**4)
        p=windBase(q*.89)
        top.append([p+V((4,0,-29)),p+V((72,0,-12)),V((mix(p.x,x,.48),w,z-13)),
                    V((x-112,w,z+2)),V((x-48,w,z+3)),V((x-11,w,z-4)),V((x,w,z-16)),V((x,w,z-31))])
        bottom.append([(x-7,w,z-36),(x+1,w,z-48),(x+14,w,z-78),(x+11,w,z-122),
                      (x-13,w,z-153),(x-21,w,z-160),(x-76,w,z-165),(x-192,w,z-216),(1450+61*ramp(a,.81,1.),w,z-220)])
        edge.append(V((x-4,w,z-34)))
    skin('IP  |  stitched upper pad',suede,top,1,6,face=Z,solid=7,bevel=2)
    skin('IP  |  carbon cross beam',satin,bottom,1,5,face=X,solid=9,bevel=2)
    pipe('IP  |  moulding',gasket,edge,3.85,8)
    seam('IP  |  pad stitch',[row[-2]+Z*3.7-X*.6 for row in top],.64,5.7,darkmetal)
    skin('IP  |  knee bolster',leather,[
        [(1448,q*604,476-41*q*q) for q in lin(16,-1,1)],
        [(1555,q*639,485-43*q*q) for q in lin(16,-1,1)],
        [(1642,q*643,531-45*q*q) for q in lin(16,-1,1)],
        [(1664,q*644,575-45*q*q) for q in lin(16,-1,1)],
        [(1650,q*644,612-31*q*q) for q in lin(16,-1,1)]],6,1,face=X,solid=12)
    for s in (-1,1):
        def P(q,j):
            return wind(.032,q*s)+V((82+j,0,-30))
        cut=path([P(.067,0),P(.292,0),P(.56,0),P(.703,0)],6)
        pipe('IP  |  demister',black,cut,7.6,10)
        pipe('IP  |  demister vane',trim,[p+Z*6 for p in cut],2.2,6)
        box('IP  |  end cap',trim,(1630,s*652,610),(221,69,229),29,rotation('Z',s*5))
        louvre('IP  |  eyeball vent',V((1744,s*587,691)),(1,-s*.21,.19),40)
        louvre('IP  |  inner vent',V((1709,s*125,713)),(1,s*.128,.18),36)
    # Contrasting passenger airbag lid.
    lid=[(176,0),(265,1),(404,1),(529,0)]
    lidrows=[]
    for y,t in lid:
        z=766-32*(y/664)**2
        x=1685+35*(y/664)**2
        lidrows.append([(x-195,y,z-4),(x-160,y,z+3),(x-29,y,z+7),(x-4,y,z-4),(x+4,y,z-23)])
    skin('IP  |  passenger pad',suede,lidrows,7,6,face=Z,solid=7,bevel=2)
    seam('IP  |  passenger stitch',path([(1509,212,767),(1629,214,771),(1663,238,769),(1675,356,761),(1688,471,753),(1674,497,752),(1533,495,748)],7),.65,5.55,bolt)
    p=V((1713.9,356,649))
    u=norm((.056,1,0))
    v=Z
    senna_mark(p-u*51,u,v,23,alloy)
    senna_type(p+X*.6,u,v,11,alloy)
    textobj('IP  |  SRS',darkmetal,'AIRBAG',(1696,475,724),norm((.07,1,0)),norm((-.48,0,1)),5,.6,.0,1.,1.2)
    # Auxiliary switch bank
    box('IP  |  lighting panel',trim,(1699,-550,549),(74,180,58),12,rotation('Y',-10))
    for i,label in enumerate(['AUTO','FOG','LIFT']):
        c=V((1735,-592+i*44,554))
        ring('IP  |  switch bezel',bolt,c,X,12,15,5,32,.7)
        dot('IP  |  switch',black,c+X*2,X,12,6,28)
        textobj('IP  |  label',ink,label,c+X*5.14,Y,Z,4.4,.13)
with section(sub='IP  |  Fascia · vents'):dashboard()

# Foot controls
def pedal(c,w,h,angle,side=0):
    n=norm((1,-side,.45));u=norm(Z.cross(n));v=n.cross(u)
    a=rad(angle);u,v=u*cos(a)+v*sin(a),v*cos(a)-u*sin(a)
    p=lambda x,y,z:V(c)+x*u+y*v+z*n
    plaque('Pedal  |  back',trim,p(0,0,-4),u,v,rect(w+5,h+5,16),13,3)
    plaque('Pedal  |  brushed alloy',alloy,p(0,0,0),u,v,rect(w,h,14),6,1.8)
    count=3 if w<75 else 5
    for i in range(count):
        for j in lin(int(h//20)-1,-h*.5+15,h*.5-15):
            pt=p(mix(11-w/2,w/2-11,i/(count-1)),j,1)
            dot('Pedal  |  anti-slip',rubber,pt,n,5.15,3,10,bevel=.85)
    if angle!=0:
        beam('Pedal  |  crank',darkmetal,p(0,h/2-30,-20),p(12,210,-48),24,20,4,u)
        dot('Pedal  |  pivot',bolt,p(12,210,-48),u,22,66,32)
    else:
        beam('Pedal  |  heel stand',trim,p(0,0,-15),p(0,0,-96),w*.95,h*.81,12,u)
with section(sub='IP  |  Footwell'):
    pedal((1524,-501,296),93,185,0,-.10)
    pedal((1523,-325,319),102,83,4)
    pedal((1488,-206,300),59,173,-3)


def wheelcontrols():
    c=V((2020,-356,684));n=norm((1,0,.30));u=Y;v=n.cross(u)
    def p(x,y,z=0):return c+x*u+y*v+z*n
    lathe('Steering  |  fixed column',trim,c,n,[(-382,43),(-286,41),(-249,36),(-195,32),(-171,38),(-149,53),(-139,57),(-86,54),(-80,40),(-82,22),(-379,22)],48,autosharp=.63)
    for h in [-136,-98,-87]:
        torus('Steering  |  bellows',gasket,c+n*h,n,55,4,40,8)
    for s in [-1,1]:
        ca=V((s*120,24,0));base=p(s*40,7,-105);cap=p(s*151,39,-97)
        beam('Stalk  |  shaft',darkmetal,base,cap,13,13,4,v)
        axis=norm(cap-base)
        lathe('Stalk  |  grip',trim,cap,axis,[(-51,4),(-49,11),(-27,12),(-22,13),(-11,13),(-10,11),(0,12),(7,11),(9,8),(10,.25),(-52,.25)],28)
        torus('Stalk  |  ferrule',bolt,cap-axis*13,axis,12.2,.83,28,6)
        textobj('Stalk  |  diagram',white,'<   >' if s<0 else '0   I   II',cap-axis*27+n*12,u,v,4,.25)
        leverend=p(s*132,-54,-125)
        beam('Stalk  |  function lever',nero,p(s*37,-18,-126),leverend,17,20,4,v)
        box('Stalk  |  rocker',trim,leverend,(50,22,24),7,rowframe(u,v))
        textobj('Stalk  |  legend',ink,'MENU' if s<0 else 'SET',leverend+n*12.12,u,v,5,.2)
    with section(parent='Wheel column'):
        lathe('Wheel  |  boss',darkmetal,c,n,[(-99,35),(-79,40),(-76,43),(-42,49),(-29,49),(3,31),(-33,10),(-94,10)],64)
        # Shaped, continuous flat-bottom rim. Variable section at the heel and thumb grips.
        def drift(t):
            x,y=sin(t),cos(t)
            a=abs(atan2(x,y))
            q=161*x;h=161*y
            f=ramp(a,rad(137),rad(158))
            h=mix(h,-137-4*x*x,f) if a>rad(148) else h
            if a>rad(138):
                # smooth clipping into the flatter base
                h=-137+math.log1p(math.exp((161*y+137)/6.1))*6.1
            g=exp(-((a-1.24)/.24)**2)
            heel=exp(-((a-1.95)/.20)**2)
            return p(q-x*(9*g+4*heel),h,4+5*g-7*heel-5*f),16+5.3*g+1.2*heel-1.9*f,17.65+6*g+3.4*heel-2.7*f
        def grip(t,a,add=0):
            cc,r,d=drift(t);tang=norm(drift(t+.012)[0]-drift(t-.012)[0])
            w=n.cross(tang)
            return cc+w*(r+add)*cos(a)+n*(d+add)*sin(a)
        def curve_rim(start,end,mat,label):
            rows=[[grip(t,a) for a in ang(detail(26,14))] for t in lin(int(detail(211,124)*(end-start)/tau)+1,start,end)]
            patch(label,mat,rows,wrap=True,face=rows[0][0]-drift(start)[0])
        a=rad(125);curve_rim(-a,a,suede,'Wheel  |  suede grips')
        curve_rim(a,tau-a,cf,'Wheel  |  lower carbon hoop')
        for k in [-a,a,-.89,.89]:
            pipe('Wheel  |  join',gasket,[grip(k,t,.05) for t in ang(28)],1.12,7,True)
        for sg in [-1,1]:
            # Inner rim stitching, little raised diagonal returns
            seam('Wheel  |  inner seam',[grip(t,pi+sg*.18,.19) for t in lin(130,-a,a)],.62,4.84,thread)
            contour=[(37,30,-20,23),(78,12,-13,27),(111,-4,-8,25),(139,-2,-2,24),(154,-5,2,25)]
            strips=[]
            for x,y,h,t in contour:
                strips.append([p(sg*x,y+t*spow(cos(r),.58),h+16*spow(sin(r),.6)) for r in ang(20)])
            skin('Wheel  |  upper spoke',leather,strips,5,1,wrap=True,caps=True,face=v)
            rows=[]
            for x,y,h,w in [(12,-42,-24,12),(31,-59,-20,13),(41,-85,-12,10),(50,-121,-5,11),(60,-138,-2,14)]:
                rows.append([p(sg*x+w*spow(cos(a),.66),y,h+14*spow(sin(a),.71)) for a in ang(20)])
            skin('Wheel  |  split spoke',cf,rows,4,1,wrap=True,caps=True,face=u)
            rows=[]
            for x,y,h,w in [(53,-14,-19,9),(103,-22,-12,9),(131,-34,-6,8),(144,-53,-4,10),(141,-64,-2,9)]:
                rows.append([p(sg*x,y+w*cos(a),h+12*sin(a)) for a in ang(14)])
            skin('Wheel  |  spoke return',satin,rows,5,1,wrap=True,caps=True,face=v)
            # Carbon paddle, thinner toward the ends.
            def paddle(x,y,z=0):return p(sg*x,y,z-58+.16*x)
            tab=path([(79,-96),(107,-70),(122,-24),(119,30),(101,72),(81,97),(73,96),(86,64),(93,26),(92,-9),(87,-47),(72,-88)],detail(5,3),True)
            extrude('Shift  |  carbon paddle',cf,[paddle(q.x,q.y) for q in tab],-n*6,1.75)
            beam('Shift  |  rocker',nero,p(sg*32,-3,-54),paddle(100,-5),36,18,5,v)
            dot('Shift  |  fulcrum',bolt,p(sg*60,-4,-42),n,8,5,16)
            for k in range(7):
                x1=101-k*.6
                beam('Shift  |  grip',gasket,paddle(x1,k*5-62,-6),paddle(x1-12,k*5-62,-6),2.2,3,1,n)
            textobj('Shift  |  direction',ink,'+' if sg>0 else '-',paddle(94,57,2),u,v,17,.6,weight=.035)
        lathe('Steering  |  horn cushion',leather,c,n,[(-46,24),(-44,58),(-36,69),(-18,73),(7,72),(22,65),(27,60),(29,48),(30,36),(29,1),(-40,1)],80,autosharp=.8)
        torus('Steering  |  stitched edge',gasket,p(0,0,28),n,54,1.5,80,8)
        seam('Wheel  |  boss stitch',ellipse(p(0,0,28.75),u*51,v*51,80),.53,4,bolt,True)
        dot('Steering  |  centre',black,p(0,0,30),n,34,5,80,bevel=1.6)
        torus('Steering  |  medallion',alloy,p(0,0,32),n,34.5,1.25,72,10)
        speedmark('Steering  |  speedmark',chrome,p(0,0,33),u,v,49,1.4)
        textobj('Steering  |  SRS',trim,'AIRBAG',p(0,-42.8,29.9),u,v,4.8,.7,.0,1.16,1.1)
with section(sub='IP  |  Wheel · paddles'):wheelcontrols()


lcdblue=material('L11   |   TFT · blue backlit','142439',.09,.35,emission=.57)
lcdedge=material('L12   |   TFT · backing','07131d',.13,.29,emission=.41)
lcdgrey=material('L13   |   TFT · ticks','718ca2',.07,.315,emission=1.04)
def display():
    c=V((1796,-356,735))
    tilt=rad(5.5)
    u=Y;v=Z*cos(tilt)-X*sin(tilt);n=u.cross(v)
    p=lambda x,y,h=0:c+x*u+y*v+h*n
    box('Display  |  fixed core',satin,(1662,-356,687),(104,312,98),24)
    for sign in [-1,1]:
        cylinder('Display  |  trunnion',bolt,c+u*sign*159,c+u*sign*184,14.3,36,1)
        beam('Display  |  fixed cheek',satin,c+u*sign*175,c+u*sign*175-X*119-Z*55,24,46,10,u)
        dot('Display  |  end plug',darkmetal,c+u*sign*186,u,9,4,9)
    with section(parent='Driver display'):
        # Machined aluminium carrier with a small second display on top for Race mode.
        def screenloop(w,h,r):
            return rounded([(-w,h*.4),(-w*.98,h*.83),(-w*.91,h),(w*.91,h),(w*.98,h*.83),(w,h*.4),(w*.985,-h*.74),(w*.855,-h),(w*-.855,-h),(w*-.985,-h*.74)],[8,11,17,17,11,8,12,16,16,12],6)
        def shell(name,mat,prof):
            rows=[[p(q.x,q.y,d) for q in screenloop(w,h,8)] for d,w,h in prof]
            patch(name,mat,rows,wrap=True,caps=True,autosharp=.86,flip=True)
        shell('Screen  |  carbon housing',satin,[(-37,135,50),(-31,156,62),(-22,163,66),(14,164,66),(21,162,65),(24,158,62)])
        shell('Screen  |  aluminium edge',bolt,[(18,163.5,65.6),(22,162,65),(26,159,63),(26.5,157,61)])
        plaque('Screen  |  mask',black,p(0,0,27.2),u,v,screenloop(157.8,61.3,8),2.7,1.15)
        plaque('Screen  |  full panel',lcdedge,p(0,0,27.48),u,v,screenloop(148,54,8),.76)
        def label(txt,x,y,h,m=ink,width=1.,shear=0):
            return textobj('Instruments  |  '+txt,m,txt,p(x,y,28.03),u,v,h,.13,shear,1.,width,.012)
        def stroked(seq,r=.35,m=lcdgrey):
            pipe('Cluster  |  vector',m,[p(x,y,27.71) for x,y in seq],r,6)
        def polar(aa,r):
            return (r*sin(rad(aa)),r*cos(rad(aa))-1.5)
        for r,mm in [(49,bolt),(38,lcdblue)]:
            stroked([polar(a,r) for a in lin(66,-130,130)],.44,mm)
        for i in range(45):
            a=mix(-128,120,i/44)
            m=(ledred if a>84 else ink) if i%5==0 else (warning if a>85 else lcdgrey)
            stroked([polar(a,44 if i%5==0 else 46.8),polar(a,48.8)],.75 if i%5==0 else .43,m)
            if i%5==0:
                x,y=polar(a,40)
                label(str(i//5),x,y,5.6,m)
        stroked([polar(a,34) for a in lin(50,-130,120)],.66,ice)
        stroked([polar(a,46.7) for a in lin(13,-130,-101)],1.37,warning)
        stroked([polar(-101,31),polar(-101,49)],.82,warning)
        label('N',0,8,22.6,warning,1.13,.07)
        label('0',0,-18,13.2,ink,1.18,.05)
        label('km/h',0,-30,5.,lcdgrey)
        label('C O M F O R T',0,-43,4.4,ink)
        for s in [-1,1]:
            stroked([(s*142,27),(s*60,27),(s*51,13),(s*51,-10),(s*62,-28),(s*124,-28)],.5,lcdgrey)
            stroked([(s*68,-10),(s*124,-10)],.27,lcdgrey)
        for x in [-120,-103,-86,-69]:
            dot('TFT  |  telltales',ice if x<-90 else lcdblue,p(x,35,27.9),n,2.4,.46,9)
        label('TRIP   1',-93,15,6,lcdgrey)
        label('15.8   km',-93,2,8.4)
        label('12:00',-93,-18,6.6)
        label('WATER',80,15,5.3,lcdgrey)
        label('OIL',79,1,5.3,lcdgrey)
        label('84',119,15,6.4,ink)
        label('92',119,1,6.4,ink)
        label('RANGE',80,-18,5.3,lcdgrey)
        label('386',119,-18,6.4)
        label('S E N N A',97,37,6.2,ink,1.22,.21)
        # Top face rotates to face the driver, its up axis is local −X.
        ctr=p(0,66.55,-3.5)
        def race(x,y,h=0):return ctr+u*x-n*y+v*h
        plaque('Track  |  bezel',nero,ctr,u,-n,rect(292,40,10),2.6,.92)
        plaque('Track  |  panel',dashglass,race(0,0,.6),u,-n,rect(281,35,9),1)
        textobj('Track  |  gear',warning,'N',race(-107,0,1),u,-n,20,.13,.1,1.1,1.19)
        textobj('Track  |  speed',ink,'0',race(100,0,1),u,-n,18,.13,.12,1,1.12)
        textobj('Track  |  units',lcdgrey,'km/h',race(119,-4,1),u,-n,4.5,.14)
        for i in range(38):
            plaque('Track  |  rev bar',warning if i<5 else lcdgrey if i<=33 else ledred,race(-78+i*4.2,5,1),u,-n,[(-1.9,-3),(.6,-3),(1.9,3),(-.6,3)],.52)
        for i in range(9):
            textobj('Track  |  rpm',ink,str(i),race(-78+i*18.5,-6,1.2),u,-n,6.4,.12)
        for i in range(13):
            dot('Cluster  |  LED well',nero,race(-60+10*i,-20.4,.62),v,3.4,1.5,12)
            dot('Cluster  |  shift light',ice if i<4 else red if i>9 else glassdark,race(-60+10*i,-20.4,1.49),v,2.42,1,12)
with section(sub='IP  |  Folding driver display'):display()


def dial(name,c,u,v,r,label='',rim=alloy,fill=black,lit=ink,notches=True):
    n=u.cross(v)
    def P(x,y,z=0):return V(c)+(x*u+y*v+z*n)*r
    lathe(name+'  |  bezel',darkmetal,c,n,[(z*r,q*r) for z,q in [(-.3,1),(.07,1),(.15,.93),(.15,.68),(-.13,.68)]],detail(48,24),autosharp=.60)
    torus(name+'  |  rim',rim,P(0,0,.134),n,r*.925,r*.046,detail(54,27),8)
    if notches:
        lathe(name+'  |  barrel',rim,c,n,[(z*r,q*r) for z,q in [(.11,.743),(.38,.734),(.54,.69),(.585,.633),(.578,.5),(.39,.493),(.092,.47)]],detail(56,30),autosharp=.63)
        if HD:
            b=Batch()
            for a in ang(59):
                d=u*cos(a)+v*sin(a)
                b.add(*boxdata(P(.742*cos(a),.742*sin(a),.283),(r*.034,r*.029,r*.273),rowframe(d,n.cross(d))))
            b.done(name+'  |  knurl',bolt,autosharp=.61)
        hh=.5
    else:hh=.16
    dot(name+'  |  push',fill,P(0,0,hh),n,r*.617,r*.252,detail(55,28),bevel=min(1.7,r*.075))
    torus(name+'  |  trim',chrome,P(0,0,hh+.11),n,r*.60,r*.029,detail(42,25),6)
    if label:
        textobj(name+'  |  key',lit,label,P(0,0,hh+.14),u,v,r*min(.303,1.09/len(label)),.135,0,1.,.92)
    return P(0,0,hh+.14)

def tablet():
    c=V((1844,-7,608));n=norm((1,-.116,.204));u=norm(Z.cross(n));v=n.cross(u)
    p=lambda x,y,z=0:c+u*x+v*y+n*z
    box('IRIS  |  support',satin,p(0,34,-93),(81,133,170),23,rowframe(u,v))
    box('IRIS  |  joint',nero,p(0,13,-45),(135,193,50),17,rowframe(u,v))
    def outline(k=1):
        return [(x*k,y*k) for x,y in path([(-61,155),(0,159),(61,155),(77,141),(82,85),(83,-14),(80,-86),(74,-109),(43,-148),(24,-155),(-24,-155),(-43,-148),(-74,-109),(-80,-86),(-83,-14),(-82,85),(-77,141)],5,True)]
    patch('IRIS  |  rear case',satin,[[p(x,y,h) for x,y in outline(k)] for h,k in [(-47,.82),(-32,.92),(-18,.977),(-8,.996),(-3,.993)]],wrap=True,caps=True,autosharp=.57)
    plaque('IRIS  |  titanium surround',alloy,p(0,0,0),u,v,outline(),9,2.59)
    plaque('IRIS  |  touch sheet',black,p(0,0,.6),u,v,outline(.968),3,1.12)
    pipe('IRIS  |  lip',bolt,[p(x,y,.71) for x,y in outline(.976)],.81,7,True)
    plaque('IRIS  |  TFT',lcdedge,p(0,58,1),u,v,rect(118,152,1),.72)
    for s in [-1,1]:
        dot('IRIS  |  sensor',nero,p(s*69,58,1),n,2.18,.6,12)
    def txt(label,i,j,h,m=ink,width=1.0):
        textobj('IRIS  |  '+label,m,label,p(i,j,1.56),u,v,h,.125,0,1.,width)
    def line(seq,r=.34,m=ink):
        pipe('IRIS  |  pictogram',m,[p(a,b,1.69) for a,b in seq],r,6)
    def circ(x,y,r,mat=ink):
        torus('IRIS  |  icon',mat,p(x,y,1.68),n,r,.34,18,6)
    txt('12:00 PM',41,127,4.4)
    txt('Home menu',0,117,4.61)
    for j,(h,xx) in enumerate([(2,-51),(3.5,-48.5),(4.7,-46),(6,-43.5)]):
        line([(xx,125),(xx,125+h)],.56,lcdgrey)
    line([(-3,128),(0,131),(3,128),(2,128),(2,125),(-2,125),(-2,128),(-3,128)],.32)
    line([(-56,122),(56,122)],.2,lcdgrey)
    menus=['Phone','Media','Navigation','Radio','Variable Drift','Rear camera','User Manual']
    for i,label in enumerate(menus):
        x=(i%2-.5)*55;y=102-(i//2)*24
        plaque('IRIS  |  tile',lcdblue,p(x,y,1.27),u,v,rect(52.8,21.6,2.22),.55)
        txt(label,x+6,y-5,4.24,ink,.97)
        a=x-19;b=y+4
        def icon(seq,r=.48):line([(a+xx,b+yy) for xx,yy in seq],r,lcdgrey)
        if i==0:icon([(-2,3),(-3,2),(-3,1),(-2,-1),(0,-3),(2,-3),(3,-2),(1,-1),(0,-2),(-2,1),(-1,2),(-2,3)])
        if i==1:
            icon([(-1,-2),(-1,3),(3,4),(3,-1.3)])
            for k in [-1,3]:dot('IRIS  |  note',lcdgrey,p(a+k-.6,b-1.9+.17*k,1.67),n,1.05,.55,12)
        if i==2:icon([(-3,0),(3,3),(0,-3),(-.4,-.4),(-3,0)])
        if i==3:
            icon([(-2,-4),(0,2),(2,-4)]);circ(a,b+2,1)
            for k in [-1,1]:icon([(k*2,4),(k*3,2),(k*2,.5)])
        if i==4:
            icon([(-1.5,2),(-1.5,4),(1.5,4),(1.5,-1),(-1.5,-1),(-1.5,2)])
            for k in [-1,1]:icon([(k,-1),(k+.75,-3),(k-.35,-4.8)],.31)
        if i==5:
            icon([(-3,2),(-1,2),(0,3),(1,3),(2,2),(3,2),(3,-2),(-3,-2),(-3,2)])
            circ(a,b,1.22)
        if i==6:icon([(-2,-3),(-2,3),(1,3),(2,2),(2,-3),(-2,-3),(-2,-2),(1,-2)],.39)
    line([(-58,3),(58,3)],.22,lcdgrey)
    for xx in [-43,43]:
        txt('LO',xx,-9,7.7,ink,1.2)
        line([(xx-6,-2),(xx+6,-2)],.66,ice)
    line([(-8,-9),(-4,-8),(-2,-6),(3,-6),(7,-8),(9,-9),(9,-10),(-8,-10),(-8,-9)],.38)
    circ(-4,-10,1.41);circ(5,-10,1.41)
    for xx in (-20,20):
        line([(xx-4,-6),(xx+4,-6),(xx+3,-11),(xx-3,-11),(xx-4,-6)])
        for k in [-2,0,2]:
            line([(xx+k,-8),(xx+k+.5,-10),(xx+k,-12)],.25)
    # Three machined controls in the inverted triangular part of the display.
    pos=dial('IRIS  |  volume',p(0,-49,1),u,v,22)
    torus('IRIS  |  volume logo',ink,pos,n,4.94,.36,32,6)
    pipe('IRIS  |  wave',ink,[pos+u*(x*4.7)+v*(.86*sin(pi*x)) for x in lin(12,-1,1)],.37,6)
    for s in (-1,1):
        x=32*s
        dial('Drive mode',p(x,-98,1),u,v,23.9,'ESC' if s<0 else 'MANUAL')
        for a,key in [(-48,'C'),(48,'T'),(180,'H' if s<0 else 'P')]:
            xx=x+23*sin(rad(a));yy=-98+23*cos(rad(a))
            dot('Mode  |  detent',trim,p(xx,yy,3),n,5.7,4.3,18,bevel=.75)
            textobj('Mode  |  index',ink,key,p(xx,yy,5.34),u,v,4.46,.2)
        plaque('Mode  |  fin',alloy,p(x,-81,13),u,v,rounded([(-4,-4),(-2,9),(2,9),(4,-4)],2),12,1)
        dot('Mode  |  LED',warning,p(x,-76,13.6),n,1.2,.58,10)
    dial('Mode  |  active',p(0,-128,1),u,v,12,'ACTIVE',notches=False)
with section(sub='IRIS  |  Central display · drive modes'):tablet()


def selector():
    seq=[(1320,500,77),(1550,336,83),(1740,260,74),(1881,279,68),(1964,311,60),(2090,316,59),(2260,300,71),(2450,314,71),(2600,399,91),(2732,535,123)]
    rows=[]
    for x,z,w in seq:
        rows.append(both([(x,0,z),(x,w*.6,z-2.5),(x,w*.89,z-12),(x,w,z-42),(x,w+4,197),(x,w+18,168)]))
    skin('Tunnel  |  raised spine',satin,rows,6,5,face=Z,solid=5)
    tray=[(1808,298,36),(1862,338,43),(2029,374,52),(2186,343,51),(2355,334,51),(2450,352,56)]
    rows=[]
    for x,h,w in tray:
        rows.append(both([(x,0,h),(x,w*.77,h),(x,w*.967,h-6),(x,w,h-21),(x,w*.84,h-70),(x,w*.46,h-108)]))
    skin('Tunnel  |  saddle',cf,rows,5,4,face=Z,solid=7)
    xx=[(1915,406,23),(1931,417,38),(1973,407,40),(2017,388,40),(2063,373,38),(2120,358,37),(2210,350,37),(2284,349,35),(2330,351,23)]
    above=pchip(xx)
    rows=[]
    for x,h,w in xx:
        rows.append(both([(x,0,h),(x,w*.79,h),(x,w,h-6),(x,w+2,h-18),(x,w+7,h-53),(x,w-3,h-91)]))
    skin('Selector  |  saddle',satin,rows,6,5,face=Z,solid=4)
    def panel(l,t=0):
        h,w=above(l)
        return V((l,t*w,h+1.85+1.04*(1-t*t)))
    patch('Selector  |  piano lacquer',black,[[panel(x,q) for q in lin(8,-.79,.79)] for x in lin(54,1916,2329)],face=Z,solid=4,bevel=1.27)
    for s in [-1,1]:
        pipe('Selector  |  edge',bolt,[panel(x,.8*s) for x in lin(58,1916,2329)],1.74,8)
    for i,label in enumerate('RND'):
        x=1953+i*51.
        c=panel(x)
        u=Y;v=norm(panel(x-3)-panel(x+3));n=u.cross(v)
        plaque('Gear  |  rocker recess',trim,c+3*n,u,v,rect(52,46,9),7,1.42)
        plaque('Gear  |  rocker',alloy,c+9*n,u,v,rect(49,40,8),10,4)
        plaque('Gear  |  pad',nero,c+n*9.65,u,v,rect(46,34,6),3.9,1.8)
        textobj('Gear  |  '+label,warning if i==1 else ink,label,c+n*10.2,u,v,12,.28,.075,1,1.08,.012)
        if i==1:
            beam('Gear  |  selected',warning,c-v*11+n*10-u*6,c-v*11+n*10+u*6,1.45,1.34,.43,n)
    for l,x in zip(['(P)','LAUNCH','A','<>'],[2119,2170,2222,2275]):
        c=panel(x)
        u=Y;v=norm(panel(x-4)-panel(x+4))
        pos=dial('Selector  |  '+l,c+u.cross(v)*2.4,u,v,16.7,l,bolt,black,ink,False)
    box('Tunnel  |  glove bin',leather,(2440,0,323),(186,149,82),25)
    plaque('Tunnel  |  pocket rim',nero,(2444,0,364),Y,-X,rect(115,131,25),5,1.64)
    plaque('Tunnel  |  pocket',floorfabric,(2443,0,365),Y,-X,rect(102,119,22),4)
    for j in range(-5,6):
        beam('Tunnel  |  ribs',rubber,(2443+j*8,-43,365),(2443+j*8,43,365),3.55,3.2,1.2,Z)
with section(sub='Tunnel  |  7-speed selector'):selector()

def headliner():
    # Double-sided centre T-bar, light panel and the overhead engine start pod.
    c=V((2268,0,1066));u=Y;v=norm((1,0,.147));n=u.cross(v)
    p=lambda x,y,h=0:c+u*x+v*y+n*h
    def trapeze(t):
        return [(x*t,y*t) for x,y in rounded([(-72,-121),(-97,-74),(-71,99),(-49,123),(49,123),(71,99),(97,-74),(72,-121)],28)]
    patch('Canopy  |  console shell',satin,[[p(x,y,h) for x,y in trapeze(f)] for f,h in [(.89,-68),(1,-37),(1,-17),(.966,-4),(.91,0)]],wrap=True,caps=True,autosharp=.8)
    plaque('Canopy  |  overhead controls',black,p(0,30,1),u,v,rounded([(-66,-64),(-65,-28),(-55,61),(-43,70),(43,70),(55,61),(65,-28),(66,-64)],14),3,1.42)
    textobj('Canopy  |  SRS label',lcdgrey,'PASS  AIR BAG  OFF',p(0,87,1.5),u,v,3.3,.12,spacing=1.24)
    dial('Canopy  |  fan',p(-39,41,1.5),u,v,14.85,'FAN',chrome,trim,ink,False)
    dial('Canopy  |  mode',p(0,59,1.5),u,v,18.6,'RACE',chrome,trim,ink,True)
    dial('Canopy  |  central lock',p(39,41,1.5),u,v,14.85,'LOCK',chrome,trim,ink,False)
    pos=dial('Ignition  |  start',p(0,9,1.6),u,v,26.63,'',chrome,red,ink,True)
    for t,y,h in [('START',5.8,3.7),('ENGINE',0,4.4),('STOP',-5.8,3.7)]:
        textobj('Ignition  |  engraving',ink,t,pos+v*y,u,v,h,.2,spacing=1.14)
    torus('Ignition  |  halo',ledred,pos-n*.33,n,15.4,.77,48,7)
    for s in [-1,1]:
        plaque('Canopy  |  release bezel',trim,p(s*99,-46,-22),u,v,rect(48,119,16),51,9)
        plaque('Canopy  |  release',alloy,p(s*99,-21,-20),u,v,rect(42,47,6),12,3)
        plaque('Canopy  |  lamp',led,p(s*99,-80,-18),u,v,rect(31,19,5),9,3)
        plaque('Canopy  |  regulator',darkmetal,p(s*24,-48,5),u,v,rect(37,21,5),13,2.7)
        plaque('Canopy  |  rocker',nero,p(s*24,-48,7),u,v,rect(31,18,4),8,2)
        pipe('Canopy  |  window icon',ink,[p(s*24+t,-48+z,7.33) for t,z in [(-5,-3),(-4,2),(5,3),(5,-3)]],.47,6,True)
    for i in [-1,0,1]:
        plaque('Canopy  |  reading',trim,p(i*26,-73,2),u,v,rect(24,22,5),5,1.2)
        torus('Canopy  |  lamp icon',ink,p(i*26,-72,2.43),n,3.18,.39,16,6)
        for sj in [-1,0,1]:
            beam('Canopy  |  ray',ink,p(i*26+sj*2,-77,2.3),p(i*26+sj*3.4,-80,2.3),.57,.57)
    for j in range(6):
        beam('Canopy  |  microphone',gasket,p(-24,-88-j*2.7,.2),p(24,-88-j*2.7,.2),1.6,1.4,.5,n)
    # Mirror aimed at the left seat
    c=V((2027,-11,979));n=norm((1,-.205,-.11));u=norm(Z.cross(n));v=n.cross(u)
    pipe('Mirror  |  rear view stalk',trim,[(2077,0,1097),(2046,0,1054),(2008,1,1023),(2001,0,985)],12.3,14,steps=6)
    sphere('Mirror  |  ball',darkmetal,c-n*26,18,n=24)
    plaque('Mirror  |  housing',trim,c,u,v,rect(207,66,24,9),34,8)
    plaque('Mirror  |  seal',gasket,c+n*2,u,v,rect(201,62,22,9),4,1)
    plaque('Mirror  |  auto dimming',mirror,c+n*2.7,u,v,rect(192,53,19,9),1.44,.62)
    dot('Mirror  |  sensor',ice,c-v*30+n*2,n,1.7,.47,9)
with section(sub='Canopy  |  Starter · rear view'):headliner()

