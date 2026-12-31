"""Prepare the editable .blend with linked inspection scenes and an optional native demonstration.
No startup code, trusted-source prompt, registration or handler is necessary.
"""

def driver_value(data,path,index,formula,controls):
    fc=data.driver_add(path,index) if index!=None else data.driver_add(path)
    driver=fc.driver
    for symbol,key in controls:
        var=driver.variables.new();var.type='SINGLE_PROP';var.name=symbol
        var.targets[0].id=car
        var.targets[0].data_path='["'+key+'"]'
    driver.expression=formula

def gallery_camera():
    # The gallery camera follows two poses without disturbing the fixed shot cameras.
    name='00   |   Gallery · auto frame'
    hero=cameras['Hero']
    g=hero.copy();g.data=hero.data.copy();g.name=name;g.data.name=name
    cams.objects.link(g)
    doors=[('a','Door.L'),('b','Door.R'),('e','Explode')]
    for i,(x,spread,door) in enumerate(zip(hero.location,(-.76,-8.60,6.22),(-.333,-.306,.336))):
        driver_value(g,'location',i,f'{x:.7f}+({spread})*e+({door})*max(a,b)',doors)
    driver_value(g.data,'clip_start',None,'.012+9.05*e',[('e','Explode')])
    target=bpy.data.objects.new('Gallery · focus',None)
    target.empty_display_size=.03;target.hide_select=True;cams.objects.link(target)
    target.location=world((2190,0,554))
    driver_value(target,'location',0,'-.1815+.1*e',[('e','Explode')])
    driver_value(target,'location',2,'.554+.66*e+.249*max(a,b)',doors)
    look=g.constraints.new('TRACK_TO')
    look.target=target;look.track_axis='TRACK_NEGATIVE_Z';look.up_axis='UP_Y'
    return g

def add_showcase():
    # The animated channel source is separate from the manual sliders.
    # A single Boolean selects one source without modifying the user's pose.
    global demo_track,mixer
    car['Demo']=False
    car.id_properties_ui('Demo').update(default=False,description='开启动画，空格播放。关闭后立即恢复手动姿态。')
    with section(name='01  |  Controls · select SENNA',sub='P15  |  Playback'):
        demo_track=empty('Playback · motion',CENTER,None,size=8)
        mixer=empty('Playback · blend',CENTER,None,size=8)
    for ob in [demo_track,mixer]:
        ob.hide_select=True
    curve_set={
        'Door.L':[(1,0),(12,0),(58,1),(100,1),(134,0),(360,0)],
        'Door.R':[(1,0),(19,0),(65,1),(95,1),(128,0),(360,0)],
        'Airbrake':[(1,0),(32,0),(62,1),(103,1),(131,0),(360,0)],
        'Aero':[(1,0),(32,0),(62,1),(103,1),(131,0),(360,0)],
        'Steer':[(1,0),(47,.77),(94,-.64),(134,0),(360,0)],
        'Display':[(1,0),(64,0),(99,1),(142,1),(179,0),(360,0)],
        'Explode':[(1,0),(207,0),(271,1),(301,1),(353,0),(360,0)],
        'Race':[(1,0),(37,0),(66,1),(115,1),(136,0),(360,0)],
        'Crank':[(1,0),(360,1440)]}
    for item in ('FrontService','Coolant','Fuel','OilService'):
        curve_set[item]=[(1,0),(134,0),(159,1),(178,1),(202,0),(360,0)]
    originals={key:car[key] for key in curve_set}
    for key,vals in curve_set.items():
        for f,x in vals:
            demo_track[key]=float(x)
            demo_track.keyframe_insert(data_path='["'+key+'"]',frame=f,group='SENNA')
    ad=demo_track.animation_data
    action=ad.action;action.name='P15   |   Gallery · 15 seconds'
    slot=ad.action_slot
    for layer in action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(slot)
            if not bag:continue
            for fc in bag.fcurves:
                for p in fc.keyframe_points:
                    if 'Crank' in fc.data_path:p.interpolation='LINEAR'
                    else:p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
    for key,x in originals.items():
        mixer[key]=x
    for datablock in (*bpy.data.objects,*bpy.data.cameras):
        if not datablock.animation_data:continue
        for fc in datablock.animation_data.drivers:
            for var in fc.driver.variables:
                for t in var.targets:
                    if t.id==car and t.data_path[2:-2] in curve_set:t.id=mixer
    for key in curve_set:
        path='["'+key+'"]'
        dr=mixer.driver_add(path).driver
        for name,source,attr in [('v',car,path),('d',car,'["Demo"]'),('a',demo_track,path)]:
            var=dr.variables.new();var.name=name;var.type='SINGLE_PROP'
            var.targets[0].id=source;var.targets[0].data_path=attr
        dr.expression='a if d else v'
    car.update_tag();mixer.update_tag();demo_track.update_tag()
    scene.frame_start=1;scene.frame_end=360;scene.render.fps=24
    scene.frame_set(1)
    for f,tag in [(1,'Road'),(65,'Dihedral'),(159,'Service'),(205,'Road'),(271,'Assemblies'),(354,'Home')]:
        scene.timeline_markers.new(tag,frame=f)

def configure_screen():
    for model in MATS.values():
        if 'glazing' in model:
            model.diffuse_color=(.032,.068,.089,1.)
            if model.name.startswith('L'):model.diffuse_color=(.215,.294,.326,1.)
        if model.name.startswith('C01'):model.diffuse_color=(.034,.040,.047,1)
        if model.name.startswith(('C02','C03')):model.diffuse_color=(.026,.035,.042,1)
    for obj in studio.objects:
        if obj.type=='MESH':obj.display_type='WIRE'
        obj.hide_select=True
    studio.hide_select=True
    for obj in cams.objects:
        if obj.type!='CAMERA':continue
        obj.data.display_size=.115
        obj.data.show_passepartout=False
    for screen in bpy.data.screens:
        for area in screen.areas:
            space=area.spaces.active
            if area.type=='PROPERTIES' and screen.name in ('Layout','Animation'):
                try:space.context='OBJECT'
                except TypeError:pass
            if area.type=='VIEW_3D' and screen.name in ('Layout','Modeling','Animation','Scripting'):
                v=space.region_3d
                v.view_location=world((2190,0,554))
                v.view_distance=6.5
                v.view_rotation=cameras['Hero'].rotation_euler.to_quaternion()
                v.view_perspective='CAMERA' if screen.name=='Layout' else 'PERSP'
                v.view_camera_zoom=25
                space.lens=55;space.clip_start=.005;space.clip_end=100
                space.overlay.show_overlays=screen.name=='Modeling'
                space.show_gizmo=screen.name!='Layout'
                space.lock_camera=False
                space.use_local_camera=False
                shading=space.shading
                if screen.name!='Scripting':shading.type='SOLID'
                shading.light='STUDIO';shading.studio_light='paint.sl'
                shading.color_type='MATERIAL'
                shading.show_object_outline=False;shading.show_specular_highlight=True
                shading.show_cavity=True;shading.cavity_type='BOTH'
                shading.cavity_ridge_factor=.24;shading.cavity_valley_factor=1.14
                shading.curvature_ridge_factor=.29;shading.curvature_valley_factor=.86
                shading.show_shadows=True;shading.shadow_intensity=.35
                shading.background_type='VIEWPORT'
                shading.background_color=(.056,.069,.084)
            if area.type=='TEXT_EDITOR' and screen.name=='Scripting':
                space.text=instructions;space.show_word_wrap=True


def configure_stage(st):
    # Copy just the photographic settings. The linked geometry stays shared.
    st.unit_settings.system='METRIC';st.unit_settings.length_unit='METERS'
    st.world=scene.world;st.render.engine='CYCLES'
    st.view_settings.view_transform=scene.view_settings.view_transform
    st.view_settings.look=scene.view_settings.look;st.view_settings.exposure=scene.view_settings.exposure
    for k in ['samples','preview_samples','max_bounces','diffuse_bounces','glossy_bounces','transparent_max_bounces',
            'sample_clamp_indirect','device','use_denoising','use_adaptive_sampling','adaptive_threshold']:
        setattr(st.cycles,k,getattr(scene.cycles,k))
    st.render.resolution_x=3200
    st.render.resolution_y=round(3200/st.camera['Ratio'])
    st.render.resolution_percentage=100
    st.render.image_settings.file_format='PNG';st.render.image_settings.color_mode='RGB'
    st.render.filepath='//Renders/'+st.name[:2]+'_'
    st.frame_start=1;st.frame_end=360;st.render.fps=24

def study_scene(label,shot,rule,lightset=(),part=None):
    st=bpy.data.scenes.new(label)
    st.camera=cameras[shot]
    st.collection.children.link(studio)
    st.collection.children.link(cams)
    configure_stage(st)
    # Auxiliary lighting is local to the inspection scene. Body and materials
    # remain the same datablocks in all scenes, including all driver targets.
    bucket={}
    for obj in car_meshes:
        cat,job=CARPARTS[obj.name]
        if not rule(cat,job) or (part and not part(obj)):continue
        if cat not in bucket:bucket[cat]=bpy.data.collections.new(label[:2]+' / '+cat.title())
        bucket[cat].objects.link(obj)
    refs=bpy.data.collections.new(label[:2]+' / '+'Control pivots')
    needed=set()
    for ob in [demo_track,mixer]:refs.objects.link(ob)
    for b in bucket.values():
        for obj in b.objects:
            ob=obj.parent
            while ob and ob.name not in needed:
                refs.objects.link(ob)
                needed.add(ob.name)
                ob=ob.parent
    st.collection.children.link(refs)
    for name in sorted(bucket):
        st.collection.children.link(bucket[name])
    for original in lightset:
        lamp=original.copy()
        lamp.hide_render=False
        lamp.name=label[:2]+' / '+original.name
        lamp.hide_select=True
        st.collection.objects.link(lamp)
    st.view_layers[0].objects.active=car
    car.select_set(True,view_layer=st.view_layers[0])
    log('Study',label,len(st.objects))
    return st

def setup_file():
    global instructions
    instructions=bpy.data.texts.new('00   |   阅读我  ·  START HERE.txt')
    instructions.write("""McLaren Senna   /   P15     2018   /   左舵公路版
─────────────────────────────────────────
选中 01 | Controls 集合里的 SENNA，在物体属性 → 自定义属性中调节。
整车默认处于静止状态。按小键盘 0 切换相机与自由视角，F12 渲染。
使用顶部的场景下拉菜单查看各总成。它们共用几何、材质和控制器。
切换场景后按小键盘 0 可切至该场景的相机。按 Home 可重新取景。

Lights        前灯与尾灯亮度，0 关闭，1 全亮
Finish        六组车漆。选 Custom 后通过 Paint 和 Accent 调整车身与点缀色
Door.L / R    双面角车门       Airbrake   尾翼
Aero          主动前翼片       Display    翻转仪表
Race          赛道车高         前轴下沉 39 mm，后轴下沉 30 mm
Steer         前轮与方向盘     Roll       行驶距离，单位毫米
Fuel          加油口           Coolant    冷却液口
FrontService  前检修桥盖       OilService 后舱机油盖
Crank         曲轴转角，单位度，720° 完成一轮四冲程演示
Explode       总成分解。切换至其他场景前请调回 0

场景 04 的 Crank 演示活塞与配气运动。
场景 06 的 Race 演示悬架压缩。铰点位置与行程关系为近似重建。
场景 07 单独展示 MonoCage III，包括前舱支座、座椅安装点与后隔板。
场景 08 为去掉缸盖的缸体，09 为左列缸盖。调节 Crank 观察活塞与气门运动。

演示动画
主场景 00 → 选中 SENNA → 自定义属性 → 勾选 Demo。
回到第 1 帧并按空格播放。按空格暂停，可在时间线上来回拖动。
取消勾选 Demo 立即恢复原有手动姿态。
其余场景的对象与此场景共用。如果修改零件，所有视图都会更新。

对象以米为单位，车头指向 −X，+Z 向上。仅用原生驱动器表达式。
车身依据公开照片、外廓尺寸和多角度参考重建，机械内构用于演示。
模型未经原厂工程图和制造公差验证。配气相位及隐藏零件为示意。
首次打开使用实体预览。整车、涂层和程序纹理效果以 Cycles 渲染为准。

Select SENNA → Object Properties → Custom Properties.
The scene selector isolates shared assemblies. Numpad 0 enters the camera.
Enable the Demo property and play frames 1–360 for the gallery sequence.
Use the 00 scene for the full model. Every scene references the same parts.
""")
    scene.name='00  |  Senna · Gallery'
    scene.render.filepath='//Renders/00_'
    scene.camera=gallery_camera()
    add_showcase()
    study_scene('01  |  Rolling chassis','Chassis',lambda c,j:c in ('engine','chassis','wheel','structure'),engineLights)
    study_scene('02  |  Cockpit','Cockpit',lambda c,j:c=='cockpit' or (c=='structure' and j=='structure') or c in ('door','canopy'),insides)
    study_scene('03  |  V8 · Twin turbo','Engine',lambda c,j:c in ('engine','internals'),engineLights)
    study_scene('04  |  V8 · Inside','Chains',lambda c,j:c=='internals',engineLights)
    study_scene('05  |  CCM-R · Front left','Disc',lambda c,j:c=='wheel' and j in ('Caliper.F.L','CCM-R.F.L'),engineLights[-1:])
    study_scene('06  |  RCC II · Front left','RCC',lambda c,j:True,engineLights[-1:],corner_assembly)
    study_scene('07  |  MonoCage III','Cell',lambda c,j:True,(),is_carbon_cell)
    study_scene('08  |  V8 · Short block','Block',lambda c,j:c in ('engine','internals'),engineLights,short_block)
    study_scene('09  |  V8 · Cylinder head','Head',lambda c,j:c in ('engine','internals'),engineLights,cylinder_head)
    configure_screen()
    for ob in list(bpy.context.selected_objects):
        ob.select_set(False)
    bpy.context.view_layer.objects.active=car
    car.select_set(True)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
setup_file()

