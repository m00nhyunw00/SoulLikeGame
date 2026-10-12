import unreal as u, json, traceback
from pathlib import Path
W=Path(u.Paths.project_dir()).resolve()/'Saved/AssetEditSessions/20261012_ParrySparks'
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world();assert w and 'UEDPIE_' in w.get_path_name()
tag=globals().get('tag','draft_day')
source=globals().get('source','/Game/_Assets/Particle/Parry/P_Parry_Sparks')
location=globals().get('location',u.Vector(65,0,125))
ps=u.load_asset(source)
u.GameplayStatics.set_global_time_dilation(w,globals().get('dilation',0.04))
pc=u.GameplayStatics.spawn_emitter_at_location(w,ps,location,auto_destroy=False)
start=u.GameplayStatics.get_time_seconds(w)
targets=globals().get('targets',[.045,.105,.21,.34,.60])
end_time=globals().get('end_time',0.75)
index=0;frames=0;records=[]
def tick(dt):
    global index,frames
    try:
        frames+=1
        age=u.GameplayStatics.get_time_seconds(w)-start
        if index<len(targets) and age>=targets[index]:
            output=W/(tag+'_'+str(index)+'.png')
            records.append({'target':targets[index],'actual_age':age,'active':pc.is_active(),'count':pc.get_num_active_particles(),'file':str(output)})
            u.SystemLibrary.execute_console_command(w,f'HighResShot 1280x900 filename="{output.as_posix()}"')
            index+=1
        if age>end_time:
            records.append({'actual_age':age,'active':pc.is_active(),'count':pc.get_num_active_particles()})
            pc.destroy_component(pc)
            u.GameplayStatics.set_global_time_dilation(w,1.0)
            (W/(tag+'_report.json')).write_text(json.dumps(records,indent=2))
            u.unregister_slate_post_tick_callback(handle)
    except Exception:
        (W/(tag+'_error.txt')).write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.GameplayStatics.set_global_time_dilation(w,1.0)
handle=u.register_slate_post_tick_callback(tick)
