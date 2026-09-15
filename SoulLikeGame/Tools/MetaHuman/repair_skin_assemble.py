"""Reassemble the existing High character after preparing full skin coverage."""
import unreal

character = unreal.load_asset('/Game/MetaHumans/Nasim')
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
assert sub.can_build_meta_human(character, True)
assert not character.get_editor_property('skin_settings').get_editor_property('skin').get_editor_property('show_top_underwear')
for role in ['Torso', 'Legs', 'Feet']:
    item = unreal.load_asset('/Game/MetaHumans/Clothing/MedievalPeasant/Nasim/Wardrobe/WI_Nasim_Peasant_' + role)
    editor = item.get_editor_property('pipeline').get_editor_property('editor_pipeline')
    assert editor.get_editor_property('BodyHiddenFaceMapTexture').get_editor_property('texture') is None
parameters = unreal.MetaHumanCharacterEditorBuildParameters()
parameters.set_editor_property('pipeline_type', unreal.MetaHumanDefaultPipelineType.OPTIMIZED)
parameters.set_editor_property('pipeline_quality', unreal.MetaHumanQualityLevel.HIGH)
parameters.set_editor_property('absolute_build_path', '/Game/MetaHumans')
parameters.set_editor_property('common_folder_path', '/Game/MetaHumans/Common')
parameters.set_editor_property('animation_system_name', 'AnimBP')
parameters.set_editor_property('name_override', 'Nasim_High')
parameters.set_editor_property('enable_wardrobe_item_validation', True)
sub.build_meta_human(character, parameters)
assert unreal.EditorAssetLibrary.save_directory('/Game/MetaHumans/Nasim_High', only_if_is_dirty=True, recursive=True)
print('Rebuilt Nasim_High with full body geometry and skin upper torso.')
