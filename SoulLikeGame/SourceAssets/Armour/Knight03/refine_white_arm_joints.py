"""Remove duplicate cuffs, seat sleeves and move the wing motif off the elbow."""

def refine_white_arm_joints():
    if sc.get('white_arm_joints')==1:return
    from mathutils.bvhtree import BVHTree
    # The actual player-derived leather hand already covers palm and fingers.
    # A second, oversized donor glove was the torn-looking cuff in Unreal.
    remove('glove',lambda o:o.name.startswith('Reference-fitted'))

    # Seat the chest's long flexible sleeve under the independently fitted
    # vambrace. Transfer the actual underlying skin rather than retaining the
    # donor padding's corrective-bone deformation at this overlap.
    bodymap={b['name']:b for b in D['bones']}
    refmap={b['name']:b for b in REFS['knight']['bones']}
    transforms={n:matrix(b['world'])@matrix(bodymap[n]['world']).inverted() for n,b in refmap.items() if n in bodymap}
    points=[];weights=[]
    for pos,source in zip(D['positions'],D['weights']):
        p=Vector(pos);out=Vector();ws={}
        for bi,w in source:
            b=D['bones'][bi]
            while b['name'] not in transforms and b['parent']>=0:b=D['bones'][b['parent']]
            n=b['name'];out+=(transforms[n]@p)*w;ws[n]=ws.get(n,0)+w
        points.append(out);weights.append(ws)
    tree=BVHTree.FromPolygons(points,D['triangles'],all_triangles=True)
    fitted=0
    for ob in PARTS['knight']:
        if not ob.name.startswith('White Knight fitted mail'):continue
        groups={g.name:g for g in ob.vertex_groups}
        for v in ob.data.vertices:
            p=ueco(v.co);side='l' if p.x>0 else 'r'
            a=Vector(refmap['lowerarm_'+side]['world']['translation']);b=Vector(refmap['hand_'+side]['world']['translation'])
            t=(p-a).dot(b-a)/(b-a).length_squared
            radial=(p-a-(b-a)*t).length
            if t<.025 or t>1.16 or radial>13:continue
            hit,n,idx,dist=tree.find_nearest(p)
            ids=D['triangles'][idx];aa,bb,cc=[points[i] for i in ids]
            ab=bb-aa;ac=cc-aa;ap=hit-aa;den=ab.dot(ab)*ac.dot(ac)-ab.dot(ac)**2
            if abs(den)<1e-12:coeff=[1.,0.,0.]
            else:
                q=(ac.dot(ac)*ap.dot(ab)-ab.dot(ac)*ap.dot(ac))/den
                r=(ab.dot(ab)*ap.dot(ac)-ab.dot(ac)*ap.dot(ab))/den
                coeff=[max(0,1-q-r),max(0,q),max(0,r)]
            direction=(p-hit).normalized() if dist>.001 else n.normalized()
            v.co=blendco(hit+direction*.30)
            ws={}
            for i,c in zip(ids,coeff):
                for name,w in weights[i].items():ws[name]=ws.get(name,0)+c*w
            total=sum(ws.values());assert total>.1
            for g in ob.vertex_groups:g.remove([v.index])
            for name,w in ws.items():
                if name not in groups:groups[name]=ob.vertex_groups.new(name=name)
                groups[name].add([v.index],w/total,'REPLACE')
            fitted+=1
        finish(ob,0,0)
    remove('knight',lambda o:any(s in o.name.lower() for s in ['couter bowl','elbow chased lip','swept elbow leaf','elbow leaf rolled edge']))
    set_rig('knight')
    for side,sign in [('l',1),('r',-1)]:
        a=BP['lowerarm_'+side];b=BP['hand_'+side];aa,bb,axis,ss,ff=frame(a,b)
        outward=Vector((sign,0,0));theta=math.atan2(outward.dot(ss),outward.dot(ff))
        def couter(u,v,a=a,axis=axis,ss=ss,ff=ff,theta=theta):
            length=(v-.5)*9.0;angle=theta+(u-.5)*2.65
            radius=6.35*math.sqrt(max(.1,1-(length/7.0)**2))
            return a+axis*length+(ss*math.sin(angle)+ff*math.cos(angle))*radius
        ob=grid('knight',side+' White Knight compact rounded elbow couter',couter,40,24,0,'lowerarm_'+side,.24,.055,(1.0,.7))
        for edge in [0,1]:tube('knight',side+' White Knight compact couter turned lip',[couter(i/64,edge) for i in range(65)],.075,5,'lowerarm_'+side,8)
        for u in [.08,.92]:rivet('knight',couter(u,.5),'lowerarm_'+side,5,.17)

    set_rig('glove')
    profile=np.asarray(json.loads((P/'white_knight_measured_clearances.json').read_text())['glove']['measured_radius_cm'])
    for side,sign in [('l',1),('r',-1)]:
        a=BP['lowerarm_'+side];b=BP['hand_'+side];aa,bb,axis,ss,ff=frame(a,b)
        outward=Vector((sign,0,0));theta=math.atan2(outward.dot(ss),outward.dot(ff))
        def surface(th,t,lift=0,a=a,b=b,axis=axis,ss=ss,ff=ff):
            f=max(0,min(1,(t-.10)/.925))*40;k=min(39,int(f));q=f-k
            radius=profile[k]*(1-q)+profile[k+1]*q
            return a+(b-a)*t+ss*math.sin(th)*(radius[0]+lift)+ff*math.cos(th)*(radius[1 if math.cos(th)>=0 else 2]+lift)
        # Three elongated, overlapping plate feathers start on the lower
        # forearm and sweep back. Their roots are seated on the shell and their
        # tips stay well below the elbow; the wrist hinge remains unobstructed.
        for row in range(3):
            def feather(u,v,row=row,theta=theta):
                t0=.79-row*.028;t1=.37+row*.095
                t=t0+(t1-t0)*v
                width=.17*math.sin(math.pi*(.07+.925*v))**.60
                th=theta+.22*(row-1)+.09*v+width*(2*u-1)
                lift=.20+(1.8-.35*row)*v*v+.12*math.sin(math.pi*u)*math.sin(math.pi*v)
                return surface(th,t,lift)
            ob=grid('glove',side+' White Knight swept outer forearm feather '+str(row),feather,14,32,0,'lowerarm_'+side,.20,.035,(.3,.8))
            for edge in [0,1]:tube('glove',side+' White Knight forearm feather fine silver edge',[feather(edge,i/48) for i in range(49)],.048,5,'lowerarm_'+side,7)
            tube('glove',side+' White Knight forearm feather central chase',[feather(.5,.12+.78*i/48) for i in range(49)],.027,1,'lowerarm_'+side,6)
        # Keep the hardware on the same plate transform, including the existing
        # vambrace rivets whose donor weights previously differed from its rim.
        bones={x['name']:Vector(x['world']['translation']) for x in REFS['glove']['bones']}
        for ob in PARTS['glove']:
            if not ob.name.startswith('Peened rivet'):continue
            center=sum((ueco(v.co) for v in ob.data.vertices),Vector())/len(ob.data.vertices)
            if center.x*sign<=0:continue
            t=(center-a).dot(b-a)/(b-a).length_squared
            if .08<t<.9:anatomical_skin('glove',ob)
    sc['white_arm_joints']=1
    (P/'white_arm_joint_revision.json').write_text(json.dumps({'revision':16,'duplicate_reference_glove_removed':True,'sleeve_vertices_fitted':fitted,'sleeve_rest_clearance_cm':.30,'elbow_leaf_objects_removed':True,'wing_location':'outer lower forearm, clear of elbow and wrist'},indent=2))
