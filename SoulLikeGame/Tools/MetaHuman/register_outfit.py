"""Register the fitted garments in Nasim's wardrobe and persist High assembly settings."""
import unreal
from pathlib import Path

ROOT=Path(unreal.Paths.project_dir())
DEST='/Game/MetaHumans/Clothing/MedievalPeasant'
tools=unreal.AssetToolsHelpers.get_asset_tools()
sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
character=unreal.load_asset('/Game/MetaHumans/Nasim')
collection=sub.get_preview_collection(character)
assert collection, 'Open Nasim in MetaHuman Creator before registering clothing.'
instance=collection.get_editor_property('default_instance')
items=[]
for role in ['Torso','Legs','Feet']:
    mesh=unreal.load_asset(DEST+'/Nasim/Meshes/SK_Nasim_Peasant_'+role)
    assert mesh and mesh.get_bounds().sphere_radius>5, 'Invalid clothing units: '+role
    tex_name='T_Nasim_Peasant_'+role+'_BodyHidden'
    tex_path=DEST+'/Nasim/Masks/'+tex_name
    if not unreal.EditorAssetLibrary.does_asset_exist(tex_path):
        task=unreal.AssetImportTask()
        task.filename=str(ROOT/'SourceAssets/Characters/MedievalPeasant/Nasim'/(tex_name+'.png'))
        task.destination_path=DEST+'/Nasim/Masks'
        task.destination_name=tex_name
        task.automated=True
        task.factory=unreal.TextureFactory()
        task.save=True
        tools.import_asset_tasks([task])
    mask=unreal.load_asset(tex_path)
    mask.set_editor_property('srgb',False)
    mask.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS)
    mask.set_editor_property('virtual_texture_streaming',False)
    name='WI_Nasim_Peasant_'+role
    path=DEST+'/Nasim/Wardrobe/'+name
    wardrobe=unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else tools.create_asset(name,DEST+'/Nasim/Wardrobe',unreal.MetaHumanWardrobeItem,unreal.MetaHumanWardrobeItemFactory())
    reference=unreal.EditorOnlyAssetReference()
    reference.set_editor_property('asset',mesh)
    wardrobe.set_editor_property('principal_asset',reference)
    pipeline=unreal.new_object(unreal.MetaHumanSkeletalMeshPipeline,outer=wardrobe)
    editor_type=unreal.load_class(None,'/Script/MetaHumanDefaultEditorPipeline.MetaHumanSkeletalMeshEditorPipeline')
    editor=unreal.new_object(editor_type,outer=pipeline)
    face_map=unreal.HiddenFaceMapTexture()
    face_map.set_editor_property('texture',mask)
    settings=face_map.get_editor_property('settings')
    settings.set_editor_property('max_shrink_distance',0.6)
    face_map.set_editor_property('settings',settings)
    editor.set_editor_property('BodyHiddenFaceMapTexture',face_map)
    pipeline.set_editor_property('editor_pipeline',editor)
    wardrobe.set_editor_property('pipeline',pipeline)
    unreal.EditorAssetLibrary.save_loaded_asset(wardrobe)
    existing=list(collection.get_item_keys_for_wardrobe_item(wardrobe))
    key=existing[0] if existing else collection.try_add_item_from_wardrobe_item('SkeletalMesh',wardrobe)
    assert key is not None, path
    items.append(key)
    print('REGISTERED',path)
instance.set_single_slot_selection('Outfits',unreal.MetaHumanPaletteItemKey())
instance.set_single_slot_selection('SkeletalMesh',unreal.MetaHumanPaletteItemKey())
for key in items:
    selection=unreal.MetaHumanPipelineSlotSelection()
    selection.set_editor_property('slot_name','SkeletalMesh')
    selection.set_editor_property('selected_item',key)
    assert instance.try_add_slot_selection(selection), 'Failed clothing selection'
character.modify()
sub.on_edit_preview_collection(character)
settings=character.get_editor_property('assembly_settings')
settings.set_editor_property('pipeline_type',unreal.MetaHumanDefaultPipelineType.OPTIMIZED)
settings.set_editor_property('pipeline_quality',unreal.MetaHumanQualityLevel.HIGH)
settings.set_editor_property('animation_system_name','AnimBP')
settings.set_editor_property('name_override','Nasim_High')
assert character.get_editor_property('assembly_settings').get_editor_property('pipeline_type') == unreal.MetaHumanDefaultPipelineType.OPTIMIZED
unreal.EditorAssetLibrary.save_directory(DEST,only_if_is_dirty=True,recursive=True)
unreal.EditorAssetLibrary.save_loaded_asset(character)
sub.assemble_for_preview(character)
print('Nasim wardrobe and UE Optimized / High settings saved.')
