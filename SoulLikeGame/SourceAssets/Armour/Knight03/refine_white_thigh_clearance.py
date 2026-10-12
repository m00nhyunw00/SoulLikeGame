"""Keep the inner cuisse clear of the fitted lining using paired radial fit."""

def refine_white_thigh_clearance():
    if sc.get('white_thigh_clearance')==1:return
    from mathutils.bvhtree import BVHTree
    liner=next(o for o in PARTS['pants'] if 'runtime-fitted pants lining' in o.name)
    points=[ueco(v.co) for v in liner.data.vertices];triangles=[tuple(f.vertices) for f in liner.data.polygons]
    bones={b['name']:Vector(b['world']['translation']) for b in REFS['pants']['bones']}
    frames={};trees={}
    for side,sign in [('l',1),('r',-1)]:
        a=bones['thigh_'+side];b=bones['calf_'+side];axis=(b-a).normalized()
        out=Vector((sign,0,0));out=(out-axis*out.dot(axis)).normalized()
        front=Vector((0,1,0));front=(front-axis*front.dot(axis)-out*front.dot(out)).normalized()
        frames[side]=(a,b,axis,out,front)
        trees[side]=BVHTree.FromPolygons(points,[f for f in triangles if all(points[i].x*sign>0 for i in f)])
    nt=49;na=96;radii=np.zeros((nt,na))
    for j in range(nt):
        t=.02+1.04*j/(nt-1)
        for k in range(na):
            angle=2*math.pi*k/na
            for side in ['l','r']:
                a,b,axis,out,front=frames[side];center=a.lerp(b,t);direction=out*math.sin(angle)+front*math.cos(angle)
                hit,n,idx,dist=trees[side].ray_cast(center+direction*25,-direction,25)
                if hit is not None:radii[j,k]=max(radii[j,k],25-dist)
    raw=radii.copy()
    for _ in range(5):
        radii=(2*radii+np.roll(radii,1,axis=1)+np.roll(radii,-1,axis=1))/4
        radii[1:-1]=.5*radii[1:-1]+.25*(radii[:-2]+radii[2:])
    radii=np.maximum(raw,radii)+.45
    def radius(t,angle):
        x=max(0,min(nt-1.000001,(t-.02)/1.04*(nt-1)));j=int(x);v=x-j
        y=(angle%(2*math.pi))/(2*math.pi)*na;k=int(y);u=y-k
        return ((1-v)*((1-u)*radii[j,k]+u*radii[j,(k+1)%na])+v*((1-u)*radii[j+1,k]+u*radii[j+1,(k+1)%na]))
    changed=0;maximum=0.
    for ob in PARTS['pants']:
        if not 'cuisse' in ob.name.lower():continue
        for v in ob.data.vertices:
            p=ueco(v.co);side='l' if p.x>0 else 'r';a,b,axis,out,front=frames[side]
            t=(p-a).dot(axis)/(b-a).length
            if not .04<t<1.04:continue
            center=a.lerp(b,t);q=p-center;r=q.length
            if r<1:continue
            desired=radius(t,math.atan2(q.dot(out),q.dot(front)))
            delta=max(0,desired-r)
            if delta>.001:
                assert delta<4.5,(ob.name,t,delta)
                v.co=blendco(center+q*(1+delta/r));changed+=1;maximum=max(maximum,delta)
        finish(ob,0,0)
    sc['white_thigh_clearance']=1
    (P/'white_thigh_clearance.json').write_text(json.dumps({'revision':29,'changed_vertices':changed,'maximum_displacement_cm':maximum,'paired_left_right_envelope':True,'lining_clearance_cm':.45,'shared_assets_changed':False},indent=2))
