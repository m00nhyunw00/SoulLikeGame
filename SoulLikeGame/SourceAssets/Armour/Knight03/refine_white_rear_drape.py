"""Short rear lining and smoothly overlapping seat tassets on one shared envelope."""

def refine_white_rear_drape():
    if sc.get('white_rear_drape')==1:return
    def is_old_rear(ob):
        name=ob.name.lower()
        if 'rear lining' in name:return True
        if 'split rear tasset' in name:return True
        if any(s in name for s in ['pointed tasset bottom','tasset fine longitudinal rim','tasset paired rivet']):
            return sum(ueco(v.co).y for v in ob.data.vertices)/len(ob.data.vertices)<0
        return False
    remove('pants',is_old_rear);set_rig('pants');start=len(PARTS['pants'])
    # The measured body seat reaches -10.04 cm in this bind. A curved lining
    # follows it with clearance; the metal is always farther out than the cloth.
    # Both use this same envelope so the woven layer cannot cut through a leaf.
    def envelope(x,z):
        v=max(0,min(1,(104-z)/20))
        y=-2.2-(9.2-.45*v)*math.sqrt(max(.04,1-(x/20.2)**2))
        y-=.58*math.sin(math.pi*v)
        return y
    for side,sign in [('l',1),('r',-1)]:
        def cloth(u,v,sign=sign):
            x=.65+(18.3-1.0*v)*u
            hem=84.6+3.5*u*u+.22*math.cos(3*math.pi*u)
            z=(104.7-.8*u)*(1-v)+hem*v
            fold=(.22*math.sin(4*math.pi*u+.3)+.10*math.sin(7*math.pi*u))*v
            y=envelope(x,z)+fold+.28
            return (sign*x,y,z)
        grid('pants',side+' White Knight short curved rear lining',cloth,48,36,6,'pelvis',.09,.02,(1.1,1.0))
        # A restrained rolled cloth edge follows the drape, not a rigid bar.
        tube('pants',side+' White Knight short rear lining stitched hem',[cloth(i/72,1) for i in range(73)],.040,6,'pelvis',6)
        for leaf in range(2):
            def panel(u,v,leaf=leaf,sign=sign):
                startx=.85 if leaf==0 else 9.0
                endx=10.4 if leaf==0 else 19.25
                # Gently taper the lower edge and round its Gothic point.
                taper=.45*math.sin(math.pi*u)*v
                x=startx+(endx-startx)*u-taper
                top=105.2-.75*leaf-.65*u
                bottom=(90.4+1.4*leaf)+1.6*u-3.5*math.sin(math.pi*u)**1.6
                z=top*(1-v)+bottom*v
                flute=.18*math.exp(-((u-.52)/.11)**2)*math.sin(math.pi*v)
                y=envelope(x,z)-.43-.20*leaf-flute-.10*(1-v)
                return (sign*x,y,z)
            grid('pants',side+' White Knight shaped rear tasset leaf '+str(leaf),panel,40,32,0,'pelvis',.24,.055,(.62,.95))
            # Fine border is seated on the lower edge, with silver side rolls.
            tube('pants',side+' White Knight rear tasset turned lower hem',[panel(i/72,1) for i in range(73)],.073,5,'pelvis',8)
            for edge in [0,1]:tube('pants',side+' White Knight rear tasset seated side rim',[panel(edge,i/48) for i in range(49)],.060,5,'pelvis',7)
            for u in [.15,.85]:
                p=Vector(panel(u,.16));p.y-=.09
                ob=rivet('pants',p,'pelvis',5,.16);ob.name=side+' White Knight rear tasset seated rivet'
    for ob in PARTS['pants'][start:]:anatomical_skin('pants',ob)
    sc['white_rear_drape']=1
    (P/'white_rear_drape_revision.json').write_text(json.dumps({'revision':17,'rear_cloth':'short curved split lining, shallow gravity folds, shaped hem','rear_plates':'four smoothly pointed overlapping tassets on a shared curved envelope','body_seat_back_minimum_cm':-10.04,'old_crossing_surfaces_removed':True,'verification':'awaiting actual Unreal movement checks'},indent=2))
