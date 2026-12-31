"""Sample the motion of all V8 parts in both delivery formats.

Run Blender in background mode with the stand-alone V8 .blend loaded.
The triangle counts reflect the exported file. Agreement between two
formats does not imply corresponding dimensional accuracy of the model.
"""
from pathlib import Path
import sys,numpy as np,bpy,math,json,argparse
from mathutils import Matrix,Vector,Quaternion
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from portable import read_glb
if not bpy.app.background:raise RuntimeError('Run Blender with -b')
cli=argparse.ArgumentParser()
cli.add_argument('glb',type=Path)
cli.add_argument('--frames',default='1,47,89,123,175,217,305,433,525,577')
cli.add_argument('--viewer',type=Path,nargs='*',default=[])
op=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
src,bitmap=read_glb(op.glb)
scene=next(s for s in bpy.data.scenes if s.name.startswith('00'))
bpy.context.window.scene=scene
controller=bpy.data.objects['V8']
assert len(bpy.data.scenes)==2
car={o.name:o for o in scene.objects if o.type in ('MESH','FONT')}
assert len(car)==3499
angles=bpy.data.objects['V8 · 手动和演示切换']
nodes=src['nodes']
assert len(src['animations'])==1
assert {n['name'] for n in nodes if 'mesh' in n}==set(car)
def access(i):
    a=src['accessors'][i];b=src['bufferViews'][a['bufferView']]
    n={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
    assert a['componentType']==5126
    return np.frombuffer(bitmap,count=a['count']*n,dtype='<f4',
        offset=b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
clip=src['animations'][0]
motion=[]
for c in clip['channels']:
    target=c['target'];s=clip['samplers'][c['sampler']]
    motion.append((target['node'],target['path'],access(s['input']).ravel(),access(s['output'])))
assert all(t[0]==0 and t[-1]==24 and np.all(t[1:]>t[:-1]) for _,_,t,_ in motion)
def frame_glb(t):
    channels={}
    for j,k,clock,samples in motion:
        i=min(len(clock)-2,max(0,round(t*(len(clock)-1)/24-.5)))
        u=min(1.,max(0.,(t-clock[i])/(clock[i+1]-clock[i])))
        a,b=samples[i:i+2]
        if k=='rotation':
            qa=Quaternion((a[3],*a[:3]));qb=Quaternion((b[3],*b[:3]))
            q=qa.slerp(qb,float(u))
            v=(*q[1:],q[0])
        else:v=a+(b-a)*u
        channels[j,k]=v
    out={}
    def visit(j,parent):
        n=nodes[j]
        def attr(k,d):return channels.get((j,k),n.get(k,d))
        x,y,z,w=attr('rotation',(0.,0.,0.,1.))
        a=Matrix.LocRotScale(Vector(attr('translation',(0,0,0))),Quaternion((w,x,y,z)).normalized(),Vector(attr('scale',(1,1,1))))
        world=parent@a
        if 'mesh' in n:
            assert n['extras']['unit']==car[n['name']]['Unit']
            primitive=src['meshes'][n['mesh']]['primitives'][0]
            xyz=access(primitive['attributes']['POSITION'])
            m=np.array(world)
            pts=(xyz@m[:3,:3].T+m[:3,3])*1000.
            out[n['name']]=np.array([pts.min(0),pts.max(0)])
        for i in n.get('children',[]):visit(i,world)
    for root in src['scenes'][0]['nodes']:visit(root,Matrix.Identity(4))
    return out
def compare(ref,lim):
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    worst=[]
    for name,box in ref.items():
        ob=car[name]
        ev=ob.evaluated_get(graph)
        mesh=ev.data if ob.type=='MESH' else ev.to_mesh()
        pts=np.empty((len(mesh.vertices),3),dtype='f')
        mesh.vertices.foreach_get('co',pts.ravel())
        m=np.asarray(ev.matrix_world)
        data=(pts@m[:3,:3].T+m[:3,3])[:,[0,2,1]]*[1000.,1000.,-1000.]
        if ob.type!='MESH':ev.to_mesh_clear()
        out=np.array([data.min(0),data.max(0)])
        worst.append((float(np.abs(out-box).max()),name))
    worst.sort(reverse=True)
    print(len(ref),'objects, maximum difference',round(worst[0][0],6),'mm',worst[0][1],flush=True)
    assert worst[0][0]<lim,worst[:8]
def exercise():
    controller['Demo']=True;controller.update_tag()
    request=range(1,578) if op.frames=='all' else (int(s) for s in op.frames.split(',') if s)
    for f in request:
        if not 1<=f<=577:raise ValueError('Choose frames in [1,577]')
        scene.frame_set(f)
        assert abs(angles['Crank']-(f-1)*5.)<.001
        print('Frame',f,'Crank',angles['Crank'],'Spread',round(angles['Spread'],4),end=' · ')
        compare(frame_glb((f-1)/24),.012 if f%2 else .24)
    # Optional 1:1 comparison against assembled or exploded full-resolution
    # engine exports at the default ride height. The car datum differs.
    for path in op.viewer:
        doc,_=read_glb(path)
        pose=doc['asset']['extras']['sennaPose'];v=pose['controls']
        assert v['Race']==0 and v['Explode']==0 and 'V8Spread' in pose
        controller['Demo']=False;controller['Spread']=float(pose['V8Spread'])
        controller['Crank']=float(v['Crank']);controller.update_tag()
        ref={}
        for n in doc['nodes']:
            if 'mesh' not in n:continue
            p=doc['meshes'][n['mesh']]['primitives'][0]
            a=doc['accessors'][p['attributes']['POSITION']]
            ref[n['name']]=(np.array([a['min'],a['max']])+n['translation'])*1000.-[869.5,349.,0.]
        print(path.name,'crank',round(v['Crank'],3),'spread',pose['V8Spread'],end=' · ')
        compare(ref,.26)
    print('Motion check complete',flush=True)
exercise()

