"""Replace interfering rear fauld, bind new plates to measured reference skin,
and keep the continuous underlying glove surface inside the new shell."""
def refine_harness():
    if any(o.get('harness_revision')==10 for o in PARTS['knight']):return
    # Four old horizontal rear fauld lames are replaced by the new split tassets.
    refobj=next(o for o in PARTS['knight'] if o.name.startswith('Reference-fitted'))
    bm=bmesh.new();bm.from_mesh(refobj.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    # Detect their disconnected geometry using measured coordinate bounds. The
    # waist belt/front plackart and complete underlying padded garment survive.
    component_data=json.loads((P/'ReferenceBasis/reference_components.json').read_text())['knight']
    ids=set()
    for comp in component_data:
        b=comp['bounds']
        if comp['vertices']==256 and b[1][1]<6 and b[2][1]<107:ids.update(comp['ids'])
    assert len(ids)==1024
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in ids],context='VERTS');bm.to_mesh(refobj.data);bm.free()
    refobj['basis']='Reference surface minus replaced rear fauld; original UV and weights retained'
    # Bind new glove metal to the reference's twist and finger blend, which is
    # essential on a LeaderPose mesh with a distinct mannequin bind pose.
    ref=REFS['glove'];tree=KDTree(len(ref['positions']))
    for i,p in enumerate(ref['positions']):tree.insert(Vector(p),i)
    tree.balance()
    finger_trees={}
    for side in ['l','r']:
        for finger in ['thumb','index','middle','ring','pinky']:
            indices=[i for i,ws in enumerate(ref['weights']) if sum(w for bi,w in ws if ref['bones'][bi]['name'].startswith(finger+'_') and ref['bones'][bi]['name'].endswith('_'+side))>.35]
            ft=KDTree(len(indices))
            for i in indices:ft.insert(Vector(ref['positions'][i]),i)
            ft.balance();finger_trees[(finger,side)]=ft
    bones={b['name']:Vector(b['world']['translation']) for b in ref['bones']}
    for o in PARTS['glove']:
        if o.name.startswith('Reference-fitted'):
            # Retain original glove coverage, recess the old studded forearm a
            # little so it forms lining beneath the newly fitted outer defense.
            for v in o.data.vertices:
                p=ueco(v.co);side='l' if p.x>0 else 'r';a=bones['lowerarm_'+side];b=bones['hand_'+side];axis=(b-a).normalized();t=(p-a).dot(axis)/(b-a).length
                if .16<t<.96:
                    radial=(p-a)-axis*(p-a).dot(axis)
                    p-=radial.normalized()*.34;v.co=blendco(p)
            continue
        names={g.name:g for g in o.vertex_groups}
        digits=[f for f in ['thumb','index','middle','ring','pinky'] if o.name.startswith(f+'_')]
        for v in o.data.vertices:
            p=ueco(v.co);donor=finger_trees[(digits[0],'l' if p.x>0 else 'r')] if digits else tree
            _,idx,d=donor.find(p)
            for group in o.vertex_groups:group.remove([v.index])
            ws=ref['weights'][idx]
            for bi,w in ws:
                name=ref['bones'][bi]['name']
                if name not in names:names[name]=o.vertex_groups.new(name=name)
                names[name].add([v.index],w,'REPLACE')
        if 'swept narrow vambrace band' in o.name.lower():
            for v in o.data.vertices:
                p=ueco(v.co);side='l' if p.x>0 else 'r';a=bones['lowerarm_'+side];b=bones['hand_'+side];axis=(b-a).normalized();radial=(p-a)-axis*(p-a).dot(axis);v.co+=blendco(radial.normalized()*.27)
        if 'rigid_bone' in o:del o['rigid_bone']
    # Match the top of each tasset to pelvis motion and transition gradually to
    # thigh motion along its lower half; the belt must not move with the knee.
    for o in PARTS['pants']:
        if o.name.startswith('Reference-fitted'):continue
        names={g.name:g for g in o.vertex_groups}
        for v in o.data.vertices:
            p=ueco(v.co);side='l' if p.x>0 else 'r'
            t=max(0,min(1,(101.5-p.z)/17));t=t*t*(3-2*t)
            for group in o.vertex_groups:group.remove([v.index])
            for name,w in [('pelvis',1-t),('thigh_'+side,t)]:
                if name not in names:names[name]=o.vertex_groups.new(name=name)
                if w>1e-6:names[name].add([v.index],w,'REPLACE')
            # A small backward clearance makes the newly exposed rear plate sit
            # over the padding rather than intersecting the belt's lower edge.
            if p.y<0:v.co.y+=1.0
    for objs in PARTS.values():
        for o in objs:o['harness_revision']=10
