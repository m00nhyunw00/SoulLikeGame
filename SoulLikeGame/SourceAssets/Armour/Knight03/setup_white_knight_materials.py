"""Shared worn white-silver palette for all five Knight03 equipment parts."""
from pathlib import Path
import unreal,json
P=Path(unreal.Paths.project_dir()).resolve()/'SourceAssets/Armour/Knight03'
exec(compile((P/'setup_materials.py').read_text(),str(P/'setup_materials.py'),'exec'),globals())
palette={'Steel':((.97,.99,1.015),0,.40,1.0),'Gold':((1.02,.86,.57),.025,.38,1.0),'DarkSteel':((.25,.28,.33),.105,.40,1.0),'Leather':((.54,.58,.64),-.025,.35,1.25),'Mail':((1.65,1.70,1.75),-.04,.8,1.0),'Edge':((1.07,1.08,1.10),-.045,.35,1.0),'Cloth':((.93,.97,1.0),0,.8,1.0)}
for slot,(color,rough,normal,tiling) in palette.items():
    path='/Game/_Assets/Armour/Materials/MI_knight_03_'+slot;mat=unreal.load_asset(path)
    ME.set_material_instance_vector_parameter_value(mat,'Tint',unreal.LinearColor(*color,1))
    for name,value in [('RoughnessBias',rough),('NormalStrength',normal),('DetailTiling',tiling),('EdgeBrightness',1.095),('EdgeWear',.60),('EdgePolish',.065)]:ME.set_material_instance_scalar_parameter_value(mat,name,value)
    if slot in ['Steel','Gold','DarkSteel','Edge']:
        for name,value in [('RecessPatina',.60),('RecessRoughness',.15),('OrnamentStrength',1.12)]:ME.set_material_instance_scalar_parameter_value(mat,name,value)
    ME.update_material_instance(mat);assert unreal.EditorAssetLibrary.save_asset(path,only_if_is_dirty=False)
(P/'white_knight_material_palette.json').write_text(json.dumps(palette,indent=2))
print('SAVED shared worn white-silver material family')
