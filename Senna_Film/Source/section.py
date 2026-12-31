"""A real moving plane through the evaluated mesh.

Primary rays start on the plane. A linked material node group repeats the
trim for reflections and light transport. The screen-space lines are
intersections with the very same plane, obtained from indexed triangles.
"""
import numpy as np
slice_objects=[]
slice_plane=None
slice_axis=None
def make_cut_materials(axis):
    global slice_objects,slice_plane,slice_axis
    slice_axis=axis
    g=D.node_groups.new('P15 · Section plane','ShaderNodeTree')
    g.interface.new_socket(name='Discard',in_out='OUTPUT',socket_type='NodeSocketFloat')
    pos=g.nodes.new('ShaderNodeNewGeometry');pos.location=(-540,140)
    xyz=g.nodes.new('ShaderNodeSeparateXYZ');xyz.location=(-320,140)
    clip=g.nodes.new('ShaderNodeMath');clip.operation='LESS_THAN';clip.location=(-60,130)
    val=g.nodes.new('ShaderNodeValue');val.location=(-310,-54);val.label='Cut plane · metres'
    slice_plane=val.outputs[0]
    end=g.nodes.new('NodeGroupOutput');end.location=(174,133)
    g.links.new(pos.outputs['Position'],xyz.inputs[0])
    g.links.new(xyz.outputs[axis],clip.inputs[0])
    g.links.new(slice_plane,clip.inputs[1])
    g.links.new(clip.outputs[0],end.inputs[0])
    mats=set()
    slice_objects=[]
    ctx.view_layer.update()
    deps=ctx.evaluated_depsgraph_get()
    for ob in scene.objects:
        if ob.type not in ('MESH','FONT','CURVE') or not ob.parent or ob.hide_render:continue
        e=ob.evaluated_get(deps)
        z=[(e.matrix_world@Vector(b))[axis] for b in e.bound_box]
        # V8 crank, pins and piston motion never change their X stations.
        if axis==0 and max(z)<point((3173.,0,0))[0]-.002:
            ob.hide_render=True
            continue
        if ob.type=='MESH':slice_objects.append((ob,min(z)-.001,max(z)+.001))
        mats.update(s.material for s in ob.material_slots if s.material)
    for mat in mats:
        if not mat.node_tree or mat.name.startswith('ST '):continue
        nt=mat.node_tree
        for out in list(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output):
            port=out.inputs['Surface']
            if not port.is_linked:continue
            before=port.links[0].from_socket
            x,y=out.location;out.location=(x+452,y)
            test=nt.nodes.new('ShaderNodeGroup');test.node_tree=g;test.location=(x,y+25)
            mixn=nt.nodes.new('ShaderNodeMixShader');mixn.location=(x+218,y+15)
            clear=nt.nodes.new('ShaderNodeBsdfTransparent');clear.location=(x,y-156)
            nt.links.new(test.outputs[0],mixn.inputs[0])
            nt.links.new(before,mixn.inputs[1]);nt.links.new(clear.outputs[0],mixn.inputs[2])
            nt.links.new(mixn.outputs[0],port)
    scene.cycles.transparent_max_bounces=96
    log('Geometry / materials',len(slice_objects),len(mats))
def track_edges(output):
    """4 float32 values per segment. Pixel coordinates in the 3840x2160 frame."""
    deps=ctx.evaluated_depsgraph_get()
    view=cam.matrix_world.inverted()
    segments=[]
    clip=cam.data.clip_start
    scale=3840.*cam.data.lens/(36.*clip)
    axis=slice_axis
    height=slice_plane.default_value
    for source,low,high in slice_objects:
        if height<low or height>high:continue
        ob=source.evaluated_get(deps)
        mesh=ob.data
        n=len(mesh.vertices)
        if n<3:continue
        p=np.empty(n*3,dtype='f')
        mesh.vertices.foreach_get('co',p)
        space=np.asarray(view@ob.matrix_world,dtype='d')[:3]
        x=p.reshape(-1,3).astype('d',copy=False)
        z=x@space[2,:3]+(space[2,3]+clip)
        if z.min()>=0 or z.max()<0:continue
        u=np.empty(len(mesh.loop_triangles)*3,dtype=np.int32)
        mesh.loop_triangles.foreach_get('vertices',u)
        triangles=u.reshape(-1,3)
        front=z[triangles]>=0.
        crossed=front.sum(1)
        q=triangles[(crossed>0)&(crossed<3)]
        if not len(q):continue
        r=q[:,[1,2,0]]
        mask=(z[q]>=0.)!=(z[r]>=0.)
        m,n=q[mask],r[mask]
        a=z[m]/(z[m]-z[n])
        pts=x[m]+(x[n]-x[m])*a[:,None]
        screen=(pts@space[:2,:3].T+space[:2,3])*[scale,-scale]+[1920.,1080.]
        panel=screen.reshape(-1,2,2)
        on=np.max(panel,axis=1);under=np.min(panel,axis=1)
        live=(on[:,0]>-5.)&(on[:,1]>-5.)&(under[:,0]<3845.)&(under[:,1]<2165.)
        segments.append(screen.reshape(-1,4)[live])
    lines=np.vstack(segments).astype('<f4') if segments else np.empty((0,4),dtype='<f4')
    lines.tofile(output.with_suffix('.edges'))
def cut_background():
    # Keep the studio floor in reflections while replacing its clipped edge
    # in direct camera rays with a seamless dark photographic gradient.
    for ob in scene.objects:
        if ob.name.startswith(('Cove  |','Floor  |  seamless')) or ob.name=='Floor':
            ob.visible_camera=False
    world=scene.world=scene.world.copy()
    g=world.node_tree
    output=next(n for n in g.nodes if n.type=='OUTPUT_WORLD' and n.is_active_output)
    base=output.inputs[0].links[0].from_socket
    c=g.nodes.new('ShaderNodeTexCoord');c.location=(-750,-220)
    xyz=g.nodes.new('ShaderNodeSeparateXYZ');xyz.location=(-535,-225)
    ramp=g.nodes.new('ShaderNodeValToRGB');ramp.location=(-300,-254)
    stops=[(0.,(.015,.020,.031,1)),(.26,(.065,.091,.128,1)),(.59,(.034,.046,.069,1)),(1.,(.006,.010,.017,1))]
    colors=ramp.color_ramp
    colors.interpolation='B_SPLINE'
    colors.elements.remove(colors.elements[1])
    for j,(at,value) in enumerate(stops):
        e=colors.elements[0] if not j else colors.elements.new(at)
        e.position=at;e.color=value
    clean=g.nodes.new('ShaderNodeBackground');clean.location=(12,-221)
    mask=g.nodes.new('ShaderNodeLightPath');mask.location=(-215,330)
    mix=g.nodes.new('ShaderNodeMixShader');mix.location=(310,112)
    output.location=(518,56)
    g.links.new(c.outputs['Window'],xyz.inputs[0]);g.links.new(xyz.outputs[1],ramp.inputs[0])
    g.links.new(ramp.outputs[0],clean.inputs[0])
    g.links.new(mask.outputs['Is Camera Ray'],mix.inputs[0])
    g.links.new(base,mix.inputs[1]);g.links.new(clean.outputs[0],mix.inputs[2]);g.links.new(mix.outputs[0],output.inputs[0])
def prepare_section():
    make_cut_materials(1)
    atmosphere(.55,.22,.57,.34)
    scene.view_settings.exposure=-1.36
    cut_background()
def prepare_bore():
    groups=json.loads((base/'Data'/'groups.json').read_text(encoding='utf-8'))
    keep=('case','rotor','sump','pump','ladder','bearing','heads','cams','valves','seal','liners','stud','plugs','caps','cover','nuts')
    core={n for k,g in groups.items() if k.split('.')[0] in keep for n in g['objects']}
    for ob in scene.objects:
        if ob.type in ('MESH','FONT','CURVE') and ob.parent and ob.name not in core:ob.hide_render=True
    make_cut_materials(0)
    atmosphere(.32,.168,.46,.26)
    scene.view_settings.exposure=-1.36
    cut_background()
@shot('Section',150,'00',prepare_section)
def longitudinal(t):
    pane=-1091+735*step(t,.022,.392)+356*step(t,.452,.86)
    slide=step(t,.305,.997)
    cx=2371.5+713*slide
    z=597.-103*slide
    r=7860-1830*smooth(t)
    mm=48.5-6.7*step(t,0,.31)+55*slide
    pos=(cx,-r,z)
    at=(cx,0,z)
    lens(pos,at,mm,near=(r+pane)*.001)
    slice_plane.default_value=pane*.001
    light('Blue through', (2054,pane-1377,1220),(1977,pane+302,533),151,3.24,.68,(.75,.836,1),8)
    light('Engine cut', (3475,pane-963,711),(3349,pane+375,516),56,1.23,.7,(1,.799,.543),-11)
    marker('cage',(2595,pane,941))
    marker('driver',(1772,pane,701))
    marker('engine',(3221,pane,420))
    marker('box',(3898,pane,385))
    marker('section',(cx,pane,z))
@shot('Window',120,'03',prepare_bore)
def through_bore(t):
    x=3173.5
    q=step(t,.015,.825)
    r=1150.-254*smooth(t)
    y=-8-111*q
    z=390.+86*q
    pos=(x-r,y,z);at=(x,y,z)
    pose(Crank=270.+720.*t)
    lens(pos,at,31+38*q,near=r*.001)
    slice_plane.default_value=point(at).x
    light('Liner face', (x-609,-262,516),(x,-128,458),12,.81,.29,(1.,.923,.786),28)
    light('Counterweight',(x-430,516,329),(x,0,367),22,.84,.24,(.58,.764,1.),-43)
    light('Crown',(x-312,-78,809),(x,-151,484),11,.52,.29,(1.,.779,.514),17)
    marker('wrist',(0,0,0),D.objects['Piston L2'])
    marker('pin',(0,0,0),D.objects['Rod L2'])
    marker('crank',(3173.5,0,349))
    marker('bore',(3173.5,-166.05,455.))
    marker('section',(x,y,z))
