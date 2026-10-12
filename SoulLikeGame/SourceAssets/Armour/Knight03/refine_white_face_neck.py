"""Line the real Face component's neck/shoulder seam under the metal gorget."""

def refine_white_face_neck():
    data=json.loads((P/'ReferenceBasis/face_lod1_rest.json').read_text())
    bones=data['bones'];source={b['name']:b for b in bones};target={b['name']:b for b in REFS['knight']['bones']}
    transforms={n:matrix(b['world'])@matrix(source[n]['world']).inverted() for n,b in target.items() if n in source}
    remove('knight',lambda o:'runtime-fitted gorget underlining' in o.name)
    pos=[Vector(p) for p in data['positions']];normals=[Vector() for _ in pos];volume=0.
    for a,b,c in data['triangles']:
        n=(pos[b]-pos[a]).cross(pos[c]-pos[a]);volume+=pos[a].dot(pos[b].cross(pos[c]))
        for i in [a,b,c]:normals[i]+=n
    buckets={};keys=[tuple(round(float(c),4) for c in p) for p in pos]
    for key,n in zip(keys,normals):
        if key not in buckets:buckets[key]=Vector()
        buckets[key]+=n
    sign=1 if volume>0 else -1;chosen=set();points={};weights={}
    for i,(p,original) in enumerate(zip(pos,data['weights'])):
        if p.z>151.5:continue
        ws={}
        for bi,w in original:
            bone=bones[bi]
            while bone['name'] not in transforms and bone['parent']>=0:bone=bones[bone['parent']]
            n=bone['name'];assert n in transforms;ws[n]=ws.get(n,0)+w
        pp=p+buckets[keys[i]].normalized()*(sign*.60);out=sum(((transforms[n]@pp)*w for n,w in ws.items()),Vector())
        if abs(out.x)>4.8:
            ws={n:w for n,w in ws.items() if not n.endswith('_r' if out.x>0 else '_l')}
            total=sum(ws.values());ws={n:w/total for n,w in ws.items()}
            out=sum(((transforms[n]@pp)*w for n,w in ws.items()),Vector())
        chosen.add(i);points[i]=out;weights[i]=ws
    faces=[tuple(f) if sign>0 else tuple(reversed(f)) for f in data['triangles'] if all(i in chosen for i in f)]
    used=sorted({i for f in faces for i in f});lookup={i:j for j,i in enumerate(used)}
    ob=mesh('knight','White Knight runtime-fitted gorget underlining',[points[i] for i in used],[tuple(lookup[i] for i in f) for f in faces],4,weights=[weights[i] for i in used],thick=.08,bevel=0)
    ob['fit_basis']='actual visible Face LOD1 neck and trapezius; no visibility masking'
    sc['white_face_neck_lining']=1
    (P/'white_face_neck_fit.json').write_text(json.dumps({'revision':28,'surface':'actual Face render LOD1','vertices':len(used),'clearance_cm':.60,'original_face_visible':True,'original_body_visible':True,'chest_reference_bones':len(target),'shared_asset_changed':False,'verification':'awaiting actual views'},indent=2))
