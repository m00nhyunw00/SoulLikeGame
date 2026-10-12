"""Keep overlapping plate walls apart, preventing patchwork depth fighting."""

def refine_white_plate_separation():
    if sc.get('white_plate_separation')==1:return
    from mathutils.bvhtree import BVHTree
    def tree(o):return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
    def intersections(objects):
        return sum(len(tree(a).overlap(tree(b))) for i,a in enumerate(objects) for b in objects[i+1:])
    dorsal=sorted([o for o in PARTS['knight'] if 'sculpted dorsal overlap' in o.name],key=lambda o:o.name)
    before=intersections(dorsal);original={o.name:tree(o) for o in dorsal}
    def dorsal_delta(p,layer):
        return Vector((p.x,p.y-1.1,0)).normalized()*(2-layer)*.65*min(1,max(0,(151-p.z)/8))
    attachments=[]
    for o in PARTS['knight']:
        if o in dorsal:continue
        if not ('dorsal' in o.name.lower() or o.name.startswith('Peened rivet')):continue
        center=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
        nearest=min(((original[a.name].find_nearest(center)[3],a) for a in dorsal),key=lambda x:x[0])
        if nearest[0]>.45:continue
        layer=int(nearest[1].name[-1]);attachments.append(o.name)
        for v in o.data.vertices:v.co+=blendco(dorsal_delta(ueco(v.co),layer))
        finish(o,0,0)
    for o in dorsal:
        layer=int(o.name[-1])
        for v in o.data.vertices:v.co+=blendco(dorsal_delta(ueco(v.co),layer))
        finish(o,0,0)
    after=intersections(dorsal);assert after==0,after
    leg_reports=[]
    for side in ['l','r']:
        plates=[o for o in PARTS['pants'] if o.name.startswith(side+' White Knight articulated posterior cuisse')]
        if len(plates)<2:continue
        before_leg=intersections(plates)
        bones={b['name']:Vector(b['world']['translation']) for b in REFS['pants']['bones']}
        a=bones['thigh_'+side];b=bones['calf_'+side];axis=b-a
        moving=[o for o in PARTS['pants'] if o.name.startswith(side+' White Knight') and any(term in o.name for term in ['posterior cuisse 1','posterior cuisse forged hem 1'])]
        for o in moving:
            for v in o.data.vertices:
                p=ueco(v.co);t=(p-a).dot(axis)/axis.length_squared;radial=p-(a+axis*t)
                v.co+=blendco(radial.normalized()*.65)
            finish(o,0,0)
        after_leg=intersections(plates)
        assert after_leg==0,(side,after_leg)
        leg_reports.append({'side':side,'before_intersections':before_leg,'after_intersections':after_leg})
    sc['white_plate_separation']=1
    (P/'white_plate_separation.json').write_text(json.dumps({'revision':34,'dorsal_face_intersections_before':before,'dorsal_face_intersections_after':after,'dorsal_layer_spacing_cm':.65,'reseated_attachments':attachments,'posterior_cuisses':leg_reports,'material_and_renderer_unchanged':True,'verification':'pending actual original-light A/B'},indent=2))
