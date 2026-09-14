"""Transient editor actor checks; does not modify BP_Player or save the level."""
import unreal
import json
from pathlib import Path

actor=None
body=None
components={}
samples=[]
handle=None
elapsed=0.0
stage=0
saved_camera=None

def start(in_pie=False):
    global actor,body,components,handle,elapsed,stage,samples
    editor=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if in_pie:
        world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        candidates=[a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Actor) if a.get_actor_label()=='Nasim_Outfit_Validation_Transient']
        assert len(candidates)==1,'Expected one validation actor in PIE.'
        actor=candidates[0]
    else:
        actor_class=unreal.EditorAssetLibrary.load_blueprint_class('/Game/MetaHumans/Nasim_High/BP_Nasim_High')
        actor=editor.spawn_actor_from_class(actor_class,unreal.Vector(0,0,200),transient=True)
    actor.set_actor_label('Nasim_Outfit_Validation_Transient')
    components={c.get_name():c for c in actor.get_components_by_class(unreal.SkeletalMeshComponent)}
    body=components['Body']
    for role in ['Torso','Legs','Feet']:
        assert components[role].leader_pose_component==body, role+' does not follow Body'
        assert components[role].get_relative_transform().scale3d==unreal.Vector(1,1,1),role
    body.play_animation(unreal.load_asset('/Game/_Assets/Animations/Sword_and_Shield_MH/Run_Combat_Forward_MH'),False)
    body.stop()
    body.set_position(0.1,False)
    if not in_pie: body.set_update_animation_in_editor(True)
    body.set_editor_property('visibility_based_anim_tick_option',unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    elapsed=0.0
    stage=0
    samples=[]
    handle=unreal.register_slate_post_tick_callback(tick)
    print('Transient Nasim animation verification started.')

def tick(delta):
    global elapsed,stage,handle
    elapsed+=delta
    if elapsed<0.25: return
    elapsed=0.0
    result={}
    for role,bone in [('Torso','spine_03'),('Legs','calf_l'),('Feet','foot_l')]:
        expected=body.get_bone_transform(bone).translation
        actual=components[role].get_bone_transform(bone).translation
        distance=(actual-expected).length()
        result[role]={'bone':bone,'distance_cm':distance,'position':[actual.x,actual.y,actual.z]}
    samples.append(result)
    stage+=1
    if stage==1:
        body.set_position(0.4,False)
        return
    unreal.unregister_slate_post_tick_callback(handle)
    handle=None
    root=Path(unreal.Paths.project_dir())
    (root/'Saved/MetaHumanOutfitWork/animation_report.json').write_text(json.dumps(samples,indent=2))
    for sample in samples:
        for role,result in sample.items():
            assert result['distance_cm']<0.01,(role,result)
    moved=max(abs(samples[0]['Legs']['position'][i]-sample['Legs']['position'][i]) for sample in samples[1:] for i in range(3))
    assert moved>0.1, 'Animation did not advance; a stationary pose is not a valid motion test.'
    print('PASS: Torso, Legs and Feet follow Body in two distinct run poses.')
    body.stop()
    body.set_position(0.20,False)

def cleanup():
    global actor,handle
    if handle:
        unreal.unregister_slate_post_tick_callback(handle)
        handle=None
    if actor:
        actor.destroy_actor()
        actor=None
