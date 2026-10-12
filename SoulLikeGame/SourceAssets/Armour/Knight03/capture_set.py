"""Staged actual Unreal screenshots with a fixed comparison camera and light."""
import unreal,json,traceback,math
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();W=R/'Saved/AssetEditSessions/20261012_Knight03'
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world();assert w and 'UEDPIE_' in w.get_path_name()
p=unreal.GameplayStatics.get_player_pawn(w,0);body=p.get_component_by_class(unreal.SkeletalMeshComponent);cam=p.get_component_by_class(unreal.CameraComponent)
tag=globals().get('tag','draft');shots=globals().get('shots',['front','quarter','side','back','helmet','chest','gloves','legs']);i=0;frame=0
targets={'front':((440,0,120),(0,0,108),54),'quarter':((385,-245,145),(0,0,108),54),'side':((0,-450,125),(0,0,108),54),'back':((-430,-60,135),(0,0,108),54),'helmet':((165,-95,189),(0,0,176),36),'chest':((220,-125,150),(0,0,124),34),'gloves':((165,-105,121),(0,-27,105),30),'legs':((220,-130,70),(0,0,51),40)}
targets['neck']=((160,-90,156),(0,0,146),30)
targets['opposite_quarter']=((385,245,145),(0,0,108),54)
targets['opposite_helmet']=((165,95,189),(0,0,176),36)
targets['rear_chest']=((-225,-115,151),(0,0,128),36)
targets['rear_legs']=((-245,-95,73),(0,0,54),40)
targets.update(globals().get('extra_targets',{}))
def setup(name):
    off,look,fov=targets[name];origin=body.get_world_location();loc=origin+unreal.Vector(*off);target=origin+unreal.Vector(*look)
    cam.set_world_location_and_rotation(loc,unreal.MathLibrary.find_look_at_rotation(loc,target),False,True);cam.set_field_of_view(fov)
    if not globals().get('preserve_lighting',False):
        for light in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.DirectionalLight):light.set_actor_rotation(unreal.Rotator(pitch=-35,yaw=135,roll=0),False)
def tick(dt):
    global i,frame
    try:
        if frame in [0,6]:setup(shots[i])
        if frame==12:unreal.SystemLibrary.execute_console_command(w,f'HighResShot 1600x1800 filename="{W.as_posix()}/{tag}_{shots[i]}.png"')
        frame+=1
        if frame>=23:
            frame=0;i+=1
            if i==len(shots):unreal.unregister_slate_post_tick_callback(handle);(W/(tag+'_capture_done.txt')).write_text('COMPLETE')
    except Exception:
        unreal.unregister_slate_post_tick_callback(handle);(W/(tag+'_capture_error.txt')).write_text(traceback.format_exc())
handle=unreal.register_slate_post_tick_callback(tick)
