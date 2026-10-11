"""Build practical distance LODs, verify assets, and save only owned helmet assets."""
import unreal,json,math,hashlib
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();P=R/'SourceAssets/Armour/Helmet';W=R/'Saved/AssetEditSessions/20261011_HelmetRefinement'
def progress(stage):
 (W/'finalize_progress.txt').write_text(stage)
progress('begin')
assert not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
MP='/Game/_Assets/Armour/Meshes';sm=unreal.load_asset(MP+'/SM_helmet_01');sk=unreal.load_asset(MP+'/SKM_helmet_01')
st=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);ss=unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
for asset in [sm,sk]:
 progress('tangents '+asset.get_name())
 dm=unreal.DynamicMesh()
 read=unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh if isinstance(asset,unreal.SkeletalMesh) else unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh
 write=unreal.GeometryScript_AssetUtils.copy_mesh_to_skeletal_mesh if isinstance(asset,unreal.SkeletalMesh) else unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh
 _,ok=read(asset,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(request_tangents=True),unreal.GeometryScriptMeshReadLOD(lod_index=0));assert ok==unreal.GeometryScriptOutcomePins.SUCCESS
 unreal.GeometryScript_Normals.compute_tangents(dm,unreal.GeometryScriptTangentsOptions())
 mats=list(asset.materials if isinstance(asset,unreal.SkeletalMesh) else asset.static_materials)
 _,ok=write(dm,asset,unreal.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False,enable_recompute_tangents=False,replace_materials=True,new_materials=[m.material_interface for m in mats],new_material_slot_names=[m.material_slot_name for m in mats]),unreal.GeometryScriptMeshWriteLOD(lod_index=0));assert ok==unreal.GeometryScriptOutcomePins.SUCCESS
bs=st.get_lod_build_settings(sm,0);bs.recompute_tangents=False;bs.recompute_normals=False;bs.use_full_precision_u_vs=True;st.set_lod_build_settings(sm,0,bs)
bs=ss.get_lod_build_settings(sk,0);bs.recompute_tangents=False;bs.recompute_normals=False;bs.use_full_precision_u_vs=True;ss.set_lod_build_settings(sk,0,bs)
progress('LOD generation')
assert st.set_lods(sm,unreal.StaticMeshReductionOptions(auto_compute_lod_screen_size=False,reduction_settings=[unreal.StaticMeshReductionSettings(percent_triangles=p,screen_size=s) for p,s in [(1.,1.),(.45,.25),(.18,.10)]]))==3
assert ss.regenerate_lod(sk,3,True,False)
def getmesh(asset,lod=0):
 dm=unreal.DynamicMesh();opt=unreal.GeometryScriptCopyMeshFromAssetOptions(request_tangents=True);read=unreal.GeometryScriptMeshReadLOD(lod_index=lod,lod_type=unreal.GeometryScriptLODType.RENDER_DATA if lod else unreal.GeometryScriptLODType.SOURCE_MODEL)
 fn=unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh if isinstance(asset,unreal.SkeletalMesh) else unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh
 _,ok=fn(asset,dm,opt,read);assert ok==unreal.GeometryScriptOutcomePins.SUCCESS
 _,vl,_=unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm,False)
 return dm,[[v.x,v.y,v.z] for v in unreal.GeometryScript_List.convert_vector_list_to_array(vl)]
sd,sp=getmesh(sm);kd,kp=getmesh(sk);offset=json.loads((P/'helmet01_model_stats.json').read_text())['static_to_skeletal_translation']
progress('geometry correspondence')
def key(v):return tuple(round(x,3) for x in v)
expected={key([v[i]+offset[i] for i in range(3)]) for v in sp};actual={key(v) for v in kp}
# Compare at 0.01 cm tolerance, avoiding a rounded-coordinate boundary artifact.
expected2={tuple(round(x,2) for x in v) for v in [[v[i]+offset[i] for i in range(3)] for v in sp]};actual2={tuple(round(x,2) for x in v) for v in kp}
assert len(sp)==len(kp),(len(sp),len(kp))
assert sum(math.dist(a,[b[i]+offset[i] for i in range(3)])<.001 for a,b in zip(kp,sp))==len(sp),'Static/skeletal vertex correspondence differs'
_,bones=unreal.GeometryScript_BoneWeights.get_all_bones_info(kd);head=next(b.index for b in bones if str(b.name)=='head');used=set();max_error=0;bad_rigid=0
progress('weights')
for i,p in enumerate(kp):
 _,ws,valid=unreal.GeometryScript_BoneWeights.get_vertex_bone_weights(kd,i);assert valid
 ws=[w for w in ws if w.weight>1e-6]
 max_error=max(max_error,abs(sum(w.weight for w in ws)-1))
 used.update(str(bones[w.bone_index].name) for w in ws if w.weight>0)
 if p[2]>151.01 and not (len(ws)==1 and ws[0].bone_index==head and ws[0].weight>.999):bad_rigid+=1
assert max_error<.001 and bad_rigid==0
report={'skeletal':sk.get_path_name(),'static':sm.get_path_name(),'skeleton':sk.skeleton.get_path_name(),'material_slots':[(str(m.material_slot_name),m.material_interface.get_path_name()) for m in sk.materials],'static_skeletal_geometry_equal':True,'max_weight_sum_error':max_error,'rigid_upper_vertices_invalid':bad_rigid,'used_bones':sorted(used),'lods':[],'fit_policy':'Face visible, Hair hidden; natural silhouette with exposed actual neck.'}
progress('LOD and render tangents verification')
for lod in range(3):
 sd,sp=getmesh(sm,lod);kd,kp=getmesh(sk,lod)
 report['lods'].append({'lod':lod,'static_triangles':sd.get_triangle_count(),'skeletal_triangles':kd.get_triangle_count(),'static_vertices':len(sp),'skeletal_vertices':len(kp)})
report['tangent_validation']=[]
for asset in [sm,sk]:
 dm=unreal.DynamicMesh();read=unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh if isinstance(asset,unreal.SkeletalMesh) else unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh
 read(asset,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(request_tangents=True),unreal.GeometryScriptMeshReadLOD(lod_index=0,lod_type=unreal.GeometryScriptLODType.RENDER_DATA))
 _,tx,ty,valid,gaps=unreal.GeometryScript_Normals.get_mesh_per_vertex_tangents(dm,False)
 bad=sum(v.length()<.001 for vl in [tx,ty] for v in unreal.GeometryScript_List.convert_vector_list_to_array(vl));assert valid and not bad,(asset.get_name(),bad)
 report['tangent_validation'].append({'asset':asset.get_name(),'invalid_tangents':bad})
body=unreal.load_asset('/Game/_Assets/Characters/MetaHumans/Nasim_High/Body/SKM_Nasim_BodyMesh');assert sk.skeleton==body.skeleton
report['static_collision_policy']=str(sm.get_editor_property('body_setup').get_editor_property('collision_trace_flag'))
report['static_convex_count']=st.get_convex_collision_count(sm)
report['physics_asset']=str(sk.get_editor_property('physics_asset'))
paths=[MP+'/SM_helmet_01',MP+'/SKM_helmet_01','/Game/_Assets/Armour/Materials/M_helmet_01']
paths+=['/Game/_Assets/Armour/Materials/MI_helmet_01_'+n for n in ['Steel','Trim','Recess','Liner']]
paths+=['/Game/_Assets/Armour/Textures/T_helmet_01_'+n for n in ['D','N','ORM']]
for path in paths:assert unreal.EditorAssetLibrary.save_asset(path,only_if_is_dirty=False),path
progress('saved')
baseline=json.loads((W/'baseline.json').read_text());changed=[p for p,h in baseline['hashes'].items() if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h];assert not changed,changed
report['protected_files_unchanged']=len(baseline['hashes']);report['saved_assets']=paths
report['dirty_content_after']=[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()];report['dirty_maps_after']=[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
(W/'asset_verification.json').write_text(json.dumps(report,indent=2));(P/'helmet01_asset_report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
