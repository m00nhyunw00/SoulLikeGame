"""Fit gauntlet lining to the player's runtime hand with LOD-stable base bones."""

def refine_white_runtime_hand():
    data=json.loads((P/'ReferenceBasis/body_lod1_rest.json').read_text())
    sourcebones=data['bones'];source={b['name']:b for b in sourcebones}
    target={b['name']:b for b in REFS['glove']['bones']}
    transforms={n:matrix(b['world'])@matrix(source[n]['world']).inverted() for n,b in target.items()}
    remove('glove',lambda o:'leather hand lining' in o.name)
    pos=[Vector(p) for p in data['positions']];normals=[Vector() for _ in pos];volume=0.
    for a,b,c in data['triangles']:
        n=(pos[b]-pos[a]).cross(pos[c]-pos[a]);volume+=pos[a].dot(pos[b].cross(pos[c]))
        for i in [a,b,c]:normals[i]+=n
    # Render data duplicates vertices at UV/normal seams. Offsetting each copy
    # by its separate one-sided face normal opened skin-coloured seam cracks.
    # Average the geometric normal at coincident positions before padding.
    normal_buckets={}
    keys=[tuple(round(float(c),4) for c in p) for p in pos]
    for key,n in zip(keys,normals):
        if key not in normal_buckets:normal_buckets[key]=Vector()
        normal_buckets[key]+=n
    normals=[normal_buckets[key].copy() for key in keys]
    normal_sign=1 if volume>0 else -1
    chosen=set();converted={};weights={}
    for i,(p,original) in enumerate(zip(pos,data['weights'])):
        side='l' if p.x>0 else 'r';a=Vector(source['lowerarm_'+side]['world']['translation']);b=Vector(source['hand_'+side]['world']['translation'])
        t=(p-a).dot(b-a)/(b-a).length_squared
        influence=sum(w for bi,w in original if any(s in sourcebones[bi]['name'] for s in ['hand_','wrist_','thumb_','index_','middle_','ring_','pinky_']))
        if t<.83 or influence<.15:continue
        ws={}
        for bi,w in original:
            bone=sourcebones[bi];name=bone['name']
            # Runtime half-angle bones are represented by the two adjacent
            # finger segments, both available in the original 71-bone glove.
            if '_half_' in name:
                main=name.replace('_half_','_');parent=sourcebones[source[main]['parent']]['name']
                if main in target and parent in target:
                    ws[main]=ws.get(main,0)+w*.5;ws[parent]=ws.get(parent,0)+w*.5
                    continue
            while bone['name'] not in target and bone['parent']>=0:bone=sourcebones[bone['parent']]
            name=bone['name'];assert name in target;ws[name]=ws.get(name,0)+w
        pp=p+normals[i].normalized()*(normal_sign*.42);out=Vector()
        for name,w in ws.items():out+=(transforms[name]@pp)*w
        chosen.add(i);converted[i]=out;weights[i]=ws
    faces=[tuple(f) if normal_sign>0 else tuple(reversed(f)) for f in data['triangles'] if all(i in chosen for i in f)]
    used=sorted({i for f in faces for i in f});lookup={vi:i for i,vi in enumerate(used)}
    ob=mesh('glove','White Knight runtime-fitted leather hand lining',[converted[i] for i in used],[tuple(lookup[i] for i in f) for f in faces],3,weights=[weights[i] for i in used],thick=.055,bevel=0)
    ob['rig_basis']='reference glove71; runtime Body LOD1 envelope; half-angle weights blended to adjacent base bones'
    ob['surface_clearance_cm']=.42
    sc['white_glove_body_bind']=0;sc['white_runtime_hand']=1
    (P/'white_hand_runtime_fit.json').write_text(json.dumps({'revision':20,'glove_reference':REFS['glove']['path'],'glove_bone_count':len(target),'fitting_surface':'actual Body rendered LOD1','skin_clearance_cm':.42,'normal_seams':'coincident render vertices share padding normals','reason':'LODSync selects Body LOD1; absent corrective bones cannot be used on an independently visible follower','body_and_shared_skeleton_modified':False,'verification':'awaiting actual Unreal tests'},indent=2))
