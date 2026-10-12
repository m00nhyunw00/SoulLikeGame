"""Default-speed, default-scale fire-and-forget compatibility check in own PIE."""
import unreal as u,json,traceback
from pathlib import Path
W=Path(u.Paths.project_dir()).resolve()/'Saved/AssetEditSessions/20261012_ParrySparks'
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world();assert w and 'UEDPIE_' in w.get_path_name()
p=u.GameplayStatics.get_player_pawn(w,0)
ps=u.load_asset('/Game/_Assets/Particle/Parry/P_Parry_Sparks')
original=p.get_editor_property('BlockingParticle')
try:
    p.set_editor_property('BlockingParticle',ps)
    assert p.get_editor_property('BlockingParticle')==ps
finally:p.set_editor_property('BlockingParticle',original)
u.GameplayStatics.set_global_time_dilation(w,1.0)
start=u.GameplayStatics.get_time_seconds(w);records=[];components=[];samples=[];spawned=0
def tick(dt):
    global spawned
    try:
        t=u.GameplayStatics.get_time_seconds(w)-start
        if spawned<3 and t>=spawned*.22:
            rotation=u.Rotator(yaw=spawned*90.0)
            c=u.GameplayStatics.spawn_emitter_at_location(w,ps,u.Vector(67,-6,125),rotation)
            components.append(c);records.append({'spawn_time':t,'yaw':spawned*90,'scale':1,'auto_destroy':True})
            spawned+=1
        if t>=1.2:
            remaining=[u.SystemLibrary.is_valid(c) for c in components]
            result={'slot_assignment_passed':True,'slot_restored':p.get_editor_property('BlockingParticle')==original,'time_dilation':1,'spawns':records,'after_seconds':t,'components_valid':remaining,'passed':not any(remaining)}
            (W/'normal_speed_validation.json').write_text(json.dumps(result,indent=2));u.unregister_slate_post_tick_callback(handle)
    except Exception:
        (W/'normal_speed_error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle)
handle=u.register_slate_post_tick_callback(tick)
