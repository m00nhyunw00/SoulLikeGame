"""Restore scratch ownership after checkout; refuse changed same-name assets."""
import unreal,json,hashlib
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();P=R/'SourceAssets/Armour/Knight03';W=R/'Saved/AssetEditSessions/20261012_Knight03'
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is None
manifest=json.loads((P/'asset_manifest.json').read_text())
for item in manifest['assets']:
    f=R/item['file']
    if f.exists():assert hashlib.sha256(f.read_bytes()).hexdigest()==item['sha256'],'Preserve modified asset: '+str(f)
W.mkdir(parents=True,exist_ok=True)
for part,paths in manifest['pairs'].items():(W/(part+'_owned.json')).write_text(json.dumps(paths))
(W/'materials_owned.json').write_text(json.dumps(manifest['materials'],indent=2))
(W/'glove_lod_owned.json').write_text(json.dumps(manifest.get('lod_settings',[])))
for f in (P/'ReferenceBasis').glob('*_rest.json'):(W/f.name).write_bytes(f.read_bytes())
baseline=W/'baseline.json'
if not baseline.exists():
    owned={str((R/i['file']).resolve()).lower() for i in manifest['assets']}
    roots=[R/'Content/_Assets/Armour',R/'Content/_Assets/Characters/MetaHumans',R/'Content/_Game']
    hashes={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for root in roots for f in root.rglob('*.uasset') if str(f.resolve()).lower() not in owned}
    hashes.update({str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in (R/'Content/_Game').rglob('*.umap')})
    baseline.write_text(json.dumps({'hashes':hashes,'dirty_content':[x.get_path_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()],'dirty_maps':[x.get_path_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]},indent=2))
print('Knight03 scratch ownership restored; existing files matched the saved manifest.')
