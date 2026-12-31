"""P15 | McLaren Senna. Build in a fresh Blender background process.
blender -b --factory-startup --python-exit-code 1 -P build.py -- --out ../ --save
Coordinates in the construction files are in millimetres, from the nose.
The delivered asset is in metres, centred in plan with the contact patch at Z=0.
"""
import sys, os, argparse, time, json, math, random, functools
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion as Q, Euler
from math import pi, sin, cos, sqrt, exp, atan2, acos, tan, radians as rad, degrees as deg, tau, floor, ceil, hypot, copysign
from contextlib import contextmanager
T0=time.perf_counter()
HERE=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--out',type=Path,default=HERE.parent)
parser.add_argument('--save',action='store_true')
parser.add_argument('--glb',action='store_true')
parser.add_argument('--occlusion',action='store_true')
parser.add_argument('--lite',action='store_true')
parser.add_argument('--web-roll',action='store_true',help='Export unloaded tyres for the rolling-contact solver in the offline viewer. Requires --glb. Add --lite for a smaller web file.')
parser.add_argument('--draft',action='store_true')
parser.add_argument('--parts',default='all')
parser.add_argument('--res',type=int,default=1200)
parser.add_argument('--spp',type=int,default=12)
parser.add_argument('--cpu',action='store_true')
parser.add_argument('--views',default='')
parser.add_argument('--pose',type=float,default=0.0)
parser.add_argument('--paint',default='mira')
parser.add_argument('--look',default='studio')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if args.web_roll and not args.glb:parser.error('--web-roll requires --glb')
OUT=args.out.resolve()
OUT.mkdir(exist_ok=True,parents=True)
LITE=args.lite
DRAFT=args.draft
HD=not (LITE or DRAFT)
def detail(high,light=None,preview=None):
    return high if HD else ((preview if preview!=None else light) if DRAFT and preview!=None else light) if light!=None else max(2,round(high*(.45 if DRAFT else .58)))
def log(*words): print(f'P15 {time.perf_counter()-T0:6.1f}',*words,flush=True)
def run(name):
    p=HERE/(name+'.py')
    log(name)
    exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),globals())

if not bpy.app.background:
    raise RuntimeError('Use Blender in background mode. This build starts in an empty file.')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='METERS'
bpy.context.preferences.filepaths.save_version=0
random.seed(15)
for script in ['geo','materials','control','fairing','marks','service']:
    run(script)
for script in ['wheels','nose','flanks','canopy','rear','wing','cabin','mechanical','finishing']:
    if (HERE/(script+'.py')).exists() and (args.parts=='all' or script in args.parts.split(',')):
        with section(script):
            run(script)
run('assembly')
run('suspension')
log('Car objects',len(bpy.data.objects),'base faces',sum(len(m.polygons) for m in bpy.data.meshes))
if (HERE/'studio.py').exists(): run('studio')
if (HERE/'finish.py').exists(): run('finish')
log('Done')
