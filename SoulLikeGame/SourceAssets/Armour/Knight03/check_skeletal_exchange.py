"""Run with Blender --background --python to verify exported rigged FBX files."""
import bpy,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;results={}
for part in ['helmet','knight','pants','glove','boot']:
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.fbx(filepath=str(P/('SKM_'+part+'_03.fbx')),use_anim=False,ignore_leaf_bones=False)
    objects=[o for o in bpy.data.objects if o.type=='MESH'];assert len(objects)==1
    ob=objects[0];arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
    groups={g.index:g.name for g in ob.vertex_groups};bad=0;err=0
    for v in ob.data.vertices:
        ws=[g for g in v.groups if g.weight>1e-6];bad+=not bool(ws);err=max(err,abs(sum(g.weight for g in ws)-1))
        assert all(groups[g.group] in arm.data.bones for g in ws)
    assert not bad and err<.002,(part,bad,err)
    metadata=json.loads((P/'knight03_model_stats.json').read_text())['parts'][part]
    reference=json.loads((P/'ReferenceBasis'/(metadata['rig_reference_key']+'_rest.json')).read_text())
    missing=set(b['name'] for b in reference['bones'])-set(b.name for b in arm.data.bones)
    print('FBX_ROOTS',part,arm.name,[(b.name,b.parent.name if b.parent else None) for b in list(arm.data.bones)[:6]])
    # Blender represents Unreal's FBX root node as the Armature object itself.
    if missing=={'root'} and arm.name=='root':missing.clear()
    assert not missing,(part,sorted(missing))
    results[part]={'file':'SKM_'+part+'_03.fbx','vertices':len(ob.data.vertices),'triangles':sum(len(f.vertices)-2 for f in ob.data.polygons),'bones':len(arm.data.bones),'fbx_root_node':arm.name,'weight_max_error':err,'unweighted_vertices':bad}
(P/'skeletal_fbx_verification.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))
