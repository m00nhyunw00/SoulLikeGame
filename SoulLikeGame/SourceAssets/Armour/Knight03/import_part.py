"""Import one owned pair, preserving exact player bind pose and authored skin weights."""
import unreal,json,math,itertools
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();P=R/'SourceAssets/Armour/Knight03';W=R/'Saved/AssetEditSessions/20261012_Knight03'
part=globals()['part']
assert part in ['helmet','knight','pants','glove','boot']
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is None
MP='/Game/_Assets/Armour/Meshes';MAT='/Game/_Assets/Armour/Materials'
stats=json.loads((P/'knight03_model_stats.json').read_text())['parts'][part]
smname=stats['static'];skname=stats['skeletal'];sp=MP+'/'+smname;kp=MP+'/'+skname
ownership=W/(part+'_owned.json')
existing=[a for a in [sp,kp] if unreal.EditorAssetLibrary.does_asset_exist(a)]
assert not existing or ownership.exists(),'Existing asset without task ownership: '+str(existing)
ownership.write_text(json.dumps([sp,kp]))
def progress(s):(W/(part+'_import_progress.txt')).write_text(s)
progress('import static FBX')
# Import into a temporary asset, then update the existing mesh in place. The
# user's BP3 references, body setup and drop collision must survive the edit.
existing_static=unreal.load_asset(sp) if unreal.EditorAssetLibrary.does_asset_exist(sp) else None
temporary_name='_Knight03_Import_'+smname if existing_static else smname
temporary_path=MP+'/'+temporary_name
assert not existing_static or not unreal.EditorAssetLibrary.does_asset_exist(temporary_path),'Unexpected unfinished import asset'
preserved_body=existing_static.get_editor_property('body_setup') if existing_static else None
preserved_collision=str(preserved_body.get_editor_property('agg_geom')) if preserved_body else None
opt=unreal.FbxImportUI()
for k,v in {'import_mesh':True,'import_as_skeletal':False,'import_materials':False,'import_textures':False,'import_animations':False,'mesh_type_to_import':unreal.FBXImportType.FBXIT_STATIC_MESH,'automated_import_should_detect_type':False}.items():opt.set_editor_property(k,v)
for k,v in {'combine_meshes':True,'auto_generate_collision':False,'generate_lightmap_u_vs':False,'convert_scene':True,'convert_scene_unit':True,'force_front_x_axis':False,'vertex_color_import_option':unreal.VertexColorImportOption.REPLACE,'normal_import_method':unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS}.items():opt.static_mesh_import_data.set_editor_property(k,v)
t=unreal.AssetImportTask()
for k,v in {'filename':str(P/(smname+'.fbx')),'destination_path':MP,'destination_name':temporary_name,'automated':True,'replace_existing':False,'save':False,'options':opt,'factory':unreal.FbxFactory()}.items():t.set_editor_property(k,v)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world();prev=unreal.SystemLibrary.get_console_variable_int_value('Interchange.FeatureFlags.Import.FBX')
unreal.SystemLibrary.execute_console_command(w,'Interchange.FeatureFlags.Import.FBX 0')
try:unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
finally:unreal.SystemLibrary.execute_console_command(w,f'Interchange.FeatureFlags.Import.FBX {prev}')
imported=unreal.load_asset(temporary_path);assert imported
sm=imported
for i,m in enumerate(sm.static_materials):
    slot=str(m.material_slot_name);mi=unreal.load_asset(MAT+'/MI_knight_03_'+slot);assert mi,slot;sm.set_material(i,mi)
dm=unreal.DynamicMesh()
_,ok=unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(request_tangents=True),unreal.GeometryScriptMeshReadLOD(lod_index=0));assert ok==unreal.GeometryScriptOutcomePins.SUCCESS
if part=='boot':
    # Collapse sub-micron cap edges before tangent generation. The FBX float
    # round trip can leave a nearly coincident sole corner with a zero tangent.
    unreal.GeometryScript_MeshRepair.repair_mesh_degenerate_geometry(dm,unreal.GeometryScriptDegenerateTriangleOptions(min_triangle_area=.0001,min_edge_length=.0001,compact_on_completion=True))
unreal.GeometryScript_Normals.compute_tangents(dm,unreal.GeometryScriptTangentsOptions())
mats=list(sm.static_materials)
writeopt=unreal.GeometryScriptCopyMeshToAssetOptions(enable_recompute_normals=False,enable_recompute_tangents=False,replace_materials=True,new_materials=[m.material_interface for m in mats],new_material_slot_names=[m.material_slot_name for m in mats])
if existing_static:sm=existing_static
_,ok=unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm,sm,writeopt,unreal.GeometryScriptMeshWriteLOD(lod_index=0));assert ok==unreal.GeometryScriptOutcomePins.SUCCESS
if preserved_body:
    assert sm.get_editor_property('body_setup')==preserved_body
    assert str(preserved_body.get_editor_property('agg_geom'))==preserved_collision,'Drop collision changed during geometry update'
offset=stats['offset'];unreal.GeometryScript_MeshTransforms.translate_mesh(dm,unreal.Vector(*offset))
progress('assign player bones and authored weights')
body=unreal.load_asset(stats.get('rig_reference','/Game/_Assets/Characters/MetaHumans/Nasim_High/Body/SKM_Nasim_BodyMesh'));bonesmesh=unreal.DynamicMesh()
_,ok=unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(body,bonesmesh,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD(lod_index=0));assert ok==unreal.GeometryScriptOutcomePins.SUCCESS
unreal.GeometryScript_BoneWeights.copy_bones_from_mesh(bonesmesh,dm)
_,bones=unreal.GeometryScript_BoneWeights.get_all_bones_info(dm);ids={str(b.name):b.index for b in bones}
unreal.GeometryScript_BoneWeights.mesh_create_bone_weights(dm)
skin=json.loads((P/(part+'_03_skin.json')).read_text());points=skin['positions'];weights=skin['weights'];cell=.01
def key(p):return tuple(round(c/cell) for c in p)
lookup={}
for i,p in enumerate(points):lookup.setdefault(key(p),[]).append(i)
_,vl,gaps=unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm,False);assert not gaps
vs=unreal.GeometryScript_List.convert_vector_list_to_array(vl);maxdist=0.;used=set();maxerror=0.;cache={}
for vi,v in enumerate(vs):
    p=[v.x,v.y,v.z];kk=key(p);candidates=lookup.get(kk,[])
    if not candidates or min(math.dist(p,points[idx]) for idx in candidates)>.0001:
        candidates=[idx for delta in itertools.product([-1,0,1],repeat=3) for idx in lookup.get(tuple(kk[i]+delta[i] for i in range(3)),[])]
    assert candidates,(part,vi,p)
    closest=min(candidates,key=lambda idx:math.dist(p,points[idx]));dist=math.dist(p,points[closest]);maxdist=max(maxdist,dist);assert dist<.006,(vi,p,points[closest],dist)
    ws=weights[closest];total=sum(wt for n,wt in ws);maxerror=max(maxerror,abs(total-1));assert total>.99
    ck=tuple((n,round(wt/total,7)) for n,wt in ws)
    if ck not in cache:cache[ck]=[unreal.GeometryScriptBoneWeight(bone_index=ids[n],weight=wt/total) for n,wt in ws]
    _,valid=unreal.GeometryScript_BoneWeights.set_vertex_bone_weights(dm,vi,cache[ck]);assert valid
    used.update(n for n,wt in ws)
progress('create skeletal asset')
materials={str(m.material_slot_name):m.material_interface for m in sm.static_materials}
if unreal.EditorAssetLibrary.does_asset_exist(kp) and unreal.load_asset(kp).skeleton!=body.skeleton:
    assert ownership.exists()
    assert not unreal.EditorAssetLibrary.find_package_referencers_for_asset(kp,False),'An external asset now uses this draft; preserve it'
    import shutil
    backup=W/'rejected_asset_backup';backup.mkdir(exist_ok=True)
    file=R/'Content/_Assets/Armour/Meshes'/(skname+'.uasset')
    if file.exists() and not (backup/file.name).exists():shutil.copy2(file,backup/file.name)
    assert unreal.EditorAssetLibrary.delete_asset(kp)
if unreal.EditorAssetLibrary.does_asset_exist(kp):
    sk=unreal.load_asset(kp)
    writeopt.bone_hierarchy_mismatch_handling=unreal.GeometryScriptBoneHierarchyMismatchHandling.CREATE_NEW_REFERENCE_SKELETON
    _,ok=unreal.GeometryScript_AssetUtils.copy_mesh_to_skeletal_mesh(dm,sk,writeopt,unreal.GeometryScriptMeshWriteLOD(lod_index=0))
else:
    sk,ok=unreal.GeometryScript_NewAssetUtils.create_new_skeletal_mesh_asset_from_mesh(dm,body.skeleton,kp,unreal.GeometryScriptCreateNewSkeletalMeshAssetOptions(enable_recompute_normals=False,enable_recompute_tangents=False,materials=materials,use_mesh_bone_proportions=True))
assert ok==unreal.GeometryScriptOutcomePins.SUCCESS and sk
sk.set_editor_property('physics_asset',None)
for asset,sub in [(sm,unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)),(sk,unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem))]:
    bs=sub.get_lod_build_settings(asset,0);bs.recompute_normals=False;bs.recompute_tangents=False;bs.use_full_precision_u_vs=True;bs.use_high_precision_tangent_basis=True;sub.set_lod_build_settings(asset,0,bs)
for path in [sp,kp]:assert unreal.EditorAssetLibrary.save_asset(path,only_if_is_dirty=False)
if existing_static:assert unreal.EditorAssetLibrary.delete_asset(temporary_path)
report={'part':part,'static':sp,'skeletal':kp,'skeleton':sk.skeleton.get_path_name(),'vertices':len(vs),'triangles':dm.get_triangle_count(),'weight_transfer_max_distance_cm':maxdist,'source_weight_max_sum_error':maxerror,'used_bones':sorted(used),'offset':offset,'saved':True}
(W/(part+'_import_report.json')).write_text(json.dumps(report,indent=2));progress('COMPLETE');print(json.dumps(report))
