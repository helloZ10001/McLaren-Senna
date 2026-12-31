"""Blender in background. Check a saved animation against the camera track.
Run after baking with 'blender -b --disable-autoexec <scene>.blend -P inspect_scene.py'.
"""
from pathlib import Path
import json,bpy,sys,math
from mathutils import Euler,Vector
d=bpy.data
p=Path(d.filepath)
s=bpy.context.scene
cam=s.camera
track=json.loads(p.with_suffix('.json').read_text(encoding='utf8'))
name=p.stem
assert s['Take']==name and cam.name.startswith('P15 · '),(s.name,name,cam.name)
assert (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,len(track),30,1)
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(3840,2160,100)
assert s.render.engine=='CYCLES'
profile=json.loads((Path(__file__).parent/'recipe.json').read_text(encoding='utf8'))[name]
assert s.cycles.samples==profile['spp'] and abs(s.cycles.adaptive_threshold-profile['threshold'])<.000001,(name,s.cycles.samples,s.cycles.adaptive_threshold,profile)
assert s.cycles.use_adaptive_sampling and s.cycles.use_denoising and s.cycles.denoising_input_passes=='RGB_ALBEDO_NORMAL'
rig=d.objects.get('SENNA') or d.objects['V8']
assert not rig['Demo']
def near(x,y,tol=.0001):
    assert abs(x-y)<tol,(name,i,x,y)
def turn(p,q):
    return math.sqrt(sum((p[i][j]-q[i][j])**2 for i in range(3) for j in range(3)))
samples=range(len(track)) if '--every' in sys.argv else sorted({round(k*(len(track)-1)/6) for k in range(7)})
def val(k):return float(rig[k])
for i in samples:
    s.frame_set(i+1)
    ref=track[str(i)]
    m=cam.matrix_world
    near((m.translation-Vector(ref['eye'])).length,0,.000015)
    near(turn(m.to_3x3(),Euler(ref['target']).to_matrix()),0,.000025)
    near(cam.data.lens,ref['lens'])
    near(cam.data.dof.focus_distance,ref['focus'],.000025)
    t=i/(len(track)-1)
    if name=='Link':near(val('Crank'),40+160*t)
    if name=='Window':near(val('Crank'),270+720*t,.001)
    if name=='ValveTrain':near(val('Crank'),720*i/len(track))
    if name=='Disc':near(val('Roll'),910*i/len(track))
    if name=='Bores':near(val('Crank'),540*i/len(track))
    if name=='CylinderHead':near(val('Crank'),540+450*i/len(track),.001)
    if name in ('Spread','Return'):
        values=json.loads((Path(__file__).parent/'Data/camera_v8.json').read_text())
        near(val('Spread'),values[i+(172 if name=='Return' else 0)]['spread'])
    if name=='Rim' and .49<t<.6:
        near(d.objects['Assembly · Tyre.F.L'].delta_location.y,-1.820)
        near(d.objects['Assembly · Alloy.F.L'].delta_location.y,-1.150)
    if name=='Section':
        def smooth(a,b):
            k=max(0.,min(1.,(t-a)/(b-a)))
            return k*k*(3.-2.*k)
        plane=-1091+735*smooth(.022,.392)+356*smooth(.452,.86)
        near((cam.location.y+cam.data.clip_start)*1000.,plane,.002)
    if name in ('Grid','Chase','Pass'):
        assert s.render.use_motion_blur
        if i!=0:assert val('Roll')>prev,(name,i,prev,val('Roll'))
        prev=val('Roll')
    assert all(math.isfinite(x) for x in cam.location)
print('VERIFIED',name,len(track),'frames',len(samples),'samples',s.render.engine,'rig',rig.name,flush=True)

