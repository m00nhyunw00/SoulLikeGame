"""Export an edited construction .blend without regenerating the artist's mesh."""
import bpy,bmesh,json,math,ast
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent;R=P.parents[2];W=R/'Saved/AssetEditSessions/20261012_Knight03'
bpy.ops.wm.open_mainfile(filepath=str(P/'Knight03_Construction.blend'));sc=bpy.context.scene
D=json.loads((P/'ReferenceBasis/body_rest.json').read_text())
REFS={part:json.loads((P/'ReferenceBasis'/(name+'_rest.json')).read_text()) for part,name in [('knight','chest'),('glove','gloves'),('pants','pants'),('boot','boots')]}
PARTS={n:[] for n in ['helmet','knight','glove','pants','boot']}
for o in bpy.data.objects:
    if o.type=='MESH' and o.get('part') in PARTS:
        PARTS[o['part']].append(o);o.hide_render=False
        if o.data.uv_layers:o.data.uv_layers[0].name='UVMap'
for image in bpy.data.images:
    f=P/'ReferenceBasis'/Path(image.filepath).name
    if f.is_file():image.filepath=str(f);image.pack()
for filename in ['plate_geometry.py','build_revision.py']:
    tree=ast.parse((P/filename).read_text());tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef)];exec(compile(tree,filename,'exec'),globals())
bpy.ops.wm.save_as_mainfile(filepath=str(P/'Knight03_Construction.blend'))
export()
(W/'export_construction_result.txt').write_text('SUCCESS')
