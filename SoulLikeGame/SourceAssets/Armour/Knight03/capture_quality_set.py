"""Actual Unreal comparison capture; temporary high-detail indirect-light sampling.

Default GI sampling produces a coarse blotchy reflection on every silver plate.
This changes only the disposable review session and restores the previous CVars.
It does not alter source materials, project settings, or the saved level.
"""
from pathlib import Path
import unreal
P=Path(unreal.Paths.project_dir()).resolve()/'SourceAssets/Armour/Knight03'
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world();assert w and 'UEDPIE_' in w.get_path_name()
changes={'r.Lumen.ScreenProbeGather.DownsampleFactor':8,'r.Lumen.ScreenProbeGather.TracingOctahedronResolution':16}
old={k:unreal.SystemLibrary.get_console_variable_int_value(k) for k in changes}
for k,v in changes.items():unreal.SystemLibrary.execute_console_command(w,k+' '+str(v))
env={'__name__':'white_quality_capture','tag':globals().get('tag','white_quality13'),'shots':globals().get('shots',['chest','back','rear_chest','rear_legs']),'old_cvars':old}
src=(P/'capture_set.py').read_text().replace('if frame==12:','if frame==65:').replace('if frame>=23:','if frame>=80:')
src=src.replace("(W/(tag+'_capture_done.txt')).write_text('COMPLETE')", "(W/(tag+'_capture_done.txt')).write_text('COMPLETE');[unreal.SystemLibrary.execute_console_command(w,k+' '+str(v)) for k,v in old_cvars.items()];(W/(tag+'_render_settings.json')).write_text(json.dumps({'temporary':{'r.Lumen.ScreenProbeGather.DownsampleFactor':8,'r.Lumen.ScreenProbeGather.TracingOctahedronResolution':16},'restored':old_cvars},indent=2))")
src=src.replace("(W/(tag+'_capture_error.txt')).write_text(traceback.format_exc())", "(W/(tag+'_capture_error.txt')).write_text(traceback.format_exc());[unreal.SystemLibrary.execute_console_command(w,k+' '+str(v)) for k,v in old_cvars.items()]")
exec(compile(src,'white_quality_capture','exec'),env,env)
