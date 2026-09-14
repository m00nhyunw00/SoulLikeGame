import bpy
from pathlib import Path
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'Saved/MetaHumanOutfitWork'
bpy.ops.wm.open_mainfile(filepath=str(WORK / 'inspection.blend'))
for obj in bpy.data.objects:
    if obj.get('source_group') == 'body' and obj.type == 'MESH':
        obj.hide_render = True
for mat in bpy.data.materials:
    mat.diffuse_color = (0.42, 0.31, 0.19, 1) if mat.name != 'Pants' else (0.23, 0.26, 0.3, 1)
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'
scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_shadows=True
scene.display.shading.show_cavity=True
scene.display.shading.cavity_type='BOTH'
scene.display.shading.background_type='WORLD'
scene.world.color=(0.06,0.06,0.06)
bpy.ops.object.camera_add(location=(2.6,-7,2.6))
camera=bpy.context.object
camera.rotation_euler=(Vector((0,0,1.15))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO'
camera.data.ortho_scale=2.8
scene.camera=camera
scene.render.resolution_x=850
scene.render.resolution_y=1100
scene.render.resolution_percentage=100
scene.render.filepath=str(WORK/'source_preview.png')
bpy.ops.render.render(write_still=True)
