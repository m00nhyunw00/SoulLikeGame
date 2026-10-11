"""Extra lining clearance at the measured axilla in the raised-arm test."""
def refine_underarm():
    ob=next(o for o in PARTS['knight'] if o.name.startswith('Reference-fitted'))
    if ob.get('underarm_revision')==21:return
    before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(P/'ReferenceBasis/reference_chest.fbx'),use_anim=False,ignore_leaf_bones=True)
    added=set(bpy.data.objects)-before
    ref=next(o for o in added if o.type=='MESH')
    activate(ref);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    ids=json.loads((P/'ReferenceBasis/reference_components.json').read_text())['knight'][0]['ids']
    coords={tuple(round(c,4) for c in ref.data.vertices[i].co) for i in ids}
    for o in added:bpy.data.objects.remove(o,do_unlink=True)
    count=0
    for v in ob.data.vertices:
        if tuple(round(c,4) for c in v.co) not in coords:continue
        p=ueco(v.co);x=abs(p.x)
        if 10<x<32 and 128<p.z<156:
            f=min(1,(x-10)/4,(32-x)/4,(p.z-128)/5,(156-p.z)/4)
            v.co+=v.normal.normalized()*(1.05*max(0,f));count+=1
    assert count>20,count
    ob.data.update();ob['underarm_revision']=21;ob['underarm_clearance_vertices']=count
