"""Schedule bulk asset work outside Rider's TaskGraph callback."""
import unreal
import traceback
import json
from pathlib import Path

def schedule(script_name):
    root = Path(unreal.Paths.project_dir())
    script = root / 'Tools/MetaHuman' / script_name
    status = root / 'Saved/MetaHumanOutfitWork' / (script.stem + '_status.json')
    status.parent.mkdir(parents=True, exist_ok=True)
    status.write_text(json.dumps({'state': 'scheduled'}))
    handle = None
    def run_once(_delta):
        unreal.unregister_slate_post_tick_callback(handle)
        status.write_text(json.dumps({'state': 'running'}))
        try:
            namespace = {'__name__': '__main__', '__file__': str(script)}
            exec(compile(script.read_text(encoding='utf-8'), str(script), 'exec'), namespace)
            status.write_text(json.dumps({'state': 'complete'}))
        except Exception:
            error = traceback.format_exc()
            unreal.log_error(error)
            status.write_text(json.dumps({'state': 'failed', 'error': error}))
    handle = unreal.register_slate_post_tick_callback(run_once)
    return str(status)
