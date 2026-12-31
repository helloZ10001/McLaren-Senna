"""Extract the 3,499 engine parts of the delivered GLB into a standalone animation.

No third-party geometry, web runtime or Blender installation is needed. An
unchanged copy of every selected mesh and vertex attribute is used. Each part
is placed below the service group and original pivot chain it belongs to.
"""
from pathlib import Path
from collections import defaultdict
from copy import deepcopy
import argparse,struct,json,sys
import numpy as np
from layout import factor

ROOTS={'M840TR','V8 internals'}
HERE=Path(__file__).resolve().parent

def read_glb(file):
    with file.open('rb') as f:
        magic,v,size,n,kind=struct.unpack('<4sIIII',f.read(20))
        if magic!=b'glTF' or v!=2 or size!=file.stat().st_size or kind!=0x4e4f534a:
            raise ValueError('Use the supplied GLB 2.0 file')
        src=json.loads(f.read(n))
        n,kind=struct.unpack('<II',f.read(8))
        if kind!=0x004e4942:raise ValueError('Missing BIN')
        blob=f.read(n)
        assert len(blob)==n
    return src,blob

def save(dst,doc,blob):
    doc['buffers']=[{'byteLength':len(blob)}]
    data=json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8')
    data+=b' '*(-len(data)%4)
    blob+=b'\0'*(-len(blob)%4)
    dst.parent.mkdir(parents=True,exist_ok=True)
    with dst.open('wb') as f:
        f.write(struct.pack('<4sIIII',b'glTF',2,28+len(data)+len(blob),len(data),0x4e4f534a))
        f.write(data);f.write(struct.pack('<II',len(blob),0x004e4942));f.write(blob)

def extract(origin,dst,groups):
    if dst.resolve()==origin.resolve() or dst.suffix.lower()!='.glb':
        raise ValueError('Choose a separate output GLB')
    source,bin0=read_glb(origin)
    src=source['nodes']
    lookup={o['name']:i for i,o in enumerate(src)}
    owner={i:j for j,o in enumerate(src) for i in o.get('children',[])}
    names={n for g in groups.values() for n in g['objects']}
    assert names=={n['name'] for n in src if n.get('extras',{}).get('part') in ('engine','internals')}
    active={'name':'M840TR  |  24 s · Service study','channels':[],'samplers':[]}
    doc={'asset':{'version':'2.0','generator':'P15 · twin turbo V8 study'},
         'scene':0,'scenes':[{'name':'McLaren Senna · M840TR','nodes':[0]}],
         'nodes':[{'name':'M840TR','children':[]}],'meshes':[],'animations':[active],
         'materials':[],'bufferViews':[],'accessors':[]}
    data=bytearray()
    def append(key,obj):
        seq=doc[key];seq.append(obj)
        return len(seq)-1
    def node(parent,obj):
        doc['nodes'][parent].setdefault('children',[]).append(len(doc['nodes']))
        return append('nodes',obj)
    def view_of(n):
        d=source['bufferViews'][n]
        k=d.get('byteOffset',0)
        return memoryview(bin0)[k:k+d['byteLength']]
    def put_bytes(raw,base=None):
        data.extend(b'\0'*(-len(data)%4))
        book=dict(base or {},buffer=0,byteOffset=len(data),byteLength=len(raw))
        data.extend(raw)
        return append('bufferViews',book)
    copied={};accounts={};paints={};users=defaultdict(list)
    def copy_view(old):
        if old not in copied:
            copied[old]=put_bytes(view_of(old),source['bufferViews'][old])
        return copied[old]
    def copy_acc(old):
        if old not in accounts:
            rec=deepcopy(source['accessors'][old])
            rec['bufferView']=copy_view(rec['bufferView'])
            accounts[old]=append('accessors',rec)
        return accounts[old]
    def paint(old):
        if old not in paints:paints[old]=append('materials',deepcopy(source['materials'][old]))
        return paints[old]
    for k in ('images','samplers','textures'):
        if k in source:doc[k]=deepcopy(source[k])
    for d in doc.get('images',[]):
        d['bufferView']=copy_view(d['bufferView'])
    def surface(idx,slot,parent):
        obj=deepcopy(src[idx])
        assert 'children' not in obj
        mesh=deepcopy(source['meshes'][obj['mesh']])
        for prim in mesh['primitives']:
            prim['indices']=copy_acc(prim['indices'])
            prim['material']=paint(prim['material'])
            prim['attributes']={k:copy_acc(v) for k,v in prim['attributes'].items()}
        obj['extras']['unit']=slot
        obj['mesh']=append('meshes',mesh)
        return node(parent,obj)
    def values(x,t,timer=False):
        x=np.ascontiguousarray(x,dtype='<f4')
        assert np.isfinite(x).all()
        rec={'bufferView':put_bytes(x.tobytes()),'count':len(x),'type':t,'componentType':5126}
        if timer:rec.update(min=[float(x[0])],max=[float(x[-1])])
        return append('accessors',rec)
    def animate(targets,field,t,out):
        sampler=len(active['samplers'])
        active['samplers'].append({'input':t,'output':out,'interpolation':'LINEAR'})
        for dst_idx in targets:
            active['channels'].append({'sampler':sampler,'target':{'node':dst_idx,'path':field}})
    # Frame 1 is time 0, with a matching sample at 24 s. The still intervals
    # at full extension leave time to inspect a complete four-stroke cycle.
    instants=np.linspace(0.,24.,577)
    blend=np.clip(np.minimum(instants-1.,23.-instants)/8.,0,1)
    stage_time=values(instants,'SCALAR',True)
    for slot,g in groups.items():
        base=node(0,{'name':slot+'  |  '+g['label'],'extras':{'unit':slot,'count':len(g['objects'])}})
        ax,ay,az=g['origin']
        centre=np.array([ax,az,-ay])*.001
        doc['nodes'][base]['translation']=centre.tolist()
        datum=node(base,{'name':'Datum · '+slot,'translation':(-centre).tolist()})
        if any(g['offset']):
            x,y,z=g['offset']
            path=centre+np.asarray([factor(g,t) for t in blend])[:,None]*np.array([[x,z,-y]])*.001
            animate([base],'translation',stage_time,values(path,'VEC3'))
        # A sprocket and its camshaft share rotation but separate physically.
        # Clone the pivot once per carrier, mapping both to the same sampler.
        pivots={}
        def branch(old):
            if src[old]['name'] in ROOTS:return datum
            if old not in pivots:
                parent=branch(owner[old])
                obj={k:deepcopy(v) for k,v in src[old].items() if k not in ('children','extras')}
                assert 'mesh' not in obj
                obj['name']+=' · '+slot
                pivots[old]=node(parent,obj);users[old].append(pivots[old])
            return pivots[old]
        for name in g['objects']:
            index=lookup[name]
            surface(index,slot,branch(owner[index]))


    def array(a):
        d=source['accessors'][a]
        assert d['componentType']==5126 and d['type'] in ('SCALAR','VEC3','VEC4')
        return np.frombuffer(view_of(d['bufferView']),dtype='<f4',offset=d.get('byteOffset',0)).reshape(d['count'],-1)
    clip=next(a for a in source['animations'] if '720 degrees' in a['name'])
    assert {v['target']['node'] for v in clip['channels']}<=users.keys()
    clock=None
    output={(src[c['target']['node']]['name'],c['target']['path']):clip['samplers'][c['sampler']]['output'] for c in clip['channels']}
    for ch in clip['channels']:
        old=ch['target']['node'];field=ch['target']['path']
        s=clip['samplers'][ch['sampler']]
        a=array(s['input']).ravel()
        assert len(a)==361 and abs(a[0])<1e-6 and abs(a[-1]-6)<1e-6
        if clock is None:clock=values(np.arange(1441)/60.,'SCALAR',True)
        v=array(s['output'])
        # Preserve shortest-path rotations across the loop seam, including
        # the sign change after each 360-degree turn of a camshaft.
        parts=[v]
        name=src[old]['name']
        for n in (1,2,3):
            # Two crank revolutions advance a chain by 32 pitches. After
            # 720 degrees the chain looks the same but each *individual*
            # pin has another index. Continue on the next matching path.
            seq=v
            if name.startswith('Timing.'):
                side,i=name.rsplit('.',1)
                shifted=f'{side}.{(int(i)+32*n)%116:03}'
                seq=array(output[shifted,field])
            if field=='rotation' and parts[-1][-1]@seq[0]<0:seq=-seq
            assert np.allclose(parts[-1][-1],seq[0],atol=1.e-5),(name,field)
            parts.append(seq[1:])
        full=np.concatenate(parts)
        if field=='rotation':
            assert np.max(np.abs(np.linalg.norm(full,axis=1)-1))<.0001
        animate(users[old],field,clock,values(full,'VEC4' if field=='rotation' else 'VEC3'))
    used=set()
    for mat in doc['materials']:used.update(mat.get('extensions',{}))
    if used:doc['extensionsUsed']=sorted(used)
    assert len(doc['meshes'])==len(names)
    save(dst,doc,data)
    tris=sum(doc['accessors'][prim['indices']]['count']//3 for mesh in doc['meshes'] for prim in mesh['primitives'])
    print(dst.name,len(names),'parts,',tris,'triangles,',len(groups),'groups,',len(active['channels']),'channels,',
          len(doc['materials']),'materials,',round(dst.stat().st_size/2**20,2),'MiB')

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('source',type=Path)
    cli.add_argument('dest',type=Path)
    cli.add_argument('--groups',type=Path,default=HERE/'groups.json')
    a=cli.parse_args()
    extract(a.source,a.dest,json.loads(a.groups.read_text(encoding='utf8')))

