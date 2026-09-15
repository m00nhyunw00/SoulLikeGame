"""Sample the actual BP_Player in PIE; stop PIE to discard all test overrides.

Call configure(), allow frames to render, then sample(). No assets are saved.
"""
import json
from pathlib import Path
import unreal

def player():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    assert world, 'Start PIE first.'
    pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
    assert pawn and pawn.get_class().get_name().startswith('BP_Player'), 'Expected BP_Player.'
    return world, pawn

def configure(lod=-1, distance=400.0, pose=None, clothes=True, yaw_offset=150.0, height=0.0):
    world, pawn = player()
    controller = unreal.GameplayStatics.get_player_controller(world, 0)
    controller.set_ignore_move_input(True)
    controller.set_ignore_look_input(True)
    controller.set_control_rotation(unreal.Rotator(pitch=-5, yaw=pawn.get_actor_rotation().yaw + yaw_offset, roll=0))
    arm = pawn.get_component_by_class(unreal.SpringArmComponent)
    arm.set_editor_property('do_collision_test', False)
    arm.set_editor_property('target_arm_length', distance)
    arm.set_editor_property('target_offset', unreal.Vector(0, 0, height))
    pawn.get_component_by_class(unreal.LODSyncComponent).set_editor_property('forced_lod', lod)
    components = {c.get_name(): c for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent)}
    for role in ['Torso', 'Legs', 'Feet']:
        components[role].set_visibility(clothes)
    body = components['CharacterMesh0']
    if pose is None:
        body.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT)
    else:
        body.play_animation(unreal.load_asset('/Game/_Assets/Animations/Sword_and_Shield_MH/Run_Combat_Forward_MH'), False)
        body.stop()
        body.set_position(pose, False)

def sample(name):
    _, pawn = player()
    components = {c.get_name(): c for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent)}
    body = components['CharacterMesh0']
    result = {'name': name, 'meshes': {}, 'grooms': {}, 'bone_error_cm': {}}
    for role, component in components.items():
        mesh_path = component.skeletal_mesh_asset.get_path_name()
        assert mesh_path.startswith('/Game/'), (role, mesh_path)
        result['meshes'][role] = {'asset': mesh_path, 'lod': component.get_predicted_lod_level()}
    for role, bone in [('Torso', 'spine_03'), ('Legs', 'calf_l'), ('Feet', 'foot_l')]:
        component = components[role]
        assert component.leader_pose_component == body, role
        error = (component.get_bone_transform(bone).translation - body.get_bone_transform(bone).translation).length()
        assert error < 0.01, (role, error)
        result['bone_error_cm'][role] = error
    for component in pawn.get_components_by_class(unreal.GroomComponent):
        if component.get_name() == 'Fuzz':
            continue
        groom = component.get_editor_property('groom_asset')
        binding = component.get_editor_property('binding_asset')
        assert groom and binding, component.get_name()
        result['grooms'][component.get_name()] = {'asset': groom.get_path_name(), 'binding': binding.get_path_name()}
    destination = Path(unreal.Paths.project_dir()) / 'Saved/MetaHumanRepair/player_validation.json'
    destination.parent.mkdir(parents=True, exist_ok=True)
    report = json.loads(destination.read_text()) if destination.exists() else {}
    report[name] = result
    destination.write_text(json.dumps(report, indent=2))
    print(name, {role: data['lod'] for role, data in result['meshes'].items()}, result['bone_error_cm'])
    return result
