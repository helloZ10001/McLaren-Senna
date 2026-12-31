"""Strip diffusers, graded reflection cards and a seamless turntable cyclorama."""
def mathnode(m,kind,a,b=None,y=0,x=-300,label=''):
    nd=node(m,'ShaderNodeMath',x,y,label);nd.operation=kind
    for i,c in enumerate((a,b)):
        if c==None:continue
        if isinstance(c,(float,int)):nd.inputs[i].default_value=c
        else:link(m,c,nd.inputs[i])
    return nd.outputs[0]

def gradwall(ground,lumens,colors):
    bs=shader(ground)
    pos=node(ground,'ShaderNodeNewGeometry',-1450,940,'Cove coordinates').outputs['Position']
    dirs=node(ground,'ShaderNodeSeparateXYZ',-1200,1020)
    link(ground,pos,dirs.inputs[0])
    r=node(ground,'ShaderNodeVectorMath',-1200,790)
    r.operation='LENGTH';link(ground,pos,r.inputs[0])
    d=node(ground,'ShaderNodeMapRange',-940,690,'Floor blend')
    for inp,val in zip(d.inputs[1:5],(3.45,8.64,0.,1.)):inp.default_value=val
    d.interpolation_type='SMOOTHSTEP';link(ground,r.outputs['Value'],d.inputs[0])
    z=mathnode(ground,'MULTIPLY',dirs.outputs[2],.238,1040,-940)
    back=rampnode(ground,colors,-618,1040)
    link(ground,z,back.inputs[0])
    em=node(ground,'ShaderNodeEmission',-180,1040,'Seamless horizon')
    em.inputs[1].default_value=lumens
    link(ground,back.outputs[0],em.inputs[0])
    mixs=node(ground,'ShaderNodeMixShader',605,542)
    link(ground,d.outputs[0],mixs.inputs[0]);link(ground,bs.outputs[0],mixs.inputs[1]);link(ground,em.outputs[0],mixs.inputs[2])
    out=next(n for n in ground.node_tree.nodes if n.type=='OUTPUT_MATERIAL')
    out.location=(890,535)
    link(ground,mixs.outputs[0],out.inputs[0])

def card(name,source,energy,width,height,knots=None):
    # Keep the illumination and its reflection independently adjustable.
    mt=material('ST  |  '+name,'101010')
    nt=mt.node_tree
    nt.nodes.clear()
    em=node(mt,'ShaderNodeEmission',-51,394)
    em.inputs[1].default_value=energy
    em.inputs[0].default_value=(*source.data.color,1.)
    out=node(mt,'ShaderNodeOutputMaterial',235,394)
    link(mt,em.outputs[0],out.inputs[0])
    # Barn doors on reflector panels which extend very close to the
    # floor. Preserve the soft lighting on the tyre and the polished rim
    # without a hard rectangle reflected in the studio sweep.
    if int(name[:2]) in (6,12,13,14,15,16,17,19):
        pos=node(mt,'ShaderNodeNewGeometry',-1540,-233)
        lightpath=node(mt,'ShaderNodeLightPath',-1540,-695)
        travel=node(mt,'ShaderNodeVectorMath',-1270,-355)
        travel.operation='SCALE'
        link(mt,pos.outputs['Incoming'],travel.inputs[0])
        link(mt,lightpath.outputs['Ray Length'],travel.inputs['Scale'])
        prev=node(mt,'ShaderNodeVectorMath',-1025,-321)
        prev.operation='ADD'
        link(mt,pos.outputs['Position'],prev.inputs[0]);link(mt,travel.outputs[0],prev.inputs[1])
        split=node(mt,'ShaderNodeSeparateXYZ',-806,-325)
        link(mt,prev.outputs[0],split.inputs[0])
        flag=node(mt,'ShaderNodeMapRange',-593,-314,'Floor flag')
        flag.interpolation_type='SMOOTHSTEP'
        for inp,x in zip(flag.inputs[1:5],(.002,.126,0.,1.)):inp.default_value=x
        link(mt,split.outputs[2],flag.inputs[0])
        transparent=node(mt,'ShaderNodeBsdfTransparent',-311,-143)
        fadeout=node(mt,'ShaderNodeMixShader',203,292)
        link(mt,flag.outputs[0],fadeout.inputs[0]);link(mt,transparent.outputs[0],fadeout.inputs[1])
        link(mt,em.outputs[0],fadeout.inputs[2]);link(mt,fadeout.outputs[0],out.inputs[0])
        out.location=(521,296)
    dm=node(mt,'ShaderNodeTexCoord',-1550,400)
    sep=node(mt,'ShaderNodeSeparateXYZ',-1320,420)
    link(mt,dm.outputs['Generated'],sep.inputs[0])
    gx=rampnode(mt,[(0,(0,0,0)),(.055,(1,1,1)),(.945,(1,1,1)),(1,(0,0,0))],-1080,662)
    if not knots:knots=[(0,0),(.16,.04),(.44,.41),(.76,1),(.96,.90),(1.,0)]
    gy=rampnode(mt,[(t,(q,)*3) for t,q in knots],-1080,269)
    link(mt,sep.outputs[0],gx.inputs[0]);link(mt,sep.outputs[1],gy.inputs[0])
    e=mathnode(mt,'MULTIPLY',gx.outputs[0],gy.outputs[0],446,-685)
    link(mt,mathnode(mt,'MULTIPLY',e,energy,443,-379,'Intensity'),em.inputs[1])
    ob=mesh('Reflector  |  '+name,mt,[CENTER+V((x*width,y*height,0))*500 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,1,2,3)])
    ob.rotation_euler=source.rotation_euler;ob.location=source.location
    ob.visible_camera=ob.visible_shadow=ob.visible_volume_scatter=ob.visible_diffuse=ob.visible_transmission=False
    if hasattr(mt,'cycles') and hasattr(mt.cycles,'emission_sampling'):mt.cycles.emission_sampling='NONE'
    source.visible_glossy=False
    return ob
def install_lights():
    sky=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
    graph=args.look=='graphite'
    dark=args.look=='midnight';whitebox=args.look in ('silver','tech')
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Punchy'
    scene.view_settings.exposure=-1.27 if not dark else -1.65
    sky.inputs[0].default_value=(.32,.364,.44,1.);sky.inputs[1].default_value=.63
    ground=material('ST  |  Cove 360°','a7aeb6' if whitebox else '25292f' if dark else '333843' if graph else '444a52',.035,.564 if graph else .395 if not dark else .32)
    grain(ground,250,.018,.10)
    if whitebox:
        gradwall(ground,3.32,[(0.,'b3bdc5'),(.33,'dde4ec'),(.82,'939ba6'),(1.,'848fa0')])
    elif graph:
        scene.view_settings.view_transform='Filmic'
        scene.view_settings.look='High Contrast'
        scene.view_settings.exposure=-1.71
        sky.inputs[1].default_value=.49
        gradwall(ground,1.28,[(0.,'586474'),(.16,'46515c'),(.59,'252f3c'),(1.,'18222e')])
    elif dark:
        gradwall(ground,.83,[(0.,'404956'),(.26,'252932'),(.73,'12151a'),(1.,'080b0f')])
    else:
        gradwall(ground,1.09,[(0.,'67727e'),(.27,'475466'),(.68,'28313e'),(1.,'242933')])
    row=[(5500,-.52),(7350,-.52)]+[(7350+3000*sin(a),2999.48-3000*cos(a)) for a in lin(60,0,pi/2)[1:]]+[(10350,35000)]
    cyclo=[[V((2371+r*cos(a),r*sin(a),z)) for a in ang(144)] for r,z in row]
    patch('Cove  |  seamless',ground,cyclo,wrap=True,caps='start')
    def panel(name,pos,tgt,power,w,h,col,roll,brightness,kt=None):
        l=softbox(name,pos,tgt,power,w,h,col,roll)
        if brightness:card(name,l,brightness,w,h,kt)
        else:l.visible_glossy=False
        # Keep the diffuse source clear of the sweep, even on rolled panels.
        m=l.rotation_euler.to_matrix()
        floor=max((m@V((u*w*.5,v*h*.5,0))).z for u in (-1,1) for v in (-1,1))
        if l.location.z-floor<.43:
            l.location.z=floor+.43
            l.rotation_euler=((world(tgt)-l.location).to_track_quat('-Z','Y')@Q(Z,rad(roll))).to_euler()
        return l
    slim=[(0,0),(.4,.036),(.7,.46),(.892,1),(.965,.73),(1,0)]
    broad=[(0,0),(.09,.55),(.36,1),(.87,.36),(1,0)]
    sharp=[(0,0),(.02,.97),(.08,1),(.6,.18),(1,0)]
    power=.65 if dark else .77 if graph else 1.
    panel('01  |  Overhead silk',(2540,374,5020),(2240,0,150),695*power,6.24,2.95,(1,.978,.951),0,8.1,broad)
    panel('02  |  Front key',(-1950,-2310,3780),(695,210,480),586*power,5.4,2.52,(1,.949,.905),-35,5.5)
    panel('03  |  Far rim',(1890,3480,3150),(2130,0,520),1050,6.8,1.13,(.77,.866,1),0,17,sharp)
    panel('04  |  Flank strip',(2600,-4650,2370),(2500,0,640),488*power,7.2,1.74,(.86,.949,1),-6,21,sharp)
    panel('05  |  Tail strip',(6710,920,2920),(3760,0,730),845,4.1,1.7,(1,.926,.836),-14,13.5)
    panel('06  |  Left edge',(-2350,2480,1350),(520,0,520),385,1.94,2.75,(.80,.924,1),-25,13)
    panel('07  |  Rim lift',(3020,-4340,1190),(2180,0,498),301*power,4.3,1.6,(.846,.922,1),0,4.37,broad)
    panel('08  |  Wheel card',(2190,4450,1270),(2210,0,600),324*power,5.7,1.74,(1,.98,.947),0,5.51,broad)
    panel('09  |  Tail fill',(7480,-540,1405),(4310,0,421),740*power,3.56,1.89,(.907,.963,1),0,9.7,broad)
    panel('10  |  Nose fill',(-3045,-371,980),(623,25,364),477*power,2.55,1.3,(.904,.953,1),0,6.17,broad)
    panel('11  |  Umbrella',(1970,12,5870),(2259,0,325),410*power,6.7,6.2,(1,.982,.971),0,0)
    panel('12  |  Sill wash',(1910,-2870,555),(2120,0,470),103*power,4.81,.64,(.81,.908,1),-2,10.5,broad)
    panel('13  |  Edge catch',(3730,2790,621),(3130,0,470),89*power,4.70,.65,(.817,.932,1),1,9.1,broad)
    panel('14  |  Screen lift',(5990,-122,360),(4260,0,345),133*power,2.57,.48,(.907,.962,1),0,11.5,broad)
    if graph:
        # Slim vertical doors define a pair of uninterrupted lines in the wheel faces.
        panel('15  |  Upright silk',(5620,-3650,1130),(1795,-830,363),93,1.18,3.36,(.81,.906,1),12,32,broad)
        panel('16  |  Column silk',(-1070,-3350,1130),(2900,-837,373),115,1.08,3.34,(1,.927,.86),-15,24,broad)
        panel('17  |  Vertical return',(4800,3300,1080),(2810,537,373),106,1.68,2.45,(.91,.955,1),-12,18,broad)
        panel('18  |  Hood edge',(2533,853,2580),(530,-430,620),56,3.38,.45,(.93,.955,1),23,15,slim)
        panel('19  |  Floor kick',(2110,-3080,179),(2413,-917,310),132,6.16,.48,(.9,.944,1),0,6,broad)
install_lights()

