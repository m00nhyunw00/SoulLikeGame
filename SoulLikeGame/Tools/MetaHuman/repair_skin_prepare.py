"""Restore full clothed-body coverage and remove the baked upper underwear.

Run through run_editor_task.schedule, outside Rider's TaskGraph callback.
Lower underwear remains part of the standard MetaHuman skin.
"""
import json
from pathlib import Path
import unreal

root = Path(unreal.Paths.project_dir())
(root / 'Saved/MetaHumanRepair').mkdir(parents=True, exist_ok=True)
character = unreal.load_asset('/Game/MetaHumans/Nasim')
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
assert sub.is_object_added_for_editing(character) or sub.try_add_object_to_edit(character)
settings = character.get_editor_property('skin_settings')
skin = settings.get_editor_property('skin')
skin.set_editor_property('show_top_underwear', False)
settings.set_editor_property('skin', skin)
sub.commit_skin_settings(character, settings)
for role in ['Torso', 'Legs', 'Feet']:
    item = unreal.load_asset('/Game/MetaHumans/Clothing/MedievalPeasant/Nasim/Wardrobe/WI_Nasim_Peasant_' + role)
    editor = item.get_editor_property('pipeline').get_editor_property('editor_pipeline')
    face_map = editor.get_editor_property('BodyHiddenFaceMapTexture')
    face_map.set_editor_property('texture', None)
    editor.set_editor_property('BodyHiddenFaceMapTexture', face_map)
    unreal.EditorAssetLibrary.save_loaded_asset(item)
sub.on_edit_preview_collection(character)
unreal.EditorAssetLibrary.save_loaded_asset(character)
ready = sub.can_build_meta_human(character, True)
print('Skin prepared; build ready:', ready)
if not ready:
    sub.request_texture_sources(character)
    print('Requested character texture sources if needed.')
(root / 'Saved/MetaHumanRepair/skin_prepare.json').write_text(json.dumps({
    'show_top_underwear': False, 'geometry_removal_masks': False,
    'build_ready_at_prepare': ready,
}, indent=2))
