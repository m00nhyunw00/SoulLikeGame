"""Read-only snapshot of the five knight armour references used by this project."""
import unreal,json,collections
from pathlib import Path
result={}
for part,name in [('chest','SKM_knight_01'),('pants','SKM_pants_05'),('boots','SKM_boot_04'),('gloves','SKM_glove_01'),('helmet','SKM_helmet_01')]:
 asset=unreal.load_asset('/Game/_Assets/Armour/Meshes/'+name);dm=unreal.DynamicMesh()
 _,ok=unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(asset,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD(lod_index=0));assert ok==unreal.GeometryScriptOutcomePins.SUCCESS
 _,bones=unreal.GeometryScript_BoneWeights.get_all_bones_info(dm)
 _,vl,_=unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm,False);verts=unreal.GeometryScript_List.convert_vector_list_to_array(vl)
 influences=collections.Counter();counts=collections.Counter();ranges={};err=0
 for i,v in enumerate(verts):
  _,weights,valid=unreal.GeometryScript_BoneWeights.get_vertex_bone_weights(dm,i);assert valid
  weights=[w for w in weights if w.weight>1e-6];counts[len(weights)]+=1;err=max(err,abs(sum(w.weight for w in weights)-1))
  for weight in weights:
   bone=str(bones[weight.bone_index].name);influences[bone]+=1
   bounds=ranges.setdefault(bone,[[float('inf'),-float('inf')] for _ in range(3)])
   for k,a in enumerate([v.x,v.y,v.z]):bounds[k][0]=min(bounds[k][0],a);bounds[k][1]=max(bounds[k][1],a)
 result[part]={'path':asset.get_path_name(),'skeleton':asset.skeleton.get_path_name(),'vertex_count':len(verts),'bone_count':len(bones),'influence_count_histogram':dict(counts),'used_bones_vertex_counts':dict(influences),'weighted_vertex_bounds_cm':ranges,'max_weight_sum_error':err}
out=Path(unreal.Paths.project_dir()).resolve()/'SourceAssets/Armour/Helmet/knight_reference_weights.json'
out.write_text(json.dumps(result,indent=2));print(json.dumps({k:{'influences':v['influence_count_histogram'],'used_bones':len(v['used_bones_vertex_counts']),'max_error':v['max_weight_sum_error']} for k,v in result.items()}))
