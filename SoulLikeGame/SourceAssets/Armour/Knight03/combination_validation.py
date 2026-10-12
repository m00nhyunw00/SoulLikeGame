"""Pants worn without boots: actual fitted calf/ankle coverage, owned PIE only.

Restores the temporary boot visibility when capture completes or raises.
The player's Body remains visible throughout; feet should be bare in this test.
"""
import unreal,json,traceback
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();W=R/'Saved/AssetEditSessions/20261012_Knight03'
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world();assert w and 'UEDPIE_' in w.get_path_name()
cfg=json.loads((W/'preview_components.json').read_text());assert not cfg['reference']
boots=unreal.load_object(None,cfg['parts']['Boots']);old=boots.is_visible();boots.set_visibility(False,False)
body=unreal.load_object(None,cfg['body']);cam=unreal.load_object(None,cfg['camera'])
assert body.is_visible()
tag=globals().get('tag','white_pants_without_boots');index=0;frame=0;records=[]
tests=[('front',(.5,'Common/MM_Idle'),(260,0,105),(0,0,75),45),('back',(.5,'Common/MM_Idle'),(-260,-35,105),(0,0,75),45),('calf_ankle',(.5,'Common/MM_Idle'),(220,-130,65),(0,0,50),40),('bent_knee',(.3,'Sword_and_Shield/Attack/ComboAttack_Light/Combo_Attack_Light_01'),(280,-145,100),(0,0,66),46)]
def restore():
 boots.set_visibility(old,False)
 body.set_animation(unreal.load_asset('/Game/_Assets/Animations/Common/MM_Idle'));body.set_position(.5,False)
def tick(dt):
 global index,frame
 try:
  name,(time,animation),off,look,fov=tests[index]
  if frame==0:
   body.set_animation(unreal.load_asset('/Game/_Assets/Animations/'+animation));body.set_play_rate(0);body.set_position(time,False)
  if frame in [5,9]:
   origin=body.get_world_location();loc=origin+unreal.Vector(*off);target=origin+unreal.Vector(*look)
   cam.set_world_location_and_rotation(loc,unreal.MathLibrary.find_look_at_rotation(loc,target),False,True);cam.set_field_of_view(fov)
  if frame==40:
   assert body.is_visible() and not boots.is_visible()
   unreal.SystemLibrary.execute_console_command(w,f'HighResShot 1600x1800 filename="{W.as_posix()}/{tag}_{name}.png"')
   records.append({'view':name,'animation':animation,'time_seconds':time,'body_visible':True,'boots_visible':False})
  frame+=1
  if frame>=52:
   index+=1;frame=0
   if index==len(tests):
    unreal.unregister_slate_post_tick_callback(handle);restore();(W/(tag+'_results.json')).write_text(json.dumps(records,indent=2))
 except Exception:
  unreal.unregister_slate_post_tick_callback(handle);restore();(W/(tag+'_error.txt')).write_text(traceback.format_exc())
handle=unreal.register_slate_post_tick_callback(tick)
