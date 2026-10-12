"""Photo-led harness construction: plackart, forged borders, joints and buckles.

Measurements use the existing fitted envelopes. This changes the authored outer
design, not the 2-series donor assets or their skeletons.
"""

def refine_white_craft():
    if sc.get('white_craft_revision')==1:return
    def outset(fn,u,v,amount=.10):
        p=Vector(fn(u,v));du=Vector(fn(min(1,u+.001),v))-Vector(fn(max(0,u-.001),v))
        dv=Vector(fn(u,min(1,v+.001)))-Vector(fn(u,max(0,v-.001)))
        n=du.cross(dv).normalized()
        if n.dot(Vector((p.x,p.y,0)))<0:n=-n
        return p+n*amount
    def border(part,name,fn,bone,edge=0,width=.045):
        def ribbon(u,v):
            t=width*v if edge==0 else 1-width*v
            return outset(fn,u,t,.105)
        ob=grid(part,name+' inlaid gilt border',ribbon,96,4,1,bone,.075,.025,(2.3,.065))
        if part in ['knight','pants']:anatomical_skin(part,ob)
        else:skin(part,ob)
        return ob

    set_rig('knight');start=len(PARTS['knight'])
    def plackart(u,v):
        th=(u-.5)*2.35;top=.40+.31*abs(math.sin(th))**.85
        t=top*(1-v)+.97*v
        p=Vector(cuirass(.5+th/(2*math.pi),t))
        p.y+=.46+.18*math.sin(math.pi*v)+.30*max(0,math.cos(th))**20*math.sin(math.pi*v)
        return p
    grid('knight','White Knight raised swept plackart',plackart,144,56,0,'spine_04',.28,.045,(2.1,1.1))
    border('knight','White Knight plackart pointed upper hem',plackart,'spine_04',0,.032)
    tube('knight','White Knight plackart chased upper channel',[outset(plackart,i/144,.055,.085) for i in range(145)],.033,2,'spine_04',6)
    for sign in [-1,1]:
        # Two fine engraved sweeps follow the photo's lower breastplate curves.
        for row in range(2):
            path=[]
            for i in range(81):
                t=i/80;u=.5+sign*(.025+.405*t);v=.82-.52*t+.045*row
                path.append(outset(plackart,u,v,.05))
            tube('knight','White Knight continuous plackart chased sweep',path,.029,2,'spine_04',6)
            tube('knight','White Knight raised silver chase edge',[p+Vector((0,.038,0)) for p in path],.022,5,'spine_04',6)
    def belt(u,v):
        th=2*math.pi*u
        return (21.1*math.sin(th),2.3+20.7*math.cos(th),111.3-3.0*v)
    grid('knight','White Knight fitted waist leather belt',belt,160,6,3,'pelvis',.17,.04,(4.2,.22))
    for edge in [.10,.90]:
        path=[]
        for i in range(161):
            p=Vector(belt(i/160,edge));p.x*=1.004;p.y*=1.004;path.append(p)
        tube('knight','White Knight waist belt stitched seam',path,.035,6,'pelvis',6)
    for th in [-.66,.66,2.48,-2.48]:
        center=Vector((21.45*math.sin(th),2.3+21.05*math.cos(th),109.7))
        tangent=Vector((math.cos(th),-math.sin(th),0));up=Vector((0,0,1));normal=Vector((math.sin(th),math.cos(th),0))
        corners=[center+tangent*x+up*z for x,z in [(-1.25,-1.75),(1.25,-1.75),(1.25,1.75),(-1.25,1.75),(-1.25,-1.75)]]
        tube('knight','White Knight waist forged buckle',corners,.16,1,'pelvis',10)
        tube('knight','White Knight buckle tongue',[center-up*1.5+normal*.04,center+up*.7+normal*.08],.09,5,'pelvis',8)
    for ob in PARTS['knight'][start:]:anatomical_skin('knight',ob)

    # A shaped gilded shoulder rim is a structural strip, not a thick wire.
    for side,sign in [('l',1),('r',-1)]:
        a=BP['upperarm_'+side];b=BP['lowerarm_'+side]
        def shoulder_band(u,v,a=a,b=b,sign=sign):
            th=-sign*math.pi/2+(u-.5)*3.95;t=.18+.037*v
            radius=12*math.sqrt(max(.002,1-((t-.13)/.46)**2))
            return limb_point(a,b,t,th,radius*(.90+.10*math.sin(math.pi*u))+.13,radius+.48)
        ob=grid('knight',side+' White Knight forged pauldron border',shoulder_band,96,6,1,'upperarm_'+side,.09,.035,(2,.08));skin('knight',ob)
        # Front/back plate hinge pins, paired rather than scattered ornaments.
        for u in [.08,.92]:
            ob=rivet('knight',shoulder_band(u,.5),'upperarm_'+side,5,.23);skin('knight',ob)

    # Shallow radial fluting and broader metallic border on each vambrace sweep.
    set_rig('glove')
    for side,sign in [('l',1),('r',-1)]:
        a=BP['lowerarm_'+side];b=BP['hand_'+side]
        limb=fitted_limb('glove',a,b,.10,1.025,(6.15,6.4),(4.8,5.2),.48)
        for layer in range(3):
            def band(u,v,layer=layer):
                th=-sign*.80+(u-.5)*3.75;t=.18+layer*.23+.12*math.sin(th)+.095*(.80+.20*v)
                return limb(th,t,.30+.26*(1-(.80+.20*v))+.11)
            ob=grid('glove',side+' White Knight swept forearm gilt inlay '+str(layer),band,96,4,1,'lowerarm_'+side,.08,.024,(1.6,.055));skin('glove',ob)
        # Longitudinal polished ribs are subtly tapered, seated on the shell.
        for th0 in [-sign*.65,-sign*.95]:
            def rib(u,v,th0=th0):
                th=th0+(u-.5)*.052*math.sin(math.pi*v)**.6
                ridge=.32*max(0,math.cos(th+sign*.75))**14*math.sin(math.pi*(.06+.88*v))
                return limb(th,.06+.88*v,ridge+.18*(1-(.06+.88*v))**5+.055*math.sin(math.pi*u))
            ob=grid('glove',side+' White Knight forged vambrace longitudinal rib',rib,6,64,5,'lowerarm_'+side,.05,.015,(.06,1.1));skin('glove',ob)

    sc['white_craft_revision']=1
