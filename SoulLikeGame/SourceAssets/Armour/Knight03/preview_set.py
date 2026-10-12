"""Equip only disposable PIE components; source BPs and levels stay unchanged."""
import unreal,json
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();W=R/'Saved/AssetEditSessions/20261012_Knight03'
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world();assert w and 'UEDPIE_' in w.get_path_name()
p=unreal.GameplayStatics.get_player_pawn(w,0);p.set_editor_property('can_be_damaged',False)
for ai in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.AIController):
    brain=ai.get_editor_property('brain_component')
    if brain:brain.stop_logic('Knight03 temporary validation')
for actor in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Actor):
    if 'Pickup' in actor.get_class().get_name():actor.set_actor_hidden_in_game(True)
p.set_actor_location_and_rotation(unreal.Vector(0,0,100),unreal.Rotator(),False,True)
body=p.get_component_by_class(unreal.SkeletalMeshComponent);body.set_forced_lod(1)
if body.is_simulating_physics():
    body.set_simulate_physics(False)
    body.attach_to_component(p.get_root_component(),'',unreal.AttachmentRule.KEEP_RELATIVE,unreal.AttachmentRule.KEEP_RELATIVE,unreal.AttachmentRule.KEEP_RELATIVE,False)
    original=unreal.get_default_object(p.get_class()).get_component_by_class(unreal.SkeletalMeshComponent)
    body.set_relative_transform(original.get_relative_transform(),False,True)
assert not body.is_simulating_physics(),'Preview must animate, not remain in combat ragdoll'
seq=unreal.load_asset('/Game/_Assets/Animations/Common/MM_Idle');assert seq
body.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE);body.set_animation(seq);body.set_play_rate(0);body.set_position(.5,False)
for c in p.get_components_by_class(unreal.SkeletalMeshComponent):
    if c.get_name()=='Face':c.set_visibility(True,False)
for c in p.get_components_by_class(unreal.GroomComponent):
    if c.get_name()=='Hair':c.set_visibility(False,False)
reference=globals().get('reference',False)
assets={'Chest':'SKM_knight_01' if reference else 'SKM_knight_03','Pants':'SKM_pants_05' if reference else 'SKM_pants_03','Boots':'SKM_boot_04' if reference else 'SKM_boot_03','Gloves':'SKM_glove_01' if reference else 'SKM_glove_03','Helmet':'SKM_helmet_01' if reference else 'SKM_helmet_03'}
components={}
for actor in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Actor):
    if actor.get_owner()!=p:continue
    for part in ['Chest','Pants','Boots']:
        if part in actor.get_class().get_name():components[part]=actor.get_component_by_class(unreal.SkeletalMeshComponent)
boss=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Character) if a!=p)
for actor in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Actor):
    if actor.get_owner()==boss:actor.set_actor_hidden_in_game(True)
boss.set_actor_tick_enabled(False);boss.set_actor_enable_collision(False)
for c in boss.get_components_by_class(unreal.PrimitiveComponent):c.set_visibility(False,False);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
for part,name in [('Helmet','SKM_Barbute_Boss'),('Gloves','SKM_Gauntlets_Boss')]:components[part]=next(c for c in boss.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()==name)
assert len(components)==5
for part,c in components.items():
    c.set_leader_pose_component(None,True);asset=unreal.load_asset('/Game/_Assets/Armour/Meshes/'+assets[part]);assert asset
    c.set_skeletal_mesh_asset(asset);c.set_editor_property('override_materials',[])
    c.attach_to_component(body,'',unreal.AttachmentRule.SNAP_TO_TARGET,unreal.AttachmentRule.SNAP_TO_TARGET,unreal.AttachmentRule.SNAP_TO_TARGET,False)
    c.set_relative_transform(unreal.Transform(),False,True);c.set_leader_pose_component(body,True);c.set_visibility(True,False);c.set_hidden_in_game(False,False);c.set_forced_lod(1)
cam=p.get_component_by_class(unreal.CameraComponent);cam.set_editor_property('use_pawn_control_rotation',False)
cam.detach_from_component(unreal.DetachmentRule.KEEP_WORLD,unreal.DetachmentRule.KEEP_WORLD,unreal.DetachmentRule.KEEP_WORLD);cam.set_absolute(True,True,True)
unreal.GameplayStatics.get_player_controller(w,0).get_hud().set_editor_property('show_hud',False)
(W/'preview_components.json').write_text(json.dumps({'body':body.get_path_name(),'camera':cam.get_path_name(),'parts':{n:c.get_path_name() for n,c in components.items()},'reference':reference},indent=2))
print('PREVIEW_SET',reference,assets)
