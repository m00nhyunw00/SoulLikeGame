"""Assemble Nasim with the fitted outfit using UE Optimized / High."""
import unreal
character=unreal.load_asset('/Game/MetaHumans/Nasim')
sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
assert sub.can_build_meta_human(character), 'Nasim is not ready for assembly.'
parameters=unreal.MetaHumanCharacterEditorBuildParameters()
parameters.set_editor_property('pipeline_type',unreal.MetaHumanDefaultPipelineType.OPTIMIZED)
parameters.set_editor_property('pipeline_quality',unreal.MetaHumanQualityLevel.HIGH)
parameters.set_editor_property('absolute_build_path','/Game/MetaHumans')
parameters.set_editor_property('common_folder_path','/Game/MetaHumans/Common')
parameters.set_editor_property('animation_system_name','AnimBP')
parameters.set_editor_property('name_override','Nasim_High')
parameters.set_editor_property('enable_wardrobe_item_validation',True)
sub.build_meta_human(character,parameters)
assert unreal.EditorAssetLibrary.save_directory('/Game/MetaHumans/Nasim_High',only_if_is_dirty=True,recursive=True)
print('Saved UE Optimized / High assembly. Run repair_character_lods.py to refresh BP_Player references and LOD settings.')
