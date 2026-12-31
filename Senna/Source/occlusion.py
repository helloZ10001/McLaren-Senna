"""Bake short-distance occlusion on evaluated vertices, including moving pieces.
The temporary mesh and scene never enter the authored file. No per-pixel texture
atlas, UV seams, or plug-ins are required for the portable asset.
"""
def bake_vertices(blocks):
    use=[]
    count=ntri=0
    for j,(header,p,n,idx,t,uv) in enumerate(blocks):
        tag,part,parent,mat,collection=header
        if 'glazing' in mat or part=='internals':continue
        use.append((j,count,ntri))
        count+=len(p);ntri+=len(idx)//3
    log('Occlusion bake',count,'vertices',ntri,'triangles')
    coords=np.empty((count,3),'f')
    normal=np.empty((count,3),'f')
    loops=np.empty(ntri*3,'i')
    for j,shift,f in use:
        header,p,n,idx,t,uv=blocks[j]
        a=header[2];origin=(ORIGINS[a]-CENTER)*.001
        coords[shift:shift+len(p)]=p+np.array(origin,dtype='f')+(t if t is not None else 0.)
        normal[shift:shift+len(n)]=n
        loops[3*f:3*f+len(idx)]=idx+shift
    geometry=bpy.data.meshes.new('Contact shade • temporary')
    geometry.vertices.add(count);geometry.vertices.foreach_set('co',coords.ravel())
    geometry.loops.add(3*ntri);geometry.loops.foreach_set('vertex_index',loops)
    geometry.polygons.add(ntri)
    geometry.polygons.foreach_set('loop_start',np.arange(0,ntri*3,3,dtype='i'))
    geometry.polygons.foreach_set('use_smooth',np.ones(ntri,dtype='?'))
    geometry.update(calc_edges=True)
    geometry.normals_split_custom_set_from_vertices(normal)
    colors=geometry.color_attributes.new(name='Contact',type='FLOAT_COLOR',domain='POINT')
    geometry.color_attributes.active_color=colors
    ob=bpy.data.objects.new('Occlusion reference',geometry)
    bake_scene=bpy.data.scenes.new('Surface shading')
    bake_scene.render.engine='CYCLES'
    bake_scene.cycles.device=scene.cycles.device
    bake_scene.cycles.samples=2
    bake_scene.cycles.use_denoising=False
    bake_scene.collection.objects.link(ob)
    bake_scene.render.bake.target='VERTEX_COLORS'
    mt=bpy.data.materials.new('Contact')
    mt.use_nodes=True
    mt.node_tree.nodes.clear()
    ao=node(mt,'ShaderNodeAmbientOcclusion',-440,70)
    ao.samples=36 if LITE else 56
    ao.inputs['Distance'].default_value=.106
    em=node(mt,'ShaderNodeEmission',-110,70)
    link(mt,ao.outputs['AO'],em.inputs[0])
    out=node(mt,'ShaderNodeOutputMaterial',155,70)
    link(mt,em.outputs[0],out.inputs[0])
    geometry.materials.append(mt)
    old=bpy.context.window.scene
    try:
        bpy.context.window.scene=bake_scene
        ob.select_set(True)
        bpy.context.view_layer.objects.active=ob
        bpy.context.view_layer.update()
        res=bpy.ops.object.bake(type='EMIT',target='VERTEX_COLORS',use_clear=True,margin=0)
        if 'FINISHED' not in res:raise RuntimeError('No occlusion pass')
        values=np.empty(count*4,'f')
        colors.data.foreach_get('color',values)
        b=values.reshape(-1,4)[:,0].copy()
        b=np.nan_to_num(b,nan=1.,posinf=1.,neginf=1.).clip(0,1)
        log('Shadow quantiles',np.round(np.quantile(b,[.01,.1,.3,.5,.8,.99]),3))
        if b.max()<.18:raise ValueError('Empty bake')
        result={}
        # Local mechanical contrast is most useful in the vents and beneath the front lip.
        for j,off,_ in use:
            header,p,n,idx,t,uv=blocks[j]
            tag,part,parent,mat,collection=header
            if mat.get('luminance',0)>.1:continue
            amount=.55
            if mat.get('coachwork'):amount=.43
            if part in ('engine','structure','hatch','door','cockpit','chassis'):amount=.41
            if mat.name.startswith(('R01','R02','R03')):amount=.35
            result[j]=1.-amount*(1.-b[off:off+len(p)])
        return result
    finally:
        bpy.context.window.scene=old
        bpy.data.scenes.remove(bake_scene)
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(geometry)
        bpy.data.materials.remove(mt)

