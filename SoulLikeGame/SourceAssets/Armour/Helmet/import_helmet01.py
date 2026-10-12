import unreal,json
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();P=R/'SourceAssets/Armour/Helmet';W=R/'Saved/AssetEditSessions/20261012_HelmetTorsoColor'
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is None
# Keep the existing trim, worn textures, master graph, and lining unchanged.
mi=unreal.load_asset('/Game/_Assets/Armour/Materials/MI_helmet_01_Steel')
unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi,'Tint',unreal.LinearColor(.62,.635,.62,1))
unreal.MaterialEditingLibrary.update_material_instance(mi)
MP='/Game/_Assets/Armour/Meshes';MAT='/Game/_Assets/Armour/Materials'
existing=unreal.EditorAssetLibrary.does_asset_exist(MP+'/SM_helmet_01')
assert not existing or (W/'backup/Content/_Assets/Armour/Meshes/SM_helmet_01.uasset').exists(),'Reimport requires a current asset backup'
(W/'owned_assets.json').write_text(json.dumps([MP+'/SM_helmet_01',MP+'/SKM_helmet_01']))
sm_before=unreal.load_asset(MP+'/SM_helmet_01')
collision_keys=['collision_reponse','collision_trace_flag','default_instance','double_sided_geometry','phys_material','physics_type','agg_geom']
collision_saved={k:sm_before.get_editor_property('body_setup').get_editor_property(k) for k in collision_keys}
opt=unreal.FbxImportUI()
for k,v in {'import_mesh':True,'import_as_skeletal':False,'import_materials':False,'import_textures':False,'import_animations':False,'mesh_type_to_import':unreal.FBXImportType.FBXIT_STATIC_MESH,'automated_import_should_detect_type':False}.items():opt.set_editor_property(k,v)
d=opt.static_mesh_import_data
for k,v in {'combine_meshes':True,'auto_generate_collision':False,'generate_lightmap_u_vs':True,'convert_scene':True,'convert_scene_unit':True,'force_front_x_axis':False,'vertex_color_import_option':unreal.VertexColorImportOption.REPLACE,'normal_import_method':unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS}.items():d.set_editor_property(k,v)
t=unreal.AssetImportTask()
for k,v in {'filename':str(P/'SM_helmet_01.fbx'),'destination_path':MP,'destination_name':'SM_helmet_01','automated':True,'replace_existing':existing,'save':False,'options':opt,'factory':unreal.FbxFactory()}.items():t.set_editor_property(k,v)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world();prev=unreal.SystemLibrary.get_console_variable_int_value('Interchange.FeatureFlags.Import.FBX')
unreal.SystemLibrary.execute_console_command(w,'Interchange.FeatureFlags.Import.FBX 0')
try:unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
finally:unreal.SystemLibrary.execute_console_command(w,f'Interchange.FeatureFlags.Import.FBX {prev}')
sm=unreal.load_asset(MP+'/SM_helmet_01');assert sm
for i,s in enumerate(sm.static_materials):sm.set_material(i,unreal.load_asset(MAT+'/MI_helmet_01_'+str(s.material_slot_name)))
# Preserve the user's current static pickup collision settings.
for k,v in collision_saved.items():sm.get_editor_property('body_setup').set_editor_property(k,v)
dm=unreal.DynamicMesh();_,ok=unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(request_tangents=True),unreal.GeometryScriptMeshReadLOD(lod_index=0));assert ok==unreal.GeometryScriptOutcomePins.SUCCESS
offset=json.loads((P/'helmet01_model_stats.json').read_text())['static_to_skeletal_translation']
unreal.GeometryScript_MeshTransforms.translate_mesh(dm,unreal.Vector(*offset))
body=unreal.load_asset('/Game/_Assets/Characters/MetaHumans/Nasim_High/Body/SKM_Nasim_BodyMesh');bones=unreal.DynamicMesh()
_,ok=unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(body,bones,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD(lod_index=0));assert ok==unreal.GeometryScriptOutcomePins.SUCCESS
unreal.GeometryScript_BoneWeights.copy_bones_from_mesh(bones,dm)
_,infos=unreal.GeometryScript_BoneWeights.get_all_bones_info(dm);head=next(b.index for b in infos if str(b.name)=='head')
unreal.GeometryScript_BoneWeights.mesh_create_bone_weights(dm)
unreal.GeometryScript_BoneWeights.set_all_vertex_bone_weights(dm,[unreal.GeometryScriptBoneWeight(bone_index=head,weight=1)])
ids={str(b.name):b.index for b in infos}
_,vl,_=unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm,False)
for vi,v in enumerate(unreal.GeometryScript_List.convert_vector_list_to_array(vl)):
 if v.z<151 and abs(v.x)<8.6 and -8.5<v.y<10:
  if v.z>=146:
   t=max(0,min(1,(v.z-146)/5));weights=[(ids['neck_01'],1-t),(head,t)]
  else:
   t=max(0,min(1,(v.z-140)/6));weights=[(ids['spine_05'],1-t),(ids['neck_01'],t)]
  _,valid=unreal.GeometryScript_BoneWeights.set_vertex_bone_weights(dm,vi,[unreal.GeometryScriptBoneWeight(bone_index=b,weight=a) for b,a in weights if a>0]);assert valid
skpath=MP+'/SKM_helmet_01'
materials={str(s.material_slot_name):s.material_interface for s in sm.static_materials}
if unreal.EditorAssetLibrary.does_asset_exist(skpath):
 sk=unreal.load_asset(skpath)
 _,ok=unreal.GeometryScript_AssetUtils.copy_mesh_to_skeletal_mesh(dm,sk,unreal.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False,enable_recompute_tangents=True,replace_materials=True,new_materials=list(materials.values()),new_material_slot_names=list(materials.keys())),unreal.GeometryScriptMeshWriteLOD(lod_index=0))
else:
 sk,ok=unreal.GeometryScript_NewAssetUtils.create_new_skeletal_mesh_asset_from_mesh(dm,body.skeleton,skpath,unreal.GeometryScriptCreateNewSkeletalMeshAssetOptions(enable_recompute_normals=False,enable_recompute_tangents=True,materials=materials,use_mesh_bone_proportions=True))
assert ok==unreal.GeometryScriptOutcomePins.SUCCESS and sk
sk.set_editor_property('physics_asset',None)
(W/'import_complete.json').write_text(json.dumps({'static':sm.get_path_name(),'skeletal':sk.get_path_name(),'skeleton':sk.skeleton.get_path_name(),'head_index':head,'bones':len(infos),'static_bounds':str(sm.get_bounds()),'skeletal_bounds':str(sk.get_bounds()),'materials':materials.keys().__str__()},indent=2))
print('HELMET_IMPORT_COMPLETE',sm.get_bounds(),sk.get_bounds())
