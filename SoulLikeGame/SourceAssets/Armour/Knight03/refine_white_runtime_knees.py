"""Close the deeply flexed knee with the actual player's deforming envelope.

Keeps the pants reference skeleton and outer poleyn design. The full-length
soft lining follows the corrective weights of the visible Body LOD1, avoiding
both knee exposure and the oversized donor's inner-thigh intersections.
"""

def refine_white_runtime_knees():
    data=json.loads((P/'ReferenceBasis/body_lod1_rest.json').read_text())
    bones=data['bones'];source={b['name']:b for b in bones}
    target={b['name']:b for b in REFS['pants']['bones']}
    transforms={n:matrix(b['world'])@matrix(source[n]['world']).inverted() for n,b in target.items()}
    remove('pants',lambda o:any(s in o.name for s in ['runtime-fitted knee lining','runtime-fitted pants lining','fitted mail and padded enclosure','flexible poleyn joint enclosure']))
    pos=[Vector(p) for p in data['positions']];normals=[Vector() for _ in pos];volume=0.
    for a,b,c in data['triangles']:
        n=(pos[b]-pos[a]).cross(pos[c]-pos[a]);volume+=pos[a].dot(pos[b].cross(pos[c]))
        for i in [a,b,c]:normals[i]+=n
    buckets={};keys=[tuple(round(float(c),4) for c in p) for p in pos]
    for key,n in zip(keys,normals):
        if key not in buckets:buckets[key]=Vector()
        buckets[key]+=n
    sign=1 if volume>0 else -1
    chosen=set();converted={};weights={}
    for i,(p,original) in enumerate(zip(pos,data['weights'])):
        if not 13<p.z<105:continue
        legweight=sum(w for bi,w in original if bones[bi]['name'].startswith(('pelvis','thigh','calf','spine_01')))
        if legweight<.95:continue
        ws={}
        for bi,w in original:
            bone=bones[bi]
            while bone['name'] not in target and bone['parent']>=0:bone=bones[bone['parent']]
            name=bone['name'];assert name in target
            ws[name]=ws.get(name,0)+w
        assert abs(p.x)<8 or not any(n.endswith('_r' if p.x>0 else '_l') for n in ws),ws
        clearance=.65 if 33<p.z<62 else .42
        pp=p+buckets[keys[i]].normalized()*(sign*clearance);out=Vector()
        for name,w in ws.items():out+=(transforms[name]@pp)*w
        chosen.add(i);converted[i]=out;weights[i]=ws
    faces=[tuple(f) if sign>0 else tuple(reversed(f)) for f in data['triangles'] if all(i in chosen for i in f)]
    used=sorted({i for f in faces for i in f});lookup={vi:i for i,vi in enumerate(used)}
    # A continuous tailored waist/cuff edge, instead of whole-triangle steps.
    edges={}
    for f in faces:
        for a,b in zip(f,f[1:]+f[:1]):
            key=tuple(sorted((a,b)));edges[key]=edges.get(key,0)+1
    boundary={i for edge,count in edges.items() if count==1 for i in edge}
    for i in boundary:
        if converted[i].z>90:converted[i].z=104.2
        elif converted[i].z<20:converted[i].z=14.0
    ob=mesh('pants','White Knight runtime-fitted pants lining',[converted[i] for i in used],[tuple(lookup[i] for i in f) for f in faces],4,weights=[weights[i] for i in used],thick=.08,bevel=0)
    ob['surface_clearance_cm']=.65
    ob['rig_basis']='original pants150 bind; Body LOD1 envelope with original knee corrective weights'
    sc['white_runtime_knees']=2
    provenance=[]
    for i in used:
        p=converted[i];ws=weights[i]
        if abs(p.x)>5 and any(n.endswith('_r' if p.x>0 else '_l') for n in ws):
            assert abs(pos[i].x)<8 and abs(p.x)<10 and 80<p.z<106,(list(p),ws)
            provenance.append({'body_lod1_vertex':i,'position':list(p),'weights':ws})
    (P/'white_knee_runtime_fit.json').write_text(json.dumps({'revision':27,'fitting_surface':'actual Body rendered LOD1','rest_z_interval_cm':[13,105],'skin_clearance_cm':{'knee':.65,'thigh_calf_hip':.42},'reference_bone_count':len(target),'body_hidden':False,'shared_skeleton_changed':False,'replaced':'oversized donor lining and synthetic joint sleeve','centerline_skin_provenance':provenance,'verification':'awaiting actual deep-knee and inner-thigh wearing review'},indent=2))
