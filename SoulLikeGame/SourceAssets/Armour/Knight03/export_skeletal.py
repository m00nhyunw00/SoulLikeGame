"""Exchange files with each mesh's saved reference skeleton and LOD0 skin."""
import unreal,json
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();P=R/'SourceAssets/Armour/Knight03'
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is None
report=json.loads((P/'skeletal_export_report.json').read_text()) if globals().get('parts') and (P/'skeletal_export_report.json').exists() else {}
for part in globals().get('parts',['helmet','knight','pants','glove','boot']):
    asset=unreal.load_asset('/Game/_Assets/Armour/Meshes/SKM_'+part+'_03');assert asset
    task=unreal.AssetExportTask();task.object=asset;task.filename=str(P/('SKM_'+part+'_03.fbx'));task.automated=True;task.prompt=False;task.replace_identical=True;task.exporter=unreal.SkeletalMeshExporterFBX()
    options=unreal.FbxExportOption();options.ascii=False;options.level_of_detail=False;options.collision=False;options.export_morph_targets=False;options.export_source_mesh=True
    task.options=options;assert unreal.Exporter.run_asset_export_task(task)
    report[part]={'file':Path(task.filename).name,'bytes':Path(task.filename).stat().st_size,'skeleton':asset.skeleton.get_path_name()}
(P/'skeletal_export_report.json').write_text(json.dumps(report,indent=2));print(report)
