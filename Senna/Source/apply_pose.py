"""Read a local showroom GLB's pose into a new copy of the editable Senna rig.
blender -b --disable-autoexec ../McLaren_Senna.blend --python-exit-code 1 -P apply_pose.py -- --from exported.glb --out ../Rebuild/Pose.blend
"""
import bpy, json, struct, sys, argparse, math
from pathlib import Path

def read_pose(p,powertrain=False):
    # Only read the JSON chunk. No paths, drivers or code come from the snapshot.
    with p.open('rb') as f:
        magic,v,length,n,section=struct.unpack('<4sIIII',f.read(20))
        if magic!=b'glTF' or v!=2 or section!=0x4E4F534A or n>64*1024*1024 or n+20>length:
            raise ValueError('Expected a GLB 2.0 exported by the Senna viewer')
        pose=json.loads(f.read(n))['asset']['extras']['sennaPose']
    if pose.get('version')!=1:raise ValueError('Unknown snapshot version')
    result={}
    limits={'Door.L':(0,1),'Door.R':(0,1),'Steer':(-1,1),'Roll':(-7200,7200),
        'Crank':(0,7200),'Aero':(0,1),'Airbrake':(0,1),'Explode':(0,1),
        'Race':(0,1),'Display':(0,1),'Fuel':(0,1),'Coolant':(0,1),
        'FrontService':(0,1),'OilService':(0,1)}
    for k,(lo,hi) in limits.items():
        x=pose['controls'][k]
        if type(x) not in (float,int) or not math.isfinite(x) or not lo<=x<=hi:
            raise ValueError('Invalid value for '+k)
        result[k]=float(x)
    if type(pose['finish'])!=int or not 0<=pose['finish']<=5:raise ValueError('Invalid paint index')
    if type(pose['lamps'])!=bool:raise ValueError('Invalid lights')
    if powertrain:
        pct=pose.get('V8Spread',0)
        if type(pct) not in (float,int) or not math.isfinite(pct) or not 0<=pct<=1:
            raise ValueError('Invalid V8 spread')
        return {'Demo':False,'Spread':float(pct),'Crank':result['Crank']}
    result['Finish']=pose['finish']
    result['Lights']=float(pose['lamps'])
    result['Demo']=False
    return result

def apply(p):
    powertrain='SENNA' not in bpy.data.objects and 'V8' in bpy.data.objects
    values=read_pose(p,powertrain)
    root=bpy.data.objects['V8' if powertrain else 'SENNA']
    if not all(k in root for k in values):
        raise ValueError('Load the supplied Senna Blender file first')
    for k,v in values.items():root[k]=v
    root.update_tag()
    bpy.context.view_layer.update()
    print('Loaded static control settings',dict(values),flush=True)
    return root

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--from',dest='src',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    a=cli.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    dest=a.out.resolve()
    if not bpy.app.background:raise RuntimeError('Use the Blender command line in background mode.')
    if dest.suffix.lower()!='.blend' or dest in (Path(bpy.data.filepath).resolve(),a.src.resolve()):
        raise ValueError('Choose a separate .blend file for the posed copy')
    apply(a.src)
    dest.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

if __name__=='__main__':main()

