"""Pair of timed chain drives. The sample charts encode the closed working
path as ordinary Blender F-curves. Only the pitch phase is a parameter.
Reference ratio 2:1. The sprocket sizes and chain layout illustrate the motion.
"""
THROWS=16
PITCHES=116
class LoopDrive:
    def __init__(self,side,layer):
        suffix='L' if side<0 else 'R'
        self.side=side;self.layer=layer
        shafts=['Crankshaft']+['Camshaft · '+('Intake' if k<0 else 'Exhaust')+'.'+suffix for k in [side,-side]]
        self.shafts=shafts
        self.centers=[ORIGINS[key]+X*layer for key in shafts]
        low,high=6.4,10.3
        for _ in range(27):
            p=.5*(low+high)
            z=self.build(p)
            if z<p*PITCHES:high=p
            else:low=p
        self.length=self.build((low+high)*.5)
        self.pitch=self.length/PITCHES
        # Approximate link-centre motion to much better than a pin diameter.
        self.sampled=[]
        for t in lin(PITCHES*8,0.,PITCHES):
            a,b=self.point(t),self.point(t+1.)
            c=(a+b)*.5
            d=b-a;angle=atan2(d.z,d.y)
            self.sampled.append([t,(c.y-origin.y)*.001,(c.z-origin.z)*.001,angle])
        self.curves=np.array(self.sampled,'f')
        self.curves[:,3]=np.unwrap(self.curves[:,3])
    def build(self,p):
        self.path=[];rs=[p*THROWS/tau,p*THROWS/pi,p*THROWS/pi]
        tangents=[];self.radius=rs;self.align=[None]*3
        C=self.centers
        for j,c in enumerate(C):
            v=C[(j+1)%3]-c
            t=(rs[j]-rs[(j+1)%3])/v.length
            d=v.normalized()
            tangents.append(d*t+d.cross(X)*sqrt(1-t*t))
        s=0.
        for j,c in enumerate(C):
            i=(j+1)%3
            a=c+tangents[j]*rs[j]
            b=C[i]+tangents[j]*rs[i]
            l=(b-a).length
            self.path.append((s,s+l,a,b,None,None))
            s+=l
            alpha=atan2(tangents[j].z,tangents[j].y)
            beta=atan2(tangents[i].z,tangents[i].y)
            diff=(beta-alpha)%tau
            self.align[i]=alpha-s/rs[i]
            self.path.append((s,s+diff*rs[i],C[i],alpha,rs[i],diff))
            s+=diff*rs[i]
        return s
    def point(self,t):
        d=(t%PITCHES)*self.pitch
        for s0,s1,a,b,r,f in self.path:
            if d>s1:continue
            t=(d-s0)/(s1-s0)
            if r is None:return lerp(a,b,t)
            return a+V((0,r*cos(b+f*t),r*sin(b+f*t)))
        return self.path[0][2]
    def driver(self,ob,offset):
        x=f'fmod(q*{THROWS/360:.14f}+{offset}.0,{PITCHES}.0)'
        for (path,index),col in zip([('location',1),('location',2),('rotation_euler',0)],[1,2,3]):
            fc=ob.driver_add(path,index)
            dr=fc.driver;v=dr.variables.new();v.name='q';v.type='SINGLE_PROP'
            v.targets[0].id=car;v.targets[0].data_path='["Crank"]'
            dr.expression=x
            for mod in list(fc.modifiers):fc.modifiers.remove(mod)
            take=np.r_[True,np.abs(np.diff(self.curves[:,col].astype('d'),n=2))>(1.1e-7 if col<3 else 2.e-6),True]
            knots=self.curves[take][:,[0,col]].tolist()
            pts=fc.keyframe_points
            pts.clear()
            pts.add(len(knots))
            for point,pair in zip(pts,knots):
                point.co=pair
                point.interpolation='LINEAR'
            fc.update()
            assert abs(fc.keyframe_points[0].co.y-knots[0][1])<.00001
        MOTIONS[ob.name]=('chain',offset,self.side,ob.location.copy())
    def hardware(self):
        for j,(key,c) in enumerate(zip(self.shafts,self.centers)):
            with section(parent=key):
                radius=self.radius[j];teeth=THROWS if j==0 else 2*THROWS
                points=[]
                for a in ang(teeth):
                    for f,h in [(-.5,1.67),(-.349,1.65),(-.23,-.68),(-.142,-1.89),(0,-2.57),(.142,-1.89),(.23,-.68),(.349,1.65)]:
                        th=self.align[j]+a+f*tau/teeth
                        points.append(c-X*2.35+V((0,cos(th),sin(th)))*(radius+h))
                extrude('Drive  |  '+str(teeth)+'T sprocket',crank_material,points,X*4.7,.29)
                if not j:
                    dot('Drive  |  keyed boss',alloy,c,X,15.4,10.9,40,bevel=.99)
                    continue
                dot('Drive  |  hub boss',darkmetal,c,X,26,9.2,44,bevel=1.04)
                ring('Drive  |  phaser',magnesium,c-X*4.44,X,16.3,31.7,4.81,52,.76)
                ring('Drive  |  oil channel',race_material,c-X*6.8,X,24.5,26.2,1.11,44,.26)
                for f in ang(6):
                    p=c+V((0,cos(f),sin(f)))*29.2
                    dot('Drive  |  recess',trim,p-X*6.7,X,3.76,1.4,14)
                nutsring('Drive  |  adjusters',c-X*7.7,-X,21.3,6,2.9,2.7)
                dot('Drive  |  cap',alloy,c-X*8.2,-X,14,3.6,38,bevel=.71)
                dot('Drive  |  cap bolt',crank_material,c-X*11,X,8.7,4.85,12,bevel=.55)
                dot('Drive  |  socket',trim,c-X*13.3,X,5.65,1.2,6)
        with section(parent='V8 internals'):
            for j in (0,4):
                _,_,a,b,_,_=self.path[j]
                d=norm(b-a)
                inside=X.cross(d)
                pts=[lerp(a,b,t) for t in (.148,.832)]
                beam('Drive  |  runner',trim,*[q+inside*5.46 for q in pts],10,3.9,.77,X)
                beam('Drive  |  chain guide',magnesium,*[q+inside*12. for q in pts],8.45,9.,1.34,X)
                for k in (.08,.895):
                    c=lerp(*pts,k)+inside*18
                    dot('Drive  |  pivot',magnesium,c,X,8.15,9.89,22,bevel=.9)
                    dot('Drive  |  bolt',bolt,c-X*6,X,5.2,3.48,6)
                if j==0:
                    c=lerp(*pts,.52)+inside*15.
                    cylinder('Drive  |  hydraulic tensioner',darkmetal,c+inside*6,c+inside*40,7.95,20,1.08)
                    cylinder('Drive  |  plunger',alloy,c-inside*3,c+inside*14,5.84,16,.6)
    def links(self):
        p=self.pitch
        c=origin+X*self.layer
        for i in range(PITCHES):
            tag='Timing'+suffix(self.side)+'.%03d'%i
            ob=empty(tag,c,'V8 internals')
            self.driver(ob,i)
            plates=Batch();pins=Batch()
            across=4.78 if i%2 else 3.26
            q=[(-.83,0),(-.71,-.28),(-.495,-.38),(-.193,-.269),(0,-.25),(.194,-.269),(.5,-.38),(.71,-.28),(.83,0),(.71,.28),(.5,.38),(.18,.261),(0,.248),(-.18,.261),(-.5,.38),(-.71,.28)]
            for sign in (-1,1):
                shape=[c+X*(sign*across-.585)+Y*(y*p)+Z*(z*p) for y,z in q]
                plates.add(*extrusion(shape,X*1.17))
            a=c-Y*(p*.5)
            pins.grid(lathe_rows(a,X,[(-6.,1.61),(-5.35,1.85),(-2.47,1.85),(-2.36,2.31),(2.36,2.31),(2.47,1.85),(5.35,1.85),(6.,1.61)],detail(12,7)),True,False,True,flip=True)
            with section(parent=ob):
                ma=race_material if i in (1,2,49,70) else bolt if i%2 else darkmetal
                if not DRAFT:
                    plates.done('Timing  |  side plates',ma,autosharp=.72,bevel=.13 if HD else 0,nbev=1)
                    pins.done('Timing  |  roller pin',crank_material,autosharp=.71)
                else:
                    plates.extend(pins);plates.done('Timing  |  link',ma,autosharp=.68)
CHANNELS={}
def chain_sample(cfg,angle,rotate=False):
    _,offset,sign,base=cfg
    chain=CHANNELS[sign]
    u=(angle/tau*THROWS+offset)
    a,b=chain.point(u),chain.point(u+1)
    if not rotate:return 'translation',gl_axis(((a+b)*.5-origin)*.001)
    diff=b-a
    alpha=atan2(diff.z,diff.y)
    return 'rotation',[sin(alpha*.5),0.,0.,cos(alpha*.5)]
for bank in (-1,1):
    with section(sub='V8  |  Timing drive'+suffix(bank)):
        ch=LoopDrive(bank,-244.2 if bank<0 else -258.63)
        CHANNELS[bank]=ch
        ch.hardware()
        ch.links()

