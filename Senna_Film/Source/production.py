"""Scene evaluation, tracked anchors and image sequence output."""
def config(s):
    s.render.engine='CYCLES';r=s.render;c=s.cycles
    r.resolution_x=args.res;r.resolution_y=round(args.res*(9/16));r.resolution_percentage=100
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8';r.image_settings.compression=18
    r.fps=30;r.fps_base=1.;r.film_transparent=False;r.use_persistent_data=True
    r.use_motion_blur=False
    c.device='GPU' if device!='CPU' else 'CPU'
    c.samples=args.spp;c.use_adaptive_sampling=True;c.adaptive_threshold=args.threshold
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=device!='CPU'
    c.use_animated_seed=False;c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.tile_size=4096;c.max_bounces=6;c.diffuse_bounces=2;c.glossy_bounces=4
    c.transparent_max_bounces=10;c.sample_clamp_indirect=4.
def info():
    points={}
    for k,v in marks.items():
        if type(v)==tuple:
            ob,co=v
            e=ob.evaluated_get(ctx.evaluated_depsgraph_get())
            v=e.matrix_world@co
        q=world_to_camera_view(scene,cam,v)
        points[k]=[round(q.x,6),round(1.-q.y,6),round(q.z,6)]
    return dict(eye=list(cam.location),target=list(cam.rotation_euler),lens=cam.data.lens,focus=cam.data.dof.focus_distance,markers=points)
def isready(p):
    try:
        with p.open('rb') as f:
            f.seek(16)
            if int.from_bytes(f.read(4),'big')!=args.res:return False
            f.seek(-12,2);return f.read().endswith(bytes.fromhex('49454e44ae426082'))
    except OSError:return False
def select(length):
    if args.bake or args.pick=='all':return range(args.start,min(length,args.stop+1))
    if args.pick=='ends':return sorted({0,length//2,length-1})
    if args.pick=='five':return sorted({0,length//4,length//2,length*3//4,length-1})
    if args.pick=='mid':return [length//2]
    return [int(n) for n in args.pick.split(',') if 0<=int(n)<length]
orig={}
defaults={k:rig[k] for k in ('Crank','Spread') if k in rig}
if not engine:defaults.update({k:rig[k] for k in ('Door.L','Door.R','Aero','Airbrake','Lights','Roll','Display','Crank','Race','Explode','Steer')})
scene=None
def applyframe():
    global marks
    marks={}
    if args.bake:scene.frame_set(i+1)
    evaluate(i/(count-1))
    cam.update_tag()
    ctx.view_layer.update()
for key in args.shots.split(','):
    count,code,prep,motor,evaluate=shots[key]
    assert motor==engine
    if scene is not None:scene.render.use_persistent_data=False
    scene=next(s for s in D.scenes if s.name[:2]==code)
    ctx.window.scene=scene
    scene.frame_start=1;scene.frame_end=count
    scene.frame_set(1)
    pose(**defaults)
    config(scene)
    cam=D.objects.new('P15 · '+key,D.cameras.new('Lens / '+key))
    scene.collection.objects.link(cam)
    cam.data.clip_end=1800.
    scene.camera=cam
    if prep:prep()
    track={}
    for i in select(count):
        out=dest/f'{key}_{i:04}.png'
        if not (args.bake or args.replace or args.pose_only) and isready(out):continue
        applyframe()
        track[i]=info()
        if key in ('Section','Window') and not args.bake:track_edges(out)
        if args.bake:
            bake_pose(i+1);continue
        if args.pose_only:continue
        log(key,i,'of',count,'F',round(cam.data.dof.focus_distance,3),'spp',args.spp)
        scene.render.filepath=str(out)
        result=bpy.ops.render.render(write_still=True,scene=scene.name)
        if 'FINISHED' not in result or not isready(out):raise RuntimeError(str(out))
        with out.with_suffix('.json').open('w') as f:json.dump(track[i],f)
    if args.pose_only or args.bake:(dest/(key+'.json')).write_text(json.dumps(track))
    if args.bake:save_copy(key)
log('Finished',args.shots)
