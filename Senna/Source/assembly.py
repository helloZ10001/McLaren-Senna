"""Shared anatomical groups for the native file, glTF clips and inspection viewer.
Each shim has zero local transform at rest. Exploded offsets are measured in mm.
The intended view is a display arrangement, not a physical disassembly sequence.
"""
def ancestors(o):
    while o:
        yield o.name
        o=o.parent

# Collection identity independent of the localized names of the workspaces.
source_groups={}
def register_collection(col,master):
    source_groups[col.name]=master
    for child in col.children:register_collection(child,master)
for col in scene.collection.children:register_collection(col,col.name[:2])

def is_carbon_cell(o):
    return o.name.startswith(('Cage  |','MonoCage  |')) and not o.name.startswith(('Cage  |  heel plate','MonoCage  |  suede'))
def short_block(o):
    if o.name.startswith(('Bearing  |  bushing','Bearing  |  flange')):return False
    return o.name.startswith(('M840TR  |  crankcase','M840TR  |  lower girdle','M840TR  |  Water jacket',
        'M840TR  |  dry sump','M840TR  |  sump gasket','Girdle  |','Sump  |','Cylinder  |  casting rib',
        'Block  |','Bearing  |','Liner  |','Head  |  tie rod','Casting  |','Crank  |','Rod  |','Piston  |'))
HEAD_LEFT={o.name for col in bpy.data.collections if col.name in ('V8  |  Valvetrain · L','V8  |  Camshafts · L') for o in col.objects}
def cylinder_head(o):
    if o.name.startswith(('Head  |  cover fasteners','Head  |  tie rod')):return False
    return (o.name.startswith(('M840TR  |  Cylinder head','Cam saddle  |','Head  |','Plug  |','M840TR  |  Exhaust flange')) and '.L' in o.name) or o.name in HEAD_LEFT
def part_id(o):
    parent=o.parent.name
    name=o.name
    master=source_groups.get(o.users_collection[0].name,'')
    if 'V8 internals' in ancestors(o):return 'internals'
    if parent=='M840TR':return 'engine'
    if name.startswith('Radiator  |'):return 'chassis'
    if parent.startswith('Upright') and master=='09':return 'chassis'
    if parent.startswith(('Spin','Upright')):return 'wheel'
    if parent in ('Suspension','Frame'):return 'chassis'
    if name.startswith(('Cage  |','Radiator  |','MonoCage','Engine cover  |  header','Cabin  |  parcel','Inconel ')):return 'structure'
    if parent in ('Front service','Rear service','Fuel cover','Coolant cover'):return 'hatch'
    if parent.startswith('Dihedral'):return 'door'
    if parent=='Air brake' or master=='07':return 'wing'
    if parent in ('Driver display','Wheel column') or master=='08':return 'cockpit'
    if master=='09':
        if name.startswith('Floor  |  pad') and o.location.x < -1.34:return 'nose'
        return 'floor'
    if master=='03':return 'nose'
    if master=='04':return 'flank'
    if master=='05':return 'canopy'
    if master=='06':return 'tail'
    return 'fixed'

# The structural core and suspension remain in their datum plane. The doors
# and fenders part outwards. The working mechanisms travel with their carriers.
EXPLODE={
    'nose':(-1640,0,820),'tail':(1740,0,945),'wing':(1840,0,1560),
    'canopy':(-120,0,1720),'structure':(0,0,450),'cockpit':(-171,0,1100),
    'engine':(463,0,924),'chassis':(0,0,450),'floor':(0,0,0)
}
parent_offsets={'Front service':'nose','Rear service':'tail','Coolant cover':'canopy',
    'Fuel cover':'canopy','Wheel column':'cockpit','Driver display':'cockpit','Air brake':'wing',
    'M840TR':'engine','Suspension':'chassis','Frame':'chassis'}
for side in [-1,1]:
    k=suffix(side)
    EXPLODE['door'+k]=(-120,side*1540,1030)
    EXPLODE['flank'+k]=(546,side*574,796)
    parent_offsets['Dihedral'+k]='door'+k
    parent_offsets['Active vane'+k]='nose'
    for axle in ('.F','.R'):
        j=axle+k
        for suffix_part,offset in [('Tyre',1121),('Alloy',715),('Caliper',182),('CCM-R',305)]:
            shift=(155 if axle=='.F' else -155) if suffix_part=='Caliper' else 0
            EXPLODE[suffix_part+j]=(shift,side*offset,0)

def display_family(o,category):
    parent=o.parent.name
    col=o.users_collection[0].name
    if category=='internals':return 'engine'
    if parent in parent_offsets:return parent_offsets[parent]
    if category=='flank':return category+('.L' if col.endswith('.L') else '.R')
    if category=='wheel':return col.split('|')[-1].strip()+parent[-4:]
    if name_is_tip(o.name):return 'engine'
    return category
def name_is_tip(label):return label.startswith('Inconel ')
MOUNTS={}
CARPARTS={}
car_meshes=[o for o in bpy.data.objects if o.type in ('MESH','FONT') and o.parent and o.parent.name in ROOTS]
prop('Explode',0,1,0,'总成分解 · Assembly spread')
def locate(ob,key):
    delta=V(EXPLODE[key])*.001
    MOUNTS[ob.name]=(key,delta)
    ob['Assembly']=key
    for i,value in enumerate(delta):
        if abs(value)<1e-9:continue
        dr=ob.driver_add('delta_location',i).driver
        v=dr.variables.new();v.name='s';v.type='SINGLE_PROP'
        v.targets[0].id=car;v.targets[0].data_path='["Explode"]'
        dr.expression=f's*({value:.9f})'
with section(name='01  |  Controls · select SENNA',sub='P15  |  Assembly offsets'):
    shims={}
    for name,key in parent_offsets.items():
        if name in ROOTS:locate(ROOTS[name],key)
    for o in car_meshes:
        category=part_id(o)
        job=display_family(o,category)
        CARPARTS[o.name]=(category,job)
        if category=='internals' or o.parent.name in parent_offsets:continue
        if job not in EXPLODE or EXPLODE[job]==(0,0,0):continue
        key=(o.parent.name,job)
        if key not in shims:
            keyname='Assembly · '+job+(' · '+key[0] if job=='chassis' and key[0]!=ROOT else '')
            node_=empty(keyname,ORIGINS[key[0]],key[0])
            locate(node_,job)
            shims[key]=node_
        o.parent=shims[key]

def show_spread(t):
    car['Explode']=float(t)
    car.update_tag()
log('Exploded arrangement',len(MOUNTS),'carriers')

