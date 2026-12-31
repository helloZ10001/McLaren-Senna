"""Build a stand-alone animated powertrain from a fresh background copy.

blender -b --disable-autoexec McLaren_Senna.blend --python-exit-code 1 \
    -P Source/Powertrain/native.py -- --out Powertrain/Senna_V8.blend

The scene replacement happens only inside this separate background process.
The source .blend is never saved over, and no user settings are written.
"""
import bpy,sys,json,math,argparse
from pathlib import Path
from mathutils import Vector,Matrix

HERE=Path(__file__).resolve().parent
if not bpy.app.background or not bpy.data.filepath:raise RuntimeError('Load the full car in a background process first')
cli=argparse.ArgumentParser()
cli.add_argument('--out',type=Path,required=True)
cli.add_argument('--groups',type=Path,default=HERE/'groups.json')
args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
dest=args.out.resolve()
if dest==Path(bpy.data.filepath).resolve() or dest.suffix.lower()!='.blend':raise ValueError('Choose a separate .blend output')
if dest.exists():raise FileExistsError(dest)

data=bpy.data
groups=json.loads(args.groups.read_text(encoding='utf8'))
win=bpy.context.window
old_scenes=list(data.scenes)
old=data.objects['SENNA']
assert 'Senna' in old['Model'] and len(old_scenes)>=10
part_names={n for d in groups.values() for n in d['objects']}
assert len(part_names)==3499
parts={n:data.objects[n] for n in part_names}
roots={'M840TR','V8 internals'}
# Snap the entire derivative to the crank axis while preserving all of the
# individual rest transforms. No baked rotation or translation in any mesh.
basic={'case','rotor','bearing','ladder','sump','pump','chain','liners','stud','heads','seal','nuts','plugs','valves','cams','caps','cover'}
stage=data.scenes.new('00  |  M840TR · 全部总成')
core=data.scenes.new('01  |  M840TR · 发动机核心')
win.scene=stage
def collection(name,also=True):
    c=data.collections.new(name)
    stage.collection.children.link(c)
    if also:core.collection.children.link(c)
    return c
controls=collection('00  |  V8 · 控制器')
lightset=collection('90  |  柔光棚')
def helper(name,dst=controls,size=.028):
    o=data.objects.new(name,None);o.empty_display_size=size
    dst.objects.link(o)
    return o
def prop(o,key,lo,hi,x,label):
    o[key]=float(x)
    o.id_properties_ui(key).update(default=float(x),min=float(lo),max=float(hi),soft_min=float(lo),soft_max=float(hi),
                                    precision=3,description=label)
def link(ob,name,idx,expr,variables):
    fc=ob.driver_add(name,idx) if idx is not None else ob.driver_add(name)
    dr=fc.driver
    for a,target,key in variables:
        v=dr.variables.new();v.name=a;v.type='SINGLE_PROP'
        v.targets[0].id=target;v.targets[0].data_path='["'+key+'"]'
    dr.expression=expr
    return fc

root=helper('V8',size=.23)
root['Demo']=True
root.id_properties_ui('Demo').update(default=True,description='启用 24 秒演示，取消后使用 Spread 和 Crank')
prop(root,'Spread',0,1,1,'分解程度。0 合拢，1 全部展开')
prop(root,'Crank',0,7200,0,'曲轴转角。每 720 度完成一轮演示')
root['Model']='Senna · M840TR / visual study'
timeline=helper('V8 · 演示时间线');timeline.hide_select=True
mixer=helper('V8 · 手动和演示切换');mixer.hide_select=True
track={'Crank':[(1,0),(577,2880)],'Spread':[(1,0),(25,0),(217,1),(361,1),(553,0),(577,0)]}
for key,points in track.items():
    path='["'+key+'"]'
    for fr,v in points:
        timeline[key]=float(v)
        timeline.keyframe_insert(data_path=path,frame=fr,group='V8')
    mixer[key]=0.
    link(mixer,path,None,'a if e else m',[('e',root,'Demo'),('a',timeline,key),('m',root,key)])
action=timeline.animation_data.action;action.name='V8 · 24 seconds'
for layer in action.layers:
    for strip in layer.strips:
        bag=strip.channelbag(timeline.animation_data.action_slot)
        if not bag:continue
        for channel in bag.fcurves:
            for k in channel.keyframe_points:k.interpolation='LINEAR'

def transfer(ob):
    if ob.animation_data:
        for f in ob.animation_data.drivers:
            for v in f.driver.variables:
                for t in v.targets:
                    if t.id==old or t.id==data.objects.get('Playback · blend'):
                        assert t.data_path=='["Crank"]',(ob.name,t.data_path)
                        t.id=mixer
    ob.update_tag()

def mount_group(num,key,spec):
    dst=collection(f"{num:02}  |  "+spec['label']+' · '+key,key.split('.')[0] in basic)
    anchor=helper('V8  |  '+key,dst)
    anchor['Unit']=key;anchor['Parts']=len(spec['objects'])
    anchor['Label']=spec['label']
    anchor.parent=root
    centre=Vector(spec['origin'])*.001
    anchor.location=centre
    inverse=Matrix.Translation(-centre)
    anchor.hide_select=True
    a,b=spec['begin'],spec['end']
    w=f'max(0,min(1,(s*100-{a})/{b-a}))'
    for axis,v in enumerate(spec['offset']):
        if v:link(anchor,'location',axis,f'{centre[axis]:.10f}+({v*.001:.6f})*{w}*{w}*(3-2*{w})',[('s',mixer,'Spread')])
    # The same input shaft can drive gears in two timing carriers and the
    # crank group. Preserve its original law on each corresponding pivot.
    seen={}
    def support(ob):
        if ob.name in roots:return anchor
        if ob.name not in seen:
            p=support(ob.parent)
            dup=ob.copy()
            assert ob.type=='EMPTY'
            dup.name=ob.name+' / '+key
            dst.objects.link(dup);dup.parent=p
            if p==anchor:dup.matrix_parent_inverse=inverse
            dup.hide_select=True
            transfer(dup)
            seen[ob.name]=dup
        return seen[ob.name]
    for n in spec['objects']:
        m=parts[n]
        dst.objects.link(m)
        m.parent=support(m.parent)
        if m.parent==anchor:m.matrix_parent_inverse=inverse
        transfer(m);m['Unit']=key
        m.hide_render=False;m.hide_viewport=False
    return len(seen)

dup=sum(mount_group(j,k,d) for j,(k,d) in enumerate(groups.items(),1))
print('Powertrain groups',len(groups),'motion pivots',dup,flush=True)


# Neutral photographic lighting from around all sides. A background separate
# from the reflection field avoids a ground plane through the bottom end.
world=data.worlds.new('V8 · Studio')
world.use_nodes=True
nt=world.node_tree
nt.nodes.clear()
def shader(k,x,y):
    n=nt.nodes.new(k);n.location=(x,y)
    return n
bg=shader('ShaderNodeBackground',60,80)
bg.inputs[0].default_value=(.335,.426,.55,1.)
bg.inputs[1].default_value=.59
wall=shader('ShaderNodeBackground',60,-125)
wall.inputs[1].default_value=1.65
ray=shader('ShaderNodeLightPath',40,300)
switch=shader('ShaderNodeMixShader',323,50)
add=shader('ShaderNodeOutputWorld',550,50)
vec=shader('ShaderNodeTexCoord',-853,-205)
xyz=shader('ShaderNodeSeparateXYZ',-651,-205)
offset=shader('ShaderNodeMath',-460,-215);offset.operation='ADD';offset.inputs[1].default_value=.22
tones=shader('ShaderNodeValToRGB',-275,-205)
tones.color_ramp.elements[0].color=(.015,.022,.036,1)
tones.color_ramp.elements[1].color=(.142,.186,.235,1)
def join(x,op,y,ip):nt.links.new(x.outputs[op],y.inputs[ip])
join(vec,'Normal',xyz,'Vector')
join(xyz,'Z',offset,0);join(offset,0,tones,0);join(tones,0,wall,0)
join(ray,'Is Camera Ray',switch,0);join(bg,0,switch,1);join(wall,0,switch,2);join(switch,0,add,0)
def lamp(name,loc,energy,size,color):
    lamp=data.lights.new(name,'AREA')
    lamp.shape='RECTANGLE';lamp.size,lamp.size_y=size
    lamp.energy=energy;lamp.color=color
    ob=data.objects.new(name,lamp)
    lightset.objects.link(ob)
    ob.location=loc;ob.rotation_euler=(Vector((0,0,.22))-ob.location).to_track_quat('-Z','Y').to_euler()
    ob.hide_select=True
lamp('Softbox / overhead',(.22,-.6,4.19),825,(4.23,2.3),(1.,.958,.896))
lamp('Softbox / front',(-3.7,-2.05,1.91),670,(3.3,1.8),(.838,.92,1.))
lamp('Softbox / right',(1.3,3.38,1.84),980,(4.2,1.14),(.846,.93,1.))
lamp('Softbox / rear',(3.6,-.78,.87),485,(1.52,2.91),(1.,.895,.793))
lamp('Softbox / lower',(.24,-2.93,-1.7),361,(2.41,1.05),(.919,.95,1.))
lamp('Strip / rim',(-1.8,2.6,-.52),526,(2.72,.39),(.831,.928,1.))

def setup(st,is_core):
    st.unit_settings.system='METRIC';st.unit_settings.length_unit='MILLIMETERS'
    st.frame_start=1;st.frame_end=576;st.render.fps=24
    st.render.engine='CYCLES'
    st.cycles.samples=100
    st.cycles.use_denoising=True;st.cycles.use_adaptive_sampling=True;st.cycles.adaptive_threshold=.018
    st.cycles.max_bounces=6;st.cycles.diffuse_bounces=2;st.cycles.glossy_bounces=4
    st.cycles.sample_clamp_indirect=4.
    st.view_settings.view_transform='AgX';st.view_settings.look='AgX - Punchy'
    st.view_settings.exposure=-.75
    st.render.resolution_x=3200;st.render.resolution_y=2360 if is_core else 2194;st.render.resolution_percentage=100
    st.render.image_settings.file_format='PNG'
    st.render.image_settings.color_mode='RGB'
    st.render.filepath='//Renders/V8_'+st.name[:2]+'_'
    st.world=world
    for i,n in ((1,'完整'),(25,'展开'),(217,'分解'),(361,'合拢'),(553,'复位')):
        st.timeline_markers.new(n,frame=i)
    title=st.name[:2]+' / 镜头'
    cam=data.cameras.new(title)
    eye=data.objects.new(title,cam)
    st.collection.objects.link(eye)
    eye.hide_select=True
    cam.display_size=.085
    cam.lens=50;cam.clip_start=.012;cam.clip_end=70
    if is_core:
        near=Vector((.002,0,.046))
        far=Vector((-.021,-.046,.066))
        direction=Vector((-6.53,-2.248,1.85)).normalized()
        close,remote=1.62,5.66
    else:
        near=Vector((.266,0,.159))
        far=Vector((.171,.038,.342))
        direction=Vector((7.435,-2.273,5.049)).normalized()
        close,remote=3.53,8.04
    eye.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    # Pull back before the first large components leave, preserving ample
    # space for the next bank, even when the user scrubs in reverse.
    q='3.141592654*min(1,max(0,(s-.112)/.436))'
    f=f'(.5-.5*cos({q}))' if is_core else '(min(1,s*2.25)*(2-min(1,s*2.25)))'
    a=near+direction*close;b=far+direction*remote
    for axis in range(3):
        track=f'{a[axis]:.9f}+({b[axis]-a[axis]:.9f})*{f}'
        if is_core and axis==2:track+=f'-.19*pow(sin({q}),2)'
        link(eye,'location',axis,track,[('s',mixer,'Spread')])
    st.camera=eye
    st.frame_set(217)
    return eye

master=setup(stage,False);inner=setup(core,True)


guide=data.texts.new('01  |  动力总成 · START HERE.txt')
guide.write("""McLaren Senna   /   M840TR     ·     2018 年公路版
─────────────────────────────────────────
这是从整车模型另存的发动机与传动系统。原点在曲轴中点，X 轴沿曲轴向后。
两个场景共用 3D 对象。可在场景选择器中切换全部总成和核心机构。

空格播放 24 秒分解演示。第 1 帧合拢，第 217 帧完全展开。
物体属性 → 自定义属性，取消 V8 上的 Demo 即可手动控制。
Spread    0 至 1，按组展开和复位。每个集合里包含组内几何和它的控制支点。
Crank     曲轴角度，单位为度。720 度完成一轮四冲程演示。
若要只看某个总成，可在大纲视图中右击对应集合并选择其中的物体，再按小键盘 /。
相机随展开量改变位置。按小键盘 0 可以自定机位。按 F12 可渲染当前视图。

正时曲线、装配位置和内部尺寸均为展示用近似。分解位置与运动用于观察结构，
分离顺序与运动路径未经维修资料或生产图纸验证。
""")
for block in list(data.texts):
    if block!=guide:
        for scr in data.screens:
            for area in scr.areas:
                if area.type=='TEXT_EDITOR' and area.spaces.active.text==block:area.spaces.active.text=guide
for scr in data.screens:
    for area in scr.areas:
        space=area.spaces.active
        if area.type=='VIEW_3D':
            space.use_local_camera=False;space.camera=master
            q=space.region_3d
            q.view_location=(.171,.038,.25)
            q.view_rotation=master.rotation_euler.to_quaternion()
            q.view_distance=5.8
            q.view_perspective='CAMERA' if scr.name in ('Layout','Animation') else 'PERSP'
            q.view_camera_zoom=23
            space.clip_start=.001
            space.clip_end=80
            if scr.name in ('Layout','Animation','Modeling'):
                space.shading.type='SOLID'
                space.shading.color_type='MATERIAL'
                space.shading.light='STUDIO';space.shading.studio_light='paint.sl'
                space.shading.show_object_outline=False
                space.shading.show_specular_highlight=True;space.shading.show_cavity=True
                space.shading.cavity_type='BOTH'
                space.overlay.show_overlays=scr.name=='Modeling'
                space.show_gizmo=scr.name!='Layout'
        elif area.type=='TEXT_EDITOR' and scr.name=='Scripting':
            space.text=guide;space.show_word_wrap=True
for o in old_scenes:data.scenes.remove(o)
data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
root.name='V8'
assert root.name=='V8'
for st in (core,stage):
    win.scene=st
    layer=st.view_layers[0]
    for o in list(bpy.context.selected_objects):o.select_set(False,view_layer=layer)
    layer.objects.active=root;root.select_set(True,view_layer=layer)
    root.update_tag();mixer.update_tag();timeline.update_tag()
    st.frame_set(217)
    layer.update()
    print(st.name,len(st.objects),'objects,',len([o for o in st.objects if o.type in ('MESH','FONT')]),'pieces')
    assert abs(mixer['Spread']-1.)<1e-5 and abs(mixer['Crank']-1080)<1e-3
    for o in st.objects:
        if o.name.startswith('V8  |  ') and 'Unit' in o:
            assert (o.location-Vector(groups[o['Unit']]['origin'])*.001-Vector(groups[o['Unit']]['offset'])*.001).length<.00001,(o.name,o.location)
assert len(data.scenes)==2
assert all(ob.name in part_names for ob in data.objects if ob.type in ('MESH','FONT'))
assert {ob.name for ob in stage.objects if ob.type in ('MESH','FONT')}==part_names
drivers=[fc for ob in data.objects if ob.animation_data for fc in ob.animation_data.drivers]
bad=[f for f in drivers if not f.driver.is_simple_expression or not f.driver.is_valid or not f.is_valid]
print('Inspection',len(data.objects),'objects,',len(drivers),'channels, invalid:',len(bad))
for f in bad[:4]:
    print(f.id_data.name, f.data_path, f.driver.is_simple_expression, f.driver.is_valid, f.is_valid, f.driver.expression, [(t.id.name if t.id else 'gone',t.data_path) for v in f.driver.variables for t in v.targets])
if bad:
    for f in bad:
        f.driver.expression=f.driver.expression.rstrip()+' '
        f.id_data.update_tag()
    for st in (core,stage):
        win.scene=st
        st.frame_set(217);bpy.context.view_layer.update()
    bad=[f for f in drivers if not f.driver.is_simple_expression or not f.driver.is_valid or not f.is_valid]
    print('Re-evaluated',len(bad),'invalid')
assert not bad
print('Motion channels',len(drivers),'total objects',len(data.objects),'materials',len(data.materials),flush=True)
dest.parent.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

