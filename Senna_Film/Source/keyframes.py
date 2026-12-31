"""Build self-contained Blender shots with editable cameras and rigs."""
def key_track(element,attr,f):
    element.keyframe_insert(data_path=attr,frame=f,group='P15 · Cinema')
bake_previous=None
def bake_pose(f):
    global bake_previous
    if key in ('Grid','Chase','Pass'):return
    q=cam.rotation_euler.copy()
    if bake_previous is not None:q.make_compatible(bake_previous)
    cam.rotation_euler=q
    bake_previous=q.copy()
    key_track(cam,'location',f)
    key_track(cam,'rotation_euler',f)
    for channel in ['lens','dof.focus_distance','clip_start']:
        key_track(cam.data,channel,f)
    controls=list(defaults)
    if not engine:controls.extend(['FrontService','OilService','Fuel','Coolant'])
    for k in controls:
        key_track(rig,'["'+k+'"]',f)
    if key=='Rim':
        for node in rim_carriers.values():
            key_track(node,'delta_location',f)
    if key in ('Window','Section'):
        key_track(slice_plane,'default_value',f)
    for light_ob in scene.collection.objects:
        if light_ob.type!='LIGHT' or light_ob.get('fixed'):continue
        key_track(light_ob,'location',f);key_track(light_ob,'rotation_euler',f)
        for channel in ['energy','size','size_y']:key_track(light_ob.data,channel,f)
def save_copy(name):
    title=next(t['title'] for t in json.loads((base/'timeline.json').read_text(encoding='utf-8')) if t['id']==name)
    scene.frame_set(1)
    scene.timeline_markers.clear()
    scene.timeline_markers.new(title,frame=1)
    scene.render.filepath='//Renders/'+name+'_'
    scene.render.resolution_x=3840;scene.render.resolution_y=2160;scene.render.resolution_percentage=100
    scene.render.use_file_extension=True
    scene.camera=cam
    cam.data.passepartout_alpha=1.
    cam.data.display_size=.126
    # Interior geometry is shared with the original scene. Restrict the working
    # viewport to renderable objects, keeping the camera and controls editable.
    if name in ('Rim','Window','Grid','Chase','Pass'):
        for ob in scene.objects:
            if ob.hide_render and ob.type in ('MESH','LIGHT','CURVE','FONT'):
                ob.hide_set(True)
    for window in ctx.window_manager.windows:
        window.scene=scene
        for area in window.screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.overlay.show_overlays=False
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.region_3d.view_camera_zoom=11.
                area.spaces.active.shading.type='SOLID'
                area.spaces.active.shading.color_type='MATERIAL'
    for obj in list(ctx.selected_objects):obj.select_set(False)
    cam.select_set(True);ctx.view_layer.objects.active=cam
    scene['Take']=name
    scene['Original film rate']=30
    note=D.texts.new('00 · 影片镜头说明.txt')
    note.write('迈凯伦塞纳  /  '+title+'\n\n摄影机、灯光和装配控制可在此文件内编辑。\n'
      '请保持 Demo 关闭。镜头从第 1 帧开始，时间线每秒 30 帧。\n'
      '按数字键盘 0 切换摄影机，按 F12 查看材质与景深。\n'
      '导出为 PNG 序列。技术引线、剖切交线、片名与混音属于剪辑工程。\n'
      '若改变剖切轨迹，请同步更新脚本后重新计算交线。\n')
    ctx.preferences.filepaths.save_version=0
    target=dest/(name+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,copy=True,relative_remap=False)
    assert target.is_file()
    log('Editable camera saved',name,count,target.stat().st_size)
