import bpy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=str(ROOT/'SourceAssets/Characters/MedievalPeasant/Nasim/SK_Nasim_Peasant_Torso.fbx'))
for o in bpy.data.objects:
    print(o.name, o.type, 'scale', tuple(o.scale), 'matrix', o.matrix_world)
    if o.type=='MESH':
        p=[o.matrix_world@v.co for v in o.data.vertices]
        print('bounds', [min(v[i] for v in p) for i in range(3)], [max(v[i] for v in p) for i in range(3)])
    if o.type=='ARMATURE':
        print('pelvis', o.data.bones.get('pelvis').head_local, 'bone count',len(o.data.bones))
