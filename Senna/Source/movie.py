"""Render a silent study of the model from its native Blender file.

blender -b McLaren_Senna.blend --disable-autoexec -P Source/movie.py -- --out Film
ffmpeg -framerate 24 -i Film/%05d.png -c:v libx264 -pix_fmt yuv420p -crf 16 -movflags +faststart Senna.mp4

No transformations of pre-rendered images. The cameras, rig controls,
suspension and motor are evaluated for each frame in Blender. A render
can be resumed without repeating complete frames.
"""
import argparse, math, sys, time
from pathlib import Path
import bpy
from mathutils import Vector
from math import pi, cos, sin, radians

if not bpy.app.background:
    raise RuntimeError('Run this script from the Blender command line, using -b.')
cli=argparse.ArgumentParser()
cli.add_argument('--out',type=Path,default=Path('Film'))
cli.add_argument('--width',type=int,default=2560)
cli.add_argument('--spp',type=int,default=24)
cli.add_argument('--fps',type=int,default=24)
cli.add_argument('--frames',default='',help='Comma separated numbers, inclusive intervals or "checks"')
cli.add_argument('--shots',default='',help='Select shots by their names')
cli.add_argument('--replace',action='store_true')
cli.add_argument('--oidn',action='store_true')
cli.add_argument('--cpu',action='store_true')
cli.add_argument('--cpu-denoise',action='store_true',help='Keep OIDN on the CPU when GPU memory is limited.')
cli.add_argument('--tile',type=int,default=4096,help='Cycles tile size, in pixels.')
cli.add_argument('--list',action='store_true')
args=cli.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
data=bpy.data
root=data.objects['SENNA']
root['Demo']=False
root.update_tag()
out=args.out.resolve()
win=bpy.context.window
origin=Vector((2371.5,0.,0.))
def world(pt):return (Vector(pt)-origin)*.001
def mix(a,b,t):return a+(b-a)*t
def step(t,a=0.,b=1.):
    x=min(1,max(0,(t-a)/(b-a)))
    return x*x*(3.-2.*x)
def ease(t):return .55*t+.45*step(t)
def curve(t,a,b):
    return [mix(x,y,t) for x,y in zip(a,b)]
def orbit(c,r,h,degrees):
    a=radians(degrees)
    return c[0]-r*cos(a),c[1]-r*sin(a),h

shots=[]
def shot(label,duration,stage='00'):
    def store(fn):
        shots.append((label,duration,stage,fn))
        return fn
    return store
def lens(eye,at,mm,near=.015,**ctl):
    eye=world(eye)
    eye_to_target=world(at)-eye
    camera.location=eye
    camera.rotation_euler=eye_to_target.to_track_quat('-Z','Y').to_euler()
    camera.data.clip_start=near
    camera.data.lens=mm
    camera.data.dof.focus_distance=eye_to_target.length
    doors=ctl.pop('Doors',0.)
    for key in ('Door.L','Door.R','Aero','Display','Airbrake','Steer','Roll','Race','Crank','Explode','FrontService','OilService','Fuel','Coolant'):
        target=float(ctl.get(key,doors if key.startswith('Door.') else 0.))
        if root[key]!=target:root[key]=target
    root.update_tag()

@shot('Approach',4.)
def front(t):
    # Match the closing frame at the start of a loop.
    u=.21*t+.79*step(t)
    a=42.16-50.*u
    d=8444.-1575.*u
    pos=orbit((2190,0),d,mix(2180,901,u),a)
    lens(pos,(2190-390*u,0,554+25*u),57+1.*u,Steer=.45*step(t,.35,.9))

@shot('Dihedral',4.)
def doors(t):
    # Low approach from the passenger side, easing up into a top three-quarter.
    u=ease(t);q=step(t,.083,.72)
    pos=orbit((2140,0),mix(7800,8670,u),mix(1420,2965,u),mix(-20,-62,u))
    lens(pos,(2140,0,593+205*q),mix(54,56,u),Steer=.45*(1-step(t,0,.47)),
        **{'Door.L':q,'Door.R':step(t,.035,.65)})

@shot('Pilot',3.,'02')
def cabin(t):
    u=ease(t)
    lens(curve(u,(2561,83,934),(2455,-265,910)),
         curve(u,(1785,-68,611),(1814,-277,633)),mix(20.,24.,u),Doors=1.-step(t,.04,.74))

@shot('Display',2.25,'02')
def dashboard(t):
    u=ease(t)
    lens(curve(u,(2437,-325,889),(2387,-376,911)),
         curve(u,(1783,-361,703),(1779,-356,723)),mix(34,40,u),
         Display=step(t,.155,.765))

@shot('Wheel',2.25)
def wheel(t):
    u=ease(t)
    pos=orbit((1214,-827),2110-235*u,540+186*u,55+34*u)
    lens(pos,(1214,-834,325),56.-5.5*u,Steer=.06+.91*step(t,.06,.92))

@shot('Disc',2.,'05')
def brake(t):
    u=ease(t)
    pos=orbit((1214,-857),1440-100*u,540-138*u,89+37*u)
    lens(pos,(1214,-857,319),53.,Roll=910*t)

@shot('Suspension',2.5,'06')
def suspension(t):
    u=ease(t);h=step(t,.135,.835)
    pos=orbit((1214,-579),1850,801+220*u,139+24*u)
    lens(pos,(1214,-579,371-19*h),47+4*u,Race=h,Steer=-.41+.67*step(t))

@shot('TwinTurbo',3.,'03')
def power(t):
    u=ease(t)
    pos=orbit((3530,-30),2640-134*u,1260+680*u,166-46*u)
    lens(pos,(3550,-18,530),37.1+2*u)

@shot('ValveTrain',4.5,'04')
def chains(t):
    u=ease(t)
    pos=orbit((3241,0),1600-160*u,893-213*u,45-62*u)
    lens(pos,(3241,0,447),48.,Crank=720*t)

@shot('Bores',3.0,'08')
def bores(t):
    u=ease(t)
    pos=curve(u,(3690,-962,1525),(3170,-928,1330))
    target=curve(u,(3256,-18,394),(3228,-139,482))
    lens(pos,target,40.2+23.8*u,Crank=540*t)

@shot('CylinderHead',2.5,'09')
def chambers(t):
    u=ease(t)
    pos=curve(u,(2942,-903,1168),(3438,-682,1326))
    lens(pos,(3236,-196,552),42+2*u,Crank=540.+450*t)

@shot('Disassembly',3.5)
def breakout(t):
    u=ease(t);e=step(t,.045,.907)
    pos=orbit((2350,0),mix(8280,15050,e),mix(2760,7880,e)+460*u,46+31*u)
    lens(pos,(2270+60*e,0,600+636*e),mix(54,53,e),.018+8.*e,Explode=e)

@shot('Assembly',3.25)
def reassemble(t):
    u=ease(t);e=1.-step(t,.076,.96)
    pos=orbit((2390,0),mix(8670,14660,e),mix(2180,7620,e),111+32*u)
    lens(pos,(2570-180*e,0,566+660*e),mix(55,52,e),.018+8.*e,Explode=e)

@shot('Airbrake',2.5)
def wing(t):
    u=ease(t);h=step(t,.11,.83)
    pos=curve(u,(6400,-3030,1720),(4960,-3130,1280))
    lens(pos,(4262,-293,981+41*h),mix(56,54,u),Airbrake=h,Aero=h,Race=h)

@shot('Profile',6.25)
def rear(t):
    u=.21*t+.79*step(t)
    a=mix(151.,42.16,u)
    r=mix(8530.,8444.,u)+710*sin(pi*u)
    h=1.-step(t,.255,.729)
    target=(mix(2570,2190,u),0,mix(556,554,u))
    pos=orbit(target,r,1210+970*u-590*sin(pi*u),a)
    lens(pos,target,57.,Airbrake=1.-step(t,.078,.512),Aero=h,Race=h)

start=time.perf_counter()
def log(*values):print('MOV',round(time.perf_counter()-start,1),*values,flush=True)
def ready(p):
    if args.replace or not p.is_file() or p.stat().st_size<30:return False
    with p.open('rb') as f:
        f.seek(16)
        w,h=int.from_bytes(f.read(4),'big'),int.from_bytes(f.read(4),'big')
        f.seek(-8,2)
        return (w,h)==sizes and f.read(4)==b'IEND'
def ranges(s):
    for value in s.split(','):
        a,_,b=value.partition('-')
        yield from range(int(a),int(b or a)+1)

sizes=(args.width,2*round(args.width*9/32))
take=set() if args.frames in ('','checks') else set(ranges(args.frames))
names=set(args.shots.split(',')) if args.shots else set()
labels={x[0] for x in shots}
if not names.issubset(labels):raise ValueError('Unknown shot '+str(names-labels))
cursor=0;queue=[]
for label,duration,stage,action in shots:
    count=round(duration*args.fps)
    last=cursor+count
    log('Shot',label,stage,cursor,last-1)
    if not names or label in names:
        for i in range(count):
            n=cursor+i
            if args.frames=='checks' and i not in (0,count//2,count-1):continue
            if take and n not in take:continue
            dest=out/f'{n:05}.png'
            if not ready(dest):queue.append((stage,n,i/count,label,action,dest))
    cursor=last
log('Length',cursor,'frames at',args.fps,'fps. Render queue',len(queue))
def device():
    if not args.cpu:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        for backend in ('OPTIX','CUDA','HIP','METAL','ONEAPI'):
            try:
                prefs.compute_device_type=backend;prefs.refresh_devices()
                if not any(dev.type==backend for dev in prefs.devices):continue
                for dev in prefs.devices:dev.use=dev.type==backend
                return backend
            except Exception:pass
    return 'CPU'
def stage_setup(key):
    global active
    s=next(s for s in data.scenes if s.name[:2]==key)
    if active==s:return
    if active:active.render.use_persistent_data=False
    win.scene=active=s
    if camera.name not in s.objects:s.collection.objects.link(camera)
    s.camera=camera
    s.cycles.device='CPU' if backend=='CPU' else 'GPU'
    s.cycles.use_denoising=True
    if backend=='OPTIX' and not args.oidn:
        s.cycles.denoiser='OPTIX'
    else:s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    s.cycles.denoising_use_gpu=backend!='CPU' and not args.cpu_denoise
    s.cycles.tile_size=args.tile
    s.cycles.use_adaptive_sampling=args.spp>8
    s.cycles.adaptive_threshold=.026 if args.spp>18 else .048
    s.cycles.samples=args.spp
    s.cycles.use_animated_seed=False
    s.render.fps=args.fps
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='8'
    s.render.image_settings.compression=14
    s.render.resolution_percentage=100
    s.render.resolution_x,s.render.resolution_y=sizes
    s.render.use_persistent_data=True
    log('Stage',s.name,backend,'denoise',s.cycles.denoiser)
if not args.list and queue:
    out.mkdir(parents=True,exist_ok=True)
    backend=device();active=None
    camera=data.objects.new('Film · travelling',data.cameras.new('Film · travelling'))
    camera.data.clip_end=200.
    for k,(stage,n,t,label,action,dest) in enumerate(queue,1):
        stage_setup(stage)
        action(t)
        bpy.context.view_layer.update()
        log(f'{k}/{len(queue)}',label,n,round(t,5))
        active.render.filepath=str(dest)
        op=bpy.ops.render.render(write_still=True,scene=active.name)
        if 'FINISHED' not in op or not dest.is_file():raise RuntimeError(str(dest))
    log('Rendered',len(queue),'frames')

