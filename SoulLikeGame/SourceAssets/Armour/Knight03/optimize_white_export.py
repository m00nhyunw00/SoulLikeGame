"""Reduce exported plate density while retaining editable construction geometry."""

def optimize_white_copy(ob,records):
    from mathutils.bvhtree import BVHTree
    name=ob.name.lower();original=ob.data
    original.calc_loop_triangles();before=len(original.loop_triangles)
    if before<600 or any(w in name for w in ['lining','undershirt','fitted mail','reference-fitted']):return
    # Keep the authored grid on broad reflective plates. Positional error alone
    # is insufficient: a thin reduced plate can retain its silhouette while
    # making its interpolated normals visibly patchy in glancing highlights.
    if any(w in name for w in ['breastplate','cuirass','dorsal overlap','waist lame','cuisse','calf backplate','fitted rectangular hamstring guard']):
        records.append({'part':ob.get('part'),'component':ob.name,'triangles_before':before,'triangles_after':before,'reduced':False,'reason':'preserve continuous broad-plate shading grid'})
        return
    points=[v.co.copy() for v in original.vertices]
    tree=BVHTree.FromPolygons(points,[tuple(t.vertices) for t in original.loop_triangles],all_triangles=True)
    def volume(me):
        me.calc_loop_triangles()
        return abs(sum(me.vertices[t.vertices[0]].co.dot(me.vertices[t.vertices[1]].co.cross(me.vertices[t.vertices[2]].co)) for t in me.loop_triangles)/6)
    original_volume=volume(original);accepted=False;maximum=0.
    for ratio in [.25,.45,.65]:
        candidate=original.copy();ob.data=candidate;activate(ob)
        mod=ob.modifiers.new('Measured export density reduction','DECIMATE');mod.ratio=ratio;mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name);candidate=ob.data;candidate.calc_loop_triangles()
        samples=[v.co for v in list(candidate.vertices)[::max(1,len(candidate.vertices)//512)]]
        samples.extend(sum((candidate.vertices[i].co for i in t.vertices),Vector())/3 for t in list(candidate.loop_triangles)[::max(1,len(candidate.loop_triangles)//512)])
        maximum=max(tree.find_nearest(p)[3] for p in samples)
        volume_error=abs(volume(candidate)/original_volume-1) if original_volume>.01 else 0.
        if maximum<=.035 and volume_error<=.025:
            finish(ob,0,0);accepted=True;break
        ob.data=original;bpy.data.meshes.remove(candidate)
    if not accepted:ob.data=original
    ob.data.calc_loop_triangles()
    records.append({'part':ob.get('part'),'component':ob.name,'triangles_before':before,'triangles_after':len(ob.data.loop_triangles),'reduced':accepted,'maximum_sample_surface_error_cm':maximum if accepted else 0.,'volume_relative_error':volume_error if accepted else 0.})
    if accepted:bpy.data.meshes.remove(original)
