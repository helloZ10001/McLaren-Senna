"""Detail the two removable subframes, radiator support and rear extrusion.

The bracket, fixture and weld details are indicative. All these components
stay on the shared Frame carrier so they follow rake and disassembly.
"""
def wire_bead(name,points,r=2.,amp=.26):
    if not HD:return pipe(name,casting,points,r,7)
    # One continuous TIG run with a short-period change in bead height.
    h=section_curve(points)
    length=sum((V(q)-V(p)).length for p,q in zip(points,points[1:]))
    periods=round(length/5.0)
    ringSet=hose_rows([h(u) for u in lin(max(8,periods*4))],r,7)
    knots=[]
    for i,ring0 in enumerate(ringSet):
        p=sum(ring0,O.copy())/len(ring0)
        knots.append([p+(q-p)*(1.+amp*cos(i*1.571)) for q in ring0])
    patch(name,casting,knots,wrap=True,caps=True,flip=True)
def tabbed_bolt(code,p,n,r=6,h=5):
    n=norm(n);p=V(p)
    dot(code+'  |  flange',alloy,p+n*.86,n,r*1.52,1.9,detail(19,10),bevel=.35)
    dot(code+'  |  screw',bolt,p+n*(1.57+h*.5),n,r,h,6,bevel=.58)
    dot(code+'  |  socket',trim,p+n*(1.57+h-.05),n,r*.525,.25,6)

def rear_extrusion():
    # Hollow multi-wall bumper extrusion. Retain a double skin at the bolts.
    c=V((4285,0,493))
    def loop(y,w,h):
        return ellipse(c+Y*y,X*w,Z*h,detail(40,24),.313)
    wall=[loop(-557,37,40.5),loop(-553,39.,42.),loop(-311,39.,42.),
          loop(311,39.,42.),loop(553,39.,42.),loop(557,37.,40.5),
          loop(557,33.,36.),loop(550,33.,36.),loop(-550,33.,36.),loop(-557,33.,36.)]
    patch('Frame  |  hollow bumper beam',magnesium,wall,wrap=True,closed=True,autosharp=.55)
    box('Frame  |  horizontal web',casting,c,(72,1112,3.5),1)
    for j in [-1,1]:
        box('Frame  |  vertical web',casting,c+X*14.*j,(3.3,1111.,74.),1.)
    for z in (-27.,27.):
        q=c+X*39+Z*z
        beam('Frame  |  extrusion land',casting,q-Y*546,q+Y*546,4.4,3.5,1.6,Z)
    # A recessed towing socket and the triangular load spreader around it.
    c0=V((4324,241,494))
    pts=[c0+Y*y+Z*z for y,z in [(-49,-31),(-38,29),(46,29),(36,-30)]]
    extrude('Frame  |  tow anchor plate',casting,rounded(pts,7,3),X*6,1.5)
    dot('Frame  |  tow insert key',trim,c0+X*7,X,18.5,4,18)
    ring('Frame  |  tow boss',bolt,c0+X*9,X,11.,21.,12.,26,1.5)
    ring('Frame  |  tow thread',magnesium,c0+X*14,X,9.5,11.4,3.,26,.75)
    for y,z in [(-29,-17),(31,14),(-24,17),(23,-18)]:
        tabbed_bolt('Frame  |  tow',c0+Y*y+Z*z+X*5.6,X,4.2,4.2)
    # Two stations with a formed mounting saddle and a pair of gussets.
    for sign in (-1,1):
        with section(side=sign):
            p=c+Y*413
            box('Frame  |  rear support heel',casting,p-X*43,(11,134,108),5.1)
            box('Frame  |  saddle outer',casting,p+X*42,(7.1,129,93),3.3)
            box('Frame  |  saddle crown',casting,p+Z*44,(90,129,5.25),2)
            box('Frame  |  saddle foot',casting,p-Z*44,(90,129,5.25),2)
            for y in (-43.,43.):
                for z in (-25.,25.):
                    tabbed_bolt('Frame  |  saddle',p+X*45+Y*y+Z*z,X,7.6,7.2)
                tabbed_bolt('Frame  |  crown',p+Y*y+Z*46,Z,5.3,5.5)
                poly=[p+Y*(y-2)+X*x+Z*z for x,z in [(-47,13),(-47,-41),(-98,-65),(-134,-34)]]
                extrude('Frame  |  cradle gusset',magnesium,rounded(poly,7,3),Y*4,1.3)
                wire_bead('Frame  |  gusset weld',[p-X*49+Y*y+Z*z for z in (-39,-24,-8,8)],2.55)
            tabbed_bolt('Frame  |  saddle centre',p+X*45,X,9.8,7)
            wire_bead('Frame  |  saddle weld',[p+X*39+Y*64+Z*z for z in (-28,0,28)],2.15)
            q=V((4142,303,228))
            box('Frame  |  cradle end',magnesium,q+X*39,(10,112,76),4.9)
            addbolts('Frame  |  cradle bolts',bolt,[q+X*47+Y*y+Z*z for y in (-37,37) for z in (-20,20)],X,7.7,7.6,6,True)
            pipe('Frame  |  cradle rib',casting,[q-X*41-Y*96+Z*29,q-X*41+Y*18+Z*29,(4119,328,255),
                (4132,362,315),(4185,391,413)],5.,9,steps=4)
            for target in [(4085,393,633),(3729,415,535),(3665,474,725)]:
                if target==(4085,393,633):
                    axis=norm((294,-76,-62))
                    a=V(target)-axis*8
                    ferrule('Frame  |  strut collar',a,axis,34.2,47,casting,2.)
                    tabbed_bolt('Frame  |  strut end',a+axis*24,axis,12.,10.7)
                else:
                    axis=norm((64,-59,-190))
                    a=V(target)
                    ferrule('Frame  |  brace collar',a,axis,29.,42,magnesium,2.1)
                    tabbed_bolt('Frame  |  brace pinch bolt',a+Y*26,Y,7.1,6.8)
    # Fasteners along the lower beam and two removable mounts.
    p=V((4184,0,228))
    for y in (-176,-94,94,176):
        dot('Frame  |  tooling bore',cavity,p+Y*y,X,10,2.4,20)
        torus('Frame  |  bore lead',magnesium,p+Y*y+X*1.5,X,10.6,1.37,23,6)
    for z in (-14,14):
        box('Frame  |  lower edge',magnesium,p+Z*z,(3.,483.,4.),1.4)

def forward_frame():
    # Lower control-arm picks, front saddle and pressed flanges.
    for s in (-1,1):
        with section(side=s):
            o=V((800,299,335))
            box('Crossmember  |  leg cover',casting,o-X*45,(7.1,143.,94.),3.41)
            for y in [-47.,47.]:
                for z in (-28,28):
                    tabbed_bolt('Crossmember  |  leg',o-X*48+Y*y+Z*z,-X,6,6)
            for i in [-1.,1.]:
                a=o+Y*(62.*i)-X*1.1-Z*32
                poly=[a+V((x,0,z)) for x,z in [(-40,7),(27,7),(27,-73),(20,-73),(-40,-16)]]
                extrude('Crossmember  |  lower tie',casting,rounded(poly,5.1,3),Y*5.2,1.)
            box('Crossmember  |  toe',magnesium,o+X*18-Z*82,(17,128,31),5)
            addbolts('Crossmember  |  toe inserts',bolt,[o+Y*50*i+X*8-Z*82 for i in [-1.,1.]],-X,6.1,5.,6,True)
            for y in (71.,162.,406.):
                p=V((800,y,389.5))
                ring('Crossmember  |  spotface',bolt,p,Z,8.3,11.25,3.24,20,.85)
                dot('Crossmember  |  access to fastener',trim,p+Z*.5,Z,8.57,1.48,19)
            a=V((828,459,353));b=V((1111,432,382))
            n=norm(b-a)
            for t in [.158,.386]:
                p=lerp(a,b,t)
                box('Crossmember  |  strut band',casting,p,(22.5,91,102),8.4,rotation('Y',-6.65)@rotation('Z',-5.9))
                tabbed_bolt('Crossmember  |  clamp',p+Y*47,Y,6,6)
            for p in (V((1037,310,209)),V((1416,310,209))):
                box('Crossmember  |  node',casting,p+Z*36,(107,134,14),6)
                addbolts('Crossmember  |  node screws',bolt,
                        [p+X*k+Y*j+Z*46 for k in (-39,39) for j in (-45,45)],Z,7.7,7.4,6,True)
                wire_bead('Crossmember  |  longitudinal weld',[p+X*54+Y*k+Z*36 for k in (-52,0,52)],2.)
            # Split coolant pipe supports. Two clips and a lock on each fitting.
            for c,d,r in [((812,488,289),(1,-.12,-.14),15),((1044,451,282),(1,-.123,-.053),15),
                         ((928,495,318),(1,-.109,-.30),18),((753,524,452),(1,.04,-.49),18),
                         ((3038,527,261),(.396,-.13,.9),15),((3120,553,226),(.84,-.356,.32),18)]:
                axis=norm(d)
                p=V(c);ferrule('Cooling  |  swage',p,axis,r+2.62,27.,magnesium,.82)
                ferrule('Cooling  |  line clip',p-axis*21,axis,r+1.25,7.13,bolt)
                ferrule('Cooling  |  clip band',p+axis*21,axis,r+1.65,6.85,bolt)
            # Expand the fan boss and condenser pipe terminations.
            axis=norm((1,0,-.32));p=V((733,277,343))+axis*59
            dot('Cooling  |  motor cover',darkmetal,p,axis,38,8.,24,bevel=3)
            ring('Cooling  |  motor band',magnesium,p,axis,38,44,8,27,1)
            nutsring('Cooling  |  motor fasteners',p+axis*5,axis,30,5,4,4)
            for i in (-1,1):
                base=V((728,277+153*i,342))
                box('Cooling  |  radiator cleat',trim,base,(78,26,42),6)
                tabbed_bolt('Cooling  |  cleat',base+X*38,X,8.,7.2)
    # Moulded cable sleeves on the pair of fan drives, brought into one plug.
    for s in (-1,1):
        lead=[(790,s*287,356),(808,s*243,363),(832,s*199,378),
            (849,s*110,408),(869,s*56,398),(876,s*25,373)]
        pipe('Cooling  |  fan signal line',insulate,lead,5.7,8,steps=4)
        box('Cooling  |  terminal',trim,(872,s*24,389),(40,27,34),5)
        box('Cooling  |  terminal latch',magnesium,(888,s*25,393),(12,14,18),2)
    beam('Cooling  |  junction rail',trim,(861,-58,376),(861,58,376),37,38,6)
    pipe('Cooling  |  front harness',insulate,[(877,31,389),(929,119,337),(974,126,298),(1077,178,270),(1134,107,261),(1266,76,282)],8.5,9,steps=5)
with section(name='mechanical',sub='Frames  |  Detail',parent='Frame'):
    rear_extrusion()
    forward_frame()

