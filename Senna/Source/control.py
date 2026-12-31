"""Single root controller. No registered python callbacks, handlers or add-ons."""
CURRENT=coll('01  |  Controls · select SENNA')
ROOT='SENNA'
car=empty(ROOT,CENTER,size=230)
PARENT=car
car['Model']='McLaren Senna  |  P15  •  Road'
car['Scale']='metres   /   Z up   /   front faces −X'
car['Wheelbase_mm']=2670
def prop(name,low,high,default,description):
    car[name]=float(default)
    car.id_properties_ui(name).update(min=float(low),max=float(high),soft_min=float(low),soft_max=float(high),precision=3,default=float(default),description=description)
def bind(ob,channel,i,key,ratio,extra=0):
    dr=ob.driver_add(channel,i).driver
    v=dr.variables.new();v.name='q';v.type='SINGLE_PROP'
    v.targets[0].id=car;v.targets[0].data_path='["'+key+'"]'
    dr.expression=f'q*{ratio:.10f}+{extra:.10f}'
    ob[key+' · axis '+str(i)]=float(ratio)
def axis_control(name,origin,axis,degrees,key,parent=ROOT):
    ob=empty(name,origin,parent)
    ob.rotation_mode='AXIS_ANGLE'
    ob.rotation_axis_angle=(0,*norm(axis))
    bind(ob,'rotation_axis_angle',0,key,rad(degrees))
    return ob
def move_control(name,origin,axis,degrees,key,parent=ROOT):
    ob=empty(name,origin,parent)
    bind(ob,'rotation_euler',axis,key,rad(degrees))
    return ob
prop('Airbrake',0,1,0,'尾翼转动 / Rear wing deployment')
prop('Aero',0,1,0,'前主动翼片 / Front aero blade position')
prop('Steer',-1,1,0,'方向盘与前轮联动 / Steering input')
prop('Roll',-7200,7200,0,'车轮滚动距离（毫米） / Wheel travel in mm')
prop('Display',0,1,0,'仪表翻转 / Fold the instrument display')
for side in [-1,1]:
    tag=suffix(side)
    prop('Door'+tag,0,1,args.pose,('左' if side==-1 else '右')+'门 / Dihedral door')
    door=axis_control('Dihedral'+tag,(1405,side*753,748),(.50*side,-.8,.49070548*side),50.42171153,'Door'+tag)
    move_control('Active vane'+tag,(398,side*700,236),1,21,'Aero')
    for front in [True,False]:
        x,y,z=(FX,827*side,FZ) if front else (RX,809*side,RZ)
        mark=('.F' if front else '.R')+tag
        kn=empty('Upright'+mark,(x,y,z),ROOT)
        if front:bind(kn,'rotation_euler',2,'Steer',rad(13))
        w=empty('Spin'+mark,(x,y,z),kn.name)
        bind(w,'rotation_euler',1,'Roll',-1/(327.05 if front else 348.5))
move_control('Air brake',(4298,0,1082),1,-18.5,'Airbrake')
axis_control('Wheel column',(2020,-356,684),(1,0,.30),-172,'Steer')
move_control('Driver display',(1796,-356,735),1,88,'Display')
def pose(v=0,steer=0,wing=0,aero=0,roll=0,display=0):
    car['Door.L']=float(v);car['Door.R']=float(v)
    car['Steer']=float(steer);car['Airbrake']=float(wing);car['Aero']=float(aero)
    car['Roll']=float(roll);car['Display']=float(display)
    car.update_tag();bpy.context.view_layer.update()

