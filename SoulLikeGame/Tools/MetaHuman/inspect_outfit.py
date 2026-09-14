"""Inspect the source outfit and exported Nasim body in Blender (background mode)."""
import bpy
import json
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'Saved/MetaHumanOutfitWork'
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
report = {}
for label, path in [('outfit', ROOT / 'SourceAssets/Characters/MedievalPeasant/source/All.fbx'), ('body', WORK / 'NasimBody.fbx')]:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path), use_anim=False)
    group = []
    for obj in set(bpy.data.objects) - before:
        info = {'name': obj.name, 'type': obj.type, 'location': list(obj.location), 'scale': list(obj.scale), 'rotation': list(obj.rotation_euler)}
        if obj.type == 'MESH':
            points = [obj.matrix_world @ v.co for v in obj.data.vertices]
            info.update(vertices=len(points), polygons=len(obj.data.polygons), materials=[m.name if m else None for m in obj.data.materials], groups=len(obj.vertex_groups), bounds=[[min(p[i] for p in points) for i in range(3)], [max(p[i] for p in points) for i in range(3)]])
        if obj.type == 'ARMATURE':
            info['bones'] = {b.name: list(obj.matrix_world @ b.head_local) for b in obj.data.bones if b.name in ['root', 'pelvis', 'spine_01', 'spine_03', 'spine_05', 'neck_01', 'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'thigh_l', 'calf_l', 'foot_l', 'ball_l']}
        obj['source_group'] = label
        group.append(info)
    report[label] = group
(WORK / 'inspection.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(WORK / 'inspection.blend'))
print(json.dumps(report))
