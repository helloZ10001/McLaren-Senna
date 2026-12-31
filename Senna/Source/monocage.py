"""Composite cell, bonded inserts and separate detachable frame detail.

The exposed tub silhouette, apertures and hard points are based on public
photographs. Dimensions of the hidden load paths and hardware are illustrative.
X is fore to aft. All numerical dimensions in this file are millimetres.
"""
def pressed_aperture(name,mat,c,u,v,w,h,rim,depth,p=.42):
    # A pressed opening with a rolled shoulder, throat and rear return.
    # u cross v is its visible normal. Dimensions measure the clear bore.
    a=V(u).normalized();b=V(v).normalized();n=a.cross(b)
    def outline(s,z):
        return ellipse(V(c)+z*n,a*(w*.5+s),b*(h*.5+s),detail(44,24),p)
    rows=[outline(s,z) for s,z in [
        (rim-1,-depth),(rim,0),(rim-1.33,1.),(.41*rim,1.95),(1.15,.6),
        (0,-1.8),(.12,-depth+1.32),(1.,-depth)]]
    patch(name,mat,rows,wrap=True,closed=True,flip=True,autosharp=.68)
    return n

def inset_pt(c,normal,span=30.,radius=8,mat=bolt):
    n=norm(normal)
    a,b,_=basis(n,Y if abs(n.dot(X))>.5 else X)
    p=V(c)
    box('Cage  |  bonded insert',mat,p,(span,span*1.025,5.3),2.52,rowframe(a,b))
    ring('Cage  |  threaded boss',darkmetal,p+n*2.8,n,radius*.605,radius,3.46,detail(22,14),.62)
    dot('Cage  |  socket',cavity,p+n*3.,n,radius*.61,.53,12)

def horn():
    # Upper profile is relieved for the rack housing at x=1085.
    # Section rings develop from a compound socket to a splayed footwell.
    spans=[(848,299,201,381,57),(870,299,202,379,57),
        (937,282,236,346,52),(995,258,236,312,48),(1050,247,220,275,48),
        (1082,244,207,267,48),(1110,242,203,277,50),(1142,243,184,322,57),
        (1175,245,169,403,64),(1234,253,148,552,85),(1302,246,148,610,112)]
    rows=[]
    for x,y,z,t,w in spans:
        rows.append(ellipse((x,y,.5*(t+z)),Y*w,Z*(t-z)*.5,detail(36,24),.38))
    skin('Cage  |  moulded front leg',cf,rows,detail(6,4),1,wrap=True,caps=True,flip=True,tension=.2)
    # Alloy interface with two deep cells. Inside and outside skins are
    # modelled separately so the reveal is visible with the subframe off.
    P=V((848,299,291))
    flange=[]
    for d,f in ((.5,-1),(-2.,1.5),(-15.,1.5),(-18.,.4),(-20,-2),
            (-20.,-13.),(-19.,-15.),(-14.,-16.),(-6.,-16.)):
        flange.append(ellipse(P+X*d,Y*(57+f),Z*(90+f),detail(48,32),.37))
    patch('Cage  |  machined crash flange',alloy,flange,wrap=True,closed=True,autosharp=.63)
    for sign in (-1,1):
        o=P-X*18.3+sign*Z*37.2
        pressed_aperture('Cage  |  twin cavity',casting,o,-Y,Z,72.,61.,7.,18.)
        box('Cage  |  recess',cavity,o+X*16.,(2.7,87,72),1.3)
        beam('Cage  |  internal brace',darkmetal,o+X*11-Y*39-Z*25*sign,o+X*11+Y*39+Z*25*sign,5.1,3.1,.72,X)
    box('Cage  |  centre web',alloy,P-X*10,(21,92,10),2.31)
    screws=[P-X*21.26+Y*y+Z*z for y,z in [(-37,77),(37,77),(-49,36),(49,36),(-49,-36),(49,-36),(-37,-77),(37,-77),(0,0)]]
    addbolts('Cage  |  crash plate bolts',darkmetal,screws,-X,4.3,4.1,6,True)
    for h in ((875,355,282),(945,332,274),(1012,308,264),(1161,307,272),(1221,336,281)):
        inset_pt(h,Y,29,8.75)
    flange_edge=[V((x,y+w-2,z+16)) for x,y,z,t,w in spans]
    pipe('Cage  |  transverse lap',satin,flange_edge,3.45,7,steps=5)
    # Formed dash wall. The forward and side skins intersect the existing
    # cast-in wheel houses and make the front of the tub continuous.
    bulk=[
        [(1124,0,669),(1136,150,671),(1165,337,674),(1232,528,681),(1355,651,700)],
        [(1144,0,596),(1150,150,594),(1161,323,591),(1213,529,607),(1365,629,636)],
        [(1184,0,487),(1184,147,486),(1197,313,487),(1232,493,510),(1420,618,535)],
        [(1227,0,367),(1219,131,366),(1225,306,361),(1255,458,388),(1470,609,425)],
        [(1232,0,254),(1235,165,251),(1255,323,257),(1282,438,267),(1509,578,290)],
        [(1253,0,151),(1262,206,153),(1250,339,154),(1317,438,154),(1550,579,170)]]
    skin('Cage  |  footbox shell',cf,bulk,6,5,face=-X,solid=9.5)
    # Cowl lip and the staggered metal clips around the windshield base.
    top=path([(1099,0,675),(1110,180,676),(1139,360,681),(1221,545,694),(1376,690,710)],5)
    patch('Cage  |  cowl gutter',cf,[[q+V((x,0,z)) for x,z in ((0,0),(6,-9),(16,-10),(32,-8),(42,2),(66,4))] for q in top],face=Z,solid=5)
    pipe('Cage  |  cowl pressure seal',gasket,top,5.1,9)
    for k in (1,4,9,13,17):
        pos=top[k]+V((17,0,-2))
        a=norm(top[k+1]-top[k-1]);b=Z.cross(a)
        box('Cage  |  plenum tab',casting,pos,(33,32,6),2.26,rowframe(a,b))
        dot('Cage  |  plenum bolt',bolt,pos+Z*4,Z,5,4.3,6,bevel=.64)
    # Hard points and shear ribs. Keep the lower wishbone bearings outboard.
    for a,b in [((1220,143,304),(1145,87,619)),((1209,299,345),(1154,373,617)),
                ((1149,105,607),(1160,353,611)),((1162,375,603),(1260,536,654)),
                ((1222,307,320),(1280,475,421))]:
        c=V(a);d=V(b);e=d-c
        ribs=[]
        for t,wd,hi in ((0,26,37),(.18,20,29),(.53,18,25),(.82,20,29),(1,29,36)):
            ribs.append(ellipse(lerp(c,d,t),X*hi,norm(e.cross(X))*wd,16,.54))
        skin('Cage  |  footbox rib',satin,ribs,4,1,wrap=True,caps=True,flip=False)
    a=norm((-1,.026,-.312));u=norm(Y.cross(a));v=a.cross(u)
    port=V((1165,220,497))
    dot('Cage  |  loom recess',trim,port,a,81,27,36,bevel=7)
    pressed_aperture('Cage  |  footwell return',satin,port+a*14,u,v,127,125,19,13,.81)
    ring('Cage  |  bush face',darkmetal,port+a*13,a,38,57,11,detail(45,25),2)
    dot('Cage  |  feedthrough',gasket,port+a*21,a,36,11,20,bevel=3)
    nutsring('Cage  |  flange screws',port+a*20,a,47,5,4.4,4.3)
    brace=V((1164,394,612))
    foot=[brace+V((x,-18,z)) for x,z in [(43,26),(-9,20),(-22,9),(-23,-11),(27,-23),(57,-17)]]
    extrude('Cage  |  upper mounting socket',casting,foot,Y*36,2.25)
    dot('Cage  |  top bush',magnesium,brace-X*12,Y,18,70,22,bevel=1.71)
    dot('Cage  |  top stud',bolt,brace-X*12+Y*37,Y,10,9,6,bevel=.92)


def rear_cell():
    # The rear arch ties the two pillars to the bonded window surround.
    # Each outboard post contains a separate slot with a rolled return.
    for sign in (-1,1):
        with section(side=sign):
            field=V((2791,373,907))
            up=norm((.0,-.16,1.));side=norm((0,1,.16))
            centre=field-X*17
            # A tapered panel around the harness aperture. Its outer corners
            # and lower edge are carried into the adjoining wall.
            def ringed(d,w,h,p=.37,b=0):
                return ellipse(centre+X*d+Z*b,side*w,up*h,detail(52,30),p)
            rims=[ringed(10,94,28),ringed(1.,94,28),ringed(-4.,98,32),
                    ringed(-4.,109,44),ringed(0.,118,51),ringed(2.,134,68),
                    ringed(2.2,162,156,.49,8),ringed(46.,162,156,.49,8),
                    ringed(44.,114,66),ringed(44.,96,32),ringed(37.,94,28)]
            patch('Cage  |  harness passage',cf,rims,wrap=True,closed=True,autosharp=.84)
            pipe('Cage  |  slot bead',gasket,ringed(-4.5,97,31),3.4,8,True)
            addbolts('Cage  |  reinforcement studs',darkmetal,
                [centre-X*.2+side*z+up*y for z in [-119,119] for y in [-47,47]],-X,4.12,3.78,6,True)
            # Rear cowl frame, transparent centre left open.
            rim=path([(2788,243,804),(2782,238,952),(2789,208,1032),(2793,166,1059),(2796,0,1069)],5)
            web=[[q+V((xx,y,zz)) for xx,y,zz in ((-12,14,2),(-7,4,1),(0,0,0),(27,0,0),(56,4,1),(61,13,2))] for q in rim]
            patch('Cage  |  bulkhead flange',satin,web,face=-X,solid=4.4,bevel=1.)
            pipe('Cage  |  bonded glass return',gasket,rim,7.3,10)
            for y in (236,519):
                a=V((2783,y-27,1008));b=V((2777,y+14,744))
                beam('Cage  |  rear jamb rib',satin,a,b,21,33,8,Y)
            # Upper window surround joins the roof bridge.
            top=[]
            for q in lin(22,0,.975):
                p=roof(2772,q)
                t=ramp(q,.15,.98)
                top.append([p+V((-19,0,-31)),p+V((-36,0,-51)),
                    p+V((-22,0,-74-13*t)),p+V((26,0,-82-12*t)),
                    p+V((64,0,-59-12*t)),p+V((65,0,-28))])
            skin('Cage  |  rear header box',satin,top,1,3,face=-Z,solid=5.5)
            for y in (102,321,537):
                inset_pt((2774,y,732),-X,32,8.5,darkmetal)
            # Trace the main transition into the sill and close the trough
            # on its inner side. The outside lower flange stops short of the door.
            panels=[]
            for x,y,width,z in [(1518,602,7,244),(1558,622,17,269),(1591,638,26,288),
                (1661,632,54,232),(1790,633,71,201),(2210,641,72,207),
                (2452,641,65,222),(2600,637,59,263),(2690,620,83,364),
                (2757,618,79,471),(2823,601,75,593)]:
                panels.append([(x,y-53,z-22),(x,y-23,z-2),(x,y+6,z+2),
                    (x,y+width,z-17),(x,y+width+5,178),(x,y+width-9,143),
                    (x,y-37,141),(x,y-55,148)])
            skin('Cage  |  inner side closure',satin,panels,5,3,wrap=True,caps=True)
            # Cabin-side heel ribs, floor bosses and a glass bead channel.
            for i in (0,1):
                pos=179+342*i
                a=V((1932,pos,160));b=V((2576,pos,160))
                beam('Cage  |  bucket reinforcement',satin,a,b,55,15,6.35,Y)
                for t in (.046,.96):
                    q=lerp(a,b,t)
                    box('Cage  |  seat pickup',darkmetal,q+Z*7,(81,51,9),4.35)
                    ring('Cage  |  captured nut',bolt,q+Z*12,Z,5.75,11.3,5.8,21,1.)
                    dot('Cage  |  seat bolt bore',cavity,q+Z*12.4,Z,5.6,1.,16)
            for x in (1607,1834,2618):
                q=V((x,331,161))
                dot('Cage  |  floor plug',gasket,q,Z,21,4,20,bevel=.9)
                torus('Cage  |  plug bead',satin,q+Z*2,Z,18,1.4,24,6)
            # The opaque side of the rear bulkhead is ribbed above the floor.
            wall=V((2777,361,460));tall=norm((.106,0,1));ahead=norm((-1,0,.106))
            for y in [-151,146]:
                rail=wall+y*Y+ahead*1.8
                beam('Cage  |  wall stiffener',cf,rail-tall*272,rail+tall*281,24,17,7,Y)
            f=wall+ahead*3
            pressed_aperture('Cage  |  recessed panel bead',satin,f,-Y,tall,234,383,19,12,.31)
            for p in [f+tall*k+Y*j for k in [-198,198] for j in [-98,98]]:
                dot('Cage  |  access rivet',darkmetal,p+ahead*3,ahead,5,3.,14,bevel=.7)
    # The tunnel follows the floor and raises at the rear firewall.
    trunk=[]
    for x,w,h in [(1328,102,276),(1447,85,249),(1636,78,211),
            (2002,76,209),(2294,80,216),(2448,85,218),(2593,84,269),
            (2680,89,349),(2741,104,493),(2782,118,585)]:
        h=min(h,238) if x<1650 else h
        trunk.append(both([(x,0,h),(x,.52*w,h),(x,.76*w,h-6),(x,w,174),(x,w+28,159)]))
    skin('Cage  |  structural tunnel',satin,trunk,4,4,face=Z,solid=7)
    for x in [1650,1895,2112,2330]:
        addbolts('Cage  |  tunnel rivets',darkmetal,[(x,q,164.5) for q in (-94,94)],Z,4,3,8)
    pipe('Cage  |  bulkhead lower bond',satin,[(2751,y,191+28*(abs(y)/578)**9) for y in lin(24,-573,573)],11.6,12)

def cell_detail():
    for s in (-1,1):
        with section(side=s):horn();cell_returns()
    rear_cell()
    rear_cassette()



def cell_returns():
    # Blend the side panels into the upper cowl and the smaller floor core.
    rows=[
      [(1147,362,659),(1191,489,673),(1279,605,702),(1409,709,726),(1438,703,711)],
      [(1156,367,603),(1190,478,605),(1311,570,637),(1434,688,664),(1487,688,654)],
      [(1191,341,503),(1235,459,504),(1335,559,513),(1467,618,538),(1553,681,571)],
      [(1195,321,391),(1258,443,399),(1373,527,428),(1501,590,461),(1604,678,458)],
      [(1171,294,295),(1272,426,283),(1400,537,302),(1528,609,323),(1627,676,329)],
      [(1164,287,232),(1269,430,213),(1393,503,216),(1556,620,217),(1658,684,225)],
      [(1180,290,192),(1273,416,163),(1401,508,167),(1551,604,168),(1696,661,151)],
      [(1216,278,165),(1277,408,132),(1404,492,134),(1551,578,136),(1688,637,136)]]
    skin('Cage  |  wheelhouse cheek',satin,rows,5,5,face=(-1,1,0),solid=9)
    beam('Cage  |  outboard flange',cf,(1201,533,614),(1390,693,690),54,22,7,X)
    for p in [(1247,565,647),(1343,647,677),(1392,684,694)]:
        n=norm((-.391,.63,.54))
        dot('Cage  |  scuttle rivet',casting,p,n,7.3,4.5,14,bevel=1.)
        dot('Cage  |  scuttle boss',darkmetal,V(p)+n*3.3,n,4.3,2.4,6)
    # Main windscreen rail. Widening the root avoids a point load on the tie.
    rails=[]
    for t in lin(36):
        p=wind(t,.973)-Z*24.-Y*11.
        w=14.5+5*(1-t)**2+4*ramp(t,.844,1)
        h=13.2+10*(1-t)**2+7*ramp(t,.85,1)
        arc=norm(wind(min(1,t+.005),.973)-wind(max(0,t-.005),.973))
        a,b,_=basis(arc,Y)
        rails.append(ellipse(p,a*w,b*h,detail(18,12),.59))
    patch('Cage  |  inner windscreen rail',cf,rails,wrap=True,caps=True,flip=True)
    # Elastic lip stops short of the glass, rolled at the bottom.
    rail=path([(1586,761,488),(1646,759,272),(1719,734,225),
        (1910,708,224),(2255,698,228),(2484,688,236),(2618,672,288),
        (2735,676,494),(2780,654,810)],7)
    sharp=[]
    for q in rail:
        left=max(0.,ramp(q.z,308.,450.)-ramp(q.x,2272,2480))
        right=ramp(q.x,2582,2735)
        d=V((38.*left+12*right,-(28+29*left+18*right),-13))
        sharp.append([q+d,q+d*.59+Z*3,q+d*.17-Z*1.,q+d*.08-Z*5,q+.42*d-Z*13,q+d-Z*17])
    skin('Cage  |  aperture pinch flange',satin,sharp,1,3,face=Z,solid=2.75)
    skin('Cage  |  front sill return',cf,[
        [(1515,667,608),(1542,683,599),(1560,701,558),(1583,728,485)],
        [(1541,646,530),(1569,682,534),(1588,709,507),(1600,733,449)],
        [(1553,637,400),(1582,686,391),(1601,714,378),(1607,747,368)],
        [(1540,599,233),(1601,681,248),(1636,723,275),(1650,751,260)],
        [(1549,594,154),(1610,663,148),(1648,712,171),(1711,735,189)]],6,4,face=(-1,1,0),solid=9.)
    # No exposed leg behind the roll hoop. The corner joins into the two
    # large subframe attachments and a flange around the rear window.
    skin('Cage  |  hinge pillar return',satin,[
        [(2753,468,1065),(2786,480,1060),(2817,479,1046),(2838,493,1022)],
        [(2750,529,941),(2790,546,946),(2832,539,936),(2866,514,909)],
        [(2786,611,801),(2828,619,806),(2866,603,796),(2892,538,777)],
        [(2807,634,670),(2841,648,672),(2888,626,653),(2891,522,657)],
        [(2775,666,442),(2812,667,454),(2878,630,446),(2882,546,461)],
        [(2677,688,315),(2752,687,311),(2834,643,308),(2864,538,306)],
        [(2602,693,169),(2704,685,175),(2837,617,168),(2873,547,159)]],5,4,face=Y,solid=12)
    # Rear hard points and shoulders on the engine side.
    for z in (224,646):
        f=V((2893+(z-488)*.105,507,z))
        n=norm((1,0,-.105));up=norm((.105,0,1))
        box('Cage  |  pickup doubler',cf,f,(159,119,24),10.7,rowframe(Y,up))
        box('Cage  |  tapped plate',casting,f+n*13.2,(123,97,7),3.44,rowframe(Y,up))
        ring('Cage  |  mount ring',magnesium,f+n*16.3,n,17.7,32.,10,detail(32,16),1.2)
        dot('Cage  |  mount centre',cavity,f+n*18,n,18,3,21)
        addbolts('Cage  |  mount studs',darkmetal,[f+n*18.6+Y*y+up*zz for y in (-46,46) for zz in (-33,33)],n,7,6,6,True)

def rear_cassette():
    normal=norm((1,0,-.105))
    up=norm((.105,0,1))
    c=V((2892.,0,488.))
    for s in [-1,1]:
        with section(side=s):
            a=c+Y*246
            pressed_aperture('Cage  |  rear shear panel',satin,a+normal*2,Y,up,310,475,21,16,.39)
            for k in (-1,1):
                p=a+normal*6+up*216*k
                beam('Cage  |  wall bead',satin,a+normal*4+Y*112+up*212*k,a+normal*4-Y*119+up*51*k,20,8,4,up)
                addbolts('Cage  |  wall screws',casting,[p+Y*j+up*k*31 for j in (-101,0,101)],normal,4.5,3.8,7)
            edge=path([(2851,62,781),(2866,371,780),(2857,548,758),(2840,620,718)],5)
            pipe('Cage  |  rear deck lip',cf,edge,9.8,8)
    pressed_aperture('Cage  |  bulkhead service port',satin,c+normal*3,Y,up,88,216,11,9,.44)
    for k in [-73,0,73]:
        dot('Cage  |  grommet',trim,c+up*k+normal*5,normal,30,13,24,bevel=3)
        torus('Cage  |  split seal',hoserubber,c+up*k+normal*11,normal,17,3.1,20,7)
    # Thin transverse ribs across the cocoon.
    for z in [-282,279]:
        a=c+up*z
        beam('Cage  |  inner cross rib',satin,a-Y*559,a+Y*559,32,13,4,up)
with section(name='cabin',sub='MonoCage III  |  Bonded hard points',parent=ROOT):
    cell_detail()

def clearance_passages():
    """Create real pass-throughs in the sandwich walls, before assembly rigging."""
    # One closed cutter per passage, shared across the intersecting plies.
    cset=[ob for ob in bpy.data.objects if ob.type=='MESH' and ob.name.startswith('Cage  |  ')]
    tools=[];receivers=set()
    face=('footbox shell','wheelhouse cheek','toe box','front bulkhead')
    def clear(tool,targets,side):
        tools.append(tool)
        for ob in cset:
            if not any(ob.name.startswith('Cage  |  '+x) for x in targets):continue
            if suffix(-side) in ob.name:continue
            mod=ob.modifiers.new('Moulded clearance','BOOLEAN')
            mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=tool
            mod.material_mode='INDEX'
            receivers.add(ob)
    with section(name='cabin',sub='MonoCage III  |  Bonded hard points',parent=ROOT):
        for s in [-1,1]:
            with section(side=s):
                def bore(a,b,r,parts):
                    tool=cylinder('Temporary guide',satin,a,b,r,detail(48,30))
                    clear(tool,parts,s)
                # The long axis leaves room for the rise and arc of the lower eye.
                bore((1310,433,644),(1250,726,131),63.5,face)
                bore((1478,233,201),(1217,796,236),49.,face)
                bore((1411,346,420),(1202,772,472),45.,face)
                bore((1446,664,465),(1433,509,517),24.8,face)
                if s==-1:
                    bore((1051,232,315),(1454,386,485),29.2,
                        ('footbox shell','footbox rib','moulded front leg','toe box','front bulkhead'))
                    bore((1060,206,318),(1198,244,420),47.5,
                        ('footbox shell','moulded front leg','loom recess','footwell return','footbox rib'))
                    # Recess behind the inclined left footrest.
                    n=norm((1,-.10,.45));u=norm(Z.cross(n));v=n.cross(u)
                    tool=box('Temporary heel clearance',satin,V((1482,501,296))+n*9,
                        (116,221,86),12,rowframe(u,v))
                    clear(tool,face+('inner side closure',),s)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    result=[]
    for ob in receivers:
        new=bpy.data.meshes.new_from_object(ob.evaluated_get(graph),depsgraph=graph)
        if not new.polygons:raise RuntimeError('Empty moulding '+ob.name)
        result.append((ob,new))
    for ob,new in result:
        previous=ob.data;label=previous.name
        ob.modifiers.clear()
        ob.data=new
        if previous.users==0:bpy.data.meshes.remove(previous)
        new.name=label
    for tool in tools:
        geo=tool.data
        bpy.data.objects.remove(tool,do_unlink=True)
        if not geo.users:bpy.data.meshes.remove(geo)
    log('Composite mouldings with service and suspension clearance',len(result))
clearance_passages()


def toe_liner(s):
    # A continuous inner firewall separates the suspension pockets from
    # the occupants. Its forward face is visible through the moulded returns.
    # The left contour is more deeply recessed behind the three pedals.
    rear=s>0
    rails=[(158,1442,1503,1517,1466,1519,1588),
           (205,1420,1480,1505,1475,1505,1584),
           (244,1409,1454,1497,1463,1497,1582),
           (270,1398,1429,1473,1456,1491,1570),
           (320,1372,1415,1446,1421,1470,1559),
           (375,1367,1388,1437,1448,1468,1555),
           (442,1377,1396,1442,1459,1479,1546),
           (508,1374,1398,1434,1458,1488,1543),
           (574,1325,1367,1426,1435,1465,1511),
           (641,1291,1350,1411,1419,1444,1498)]
    skinrows=[]
    for z,x0,x1,x2,x3,x4,x5 in rails:
        if rear:
            r=1-ramp(z,171,610)
            x0+=23*r;x1+=24*r;x2+=39*r;x3+=65*r;x4+=39*r
        skinrows.append([(x0,0,z),(x1,210,z),(x2,352,z),(x3,492,z),(x4,560,z),(x5,614,z)])
    skin('Cage  |  inner toe panel',satin,skinrows,4,6,face=X,solid=7.)
    layers=[[V(q)+X*3 for q in row] for row in skinrows]
    skin('Cabin  |  acoustic footwell lining',floorfabric,layers,4,6,face=X,solid=4.)
    if rear:
        pipe('Cabin  |  heel mat edge',trim,[V(p)+X*4.5 for p in layers[1]],2.6,8,steps=4)
    pipe('Cage  |  liner seam',satin,[V(row[-1])-Y*3 for row in skinrows],4.5,8,steps=3)
with section(name='cabin',sub='MonoCage III  |  Bonded hard points',parent=ROOT):
    for s in (-1,1):
        with section(side=s):toe_liner(s)

