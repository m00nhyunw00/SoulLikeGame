"""Reimport only Knight03 metal maps and tune its four metal instances."""
from pathlib import Path
import unreal as u,json
P=Path(u.Paths.project_dir()).resolve()/'SourceAssets/Armour/Knight03'
assert not u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
ME=u.MaterialEditingLibrary
for suffix in ['D','N','ORM']:
    name='T_knight_03_Metal_'+suffix
    task=u.AssetImportTask();task.filename=str(P/(name+'.png'));task.destination_path='/Game/_Assets/Armour/Textures';task.destination_name=name
    task.automated=True;task.replace_existing=True;task.replace_existing_settings=False;task.save=False
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert task.imported_object_paths
    tex=u.load_asset(task.destination_path+'/'+name)
    tex.set_editor_property('srgb',suffix=='D')
    tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP if suffix=='N' else u.TextureCompressionSettings.TC_MASKS if suffix=='ORM' else u.TextureCompressionSettings.TC_DEFAULT)
    assert u.EditorAssetLibrary.save_loaded_asset(tex,False)
record={}
for slot,bias,strength in [('Steel',0,.85),('Gold',.015,.72),('DarkSteel',.07,.85),('Edge',-.035,.70)]:
    mat=u.load_asset('/Game/_Assets/Armour/Materials/MI_knight_03_'+slot)
    values={'RoughnessBias':bias,'NormalStrength':strength,'EdgeBrightness':1.10,'EdgeWear':.60,'EdgePolish':.075}
    for name,value in values.items():ME.set_material_instance_scalar_parameter_value(mat,name,value)
    ME.update_material_instance(mat);assert u.EditorAssetLibrary.save_loaded_asset(mat,False)
    record[slot]={name:ME.get_material_instance_scalar_parameter_value(mat,name) for name in values}
(P/'paladin_worn_material_parameters.json').write_text(json.dumps(record,indent=2))
print('Saved Knight03 worn metal maps and four metal instances')
