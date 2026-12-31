"""Native finish selector. Shader colours, clear coat, pearl flop and Solid
preview respond without an add-on, script registration or handler."""
def colour_controls():
    options=('mira','kyanos','pure','victory','onyx','lime')
    labels=['炽橙  ·  Mira','远海蓝  ·  Ocean','珍珠白  ·  Pure','钛银  ·  Titanium','曜石黑  ·  Onyx','柠檬黄绿  ·  Lime','自定义  ·  Custom']
    items=[(scheme.upper(),labels[i],labels[i],i) for i,scheme in enumerate(options+('custom',))]
    k=options.index(args.paint)
    car['Finish']=k
    ui=car.id_properties_ui('Finish')
    ui.update(min=0,max=6,default=k,description='六组配色。选择自定义后，使用 Paint 与 Accent 调色。')
    try:ui.update(items=items)
    except (TypeError,ValueError):pass
    for key,col,description in [('Paint',schemes[args.paint][0],'车漆底色 / Custom body colour'),('Accent',schemes[args.paint][-1],'制动卡钳与主动翼片 / Custom accent')]:
        c=list(rgb(col))
        car[key]=c
        car.id_properties_ui(key).update(subtype='COLOR',min=0.,max=1.,default=c,description=description)
    def bind_channel(block,field,index,samples,special,source='Paint'):
        fc=block.driver_add(field,index) if index!=None else block.driver_add(field)
        dr=fc.driver
        def var(label,ctrl,sub=''):
            v=dr.variables.new();v.name=label;v.type='SINGLE_PROP'
            v.targets[0].id=car
            v.targets[0].data_path='["'+ctrl+'"]'+sub
        var('k','Finish')
        if index!=None:var('v',source,'['+str(index)+']')
        dr.expression=''.join([f'{x:.8f} if k=={j} else ' for j,x in enumerate(samples)])+special
    def set_triplet(block,field,slot):
        custom=('v','min(1,v*1.55+.012)','v*.412','v')[slot]
        for i in range(3):
            bind_channel(block,field,i,[rgb(schemes[s][slot])[i] for s in options],custom,'Accent' if slot==3 else 'Paint')
    base=shader(paint);trim_node=shader(blue)
    pearl=next(n for n in paint.node_tree.nodes if n.type=='VALTORGB' and abs(n.location.y-470)<.001)
    pearl.label='Finish  /  SENNA'
    for stop,slot in zip(pearl.color_ramp.elements,(0,0,1,2)):set_triplet(stop,'color',slot)
    set_triplet(paint,'diffuse_color',0)
    set_triplet(blue,'diffuse_color',3)
    set_triplet(trim_node.inputs['Base Color'],'default_value',3)
    set_triplet(base.inputs['Base Color'],'default_value',0)
    bind_channel(base.inputs['Metallic'],'default_value',None,[.55,.39,.39,.39,.39,.39],'.43')
    prop('Lights',0,1,1,'前灯与尾灯亮度 / Front and rear running lights')
    for lamp in (led,projector,ledred):
        bs=shader(lamp)
        def link_lamp(block,field,idx,formula):
            fc=block.driver_add(field,idx) if idx!=None else block.driver_add(field)
            drv=fc.driver
            v=drv.variables.new();v.name='k';v.type='SINGLE_PROP'
            v.targets[0].id=car;v.targets[0].data_path='["Lights"]'
            drv.expression=formula
        link_lamp(bs.inputs['Emission Strength'],'default_value',None,f"k*{lamp['luminance']:.6f}")
        for i,c in enumerate(list(lamp.diffuse_color)[:3]):
            factor=.33 if lamp==ledred else .14
            formula=f'{c:.8f}*({factor:.4f}+{1-factor:.4f}*k)'
            link_lamp(bs.inputs['Base Color'],'default_value',i,formula)
            link_lamp(lamp,'diffuse_color',i,formula)
    car.update_tag()
    bpy.context.view_layer.update()
colour_controls()

