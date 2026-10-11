"""Seat every claw on the authored crown surface, not an approximate ellipsoid."""
def seat_talons():
    from mathutils.bvhtree import BVHTree
    if any(o.get('talons_seated') for o in PARTS['helmet']):return
    crown=next(o for o in PARTS['helmet'] if o.name=='Forged fluted sallet skull')
    tree=BVHTree.FromPolygons([v.co for v in crown.data.vertices],[list(f.vertices) for f in crown.data.polygons])
    for ob in PARTS['helmet']:
        n=ob.name.lower();vertices=ob.data.vertices
        claw='eagle gripping forward claw' in n or 'eagle rear gripping hallux' in n
        if claw:
            rings=len(vertices)//10
            for k in range(rings):
                ring=list(vertices[k*10:(k+1)*10]);center=sum((v.co for v in ring),Vector())/10
                hit,normal,idx,dist=tree.ray_cast(Vector((center.x,center.y,190)),Vector((0,0,-1)),50);assert hit is not None
                t=k/max(1,rings-1);delta=hit.z+.11-.17*t**5-center.z
                for v in ring:v.co.z+=delta
        elif 'eagle short scaled tarsus' in n:
            rings=len(vertices)//12
            for k in range(rings):
                for v in vertices[k*12:(k+1)*12]:v.co.z-=.46*k/max(1,rings-1)
        elif 'raised toe scale' in n:
            center=sum((v.co for v in vertices),Vector())/len(vertices)
            hit,normal,idx,dist=tree.ray_cast(Vector((center.x,center.y,190)),Vector((0,0,-1)),50)
            if hit is not None:
                delta=hit.z+.32-center.z
                for v in vertices:v.co.z+=delta
        ob['talons_seated']=True
