"""Restore knee lining clearance and give articulated shoes a closed outsole."""
def refine_white_motion():
    if sc.get('white_motion_clearance')==1:return
    before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(P/'ReferenceBasis/reference_pants.fbx'),use_anim=False,ignore_leaf_bones=True)
    added=set(bpy.data.objects)-before;basis=next(o for o in added if o.type=='MESH')
    activate(basis);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    ids=sorted(json.loads((P/'ReferenceBasis/reference_components.json').read_text())['pants'][0]['ids'])
    lining=next(o for o in PARTS['pants'] if o.name.startswith('White Knight fitted mail'))
    # Keep the whole reference lining component. Earlier proximity filtering
    # had dropped seam vertices, so matching its shortened vertex order is unsafe.
    basis.parent=None;basis.matrix_world=Matrix.Identity(4)
    for mod in list(basis.modifiers):basis.modifiers.remove(mod)
    bm=bmesh.new();bm.from_mesh(basis.data);bm.verts.ensure_lookup_table();keep=set(ids)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in keep],context='VERTS');bm.to_mesh(basis.data);bm.free()
    remove('pants',lambda o:o==lining)
    basis.name='White Knight fitted mail and padded enclosure pants';basis['part']='pants';PARTS['pants'].append(basis);materials(basis,4)
    for face in basis.data.polygons:
        for li in face.loop_indices:
            p=basis.data.vertices[basis.data.loops[li].vertex_index].co
            basis.data.uv_layers[0].data[li].uv=(p.x/16+p.y/35,p.z/16)
    for ob in added:
        if ob!=basis:bpy.data.objects.remove(ob,do_unlink=True)
    for ob in PARTS['boot']:
        if 'closed sabaton sole' in ob.name:
            for v in ob.data.vertices:v.co.z-=1.0
        elif 'stitched sole welt' in ob.name:
            for v in ob.data.vertices:v.co.z=-.95+(v.co.z-.08)*1.8
    for sign in [-1,1]:
        cx=sign*15.6;side='l' if sign>0 else 'r'
        for edge in [-1,1]:
            def sidewall(u,v,cx=cx,edge=edge):
                width=5.6+1.4*math.sin(math.pi*u)-4.5*u**7
                return (cx+edge*width,-8.5+37*u,-1.12+1.29*v)
            ob=grid('boot',side+' White Knight sealed leather sole side '+str(edge),sidewall,72,6,3,'foot_'+side,.13,.035,(1.8,.15));skin('boot',ob)
        for end in [0,1]:
            def endwall(u,v,cx=cx,end=end):
                width=5.6 if end==0 else 1.1
                return (cx+(2*u-1)*width,-8.5+37*end,-1.12+1.29*v)
            ob=grid('boot',side+' White Knight sealed sole end '+str(end),endwall,24,6,3,'foot_'+side,.13,.035,(.5,.15));skin('boot',ob)
    sc['white_motion_clearance']=1
