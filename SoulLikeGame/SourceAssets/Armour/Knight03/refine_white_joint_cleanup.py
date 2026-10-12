"""Keep fitted plate boundaries and their small hardware together after refitting."""
def refine_white_joint_cleanup():
    if sc.get('white_joint_cleanup')==1:return
    data=json.loads((P/'white_knight_measured_clearances.json').read_text())
    ends={'glove':('lowerarm_','hand_',.10,1.025),'pants':('thigh_','calf_',.10,.97),'boot':('calf_','foot_',.14,1.06)}
    # Old reference forearm lining must not retain the rejected oversized cuff.
    # The hand lining and the new closed vambrace provide coverage at the wrist.
    bones={b['name']:Vector(b['world']['translation']) for b in REFS['glove']['bones']}
    for ob in PARTS['glove']:
        if not ob.name.startswith('Reference-fitted'):continue
        bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table();doomed=[]
        for v in bm.verts:
            p=ueco(v.co);side='l' if p.x>0 else 'r';a=bones['lowerarm_'+side];b=bones['hand_'+side]
            if (p-a).dot(b-a)/(b-a).length_squared<.88:doomed.append(v)
        bmesh.ops.delete(bm,geom=doomed,context='VERTS');bm.to_mesh(ob.data);bm.free();finish(ob,0,0)
        ob['design_role']='hand underlayer only; old forearm shell removed'
    for part,(first,last,t0,t1) in ends.items():
        old=np.asarray(data[part]['old_radius_cm']);new=np.asarray(data[part]['measured_radius_cm'])
        bones={b['name']:Vector(b['world']['translation']) for b in REFS[part]['bones']}
        def interp(arr,t):
            f=max(0,min(1,(t-t0)/(t1-t0)))*40;k=min(39,int(f));q=f-k
            return arr[k]*(1-q)+arr[k+1]*q
        for ob in list(PARTS[part]):
            if not ob.name.startswith('Peened rivet'):continue
            center=sum((ueco(v.co) for v in ob.data.vertices),Vector())/len(ob.data.vertices)
            side='l' if center.x>0 else 'r';a=bones[first+side];b=bones[last+side]
            aa,bb,axis,ss,ff=frame(a,b);t=(center-a).dot(axis)/(b-a).length
            if part=='pants' and t<.28:
                remove(part,lambda o:o==ob);continue
            if not t0-.06<t<t1+.06:continue
            for v in ob.data.vertices:
                p=ueco(v.co);q=p-a;t=q.dot(axis)/(b-a).length
                ox,of,oback=interp(old,t);nx,nf,nb=interp(new,t);x=q.dot(ss);y=q.dot(ff)
                v.co=blendco(a+axis*q.dot(axis)+ss*x*(nx/ox)+ff*y*((nf/of) if y>=0 else (nb/oback)))
            finish(ob,0,0)
    # The top posterior thigh lame sat behind the seat plates and protruded as a
    # redundant rolled pad. The next overlapping lame begins beneath the tasset.
    remove('pants',lambda o:'articulated posterior cuisse 0' in o.name or 'posterior cuisse forged hem 0' in o.name)
    sc['white_joint_cleanup']=1
