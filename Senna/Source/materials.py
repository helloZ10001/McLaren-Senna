"""Studio finishes. All textures, including the twill, are synthesized here and packed."""
MATS={}
def rgb(h):
    if isinstance(h,str):
        cs=[int(h.lstrip('#')[i:i+2],16)/255 for i in (0,2,4)]
        return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in cs)
    return tuple(h[:3])
def rgba(h):return (*rgb(h),1.)
def node(m,typ,x=0,y=0,label=None):
    n=m.node_tree.nodes.new(typ);n.location=(x,y)
    if label:n.label=label
    return n
def link(m,output,inp):m.node_tree.links.new(output,inp)
def shader(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def param(bs,k,x):
    if k in bs.inputs:bs.inputs[k].default_value=x
def material(name,color,metal=0,rough=.38,coat=0,gloss=.15,emission=0,spec=.50):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    bs=shader(m);bs.location=(210,280)
    out=next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL');out.location=(750,270)
    for k,x in [('Base Color',rgba(color)),('Roughness',rough),('Metallic',metal),('Coat Weight',coat),('Coat Roughness',gloss),('Specular IOR Level',spec)]:
        param(bs,k,x)
    m.diffuse_color=rgba(color);m.metallic=metal;m.roughness=rough
    if emission:
        param(bs,'Emission Color',rgba(color));param(bs,'Emission Strength',emission)
        m['luminance']=float(emission)
    MATS[name]=m
    return m
def rampnode(m,knots,x=-240,y=200):
    r=node(m,'ShaderNodeValToRGB',x,y);r.color_ramp.interpolation='EASE'
    for i,(a,b) in enumerate(knots):
        elem=r.color_ramp.elements[i] if i<2 else r.color_ramp.elements.new(a)
        elem.position=a;elem.color=rgba(b)
    return r
def coord(m,x=-1250,y=0):
    return node(m,'ShaderNodeTexCoord',x,y).outputs['Object']
def grain(m,scale,depth,strength,colors=None,rough=None,detail=2.3,y=-250):
    nt=node(m,'ShaderNodeTexNoise',-940,y)
    link(m,coord(m,-1230,y),nt.inputs['Vector'])
    nt.inputs['Scale'].default_value=scale;nt.inputs['Detail'].default_value=detail
    if depth:
        b=node(m,'ShaderNodeBump',-180,y-220)
        b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=depth*.001
        link(m,nt.outputs['Fac'],b.inputs['Height']);link(m,b.outputs[0],shader(m).inputs['Normal'])
    if colors:
        r=rampnode(m,colors,-500,y+150);link(m,nt.outputs[0],r.inputs[0]);link(m,r.outputs[0],shader(m).inputs['Base Color'])
    if rough:
        r=rampnode(m,[(0.22,(rough[0],)*3),(.78,(rough[1],)*3)],-500,y-200)
        link(m,nt.outputs[0],r.inputs[0]);link(m,r.outputs[0],shader(m).inputs['Roughness'])
    return nt
def glass(name,tint,weight,rough=.07,reflectcolor='e5f3ff',ior=1.46):
    m=material(name,tint,1,rough)
    bs=shader(m);bs.location=(10,30)
    param(bs,'Base Color',rgba(reflectcolor))
    nt=m.node_tree;out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    # A thin glazing sheet has air on both sides. Keep the same reflectance
    # when the ray meets its back to avoid spurious total internal reflection.
    fres=node(m,'ShaderNodeFresnel',-420,560)
    geom=node(m,'ShaderNodeNewGeometry',-1150,600)
    ext=node(m,'ShaderNodeMath',-775,600,'Air / glass / air')
    ext.operation='MULTIPLY_ADD'
    ext.inputs[1].default_value=1./ior-ior
    ext.inputs[2].default_value=ior
    link(m,geom.outputs['Backfacing'],ext.inputs[0]);link(m,ext.outputs[0],fres.inputs['IOR'])
    tr=node(m,'ShaderNodeBsdfTransparent',-55,320)
    color=tuple((1-weight)*v for v in rgb(tint))
    tr.inputs[0].default_value=rgba(color)
    blend=node(m,'ShaderNodeMixShader',470,270)
    polarizer=node(m,'ShaderNodeMath',-212,586,'Reflection control')
    polarizer.operation='MULTIPLY'
    polarizer.inputs[1].default_value=.43 if name[:3] in ('G01','G02','G03') else .72
    link(m,fres.outputs[0],polarizer.inputs[0])
    link(m,polarizer.outputs[0],blend.inputs[0]);link(m,tr.outputs[0],blend.inputs[1]);link(m,bs.outputs[0],blend.inputs[2]);link(m,blend.outputs[0],out.inputs[0])
    m['glazing']=weight;m.diffuse_color=(.038,.067,.082,clamp(weight+.20))
    return m
def makeweave():
    N=1024
    xx,yy=np.meshgrid(np.arange(N,dtype=float)*16/N,np.arange(N,dtype=float)*16/N)
    i,j=np.floor(xx),np.floor(yy)
    f,g=xx-i,yy-j
    a=(i-j)%4
    width=np.where(a<2,f,g)
    length=np.select([a==0,a==1,a==2,a==3],[g+1,g,f,f+1])
    h=(.72+.28*np.sin(np.pi*width)**.33)*(.32+.68*np.sin(np.pi*length*.5)**.48)
    fibre=.94+.06*np.sin(width*2*pi*11)**2
    shade=h*fibre*np.where(a<2,.73,1.20)
    pix=np.ones((N,N,4),dtype='f')
    pix[:,:,0:3]=(shade*.030)[:,:,None]*np.array([.85,.925,1.0])
    img=bpy.data.images.new('P15  •  2×2 diagonal twill   |   32 mm',N,N,alpha=False,float_buffer=True)
    img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(pix.ravel());img.update();img.pack()
    return img
TWILL=makeweave()
def carbonmat(name,rough,coat,gloss):
    m=material(name,'282c31',.30,rough,coat,gloss)
    m['twill']=True
    tex=node(m,'ShaderNodeTexImage',-670,230,'2 × 2   |   2.0 mm tow')
    tex.image=TWILL;tex.projection='BOX';tex.projection_blend=.18;tex.interpolation='Linear'
    vec=node(m,'ShaderNodeVectorMath',-960,230);vec.operation='SCALE';vec.inputs['Scale'].default_value=31.25
    link(m,coord(m,-1220,230),vec.inputs[0]);link(m,vec.outputs[0],tex.inputs[0])
    link(m,tex.outputs[0],shader(m).inputs['Base Color'])
    b=node(m,'ShaderNodeBump',-240,-175,'Woven substrate')
    b.inputs['Strength'].default_value=.45;b.inputs['Distance'].default_value=.0017
    link(m,tex.outputs[0],b.inputs['Height']);link(m,b.outputs[0],shader(m).inputs['Normal'])
    return m
schemes={'mira':('ff4f00','ff9300','bc1600','005de5'),'kyanos':('0647b4','068cfa','041d68','ff5b11'),
         'pure':('efede5','ffffff','bcbdbe','ff5412'),'victory':('8e999c','e0e5e9','4d5861','ff5311'),
         'onyx':('181c25','39404d','080b0c','df0414'),'lime':('bdee0c','eeff19','77a607','164fe0')}
tone,hi,lo,accent=schemes[args.paint]
paint=material('P01   |   '+{'mira':'Mira · pearl orange','kyanos':'Ocean blue','pure':'Pure white','onyx':'Onyx','lime':'Acid lime','victory':'Titanium'}[args.paint],tone,.55 if args.paint=='mira' else .39,.235,.89,.074,spec=.36)
paint['coachwork']=True
facing=node(paint,'ShaderNodeLayerWeight',-970,470,'Pearl flop')
facing.inputs[0].default_value=.32
r=rampnode(paint,[(.0,tone),(.60,tone),(.86,hi),(1.,lo)],-540,470)
link(paint,facing.outputs['Facing'],r.inputs[0]);link(paint,r.outputs[0],shader(paint).inputs['Base Color'])
grain(paint,3250,.006,.41,rough=(.171,.285),detail=1.)
# The lacquer has a far longer wavelength than the metal flake beneath it.
peel=node(paint,'ShaderNodeTexNoise',-990,-1080,'Clear lacquer · orange peel')
peel.inputs['Scale'].default_value=574.;peel.inputs['Detail'].default_value=1.4
link(paint,coord(paint,-1260,-1070),peel.inputs['Vector'])
undulation=node(paint,'ShaderNodeBump',-415,-1050,'Raised finish · 5 μm')
undulation.inputs['Distance'].default_value=.0000051
undulation.inputs['Strength'].default_value=.32
link(paint,peel.outputs['Fac'],undulation.inputs['Height'])
link(paint,undulation.outputs[0],shader(paint).inputs['Coat Normal'])
blue=material('P02   |   Burton blue · aero & brakes',accent,.27,.235,.54,.12)
blue['accent']=True
cf=carbonmat('C01   |   Twill · lacquered',.305,.64,.12)
satin=carbonmat('C02   |   Twill · satin',.38,.31,.24)
black=material('C03   |   Obsidian gloss','0d1118',.22,.205,.35,.107)
trim=material('C04   |   Satin graphite','222630',.24,.365)
gasket=material('C05   |   Weatherstrip','121416',.02,.547,spec=.32)
cavity=material('C06   |   Duct shadow','06080b',0,.78,spec=.15)
grille=material('C07   |   Electrocoat screen','42454a',.55,.335)
cutface=material('M09   |   Forged alloy · machined land','818690',.885,.203,.29,.103)
grain(cutface,3123,.0075,.148,rough=(.177,.249),detail=1.)
nero=material('C08   |   Onyx forged rim','373b42',.74,.245,.38,.14)
alloy=material('M01   |   Diamond-cut aluminium','bdc3c7',.92,.205,.22)
darkmetal=material('M02   |   Tungsten','535a62',.83,.30)
chrome=material('M03   |   Polished nickel','dfebf6',.975,.108)
bolt=material('M04   |   Ti fasteners','92949a',.87,.275)
bronze=material('M05   |   Inconel · straw tint','ad8860',.84,.32)
heat=material('M06   |   Inconel · heat tint','625973',.86,.28)
gold=material('M07   |   Zinc chromate','d2a654',.8,.26)
mirror=material('M08   |   Mirror','d1e0e6',1,.032)
rubber=material('R01   |   Trofeo R · compound','17191d',0,.59,spec=.31)
grain(rubber,1700,.062,.42,[(.22,'16181b'),(.76,'25262a')],(.50,.68))
tread=material('R02   |   Tread scrub','212327',0,.615,spec=.33)
grain(tread,1250,.08,.45,[(.22,'171717'),(.82,'303134')],(.48,.66))
tyreink=material('R03   |   Sidewall mould','303134',0,.43,spec=.32)
rotor=material('R04   |   CCM-R ceramic','595958',.52,.395)
grain(rotor,1450,.024,.38,[(.24,'302c2a'),(.58,'605f5e'),(.74,'8d8683')],(.325,.514))
def disc_finish(m):
    # Fine concentric friction tracks, perpendicular to the hub axis.
    bs=shader(m)
    wave=node(m,'ShaderNodeTexWave',-940,-1160,'Abrasive tracks')
    wave.wave_type='RINGS';wave.rings_direction='Y'
    link(m,coord(m,-1260,-1300),wave.inputs[0])
    wave.inputs['Scale'].default_value=656.
    wave.inputs['Distortion'].default_value=4.5
    wave.inputs['Detail'].default_value=3.3
    wave.inputs['Detail Scale'].default_value=.79
    bump=node(m,'ShaderNodeBump',-141,-973,'Friction surface')
    bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.000013
    link(m,wave.outputs['Fac'],bump.inputs['Height'])
    link(m,bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(m,bump.outputs[0],bs.inputs['Normal'])
    blend=node(m,'ShaderNodeMixRGB',-103,589,'Wear striations')
    blend.blend_type='MULTIPLY';blend.inputs[0].default_value=.32
    link(m,bs.inputs[0].links[0].from_socket,blend.inputs[1]);link(m,wave.outputs['Fac'],blend.inputs[2])
    link(m,blend.outputs[0],bs.inputs[0])
disc_finish(rotor)
lining=material('R05   |   Wheel arch liner','191c1d',.03,.72,spec=.25)
grain(lining,550,.3,.65)
glassfront=glass('G01   |   Windscreen · laminated','e4faff',.13,.026,ior=1.42)
glassside=glass('G02   |   Gorilla Glass · side','d8f2ff',.22,.031)
glassroof=glass('G03   |   Canopy · solar control','c6e7fb',.43,.038)
glasslight=glass('G04   |   Optical lens','f5fbff',.025,.025,ior=1.40)
glassdark=glass('G05   |   Smoked lens','c9e3fc',.33,.044)
led=material('L01   |   LED · daylight','e1f4ff',.09,.19,.32,.12,4.5)
projector=material('L02   |   LED · projectors','b7ddff',.11,.13,.42,.10,8.7)
ledred=material('L03   |   LED · tail','ff0c02',.24,.23,.4,.10,3.15)
red=material('L04   |   Ruby reflector','a7060a',.31,.213,.65,.087,.18)
amber=material('L05   |   Amber','f47a07',.12,.27,.32,.145,.33)
white=material('L06   |   Enamel · white','ebf0ec',.16,.285)
ink=material('L07   |   Legend · ice white','d9f2ff',.15,.32,emission=1.05)
ice=material('L08   |   Legend · azure','338bff',.14,.30,emission=1.35)
warning=material('L09   |   Legend · tangerine','ff6609',.14,.29,emission=1.15)
dashglass=material('L10   |   LCD · polariser','060c17',.22,.173,.42,.092)
suede=material('I01   |   Carbon black Alcantara','232529',0,.76,spec=.26)
grain(suede,2200,.08,.49,[(.15,'15151b'),(.88,'31333b')],(.65,.9))
param(shader(suede),'Sheen Weight',.16)
leather=material('I02   |   Nappa · charcoal','202329',.02,.49)
grain(leather,1600,.054,.45)
webbing=material('I03   |   Blue belt webbing','09479f',.08,.55)
grain(webbing,1950,.115,.35)
thread=material('I04   |   Contrast stitch','296ec4',.03,.55)
pad=material('I05   |   Seat inserts','373a41',0,.72,spec=.27)
grain(pad,2100,.065,.46,[(.2,'24262c'),(.8,'45464b')])
floorfabric=material('I06   |   Carpet','15171b',0,.87,spec=.25)
grain(floorfabric,560,.43,.65)

