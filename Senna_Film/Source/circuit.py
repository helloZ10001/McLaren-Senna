"""The closed course at first light. One physical model remains in its local
reference system. The complete track and the panning camera travel relative
to it, while the original wheel drivers receive the matching rolling distance.
All travel is keyframed for Cycles shutter sampling.
"""
import random
from math import radians,atan2,hypot,tan
class Graph:
    def __init__(self,owner):
        self.g=owner.node_tree
        self.g.nodes.clear()
    def node(self,kind,x,y,**params):
        ob=self.g.nodes.new('ShaderNode'+kind);ob.location=(x,y)
        for k,v in params.items():setattr(ob,k,v)
        return ob
    def link(self,value,to,port=0):
        s=to.inputs[port]
        if hasattr(value,'is_output'):self.g.links.new(value,s)
        elif isinstance(value,tuple) and len(value)==3 and s.type=='RGBA':s.default_value=(*value,1)
        else:s.default_value=value
    def math(self,op,a,b,x=0,y=0):
        m=self.node('Math',x,y,operation=op)
        self.link(a,m,0);self.link(b,m,1)
        return m.outputs[0]
    def vec(self,op,a,b,x=0,y=0):
        v=self.node('VectorMath',x,y,operation=op)
        self.link(a,v,0);self.link(b,v,1)
        return v.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
    def mix(self,k,a,b,x=0,y=0,op='MIX'):
        m=self.node('MixRGB',x,y,blend_type=op)
        for j,v in enumerate((k,a,b)):self.link(v,m,j)
        return m.outputs[0]
    def ramp(self,k,stops,x,y,kind='LINEAR'):
        node=self.node('ValToRGB',x,y)
        colors=node.color_ramp;colors.interpolation=kind
        colors.elements.remove(colors.elements[1])
        for i,(u,col) in enumerate(stops):
            e=colors.elements.new(u) if i else colors.elements[0]
            e.position=u;e.color=(*col,1.)
        self.link(k,node,0)
        return node.outputs[0]
    def noise(self,co,scale,detail,roughness,x=0,y=0):
        node=self.node('TexNoise',x,y)
        for name,val in [('Vector',co),('Scale',scale),('Detail',detail),('Roughness',roughness)]:self.link(val,node,name)
        return node.outputs[0]

def morning():
    # Layered directional radiance and a finite solar emitter, kept separate
    # from the sun lamp to avoid a double shadow or high variance caustics.
    scene.world=world=D.worlds.new('Circuit · 06:17')
    world.use_nodes=True
    g=Graph(world)
    uv=g.node('TexCoord',-1830,464).outputs['Generated']
    direction=g.node('SeparateXYZ',-1500,724);g.link(uv,direction)
    alt=direction.outputs['Z']
    elev=radians(5.1)
    az=radians(-8.5)
    sun=(cos(az)*cos(elev),sin(az)*cos(elev),sin(elev))
    color=g.ramp(alt,[
        (0.,(3.72,2.95,2.42)),(.045,(2.84,2.46,2.22)),(.162,(1.54,1.76,2.01)),
        (.355,(.77,1.17,1.64)),(.67,(.338,.642,1.095)),(1.,(.13,.292,.615))],-1039,856,'B_SPLINE')
    high=g.vec('MULTIPLY',uv,(.83,.83,6.1),-1577,311)
    cloud=g.noise(high,4.1,6.2,.566,-1336,330)
    mask=g.ramp(cloud,[(.28,(0,0,0)),(.437,(.018,.018,.018)),(.69,(.475,.475,.475)),(.81,(.84,.84,.84))],-1094,318,'EASE')
    sky=g.mix(mask,color,(2.34,2.06,1.881),-715,730)
    sep=g.vec('DOT_PRODUCT',uv,sun,-1556,-44)
    scale=g.math('MULTIPLY',sep,1.,-1242,-16)
    haze=g.ramp(scale,[(0.,(0,0,0)),(.728,(.072,.02,.003)),(.895,(.44,.13,.009)),
        (.975,(1.75,.599,.086)),(.998,(5.85,2.48,.416)),(1.,(12.,5.,1.27))],-970,-172)
    atmosphere=g.mix(1.,sky,haze,-452,636,'ADD')
    disk=g.math('GREATER_THAN',sep,cos(radians(.46)),-710,-273)
    corona=g.ramp(cloud,[(.21,(2.,1.92,1.75)),(.83,(.433,.417,.402))],-662,-570)
    suncol=g.mix(1.,corona,(58.,35.,12.),-415,-197,'MULTIPLY')
    rim=g.mix(disk,atmosphere,suncol,-208,588,'ADD')
    horizon=g.math('LESS_THAN',alt,-.001,-657,168)
    grad=g.mix(horizon,rim,(.036,.053,.055),76,410)
    bg=g.node('Background',313,405)
    g.link(grad,bg,0);g.link(.74,bg,1)
    out=g.node('OutputWorld',570,415)
    g.link(bg.outputs[0],out)
    data=D.lights.new('Circuit · sunlight','SUN')
    source=D.objects.new(data.name,data)
    scene.collection.objects.link(source)
    data.angle=radians(1.38)
    data.energy=5.96;data.color=(1.,.67,.397)
    source.location=(65.,-4.,40.)
    source.rotation_euler=(-Vector(sun)).to_track_quat('-Z','Y').to_euler()

def surface(label,col,metal=0.,rough=.44,emit=0.,detail='',coat=0.):
    m=D.materials.new('P15 · '+label)
    m.use_nodes=True
    g=Graph(m)
    out=g.node('OutputMaterial',433,118)
    b=g.node('BsdfPrincipled',88,143)
    g.link(b.outputs[0],out)
    g.link(metal,b,'Metallic');g.link(rough,b,'Roughness')
    g.link(coat,b,'Coat Weight');g.link(.14,b,'Coat Roughness')
    if emit:
        g.link(col,b,'Emission Color');g.link(emit,b,'Emission Strength')
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    albedo=col
    if detail:
        uv=g.node('TexCoord',-2177,301).outputs['Object']
        if detail in ('asphalt','paint','pavement'):
            road=detail=='asphalt'
            stretched=g.vec('MULTIPLY',uv,(.068,1.097,.91),-1935,487)
            fine=g.noise(uv,254 if road else 294,3.4,.714,-1619,-491)
            sand=g.noise(uv,81.,3.2,.586,-1641,-132)
            scuff=g.noise(stretched,1.54,5.1,.66,-1654,268)
            marks=g.noise(stretched,5.6,3.7,.645,-1662,637)
            grain=g.mix(.37,fine,sand,-1369,-442)
            if road:
                speckle=g.ramp(grain,[(.194,(.004,.005,.008)),(.46,(.026,.033,.039)),
                   (.597,(.061,.068,.076)),(.741,(.124,.127,.134)),(.869,(.212,.208,.199))],-1118,-243)
                patches=g.ramp(scuff,[(.171,(.403,.37,.34)),(.482,(.74,.75,.78)),(.754,(1.12,1.12,1.16))],-1168,271)
                burnt=g.ramp(marks,[(.225,(.321,.367,.393)),(.451,(.747,.73,.717)),(.689,(.9,.91,.941)),(.85,(1.06,1.07,1.08))],-1156,606)
                wide=g.mix(1.,speckle,patches,-802,94,'MULTIPLY')
                albedo=g.mix(.82,wide,burnt,-557,132,'MULTIPLY')
                gloss=g.mix(.31,scuff,marks,-799,446)
                roughness=g.ramp(gloss,[(.19,(.69,.69,.69)),(.47,(.547,.547,.547)),(.67,(.456,.456,.456)),(.88,(.316,.316,.316))],-553,464)
                g.link(roughness,b,'Roughness')
            else:
                shade=g.ramp(grain,[(.163,(.06,.08,.09)),(.32,(.426,.446,.465)),(.542,(.91,.91,.91)),(.88,(1.,1.,1.))],-880,161)
                albedo=g.mix(1.,col,shade,-517,129,'MULTIPLY')
            bump=g.node('Bump',-318,-300)
            g.link(.498 if road else .287,bump,'Strength')
            g.link(.00432 if road else .00181,bump,'Distance')
            g.link(grain,bump,'Height');g.link(bump.outputs[0],b,'Normal')
        elif detail=='cast':
            fine=g.noise(uv,47.,3,.56,-1600,-270)
            stain=g.noise(g.vec('MULTIPLY',uv,(3,2,.41),-1941,360),1.55,4.15,.615,-1597,330)
            tone=g.mix(.33,stain,fine,-1371,224)
            shade=g.ramp(tone,[(.26,(.285,.265,.243)),(.547,(.814,.778,.711)),(.807,(1.16,1.12,1.1))],-974,321)
            albedo=g.mix(1.,col,shade,-502,165,'MULTIPLY')
            bump=g.node('Bump',-262,-320)
            g.link(.17,bump,'Strength');g.link(.00158,bump,'Distance')
            g.link(fine,bump,'Height');g.link(bump.outputs[0],b,'Normal')
    g.link(albedo,b,'Base Color')
    return m
class Batch:
    """Collect static geometry by surface. Local coordinates are physical metres."""
    def __init__(self,parent):
        self.o=parent
        self.p={}
    def mesh(self,mat,v,f):
        pts,faces=self.p.setdefault(mat,([],[]))
        d=len(pts)
        pts.extend(v)
        faces.extend(tuple(j+d for j in g) for g in f)
    def flush(self):
        for m,(p,f) in self.p.items():
            if not p:continue
            me=D.meshes.new(m.name);me.from_pydata(p,[],f)
            me.materials.append(m);me.update()
            ob=D.objects.new(me.name,me);scene.collection.objects.link(ob)
            ob.parent=self.o
        self.p.clear()
    def box(self,m,x,y,z,h,w,d,rot=None):
        base=((-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),
              (-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5))
        points=[(a*h,b*w,c*d) for a,b,c in base]
        if rot is not None:
            points=[rot@Vector(p) for p in points]
        self.mesh(m,[(x+a,y+b,z+c) for a,b,c in points],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def plane(self,m,x,y,z,xsize,ysize):
        self.mesh(m,[(x+.5*a*xsize,y+.5*b*ysize,z) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)])
    def beam(self,m,a,b,w,d=None):
        pos=(Vector(a)+Vector(b))*.5
        v=Vector(a)-Vector(b)
        self.box(m,*pos,v.length,w,d or w,v.to_track_quat('X','Z').to_matrix())
    def verge(self,m,x1,x2,coords):
        # Long ribbed profile, extruded along the circuit.
        n=len(coords)
        vs=[(x,y,z) for x in (x1,x2) for y,z in coords]
        faces=[(j,j+n,j+n+1,j+1) for j in range(n-1)]
        self.mesh(m,vs,faces)
def pit_sign(parent,word,pos,size,material):
    s=D.curves.new('Pit graphic','FONT');s.body=word
    s.align_x='CENTER';s.align_y='CENTER'
    s.size=size;s.resolution_u=5
    s.materials.append(material)
    ob=D.objects.new('Wayfinding · '+word,s)
    scene.collection.objects.link(ob)
    ob.parent=parent;ob.location=pos
    ob.rotation_euler=(pi*.5,0.,pi)
def ranges(parent):
    # Overlapping non-planar foothills with progressively hazier silhouettes.
    rng=random.Random(1650)
    terrain=Batch(parent)
    for index,(r,h,k,c) in enumerate([
        (345.,26.,.8,(.056,.079,.088)),(478.,64.,1.05,(.133,.192,.225)),
        (698.,112.,1.23,(.314,.395,.423)),(889.,153.,1.46,(.586,.579,.535))]):
        seed=6.4*index
        def ridge(a):
            s=.46+.15*sin(4*a+seed+2)+.151*cos(7*a-seed)+.089*sin(17*a+seed)+.079*cos(28*a+seed)
            for n in range(5):s+=.041*.72**n*sin((45*1.79**n)*a+cos(seed*3.+n*7.)*4.)
            return h*max(.049,s)
        mat=surface('Foothills %02d'%index,c,rough=.94,emit=k)
        vs=[];fs=[];n=1272;m=13
        for j in range(n):
            a=math.tau*j/n
            for u in range(m):
                q=u/(m-1)
                z=ridge(a+.11*sin(q*pi+.4*index))+rng.uniform(-.018,.018)*h
                h0=(.97+.046*sin(52*a-8*q)+.043*cos(91*a+9*q))*z*q*(1.+.151*sin(pi*q))+(q-1.)*4.
                radius=(r-136.+q*137.)+21.*sin(9*a+seed)*q+15.*cos(a*6-q*5)+6*rng.random()
                vs.append((radius*cos(a)-115.,radius*sin(a),h0))
        for j in range(n):
            nxt=(j+1)%n
            for t in range(m-1):
                fs.append((m*j+t,m*j+t+1,m*nxt+t+1,m*nxt+t))
        terrain.mesh(mat,vs,fs)
    # Evergreen clusters, staggered behind the safety barrier.
    greens=[surface('Evergreen %d'%i,col,rough=.95,emit=.54) for i,col in enumerate([
        (.019,.038,.038),(.041,.063,.052),(.062,.077,.058),(.027,.048,.039)])]
    pick_wood=surface('Wood',(.028,.017,.011),rough=.916)
    terrain.flush()
    # Spatial bins keep shutter bounds local in world space.
    woods={}
    for j in range(1685):
        angle=rng.random()*math.tau
        scale=rng.uniform(.58,1.28)
        if j<820:
            d=rng.uniform(48.,104.)
            x=rng.uniform(-331.,201.)
            y=(-d if j%2 else d)+8.*sin(.06*x)
        elif j<1410:
            x=(rng.uniform(-415.,-341.) if j%2 else rng.uniform(221.,328.))
            y=math.copysign(rng.uniform(12.,131.),rng.random()-.5)
        else:
            d=rng.uniform(190.,256.)
            x=cos(angle)*d-75.;y=sin(angle)*d
            if abs(y)<19.:continue
        h=rng.uniform(4.7,10.4)*scale
        radius=scale*rng.uniform(1.6,2.78)
        c=greens[rng.randrange(4)]
        # Irregular broad-leaved and pine crowns are volumetric. Clustered
        # lobes and offset heights break the straight edges of a cone.
        terrain=woods.setdefault((math.floor(x/90),math.floor(y/145)),Batch(parent))
        if j%7 not in (1,5):
            trunk=h*.37
            terrain.box(pick_wood,x,y,trunk*.51,.23,.23,trunk*1.04)
            lobes=5 if j<950 else 3
            for k in range(lobes):
                phi=2.435*k+angle
                u=1.-k/lobes
                dx=radius*1.065*sin(pi*u*.85)
                g1=x+dx*sin(phi)
                g2=y+dx*cos(phi)
                g3=h*(.39+u*.399)
                if not k:g1=x;g2=y
                rh=h*rng.uniform(.219,.405)
                rw=radius*rng.uniform(1.,1.61)
                pts=[];faces=[];n=7
                for p in (-.955,-.483,.27,.801):
                    w=math.sqrt(1-p*p)
                    for t in range(n):
                        a=math.tau*t/n+phi+p*.43
                        amp=rw*w*rng.uniform(.73,1.266)
                        pts.append((g1+amp*cos(a),g2+amp*sin(a),g3+rh*(p+rng.uniform(-.089,.089))))
                for m in range(3):
                    for t in range(n):
                        a=m*n+t;b=m*n+(t+1)%n;faces.append((a,b,b+n,a+n))
                faces.append(tuple(reversed(range(n))))
                faces.append(tuple(range(n*3,n*4)))
                terrain.mesh(greens[rng.randrange(4)],pts,faces)
        else:
            pts=[];faces=[]
            n=13
            for i in range(7):
                base=h*(.112*i)-.196
                r=radius*(1.-.134*i)*rng.uniform(.76,1.39)
                top=(.314+.115*i)*h
                q=len(pts)
                for k in range(n):
                    a=math.tau*k/n+.76*i
                    radius1=r*rng.uniform(.374,1.32)
                    pts.append((x+cos(a)*radius1,y+sin(a)*radius1,base+rng.uniform(-.84,.43)))
                    faces.append((q+k,q+(k+1)%n,q+n))
                pts.append((x+rng.uniform(-.32,.32),y+rng.uniform(-.22,.22),top))
            terrain.mesh(c,pts,faces)
    for b in woods.values():b.flush()
def fixtures(parent,lane):
    batch=Batch(parent);box,road=batch.box,batch.plane
    asphalt=surface('Racing line',(.048,.051,.06),rough=.385,detail='asphalt',coat=.015)
    stripe=surface('Reflective paint',(.808,.803,.742),rough=.445,detail='paint')
    scarlet=surface('Baked pigment',(.695,.051,.018),rough=.45,detail='paint')
    yellow=surface('Caution line',(.93,.453,.032),rough=.475,detail='paint')
    run=surface('Runoff',(.035,.156,.177),rough=.55,detail='pavement')
    grass=surface('Infield',(.105,.123,.047),rough=.9,detail='cast')
    zinc=surface('Galvanised steel',(.416,.482,.514),.8,.355)
    cast=surface('Cast barrier',(.35,.361,.382),rough=.686,detail='cast')
    board=surface('Anodised charcoal',(.022,.029,.038),.56,.249)
    carbon=surface('Louvers',(.079,.086,.105),.51,.46)
    pitch=surface('Recess',(.008,.011,.017),.09,.69)
    lamp=surface('Work light',(1.,.781,.564),.15,.12,13.5)
    led=surface('Blue-white strip',(.764,.881,1.),.05,.12,10.)
    glaze=surface('Laminated glass',(.075,.118,.157),.831,.082,coat=.811)
    alloy=surface('Brushed aluminium',(.423,.514,.563),.714,.263)
    white=surface('White enamel',(.804,.821,.807),.17,.29,.145)
    vermilion=surface('Pit door enamel',(.645,.095,.011),.24,.35)
    road(asphalt,-100.,0.,-.00042,1032.,28.9)
    road(grass,-102.,0.,-.013,1330.,1210.)
    # Damp aggregate, drainage line, paint passes and expansion seams.
    if lane:
        road(yellow,-100.,-2.064,.00073,748.,.098)
        road(stripe,-100.,2.51,.00115,744.,.136)
        road(scarlet,-100.,2.793,.00059,744.,.40)
        road(stripe,-100.,3.024,.00115,744.,.101)
        road(pitch,-75.,-3.835,.0005,295.,.247)
        for j in range(-1330,1110):
            box(zinc,j*.051,-3.836,.0013,.022,.235,.001)
        for j in range(-33,33):
            road(stripe,j*4.38,-1.991,.00139,1.752,.051)
        # A real, vanishing row of service bays with recessed roller shutters,
        # a continuous strip of viewing glass, lighting and a cantilever roof.
        box(pitch,25.,-10.89,2.62,124.,9.,6.62)
        box(board,25.,-7.165,4.254,124.,4.71,.565)
        box(glaze,25.,-5.768,5.954,124.,.125,2.897)
        box(board,25.,-7.,7.47,125.,6.,.27)
        box(alloy,25.,-4.198,7.731,125.,.049,.278)
        box(alloy,25.,-5.34,4.77,123.8,.043,.074)
        for x in (-2.98,-1.39,.42,2.05):
            box(board,25.,x,3.76,124.,.129,.147)
            box(led,25.,x,3.686,124.,.066,.009)
        box(board,25.,-2.26,4.061,124.,10.,.166)
        box(alloy,25.,2.724,4.081,124.,.141,.322)
        box(lamp,25.,2.795,4.101,124.,.005,.063)
        for j in range(18):
            x=-33.735+6.856*j
            box(carbon,x,-6.349,1.672,5.94,.076,3.31)
            box(cast,x-3.181,-5.994,1.798,.521,.78,3.63)
            box(vermilion,x-3.18,-5.571,1.688,.44,.057,1.89)
            for z in range(1,24):
                box(zinc,x,-6.296,.136*z,5.897,.054,.012)
            box(board,x,-6.204,3.619,6.794,.188,.531)
            box(lamp,x,-6.171,3.221,5.539,.039,.026)
            box(lamp,x,-5.445,3.51,6.1,.041,.05)
            box(white,x,-5.33,3.742,.944,.105,.501)
            pit_sign(parent,str(18-j).zfill(2),(x,-5.269,3.721),.57,pitch)
            box(zinc,x-3.395,-1.77,3.809,.134,8.249,.189)
            for m in (-1.,0.,1.):box(zinc,x+2.26*m,-5.654,5.938,.046,.105,2.865)
            batch.beam(carbon,(x-3.356,-5.966,3.406),(x-3.356,-3.19,3.879),.165)
            # Fine box markings on the apron.
            road(white,x,-4.247,.0021,.072,4.45)
        for j in range(14):
            x=-33.+6.856*j
            if -44<x<45:
                l=light('Service lantern %02d'%j,(0,0,10),(0,0,-1),67,3.62,.339,(.819,.913,1.),0)
                l.parent=parent;l.location=(x,.29,3.61);l.rotation_euler=(0.,0.,0.)
        for j in range(-24,17):
            x=5.33*j
            box(cast,x,5.47,.505,5.303,.482,1.026)
            box(zinc,x,5.467,1.041,5.327,.498,.058)
            box(board,x,5.214,.527,5.115,.015,.194)
            box(vermilion,x+1.744,5.202,.527,.421,.008,.194)
    else:
        for side in (-1,1):
            road(stripe,-71.,side*5.88,.0018,866.,.141)
            road(run,-64.,side*8.16,-.0001,845.,3.086)
            road(stripe,-71.,side*9.713,.00093,854.,.072)
            for j in range(-252,181):
                x=1.415*j
                box(scarlet if j%2 else stripe,x,side*6.286,.013,1.414,.632,.031,Euler((0.,-.018,0.)).to_matrix())
            for j in range(-52,29):
                x=j*6.671
                road(stripe,x,side*5.227,.0009,1.53,.057)
                road(stripe,x+.739,side*4.891,.00124,.055,.64)
                road(yellow,x+.745,side*5.267,.00149,.49,.053)
    for side in (-1,1):
        y=(14.57 if lane else 11.78)*side
        if lane and side<0:y=-12.69
        for j in range(-117,99):
            x=3.38*j
            box(zinc,x,y+side*.186,.316,.128,.117,1.074)
            if j%2==0:
                box(carbon,x,y+side*.38,1.564,.069,.092,3.368)
                batch.beam(zinc,(x,y+side*.38,3.19),(x,y-side*.116,3.652),.063)
        for j in range(3):
            a=.096+.276*j
            batch.verge(zinc,-401.,338.,[(y+side*q,a+dz) for q,dz in [
                (.053,0.),(-.014,.043),(-.08,.084),(-.080,.135),(.05,.2),(.064,.274)]])
        for j in range(14):
            z=.941+j*.171
            box(carbon,-28.,y+side*(.32 if z<3.21 else (.32-(z-3.21))),z,649.,.009,.009)
        for j in range(-97,63):
            x=j*4.134
            box(cast,x,y+side*.84,.559,4.121,.532,1.17)
            if j%3==0:box(vermilion,x,y+side*.553,.92,3.378,.039,.278)
        for j in range(-12,10):
            if not lane and side>0:continue
            x=30.2*j+6.36*side
            box(zinc,x,y+side*1.1,4.41,.156,.159,8.864)
            batch.beam(zinc,(x,y+side*1.1,8.77),(x,y-side*1.159,9.342),.129)
            box(board,x,y-side*1.15,9.316,1.79,.59,.233)
            box(led,x,y-side*1.15,9.194,1.775,.573,.016)
    # Low grandstand, behind the catch fence. Seat rows and separate trusses.
    y=-23.246
    if not lane:
        for i in range(19):
            box(carbon,-69.,y-.625*i,.77+.263*i,225.,.641,.29)
            for j in range(11):
                x=-171.+20.47*j
                box(pitch,x,y-.625*i,1.17+.263*i,19.093,.215,.351)
        box(board,-69.0,y-5.4,9.57,226.5,16.96,.32,Euler((-.042,0.,0.)).to_matrix())
        box(alloy,-69.,y+3.04,9.157,226.5,.276,.571)
        box(led,-69.,y+3.187,9.091,226.5,.026,.04)
        for j in range(23):
            x=-181.+10.235*j
            batch.beam(zinc,(x,y-11.31,.13),(x,y-7.6,9.638),.14)
            batch.beam(alloy,(x,y-8.66,6.68),(x,y+2.,9.168),.147)
            box(zinc,x,y-5.6,9.198,.135,15.667,.21)
        # A scalloped catch barrier and brake zone at the far end of the course.
        for j in range(22):
            x=122.+4.9*j
            y=11.1-.089*j*j
            box(cast,x,y,.863,4.93,.57,1.788,Euler((0.,0.,-.036*j)).to_matrix())
            box(vermilion if j%2==0 else white,x,y-.29,.733,4.927,.389,1.47,Euler((0.,0.,-.036*j)).to_matrix())
        # Two trussed footbridges complete the perspective at either end
        # of the straight. One timing gantry and the brake marker boards.
        for x in (-287.,88.):
            for sign in (-1.,1.):
                box(cast,x,sign*13.63,3.472,3.294,1.17,7.557)
                box(board,x,sign*13.63,8.36,3.292,1.173,2.46)
                box(vermilion,x,sign*13.63,5.67,3.304,1.189,1.784)
            box(board,x,0,6.448,3.18,27.72,.865)
            box(alloy,x,0,8.735,3.312,28.13,.252)
            box(glaze,x,0.,7.715,2.61,28.,1.855)
            box(zinc,x,0.,6.913,3.231,28.,.067)
            box(vermilion,x-.122,0.,6.235,3.131,28.,.138)
            for k in range(-10,10):
                for sign in (-1,1):
                    batch.beam(zinc,(x+1.5*sign,k*1.357,6.874),(x+1.5*sign,k*1.357,8.623),.079)
                    batch.beam(alloy,(x+1.5*sign,k*1.357,6.885),(x+1.5*sign,(k+1)*1.357,8.615),.044)
        for j in range(4):
            x=-277.+131.4*j
            box(cast,x,-33.5,2.87,28.,19.,5.84)
            box(glaze,x,-33.,6.746,29.,19.9,2.517)
            box(zinc,x,-32.,8.188,31.3,20.832,.53)
            box(led,x,-21.513,8.093,31.07,.077,.088)
            for k in range(12):
                box(board,x-14.+k*2.411,-22.968,6.588,.098,.179,2.768)
        for x in (-214.,-62.,73.):
            box(board,x,-12.46,4.63,.355,.258,9.3)
            batch.beam(alloy,(x,-12.46,9.217),(x,-9.89,9.224),.153)
            box(led,x,-10.276,9.146,.874,.595,.086)
        # Individual split seats against dark concrete steps.
        for i in range(16):
            for j in range(340):
                if j%31 in (0,1):continue
                x=-180.+.653*j
                m=vermilion if (i+int(j/31))%7<2 else carbon
                box(m,x,y-.625*i+.137,1.252+.263*i,.577,.097,.419)
                box(m,x,y-.625*i+.293,1.133+.263*i,.577,.351,.068)
        # Beacons in the run-off create legible reference points at speed.
        for j in range(6):
            x=-44*j-21.136
            box(board,x,-10.83,1.309,2.221,.133,1.196)
            box(vermilion,x,-10.742,1.8,2.221,.059,.145)
            pit_sign(parent,str((6-j)*50),(x,-10.734,1.207),.846,white)
    batch.flush()
    ranges(parent)
def travel_meters(name,t):
    if name=='Grid':
        return 41.59*t*t
    if name=='Chase':
        time=t*161./30.
        return 20.48*time+2.59*time*time
    time=t*123./30.
    return 46.88*time
def driving_camera(name,t):
    u=smooth(sat(t))
    if name=='Grid':
        at=(1780+253*u,0.,505+72*u)
        d=6035+2120*u
        angle=-14.-22.5*u
        pos=orbit((2020,0),d,angle,510+861*u)
        return pos,at,50.8+4.*u,3.15,(819,518,478),1.-1.67*u
    if name=='Chase':
        # Fenders grow in the near foreground during the acceleration.
        at=(2570.-286*u,0.,614.-61.*u)
        angle=-150.5+48.8*u
        d=7453+964*u
        pos=orbit(at,d,angle,797+942*u+361*sin(pi*u))
        return pos,at,48.6+2.25*u,2.84,(3553,613,634),-1.73+2.98*u
    if name=='Pass':
        # One fixed trackside tripod. Only the head pans and tilts.
        time=(t*123./30.)-2.19
        px=2371.5+time*46880.
        fall=step(t,.015,.38)
        beyond=step(t,.61,1.)
        follow_x=83.-3326.*(1.-fall)+4108.*beyond
        at=(2371.5+follow_x,0,596.-55.*(1.-fall)+357.*beyond)
        pos=Vector((px,17780.,6760.))
        return pos,at,96.+164.*(1.-fall)+137.*beyond,3.1,(2360,0,616),.12

def make_track(name):
    global carrier
    ctx.view_layer.update()
    for ob in scene.objects:
        if ob.type=='LIGHT' or ob.name.startswith(('Cove  |','Reflector  |')):ob.hide_render=True
    carrier=D.objects.new('P15 · rolling road',None)
    scene.collection.objects.link(carrier)
    carrier.empty_display_size=.45
    morning()
    fixtures(carrier,name=='Grid')
    scene.view_settings.exposure=-1.098 if name=='Grid' else -.935
    # Broad vehicle-tracking bounces. Stationary relative to the subject,
    # like diffusers carried by the camera truck.
    light('Day fill',(2180,4789,4120),(2530,450,419),207 if name=='Grid' else 554,6.4,2.08,(.741,.832,1.),-13)
    light('Dawn',(3860,-3800,2525),(2698,-486,431),151 if name=='Grid' else 381,3.48,.81,(1.,.721,.435),17.)
    light('Edge lift',(-2170,1208,1299),(556,333,326),88 if name=='Grid' else 195,2.6,.923,(.768,.842,1.),-45.)
    # A linked moving bounce must never paint a travelling rectangle on the tarmac.
    receiver=D.collections.new('Studio bounces · exclude track')
    for ob in carrier.children:
        if ob.type=='MESH' and ob.name.startswith(('P15 · Racing line','P15 · Reflective paint','P15 · Runoff','P15 · Baked pigment','P15 · Caution line')):
            receiver.objects.link(ob)
    for member in receiver.collection_objects:member.light_linking.link_state='EXCLUDE'
    log('Background mattes',len(receiver.objects))
    for name_ in ('Day fill','Dawn','Edge lift'):
        D.objects[name_].light_linking.receiver_collection=receiver
    # Animate the native control for actual angular travel in radians. The
    # interactive model's short preview range is enlarged only on this copy.
    rig.id_properties_ui('Roll').update(min=-500000.,max=500000.,soft_min=-500000.,soft_max=500000.)
    pose(Race=1.,Aero=1.,Airbrake=.07,Lights=1.,Steer=0.,Display=1.)
    scene.render.use_motion_blur=True
    scene.render.motion_blur_position='CENTER'
    scene.render.motion_blur_shutter={'Grid':.416,'Chase':.373,'Pass':.307}[name]
    prev=None
    for f in range(0,count+2):
        t=(f-1.)/(count-1.)
        travel=travel_meters(name,t)
        carrier.location.x=travel
        carrier.keyframe_insert(data_path='location',frame=f,index=0)
        rig['Roll']=travel*1000.
        rig.keyframe_insert(data_path='["Roll"]',frame=f,group='P15 · travel')
        pos,at,mm,aperture,focus,bank=driving_camera(name,t)
        lens(pos,at,mm,aperture,focus,bank)
        if prev is not None:
            rot=cam.rotation_euler.copy()
            rot.make_compatible(prev)
            cam.rotation_euler=rot
        prev=cam.rotation_euler.copy()
        cam.keyframe_insert(data_path='location',frame=f)
        cam.keyframe_insert(data_path='rotation_euler',frame=f)
        cam.data.keyframe_insert(data_path='lens',frame=f)
        cam.data.keyframe_insert(data_path='dof.focus_distance',frame=f)
    for item in (rig,carrier,cam,cam.data):
        for ly in item.animation_data.action.layers:
            for strip in ly.strips:
                ch=strip.channelbag(item.animation_data.action_slot)
                if ch:
                    for c in ch.fcurves:
                        for k in c.keyframe_points:k.interpolation='LINEAR'
    scene.frame_set(1)
def play_scene(t):
    f=1+round(t*(count-1))
    scene.frame_set(f)
    assert abs(carrier.location.x-rig['Roll']*.001)<1.e-3
    marker('driver',(1893,344,789))
    marker('front',(1214,882,323));marker('rear',(3884,809,334))
@shot('Grid',122,'00',lambda:make_track('Grid'))
def pull_away(t):play_scene(t)
@shot('Chase',162,'00',lambda:make_track('Chase'))
def chase(t):play_scene(t)
@shot('Pass',124,'00',lambda:make_track('Pass'))
def stand(t):play_scene(t)
