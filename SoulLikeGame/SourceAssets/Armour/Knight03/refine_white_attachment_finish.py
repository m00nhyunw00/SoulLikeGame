"""Remove superseded borders and preserve the player's actual hand deformation."""

def refine_white_attachment_finish():
    if sc.get('white_attachment_finish')==2:return
    from mathutils.bvhtree import BVHTree
    # These rims belonged to the continuous rear shells replaced in revision12.
    # Keep the new individually seated hems, not the obsolete free-standing arcs.
    remove('pants',lambda o:o.name in ['White Knight cuisse rolled lip.002','White Knight cuisse rolled lip.003','White Knight cuisse rolled lip.006','White Knight cuisse rolled lip.007'])
    remove('knight',lambda o:'inset chased perimeter' in o.name)
    terms=['hem','border','lip','rim','chase','inlay','rivet','piping','rib','buckle','seam']
    # Small shoulder pins must inherit the plate under them, not the old donor
    # garment. Transfer the complete surface weights at each pin's anchor.
    bases=[o for o in PARTS['knight'] if not any(t in o.name.lower() for t in terms) and not o.name.startswith('White Knight fitted mail')]
    vs=[];fs=[];ws=[]
    for ob in bases:
        ob.data.calc_loop_triangles();start=len(vs)
        vs.extend(ueco(v.co) for v in ob.data.vertices)
        ws.extend({ob.vertex_groups[g.group].name:g.weight for g in v.groups} for v in ob.data.vertices)
        fs.extend(tuple(i+start for i in t.vertices) for t in ob.data.loop_triangles)
    tree=BVHTree.FromPolygons(vs,fs,all_triangles=True);seated=0
    for ob in PARTS['knight']:
        if not ob.name.startswith('Peened rivet'):continue
        center=sum((ueco(v.co) for v in ob.data.vertices),Vector())/len(ob.data.vertices)
        hit,n,idx,dist=tree.find_nearest(center)
        if dist>3.0:
            ob['unused_pin']=True
            continue
        ids=fs[idx];aa,bb,cc=[vs[i] for i in ids];ab=bb-aa;ac=cc-aa;ap=hit-aa
        den=ab.dot(ab)*ac.dot(ac)-ab.dot(ac)**2
        if abs(den)<1e-10:coef=[1.,0.,0.]
        else:
            u=(ac.dot(ac)*ap.dot(ab)-ab.dot(ac)*ap.dot(ac))/den
            v=(ab.dot(ab)*ap.dot(ac)-ab.dot(ac)*ap.dot(ab))/den
            coef=[max(0,1-u-v),max(0,u),max(0,v)]
        weights={}
        for i,q in zip(ids,coef):
            for name,w in ws[i].items():weights[name]=weights.get(name,0)+q*w
        if dist>.22:
            outward=(center-hit).normalized();delta=hit+outward*.09-center
            for v in ob.data.vertices:v.co+=blendco(delta)
        ob.vertex_groups.clear();total=sum(weights.values())
        for name,w in weights.items():
            if w>1e-7:ob.vertex_groups.new(name=name).add(list(range(len(ob.data.vertices))),w/total,'REPLACE')
        finish(ob,0,0);seated+=1

    remove('knight',lambda o:bool(o.get('unused_pin')))
    exec(compile((P/'refine_white_runtime_hand.py').read_text(),str(P/'refine_white_runtime_hand.py'),'exec'),globals())
    refine_white_runtime_hand()
    sc['white_attachment_finish']=2
    (P/'white_attachment_finish_revision.json').write_text(json.dumps({'revision':19,'obsolete_rear_cuisse_rims_removed':4,'obsolete_cuirass_perimeters_removed':2,'seated_chest_pins':seated,'glove_rig_reference':REFS['glove']['path'],'glove_bone_count':len(REFS['glove']['bones']),'shared_skeleton_modified':False,'body_visibility':'visible','hand_lining_clearance_cm':.42,'verification':'awaiting actual Unreal tests'},indent=2))
