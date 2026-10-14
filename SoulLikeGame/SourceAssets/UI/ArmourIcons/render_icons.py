"""Render the actual armour meshes/materials to uncropped square UI textures.

Load as a retained module in Unreal Editor, then call start(). Rendering uses
transient actors/resources only. Source equipment, geometry and materials are read-only.
"""
import unreal
import json
import math
import traceback
from pathlib import Path

ROOT = Path(unreal.Paths.project_dir()).resolve()
WORK = ROOT / 'Saved/AssetEditSessions/ArmourIcons_20261014'
OUT = ROOT / 'SourceAssets/UI/ArmourIcons'
ROWS = json.loads((OUT / 'equipment_sources.json').read_text())
WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
SELECTED = ACTORS.get_selected_level_actors()
ORIGIN = unreal.Vector(0, 0, 100000)
CREATED = []
MANIFEST = []
HANDLE = None

def spawn(cls, location=ORIGIN):
    actor = ACTORS.spawn_actor_from_class(cls, location, transient=True)
    actor.set_actor_label('ArmourIcon_Temporary_' + str(len(CREATED)))
    CREATED.append(actor)
    (WORK / 'temporary_actors.json').write_text(json.dumps([a.get_path_name() for a in CREATED]))
    return actor

def render_target(fmt, size):
    return unreal.RenderingLibrary.create_render_target2d(WORLD, size, size, fmt, unreal.LinearColor(0, 0, 0, 0))

subject = spawn(unreal.DynamicMeshActor)
component = subject.get_dynamic_mesh_component()
component.set_mobility(unreal.ComponentMobility.MOVABLE)
component.set_cast_shadow(True)
capture_actor = spawn(unreal.SceneCapture2D)
capture = capture_actor.capture_component2d
for prop, value in {'capture_every_frame': False, 'capture_on_movement': False, 'always_persist_rendering_state': True, 'projection_type': unreal.CameraProjectionMode.ORTHOGRAPHIC, 'primitive_render_mode': unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST}.items():
    capture.set_editor_property(prop, value)
capture.show_only_actor_components(subject)
capture.set_editor_property('show_flag_settings', [unreal.EngineShowFlagsSetting(show_flag_name=n, enabled=False) for n in ['Atmosphere', 'Fog', 'VolumetricFog', 'MotionBlur', 'Bloom', 'TemporalAA']])
pp = capture.get_editor_property('post_process_settings')
for prop, value in {'override_auto_exposure_method': True, 'auto_exposure_method': unreal.AutoExposureMethod.AEM_MANUAL, 'override_auto_exposure_bias': True, 'auto_exposure_bias': -9.0, 'override_auto_exposure_apply_physical_camera_exposure': True, 'auto_exposure_apply_physical_camera_exposure': False, 'override_vignette_intensity': True, 'vignette_intensity': 0.0}.items():
    pp.set_editor_property(prop, value)
capture.set_editor_property('post_process_settings', pp)
color_rt = render_target(unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB, 1024)
mask_rt = render_target(unreal.TextureRenderTargetFormat.RTF_RGBA16F, 1024)
final_rt = render_target(unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB, 512)

lights = []
for offset, power, size in [((-110, 180, 150), 22000, 170), ((120, 100, 10), 12000, 140), ((0, -160, 100), 16000, 130)]:
    actor = spawn(unreal.RectLight)
    light = actor.rect_light_component
    light.set_mobility(unreal.ComponentMobility.MOVABLE)
    light.set_intensity(power)
    light.set_editor_property('attenuation_radius', 1000.0)
    light.set_editor_property('source_width', size)
    light.set_editor_property('source_height', size)
    lights.append((actor, offset))

# Same GPU opacity conversion used by the existing weapon/shield icon renderer.
material = unreal.new_object(unreal.Material, name='ArmourIconComposite')
material.set_editor_property('material_domain', unreal.MaterialDomain.MD_SURFACE)
material.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
material.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ALPHA_COMPOSITE)
ml = unreal.MaterialEditingLibrary
color = ml.create_material_expression(material, unreal.MaterialExpressionTextureSampleParameter2D)
color.set_editor_property('parameter_name', 'Color')
color.set_editor_property('texture', color_rt)
mask = ml.create_material_expression(material, unreal.MaterialExpressionTextureSampleParameter2D)
mask.set_editor_property('parameter_name', 'Mask')
mask.set_editor_property('texture', mask_rt)
mask.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
inverse = ml.create_material_expression(material, unreal.MaterialExpressionOneMinus)
multiply = ml.create_material_expression(material, unreal.MaterialExpressionMultiply)
ml.connect_material_expressions(mask, 'A', inverse, '')
ml.connect_material_expressions(color, 'RGB', multiply, 'A')
ml.connect_material_expressions(inverse, '', multiply, 'B')
ml.connect_material_property(multiply, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
ml.connect_material_property(mask, 'A', unreal.MaterialProperty.MP_OPACITY)
ml.recompile_material(material)
mid = unreal.MaterialLibrary.create_dynamic_material_instance(WORLD, material)
mid.set_texture_parameter_value('Color', color_rt)
mid.set_texture_parameter_value('Mask', mask_rt)

def setup(row):
    global CURRENT, CURRENT_MESH
    source = unreal.load_asset(row['mesh'])
    mesh = unreal.DynamicMesh()
    _, outcome = unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(source, mesh, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD(lod_type=unreal.GeometryScriptLODType.RENDER_DATA, lod_index=0))
    assert outcome == unreal.GeometryScriptOutcomePins.SUCCESS, row['mesh']
    _, vector_list, gaps = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(mesh, False)
    assert not gaps
    vertices = list(unreal.GeometryScript_List.convert_vector_list_to_array(vector_list))
    arrangement = 'original reference pose'
    if 'Gloves' in row['name']:
        # Move each complete glove rigidly towards the center, preserving its shape.
        # The ref-pose hands are far apart because the source includes both arms.
        positive = [v.x for v in vertices if v.x > 0]
        negative = [v.x for v in vertices if v.x < 0]
        positive_move = min(positive) - 2.0
        negative_move = max(negative) + 2.0
        vertices = [unreal.Vector(v.x - (positive_move if v.x > 0 else negative_move), v.y, v.z) for v in vertices]
        unreal.GeometryScript_MeshEdits.set_all_mesh_vertex_positions(mesh, unreal.GeometryScript_List.convert_array_to_vector_list(vertices))
        arrangement = 'complete glove pair, rigid translation only, 4 cm inner gap'
    CURRENT_MESH = mesh
    component.set_dynamic_mesh(mesh)
    component.set_editor_property('override_materials', [])
    for index, path in enumerate(row['materials']):
        if path:
            component.set_material(index, unreal.load_asset(path))

    front = unreal.Vector(0.16, 1.0, 0.08)
    if 'Helmet' in row['name']:
        front = unreal.Vector(0.40, 1.0, 0.10)
    elif 'Boots' in row['name']:
        front = unreal.Vector(0.45, 1.0, 0.38)
    elif 'Gloves' in row['name']:
        front = unreal.Vector(0.08, 1.0, 0.08)
    front = front / math.sqrt(front.x**2 + front.y**2 + front.z**2)
    rotation = unreal.MathLibrary.make_rot_from_xz(front * -1, unreal.Vector(0, 0, 1))
    quaternion = rotation.quaternion()
    projected = [quaternion.unrotate_vector(v) for v in vertices]
    minimum = [min(getattr(v, axis) for v in projected) for axis in ('x', 'y', 'z')]
    maximum = [max(getattr(v, axis) for v in projected) for axis in ('x', 'y', 'z')]
    center = quaternion.rotate_vector(unreal.Vector(*[(a + b) * 0.5 for a, b in zip(minimum, maximum)]))
    width = max(maximum[1] - minimum[1], maximum[2] - minimum[2]) / 0.90
    target = ORIGIN + center
    capture_actor.set_actor_location_and_rotation(target + front * 600, rotation, False, True)
    capture.set_editor_property('ortho_width', width)
    right = quaternion.rotate_vector(unreal.Vector(0, 1, 0))
    up = quaternion.rotate_vector(unreal.Vector(0, 0, 1))
    for actor, offset in lights:
        actor.set_actor_location(target + right * offset[0] + front * offset[1] + up * offset[2], False, True)
        actor.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(actor.get_actor_location(), target), False)
    CURRENT = {'name': row['name'], 'blueprint': row['bp'], 'mesh': row['mesh'], 'size': 512, 'ortho_width': width, 'framing': 'complete projected mesh, 90 percent fit, centered', 'arrangement': arrangement}

def capture_current():
    capture.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    capture.set_editor_property('texture_target', color_rt)
    capture.capture_scene()
    capture.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_SCENE_COLOR_HDR)
    capture.set_editor_property('texture_target', mask_rt)
    capture.capture_scene()
    unreal.RenderingLibrary.clear_render_target2d(WORLD, final_rt, unreal.LinearColor(0, 0, 0, 1))
    unreal.RenderingLibrary.draw_material_to_render_target(WORLD, final_rt, mid)
    unreal.RenderingLibrary.export_render_target(WORLD, final_rt, str(OUT), CURRENT['name'] + '.png')
    MANIFEST.append(CURRENT)
    (OUT / 'manifest.json').write_text(json.dumps(MANIFEST, indent=2))

def cleanup():
    global HANDLE
    if HANDLE is not None:
        unreal.unregister_slate_post_tick_callback(HANDLE)
        HANDLE = None
    for actor in reversed(CREATED):
        if unreal.SystemLibrary.is_valid(actor):
            ACTORS.destroy_actor(actor)
    ACTORS.set_selected_level_actors(SELECTED)

def start(names=None):
    global HANDLE, INDEX, FRAME, ACTIVE_ROWS
    ACTIVE_ROWS = [r for r in ROWS if names is None or r['name'] in names]
    INDEX, FRAME = 0, 0
    MANIFEST.clear()
    def tick(delta):
        global INDEX, FRAME
        try:
            if FRAME == 0:
                setup(ACTIVE_ROWS[INDEX])
            FRAME += 1
            if FRAME < 20:
                return
            capture_current()
            INDEX += 1
            FRAME = 0
            if INDEX == len(ACTIVE_ROWS):
                cleanup()
                (WORK / 'render_complete.json').write_text(json.dumps({'rendered': len(MANIFEST)}))
        except Exception:
            (WORK / 'render_error.txt').write_text(traceback.format_exc())
            cleanup()
    HANDLE = unreal.register_slate_post_tick_callback(tick)
