"""Muted brown straps sampled from the user's #6D473C reference."""
import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()/'SourceAssets/Armour/Knight03'
path='/Game/_Assets/Armour/Materials/MI_knight_03_TanLeather'
mi=u.load_asset(path)
if not mi:mi=u.EditorAssetLibrary.duplicate_asset('/Game/_Assets/Armour/Materials/MI_knight_03_Leather',path)
assert mi
me=u.MaterialEditingLibrary
me.set_material_instance_vector_parameter_value(mi,'Tint',u.LinearColor(2.115985,.8718473,.62522551,1))
for key,value in [('RoughnessBias',-.06),('NormalStrength',.55),('DetailTiling',1.25)]:me.set_material_instance_scalar_parameter_value(mi,key,value)
me.update_material_instance(mi);assert u.EditorAssetLibrary.save_loaded_asset(mi,False)
(P/'paladin_tan_strap_material.json').write_text(json.dumps({'asset':path,'Tint':[2.115985,.8718473,.62522551,1],'reference_srgb':'#6D473C','base_map_median_srgb':[76,76,76],'RoughnessBias':-.06,'NormalStrength':.55,'DetailTiling':1.25,'base_material_unchanged':True},indent=2))
