"""Import the rendered equipment PNGs as standalone Unreal UI textures."""
import unreal, json
from pathlib import Path

ROOT=Path(unreal.Paths.project_dir()).resolve()
SOURCE=ROOT/'SourceAssets/UI/ArmourIcons'
DEST='/Game/_Assets/UI'
rows=json.loads((SOURCE/'manifest.json').read_text())
tasks=[]
for row in rows:
    path=DEST+'/'+row['name']
    assert not unreal.EditorAssetLibrary.does_asset_exist(path), 'Existing icon protected: '+path
    task=unreal.AssetImportTask()
    task.set_editor_property('filename',str(SOURCE/(row['name']+'.png')))
    task.set_editor_property('destination_path',DEST)
    task.set_editor_property('destination_name',row['name'])
    task.set_editor_property('automated',True)
    task.set_editor_property('replace_existing',False)
    task.set_editor_property('save',False)
    task.set_editor_property('factory',unreal.TextureFactory())
    tasks.append(task)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
report=[]
for row in rows:
    path=DEST+'/'+row['name']
    t=unreal.load_asset(path)
    assert isinstance(t,unreal.Texture2D), path
    for name,value in {
        'compression_settings':unreal.TextureCompressionSettings.TC_EDITOR_ICON,
        'lod_group':unreal.TextureGroup.TEXTUREGROUP_UI,
        'mip_gen_settings':unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,
        'srgb':True,
        'never_stream':True,
        'compression_no_alpha':False,
        'address_x':unreal.TextureAddress.TA_CLAMP,
        'address_y':unreal.TextureAddress.TA_CLAMP,
    }.items():
        t.set_editor_property(name,value)
    assert unreal.EditorAssetLibrary.save_loaded_asset(t),path
    # Confirm a regular UMG image brush can consume the exact Texture2D.
    widget=unreal.new_object(unreal.Image)
    widget.set_brush_from_texture(t,True)
    assert widget.get_editor_property('brush').get_editor_property('resource_object')==t
    report.append({'asset':path,'blueprint_reference':row['blueprint'],'mesh':row['mesh'],
        'size':[t.blueprint_get_size_x(),t.blueprint_get_size_y()],
        'compression':str(t.get_editor_property('compression_settings')),
        'group':str(t.get_editor_property('lod_group')),
        'srgb':t.get_editor_property('srgb'),'alpha_preserved':not t.get_editor_property('compression_no_alpha'),
        'umg_texture_brush_verified':True})
(SOURCE/'unreal_validation.json').write_text(json.dumps(report,indent=2))
print(json.dumps({'created':len(report),'destination':DEST,'dirty_packages':[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()+unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]}))
