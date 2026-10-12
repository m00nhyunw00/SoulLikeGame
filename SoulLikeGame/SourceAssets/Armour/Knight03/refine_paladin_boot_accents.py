"""Gild only the toe and its adjacent instep lame on the accepted Knight03."""
import bpy,bmesh,ast,json,math,os,time,hashlib,shutil
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent;R=P.parents[2];W=R/'Saved/AssetEditSessions/20261012_Knight03Polish/HandHamstring39'
bpy.ops.wm.open_mainfile(filepath=str(P/'Knight03_Construction.blend'));sc=bpy.context.scene
assert sc.get('paladin_hand_hamstring_39') and not sc.get('paladin_boot_accents_39')
for name in ['SM_boot_03.fbx','boot_03_skin.json']:
 if not (W/'Before'/name).exists():shutil.copy2(P/name,W/'Before'/name)
D=json.loads((P/'ReferenceBasis/body_rest.json').read_text())
REFS={p:json.loads((P/'ReferenceBasis'/(n+'_rest.json')).read_text()) for p,n in [('knight','chest'),('pants','pants'),('glove','gloves'),('boot','boots')]}
PARTS={p:[o for o in bpy.data.objects if o.type=='MESH' and o.get('part')==p] for p in ['helmet','knight','pants','glove','boot']}
for file in ['plate_geometry.py','build_revision.py']:
 tree=ast.parse((P/file).read_text());tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef)];exec(compile(tree,file,'exec'),globals())
changed=[]
for o in PARTS['boot']:
 if 'closed sabaton toe cap' in o.name or 'articulated instep lame 3' in o.name:
  for f in o.data.polygons:f.material_index=1
  changed.append(o.name)
 elif 'closed pointed sabaton' in o.name:
  # Authored V follows heel-to-toe. The foremost lame starts at V=.595;
  # its preceding silver overlap hides the material seam beneath the plate.
  for f in o.data.polygons:
   v=sum(o.data.uv_layers[0].data[i].uv.y for i in f.loop_indices)/len(f.loop_indices)
   if v>=.595*1.8:f.material_index=1
  changed.append(o.name)
assert len(changed)==6
sc['paladin_boot_accents_39']=1;sc['white_knight_revision']='white_knight_paladin_39'
bpy.context.preferences.filepaths.save_version=0
tmp=P/'Knight03_Construction.next.blend';bpy.ops.wm.save_as_mainfile(filepath=str(tmp))
for i in range(5):
 try:os.replace(tmp,P/'Knight03_Construction.blend');break
 except PermissionError:
  if i==4:raise
  time.sleep(.4*(i+1))
export(['boot'])
report=json.loads((P/'paladin_hand_hamstring_revision.json').read_text());report['gold_boot_accents']={'parts':changed,'coverage':'Toe plus the immediately adjacent foremost instep lame, both feet','remaining_instep_greave_and_sole_preserved':True,'geometry_and_skin_unchanged':True}
(P/'paladin_hand_hamstring_revision.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('BOOT TOE AND ADJACENT LAME GILDED')
