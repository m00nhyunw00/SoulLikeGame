"""Actual hand, elbow, knee and ankle detail views in the disposable PIE."""
import unreal,json,traceback
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();W=R/'Saved/AssetEditSessions/20261012_Knight03'
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world();assert w and 'UEDPIE_' in w.get_path_name()
p=unreal.GameplayStatics.get_player_pawn(w,0);body=p.get_component_by_class(unreal.SkeletalMeshComponent);cam=p.get_component_by_class(unreal.CameraComponent)
tag=globals().get('tag','final_joint');index=0;frame=0;records=[]
tests=globals().get('tests',[('left_fist','Sword_and_Shield/Blocking/Block_Idle',.35,'hand_l',(80,-85,35),35),('right_fist','Sword_and_Shield/Attack/ComboAttack_Light/Combo_Attack_Light_01',.30,'hand_r',(100,65,20),35),('shoulder_elbow','Sword_and_Shield/Attack/ComboAttack_Light/Combo_Attack_Light_01',.58,'lowerarm_r',(-135,90,0),40),('deep_knee','Sword_and_Shield/Roll/Roll_F_0',.38,'calf_l',(155,-95,25),40),('ankle_toe','Common/MM_Walk_InPlace',.65,'foot_l',(95,-85,20),33)])
def tick(dt):
 global index,frame
 try:
  name,path,t,bone,off,fov=tests[index]
  if frame==0:
   seq=unreal.load_asset('/Game/_Assets/Animations/'+path);assert seq
   body.set_animation(seq);body.set_play_rate(0);body.set_position(t,False)
  if frame in [5,9]:
   target=body.get_socket_location(bone);loc=target+unreal.Vector(*off)
   cam.set_world_location_and_rotation(loc,unreal.MathLibrary.find_look_at_rotation(loc,target),False,True);cam.set_field_of_view(fov)
  if frame==15:
   assert not body.is_simulating_physics(),'Invalid pose capture: active ragdoll'
   unreal.SystemLibrary.execute_console_command(w,f'HighResShot 1600x1600 filename="{W.as_posix()}/{tag}_{name}.png"')
   records.append({'detail':name,'animation':path,'time_seconds':t,'target_bone':bone,'actual_body_lod':body.get_predicted_lod_level(),'body_forced_lod_model':body.get_editor_property('forced_lod_model')})
  frame+=1
  if frame>=27:
   frame=0;index+=1
   if index==len(tests):
    unreal.unregister_slate_post_tick_callback(handle);(W/(tag+'_results.json')).write_text(json.dumps(records,indent=2))
    body.set_animation(unreal.load_asset('/Game/_Assets/Animations/Common/MM_Idle'));body.set_position(.5,False)
 except Exception:
  unreal.unregister_slate_post_tick_callback(handle);(W/(tag+'_error.txt')).write_text(traceback.format_exc())
handle=unreal.register_slate_post_tick_callback(tick)
