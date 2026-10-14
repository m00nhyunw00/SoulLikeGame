"""Import the seven new empty-slot silhouettes without replacing existing assets."""
import json
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
SOURCE=ROOT/'SourceAssets/UI/DefaultEquipmentIcons'
DEST='/Game/_Assets/UI'
rows=json.loads((SOURCE/'manifest.json').read_text())
tasks=[]
for row in rows:
    path=DEST+'/'+row['name']
    assert not unreal.EditorAssetLibrary.does_asset_exist(path), path
    task=unreal.AssetImportTask()
    for key,value in {'filename':str(SOURCE/(row['name']+'.png')),'destination_path':DEST,'destination_name':row['name'],'automated':True,'replace_existing':False,'save':False,'factory':unreal.TextureFactory()}.items():
        task.set_editor_property(key,value)
    tasks.append(task)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
report=[]
for row in rows:
    path=DEST+'/'+row['name'];texture=unreal.load_asset(path)
    assert isinstance(texture,unreal.Texture2D),path
    for key,value in {'compression_settings':unreal.TextureCompressionSettings.TC_EDITOR_ICON,'lod_group':unreal.TextureGroup.TEXTUREGROUP_UI,'mip_gen_settings':unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,'srgb':True,'never_stream':True,'compression_no_alpha':False,'address_x':unreal.TextureAddress.TA_CLAMP,'address_y':unreal.TextureAddress.TA_CLAMP}.items():
        texture.set_editor_property(key,value)
    assert unreal.EditorAssetLibrary.save_loaded_asset(texture),path
    widget=unreal.new_object(unreal.Image);widget.set_brush_from_texture(texture,True)
    assert widget.get_editor_property('brush').get_editor_property('resource_object')==texture
    report.append({'asset':path,'slot':row['slot'],'size':[texture.blueprint_get_size_x(),texture.blueprint_get_size_y()],'alpha_preserved':not texture.get_editor_property('compression_no_alpha'),'umg_texture_brush_verified':True})
(SOURCE/'unreal_validation.json').write_text(json.dumps(report,indent=2))
print(json.dumps({'created':len(report),'destination':DEST}))
