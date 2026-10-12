"""Remove excess cylindrical volume using the actual body and neutral lining.

Reference skeletons, joint positions and the player remain unchanged. Decorative
projections on the reference armour are not treated as required body clearance.
"""
def refine_white_clearances():
    if sc.get('white_measured_clearances')==1:return
    original_profiles=globals().get('LIMB_PROFILES') or json.loads((P/'white_knight_fit_profiles.json').read_text())
    bodymap={b['name']:b for b in D['bones']};report={}
    # The retained full-length lining is larger than this player's body. Fit its
    # surface before measuring shell clearance; otherwise its old padding alone
    # forces the new thigh plates into the rejected cylindrical silhouette.
    from mathutils.bvhtree import BVHTree
    refmap={b['name']:b for b in REFS['pants']['bones']}
    transforms={n:matrix(b['world'])@matrix(bodymap[n]['world']).inverted() for n,b in refmap.items() if n in bodymap}
    bodypoints=[]
    for pos,weights in zip(D['positions'],D['weights']):
        p=Vector(pos);out=Vector()
        for bi,w in weights:
            b=D['bones'][bi]
            while b['name'] not in transforms and b['parent']>=0:b=D['bones'][b['parent']]
            out+=(transforms[b['name']]@p)*w
        bodypoints.append(out)
    tree=BVHTree.FromPolygons(bodypoints,D['triangles'],all_triangles=True)
    for ob in PARTS['pants']:
        if not ob.name.startswith('White Knight fitted mail'):continue
        for v in ob.data.vertices:
            p=ueco(v.co);near,n,idx,dist=tree.find_nearest(p)
            if dist>1.10:
                direction=(p-near).normalized()
                v.co=blendco(near+direction*1.10)
        finish(ob,0,0);ob['fit_basis']='full-length lining fitted to actual player surface with 1.10 cm rest clearance'
    ends={'knight':('upperarm_','lowerarm_',.66,.99),'glove':('lowerarm_','hand_',.10,1.025),'pants':('thigh_','calf_',.10,.97),'boot':('calf_','foot_',.14,1.06)}
    for part,(first,last,t0,t1) in ends.items():
        bones={b['name']:b for b in REFS[part]['bones']};trans={n:matrix(b['world'])@matrix(bodymap[n]['world']).inverted() for n,b in bones.items() if n in bodymap}
        points=[]
        for pos,weights in zip(D['positions'],D['weights']):
            p=Vector(pos);q=Vector();ws={}
            for bi,w in weights:
                b=D['bones'][bi]
                while b['name'] not in trans and b['parent']>=0:b=D['bones'][b['parent']]
                if b['name'] in trans:q+=(trans[b['name']]@p)*w;ws[b['name']]=ws.get(b['name'],0)+w
            side='l' if q.x>0 else 'r'
            if sum(w for n,w in ws.items() if n.startswith(first) and n.endswith('_'+side))>.25:points.append(q)
        # Full-length trouser and upper-arm coverage layers stay unchanged.
        # Only these neutral layers contribute to fitting, never old plate decor.
        for ob in PARTS['pants' if part=='boot' else part]:
            if ob.name.startswith('White Knight fitted mail'):
                for v in ob.data.vertices:
                    p=ueco(v.co)
                    if abs(p.x)>2:points.append(p)
        samples=[]
        for p in points:
            side='l' if p.x>0 else 'r';a=Vector(bones[first+side]['world']['translation']);b=Vector(bones[last+side]['world']['translation'])
            aa,bb,axis,ss,ff=frame(a,b);q=p-a;t=q.dot(axis)/(b-a).length
            if t0-.045<t<t1+.045:
                x=q.dot(ss);y=q.dot(ff)
                if math.hypot(x,y)<(20 if part=='pants' else 16):samples.append((t,x,y))
        margin={'knight':1.05,'glove':.85,'pants':1.05,'boot':.90}[part]
        values=[]
        old=np.asarray(original_profiles[part]['radius_cm'])
        for k in range(41):
            t=t0+(t1-t0)*k/40;near=[(x,y) for tt,x,y in samples if abs(tt-t)<.045]
            if near:
                rx=max(abs(x) for x,y in near)+margin
                fy=max([0]+[y for x,y in near])+margin;by=max([0]+[-y for x,y in near])+margin
                fac=max([1]+[math.sqrt((x/rx)**2+(y/(fy if y>=0 else by))**2) for x,y in near])
                values.append([rx*fac,fy*fac,by*fac])
            else:values.append(old[k].tolist())
        raw=np.asarray(values)
        # A smooth conservative enclosure removes sample bumps without hiding
        # skin by scaling the character or masking body components.
        smooth=raw.copy()
        for _ in range(8):smooth[1:-1]=.5*smooth[1:-1]+.25*(smooth[:-2]+smooth[2:])
        smooth+=np.maximum(0,np.max(raw-smooth,axis=0))+.08
        smooth=np.maximum(smooth,old*.62)
        def interp(arr,t):
            f=max(0,min(1,(t-t0)/(t1-t0)))*40;k=min(39,int(f));q=f-k
            return arr[k]*(1-q)+arr[k+1]*q
        selected=[]
        for ob in PARTS[part]:
            name=ob.name.lower()
            if part=='knight':yes='rerebrace' in name
            elif part=='glove':yes=any(s in name for s in ['vambrace','forearm guard','forearm gilt'])
            elif part=='pants':yes='cuisse' in name
            else:yes=any(s in name for s in ['greave','calf backplate','calf catch','posterior ankle','rear ankle'])
            if not yes:continue
            for v in ob.data.vertices:
                p=ueco(v.co);side='l' if p.x>0 else 'r';a=Vector(bones[first+side]['world']['translation']);b=Vector(bones[last+side]['world']['translation'])
                aa,bb,axis,ss,ff=frame(a,b);q=p-a;t=q.dot(axis)/(b-a).length
                if not t0-.10<t<t1+.10:continue
                ox,of,oback=interp(old,t);nx,nf,nb=interp(smooth,t)
                x=q.dot(ss);y=q.dot(ff)
                v.co=blendco(a+axis*q.dot(axis)+ss*x*(nx/ox)+ff*y*((nf/of) if y>=0 else (nb/oback)))
            finish(ob,0,0);selected.append(ob.name)
        report[part]={'old_radius_cm':old.tolist(),'measured_radius_cm':smooth.tolist(),'fitting_margin_cm':margin,'objects':selected,'basis':'actual body remapped into exact armour bind plus retained neutral lining'}

    # A disconnected raised shoulder tongue was visible even after the yoke
    # correction. Remove that separate tongue; keep the five lames and their rims.
    remove('knight',lambda o:'pauldron raised upper ridge' in o.name or 'shoulder ridge gilt piping' in o.name)
    # The repeated rear straps were visually excessive and were rejected.
    # Keep only the small lateral hinge hardware; no stripe pattern across legs.
    for part in ['pants','boot']:
        remove(part,lambda o:any(s in o.name.lower() for s in ['posterior cuisse leather fastening','cuisse buckle','rear greave recessed leather catch','calf catch buckle']))
    sc['white_measured_clearances']=1
    (P/'white_knight_measured_clearances.json').write_text(json.dumps(report,indent=2))
