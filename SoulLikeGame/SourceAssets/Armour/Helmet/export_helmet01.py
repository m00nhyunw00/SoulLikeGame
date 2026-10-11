"""Export the saved, weighted helmet for editing in a DCC application."""
import unreal
from pathlib import Path
assert not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
folder=Path(unreal.Paths.project_dir()).resolve()/'SourceAssets/Armour/Helmet'
task=unreal.AssetExportTask();task.object=unreal.load_asset('/Game/_Assets/Armour/Meshes/SKM_helmet_01');task.filename=str(folder/'SKM_helmet_01.fbx');task.automated=True;task.prompt=False;task.replace_identical=True;task.exporter=unreal.SkeletalMeshExporterFBX()
options=unreal.FbxExportOption();options.ascii=False;options.level_of_detail=False;options.collision=False;options.export_morph_targets=False;options.export_source_mesh=True
task.options=options
assert unreal.Exporter.run_asset_export_task(task)
assert Path(task.filename).stat().st_size>100000
print('SKELETAL_FBX_EXPORTED',task.filename)
