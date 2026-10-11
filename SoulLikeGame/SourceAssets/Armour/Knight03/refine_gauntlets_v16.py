"""Smooth continuous vambraces and properly fitted articulated gauntlet lames."""
def refine_gauntlets():
    from mathutils.bvhtree import BVHTree
    if any(o.get('gauntlet_revision')==21 for o in PARTS['glove']):return
    original=next(o for o in PARTS['glove'] if o.name.startswith('Reference-fitted'))
    for ob in list(PARTS['glove']):
        if ob!=original:PARTS['glove'].remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
    ref=REFS['glove'];bones={b['name']:Vector(b['world']['translation']) for b in ref['bones']}
    original.data.calc_loop_triangles();tris=[tuple(t.vertices) for t in original.data.loop_triangles];positions=[v.co.copy() for v in original.data.vertices]
    tree=BVHTree.FromPolygons(positions,tris,all_triangles=True)
    def contact(origin,direction,fallback,margin):
        p,n,i,d=tree.ray_cast(blendco(origin),blendco(direction),10)
        return Vector(origin)+Vector(direction)*((d if p is not None else fallback)+margin)
    for sign,side in [(1,'l'),(-1,'r')]:
        a=bones['lowerarm_'+side];b=bones['hand_'+side];_,_,axis,across,forward=frame(a,b);length=(b-a).length
        samples=[]
        for p in ref['positions']:
            p=Vector(p);q=p-a;t=q.dot(axis)/length
            if p.x*sign>0 and -.1<t<1.15:samples.append((t,abs(q.dot(across)),abs(q.dot(forward))))
        profile=[]
        for k in range(21):
            t=.14+.87*k/20;close=[(x,y) for tt,x,y in samples if abs(tt-t)<.09]
            profile.append([max([x for x,y in close]+[3.3])+.95,max([y for x,y in close]+[3.5])+.95])
        # A smooth taper retains the outer envelope while removing stepped radii.
        for iteration in range(4):
            old=[p[:] for p in profile]
            for k in range(1,20):profile[k]=[.5*old[k][j]+.25*(old[k-1][j]+old[k+1][j]) for j in range(2)]
        def shell(u,v,a=a,b=b,profile=profile):
            t=.14+.87*v;f=v*20;k=min(19,int(f));q=f-k;rx=profile[k][0]*(1-q)+profile[k+1][0]*q;ry=profile[k][1]*(1-q)+profile[k+1][1]*q
            rx+=.40*(1-v)**5;ry+=.40*(1-v)**5;th=-math.pi+2*math.pi*u
            return limb_point(a,b,t,th,rx,ry)
        grid('glove',side+' smooth forged vambrace',shell,72,36,0,'lowerarm_'+side,.26,.06,(1.7,1.5))
        for v in [0,1]:tube('glove',side+' vambrace rolled gilt lip',[shell(i/96,v) for i in range(97)],.14,1,'lowerarm_'+side,8)
        for center in [.28,.70]:
            def band(u,v,center=center):
                t=center+.135*math.sin(2*math.pi*u)+.035*(v-.5);p=Vector(shell(u,t));c=a.lerp(b,.14+.87*t);n=p-c;n-=axis*n.dot(axis);return p+n.normalized()*.16
            grid('glove',side+' continuous swept gilt vambrace inlay',band,96,4,1,'lowerarm_'+side,.12,.025,(1.8,.1))
        wrist=b;mid=bones['middle_01_'+side];across=(bones['pinky_01_'+side]-bones['index_01_'+side]).normalized();along=(mid-wrist).normalized();normal=along.cross(across).normalized()
        if normal.x*sign<0:normal=-normal
        for layer in range(4):
            nu,nv=24,8;verts=[];origins=[]
            for j in range(nv+1):
                v=j/nv;t=.015+layer*.235+.29*v
                for i in range(nu+1):
                    u=i/nu;width=4.85-.35*t;theta=-1.38+2.76*u
                    origin=wrist.lerp(mid,t)+across*(math.sin(theta)*width)
                    origins.append(origin);verts.append(origin+normal*((4.75-1.35*t)*math.cos(theta)+.18))
            for iteration in range(3):
                depth=[(p-o).dot(normal) for p,o in zip(verts,origins)]
                for j in range(1,nv):
                    for i in range(1,nu):
                        k=j*(nu+1)+i;d=.5*depth[k]+.125*(depth[k-1]+depth[k+1]+depth[k-nu-1]+depth[k+nu+1]);verts[k]=origins[k]+normal*d
            faces=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
            mesh('glove',side+' overlapping dorsal hand lame '+str(layer),verts,faces,0,'hand_'+side,thick=.18,bevel=.04,uv=[(i/nu*.7,j/nv*.25) for j in range(nv+1) for i in range(nu+1)])
            tube('glove',side+' hand lame polished hem',[verts[nv*(nu+1)+i] for i in range(nu+1)],.075,5,'hand_'+side,6)
        for finger in ['thumb','index','middle','ring','pinky']:
            for seg in [1,2,3]:
                name=f'{finger}_{seg:02}_{side}';a2=bones[name];b2=bones[f'{finger}_{seg+1:02}_{side}'] if seg<3 else a2+(a2-bones[f'{finger}_{seg-1:02}_{side}']).normalized()*2.05
                axis2=(b2-a2).normalized();n=(normal-axis2*normal.dot(axis2)).normalized();q=axis2.cross(n)
                radius=({'thumb':2.90,'index':1.86,'middle':1.85,'ring':1.82,'pinky':1.88} if seg==1 else {'thumb':2.82,'index':1.68,'middle':1.68,'ring':1.64,'pinky':1.58} if seg==2 else {'thumb':2.02,'index':1.52,'middle':1.55,'ring':1.52,'pinky':1.35})[finger]
                def scale(u,v,a2=a2,b2=b2,n=n,q=q,radius=radius,seg=seg):
                    th=-1.80+3.60*u;r=radius*(1-.10*v)
                    if seg==3:r*=1-.18*v**4
                    return a2.lerp(b2,.015+.96*v)+n*(math.cos(th)*r)+q*(math.sin(th)*r)
                grid('glove',name+' fitted finger plate',scale,16,10,0,name,.15,.035,(.25,.35))
    # Interpolated skin remains continuous across every generated shell triangle.
    names={g.index:g.name for g in original.vertex_groups}
    for ob in PARTS['glove']:
        if ob==original:continue
        groups={g.name:g for g in ob.vertex_groups}
        for vertex in ob.data.vertices:
            p,n,index,d=tree.find_nearest(vertex.co);ids=tris[index];a,b,c=[positions[i] for i in ids]
            ab=b-a;ac=c-a;ap=p-a;aa=ab.dot(ab);bb=ab.dot(ac);cc=ac.dot(ac);den=aa*cc-bb*bb
            if abs(den)<1e-10:coeff=[1.,0.,0.]
            else:
                v=(cc*ap.dot(ab)-bb*ap.dot(ac))/den;w=(aa*ap.dot(ac)-bb*ap.dot(ab))/den;coeff=[max(0,1-v-w),max(0,v),max(0,w)]
            weights={}
            for i,t in zip(ids,coeff):
                for g in original.data.vertices[i].groups:weights[names[g.group]]=weights.get(names[g.group],0)+t*g.weight
            total=sum(weights.values());assert total>.1
            for g in ob.vertex_groups:g.remove([vertex.index])
            for name,w in weights.items():
                if name not in groups:groups[name]=ob.vertex_groups.new(name=name)
                if w/total>1e-7:groups[name].add([vertex.index],w/total,'REPLACE')
            if 'rigid_bone' in ob:del ob['rigid_bone']
    # Dark leather underglove reads as lining where finger articulation opens.
    original.data.materials.clear()
    for mat in MATS:original.data.materials.append(mat)
    for poly in original.data.polygons:poly.material_index=3
    for ob in PARTS['glove']:ob['gauntlet_revision']=21
