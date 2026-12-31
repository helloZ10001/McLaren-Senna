"""Motion paths in engineering coordinates, millimetres. Front of car at X = 0."""
def around(q):
    # Rounded, constant-rate pan between two different approach speeds.
    a,b,c,d=-7.84,-209.,-10.5*294/96,-108.84*.21*294/150
    l,r=.215,.207
    def integral(u,w):
        if u<=0.:return 0.
        if u>w:return u-w*.5
        s=u/w
        return w*s*s*s*(1.-.5*s)
    v=(b-a-.5*(l*c+r*d))/(1.-.5*(l+r))
    deg=a+c*q+(v-c)*integral(q,l)+(d-v)*integral(q+r-1.,r)
    # The camera changes both altitude and focal distance in the unbroken arc.
    approach=step(q,0.,.326)
    rear=step(q,.485,.796)
    arc=step(q,.067,.483)*(1.-step(q,.488,.859))
    rearward=step(q,.58,.87)
    px=2190+182*approach+198*rear
    target=(1800+550*approach+220*rear,0,579+86*arc-23*rear)
    radius=6869+2000*approach+(-1250)*rear+911*step(q,.852,1.)-564*arc
    height=901.-231*step(q,0,.167)+3523.*arc+309*rearward+231*step(q,.883,1.)
    mm=58-2.3*approach+1.3*rearward
    easein=step(q,.01,.137)
    trail=step(q,.413,.588)*(1-step(q,.717,.829))
    lateral=215*easein*(1-step(q,.267,.407))-224*trail+237*step(q,.793,.906)*(1.-step(q,.906,1.))
    dip=144*step(q,.06,.245)*(1.-step(q,.264,.438))+220*step(q,.415,.587)*(1.-step(q,.618,.819))
    radius+=238*arc+345*trail
    target=(target[0]+lateral*sin(radians(deg)), -lateral*cos(radians(deg)),target[2]-dip)
    return orbit((px,0),radius,deg,height),target,mm,deg
@shot('Orbit',294,'00',studio_quality)
def full_orbit(t):
    q=t*293./294.
    pos,target,mm,deg=around(q)
    # These values match the two shots in Source/movie.py on either side.
    pose(Steer=.45*(1.-step(q,.07,.28)),Airbrake=step(q,.691,.95),
         Aero=step(q,.62,.90),Race=step(q,.55,.80))
    lens(pos,target,mm,near=.015)
    marker('nose',(394,762,401))
    marker('roof',(2410,0,1228))
    marker('wing',(4268,850,1140))
    marker('inlet',(2958,861,496))
rim_carriers={}
def prepare_rim():
    # Four original left front wheel control objects. Keep original pivot,
    # roll, child hierarchy and the studio, removing only the spread drivers.
    keys=('Caliper','CCM-R','Alloy','Tyre')
    for p in keys:
        ob=D.objects['Assembly · '+p+'.F.L']
        assert ob.get('Assembly')==p+'.F.L'
        ob.driver_remove('delta_location')
        rim_carriers[p]=ob
    visible=0
    for ob in scene.objects:
        if ob.type not in ('MESH','FONT','CURVE') or not ob.parent:continue
        if ob.parent in rim_carriers.values():
            visible+=1
        else:ob.hide_render=True
    assert visible==176,visible
    atmosphere(.5,.27,.69,.42)
    scene.view_settings.exposure=-1.46
def release(t,first,last):
    return step(t,first,last)*(1.-step(t,.736+(.61-last)*.432,.736+(.61-first)*.432))
def axle(t):
    # Radial clearance for the monobloc caliper precedes axial disc travel.
    tyre=release(t,.026,.416)
    rim=release(t,.092,.404)
    cal=release(t,.289,.455)
    disc=release(t,.43,.614)
    return {'Tyre':(0,-1820*tyre,0),'Alloy':(0,-1150*rim,0),
           'Caliper':(239*cal,0,0),'CCM-R':(0,-536*disc,0)}
def wheel_camera(t):
    m=release(t,.008,.434)
    centre=(1214+5*m,-827-1005*m,306-92*m)
    a=106+44*step(t,0.,.51)-26*step(t,.526,1.)
    h=548+603*m+205*sin(pi*t)
    radius=2605+2010*m
    pos=orbit(centre,radius,a,h)
    return pos,centre,65.+4*m,a
@shot('Rim',180,'00',prepare_rim)
def layers(t):
    shift=axle(t)
    pose(Steer=0,Roll=78+191*step(t,0.,.34)+122*step(t,.526,.85))
    for name,v in shift.items():
        c=rim_carriers[name]
        c.delta_location=Vector(v)*.001
        c.update_tag()
    pos,target,mm,a=wheel_camera(t)
    lens(pos,target,mm,near=.01)
    light('Satin', (3048,-2822,1704),(1230,-2091,371),115,.36,2.,(.71,.84,1),-38)
    light('Copper strip',(-51,-2038,1767),(1214,-2010,424),87,2.4,.23,(1,.69,.458),11)
    # Upper points are measured on the original surface of each part.
    marker('tyre',(1214,-865+shift['Tyre'][1],642))
    marker('alloy',(1214,-946+shift['Alloy'][1],552))
    marker('disk',(1250,-888+shift['CCM-R'][1],498))
    marker('brake',(1376+shift['Caliper'][0],-903,393))
def ending_stage():
    atmosphere(.232,.109,.475,1.023)
    flag_floor()
    scene.view_settings.exposure=-1.61
    cov=next(m for m in D.materials if m.name.startswith('ST  |  Cove'))
    p=next(n for n in cov.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(.012,.018,.027,1.)
    p.inputs['Metallic'].default_value=.257
    p.inputs['Roughness'].default_value=.201
    p.inputs['Coat Weight'].default_value=.187
    p.inputs['Coat Roughness'].default_value=.089
    for n in cov.node_tree.nodes:
        if n.type=='BUMP':n.inputs['Strength'].default_value=.033
    scene.cycles.sample_clamp_indirect=5.
def hero_camera(t):
    u=1.-(1.-t)**2.38
    a=11.7+31.8*u
    ctr= (2043.+134*u,0)
    pos=orbit(ctr,7680+543*u,a,411+698*u)
    at=(1904+252*u,0,674+104*u)
    return pos,at,55.+3.1*u
@shot('Hero',180,'00',ending_stage)
def closing(t):
    pos,at,mm=hero_camera(t)
    u=1.-(1.-t)**2.38
    lens(pos,at,mm,10.,focus=(1234,-370,496),near=.012)
    sweep=step(t,.012,.847)
    open_up=step(t,.036,.49)
    pose(Race=1.,Aero=1.,Airbrake=0.,Lights=1.,Steer=-.19)
    light('Cool shoulder',(3562,2716,2960),(2204,0,966),402,6.4,.34,(.60,.802,1.),-9.2).visible_glossy=False
    light('Kicker',(6383,-1729,1770),(2350,-370,642),157.+191*open_up,3.38,.432,(1.,.487,.201),22).visible_glossy=False
    light('Edge of bonnet',(-2454,-2514+1540*u,2192),(446,-587,333),
            48+113*open_up,3.04,.67,(1.,.801,.664),-32)
    light('Roof sweep',(4507-2940*sweep,-1050-1380*sweep,4060),(1819,-336,409),
            37+129*open_up,5.4,.521,(.885,.914,1.),92.-23*sweep)
    light('Key stripe',(463-388*u,-4489,2476),(2307,-746,505),76+220*open_up,
            5.12,1.29,(.923,.978,1.),-11)
    light('Cool seam',(-2589,2862,1150),(327,743,385),155,2.85,.336,(.643,.799,1.),36)
    light('Back pool',(4593,2576,2742),(3329,4047,12),133,2.94,2.5,(.424,.615,1.),4).visible_glossy=False
    light('Foil accent',(5109,2106,2962),(3422,-571,940),228,4.36,.26,(.672,.824,1.),-8)
    marker('car',(2335,0,602))
def flag_floor():
    for m in D.materials:
        if not m.name.startswith('ST  |  ') or m.name[7:9] not in {'01','02','03','04','05','07','08','09','10','11','18'}:continue
        tree=m.node_tree
        out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
        surf=out.inputs[0]
        origin=surf.links[0].from_socket
        def add(t,x,y):
            node=tree.nodes.new('ShaderNode'+t);node.location=(x,y);return node
        # Strip reflections stay on the bodywork, feathering out at the floor.
        p=add('NewGeometry',-1662,-320)
        r=add('LightPath',-1662,-720)
        length=add('VectorMath',-1389,-481);length.operation='SCALE'
        tree.links.new(p.outputs['Incoming'],length.inputs[0]);tree.links.new(r.outputs['Ray Length'],length.inputs['Scale'])
        v=add('VectorMath',-1110,-320);v.operation='ADD'
        tree.links.new(p.outputs['Position'],v.inputs[0]);tree.links.new(length.outputs[0],v.inputs[1])
        xyz=add('SeparateXYZ',-859,-320);tree.links.new(v.outputs[0],xyz.inputs[0])
        g=add('MapRange',-628,-320);g.interpolation_type='SMOOTHSTEP'
        for plug,num in zip(g.inputs[1:5],(.002,.123,.032,1.)):plug.default_value=num
        tree.links.new(xyz.outputs[2],g.inputs[0])
        clear=add('BsdfTransparent',-185,-48);mix=add('MixShader',237,142)
        tree.links.new(g.outputs[0],mix.inputs[0]);tree.links.new(clear.outputs[0],mix.inputs[1]);tree.links.new(origin,mix.inputs[2])
        out.location=(499,116);tree.links.new(mix.outputs[0],surf)
