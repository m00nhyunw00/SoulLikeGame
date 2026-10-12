"""Show all five worn meshes at each saved LOD in the disposable PIE."""
import unreal,json,traceback
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();W=R/'Saved/AssetEditSessions/20261012_Knight03'
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world();assert w and 'UEDPIE_' in w.get_path_name()
config=json.loads((W/'preview_components.json').read_text());assert not config['reference']
parts={k:unreal.load_object(None,v) for k,v in config['parts'].items()}
p=unreal.GameplayStatics.get_player_pawn(w,0);body=p.get_component_by_class(unreal.SkeletalMeshComponent);cam=p.get_component_by_class(unreal.CameraComponent)
tag=globals().get('tag','final_lod');index=0;frame=0;records=[]
def tick(dt):
 global index,frame
 try:
  if frame==0:
   for c in parts.values():c.set_forced_lod(index+1)
   target=body.get_world_location()+unreal.Vector(0,0,111)
   loc=target+unreal.Vector(420,-255,25)
   cam.set_world_location_and_rotation(loc,unreal.MathLibrary.find_look_at_rotation(loc,target),False,True);cam.set_field_of_view(53)
  if frame==14:
   unreal.SystemLibrary.execute_console_command(w,f'HighResShot 1600x1800 filename="{W.as_posix()}/{tag}_{index}.png"')
   actual={k:c.get_predicted_lod_level() for k,c in parts.items()}
   assert all(v==index for v in actual.values()),('LOD request overridden',index,actual)
   records.append({'requested_lod':index,'actual_parts_lod':actual,'actual_body_lod':body.get_predicted_lod_level(),'camera_distance_cm':492.09})
  frame+=1
  if frame>=25:
   frame=0;index+=1
   if index==4:
    unreal.unregister_slate_post_tick_callback(handle)
    for c in parts.values():c.set_forced_lod(1)
    (W/(tag+'_results.json')).write_text(json.dumps(records,indent=2))
 except Exception:
  unreal.unregister_slate_post_tick_callback(handle);(W/(tag+'_error.txt')).write_text(traceback.format_exc())
handle=unreal.register_slate_post_tick_callback(tick)
