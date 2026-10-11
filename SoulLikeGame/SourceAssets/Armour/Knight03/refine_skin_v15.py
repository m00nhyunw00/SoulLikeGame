"""Interpolate the actual reference triangle skin for surface-following inlays."""
def refine_surface_skin():
    from mathutils.bvhtree import BVHTree
    if any(o.get('surface_skin')==15 for o in PARTS['pants']):return
    for part in ['knight','pants','boot']:
        ref=next(o for o in PARTS[part] if o.name.startswith('Reference-fitted'))
        ref.data.calc_loop_triangles();triangles=[tuple(t.vertices) for t in ref.data.loop_triangles]
        positions=[v.co.copy() for v in ref.data.vertices];tree=BVHTree.FromPolygons(positions,triangles,all_triangles=True)
        names={g.index:g.name for g in ref.vertex_groups}
        for ob in PARTS[part]:
            if not any(s in ob.name.lower() for s in ['cuirass shallow','cuisse ribbon','cuisses silver','greave central']):continue
            groups={g.name:g for g in ob.vertex_groups}
            for vertex in ob.data.vertices:
                p,n,index,d=tree.find_nearest(vertex.co);assert p is not None
                ids=triangles[index];a,b,c=[positions[i] for i in ids]
                ab=b-a;ac=c-a;ap=p-a;aa=ab.dot(ab);bb=ab.dot(ac);cc=ac.dot(ac);den=aa*cc-bb*bb
                if abs(den)<1e-10:coeff=[1.,0.,0.]
                else:
                    v=(cc*ap.dot(ab)-bb*ap.dot(ac))/den;w=(aa*ap.dot(ac)-bb*ap.dot(ab))/den;coeff=[max(0,1-v-w),max(0,v),max(0,w)]
                weights={}
                for i,t in zip(ids,coeff):
                    for g in ref.data.vertices[i].groups:weights[names[g.group]]=weights.get(names[g.group],0)+t*g.weight
                x=vertex.co.x
                weights={name:w for name,w in weights.items() if w>1e-7 and not (x>5 and name.endswith('_r') or x<-5 and name.endswith('_l'))};total=sum(weights.values());assert total>.1
                for g in ob.vertex_groups:g.remove([vertex.index])
                for name,w in weights.items():
                    if name not in groups:groups[name]=ob.vertex_groups.new(name=name)
                    groups[name].add([vertex.index],w/total,'REPLACE')
                if part=='pants':vertex.co+=n*.26
            if 'rigid_bone' in ob:del ob['rigid_bone']
    for obs in PARTS.values():
        for ob in obs:ob['surface_skin']=15
