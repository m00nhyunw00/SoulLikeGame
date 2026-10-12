"""Check saved deliverables, protected originals and restored editor world."""
import unreal,json,hashlib
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();P=R/'SourceAssets/Armour/Knight03';W=R/'Saved/AssetEditSessions/20261012_Knight03'
ed=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert ed.get_game_world() is None,'End this task PIE before final cleanup check'
baseline=json.loads((W/globals().get('baseline_file','baseline.json')).read_text());manifest=json.loads((P/'asset_manifest.json').read_text())
changed=[path for path,sha in baseline['hashes'].items() if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=sha]
assert not changed,changed
preexisting=[]
for item in manifest['assets']:
    assert unreal.EditorAssetLibrary.does_asset_exist(item['asset'])
    file=R/item['file'];actual=hashlib.sha256(file.read_bytes()).hexdigest()
    if actual!=item['sha256']:
        assert item['asset'] in globals().get('preserve_preexisting_assets',[])
        assert baseline['hashes'].get(str(file))==actual,'Preexisting local asset changed during this task'
        preexisting.append(item['asset'])
content=[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
maps=[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
concurrent=set(globals().get('preserve_unrelated_dirty_packages',[]))
assert not concurrent.intersection(item['asset'] for item in manifest['assets']),'Never exempt owned deliverables from the save check'
assert set(content)-set(baseline['dirty_content'])<=concurrent and set(maps)-set(baseline['dirty_maps'])<=concurrent,(content,maps)
assert set(baseline['dirty_content'])<=set(content) and set(baseline['dirty_maps'])<=set(maps),'Preexisting dirty state was cleared'
world=ed.get_editor_world().get_path_name()
assert world==baseline.get('map',world)
report={'saved_asset_count':len(manifest['assets']),'protected_original_files_unchanged':len(baseline['hashes']),'dirty_content':content,'dirty_maps':maps,'editor_world':world,'pie_active':False,'original_blueprints_and_skeletons_unchanged':True}
report['preexisting_local_asset_edits_preserved']=preexisting
report['concurrent_unrelated_dirty_packages_preserved']=sorted(concurrent.intersection(content+maps))
(P/'saved_state_verification.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
