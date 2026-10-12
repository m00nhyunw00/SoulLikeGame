"""Seat soft layers inside plate walls in both wearable and drop meshes."""

def refine_white_drop_seams():
    from mathutils.bvhtree import BVHTree
    def tree_for(objects):
        vs=[];fs=[]
        for ob in objects:
            start=len(vs);vs.extend([ueco(v.co) for v in ob.data.vertices]);fs.extend([tuple(start+i for i in f.vertices) for f in ob.data.polygons])
        return BVHTree.FromPolygons(vs,fs)
    neck=tree_for([o for o in PARTS['knight'] if 'Gorget overlapping lame' in o.name])
    waist=tree_for([o for o in PARTS['knight'] if 'articulated waist lame' in o.name])
    changes={}
    for ob in PARTS['knight']:
        gorget='runtime-fitted gorget underlining' in ob.name
        torso='fitted mail and padded enclosure knight' in ob.name
        if not (gorget or torso):continue
        count=0;maxmove=0.
        for v in ob.data.vertices:
            p=ueco(v.co)
            if gorget and p.z>153 and abs(p.x)<8 and p.y>.5:tree=neck;center=Vector((0,-1.55,p.z));margin=.38
            elif torso and p.z<109 and abs(p.x)<24:tree=waist;center=Vector((0,2.3,p.z));margin=.42
            else:continue
            q=p-center;r=q.length
            if r<1:continue
            hit,n,idx,d=tree.ray_cast(center,q/r,40)
            if hit is not None and r>d-margin:
                delta=r-(d-margin)
                if delta>(7 if gorget else 3):continue
                v.co=blendco(center+q*((d-margin)/r));count+=1;maxmove=max(maxmove,delta)
        finish(ob,0,0);changes[ob.name]={'seated_vertices':count,'maximum_cm':maxmove}
    sc['white_drop_seams']=1
    (P/'white_drop_seams.json').write_text(json.dumps({'revision':32,'plate_inside_clearance_cm':{'neck_front_upper':.38,'waist':.42},'changes':changes,'pants_boundary_note':'Final continuous waist/cuff clipping is recorded by refine_white_waist_coverage.py','static_skeletal_same_geometry':True},indent=2))
