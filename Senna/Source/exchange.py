"""Write a self contained, Y-up glTF asset. Layout uses public glTF 2.0 types,
no external exporter, scripts, fonts, texture files or compression plug-ins.
Model exports preserve per-piece pivots. Viewer exports share material batches.
"""
import struct,zlib
from collections import defaultdict

def gl_axis(v):return [float(v[0]),float(v[2]),-float(v[1])]
def gl_coords(a):return a[:,(0,2,1)]*np.array([1.,1.,-1.],dtype='f')
def fabric_png():
    n=TWILL.size[0]
    data=np.zeros(n*n*4,dtype=np.float32)
    TWILL.pixels.foreach_get(data)
    color=data.reshape(n,n,4)[::-1,:,:3]
    # Encode the linear reflectance as an sRGB albedo image for glTF.
    color=np.where(color<=.0031308,12.92*color,1.055*color**(1/2.4)-.055)
    if LITE:
        color=color.reshape(n//2,2,n//2,2,3).mean((1,3))
        n//=2
    p=(color*255+.5).clip(0,255).astype('uint8')
    def block(k,b):
        return struct.pack('>I',len(b))+k+b+struct.pack('>I',zlib.crc32(k+b))
    return b'\x89PNG\r\n\x1a\n'+block(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+block(b'IDAT',zlib.compress(b''.join(b'\x00'+r.tobytes() for r in p),7))+block(b'IEND',b'')

class BinaryScene:
    def __init__(self):
        self.raw=bytearray()
        self.root={'asset':{'version':'2.0','generator':'P15 / Parametric road car · Blender + NumPy'},
            'scene':0,'scenes':[{'name':'McLaren Senna • P15','nodes':[0]}],
            'nodes':[],'meshes':[],'accessors':[],'buffers':[],'bufferViews':[],'materials':[]}
        self.mi={}
        self.ext=set()
        self.triangles=self.vertices=0
        self.driver=[]
        self.axes={}
        self.textured=False
    def push(self,table,x):
        tab=self.root.setdefault(table,[])
        tab.append(x)
        return len(tab)-1
    def data(self,blob,target=None,stride=None):
        self.raw.extend(b'\0'*(-len(self.raw)%4))
        d={'buffer':0,'byteOffset':len(self.raw),'byteLength':len(blob)}
        if target:d['target']=target
        if stride:d['byteStride']=stride
        self.raw.extend(blob)
        return self.push('bufferViews',d)
    def accessor(self,a,kind,target=None,bounds=False,normed=False):
        a=np.ascontiguousarray(a)
        code={np.dtype('f4'):5126,np.dtype('u1'):5121,np.dtype('u2'):5123,np.dtype('u4'):5125}[a.dtype]
        ac={'bufferView':self.data(a.tobytes(),target),'componentType':code,'count':len(a),'type':kind}
        if bounds:
            ac['min']=np.atleast_1d(a.min(axis=0)).tolist()
            ac['max']=np.atleast_1d(a.max(axis=0)).tolist()
        if normed:ac['normalized']=True
        return self.push('accessors',ac)
    def shaderID(self,m):
        if m.name in self.mi:return self.mi[m.name]
        base=shader(m)
        color=[min(1,max(0,float(f))) for f in m.diffuse_color]
        pbr={'baseColorFactor':color,'metallicFactor':float(m.metallic),'roughnessFactor':float(m.roughness)}
        md={'name':m.name,'pbrMetallicRoughness':pbr,'doubleSided':True}
        extras={'code':m.name[:3]}
        coating=base.inputs['Coat Weight'].default_value
        if coating>0.01:
            md['extensions']={'KHR_materials_clearcoat':{'clearcoatFactor':float(coating),'clearcoatRoughnessFactor':float(base.inputs['Coat Roughness'].default_value)}}
            self.ext.add('KHR_materials_clearcoat')
        if m.get('coachwork'):extras['paint']=True
        if m.get('accent'):extras['accent']=True
        if 'glazing' in m:
            extras['glazing']=float(m['glazing'])
            md['alphaMode']='BLEND'
            pbr.update(baseColorFactor=[.031,.060,.083,min(.58,m['glazing']*.81+.075)],roughnessFactor=.092,metallicFactor=.37)
            md['doubleSided']=True
        if m.get('twill'):
            if not self.textured:
                self.textured=True
                self.root['images']=[{'name':'Carbon fibre | 2×2 twill','mimeType':'image/png','bufferView':self.data(fabric_png())}]
                self.root['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}]
                self.root['textures']=[{'sampler':0,'source':0}]
            pbr.update(baseColorTexture={'index':0},baseColorFactor=[1.,1.,1.,1.])
            extras['carbon']=True
        if m.get('luminance',0):
            power=m['luminance']
            md['emissiveFactor']=[f*min(1.0,power) for f in color[:3]]
            if power>1.0:
                md.setdefault('extensions',{})['KHR_materials_emissive_strength']={'emissiveStrength':float(power)}
                self.ext.add('KHR_materials_emissive_strength')
            extras['power']=power
        md['extras']=extras
        ID=self.push('materials',md);self.mi[m.name]=ID
        return ID
    def addnode(self,d,parent=None):
        idx=self.push('nodes',d)
        if parent is not None:self.root['nodes'][parent].setdefault('children',[]).append(idx)
        return idx
    def pivots(self):
        for name,ob in ROOTS.items():
            nm={'name':name,'translation':gl_axis(ob.location)}
            ex={'mount':name}
            if name in MOUNTS:
                key,delta=MOUNTS[name]
                ex.update(assembly=key,offset=gl_axis(delta))
            for k in ob.keys():
                if ' · axis ' not in k:continue
                key,axis=k.split(' · axis ')
                ax=ob.rotation_axis_angle[1:] if ob.rotation_mode=='AXIS_ANGLE' else (X,Y,Z)[int(axis)]
                ex.update(control=key,vector=gl_axis(norm(ax)),angle=float(ob[k]))
                self.driver.append((name,ex))
            if name==ROOT:ex.update(car='McLaren Senna',series='P15',scale='m',nose='-X',wheelbase=2.67)
            if name in STEERING:ex['rack']=STEERING[name]
            ride=RIDE.get(name,{})
            if 'basis' in ride:
                q=ride['basis']
                nm['rotation']=gl_axis((q.x,q.y,q.z))+[float(q.w)]
            elif ride:
                if 'curve' in ride:nm['rotation']=ride['curve'][0]
                ex['ride']={k:(gl_axis(v) if k=='axis' else v) for k,v in ride.items()}
            cfg=globals().get('MOTIONS',{}).get(name)
            if cfg:
                attribute,values=motion_sample(cfg,0.)
                nm[attribute]=values
                if cfg[0]=='chain':nm['rotation']=chain_sample(cfg,0.,True)[1]
                if cfg[0]=='springs':
                    q=ob.rotation_euler.to_quaternion()
                    nm['rotation']=gl_axis((q.x,q.y,q.z))+[float(q.w)]
                ex['mechanism']=cfg[0]
            nm['extras']=ex
            self.axes[name]=self.addnode(nm,self.axes[ob.parent.name] if ob.parent else None)
    def surface(self,tag,category,parent,material,collection,p,n,indices,origin,uv=None,ao=None,pieces=None):
        if len(indices)==0:return
        self.triangles+=len(indices)//3;self.vertices+=len(p)
        a={'POSITION':self.accessor(gl_coords(p).astype('f'),'VEC3',34962,True),
           'NORMAL':self.accessor(gl_coords(n).astype('f'),'VEC3',34962)}
        if uv is not None:a['TEXCOORD_0']=self.accessor(uv.astype('f'),'VEC2',34962)
        if ao is not None:
            col=np.ones((len(ao),4),dtype=np.uint8)*255
            col[:,:3]=(np.asarray(ao).clip(0,1)[:,None]*255+.5).astype('u1')
            a['COLOR_0']=self.accessor(col,'VEC4',34962,normed=True)
        mat=self.shaderID(material)
        ind=self.accessor(indices.astype('u2' if len(p)<65536 else 'u4'),'SCALAR',34963)
        mesh_id=self.push('meshes',{'name':tag,'primitives':[{'attributes':a,'material':mat,'indices':ind}]})
        obj={'name':tag,'mesh':mesh_id,'extras':{'part':category,'collection':collection}}
        if pieces:obj['extras']['pieces']=pieces
        if args.web_roll and collection.startswith('Tyre.') and material.name.startswith(('R01','R02')):
            obj['extras']['contact']=[.319,327.05] if '.F.' in collection else [.340,348.5]
        if origin is not None:obj['translation']=gl_axis(origin)
        self.addnode(obj,self.axes[parent])
    @staticmethod
    def joint_q(data):
        _,a,b=data
        return [sin(b/2)*cos(a/2),sin(a/2)*cos(b/2),-sin(a/2)*sin(b/2),cos(a/2)*cos(b/2)]
    def clip(self,name,controls):
        channels=[];samplers=[];times={}
        for nm,ext in self.driver:
            if ext['control'] not in controls:continue
            curve=controls[ext['control']]
            ts,vals=zip(*curve)
            if ts not in times:times[ts]=self.accessor(np.array(ts,dtype='f'),'SCALAR',bounds=True)
            quat=[]
            for q in vals:
                h=q*ext['angle']*.5
                quat.append([*(v*sin(h) for v in ext['vector']),cos(h)])
            qids=self.accessor(np.array(quat,dtype='f'),'VEC4')
            channels.append({'sampler':len(samplers),'target':{'node':self.axes[nm],'path':'rotation'}})
            samplers.append({'input':times[ts],'output':qids,'interpolation':'LINEAR'})
        if 'Steer' in controls:
            ts,vals=zip(*controls['Steer'])
            for nm,s in STEERING.items():
                m=ROOTS[nm].location.copy()
                data=[rod_solution(s,h) for h in vals]
                for attr,samples in [('translation',[gl_axis(m+Y*v) for v,a,b in data]),
                        ('rotation',[self.joint_q(q) for q in data])]:
                    idx=self.accessor(np.array(samples,'f'),'VEC3' if attr=='translation' else 'VEC4')
                    channels.append({'sampler':len(samplers),'target':{'node':self.axes[nm],'path':attr}})
                    samplers.append({'input':times[ts],'output':idx,'interpolation':'LINEAR'})
        if channels:self.push('animations',{'name':name,'channels':channels,'samplers':samplers})
    def crank_cycle(self):
        configs=globals().get('MOTIONS',{})
        if not configs:return
        secs=6.0
        duration=lin(360 if HD else 240,0,secs)
        ts=self.accessor(np.array(duration,'f'),'SCALAR',bounds=True)
        u=lin(len(duration)-1,0,4*pi)
        channels=[];samplers=[]
        for name,cfg in configs.items():
            k=motion_sample(cfg,0.)[0]
            arr=np.array([motion_sample(cfg,w)[1] for w in u],'f')
            index=self.accessor(arr,'VEC4' if k=='rotation' else 'VEC3')
            channels.append({'sampler':len(samplers),'target':{'node':self.axes[name],'path':k}})
            samplers.append({'input':ts,'output':index,'interpolation':'LINEAR'})
            if cfg[0]=='chain':
                rotations=np.array([chain_sample(cfg,w,True)[1] for w in u],'f')
                switch=(rotations[1:]*rotations[:-1]).sum(1)<0
                rotations[1:]*=np.cumprod(np.where(switch,-1,1))[:,None]
                index=self.accessor(rotations,'VEC4')
                channels.append({'sampler':len(samplers),'target':{'node':self.axes[name],'path':'rotation'}})
                samplers.append({'input':ts,'output':index,'interpolation':'LINEAR'})
        self.push('animations',{'name':'06   |   V8 · 720 degrees','channels':channels,'samplers':samplers})
    def movements(self):
        def ease(keys):
            rows=[keys[0]]
            for ((t,a),(end,b)) in zip(keys,keys[1:]):
                if a==b:rows.append((end,b))
                else:
                    for f in lin(22)[1:]:rows.append((mix(t,end,f),mix(a,b,fade(f))))
            return rows
        def lift(start,end,hold,finish):
            return ease([(0,0),(start,0),(end,1),(hold,1),(finish,0)])
        both=lift(.36,2.68,5.06,7.5)
        flap=lift(1.7,3.56,5.72,7.02)
        park=ease([(0,0),(.64,0),(2.41,.65),(4.47,-.45),(6.44,0)])
        self.clip('01   |   Senna · showcase',{'Door.L':both,'Door.R':both,'Airbrake':flap,'Aero':flap,'Steer':park,'Display':flap})
        self.clip('02   |   Dihedral doors',{'Door.L':both,'Door.R':both})
        self.clip('03   |   Active aero',{'Airbrake':flap,'Aero':flap})
        self.clip('04   |   Service',dict.fromkeys(['FrontService','OilService','Coolant','Fuel'],both))
        self.clip('05   |   Steering and dash',{'Steer':park,'Display':flap})
    def breakdown(self):
        if not MOUNTS:return
        duration=lin(72,0.,9.)
        ts=self.accessor(np.array(duration,'f'),'SCALAR',bounds=True)
        channels=[];samplers=[]
        for name,(key,dx) in MOUNTS.items():
            where=ROOTS[name].location.copy()
            vals=[gl_axis(where+dx*fade(min(t,9.-t)/3.12)) for t in duration]
            values=self.accessor(np.array(vals,'f'),'VEC3')
            channels.append({'sampler':len(samplers),'target':{'node':self.axes[name],'path':'translation'}})
            samplers.append({'input':ts,'output':values,'interpolation':'LINEAR'})
        self.push('animations',{'name':'07   |   Exploded assemblies','channels':channels,'samplers':samplers})
    def ride_height(self):
        duration=lin(72,0.,6.)
        ts=self.accessor(np.array(duration,'f'),'SCALAR',bounds=True)
        channels=[];samplers=[]
        def channel(name,attribute,fn):
            samples=np.array([fn(fade(min(t,6.-t)/2.19)) for t in duration],'f')
            idx=self.accessor(samples,'VEC4' if attribute=='rotation' else 'VEC3')
            channels.append({'sampler':len(samplers),'target':{'node':self.axes[name],'path':attribute}})
            samplers.append({'input':ts,'output':idx,'interpolation':'LINEAR'})
        for name,cfg in RIDE.items():
            if 'drop' in cfg:
                start=ROOTS[name].location.copy()
                channel(name,'translation',lambda t:gl_axis(start+Z*(cfg['drop']*t)))
            if 'radians' in cfg:
                a=gl_axis(cfg['axis'])
                channel(name,'rotation',lambda t:[x*sin(t*cfg['radians']*.5) for x in a]+[cos(t*cfg['radians']*.5)])
            if 'curve' in cfg:
                def direction(t):
                    q=np.polynomial.polynomial.polyval(t,np.array(cfg['curve']))
                    return q/np.linalg.norm(q)
                channel(name,'rotation',direction)
            if 'stroke' in cfg:
                channel(name,'scale',lambda t:[1.,np.polynomial.polynomial.polyval(t,cfg['stroke']),1.])
        for nm,side in STEERING.items():
            start=ROOTS[nm].location.copy()
            channel(nm,'translation',lambda t:gl_axis(start+Y*rod_solution(side,0.,t)[0]))
            channel(nm,'rotation',lambda t:self.joint_q(rod_solution(side,0.,t)))
        self.push('animations',{'name':'08   |   RCC II · Race ride height','channels':channels,'samplers':samplers})
    def save(self,file):
        self.raw.extend(b'\x00'*(-len(self.raw)%4))
        if self.ext:self.root['extensionsUsed']=sorted(self.ext)
        self.root['buffers']=[{'byteLength':len(self.raw)}]
        s=json.dumps(self.root,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')
        s+=b' ' * (-len(s)%4)
        with file.open('wb') as f:
            f.write(struct.pack('<4sIIII',b'glTF',2,28+len(s)+len(self.raw),len(s),0x4e4f534a))
            f.write(s)
            f.write(struct.pack('<II',len(self.raw),0x004e4942))
            f.write(self.raw)
        log(file.name,'nodes',len(self.root['nodes']),'triangles',self.triangles,'verts',self.vertices,'size %.2f MiB'%(file.stat().st_size/2**20))


def meshdata(o,graph):
    q=o.evaluated_get(graph)
    me=q.data if o.type=='MESH' else q.to_mesh()
    if not me or not me.polygons:
        if o.type!='MESH':q.to_mesh_clear()
        return
    me.calc_loop_triangles()
    def array(seq,field,cols=3,tp='f'):
        a=np.empty(cols*len(seq),dtype=tp)
        seq.foreach_get(field,a)
        return a.reshape(-1,cols) if cols!=1 else a
    p=array(me.vertices,'co')
    w=np.array(q.matrix_local,dtype='f')
    p=p@w[:3,:3].T
    ln=array(me.corner_normals,'vector')@np.linalg.inv(w[:3,:3])
    vi=array(me.loops,'vertex_index',1,'i')
    tri=array(me.loop_triangles,'loops',3,'i')
    if o.type!='MESH':q.to_mesh_clear()
    if np.linalg.det(w[:3,:3])<0:tri=tri[:,::-1]
    # Remove zero-area caps in the evaluated mesh before building vertex indices.
    a,b,c=p[vi[tri]].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    valid=(n*n).sum(axis=1)>1.e-28
    tri=tri[valid];n=n[valid]
    if not len(tri):return
    loops=tri.ravel()
    vid=vi[loops]
    normal=ln[loops].copy()
    sz=(normal*normal).sum(1)
    if np.any(sz<1.e-9):
        invalid=np.flatnonzero(sz<1.e-9)
        normal[invalid]=n[invalid//3]
    normal/=np.linalg.norm(normal.astype('d'),axis=1)[:,None].clip(1.e-30)
    # Keep sharp corners and box-map seams. Group identical loop attributes on a vertex.
    cfmat=o.active_material.get('twill')
    axis=np.repeat(np.abs(n).argmax(1),3).astype('i') if cfmat else None
    keys=np.empty((len(vid),5 if cfmat else 4),dtype=np.int32)
    keys[:,0]=vid;keys[:,1:4]=np.round(normal*131072.).astype('i')
    if cfmat:keys[:,4]=axis
    k=keys.view(np.dtype((np.void,keys.dtype.itemsize*keys.shape[1]))).ravel()
    _,idx,inv=np.unique(k,return_index=True,return_inverse=True)
    p=p[vid[idx]]
    normals=normal[idx]
    if cfmat:
        axis=axis[idx]
        uv=np.stack([np.where(axis==0,p[:,1],p[:,0]),np.where(axis==2,-p[:,1],-p[:,2])],axis=1)*31.25
    else:uv=None
    return p,normals,inv.ravel().astype('u4'),w[:3,3],uv

def export_scene():
    # glTF stores the car at rest, independent of the still-render pose.
    saved={key:car[key] for key in car.keys() if isinstance(car[key],float)}
    contact_nodes=[]
    if args.web_roll:
        for ob in bpy.data.objects:
            if 'Rolling radius' not in ob:continue
            for mod in ob.modifiers:
                if mod.type=='NODES' and mod.name.startswith('Contact patch') and mod.show_viewport:
                    contact_nodes.append(mod)
                    mod.show_viewport=False
        log('Free tyre surfaces for offline rolling contact',len(contact_nodes))
        if len(contact_nodes)!=8:raise ValueError('Expected four loaded tyre and four tread surfaces')
    for k in saved:car[k]=0.
    car.update_tag()
    bpy.context.view_layer.update()
    evgraph=bpy.context.evaluated_depsgraph_get()
    batched=LITE or args.web_roll
    doc=BinaryScene();doc.pivots()
    ao_pass=bool(getattr(args,'occlusion',False))
    buckets=defaultdict(list)
    # Preserve triangle ranges when meshes are batched for interactive picking.
    ranges=defaultdict(list)
    objects=[o for o in bpy.data.objects if o.type in ('FONT','MESH') and o.parent and o.parent.name in ROOTS]
    for i,o in enumerate(objects):
        result=meshdata(o,evgraph)
        if result is None:continue
        p,n,ind,t,uv=result
        if not np.isfinite(n).all() or not np.isfinite(p).all():raise ValueError(o.name)
        parent=o.parent.name;part,job=CARPARTS[o.name]
        if not batched:
            caption=o.name
            collname=o.users_collection[0].name
        else:
            collname='MonoCage' if is_carbon_cell(o) else ('RCC.F.L' if part=='chassis' and corner_assembly(o) else job)
            if part in ('internals','engine'):
                if short_block(o):collname='V8Block'
                elif cylinder_head(o):collname='V8Head'
            caption=parent+' | '+part+' | '+o.active_material.name[:3]
            if 'glazing' in o.active_material:caption=o.name
            p+=t
            t=None
        head=(caption,part,parent,o.active_material,collname)
        if batched:
            prev=ranges[head][-1][0] if ranges[head] else 0
            ranges[head].append((prev+len(ind)//3,o.name))
        buckets[head].append((p,n,ind,t,uv))
    blocks=[]
    for header,items in buckets.items():
        shift=0
        for p,n,ids,t,uv in items:
            ids+=shift
            shift+=len(p)
        P,N,I,T,U=zip(*items)
        blocks.append((header,np.concatenate(P),np.concatenate(N),np.concatenate(I),T[0],np.concatenate(U) if U[0] is not None else None))
    buckets.clear()
    log('Evaluated',len(objects),'pieces;',len(blocks),'draw groups')
    if ao_pass:
        run('occlusion')
        ambient=bake_vertices(blocks)
    else:ambient={}
    for j,(header,p,n,indices,t,uv) in enumerate(blocks):
        doc.surface(*header,p,n,indices,t,uv,ambient.get(j),ranges.get(header))
    if not batched:doc.movements()
    doc.crank_cycle()
    if not batched:
        doc.breakdown();doc.ride_height()
    doc.save(OUT/('Senna_web.glb' if batched else 'McLaren_Senna.glb'))
    for mod in contact_nodes:mod.show_viewport=True
    for k,v in saved.items():car[k]=v
    car.update_tag();bpy.context.view_layer.update()
export_scene()

