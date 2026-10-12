"""Close toe ends and add fitted leather hand lining from player measurements."""
def refine_white_coverage():
    if any(o.get('white_coverage')==1 for o in PARTS['glove']):return
    bodybones=D['bones'];bodymap={b['name']:b for b in bodybones}
    refmap={b['name']:b for b in REFS['glove']['bones']}
    remap=[]
    for bone in bodybones:
        while bone['name'] not in refmap and bone['parent']>=0:bone=bodybones[bone['parent']]
        assert bone['name'] in refmap
        remap.append(bone['name'])
    tr={n:matrix(refmap[n]['world'])@matrix(bodymap[n]['world']).inverted() for n in refmap if n in bodymap}
    positions=[Vector(v) for v in D['positions']];normals=[Vector() for _ in positions]
    for a,b,c in D['triangles']:
        n=(positions[b]-positions[a]).cross(positions[c]-positions[a])
        for i in [a,b,c]:normals[i]+=n
    chosen=set();converted={};converted_weights={}
    for i,(p,ws) in enumerate(zip(positions,D['weights'])):
        side='l' if p.x>0 else 'r'
        a=Vector(bodymap['lowerarm_'+side]['world']['translation']);b=Vector(bodymap['hand_'+side]['world']['translation'])
        t=(p-a).dot(b-a)/(b-a).length_squared
        handweight=sum(w for bi,w in ws if any(s in bodybones[bi]['name'] for s in ['hand_','wrist_','thumb_','index_','middle_','ring_','pinky_']))
        if handweight<.2 or t<.87:continue
        n=normals[i].normalized()
        # Correct the source winding, using nearby finger/palm axes as a check.
        axes=[]
        for finger in ['thumb','index','middle','ring','pinky']:
            for seg in [1,2]:
                aa=Vector(bodymap[f'{finger}_{seg:02}_{side}']['world']['translation']);bb=Vector(bodymap[f'{finger}_{seg+1:02}_{side}']['world']['translation'])
                f=max(0,min(1,(p-aa).dot(bb-aa)/(bb-aa).length_squared));near=aa.lerp(bb,f);axes.append(near)
        near=min(axes,key=lambda x:(p-x).length_squared)
        if n.dot(p-near)<0:n=-n
        pp=p+n*.35;out=Vector();weights={}
        for bi,w in ws:
            name=remap[bi];out+=(tr[name]@pp)*w;weights[name]=weights.get(name,0)+w
        converted[i]=out;converted_weights[i]=weights;chosen.add(i)
    faces=[f for f in D['triangles'] if all(i in chosen for i in f)]
    used=sorted({i for f in faces for i in f});lookup={vi:i for i,vi in enumerate(used)}
    ob=mesh('glove','White Knight continuous fitted leather hand lining',[converted[i] for i in used],[tuple(lookup[i] for i in f) for f in faces],3,weights=[converted_weights[i] for i in used],thick=.07,bevel=0)
    ob['white_coverage']=1;ob['basis']='player hand envelope, remapped into glove reference bind; original body unchanged'
    for sign in [-1,1]:
        cx=sign*15.6;side='l' if sign>0 else 'r'
        def toe_cap(u,v,cx=cx):
            th=(u-.5)*math.pi;width=5.6-4.5;height=8.0+6.3*math.exp(-((1-.32)/.24)**2)-6.3
            return (cx+width*math.sin(th),28.5,.10+(height*max(0,math.cos(th))**.80-.05)*(1-v))
        ob=grid('boot',side+' White Knight closed sabaton toe cap',toe_cap,44,12,0,'ball_'+side,.20,.035,(.3,.2));skin('boot',ob)
