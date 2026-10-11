"""Run in the Unreal Python console after baking and exporting both weapons.

Imports only Sword 6 / Shield 4 and their dedicated materials. Does not save
packages or edit any equipment blueprint. The editor must not be in PIE.
"""
import unreal,traceback
from pathlib import Path

def schedule_import():
    assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is None, 'Stop PIE before import'
    source=Path(unreal.Paths.project_dir()).resolve()/'SourceAssets/Weapons'
    log=Path(unreal.Paths.project_dir()).resolve()/'Saved/AssetEditSessions/LionPairReimport'
    log.mkdir(parents=True,exist_ok=True)
    for name in ('complete.txt','error.txt'):
        (log/name).unlink(missing_ok=True)
    holder={}
    def import_once(dt):
        # Unregister before import pumps Slate events, preventing reentrancy.
        unreal.unregister_slate_post_tick_callback(holder['handle'])
        try:
            for relative in ('Sword/import_sword6.py','Shield/import_shield4.py'):
                path=source/relative
                exec(compile(path.read_text(encoding='utf-8'),str(path),'exec'),{'__file__':str(path)})
            (log/'complete.txt').write_text('Imported both meshes; inspect and save only the dedicated packages.')
        except Exception:
            (log/'error.txt').write_text(traceback.format_exc())
            unreal.log_error(traceback.format_exc())
    holder['handle']=unreal.register_slate_post_tick_callback(import_once)

schedule_import()
