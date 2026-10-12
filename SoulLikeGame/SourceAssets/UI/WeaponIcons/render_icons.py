"""Render exact equipment assets to square transparent UI icons in Unreal Editor.

Run through Unreal Python. Sources and material overrides come from the equipment
Blueprints; no Blueprint, source mesh, material, or existing icon is modified.
"""
import unreal, json, math, traceback
from pathlib import Path

ROOT = Path(unreal.Paths.project_dir()).resolve()
WORK = ROOT / 'Saved/AssetEditSessions/WeaponIcons'
OUT = ROOT / 'SourceAssets/UI/WeaponIcons'
OUT.mkdir(parents=True, exist_ok=True)
DATA = json.loads((OUT / 'equipment_sources.json').read_text())
WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
SELECTED = ACTORS.get_selected_level_actors()
ORIGIN = unreal.Vector(0, 0, 100000)
CREATED = []

def spawn(cls, loc=ORIGIN):
    a = ACTORS.spawn_actor_from_class(cls, loc, transient=True)
    CREATED.append(a)
    a.set_actor_label('WeaponIcon_Temporary_'+str(len(CREATED)))
    (WORK/'temporary_actors.json').write_text(json.dumps([x.get_path_name() for x in CREATED]))
    return a

def rt(fmt, size=512):
    return unreal.RenderingLibrary.create_render_target2d(WORLD, size, size, fmt, unreal.LinearColor(0,0,0,0))

subject = spawn(unreal.StaticMeshActor)
component = subject.static_mesh_component
component.set_mobility(unreal.ComponentMobility.MOVABLE)
component.set_cast_shadow(True)
component.set_forced_lod_model(1)
capture_actor = spawn(unreal.SceneCapture2D)
capture = capture_actor.capture_component2d
capture.set_editor_property('capture_every_frame', False)
capture.set_editor_property('capture_on_movement', False)
capture.set_editor_property('always_persist_rendering_state', True)
capture.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC)
capture.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
capture.show_only_actor_components(subject)
capture.set_editor_property('show_flag_settings', [unreal.EngineShowFlagsSetting(show_flag_name=n, enabled=False) for n in ['Atmosphere','Fog','VolumetricFog','MotionBlur','Bloom','TemporalAA']])
pp = capture.get_editor_property('post_process_settings')
for n,v in {'override_auto_exposure_method':True,'auto_exposure_method':unreal.AutoExposureMethod.AEM_MANUAL,'override_auto_exposure_bias':True,'auto_exposure_bias':-9.0,'override_auto_exposure_apply_physical_camera_exposure':True,'auto_exposure_apply_physical_camera_exposure':False,'override_vignette_intensity':True,'vignette_intensity':0.0}.items():
    pp.set_editor_property(n,v)
capture.set_editor_property('post_process_settings',pp)
color_rt = rt(unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB,1024)
mask_rt = rt(unreal.TextureRenderTargetFormat.RTF_RGBA16F,1024)
final_rt = rt(unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)

# Local softboxes illuminate only the remote temporary rendering area.
lights=[]
for off,power,width in [((-110,180,150),22000,170),((120,100,10),12000,140),((0,-160,100),16000,130)]:
    a=spawn(unreal.RectLight,ORIGIN+unreal.Vector(*off))
    lc=a.rect_light_component
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_intensity(power)
    lc.set_editor_property('attenuation_radius',1000.0)
    lc.set_editor_property('source_width',width)
    lc.set_editor_property('source_height',width)
    lights.append((a,off))

# GPU compositing converts SceneCapture's inverse opacity into a regular UI alpha.
mat=unreal.new_object(unreal.Material,name='WeaponIconComposite')
mat.set_editor_property('material_domain',unreal.MaterialDomain.MD_SURFACE)
mat.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property('blend_mode',unreal.BlendMode.BLEND_ALPHA_COMPOSITE)
ml=unreal.MaterialEditingLibrary
color=ml.create_material_expression(mat,unreal.MaterialExpressionTextureSampleParameter2D)
color.set_editor_property('parameter_name','Color')
color.set_editor_property('texture',color_rt)
mask=ml.create_material_expression(mat,unreal.MaterialExpressionTextureSampleParameter2D)
mask.set_editor_property('parameter_name','Mask')
mask.set_editor_property('texture',mask_rt)
mask.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
inv=ml.create_material_expression(mat,unreal.MaterialExpressionOneMinus)
mul=ml.create_material_expression(mat,unreal.MaterialExpressionMultiply)
assert ml.connect_material_expressions(mask,'A',inv,'')
ml.connect_material_expressions(color,'RGB',mul,'A')
ml.connect_material_expressions(inv,'',mul,'B')
ml.connect_material_property(mul,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
# Canvas alpha blending multiplies destination alpha by (1 - opacity).
# Starting at alpha 1 and using inverse coverage yields conventional UI alpha.
ml.connect_material_property(mask,'A',unreal.MaterialProperty.MP_OPACITY)
ml.recompile_material(mat)
mid=unreal.MaterialLibrary.create_dynamic_material_instance(WORLD,mat)
mid.set_texture_parameter_value('Color',color_rt)
mid.set_texture_parameter_value('Mask',mask_rt)

ROWS=sorted(DATA['assets'],key=lambda a:a['bp'].split('/')[-1])
if globals().get('preview_only',False):
    ROWS=[next(a for a in ROWS if a['bp'].endswith(n)) for n in ['BP_Sword5','BP_Polearm4','BP_Shield4']]
MANIFEST=[]

def setup(row):
    global CURRENT
    mesh=unreal.load_asset(row['actual_mesh'])
    component.set_static_mesh(mesh)
    component.set_editor_property('override_materials',[])
    if row['components'][0]['mesh']==row['actual_mesh']:
        for i,p in enumerate(row['components'][0]['materials']):
            if p:component.set_material(i,unreal.load_asset(p))
    name=row['bp'].split('/')[-1][3:]
    bounds=row['bounds']; mn=bounds['min']; mx=bounds['max']
    sword='Sword' in name; shield='Shield' in name
    if sword:
        lower=mn[1]*0.5; upper=mx[1]
        center=unreal.Vector((mn[0]+mx[0])*0.5,(lower+upper)*0.5+(upper-lower)*0.065,0)
        front=unreal.Vector(0,0,1); up=unreal.Vector(0,1,0)
        width=(upper-lower)*0.707107*1.08
        if name=='Sword2':
            center.x+=7.0
            width*=1.08
    elif shield:
        lower=mn[2]; upper=mx[2]
        center=unreal.Vector((mn[0]+mx[0])*0.5,0,(lower+upper)*0.5)
        front=unreal.Vector(0,1,0); up=unreal.Vector(0,0,1)
        width=max(mx[0]-mn[0],upper-lower)*1.10
    else:
        lower={'Polearm1':48,'Polearm2':40,'Polearm3':38,'Polearm4':36,'Polearm5_Boss':30}[name]
        upper=mx[2]
        center=unreal.Vector((mn[0]+mx[0])*0.5,0,(lower+upper)*0.5)
        front=unreal.Vector(0,1,0); up=unreal.Vector(0,0,1)
        width=max((upper-lower)*0.707107*1.08,(mx[0]-mn[0])*1.25)*1.35
    target=ORIGIN+center
    rotation=unreal.MathLibrary.make_rot_from_xz(front*-1,up)
    if not shield:rotation=(rotation.quaternion()*unreal.Rotator(roll=-45).quaternion()).rotator()
    capture_actor.set_actor_location_and_rotation(target+front*600,rotation,False,True)
    capture.set_editor_property('ortho_width',width)
    # Lights follow the front plane of native mesh coordinates.
    for a,off in lights:
        delta=unreal.Vector(off[0],off[2],off[1]) if sword else unreal.Vector(*off)
        a.set_actor_location(target+delta,False,True)
        a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a.get_actor_location(),target),False)
    CURRENT={'name':'T_'+name+'_Icon','blueprint':row['bp'],'mesh':row['actual_mesh'],'size':512,'lower':lower,'upper':upper,'ortho_width':width}

def cleanup():
    for a in reversed(CREATED):
        if unreal.SystemLibrary.is_valid(a):ACTORS.destroy_actor(a)
    ACTORS.set_selected_level_actors(SELECTED)

def render(index):
    setup(ROWS[index])
    capture.set_editor_property('capture_source',unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    capture.set_editor_property('texture_target',color_rt)
    capture.capture_scene()
    capture.set_editor_property('capture_source',unreal.SceneCaptureSource.SCS_SCENE_COLOR_HDR)
    capture.set_editor_property('texture_target',mask_rt)
    capture.capture_scene()
    unreal.RenderingLibrary.clear_render_target2d(WORLD,final_rt,unreal.LinearColor(0,0,0,1))
    unreal.RenderingLibrary.draw_material_to_render_target(WORLD,final_rt,mid)
    unreal.RenderingLibrary.export_render_target(WORLD,final_rt,str(OUT),CURRENT['name']+'.png')
    MANIFEST.append(CURRENT)

def render_all():
    try:
        MANIFEST.clear()
        for i in range(len(ROWS)):
            render(i)
        (OUT/'manifest.json').write_text(json.dumps(MANIFEST,indent=2))
    finally:
        cleanup()
