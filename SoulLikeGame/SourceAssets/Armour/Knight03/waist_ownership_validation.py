"""Show waist coverage and equipment ownership on the actual player."""
import unreal,json,traceback
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();W=R/'Saved/AssetEditSessions/20261012_Knight03'
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world();assert w and 'UEDPIE_' in w.get_path_name()
p=unreal.GameplayStatics.get_player_pawn(w,0);body=p.get_component_by_class(unreal.SkeletalMeshComponent);cam=p.get_component_by_class(unreal.CameraComponent)
config=json.loads((W/'preview_components.json').read_text());components={n:unreal.find_object(None,path) for n,path in config['parts'].items()}
visibility={n:c.is_visible() for n,c in components.items()}
tag=globals().get('tag','white34_waist');index=0;frame=0;records=[]
shots=[('under_front',[],(75,-18,55),(0,0,109),44),
       ('under_back',[],(-75,-18,55),(0,0,109),44),
       ('pants_only_front',['Chest','Boots'],(210,-95,95),(0,0,59),43),
       ('pants_only_back',['Chest','Boots'],(-210,-95,95),(0,0,59),43),
       ('pants_waist',['Chest','Boots'],(130,-55,98),(0,0,96),35),
       ('chest_only_back',['Pants'],(-210,-50,110),(0,0,113),43)]
def restore():
    for n,c in components.items():c.set_visibility(visibility[n],False)
def tick(dt):
    global index,frame
    try:
        name,hide,offset,target,fov=shots[index]
        if frame==0:
            restore()
            for n in hide:components[n].set_visibility(False,False)
            body.set_animation(unreal.load_asset('/Game/_Assets/Animations/Common/MM_Idle'));body.set_position(.5,False);body.set_play_rate(0)
        if frame in [5,9]:
            origin=body.get_world_location();loc=origin+unreal.Vector(*offset);aim=origin+unreal.Vector(*target)
            cam.set_world_location_and_rotation(loc,unreal.MathLibrary.find_look_at_rotation(loc,aim),False,True);cam.set_field_of_view(fov)
        if frame==18:
            assert not body.is_simulating_physics()
            unreal.SystemLibrary.execute_console_command(w,f'HighResShot 1400x1500 filename="{W.as_posix()}/{tag}_{name}.png"')
            records.append({'view':name,'hidden_equipment':hide,'body_visible':body.is_visible(),'actual_body_lod':body.get_predicted_lod_level(),'actual_pants_lod':components['Pants'].get_predicted_lod_level()})
        frame+=1
        if frame>=28:
            frame=0;index+=1
            if index==len(shots):
                unreal.unregister_slate_post_tick_callback(handle);restore();(W/(tag+'_results.json')).write_text(json.dumps(records,indent=2))
    except Exception:
        unreal.unregister_slate_post_tick_callback(handle);restore();(W/(tag+'_error.txt')).write_text(traceback.format_exc())
handle=unreal.register_slate_post_tick_callback(tick)
