"""P15 / motion picture. Render directly from the Senna and Senna_V8 rigs."""
import os,sys,time,math,json,argparse
from pathlib import Path
from math import sin,cos,pi,radians,exp,sqrt
import bpy
from mathutils import Euler,Vector,Quaternion,Matrix
from bpy_extras.object_utils import world_to_camera_view
base=Path(__file__).resolve().parent
if not bpy.app.background:raise RuntimeError('Use blender -b.')
cli=argparse.ArgumentParser()
cli.add_argument('--shots',required=True)
cli.add_argument('--out',type=Path,required=True)
cli.add_argument('--res',type=int,default=3840)
cli.add_argument('--spp',type=int,default=32)
cli.add_argument('--start',type=int,default=0)
cli.add_argument('--stop',type=int,default=100000)
cli.add_argument('--pick',default='all')
cli.add_argument('--replace',action='store_true')
cli.add_argument('--bake',action='store_true')
cli.add_argument('--cpu',action='store_true')
cli.add_argument('--pose-only',action='store_true')
cli.add_argument('--threshold',type=float,default=.028)
args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
dest=args.out.resolve();dest.mkdir(parents=True,exist_ok=True)
# A native master sequence must meet at least the published sampling recipe.
if args.res==3840 and dest.name=='master' and (base/'recipe.json').is_file():
    settings=json.loads((base/'recipe.json').read_bytes()).get(args.shots)
    if settings:
        args.spp=max(args.spp,settings['spp'])
        args.threshold=min(args.threshold,settings['threshold'])
start=time.perf_counter()
def log(*x):print('CUT',round(time.perf_counter()-start,2),*x,flush=True)
def loadpart(name):
    p=base/(name+'.py')
    if p.exists():exec(compile(p.read_bytes(),str(p),'exec'),globals())
D=bpy.data;ctx=bpy.context
engine='SENNA' not in D.objects
rig=D.objects['V8' if engine else 'SENNA']
rig['Demo']=False;rig.update_tag()
def gpu():
    if not args.cpu:
        pref=ctx.preferences.addons['cycles'].preferences
        for backend in ['OPTIX','CUDA','METAL','HIP','ONEAPI']:
            try:
                pref.compute_device_type=backend;pref.refresh_devices()
                if not any(d.type==backend for d in pref.devices):continue
                for d in pref.devices:d.use=d.type==backend
                return backend
            except Exception:pass
    return 'CPU'
device=gpu()
log('using',device,'scene',engine)
def mix(a,b,t):return a+(b-a)*t
def sat(x):return min(1.,max(0.,x))
def step(t,a=0.,b=1.):
    v=sat((t-a)/(b-a))
    return v*v*(3.-2.*v)
def smooth(t):return .3*t+.70*step(t)
def lerp(a,b,t):return Vector(a).lerp(Vector(b),t)
def orbit(p,r,d,z):
    a=radians(d)
    return Vector((p[0]-r*cos(a),p[1]-r*sin(a),z))
origin=Vector((3241.,0.,349.)) if engine else Vector((2371.5,0.,0.))
def point(x):return (Vector(x)-origin)*.001
def aim(ob,at,roll=0):
    ob.rotation_euler=((point(at)-ob.location).to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(roll))).to_euler()
def lens(pos,at,mm,stop=0,focus=None,roll=0,near=.007):
    cam.location=point(pos)
    aim(cam,at,roll)
    c=cam.data
    c.lens=mm;c.clip_start=near
    c.dof.use_dof=bool(stop)
    c.dof.aperture_fstop=stop if stop else 6.
    c.dof.aperture_blades=9
    c.dof.focus_distance=(point(focus if focus is not None else at)-cam.location).length
def pose(**values):
    for k,x in values.items():
        if rig[k]!=x:rig[k]=float(x)
    rig.update_tag()
def marker(tag,position,ob=None):
    marks[tag]=(point(position) if ob is None else (ob,Vector(position)*.001))
def light(label,pos,at,power,w,h,col=(1,1,1),roll=0):
    ob=D.objects.get(label)
    if ob is None:
        l=D.lights.new(label,'AREA')
        ob=D.objects.new(label,l)
        scene.collection.objects.link(ob)
    l=ob.data;l.shape='RECTANGLE';l.energy=power;l.size=w;l.size_y=h;l.color=col
    ob.location=point(pos);aim(ob,at,roll)
    return ob
def atmosphere(mult=.40,world=.35,reflect=.52,floor=.37):
    for ob in scene.objects:
        if ob.type=='LIGHT':
            if ob.name not in orig:orig[ob.name]=ob.data.energy
            ob.data.energy=orig[ob.name]*mult
    for mat in D.materials:
        if not mat.use_nodes or not mat.name.startswith('ST  |  '):continue
        for n in mat.node_tree.nodes:
            if n.type=='EMISSION' and not n.inputs[1].is_linked:
                n.inputs[1].default_value=floor
            if n.label=='Intensity':
                orig.setdefault(mat.name,n.inputs[1].default_value)
                n.inputs[1].default_value=orig[mat.name]*reflect
    for n in scene.world.node_tree.nodes:
        if n.type=='BACKGROUND':n.inputs[1].default_value=world
shots={}
def shot(name,count,stage='00',prep=None,motor=False):
    def register(fun):
        shots[name]=(count,stage,prep,motor,fun)
        return fun
    return register
def noir():
    atmosphere(.21,.11,.34,.18)
    scene.view_settings.exposure=-1.65
def deep():
    atmosphere(.13,.055,.19,.11)
    scene.view_settings.exposure=-1.75
@shot('Link',102,'04',deep)
def linkshot(t):
    a=smooth(t)
    pose(Crank=40+160*t)
    at=lerp((2982,-225,566),(3018,-193,544),a)
    pos=lerp((2610,-399,678),(2408,-272,715),a)
    lens(pos,at,mix(101,91,a),5.6,lerp((2960,-206,568),(2983,-208,552),a),roll=mix(-12,5,a))
    light('Amber cut',(3000,-848,986),(3020,-221,561),57,.75,.105,(1,.52,.255),19)
    light('Soft strip',(2630,-170+710*a,1083),(3020,-222,465),50,.69,.34,(.69,.84,1),-43)
    light('Contours',(3830,-6,1120),(3080,-196,576),148,.84,.4,(.69,.856,1),0)
    light('Focus',(2530,-540,491),(3012,-205,553),9,.36,.29,(.76,.828,1))
    marker('chain',(2956,-206,576))
@shot('Foil',90,'00',deep)
def foil(t):
    u=smooth(t)
    pos=lerp((3988,-1560,1147),(4745,-1810,1272),u)
    at=lerp((4277,-861,1082),(4276,-854,1048),u)
    lens(pos,at,89,4.7,roll=mix(-4,1.6,u))
    light('Soft strip',(3880+850*u,-2030,1680),at,99,.48,1.18,(1,.86,.7),-33)
    light('Contours',(5020,920,2215),(3922,219,799),436,3.,.62,(.60,.735,1),-11)
    light('Amber cut',(3863,-944,2138),at,85,.17,1.42,(1,.80,.57),19)
    light('Contour scan',(4220+174*u,-1788,897-123*u),at,4.2,.178,.675,(1.,.956,.857),-32)
    light('Warm box',(5090,-1904,1640),at,29,1.28,.42,(1.,.847,.738),-15).visible_glossy=False
    marker('senna',(4284,-870,1075))
@shot('Optic',96,'00',deep)
def optic(t):
    u=smooth(t)
    pose(Lights=.06+.94*step(t,.21,.54),Aero=step(t,.28,.93))
    at=lerp((436,-755,413),(402,-709,348),u)
    lens(lerp((13,-1657,620),(-1286,-1068,518),u),at,mix(87,75,u),5.6,lerp((423,-793,440),(255,-694,398),u),roll=mix(7,-1,u))
    light('Soft strip',(-840+1304*u,-2004,1780),at,130,1.36,.46,(.75,.886,1),-35)
    light('Amber cut',(1961,-1700,2000),(213,-643,340),502,3.4,.51,(1,.582,.35),17)
    light('Contours',(-1480,1234,2560),at,533,4.,.57,(.63,.78,1),27)
    marker('lamp',(396,-745,405))
@shot('Seal',96,'00',noir)
def seal(t):
    u=smooth(t)
    at=lerp((1216,-952,319),(1209,-942,322),u)
    lens(lerp((796,-1330,451),(1307,-1610,396),u),at,mix(98,81,u),6.4,roll=mix(14,-5,u))
    light('Soft strip',(1600-620*u,-1800,995),at,44,1.16,.26,(1,.85,.66),35)
    light('Contours',(642,-1789,359),at,32,.82,.46,(.65,.785,1),-23)
    light('Mirror line',(1650-742*u,-1494,126),at,3.0,.059,.55,(.813,.907,1.),27)
    light('Lock key',(1289,-1860,745),at,12,.95,.5,(.858,.923,1.),11).visible_glossy=False
    marker('lock',(1214,-943,319))
loadpart('takes')
loadpart('atelier')
loadpart('circuit')
loadpart('motor')
loadpart('section')
if args.bake:loadpart('keyframes')
loadpart('production')
