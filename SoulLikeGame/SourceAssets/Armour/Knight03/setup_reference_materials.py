"""Derivative instances preserve the matching reference UV texture details."""
import unreal,json
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();W=R/'Saved/AssetEditSessions/20261012_Knight03';P=R/'SourceAssets/Armour/Knight03'
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is None
data=json.loads((P/'reference_material_provenance.json').read_text());ME=unreal.MaterialEditingLibrary
ownedfile=W/'materials_owned.json';owned=json.loads(ownedfile.read_text())
for part,slots in data.items():
    name='MI_knight_03_Ref'+part.capitalize();path='/Game/_Assets/Armour/Materials/'+name
    exists=unreal.EditorAssetLibrary.does_asset_exist(path);assert not exists or path in owned
    source=slots[0]['path']
    mat=unreal.load_asset(path) if exists else unreal.EditorAssetLibrary.duplicate_asset(source,path)
    assert mat
    ME.set_material_instance_parent(mat,unreal.load_asset(slots[0]['parent']))
    if part=='chest':
        ME.set_material_instance_vector_parameter_value(mat,'B: Details 2',unreal.LinearColor(.28,.30,.32,.20))
        ME.set_material_instance_vector_parameter_value(mat,'R: Primary',unreal.LinearColor(.025,.027,.029,.95))
        ME.set_material_instance_scalar_parameter_value(mat,'B: Roughness Multiplier',.94)
    elif part=='pants':
        ME.set_material_instance_vector_parameter_value(mat,'R: Primary',unreal.LinearColor(.28,.30,.32,.20))
        ME.set_material_instance_scalar_parameter_value(mat,'R: Roughness Multiplier',1.05)
    elif part=='boots':
        ME.set_material_instance_vector_parameter_value(mat,'R: Primary',unreal.LinearColor(.28,.30,.32,.20))
        ME.set_material_instance_scalar_parameter_value(mat,'R: Roughness Multiplier',1.03)
    else:
        ME.set_material_instance_vector_parameter_value(mat,'R: Primary',unreal.LinearColor(.018,.019,.021,.82))
    ME.update_material_instance(mat)
    if path not in owned:owned.append(path)
    assert unreal.EditorAssetLibrary.save_asset(path,only_if_is_dirty=False)
ownedfile.write_text(json.dumps(owned,indent=2))
(P/'reference_material_provenance.json').write_text(json.dumps(data,indent=2))
# Keep new metal accents satin rather than cloudy and coarse.
for slot,col,rough in [('Steel',(.83,.88,.94),.025),('Gold',(1.65,1.13,.45),.045),('Edge',(1.0,1.04,1.09),-.01)]:
    path='/Game/_Assets/Armour/Materials/MI_knight_03_'+slot;mat=unreal.load_asset(path)
    ME.set_material_instance_vector_parameter_value(mat,'Tint',unreal.LinearColor(*col,1))
    ME.set_material_instance_scalar_parameter_value(mat,'RoughnessBias',rough)
    ME.set_material_instance_scalar_parameter_value(mat,'NormalStrength',.15)
    ME.update_material_instance(mat);assert unreal.EditorAssetLibrary.save_asset(path,only_if_is_dirty=False)
print('Reference-derived Knight03 materials saved')
