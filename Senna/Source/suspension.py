"""Road to Race ride-height demonstration.

The public axle heights constrain the sprung body. The wishbones, steering
links and half shafts rotate around their inboard mounts. The line between
the two damper eyes is followed with a rotation and an axial stretch. This
represents the motion visually, without modelling hydraulic pressure, tyre
compliance, caster, camber change or spring rates.
"""
prop('Race',0.,1.,0.,'赛道车高 / Race ride height · −39 mm front · −30 mm rear')
RIDE={}
STEERING={}
def rod_solution(s,v,h=0.):
    # Solve in the pitched chassis frame. The track rod keeps its length
    # while the outer joint orbits the upright and the inner joint slides.
    a=rad(13)*v;b=math.asin(9./(RX-FX))*h
    px=FX-CENTER.x-106.*cos(a)+s*78.*sin(a)
    pz=329.+h*(39.-(CENTER.x-FX)*9./(RX-FX))
    x=px*cos(b)+pz*sin(b)-(FX-CENTER.x-129.)
    z=pz*cos(b)-px*sin(b)-336.
    y=-106.*sin(a)+s*(446.-78.*cos(a))
    r=sqrt(368.**2+7.**2)
    lateral=sqrt(r*r-z*z)
    yaw=s*(math.atan2(23.,lateral)-math.asin(x/hypot(23.,lateral)))
    roll=s*(math.asin(z/r)+math.atan2(7.,368.))
    slide=(y-s*sqrt(23.**2+lateral**2-x*x))*.001
    return slide,yaw,roll

def project_motion(side):
    # A compact polynomial for Blender's native driver expression evaluator.
    def row(t,h):return [t,h,t*t,h*t,h*h,t*t*t,h*t*t,h*h*t,h*h*h,t**4,h*t**3,h*h*t*t,h**3*t,h**4,t**5]
    p=[(t,h) for t in np.linspace(-1.,1.,19) for h in np.linspace(0.,1.,13)]
    A=np.array([row(t,h) for t,h in p])
    B=np.array([rod_solution(side,t,h) for t,h in p])
    C=np.linalg.lstsq(A,B,rcond=None)[0]
    formulas=[]
    # Horner form with integer coefficients keeps the expression below 240 bytes.
    for series in C.T:
        coeffs=np.rint(series*1e9).astype(int)
        poly=''
        for group in [[13],[8,12],[4,7,11],[1,3,6,10],[None,0,2,5,9,14]]:
            col=''
            for k in reversed(group):
                val=coeffs[k] if k is not None else 0
                if col:col=f'({col})*t'
                if val:col+=f'{val:+d}'
            if poly:poly=f'({poly})*h'
            if col:poly+=f'+({col})'
        formulas.append('1e-9*('+poly+')')
    return formulas

def rack(name,pivot):
    s=1 if pivot.y>0 else -1
    obj=empty(name,pivot,'Suspension',size=21)
    functions=project_motion(s)
    for (k,i),formula in zip([('location',1),('rotation_euler',2),('rotation_euler',0)],functions):
        drv=obj.driver_add(k,i).driver
        for symbol,control in [('t','Steer'),('h','Race')]:
            v=drv.variables.new();v.name=symbol;v.type='SINGLE_PROP'
            v.targets[0].id=car;v.targets[0].data_path='["'+control+'"]'
        expr=(f'({obj.location.y:.8f})+' if i==1 else '')+formula
        assert len(expr)<250
        drv.expression=expr
    STEERING[obj.name]=s
    return obj

def race_node(label,origin,parent,axis=None,ang=0.,drop=0.,curve_fit=None,stroke=None,basis_q=None):
    obj=empty(label,origin,parent,size=27)
    def bind_ride(k,ix,x,offset=0.):
        drv=obj.driver_add(k,ix).driver
        var=drv.variables.new();var.name='h';var.type='SINGLE_PROP'
        var.targets[0].id=car;var.targets[0].data_path='["Race"]'
        if isinstance(x,(list,tuple,np.ndarray)):
            a,b,c,d=x
            drv.expression=f'{a:.13f}+h*({b:.13f}+h*({c:.13f}+h*({d:.13f})))'
        else:drv.expression=f'{offset:.10f}+h*({x:.12f})'
    cfg={}
    if drop:
        cfg['drop']=drop
        bind_ride('location',2,drop,obj.location.z)
    if ang:
        obj.rotation_mode='AXIS_ANGLE'
        obj.rotation_axis_angle=(0.,*norm(axis))
        bind_ride('rotation_axis_angle',0,ang)
        cfg.update(axis=tuple(norm(axis)),radians=ang)
    if curve_fit is not None:
        obj.rotation_mode='QUATERNION'
        obj.rotation_quaternion=Q(curve_fit[0].tolist())
        for i in range(4):bind_ride('rotation_quaternion',i,curve_fit[:,i])
        cfg['curve']=[[float(x),float(z),-float(y),float(w)] for w,x,y,z in curve_fit]
    if stroke is not None:
        bind_ride('scale',2,stroke)
        cfg['stroke']=stroke.tolist()
    if basis_q:
        obj.rotation_mode='QUATERNION';obj.rotation_quaternion=basis_q
        cfg['basis']=basis_q
    RIDE[label]=cfg
    return obj
def attach_parts(dst,parts):
    for ob in parts:
        assert ob.parent and ob.parent.name=='Suspension', (ob.name,ob.parent)
        ob.location-=(V(ORIGINS[dst.name])-V(ORIGINS['Suspension']))*.001
        ob.parent=dst
def ride_height():
    # Wheel uprights are independent, preserving the tyre contact patches.
    # Choose pitch and heave from the two required axle deflections.
    pitch=-math.asin(9./(RX-FX))
    drop=(-39.+(CENTER.x-FX)*9./(RX-FX))*.001
    body=race_node('RCC II · sprung mass',CENTER,ROOT,Y,pitch,drop)
    for ob in list(car.children):
        if ob==body or ob.name.startswith('Upright.'):continue
        ob.parent=body
    # The exchanger visits parents before their children.
    order={ROOT:car,body.name:body,**ROOTS}
    ROOTS.clear();ROOTS.update(order)
    for name,chart in globals().get('LINK_GEOM',{}).items():
        parts,pivot,axis,ang,*damper=chart
        if 'tie rod.F.' in name:
            attach_parts(rack(name,pivot),parts)
            continue
        link0=race_node(name,pivot,'Suspension',axis,ang,curve_fit=(damper[1][:,:4] if damper else None))
        if damper:
            orient,k=damper
            basis0=race_node(name+' · direction',pivot,name,basis_q=Q(k[0,:4].tolist()).inverted()@orient)
            size0=race_node(name+' · stroke',pivot,basis0.name,stroke=k[:,4])
            link0=race_node(name+' · local',pivot,size0.name,basis_q=orient.inverted())
        attach_parts(link0,parts)
with section(name='01  |  Controls · select SENNA',sub='RCC II  |  Ride height'):
    ride_height()
log('RCC II',len(RIDE),'pivots')


RCC_LEFT=set(COLLECTIONS['RCC II.F.L'].objects) if 'RCC II.F.L' in COLLECTIONS else set()
def corner_assembly(obj):
    return CARPARTS[obj.name][1] in ('CCM-R.F.L','Caliper.F.L') or obj in RCC_LEFT

