"""Keep the fitted cuirass continuous; replace the floating insert with relief.
Remove the old hanging cloth that intersects the replacement rear tassets.
"""
def finish_harness():
    from mathutils.bvhtree import BVHTree
    if any(o.get('harness_finish')==13 for o in PARTS['knight']):return
    remove=[o for o in PARTS['knight'] if any(s in o.name for s in ['Photo swept continuous','Cuirass fitted silver','Breastplate fine collar'])]
    for ob in remove:PARTS['knight'].remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
    ob=next(o for o in PARTS['knight'] if o.name.startswith('Reference-fitted'))
    comps=json.loads((P/'ReferenceBasis/reference_components.json').read_text())['knight']
    ref=REFS['knight'];ids=next(c['ids'] for c in comps if c['vertices']==315)
    before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(P/'ReferenceBasis/reference_chest.fbx'),use_anim=False,ignore_leaf_bones=True)
    new=set(bpy.data.objects)-before;basis=next(x for x in new if x.type=='MESH')
    activate(basis);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    keys={tuple(round(x,3) for x in ueco(basis.data.vertices[i].co)) for i in ids}
    for x in new:bpy.data.objects.remove(x,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table()
    doomed=[v for v in bm.verts if tuple(round(x,3) for x in ueco(v.co)) in keys]
    assert len(doomed)>=300,len(doomed)
    bmesh.ops.delete(bm,geom=doomed,context='VERTS');bm.to_mesh(ob.data);bm.free()
    tree=BVHTree.FromPolygons([v.co for v in ob.data.vertices],[list(f.vertices) for f in ob.data.polygons])
    kd=KDTree(len(ref['positions']))
    for i,p in enumerate(ref['positions']):kd.insert(Vector(p),i)
    kd.balance();start=len(PARTS['knight'])
    def surface(x,z,lift):
        hit,n,idx,d=tree.ray_cast(blendco((x,50,z)),blendco((0,-1,0)),80)
        assert hit is not None,(x,z)
        p=ueco(hit);p.y+=lift;return p
    for sign in [-1,1]:
        for k in range(3):
            path=curve([(sign*(2.5+2.8*k),0,145.0-1.7*k),(sign*(9+2.8*k),0,132),(sign*(18.5-1.6*k),0,121),(sign*(8.0-1.4*k),0,112.6)],64)
            def flute(u,v,path=path,k=k):
                t=v*64;i=min(63,int(t));p=path[i].lerp(path[i+1],t-i)
                d=(path[min(64,i+1)]-path[max(0,i-1)]).normalized();cross=Vector((d.z,0,-d.x))
                q=(u*2-1);p+=cross*q*(.26-.025*k)*math.sin(math.pi*(.04+.92*v))
                return surface(p.x,p.z,.055+.17*(1-abs(q))**2)
            grid('knight','Swept cuirass shallow forged flute '+str(sign)+str(k),flute,6,64,5,'spine_04',.075,.018,(.12,1.4))
    for ob in PARTS['knight'][start:]:
        groups={g.name:g for g in ob.vertex_groups}
        for vertex in ob.data.vertices:
            p=ueco(vertex.co);_,idx,d=kd.find(p)
            for g in ob.vertex_groups:g.remove([vertex.index])
            ws=[(ref['bones'][bi]['name'],w) for bi,w in ref['weights'][idx]]
            ws=[(n,w) for n,w in ws if not (p.x>5 and n.endswith('_r') or p.x<-5 and n.endswith('_l'))];s=sum(w for n,w in ws)
            for name,w in ws:
                if name not in groups:groups[name]=ob.vertex_groups.new(name=name)
                groups[name].add([vertex.index],w/s,'REPLACE')
    # Keep the upper lame outside the lower; they must not occupy one surface.
    for ob in PARTS['pants']:
        if 'pointed fluted tasset 1' in ob.name:
            for vertex in ob.data.vertices:
                p=ueco(vertex.co);p.y+=(-.42 if p.y>0 else .42);vertex.co=blendco(p)
    for obs in PARTS.values():
        for ob in obs:ob['harness_finish']=13
