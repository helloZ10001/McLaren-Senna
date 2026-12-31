"""Cut castings. Shared coordinate frames with powertrain.py, in millimetres.

All bores are subtractive meshes and the liners, port seats, plug electrodes,
main webs and oil pickup are individual parts. The internal water jacket and
the routes taken by oil and inlet ports are illustrative.
"""
deck_aluminium=material('V07   |   Skimmed aluminium','bac0c3',.81,.33)
sleeve_iron=material('V08   |   Honed iron','777a7c',.79,.42)
plug_ceramic=material('V09   |   Ceramic','e8e7dc',.02,.22,.4)
grain(deck_aluminium,1639,.054,.23)
grain(sleeve_iron,1730,.072,.35)
def machine_block():
    do=bpy.data.objects
    edits=set();cutters=[]
    def cut(objects,tool):
        cutters.append(tool)
        for obj in objects:
            ob=do[obj] if isinstance(obj,str) else obj
            md=ob.modifiers.new('Boring','BOOLEAN')
            md.operation='DIFFERENCE'
            try:md.solver='MANIFOLD'
            except TypeError:md.solver='EXACT'
            md.object=tool;md.material_mode='INDEX'
            edits.add(ob)
    def blank(name):return 'M840TR  |  '+name
    def bit(b,c,u,steps,N):
        b.grid(lathe_rows(c,u,steps,N),wrap=True,caps=True,flip=True)
    def applycut(b,*objects):
        cut(objects,b.done('Boring fixture',casting,smooth=True,autosharp=.73))
    c=origin
    case=blank('crankcase')
    girdle=blank('lower girdle')
    sump=blank('dry sump')
    seal=blank('sump gasket')
    mm=detail(110,64)
    # An open bed with its longitudinal ends sealed around the shaft.
    void=[(-111,-197),(-113,-128),(-136,-76),(-139,24),(-101,99),
          (-54,113),(3,112),(53,113),(101,99),(139,24),(136,-76),(113,-128),(111,-197)]
    cut([case,girdle,sump,seal],extrude('Milling fixture',casting,
         [c+V((-228,y,z)) for y,z in rounded(void,8,4)],X*462,4.4))
    cut([case],cylinder('Front seal pass',casting,c-X*311,c-X*210,32.4,detail(54,29)))
    cut([case],cylinder('Flywheel pass',casting,c+X*228,c+X*281,40.1,detail(66,38)))
    ring('Bearing  |  nose oil seal',gasket,c-X*232,X,31.4,32.55,5.36,48,.44)
    ring('Bearing  |  rear oil seal',gasket,c+X*240,X,33.19,40.3,9.7,54,.53)
    # Narrow split main caps between the crank counterweights.
    for i in range(5):
        q=c+X*(i-2)*110
        ring('Bearing  |  main shell',race_material,q,X,27.34,30.48,18.75,detail(70,38),.18)
        # Split journal holders, incorporating the stiffener and the cap feet.
        for top in (False,True):
            direction=1 if top else -1
            rim=[(38.5*cos(a),38.5*sin(a)) for a in lin(detail(45,25),0,pi)]
            rim+=[(30.46*cos(a),30.46*sin(a)) for a in lin(detail(45,25),pi,0)]
            extrude('Bearing  |  saddle' if top else 'Bearing  |  main cap',casting if top else crank_material,
                [q-X*9.55+Y*y+Z*direction*(z+.13) for y,z in rim],X*19.1,.61)
            for s in (-1,1):
                u=Y*s
                if top:
                    knee=[(34,1),(32,22),(55,25),(84,66),(128,65),(152,45),(141,14),(76,8),(70,1)]
                    extrude('Bearing  |  brace',casting,[q-X*9.3+u*y+Z*z for y,z in rounded(knee,4.6,3)],X*18.6,.84)
                    beam('Bearing  |  cast gusset',magnesium,q+u*30+Z*18,q+u*65+Z*104,8.3,19,2.2,X)
                else:
                    knee=[(35,-.2),(72,-.2),(70,-35),(48,-35),(34,-32),(25,-20)]
                    extrude('Bearing  |  cap foot',crank_material,[q-X*8.98+u*y+Z*z for y,z in rounded(knee,3.2,3)],X*17.96,.68)
                    pos=q+u*55.4
                    dot('Bearing  |  through stud',bolt,pos-Z*6,Z,5.9,78,16)
                    ring('Bearing  |  washer',alloy,pos-Z*36,Z,6,9.21,2.03,22,.14)
                    dot('Bearing  |  retaining nut',crank_material,pos-Z*41,Z,9.1,8.3,6,bevel=.57)
                    if HD:dot('Bearing  |  witness mark',race_material,pos-Z*45,Z,2.46,.74,14)
    # Floor baffles, slotted pickup and scavenge line.
    for x in (-200,-121,-31,75,159):
        baffle=box('Sump  |  perforated trap',magnesium,c+V((x,-12,-169)),(4.5,212,49),1.5)
        holes=Batch()
        for dy in lin(7,-96,70):
            bit(holes,c+V((x,dy,-175)),X,[(-5,6.48),(5,6.48)],detail(20,11))
        applycut(holes,baffle)
    q=c+V((24,57,-181))
    ring('Sump  |  scavenger',bolt,q,Z,18.2,22,14,38,1.03)
    dot('Sump  |  strainer',casting,q-Z*4,Z,18.35,1.31,36)
    for k in range(-3,4):
        a=sqrt(18**2-(k*4.7)**2)
        beam('Sump  |  pickups',gasket,q+V((-a,k*4.7,-3.24)),q+V((a,k*4.7,-3.24)),1.92,.68,.31,Y)
    pipe('Sump  |  scavenge feed',alloy,[q,q+V((0,0,26)),c+V((24,105,-129)),c+V((72,116,-119)),c+V((149,130,-117))],8,15,steps=5)
    N=detail(100,58)
    # Both banks share the 110 mm station pitch, offset by half a rod pair.
    for s in (-1,1):
        suffix_bank=suffix(s)
        def casting_id(name):return blank(name)+suffix_bank
        def label(name):return name+suffix_bank
        u=norm((0,s,1));v=u.cross(X)
        B=lambda x,y,z:c+u*z+v*s*y+X*(x+12.5*s)
        rr=rowframe(X,v)
        cylinder_offsets=[x for j,x,t in cylinder_stations()]
        jacket=casting_id('Water jacket')
        head=casting_id('Cylinder head')
        head_seal=casting_id('Head gasket')
        cover=casting_id('Cam cover')
        cover_seal=casting_id('Cover gasket')
        front=-233.8-s*12.5
        rear=240.5
        deck=box(label('Block  |  machined deck'),deck_aluminium,B((front+rear)*.5,0,233.3),(rear-front,211,5.4),1.11,rr)
        # A set of cutters is reused on the water jacket, the web and the deck.
        bores=Batch();chambers=Batch();vents=Batch();studs=Batch()
        for j,x in enumerate(cylinder_offsets):
            ct=B(x,0,0)
            bit(bores,ct,u,[(62.,50.19),(249.,50.19)],N)
            bit(chambers,ct,u,[(232.,46.89),(241.,46.89),(245.35,43.92)],N)
            # Cooling passages on the inlet and exhaust sides.
            for y in (-1,1):
                for z in [-1,1]:
                    point=B(x+z*26.,y*53.6,0)
                    bit(vents,point,u,[(151.,6.38),(235.45,6.38),(236.53,6.85),(239.45,6.85),(241.,6.38),(268.,6.38)],detail(25,14))
            # Separate honed wet sleeve with both mouths chamfered.
            r=46.5 if HD else 46.58
            wall=[(89.7,48.7),(91.5,50.21),(232.1,50.21),(235.9,50.12),
                  (236.,49.64),(236.,47.25),(235.08,r),(90.86,r),(89.7,47.47)]
            lathe(label('Liner  |  honed sleeve '+str(j+1)),sleeve_iron,ct,u,wall,mm,autosharp=.46)
            ring(label('Liner  |  fire ring'),alloy,ct+u*236.33,u,46.89,50.2,.51,N,.078)
            ring(label('Liner  |  stopper bead'),bronze,ct+u*235.91,u,50.92,51.68,.26,N,.078)
            for k in (-1,1):
                ring(label('Liner  |  jacket sealing ring'),gasket,ct+u*(104.4+5*k),u,49.5,51.8,2.06,detail(62,36),.5)
        for x in (-209.,-110.,0.,110.,218.):
            for y in (-79.,79.):
                a=B(x,y,0)
                bit(studs,a,u,[(175.,6.3),(235.14,6.3),(236.,7.51),(240.,7.51),(240.78,6.3),(310,6.3),(311,10.1),(328,10.1)],detail(25,14))
                dot(label('Head  |  tie rod'),crank_material,a+u*244,u,5.94,137,14)
                ring(label('Head  |  stud washer'),alloy,a+u*310.8,u,6.1,9.7,1.5,18,.26)
                dot(label('Head  |  twelve point nut'),bolt,a+u*315.7,u,9.1,8,12,bevel=.4)
        # Elongated coolant windows, dowel sockets and reliefs follow the
        # outside of the barrels. The sealing land remains continuous.
        windows=Batch();flutes=Batch()
        for x in cylinder_offsets:
            for y in (-1,1):
                shape=[(-29,67.12),(-11,61.42),(11,61.42),(29,67.12),(27,73.42),(-27,73.42)]
                windows.add(*extrusion([B(x+i,y*j,184.) for i,j in rounded(shape,3.01,4)],u*69))
                relief=[(-44,123),(-41,104.7),(-35,99.5),(-29,91.8),(-14,88),(14,88),
                        (29,91.8),(35,99.5),(41,104.7),(44,123)]
                flutes.add(*extrusion([B(x+i,y*j,107) for i,j in rounded(relief,5,3)],u*132.74))
                # The compressed seal is barely visible above the deck.
                ledge=[B(x+i,y*j,236.14) for i,j in rounded([(-35,65),(-11,58.4),(11,58.4),(35,65),(34,76.64),(-34,76.64)],4.55,5)]
                pipe(label('Block  |  coolant seal'),gasket,ledge,1.16,7,True)
            torus(label('Block  |  register'),gasket,B(x,0,236.04),u,51.51,1.09,detail(71,42),7)
            torus(label('Head  |  face seal'),deck_aluminium,B(x,0,239.58),u,47.75,.94,detail(72,40),7)
        for x in (-110,0,110):
            for y in (-1,1):
                ct=B(x,y*38,0)
                bit(windows,ct,u,[(150,4.9),(234.5,4.9),(235.9,5.94),(241.,5.94),(242.,4.9),(260.,4.9)],detail(28,16))
                torus(label('Block  |  weep seal'),gasket,ct+u*236.08,u,7.19,.97,23,7)
        for x in (-209,-110,0,110,218):
            for y in (-1,1):
                a=B(x,y*79,0)
                ring(label('Block  |  bolt seat'),gasket,a+u*236.24,u,7.5,10.76,.71,27,.24)
                if HD:
                    spiral=[a+u*(296.+14.4*f)+5.96*(v*sin(16*tau*f)+X*cos(16*tau*f)) for f in lin(222)]
                    pipe(label('Head  |  tie rod thread'),darkmetal,spiral,.42,5)
                dot(label('Head  |  tie rod tip'),alloy,a+u*312.63,u,5.23,.72,18,bevel=.23)
        applycut(flutes,jacket,deck,head_seal)
        applycut(windows,jacket,deck,head_seal,head)
        applycut(bores,case,jacket,deck)
        applycut(chambers,head_seal,head)
        applycut(vents,jacket,deck,head_seal,head)
        applycut(studs,jacket,deck,head_seal,head)

        # Valve wells and ports are aligned with the moving valve stems.
        wells=Batch();tunnels=Batch();ignition=Batch();ducts=Batch()
        for kind in (-1,1):
            seat,h,w=valve_centre(s,kind)
            cam=seat+h*(311+CAM_R)
            bit(tunnels,cam,X,[(-283.,25.66),(268.,25.66)],detail(70,42))
            for k in range(5):
                a=cam+X*((k-2)*110)
                ring(label('Cam saddle  |  bush'),race_material,a,X,14.12,16.78,12.96,detail(42,24),.33)
                ring(label('Cam saddle  |  journal cap'),casting,a,X,16.7,23.31,12.68,detail(48,27),.96)
                for face in (-1,1):
                    loc=a+w*face*21.4
                    box(label('Cam saddle  |  mounting face'),casting,loc-h*7,(12.7,8.2,25.8),1.56,rowframe(X,w))
                    dot(label('Cam saddle  |  cap bolt'),alloy,loc+h*8.6,h,3.85,6.2,6,bevel=.47)
            for x in cylinder_offsets:
                for t in (-1,1):
                    q=seat+X*(x+12.5*s+17.45*t)
                    radius=(16.1 if kind<0 else 14.32)
                    law=[(230.,radius+.53),(245.8,radius+.53),(249.2,radius-1.42),(252.15,10.98),
                         (254.01,5.42),(256.9,5.42),(257.48,12.62),(280.06,12.62),(280.71,14.11),(341.,14.11)]
                    bit(wells,q,h,law,detail(34,18))
                    # The short side of the runner follows the seat. The outer
                    # mouth is rounder and registers with the flange.
                    rows=[]
                    for off,z,a,b in [(20.,249.2,8.1,4.02),(32.,249.5,10.1,5.4),(47.,251.2,12.61,6.79),(64.,258.5,13.64,10.5),(83.,263.,14.2,13.3),(103.,265.4,14.76,14.),(142.,266.,14.8,14.2)]:
                        center=B(x+17.45*t,kind*off,z)
                        rows.append(ellipse(center,X*a,u*b*kind*s,detail(24,14)))
                    ducts.grid(rows,wrap=True,caps=True)
                    ring(label('Head  |  valve seat insert'),sleeve_iron,q+h*245.61,h,radius+.16,radius+1.68,1.68,detail(32,20),.14)
        for i,x in enumerate(cylinder_offsets):
            a=B(x,0,0)
            bit(ignition,a,u,[(220,7.41),(256.9,7.41),(257.58,10.5),(308.8,10.5),
                 (310.,12.8),(352.75,12.8),(355.1,18.28),(399.,18.28)],detail(32,18))
            ring(label('Plug  |  seat washer'),copper,a+u*257.9,u,6.12,9.9,1.07,26,.18)
            dot(label('Plug  |  tapped shell'),crank_material,a+u*251.3,u,6.82,13.39,24,bevel=.89)
            dot(label('Plug  |  wrench flats'),alloy,a+u*262.5,u,9.37,8.12,6,bevel=.5)
            dot(label('Plug  |  insulation'),plug_ceramic,a+u*275.6,u,5.98,18.3,20,bevel=.95)
            dot(label('Plug  |  ignition stalk'),hoserubber,a+u*318,u,8.8,74.8,24,bevel=1.9)
            dot(label('Plug  |  alumina nose'),plug_ceramic,a+u*243.87,u,3.93,3.7,22,bevel=.7)
            dot(label('Plug  |  electrode'),valve_material,a+u*241.9,u,1.08,2.46,18)
            pipe(label('Plug  |  ground electrode'),crank_material,[a+X*5.65+u*246,a+X*5.65+u*241,a+X*4.61+u*239.37,a+u*239.03],.91,8,steps=4)
            if HD:
                pitch=[a+u*(245.51+11.33*f)+6.85*(X*cos(tau*9*f)+v*sin(tau*9*f)) for f in lin(159)]
                pipe(label('Plug  |  thread'),bolt,pitch,.43,5)
                for n in range(4):
                    torus(label('Plug  |  flashover rib'),plug_ceramic,a+u*(269.95+n*2.89),u,6.,.92,20,6)
        hollow=[obj for obj in do if (obj.name.startswith(('M840TR  |  cam tunnel','Cover  |  rib')) and suffix_bank in obj.name)]
        applycut(wells,head,cover_seal,cover)
        applycut(tunnels,head,cover_seal,cover,*hollow)
        applycut(ducts,head,casting_id('Exhaust flange'))
        applycut(ignition,head,cover_seal,cover,casting_id('Ignition channel'))
        # The ribbed wall and the ends of the deck are visible on the
        # separated short block as well as the dressed engine.
        for t in (-1,1):
            edge=front if t<0 else 237.
            normal=X*t
            for y in (-1,1):
                pos=B(edge+(3.2 if t<0 else 0),y*69,173)
                ring(label('Casting  |  branch boss'),bodycast,pos,normal,13.9,19.1,11.8,36,.8)
                dot(label('Casting  |  expansion plug'),bronze,pos+normal*3.1,normal,13.89,2.1,32,bevel=1.)
                ring(label('Casting  |  core plug lip'),alloy,pos+normal*4.52,normal,11.8,13.66,.95,34,.26)
                for a,b in [((y*6,229),(y*55,182)),((y*55,159),(y*28,135)),((y*75,190),(y*83,227))]:
                    beam(label('Casting  |  deck buttress'),bodycast,B(edge,*a),B(edge,*b),8.,6.,1.52,X)
                for j in (13,84):
                    q=B(edge,y*j,213.)
                    ring(label('Casting  |  tapped boss'),casting,q,normal,3.41,8.8,9.1,18,.94)
                    dot(label('Casting  |  tap'),nero,q+normal*.61,normal,3.3,1.2,16)
        for x in (-209,-110,0,110,218):
            for y in (-1,1):
                # A web along each head-stud line feeds into the skirt.
                a=B(x,y*98,134);b=B(x,y*104,215)
                beam(label('Casting  |  load web'),bodycast,a,b,9.44,12.85,1.51,X)
                cap=B(x,y*103.4,211)
                dot(label('Casting  |  oil riser'),casting,cap,u,9.37,37.6,20,bevel=1.47)
                for sign in (-1,1):
                    if x+sign*50<front or x+sign*50>rear:continue
                    beam(label('Casting  |  diagonal rib'),magnesium,B(x,y*100,158),B(x+sign*44,y*87,220),7.1,9.5,1.62,X)
        # Embossed coolant bypass lands in the end faces of both banks.
        for t in (-1,1):
            face=B(front if t<0 else rear,0,275.8)
            for off in (-53,53):
                q=face+v*off
                ring(label('Head  |  core plug land'),casting,q,X,12.,16.9,5.7,32,.81)
                dot(label('Head  |  core plug'),bronze,q+X*t*1.,X,11.97,2.05,28,bevel=.52)
                torus(label('Head  |  pressed lip'),race_material,q+X*t*1.97,X,10.46,.77,26,5)
    # Machined transmission flange, dowels and rising ribs. The front
    # axial lip stops just behind the plane of the chain rollers.
    q=c+X*251.8
    ring('Casting  |  rear carrier',casting,q,X,70.1,96.5,14.8,82,1.3)
    ring('Casting  |  spigot',darkmetal,q+X*6.31,X,62.21,73.11,3.2,78,.6)
    ring('Casting  |  flywheel recess',bolt,q+X*7.22,X,77.,79.95,1.2,88,.42)
    for a in ang(10,pi/10,tau+pi/10):
        direction=Y*sin(a)+Z*cos(a)
        p=q+direction*88.7
        ring('Casting  |  carrier dowel',deck_aluminium,p+X*7.41,X,4.,6.16,1.52,20,.34)
        dot('Casting  |  carrier tap',gasket,p+X*7.1,X,4.56,1.1,14)
    for side in (-1,1):
        for fr in (-1,1):
            # One pressed and one threaded plug on each end.
            x=-232 if fr<0 else 244.88
            face=lambda y,z:c+V((x,y*side,z))
            forward=X*fr
            sweep=[(131,-81),(132,34),(96,108),(76,106)]
            for a,b in zip(sweep,sweep[1:]):
                beam('Casting  |  bearing web',casting,face(*a),face(*b),7.3,7.2,1.4,X)
            for y,z in ((110,-70),(138,12),(69,93)):
                loc=face(y,z)
                ring('Casting  |  boss',bodycast,loc,forward,4.43,11.9,8.1,28,.73)
                dot('Casting  |  deep tap',darkmetal,loc+forward*1.51,forward,4.73,1.1,16)
            if fr<0:
                for z in (-1,1):
                    beam('Casting  |  chain tension web',magnesium,face(29,26*z),
                         face(125,82*z),6.8,7.1,1.4,X)
            loc=face(116,9)
            ring('Casting  |  coolant gallery',bodycast,loc,forward,14.93,20.3,9.6,28,.93)
            dot('Casting  |  coolant plug',alloy,loc+forward*2.3,forward,15.1,2.,26,bevel=.7)
            torus('Casting  |  peened lip',darkmetal,loc+forward*3.23,forward,13.1,.86,26,6)
        for x in (-220,-110,0,110,220):
            a=c+V((x,153*side,-91.8));b=c+V((x,154*side,45.8))
            beam('Casting  |  skirt buttress',casting,a,b,13,15,2.63,X)
            ring('Casting  |  side bolt boss',bodycast,b-Y*2*side,Y,5.32,13.4,24,22,1.2)
            dot('Casting  |  skirt bolt',bolt,b+Y*side*12,Y,8.2,8.8,6,bevel=.6)
            for h in (-107.4,-133.45):
                a=c+V((x,143.4*side,h))
                dot('Casting  |  girdle stud',crank_material,a+Y*side*2.45,Y,6.24,7,6,bevel=.48)
                ring('Casting  |  girdle washer',bolt,a+Y*side,Y,5.7,8.88,2.72,24,.38)
        for x in (-165,-55,55,165):
            for t in (-1,1):
                beam('Casting  |  tributary rib',bodycast,c+V((x,156.7*side,38)),c+V((x+t*55,151*side,-83.8)),7.5,11,1.26,X)
            loc=c+V((x,155.7*side,-1))
            ring('Casting  |  water jacket plug',casting,loc,Y,14.7,18.3,13.8,28,1.)
            dot('Casting  |  plug face',bronze,loc+Y*side*4.05,Y,15.,1.6,28)
        for y in (128.7,142.7):
            beam('Casting  |  machined rail',deck_aluminium,c+V((-254,y*side,-143.3)),c+V((261,y*side,-143.3)),3.1,3.66,.46,Y)
    # Evaluate only after all tools are defined. The cutters are then removed,
    # leaving clean, independently editable machined pieces in the user file.
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    results=[]
    for ob in sorted(edits,key=lambda q:q.name):
        new=bpy.data.meshes.new_from_object(ob.evaluated_get(graph),depsgraph=graph)
        if not new.polygons:raise RuntimeError('Boring error '+ob.name)
        bm=bmesh.new();bm.from_mesh(new)
        bad=sum(1 for e in bm.edges if not e.is_manifold)
        if bad:log('Edge warning',ob.name,bad)
        bm.free()
        # Split the new land / bore edges. Interpolated normals inherited
        # from the uncut blank cause broad star-shaped lighting artefacts.
        for key in ('custom_normal','sharp_edge'):
            if key in new.attributes:new.attributes.remove(new.attributes[key])
        new.polygons.foreach_set('use_smooth',np.ones(len(new.polygons),dtype=bool))
        new.set_sharp_from_angle(angle=.67)
        for f in new.polygons:
            x,y,z=f.normal
            if abs(x)>.99998 or max(abs(y),abs(z))>.99998 or abs(y)+abs(z)>1.41420:
                f.use_smooth=False
        new.update()
        results.append((ob,new))
    for ob,new in results:
        old=ob.data;key=old.name
        ob.modifiers.clear()
        ob.data=new
        if not old.users:bpy.data.meshes.remove(old)
        new.name=key
    for ob in cutters:
        geo=ob.data
        bpy.data.objects.remove(ob,do_unlink=True)
        if not geo.users:bpy.data.meshes.remove(geo)
    log('Machined V8',len(results),'components,',len(cutters),'machining passes')
machine_block()

