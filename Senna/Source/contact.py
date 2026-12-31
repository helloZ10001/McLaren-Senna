"""A live contact patch computed in wheel coordinates. Tyres can roll without a flat spot
following the wheel around its axis. Authoring units here are metres.
"""
contacts={}
def wheelcontact(ob,front):
    label='Ground contact  |  '+('19' if front else '20')
    if label not in contacts:
        g=bpy.data.node_groups.new(label,'GeometryNodeTree');contacts[label]=g
        g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        def item(kind,x,y,label=''):
            nd=g.nodes.new(kind);nd.location=(x,y)
            if label:nd.label=label
            return nd
        def connect(v,nd,j):
            if isinstance(v,(float,int)):nd.inputs[j].default_value=v
            else:g.links.new(v,nd.inputs[j])
        def op(kind,x,y,a,b=None,c=None):
            nd=item('ShaderNodeMath',x,y)
            nd.operation=kind
            for i,k in enumerate((a,b,c)):
                if k!=None:connect(k,nd,i)
            return nd.outputs[0]
        geo=item('NodeGroupInput',220,475)
        dest=item('NodeGroupOutput',1190,476)
        pos=item('GeometryNodeInputPosition',-825,204)
        turns=item('ShaderNodeValue',-1100,-45,'Roll angle · rad')
        dr=turns.outputs[0].driver_add('default_value').driver
        x=dr.variables.new();x.name='distance';x.type='SINGLE_PROP'
        x.targets[0].id=car;x.targets[0].data_path='["Roll"]'
        dr.expression='distance/'+str(327.05 if front else 348.50)
        # If tyre rotates through −a about Y, up in its local frame is (sin a,0,cos a).
        sina=op('SINE',-868,-6,turns.outputs[0])
        cosa=op('COSINE',-868,-219,turns.outputs[0])
        vector=item('ShaderNodeCombineXYZ',-598,-109,'Surface normal')
        connect(sina,vector,0);connect(cosa,vector,2)
        elev=item('ShaderNodeVectorMath',-335,119,'Local height')
        elev.operation='DOT_PRODUCT'
        connect(pos.outputs[0],elev,0);connect(vector.outputs[0],elev,1)
        z=op('SUBTRACT',-109,120,-.319 if front else -.340,elev.outputs['Value'])
        dy=op('SMOOTH_MAX',110,115,z,0.,.0040)
        move=item('ShaderNodeVectorMath',396,98,'Loaded carcass')
        move.operation='SCALE'
        connect(vector.outputs[0],move,0);connect(dy,move,'Scale')
        place=item('GeometryNodeSetPosition',830,483)
        connect(move.outputs[0],place,'Offset')
        connect(geo.outputs[0],place,'Geometry')
        connect(place.outputs[0],dest,0)
    ob.modifiers.new('Contact patch  |  rolling',type='NODES').node_group=contacts[label]
    ob['Rolling radius']=float(327.05 if front else 348.50)

