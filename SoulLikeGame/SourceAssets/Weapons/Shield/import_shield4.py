import unreal,json
from pathlib import Path
W=Path(unreal.Paths.project_dir()).resolve()/'Saved/AssetEditSessions/LionPairReimport'
W.mkdir(parents=True,exist_ok=True)
S=Path(unreal.Paths.project_dir()).resolve()/'SourceAssets/Weapons/Shield'
P='/Game/_Assets/Weapons/Mesh/Weapons/Shields';MP='/Game/_Assets/Weapons/Materials/Weapons/Shields'
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is None
if not globals().get('skip_materials',False):exec((S/'setup_shield4_materials.py').read_text(),{'__name__':'shield4_material_setup'})
opts=unreal.FbxImportUI()
for k,v in {'import_mesh':True,'import_as_skeletal':False,'import_materials':False,'import_textures':False,'import_animations':False,'mesh_type_to_import':unreal.FBXImportType.FBXIT_STATIC_MESH,'automated_import_should_detect_type':False}.items():opts.set_editor_property(k,v)
data=opts.get_editor_property('static_mesh_import_data')
for k,v in {'combine_meshes':True,'auto_generate_collision':False,'generate_lightmap_u_vs':True,'convert_scene':True,'convert_scene_unit':True,'force_front_x_axis':False,'normal_import_method':unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS,'vertex_color_import_option':unreal.VertexColorImportOption.REPLACE}.items():data.set_editor_property(k,v)
task=unreal.AssetImportTask()
for k,v in {'filename':str(S/'SM_Shield_4.fbx'),'destination_path':P,'destination_name':'SM_Shield_4','automated':True,'replace_existing':True,'save':False,'options':opts,'factory':unreal.FbxFactory()}.items():task.set_editor_property(k,v)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
previous=unreal.SystemLibrary.get_console_variable_int_value('Interchange.FeatureFlags.Import.FBX')
unreal.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0')
try:unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
finally:unreal.SystemLibrary.execute_console_command(world,f'Interchange.FeatureFlags.Import.FBX {previous}')
m=unreal.load_asset(P+'/SM_Shield_4');ref=unreal.load_asset(P+'/SM_Shield_1');assert m
materials={'LionFace':'M_Shield4_LionFace','GildedFittings':'M_Shield4_Fittings','ReferenceBacking':'M_Shield'}
for i,slot in enumerate(m.static_materials):m.set_material(i,unreal.load_asset(MP+'/'+materials[str(slot.material_slot_name)]))
sub=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
sub.set_convex_decomposition_collisions(m,1,32,100000)
for k in ('collision_reponse','collision_trace_flag','default_instance','double_sided_geometry','never_needs_cooked_collision_data','phys_material','physics_type','walkable_slope_override'):
 m.get_editor_property('body_setup').set_editor_property(k,ref.get_editor_property('body_setup').get_editor_property(k))
for k in ('light_map_resolution','light_map_coordinate_index','lod_group','allow_cpu_access','support_uniformly_distributed_sampling','generate_mesh_distance_field','distance_field_self_shadow_bias','complex_collision_mesh','nanite_settings','lod_for_collision','never_stream'):
 m.set_editor_property(k,ref.get_editor_property(k))
# Preserve the reference lightmap channel index (2), generating into that channel.
build=sub.get_lod_build_settings(m,0)
build.recompute_normals=False;build.recompute_tangents=True;build.use_full_precision_u_vs=True
build.dst_lightmap_index=2;build.src_lightmap_index=1
sub.set_lod_build_settings(m,0,build)
print('SHIELD4_IMPORTED',m.get_bounds(),sub.get_lod_count(m),sub.get_convex_collision_count(m))
(W/'shield4_import_complete.txt').write_text('Shield4 imported, reference policies copied, fitted convex collision.')
