"""Keep each shoulder plate and its attached trim rigid during arm movement."""

def refine_white_shoulder_skin():
    if sc.get('white_shoulder_skin')==1:return
    from mathutils.bvhtree import BVHTree
    plates=[];changed=[]
    for ob in PARTS['knight']:
        if any(s in ob.name.lower() for s in ['pauldron','shoulder rolled lip']):
            anatomical_skin('knight',ob);changed.append(ob.name)
            if 'five-lame pauldron' in ob.name:plates.append(ob)
    # Pins were seated on the previous smooth-skinned shell. Keep their location,
    # but inherit the same rigid transform as the shoulder plate beneath them.
    vs=[];fs=[]
    for ob in plates:
        ob.data.calc_loop_triangles();start=len(vs)
        vs.extend(ueco(v.co) for v in ob.data.vertices)
        fs.extend(tuple(i+start for i in t.vertices) for t in ob.data.loop_triangles)
    tree=BVHTree.FromPolygons(vs,fs,all_triangles=True)
    pins=[]
    for ob in PARTS['knight']:
        if not ob.name.startswith('Peened rivet'):continue
        center=sum((ueco(v.co) for v in ob.data.vertices),Vector())/len(ob.data.vertices)
        hit,n,idx,dist=tree.find_nearest(center)
        if dist>.32:continue
        ob.vertex_groups.clear()
        ob.vertex_groups.new(name='upperarm_'+('l' if center.x>0 else 'r')).add(list(range(len(ob.data.vertices))),1.,'REPLACE')
        pins.append(ob.name)
    sc['white_shoulder_skin']=1
    (P/'white_shoulder_skin_revision.json').write_text(json.dumps({'revision':22,'plates_and_trims':changed,'seated_pins':pins,'flexible_underlayer_unchanged':True,'shared_skeleton_modified':False,'validation':'pending actual raised-arm views'},indent=2))
