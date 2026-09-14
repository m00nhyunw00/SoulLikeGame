"""Fit and skin Red_Ilya's peasant outfit to the project's exported Nasim body."""
import bpy
import json
from pathlib import Path
from mathutils import Vector
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'Saved/MetaHumanOutfitWork'
DEST = ROOT / 'SourceAssets/Characters/MedievalPeasant/Nasim'
DEST.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(WORK / 'inspection.blend'))
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.get('source_group') == 'body')
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
# UE's FBX wraps the armature in an Empty scaled to 0.01. Bake that wrapper
# into the rest skeleton and body before parenting newly fitted clothing.
body_world = body.matrix_world.copy()
rig_world = rig.matrix_world.copy()
body.parent = None
body.data.transform(body_world)
body.matrix_world = Matrix.Identity(4)
rig.parent = None
rig.data.transform(rig_world)
rig.matrix_world = Matrix.Identity(4)
bpy.context.view_layer.update()
outfit = [o for o in bpy.data.objects if o.type == 'MESH' and o.get('source_group') == 'outfit']
bpy.ops.object.select_all(action='DESELECT')
for obj in outfit:
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)
    for vertex in obj.data.vertices:
        p = vertex.co
        if obj.name == 'Boots':
            side = 1 if p.x > 0 else -1
            p.x = (p.x - side * 0.255) * 0.76 + side * 0.140
            p.y = p.y * 0.85 - 0.005
            p.z = p.z * 0.78 - 0.012
        else:
            p *= 0.70
            p.z -= 0.080
            if obj.name == 'Pants':
                # Bring the cropped trouser cuffs inside the boot shafts.
                p.z -= max(0.0, min(1.0, (0.62 - p.z) / 0.24)) * 0.15
    obj.data.update()

# Push fabric out of Nasim's skin in the bind pose. Preserve free-hanging folds.
body_points = [body.matrix_world @ v.co for v in body.data.vertices]
body_faces = [list(p.vertices) for p in body.data.polygons]
surface = BVHTree.FromPolygons(body_points, body_faces)
fit_report = {}
for obj in outfit:
    adjusted = 0
    clearance = 0.023 if obj.name == 'Shoulders' else 0.008
    for vertex in obj.data.vertices:
        nearest, normal, index, distance = surface.find_nearest(vertex.co)
        signed = (vertex.co - nearest).dot(normal)
        if distance < 0.10 and signed < clearance:
            vertex.co += normal * (clearance - signed)
            adjusted += 1
    obj.data.update()
    fit_report[obj.name] = adjusted
(WORK/'fit_report.json').write_text(json.dumps(fit_report, indent=2))

# Keep the tunic and shoulder mantle together as the Torso component.
bpy.ops.object.select_all(action='DESELECT')
for name in ['Tunic', 'Shoulders']:
    bpy.data.objects[name].select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects['Tunic']
bpy.ops.object.join()
roles = {'Tunic': 'Torso', 'Pants': 'Legs', 'Boots': 'Feet'}
for old, role in roles.items():
    obj = bpy.data.objects[old]
    obj.name = 'SK_Nasim_Peasant_' + role
    obj.data.name = obj.name
    obj['clothing_role'] = role

# Nearest-surface interpolation preserves the body's existing MetaHuman weights.
for obj in [o for o in bpy.data.objects if o.get('clothing_role')]:
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    transfer = obj.modifiers.new('Nasim skin weights', 'DATA_TRANSFER')
    transfer.object = body
    transfer.use_vert_data = True
    transfer.data_types_verts = {'VGROUP_WEIGHTS'}
    transfer.vert_mapping = 'POLYINTERP_NEAREST'
    transfer.layers_vgroup_select_src = 'ALL'
    transfer.layers_vgroup_select_dst = 'NAME'
    bpy.ops.object.datalayout_transfer(modifier=transfer.name)
    bpy.ops.object.modifier_apply(modifier=transfer.name)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=8)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    arm = obj.modifiers.new('Nasim Skeleton', 'ARMATURE')
    arm.object = rig
    obj.parent = rig
    missing = sum(not v.groups for v in obj.data.vertices)
    assert missing == 0, (obj.name, missing)

# Export real centimeter coordinates, including bind-pose bone translations.
# Scaling only the FBX root would be lost when the clothing follows Body's pose.
rig.data.transform(Matrix.Scale(100, 4))
bpy.context.view_layer.update()
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 0.01
for obj in [o for o in bpy.data.objects if o.get('clothing_role')]:
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = obj
    obj.data.transform(Matrix.Scale(100, 4))
    bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=str(DEST/(obj.name+'.fbx')), use_selection=True,
        object_types={'ARMATURE','MESH'}, use_mesh_modifiers=True, add_leaf_bones=False,
        bake_anim=False, axis_forward='-Z', axis_up='Y', use_armature_deform_only=False,
        mesh_smooth_type='FACE', apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL')
    obj.data.transform(Matrix.Scale(0.01, 4))
rig.data.transform(Matrix.Scale(0.01, 4))
scene.unit_settings.scale_length = 1.0

# A neutral surface preview makes intersections visible before importing assets.
bodymat = bpy.data.materials.new('PreviewBody')
bodymat.diffuse_color = (0.48, 0.17, 0.12, 1)
body.data.materials.clear()
body.data.materials.append(bodymat)
for obj in [o for o in bpy.data.objects if o.get('clothing_role')]:
    for mat in obj.data.materials:
        mat.diffuse_color = (0.18, 0.27, 0.36, 1) if obj['clothing_role']=='Legs' else (0.39, 0.34, 0.23, 1)
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'
scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_shadows=True
scene.display.shading.show_cavity=True
scene.display.shading.cavity_type='BOTH'
scene.display.shading.background_type='WORLD'
scene.world.color=(0.055,0.055,0.055)
scene.render.resolution_x=850
scene.render.resolution_y=1100
scene.render.resolution_percentage=100
bpy.ops.object.camera_add(location=(1.7,-5,1.8))
camera=bpy.context.object
camera.rotation_euler=(Vector((0,0,0.80))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO'
camera.data.ortho_scale=1.9
scene.camera=camera
scene.render.filepath=str(WORK/'fitted_preview.png')
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(WORK/'fitted.blend'))
