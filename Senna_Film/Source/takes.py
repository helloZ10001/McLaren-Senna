"""Source camera paths for the 15 original native 4K takes. Retain every
sample once in the 30 fps edit. No image morphs, interpolation or duplication.
The long orbit takes the same path on each side as the original project."""
def classic():
    def ease(t):return .55*t+.45*step(t)
    def curve(t,a,b):return [mix(x,y,t) for x,y in zip(a,b)]
    def orb(c,r,h,degrees):return orbit(c,r,degrees,h)
    def take(label,duration,stage='00'):
        def register(fn):
            frames=int(duration*24)
            def wrapped(t):
                fn(t*(frames-1)/frames)
                if label=='Dihedral':
                    marker('hinge',(0,0,0),D.objects['Dihedral.R'])
                    marker('lift',(850,135,1),D.objects['Dihedral.R'])
                if label in ('Pilot','Display'):
                    marker('display',(0,0,0),D.objects['Driver display'])
                if label=='Wheel':
                    marker('centre',(0,-115,0),D.objects['Upright.F.L'])
                if label=='Disc':
                    marker('caliper',(1364,-904,323));marker('disc',(1101,-886,365))
                if label=='Suspension':
                    marker('damper',(1282,-557,402))
                if label=='ValveTrain':
                    marker('hub',(2964,-196,565))
                if label=='Bores':
                    marker('wrist',(0,0,0),D.objects['Piston L2'])
                if label=='CylinderHead':
                    marker('head',(3173.5,-177,511))
                if label=='TwinTurbo':
                    marker('turbo',(3288,-397,429))
                if label=='Airbrake':
                    marker('hinge',(0,-382,0),D.objects['Air brake'])
                    marker('flap',(154,-360,27),D.objects['Air brake'])
            shot(label,frames,stage,studio_quality)(wrapped)
            return fn
        return register
    def record(eye,at,mm,near=.015,**ctl):
        doors=ctl.pop('Doors',0.)
        pose(**{k:float(ctl.get(k,doors if k.startswith('Door.') else 0.)) for k in (
           'Door.L','Door.R','Aero','Display','Airbrake','Steer','Roll','Race','Crank','Explode',
           'FrontService','OilService','Fuel','Coolant')})
        lens(eye,at,mm,near=near)
    @take('Approach',4.)
    def front(t):
        # Match the closing frame at the start of a loop.
        u=.21*t+.79*step(t)
        a=42.16-50.*u
        d=8444.-1575.*u
        pos=orb((2190,0),d,mix(2180,901,u),a)
        record(pos,(2190-390*u,0,554+25*u),57+1.*u,Steer=.45*step(t,.35,.9))
    
    @take('Dihedral',4.)
    def doors(t):
        # Low approach from the passenger side, easing up into a top three-quarter.
        u=ease(t);q=step(t,.083,.72)
        pos=orb((2140,0),mix(7800,8670,u),mix(1420,2965,u),mix(-20,-62,u))
        record(pos,(2140,0,593+205*q),mix(54,56,u),Steer=.45*(1-step(t,0,.47)),
            **{'Door.L':q,'Door.R':step(t,.035,.65)})
    
    @take('Pilot',3.,'02')
    def cabin(t):
        u=ease(t)
        record(curve(u,(2561,83,934),(2455,-265,910)),
             curve(u,(1785,-68,611),(1814,-277,633)),mix(20.,24.,u),Doors=1.-step(t,.04,.74))
    
    @take('Display',2.25,'02')
    def dashboard(t):
        u=ease(t)
        record(curve(u,(2437,-325,889),(2387,-376,911)),
             curve(u,(1783,-361,703),(1779,-356,723)),mix(34,40,u),
             Display=step(t,.155,.765))
    
    @take('Wheel',2.25)
    def wheel(t):
        u=ease(t)
        pos=orb((1214,-827),2110-235*u,540+186*u,55+34*u)
        record(pos,(1214,-834,325),56.-5.5*u,Steer=.06+.91*step(t,.06,.92))
    
    @take('Disc',2.,'05')
    def brake(t):
        u=ease(t)
        pos=orb((1214,-857),1440-100*u,540-138*u,89+37*u)
        record(pos,(1214,-857,319),53.,Roll=910*t)
    
    @take('Suspension',2.5,'06')
    def suspension(t):
        u=ease(t);h=step(t,.135,.835)
        pos=orb((1214,-579),1850,801+220*u,139+24*u)
        record(pos,(1214,-579,371-19*h),47+4*u,Race=h,Steer=-.41+.67*step(t))
    
    @take('TwinTurbo',3.,'03')
    def power(t):
        u=ease(t)
        pos=orb((3530,-30),2640-134*u,1260+680*u,166-46*u)
        record(pos,(3550,-18,530),37.1+2*u)
    
    @take('ValveTrain',4.5,'04')
    def chains(t):
        u=ease(t)
        pos=orb((3241,0),1600-160*u,893-213*u,45-62*u)
        record(pos,(3241,0,447),48.,Crank=720*t)
    
    @take('Bores',3.0,'08')
    def bores(t):
        u=ease(t)
        pos=curve(u,(3690,-962,1525),(3170,-928,1330))
        target=curve(u,(3256,-18,394),(3228,-139,482))
        record(pos,target,40.2+23.8*u,Crank=540*t)
    
    @take('CylinderHead',2.5,'09')
    def chambers(t):
        u=ease(t)
        pos=curve(u,(2942,-903,1168),(3438,-682,1326))
        record(pos,(3236,-196,552),42+2*u,Crank=540.+450*t)
    
    @take('Disassembly',3.5)
    def breakout(t):
        u=ease(t);e=step(t,.045,.907)
        pos=orb((2350,0),mix(8280,15050,e),mix(2760,7880,e)+460*u,46+31*u)
        record(pos,(2270+60*e,0,600+636*e),mix(54,53,e),.018+8.*e,Explode=e)
    
    @take('Assembly',3.25)
    def reassemble(t):
        u=ease(t);e=1.-step(t,.076,.96)
        pos=orb((2390,0),mix(8670,14660,e),mix(2180,7620,e),111+32*u)
        record(pos,(2570-180*e,0,566+660*e),mix(55,52,e),.018+8.*e,Explode=e)
    
    @take('Airbrake',2.5)
    def wing(t):
        u=ease(t);h=step(t,.11,.83)
        pos=curve(u,(6400,-3030,1720),(4960,-3130,1280))
        record(pos,(4262,-293,981+41*h),mix(56,54,u),Airbrake=h,Aero=h,Race=h)
    
    @take('Profile',6.25)
    def rear(t):
        u=.21*t+.79*step(t)
        a=mix(151.,42.16,u)
        r=mix(8530.,8444.,u)+710*sin(pi*u)
        h=1.-step(t,.255,.729)
        target=(mix(2570,2190,u),0,mix(556,554,u))
        pos=orb(target,r,1210+970*u-590*sin(pi*u),a)
        record(pos,target,57.,Airbrake=1.-step(t,.078,.512),Aero=h,Race=h)
    
    
def studio_quality():
    c=scene.cycles
    c.diffuse_bounces=3;c.glossy_bounces=5;c.max_bounces=9
    c.transparent_max_bounces=14;c.sample_clamp_indirect=6.
classic()
