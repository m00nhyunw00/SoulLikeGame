"""Disposable PIE staging only. Stop PIE to restore every map/character change."""
import unreal as u,json
from pathlib import Path
W=Path(u.Paths.project_dir()).resolve()/'Saved/AssetEditSessions/20261012_ParrySparks'
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world();assert w and 'UEDPIE_' in w.get_path_name()
night=globals().get('night',False)
p=u.GameplayStatics.get_player_pawn(w,0);p.set_editor_property('can_be_damaged',False)
p.get_component_by_class(u.CharacterMovementComponent).disable_movement()
for ai in u.GameplayStatics.get_all_actors_of_class(w,u.AIController):
    brain=ai.get_editor_property('brain_component')
    if brain:brain.stop_logic('Temporary spark validation')
for a in u.GameplayStatics.get_all_actors_of_class(w,u.Actor):
    if 'Pickup' in a.get_class().get_name():a.set_actor_hidden_in_game(True)
    if 'Boss' in a.get_name():a.set_actor_tick_enabled(False)
    for c in a.get_components_by_class(u.StaticMeshComponent):
        if c.static_mesh and c.static_mesh.get_name()=='SM_Shield_3':
            c.set_simulate_physics(False);c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
            a.set_actor_tick_enabled(False);a.set_actor_hidden_in_game(False)
            c.set_world_location_and_rotation(u.Vector(60,0,110),u.Rotator(pitch=0,yaw=-128,roll=0),False,True)
cam=p.get_component_by_class(u.CameraComponent)
cam.detach_from_component(u.DetachmentRule.KEEP_WORLD,u.DetachmentRule.KEEP_WORLD,u.DetachmentRule.KEEP_WORLD)
cam.set_absolute(True,True,True);cam.set_editor_property('use_pawn_control_rotation',False)
cam.set_world_location_and_rotation(u.Vector(260,-160,155),u.MathLibrary.find_look_at_rotation(u.Vector(260,-160,155),u.Vector(65,0,125)),False,True)
cam.set_field_of_view(50)
records={}
for a in u.GameplayStatics.get_all_actors_of_class(w,u.DirectionalLight):
    c=a.get_component_by_class(u.DirectionalLightComponent)
    if night:
        c.set_intensity(.012);c.set_light_color(u.LinearColor(.40,.52,1.0,1.0));a.set_actor_rotation(u.Rotator(pitch=-35,yaw=-15,roll=0),False)
    records['sun_intensity']=c.intensity
for a in u.GameplayStatics.get_all_actors_of_class(w,u.SkyLight):
    c=a.get_component_by_class(u.SkyLightComponent)
    if night:c.set_intensity(.018)
    records['sky_intensity']=c.intensity
for a in u.GameplayStatics.get_all_actors_of_class(w,u.PostProcessVolume):
    s=a.get_editor_property('settings')
    if night:
        for name,val in {'override_auto_exposure_min_brightness':True,'override_auto_exposure_max_brightness':True,'auto_exposure_min_brightness':-2.0,'auto_exposure_max_brightness':2.0,'override_auto_exposure_bias':True,'auto_exposure_bias':0.0}.items():s.set_editor_property(name,val)
        a.set_editor_property('settings',s)
    records['exposure']={n:str(s.get_editor_property(n)) for n in ['auto_exposure_min_brightness','auto_exposure_max_brightness','auto_exposure_bias','auto_exposure_method']}
(W/('night_environment.json' if night else 'day_environment.json')).write_text(json.dumps(records,indent=2))
print('PIE preview',records)
