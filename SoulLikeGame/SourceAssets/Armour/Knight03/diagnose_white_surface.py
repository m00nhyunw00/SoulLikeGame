"""A/B probe interpolation at identical materials, camera and DevMap light."""
import unreal,json,traceback
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();W=R/'Saved/AssetEditSessions/20261012_Knight03'
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world();assert w and 'UEDPIE_' in w.get_path_name()
p=unreal.GameplayStatics.get_player_pawn(w,0);body=p.get_component_by_class(unreal.SkeletalMeshComponent);cam=p.get_component_by_class(unreal.CameraComponent)
names=['r.Lumen.ScreenProbeGather.StochasticInterpolation','r.Lumen.ScreenProbeGather.DownsampleFactor','r.Lumen.ScreenProbeGather.TracingOctahedronResolution']
old={k:unreal.SystemLibrary.get_console_variable_int_value(k) for k in names}
cases=[('baseline',{}),('bilinear',{names[0]:0}),('angular16',{names[2]:16}),('spatial16',{names[1]:16})]
tag=globals().get('tag','white_surface33');index=0;frame=0
def restore():
    for k,v in old.items():unreal.SystemLibrary.execute_console_command(w,k+' '+str(v))
def tick(dt):
    global index,frame
    try:
        name,settings=cases[index]
        if frame==0:
            restore()
            for k,v in settings.items():unreal.SystemLibrary.execute_console_command(w,k+' '+str(v))
            origin=body.get_world_location();loc=origin+unreal.Vector(-320,-30,8);target=origin+unreal.Vector(0,0,108)
            cam.set_world_location_and_rotation(loc,unreal.MathLibrary.find_look_at_rotation(loc,target),False,True);cam.set_field_of_view(54)
        if frame==24:unreal.SystemLibrary.execute_console_command(w,f'HighResShot 900x1000 filename="{W.as_posix()}/{tag}_{name}.png"')
        frame+=1
        if frame>=34:
            frame=0;index+=1
            if index==len(cases):
                unreal.unregister_slate_post_tick_callback(handle);restore()
                (W/(tag+'_result.json')).write_text(json.dumps({'status':'COMPLETE','original_settings':old,'cases':cases,'light':'unchanged DevMap directional light','materials':'unchanged material25','restored':True},indent=2))
    except Exception:
        unreal.unregister_slate_post_tick_callback(handle);restore();(W/(tag+'_error.txt')).write_text(traceback.format_exc())
handle=unreal.register_slate_post_tick_callback(tick)
