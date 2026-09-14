import unreal
import json
from pathlib import Path

root=Path(unreal.Paths.project_dir())
character=unreal.load_asset('/Game/MetaHumans/Nasim')
bp=unreal.load_asset('/Game/MetaHumans/Nasim_High/BP_Nasim_High')
sub=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
mesh_editor=unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
seen=set()
report={}
for handle in sub.k2_gather_subobject_data_for_blueprint(bp):
    data=unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle)
    obj=unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(data)
    if not obj or obj.get_path_name() in seen: continue
    seen.add(obj.get_path_name())
    name=obj.get_name().removesuffix('_GEN_VARIABLE')
    if isinstance(obj,unreal.SkeletalMeshComponent):
        mesh=obj.get_editor_property('skeletal_mesh_asset')
        report[name]={'mesh':mesh.get_path_name() if mesh else None,'scale':str(obj.get_editor_property('relative_scale3d'))}
        if mesh:
            count=mesh_editor.get_lod_count(mesh)
            report[name]['lod_count']=count
            report[name]['vertices']=[mesh_editor.get_num_verts(mesh,i) for i in range(count)]
    if isinstance(obj,unreal.LODSyncComponent):
        report['LODSync']={'num_lods':obj.get_editor_property('num_lods'),
            'components':[str(x) for x in obj.get_editor_property('components_to_sync')],
            'mappings':str(obj.get_editor_property('custom_lod_mapping'))}
report['assembly_settings']=str(character.get_editor_property('assembly_settings'))
report['global_wardrobe_validation']=unreal.get_default_object(unreal.MetaHumanCharacterEditorSettings).get_editor_property('enable_wardrobe_item_validation')
(root/'Saved/MetaHumanOutfitWork/assembly_report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
for role in ['Torso','Legs','Feet']:
    assert role in report and report[role]['mesh'], role
    assert report[role]['lod_count']==4, role
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
unreal.EditorAssetLibrary.save_loaded_asset(character)
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(character)
unreal.SystemLibrary.collect_garbage()
print('Assembly structure verified; character editor closed to release build memory.')
