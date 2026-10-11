"""Read-only exact rotation/scale checks supplement the saved translation checks."""
import unreal,json,math
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();P=R/'SourceAssets/Armour/Knight03';reports={}
model=json.loads((P/'knight03_model_stats.json').read_text())
for part,info in model['parts'].items():
    sk=unreal.load_asset('/Game/_Assets/Armour/Meshes/'+info['skeletal']);dm=unreal.DynamicMesh()
    _,ok=unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(sk,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD(lod_index=0));assert ok==unreal.GeometryScriptOutcomePins.SUCCESS
    _,bones=unreal.GeometryScript_BoneWeights.get_all_bones_info(dm)
    ref=json.loads((P/'ReferenceBasis'/(info['rig_reference_key']+'_rest.json')).read_text())
    qe=0.;se=0.
    for b,r in zip(bones,ref['bones']):
        q=b.world_transform.rotation;source=r['world']['rotation'];target=[q.x,q.y,q.z,q.w]
        qe=max(qe,min(math.dist(target,source),math.dist([-x for x in target],source)))
        s=b.world_transform.scale3d;se=max(se,math.dist([s.x,s.y,s.z],r['world']['scale']))
    assert qe<.0001 and se<.0001,(part,qe,se)
    reports[part]={'maximum_quaternion_component_distance':qe,'maximum_scale_distance':se,'bone_count':len(bones)}
(P/'bind_transform_verification.json').write_text(json.dumps(reports,indent=2));print(reports)
