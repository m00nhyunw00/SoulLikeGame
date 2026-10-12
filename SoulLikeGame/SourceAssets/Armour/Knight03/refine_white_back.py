"""Complete the unseen back as an articulated continuation of the photo harness.

All surfaces use the existing measured fit. The front reference design is not
copied: swept Gothic backplates, posterior cuisse lames and hinged calf shells
are individually authored, with seated borders and functional fastening points.
"""
def refine_white_back():
    if sc.get('white_back_construction')==1:return
    def rigid(ob,bone):
        ob.vertex_groups.clear();group=ob.vertex_groups.new(name=bone)
        group.add(list(range(len(ob.data.vertices))),1.,'REPLACE')
        ob['rigid_bone']=bone
    def normal_out(fn,u,v,amount):
        p=Vector(fn(u,v));du=Vector(fn(min(1,u+.001),v))-Vector(fn(max(0,u-.001),v))
        dv=Vector(fn(u,min(1,v+.001)))-Vector(fn(u,max(0,v-.001)))
        n=du.cross(dv).normalized()
        if n.dot(Vector((p.x,p.y,0)))<0:n=-n
        return p+n*amount
    def seated_border(part,name,fn,bone,width=.024,edge=1,mat=1):
        def strip(u,v):return normal_out(fn,u,(1-width*v) if edge else width*v,.065)
        ob=grid(part,name,strip,80,3,mat,bone,.06,.02,(1.6,.05))
        if part=='knight':anatomical_skin(part,ob)
        else:rigid(ob,bone)
        return ob

    # Split the old continuous body shell into a breastplate and three overlapping
    # backplates. The neck/armhole and waist edges retain their measured positions.
    remove('knight',lambda o:'swept keeled breast and backplate' in o.name)
    set_rig('knight');start=len(PARTS['knight'])
    grid('knight','White Knight swept keeled breastplate',lambda u,v:cuirass(.25+.5*u,v),128,80,0,'spine_04',.32,.055,(1.95,1.7))
    for layer in range(3):
        def dorsal(u,v,layer=layer):
            theta=math.pi/2+math.pi*u;center=math.sin(math.pi*u)
            low=[.43+.12*center**3,.74+.06*center**2,1.][layer]
            high=[0.,.38+.105*center**3,.70+.04*center**2][layer]
            t=high+(low-high)*v
            p=Vector(cuirass((.75+.5*u)%1,t))
            radial=Vector((math.sin(theta),math.cos(theta),0))
            # Broad forged ridges converge towards the waist; they are part of
            # the plate surface, not floating decorative wire.
            s=abs(2*u-1);flute=.36*math.exp(-(s/.075)**2)
            for k in range(2):
                track=.24+.235*k-.12*t
                flute+=(.26-.04*k)*math.exp(-((s-track)/.055)**2)
                flute-=.055*math.exp(-((s-track-.075)/.028)**2)
            lift=(.14+.19*(1-v)+flute*math.sin(math.pi*v)**.65)*math.sin(math.pi*u)**.45
            if layer==0:lift*=min(1,v*12)
            p+=radial*lift
            return p
        ob=grid('knight','White Knight sculpted dorsal overlap '+str(layer),dorsal,112,32,0,'spine_04',.28,.045,(2.0,.6))
        if layer<2:seated_border('knight','White Knight dorsal swept gilt hem '+str(layer),dorsal,'spine_04',.025)
        for u in [.045,.955]:
            for v in [.17,.82]:rivet('knight',normal_out(dorsal,u,v,.10),'spine_04',5,.19)
    for ob in PARTS['knight'][start:]:anatomical_skin('knight',ob)

    # The rear thigh armour is shingled and tapers into a flexible knee hollow.
    # Plates use the thigh bone, so the manufactured hems cannot become wavy
    # through nearest-surface transfer from unrelated corrective bones.
    remove('pants',lambda o:'rear cuisse shell' in o.name)
    set_rig('pants')
    for side,sign in [('l',1),('r',-1)]:
        a=BP['thigh_'+side];b=BP['calf_'+side]
        limb=fitted_limb('pants',a,b,.10,.97,(8.6,9.2),(6.7,7.5),.46)
        bone='thigh_'+side
        for layer in range(3):
            def posterior(u,v,layer=layer):
                theta=math.pi+(u-.5)*3.22
                t=layer*.292+.385*v
                t=min(1,t+.018*math.cos((u-.5)*math.pi*2)*v)
                lift=.12+.10*(1-v)+.34*math.exp(-((u-.5)/.075)**2)*math.sin(math.pi*v)
                return limb(theta,t,lift)
            ob=grid('pants',side+' White Knight articulated posterior cuisse '+str(layer),posterior,56,20,0,bone,.26,.045,(1.7,.65));rigid(ob,bone)
            seated_border('pants',side+' White Knight posterior cuisse forged hem '+str(layer),posterior,bone,.036,1,5)
            for u in [.08,.92]:
                ob=rivet('pants',posterior(u,.18),bone,5,.20);rigid(ob,bone)
        for k,t0 in enumerate([.25,.70]):
            def backstrap(u,v,t0=t0):
                return limb(math.pi+(u-.5)*2.50,t0+.039*v,.30)
            ob=grid('pants',side+' White Knight posterior cuisse leather fastening '+str(k),backstrap,64,3,3,bone,.12,.025,(1.5,.075));rigid(ob,bone)
            # Flat buckle sits on the rear outer side, with a real center tongue.
            for u0 in [.15,.85]:
                path=[backstrap(u,v) for u,v in [(u0-.045,-.12),(u0+.045,-.12),(u0+.045,1.12),(u0-.045,1.12),(u0-.045,-.12)]]
                ob=tube('pants',side+' White Knight cuisse buckle',path,.11,1,bone,8);rigid(ob,bone)
                ob=tube('pants',side+' White Knight cuisse buckle tongue',[backstrap(u0,-.05),backstrap(u0,.72)],.065,5,bone,6);rigid(ob,bone)

    # Rear greaves have a medial ridge, curved calf panel and two posterior ankle
    # lames. The shoe's closed heel/sole remain intact below the articulation.
    remove('boot',lambda o:'hinged rear greave' in o.name)
    set_rig('boot')
    for side,sign in [('l',1),('r',-1)]:
        a=BP['calf_'+side];b=BP['foot_'+side];bone='calf_'+side
        limb=fitted_limb('boot',a,b,.14,1.06,(7.4,7.8),(4.5,5.0),.42)
        def calfback(u,v):
            theta=math.pi+(u-.5)*3.30
            t=.91*v
            ridge=.36*math.exp(-((u-.5)/.07)**2)*math.sin(math.pi*v)**.6
            ridge+=.18*(math.exp(-((u-.27)/.05)**2)+math.exp(-((u-.73)/.05)**2))*math.sin(math.pi*v)
            return limb(theta,t,.08+ridge)
        ob=grid('boot',side+' White Knight shaped hinged calf backplate',calfback,72,48,0,bone,.28,.055,(1.6,1.9));rigid(ob,bone)
        for edge in [0,1]:seated_border('boot',side+' White Knight rear greave flared hem',calfback,bone,.025,edge)
        for layer in range(2):
            def ankle(u,v,layer=layer):
                theta=math.pi+(u-.5)*3.30
                t=.80+layer*.092+.13*v
                return limb(theta,min(1.0,t),.26+.18*(1-v))
            ob=grid('boot',side+' White Knight posterior ankle articulation '+str(layer),ankle,56,10,0,bone,.23,.035,(1.6,.2));rigid(ob,bone)
            seated_border('boot',side+' White Knight rear ankle turned lip',ankle,bone,.055,1,5)
        for level in [.21,.64]:
            # The lateral seam is secured by a short hinge and a leather catch.
            for th in [math.pi-1.49,math.pi+1.49]:
                p=limb(th,level,.20)
                ob=tube('boot',side+' White Knight greave hinge pin',[p+Vector((0,0,-.85)),p+Vector((0,0,.85))],.19,5,bone,10);rigid(ob,bone)
            def catch(u,v,level=level):return limb(math.pi+(u-.5)*2.5,level+.043*v,.25)
            ob=grid('boot',side+' White Knight rear greave recessed leather catch',catch,64,3,3,bone,.10,.025,(1.5,.07));rigid(ob,bone)
            for u0 in [.15,.85]:
                path=[catch(u,v) for u,v in [(u0-.04,-.10),(u0+.04,-.10),(u0+.04,1.1),(u0-.04,1.1),(u0-.04,-.10)]]
                ob=tube('boot',side+' White Knight calf catch buckle',path,.095,1,bone,8);rigid(ob,bone)
    sc['white_back_construction']=1
