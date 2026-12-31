"""Continuous 360-frame path around the native powertrain rig."""
v8_path=[]
def prepare_motor():
    global v8_path
    v8_path=json.loads((base/'Data'/'camera_v8.json').read_text())
    assert len(v8_path)==360
    # Leave the neutral reflective environment independent of the backdrop.
    light('Amber, aft', (5238,-2499,2400),(3238,0,511),222,1.61,.48,(1.,.538,.31),19)
    light('Sky ribbon',(2617,2072,3011),(3238,0,610),154,2.18,.25,(.67,.844,1.),-19)
    scene.view_settings.exposure=-.96
    for node in scene.world.node_tree.nodes:
        if node.type=='BACKGROUND' and node.inputs[0].is_linked:
            node.inputs[1].default_value=.58
        if node.type=='VALTORGB':
            a,b=node.color_ramp.elements[:]
            a.color=(.010,.016,.030,1.)
            b.color=(.093,.148,.201,1.)
def powertrain(index):
    r=v8_path[index]
    pose(Crank=0.,Spread=r['spread'])
    lens(r['eye'],r['at'],r['lens'])
    for tag in ('plenum','case','box','sump','rotor','intake','tail','turbo.L','chain.L','turbo.R','cams.R','cover.L','coils.L','heads.R','stud.L','belt'):
        marker(tag,(0,0,0),D.objects['V8  |  '+tag])
@shot('Spread',172,'00',prepare_motor,True)
def expand_motor(t):
    powertrain(round(t*171))
@shot('Return',188,'00',prepare_motor,True)
def restore_motor(t):
    powertrain(172+round(t*187))
