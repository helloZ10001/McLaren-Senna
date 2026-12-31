"""Verify the loaded native asset against a GLB and index every visual part.

Run in Blender background mode with the matching .blend loaded. Nothing is
written to the Blender file. Authoring units in the CSV are millimetres.
"""
import sys, csv, argparse, json, struct, collections, math
from pathlib import Path
import bpy
import numpy as np
if not bpy.app.background:
    raise RuntimeError('Use a Blender background process.')
ap=argparse.ArgumentParser()
ap.add_argument('--glb',type=Path,required=True)
ap.add_argument('--out',type=Path,required=True)
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
data=bpy.data
root=data.objects['SENNA']
main=next(s for s in data.scenes if s.name.startswith('00'))
bpy.context.window.scene=main
main.frame_set(1)
with args.glb.open('rb') as f:
    magic,version,size,n,tag=struct.unpack('<4sIIII',f.read(20))
    assert magic==b'glTF' and version==2 and size==args.glb.stat().st_size and tag==0x4E4F534A
    glb=json.loads(f.read(n).decode('utf-8'))
labels={'wheel':'车轮与制动','chassis':'底盘与悬架','nose':'车头','wing':'尾翼','engine':'动力总成',
         'tail':'车尾','cockpit':'驾驶舱','hatch':'检修与加注','structure':'车体结构','canopy':'座舱外壳',
         'internals':'发动机内构','door':'车门','flank':'车身侧面','floor':'车底'}
records={n['name']:n for n in glb['nodes'] if 'mesh' in n}
assert len(records)==len(glb['meshes'])
actual={o.name for o in main.objects if o.parent and o.type in ('MESH','FONT')}
assert actual==records.keys(),(sorted(actual-records.keys())[:12],sorted(records.keys()-actual)[:12])
assert all(im.packed_file for im in data.images if im.source=='FILE')
assert len(glb['animations'])==8
def pose(value):
    root['Demo']=False
    for k in ('Door.L','Door.R'):root[k]=float(value)
    for k in ('Aero','Airbrake','Race','Display','Steer','Roll','Crank','Explode','FrontService','OilService','Coolant','Fuel'):root[k]=0.
    root.update_tag()
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()
def bounds(o,g):
    ev=o.evaluated_get(g)
    m=ev.data if o.type=='MESH' else ev.to_mesh()
    assert m.materials and m.polygons and m.vertices,o.name
    pts=np.empty((len(m.vertices),3),dtype='f')
    m.vertices.foreach_get('co',pts.ravel())
    mat=np.array(ev.matrix_world)
    xyz=(pts@mat[:3,:3].T+mat[:3,3])*1000.+[2371.5,0.,0.]
    assert np.isfinite(xyz).all(),o.name
    b=(xyz.min(0),xyz.max(0),len(m.vertices),len(m.polygons),len(m.loops)-2*len(m.polygons))
    if o.type!='MESH':ev.to_mesh_clear()
    return b
def run():
    g=pose(0)
    entries=[]
    category=collections.Counter()
    tri=0;tv=tf=tt=0
    car=[]
    for name,node in records.items():
        o=data.objects[name]
        cat=labels[node['extras']['part']]
        category[cat]+=1
        low,high,v,f,t=bounds(o,g)
        car.append((low,high));tv+=v;tf+=f;tt+=t
        prim=glb['meshes'][node['mesh']]['primitives']
        count=sum(glb['accessors'][p['indices']]['count']//3 for p in prim)
        tri+=count
        c=(low+high)*.5;sz=high-low
        assert count and t and count<=t,name
        label=node['extras']['collection']
        entries.append([cat,name,label,o.parent.name,o.active_material.name,count]+[round(float(i),2) for i in (*c,*sz)])
    def envelope(bounds):
        return np.max([q[1] for q in bounds],0)-np.min([q[0] for q in bounds],0)
    closed=envelope(car)
    g=pose(1)
    opened=envelope([bounds(data.objects[n],g)[:2] for n in records])
    pose(0)
    print('Closed / open extents in millimetres:',closed.round(3),opened.round(3))
    assert np.max(abs(closed-[4743,2153,1228]))<.25
    assert np.max(abs(opened-[4743,2893,1817]))<.25
    print(len(records),'parts,',tri,'glTF triangles.',tv,tf,tt,'evaluated native vertices / faces / triangles.')
    print(len(data.scenes),'scenes,',len(glb['materials']),'portable materials,',len(glb['animations']),'clips.')
    print(dict(category))
    all_drivers=[]
    for obj in list(data.objects)+list(data.materials)+[m.node_tree for m in data.materials if m.node_tree]+list(data.cameras):
        if not obj.animation_data:continue
        all_drivers+=list(obj.animation_data.drivers)
    errors=[(f.data_path,f.driver.expression) for f in all_drivers if not f.is_valid or not f.driver.is_valid or not f.driver.is_simple_expression]
    print('Native drivers:',len(all_drivers),'invalid or non-simple:',len(errors),errors[:4])
    assert not errors
    print('Directory written to',args.out)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['分类','Blender 对象名称','集合','直接父对象','材质','GLB 三角面数','包围盒中心 X (mm)','包围盒中心 Y (mm)','包围盒中心 Z (mm)','纵向长度 (mm)','横向宽度 (mm)','竖向高度 (mm)'])
        w.writerows(sorted(entries))
run()
