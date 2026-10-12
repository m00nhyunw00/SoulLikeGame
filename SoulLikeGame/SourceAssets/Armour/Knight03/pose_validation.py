"""Representative motion, finger and bone-following checks in the owned PIE."""
import unreal,json,traceback,math
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();W=R/'Saved/AssetEditSessions/20261012_Knight03'
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world();assert w and 'UEDPIE_' in w.get_path_name()
p=unreal.GameplayStatics.get_player_pawn(w,0);body=p.get_component_by_class(unreal.SkeletalMeshComponent);cam=p.get_component_by_class(unreal.CameraComponent)
config=json.loads((W/'preview_components.json').read_text());assert not config['reference']
components={name:unreal.load_object(None,path) for name,path in config['parts'].items()}
poses=globals().get('poses',[('walk','Common/MM_Walk_InPlace',.35),('run','Sword_and_Shield/Run_Combat/Run_Combat_Forward',.25),('attack','Sword_and_Shield/Attack/ComboAttack_Light/Combo_Attack_Light_01',.3),('block','Sword_and_Shield/Blocking/Block_Idle',.35),('roll','Sword_and_Shield/Roll/Roll_F_0',.38)])
tag=globals().get('tag','pose');index=0;frame=0;records=[]
ref=json.loads((W/'body_rest.json').read_text())
checks={'Helmet':['head'],'Chest':['spine_05','upperarm_l','lowerarm_l','upperarm_r'],'Pants':['pelvis','thigh_l','thigh_r','calf_l'],'Boots':['calf_l','foot_l','ball_l','calf_r','foot_r','ball_r'],'Gloves':['lowerarm_l','hand_l','index_02_l','middle_03_l','lowerarm_r','hand_r','thumb_02_r']}
def vec(v):return [v.x,v.y,v.z]
def tr(t):return {'translation':vec(t.translation),'rotation':[t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w],'scale':vec(t.scale3d)}
def camera(back=False):
    origin=body.get_world_location();target=origin+unreal.Vector(0,0,98 if poses[index][0]!='roll' else 75)
    loc=target+unreal.Vector(-380 if back else 380,-230,35)
    cam.set_world_location_and_rotation(loc,unreal.MathLibrary.find_look_at_rotation(loc,target),False,True);cam.set_field_of_view(57)
def tick(dt):
    global index,frame
    try:
        name,path,t=poses[index]
        if frame==0:
            seq=unreal.load_asset('/Game/_Assets/Animations/'+path);assert seq
            body.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE);body.set_animation(seq);body.set_play_rate(0);body.set_position(t,False)
        if frame in [5,8]:camera(False)
        if frame==12:
            assert not body.is_simulating_physics(),'Invalid pose capture: active ragdoll'
            errors={}
            for part,ns in checks.items():
                c=components[part];assert c.get_relative_transform().translation.length()<.001
                errors[part]={n:(body.get_socket_location(n)-c.get_socket_location(n)).length() for n in ns}
                assert max(errors[part].values())<.01,(part,errors[part])
            face=next(x for x in p.get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name()=='Face')
            hair=next(x for x in p.get_components_by_class(unreal.GroomComponent) if x.get_name()=='Hair')
            assert face.is_visible() and not hair.is_visible()
            snap={'pose':name,'sequence':path,'time':t,'tracking_error_cm':errors,'face_visible':True,'hair_visible':False,'bones':{b['name']:tr(body.get_socket_transform(b['name'],unreal.RelativeTransformSpace.RTS_WORLD)) for b in ref['bones']},'body_world':tr(body.get_world_transform())}
            snap['actual_body_lod']=body.get_predicted_lod_level()
            snap['actual_armour_lods']={k:c.get_predicted_lod_level() for k,c in components.items()}
            (W/(tag+'_'+name+'_bones.json')).write_text(json.dumps(snap));records.append({k:v for k,v in snap.items() if k not in ['bones','body_world']})
            unreal.SystemLibrary.execute_console_command(w,f'HighResShot 1600x1800 filename="{W.as_posix()}/{tag}_{name}_front.png"')
        if frame==22:camera(True)
        if frame==32:unreal.SystemLibrary.execute_console_command(w,f'HighResShot 1600x1800 filename="{W.as_posix()}/{tag}_{name}_back.png"')
        frame+=1
        if frame>=43:
            index+=1;frame=0
            if index==len(poses):
                unreal.unregister_slate_post_tick_callback(handle);(W/(tag+'_results.json')).write_text(json.dumps(records,indent=2))
                body.set_animation(unreal.load_asset('/Game/_Assets/Animations/Common/MM_Idle'));body.set_position(.5,False)
    except Exception:
        unreal.unregister_slate_post_tick_callback(handle);(W/(tag+'_error.txt')).write_text(traceback.format_exc())
handle=unreal.register_slate_post_tick_callback(tick)
