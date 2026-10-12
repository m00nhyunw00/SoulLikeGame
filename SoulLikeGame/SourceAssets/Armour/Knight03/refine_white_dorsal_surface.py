"""A continuously crowned back, without narrow pillowed flutes at each overlap."""

def refine_white_dorsal_surface():
    if sc.get('white_dorsal_surface')==1:return
    from mathutils.bvhtree import BVHTree
    def tree(o):return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
    old=sorted([o for o in PARTS['knight'] if 'sculpted dorsal overlap' in o.name],key=lambda o:o.name)
    oldtrees=[tree(o) for o in old];attachments=[]
    for o in PARTS['knight']:
        if not o.name.startswith('Peened rivet'):continue
        center=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
        distance,layer=min((t.find_nearest(center)[3],i) for i,t in enumerate(oldtrees))
        if distance<.45:attachments.append((o,layer,center.copy(),oldtrees[layer].find_nearest(center)[0]))
    remove('knight',lambda o:'sculpted dorsal overlap' in o.name or 'dorsal swept gilt hem' in o.name)
    set_rig('knight');new=[]
    for layer in range(3):
        def dorsal(u,v,layer=layer):
            theta=math.pi/2+math.pi*u;center=math.sin(math.pi*u)
            low=[.43+.12*center**3,.74+.06*center**2,1.][layer]
            high=[0.,.38+.105*center**3,.70+.04*center**2][layer]
            t=high+(low-high)*v
            p=Vector(cuirass((.75+.5*u)%1,t))
            # The cuirass already has a broad medial crown. Repeating several
            # narrow flutes per lame produced a checker-like specular pattern.
            radial=Vector((math.sin(theta),math.cos(theta),0))
            lift=(.14+.19*(1-v))*math.sin(math.pi*u)**.45
            if layer==0:lift*=min(1,v*12)
            p+=radial*lift
            p+=Vector((p.x,p.y-1.1,0)).normalized()*(2-layer)*.65*min(1,max(0,(151-p.z)/8))
            return p
        o=grid('knight','White Knight sculpted dorsal overlap '+str(layer),dorsal,112,32,0,'spine_04',.28,.045,(2.,.6));anatomical_skin('knight',o);new.append(o)
        if layer<2:
            def strip(u,v):
                vv=1-.025*v;p=dorsal(u,vv)
                du=dorsal(min(1,u+.001),vv)-dorsal(max(0,u-.001),vv)
                dv=dorsal(u,min(1,vv+.001))-dorsal(u,max(0,vv-.001));n=du.cross(dv).normalized()
                if n.dot(Vector((p.x,p.y,0)))<0:n=-n
                return p+n*.065
            o=grid('knight','White Knight dorsal swept gilt hem '+str(layer),strip,112,3,1,'spine_04',.06,.02,(1.6,.05));anatomical_skin('knight',o)
    newtrees=[tree(o) for o in new]
    for o,layer,center,oldhit in attachments:
        newhit=newtrees[layer].find_nearest(oldhit)[0];delta=newhit-oldhit
        for v in o.data.vertices:v.co+=delta
        finish(o,0,0)
    intersections=sum(len(newtrees[i].overlap(newtrees[j])) for i in range(3) for j in range(i+1,3));assert intersections==0,intersections
    sc['white_dorsal_surface']=1
    (P/'white_dorsal_surface.json').write_text(json.dumps({'revision':37,'design':'Broad continuous medial crown, three swept overlaps, engraved upper panel; repeated narrow geometric flutes removed','plate_intersections':intersections,'reseated_rivets':len(attachments),'default_light_visual_check':'pending'},indent=2))
