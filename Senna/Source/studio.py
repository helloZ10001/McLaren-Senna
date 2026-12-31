"""Photographic setup. All cameras are real, all views rendered directly from these meshes."""
scene.render.engine='CYCLES'
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.color_depth='8'
scene.render.film_transparent=False
scene.render.resolution_percentage=100
scene.render.resolution_x=3840;scene.render.resolution_y=2160
scene.render.use_persistent_data=True
scene.cycles.max_bounces=9
scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=5
scene.cycles.transparent_max_bounces=14
scene.cycles.sample_clamp_indirect=6
scene.cycles.samples=96
scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.012
scene.cycles.use_denoising=True
scene.cycles.preview_samples=24
scene.cycles.device='CPU' if args.cpu else 'GPU'
scene.cycles.tile_size=4608
scene.cycles.denoising_use_gpu=not args.cpu
if not args.cpu:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for backend in ['OPTIX','CUDA','HIP','METAL','ONEAPI']:
        try:
            prefs.compute_device_type=backend;prefs.refresh_devices()
            if any(d.type==backend for d in prefs.devices):
                for dev in prefs.devices: dev.use=(dev.type==backend)
                log('Cycles',backend);break
        except Exception:pass
    else:scene.cycles.device='CPU'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Punchy'
scene.view_settings.exposure=-1.65
studio=coll('90  |  Atelier · lighting')
cams=coll('91  |  Camera gallery')
cameras={}
def camera(name,loc,target,lens,ratio=16/9,ortho=False,up=False):
    data=bpy.data.cameras.new(name)
    ob=bpy.data.objects.new(name,data)
    cams.objects.link(ob)
    ob.location=world(loc)
    delta=world(target)-ob.location
    ob.rotation_euler=delta.to_track_quat('-Z','Y').to_euler() if not up else Euler((0,0,0))
    data.clip_start=.012;data.clip_end=200.
    data.dof.focus_distance=delta.length
    if ortho:data.type='ORTHO';data.ortho_scale=lens
    else:data.lens=lens
    ob['Ratio']=float(ratio);cameras[name]=ob
    return ob
camera('Hero',(-4050,-5730,2180),(2190,0,554),57)
camera('Beauty',(-4300,-5170,1570),(2120,0,541),54,1.96)
camera('Flyby',(-2950,-6140,1320),(2170,0,534),52,2)
camera('Opposite',(-4050,5730,2180),(2190,0,554),57)
camera('Elevated',(-3450,4700,3550),(2170,0,495),47.8)
camera('Rear',(8700,-5610,2150),(2570,0,570),56)
camera('Side',(2371.5,-6600,610),(2371.5,0,610),5.56,2.52,True)
camera('Right',(2371.5,6600,610),(2371.5,0,610),5.56,2.52,True)
camera('Front',(-4200,0,610),(1600,0,610),2.65,1.78,True)
camera('Tail',(8600,0,610),(2800,0,610),2.65,1.78,True)
camera('Plan',(2371.5,0,9100),(2371.5,0,0),5.56,2.08,True,True)
camera('RearStudy',(9927,-5819,626),(2372,313.5,779.6),78.87,1.5)
camera('Speed',(9927,-5819,683),(2372,313.5,608),66,2.14)
for key in ('RearStudy','Speed'):cameras[key].data.clip_start=3.8
camera('TrackRear',(9500,3100,1450),(2585,0,567),56,1.91)
camera('Wheel',(410,-2600,655),(1214,-832,330),72,1.14)
camera('RearWheel',(4755,-2715,806),(3855,-849,368),70,1.24)
camera('Lock',(1080,-1474,392),(1214,-945,319),81,1.51)
camera('FrontBrake',(590,-1882,623),(1215,-882,322),58,1.31)
camera('Monobloc',(1874,-1289,721),(1362,-864,311),73,1.28)
camera('Backplate',(1575,225,600),(1215,-875,339),59,1.40)
camera('Disc',(1214,-2390,319),(1214,-827,319),70,1)
camera('Flank',(2947,-3660,1135),(2370,-651,499),57,1.92)
camera('Door',(2748,-2680,868),(2362,-769,451),46,1.68)
camera('Race',(-3470,-6450,1262),(2206,0,553),55.5,1.96)
camera('Lowered',(2371.5,-6600,610),(2371.5,0,610),5.56,2.52,True)
camera('Brake',(6440,-4120,1607),(4033,-252,997),69,1.87)
camera('AirInlet',(-1140,-1557,509),(448,-728,292),52,1.58)
camera('FullLock',(-721,-3270,620),(1290,-770,365),65,1.85)
camera('Launch',(-5120,-3540,1560),(2020,0,692),51,1.85)
camera('Service',(2000,-5200,2660),(2310,0,610),34,1.95)
camera('Signature',(4430,-1925,1230),(4260,-861,1060),65,1.89)
camera('Fuel',(3575,-1690,1350),(3006,-550,940),70,1.38)
camera('Coolant',(3575,1690,1350),(3006,550,940),70,1.38)
camera('Oil',(3371,-865,1551),(3815,0,918),70,1.44)
camera('FrontService',(1629,-1490,1630),(636,0,677),58,1.55)
camera('Badge',(-345,-38,800),(214,0,462),91,1.8)
camera('Tips',(5249,-436,1025),(4385,-25,728),72,1.5)
camera('Deck',(5718,-1357,2902),(3745,0,789),51,1.53)
camera('Haunch',(5699,-3261,1375),(3734,-685,596),50,1.78)
camera('Fender',(-695,-2470,1135),(750,-671,473),58,1.77)
camera('Lamp',(-875,-1175,630),(405,-710,382),61,1.57)
camera('Nose',(-2910,-2420,1540),(648,0,416),47,1.48)
camera('Cab',(2360,-4100,1530),(2290,0,802),48,1.68)
camera('Aft',(7200,-2740,1540),(4100,0,645),50,1.4)
camera('Roof',(-1830,-1520,5380),(1965,0,662),41,.95)
camera('Wing',(5160,-2190,1390),(4400,-210,970),52,1.7)
camera('Profile',(200,-8050,1130),(2290,0,600),54,2.1)
camera('Ground',(-3510,-4200,660),(2000,0,550),47,2.)
camera('Open',(-3840,-5790,2340),(2180,0,785),55)
camera('Seat',(1840,49,843),(2450,-25,652),15.3,1.72)
camera('Pilot',(2460,-354,918),(1825,-356,626),25,1.52)
camera('Cabin',(2386,497,857),(1920,-175,638),23,1.67)
camera('Tablet',(2435,-146,810),(1841,-8,611),56,.86)
camera('Track',(2436,-356,900),(1780,-356,703),36,1.96)
camera('Dash',(2330,-354,838),(1776,-356,705),42,1.46)
camera('Shifter',(2390,-415,851),(2109,-30,348),47,1.35)
camera('Console',(2450,94,636),(2250,0,1055),44,1.18)
camera('Cockpit',(2590,-49,940),(1750,-113,618),21,1.68)
camera('Crank',(4305,-1195,1208),(3241,0,489),59,1.62)
camera('Block',(3911,-1054,1420),(3240,-1,391),53.2,1.38)
camera('Bores',(3277,-1010,1434),(3228,-145,499),70.,1.92)
camera('Liner',(3244,-625,855),(3168,-156,481),71.,1.55)
camera('Caps',(4271,-424,729),(3240,0,363),41.4,1.36)
camera('Head',(3545,-754,1281),(3242,-191,555),45.,1.66)
camera('Valves',(3166,303,58),(3228,-187,535),41,2.)
camera('Plug',(3232,85,245),(3156,-180,518),60.,1.55)
camera('Chains',(2010,-340,861),(3180,29,476),52.,1.45)
camera('ChainMacro',(2450,-469,802),(3004,-203,564),73,1.53)
camera('Timing',(3260,-1460,672),(3241,0,464),53,1.55)
camera('Journal',(4420,-420,711),(3241,0,469),48,1.3)
camera('Rod',(3840,-772,633),(3340,-80,454),82,1.37)
camera('Engine',(4990,-1850,1517),(3565,-18,527),41.85,1.5)
camera('EngineFront',(1933,1714,1470),(3401,-30,510),43,1.55)
camera('Plenum',(4178,-320,1810),(3270,0,735),39,1.35)
camera('V8',(4040,-260,1940),(3287,0,818),48,1.425)
camera('Rolling',(-2150,-5390,3740),(2200,0,523),45,1.86)
camera('Exploded',(-4100,-13100,7410),(2330,0,1320),53,1.95)
camera('ExplodedRear',(9170,-12570,7030),(2390,0,1340),52,1.95)
# Both long lenses are behind the cove. Put the near clip plane inside it.
for key in ('Exploded','ExplodedRear'):cameras[key].data.clip_start=8.
camera('AssemblyPlan',(2371.5,0,15000),(2371.5,0,0),9.7,1.65,True,True)
camera('Chassis',(8130,-5020,3070),(2470,-12,520),53,1.94)
camera('Under',(2371.5,0,-8710),(2371.5,0,250),5.5,2.2,True)
cameras['Under'].rotation_euler=Euler((pi,0,0))
camera('Cell',(4,-2520,2310),(1894,0,563),43.8,1.43)
camera('Inserts',(-823,-803,1007),(1108,-38,398),45,1.62)
camera('FireWall',(1190,185,1168),(2801,0,644),30.5,1.57)
camera('CellRear',(4360,-2310,1690),(2021,0,568),37.3,1.54)
camera('RCC',(2774,-1410,861),(1214,-579,374),58,1.49)
camera('Damper',(352,571,824),(1206,-582,382),46,1.42)
camera('Fork',(2154,123,826),(1210,-608,315),39,1.46)
camera('Running',(5430,-2630,1165),(3850,-131,405),61,1.67)
camera('Power',(6080,-1860,3050),(3600,0,655),54,1.48)
scene.camera=cameras['Hero']
def softbox(name,pos,tgt,power,w,h,col=(1,1,1),roll=0):
    l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='RECTANGLE';l.size=w;l.size_y=h;l.color=col
    o=bpy.data.objects.new(name,l);studio.objects.link(o);o.location=world(pos)
    o.rotation_euler=((world(tgt)-o.location).to_track_quat('-Z','Y')@Q(Z,rad(roll))).to_euler()
    return o
def atelier():
    global PARENT,CURRENT
    PARENT=None;CURRENT=studio
    scene.world=bpy.data.worlds.new('Neutral surround')
    scene.world.use_nodes=True
    bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.255,.291,.36,1);bg.inputs[1].default_value=.63
    ground=material('ST  |  Seamless','3e444e',.085,.42)
    grain(ground,195,.09,.14)
    p=world((2371,0,0))
    if args.look!='legacy':
        run('lights')
        return
    # A long, graded cyclorama with a seamless horizon.
    row=[(0,-1),(7600,-1)]+[(7600+2800*sin(a),2799-2800*cos(a)) for a in lin(48,0,pi/2)[1:]]+[(10400,12000)]
    cyclo=[[V((2371+r*cos(a),r*sin(a),z)) for a in ang(128)] for r,z in row[1:]]
    patch('Cove  |  360',ground,cyclo,wrap=True,face=-X)
    mesh('Floor',ground,[(2371+7610*cos(a),7610*sin(a),-1.1) for a in ang(160)],[tuple(range(160))],smooth=False)
    softbox('01  |  Overhead silk',(2040,-480,5510),(2200,0,100),660,5.7,1.38,(1,.96,.9),90)
    softbox('02  |  Front key',(-2080,-2840,3870),(850,0,420),580,4.5,1.3,(1,.932,.88),-26)
    softbox('03  |  Far rim',(2470,3070,3100),(2350,0,600),1100,6.5,.6,(.77,.865,1))
    softbox('04  |  Flank strip',(2120,-4350,2100),(2350,0,480),420,5.4,.46,(.85,.924,1))
    softbox('05  |  Tail strip',(6220,1030,3370),(3890,0,710),805,4.1,1.18,(1,.937,.84),-15)
    softbox('06  |  Left edge',(-2440,2090,1650),(310,0,540),345,1.46,2.2,(.81,.91,1))
    softbox('07  |  Low bounce',(3530,-3360,580),(2000,0,310),105,2,.72,(.92,.96,1))
    rearfill=softbox('09  |  Rear fill',(7090,-144,680),(4280,0,430),288,3.4,1.19,(.92,.965,1))
    rearfill.visible_glossy=False
    softbox('08  |  Background',(5300,3250,4000),(7330,6110,220),950,4.4,4.4,(.77,.875,1))
atelier()
insides=[
    softbox('Cabin  |  upper key',(2210,114,1057),(1690,-272,563),6.65,.64,.335,(1,.95,.89),18),
    softbox('Cabin  |  second',(2220,-597,915),(1790,98,518),4.5,.52,.22,(.74,.864,1),26),
    softbox('Cabin  |  seats',(1804,123,936),(2466,118,530),7.75,.72,.28,(.87,.928,1),20),
    softbox('Cabin  |  low',(1900,-312,507),(1450,-296,290),.89,.30,.24,(.84,.912,1)),
]
for light in insides:
    light.data.energy*=6.45
    light.visible_glossy='upper' not in light.name
    light.hide_render=True
engineLights=[
    softbox('Engine  |  task light',(3324,-643,1856),(3220,0,736),51,.7,.48,(.917,.95,1)),
    softbox('Engine  |  kick',(4630,1151,810),(3552,0,570),79.5,1.4,.33,(.82,.945,1)),
    softbox('Engine  |  return',(3034,-1597,411),(3296,0,445),30,1.12,.32,(1,.94,.87))]
for light in engineLights:light.hide_render=True
undersoft=softbox('Floor  |  service',(2700,-1140,-2350),(2495,0,133),506,5.2,1.8,(.92,.952,1))
undersoft.hide_render=True
def ancestors(o):
    while o:
        yield o.name
        o=o.parent
def render(view,dest=None,res=None,spp=None):
    log('View',view)
    if view=='Open':
        before_open=(car['Door.L'],car['Door.R'])
        car['Door.L']=1.;car['Door.R']=1.;car.update_tag()
    if view in ('Race','Lowered'):
        saved_race=[car[k] for k in ('Race','Display','Aero','Airbrake')]
        car['Race']=1.;car['Display']=1.;car['Aero']=.72;car['Airbrake']=.41;car.update_tag()
    spread=view in ('Exploded','ExplodedRear','AssemblyPlan')
    if spread:show_spread(1.)
    demo=view in ('Brake','AirInlet','FullLock','Launch')
    if demo:
        demoPose={k:float(car[k]) for k in ['Steer','Airbrake','Aero','Door.L','Door.R']}
        car['Airbrake']=1.;car['Steer']=1.;car['Aero']=1.
        if view=='Launch':
            car['Door.L']=1.;car['Door.R']=1.
        car.update_tag()
    for light in insides:light.hide_render=view not in ('Cockpit','Cabin','Seat','Tablet','Pilot','Dash','Shifter','Console','Track')
    servicing=view in ('Service','Fuel','Coolant','FrontService','Oil')
    if servicing:
        for k in ['FrontService','OilService','Fuel','Coolant']:car[k]=1.
        car.update_tag()
    if view=='Track':
        car['Display']=1.;car.update_tag()
    hidden=[]
    inside_v8=view in ('Crank','Timing','Rod','Journal','Chains','ChainMacro')
    short_study=view in ('Block','Bores','Liner','Caps')
    head_study=view in ('Head','Valves','Plug')
    if short_study or head_study:
        subset=short_block if short_study else cylinder_head
        for o in car_meshes:
            if subset(o):continue
            if not o.hide_render:
                hidden.append(o);o.hide_render=True
    if view in ('Cell','Inserts','FireWall','CellRear'):
        for o in car_meshes:
            if is_carbon_cell(o):continue
            if not o.hide_render:
                hidden.append(o);o.hide_render=True
    if view in ('RCC','Damper','Fork'):
        for o in car_meshes:
            if corner_assembly(o):continue
            if not o.hide_render:
                hidden.append(o);o.hide_render=True
    if view in ('FrontBrake','Backplate','Monobloc'):
        for o in car_meshes:
            if CARPARTS[o.name][1] in ('CCM-R.F.L','Caliper.F.L'):continue
            if not o.hide_render:
                hidden.append(o);o.hide_render=True
    if inside_v8 or view in ('Engine','EngineFront','Plenum','Chassis','Rolling','Running'):
        for o in bpy.data.objects:
            if o.type not in ('MESH','FONT') or not o.parent:continue
            if inside_v8 and 'V8 internals' in ancestors(o):continue
            if not inside_v8 and 'M840TR' in ancestors(o):continue
            if view in ('Chassis','Rolling','Running') and o.name.startswith(('Cage  |','Radiator  |','MonoCage','Engine cover  |  header','Cabin  |  parcel','Inconel ')):continue
            if view in ('Chassis','Rolling','Running') and any(p.startswith(('Spin','Upright','Suspension','Frame')) for p in ancestors(o)):continue
            if not o.hide_render:
                hidden.append(o);o.hide_render=True
    for l in engineLights:l.hide_render=not (inside_v8 or short_study or head_study) and view not in ('Plenum','V8','Engine','EngineFront','Chassis','Rolling')
    if view=='Under':
        for o in studio.objects:
            if o.type=='MESH':hidden.append(o);o.hide_render=True
    if view in ('RCC','Damper','Fork','FrontBrake','Backplate','Monobloc'):
        engineLights[-1].hide_render=False
    undersoft.hide_render=view!='Under'
    if view in ('V8','Plenum'):
        for o in studio.objects:
            if o.name.startswith(('01  |','02  |','05  |')):o.visible_glossy=False
    camera=cameras[view];scene.camera=camera
    scene.render.resolution_x=res or args.res
    scene.render.resolution_y=round(scene.render.resolution_x/camera['Ratio'])
    scene.cycles.samples=spp or args.spp
    scene.cycles.adaptive_threshold=.04 if scene.cycles.samples<=16 else .012
    scene.render.filepath=str(dest or OUT/(view+'.png'))
    # Re-evaluate driven transforms before reusing a persistent Cycles session.
    bpy.context.view_layer.update()
    scene.frame_set(scene.frame_current)
    if spread:
        for name,(_,offset) in MOUNTS.items():
            if (bpy.data.objects[name].delta_location-offset).length>1e-5:
                raise RuntimeError('Assembly position missing for '+name)
    if view=='Open' and abs(ROOTS['Dihedral.L'].rotation_axis_angle[0])<.85:
        raise RuntimeError('Door driver did not update')
    bpy.ops.render.render(write_still=True)
    if view=='Open':
        car['Door.L'],car['Door.R']=before_open;car.update_tag()
    if view in ('Race','Lowered'):
        for k,v in zip(('Race','Display','Aero','Airbrake'),saved_race):car[k]=v
        car.update_tag()
    if spread:show_spread(0.)
    if demo:
        for k,v in demoPose.items():car[k]=v
        car.update_tag()
    if servicing:
        for k in ['FrontService','OilService','Fuel','Coolant']:car[k]=0.
        car.update_tag()
    for o in hidden:o.hide_render=False
    if view in ('V8','Plenum'):
        for o in studio.objects:
            if o.name.startswith(('01  |','02  |','05  |')):o.visible_glossy=args.look=='legacy'
    if view=='Track':
        car['Display']=0.;car.update_tag()

