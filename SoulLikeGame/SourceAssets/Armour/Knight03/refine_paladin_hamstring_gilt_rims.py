"""Fine raised gold facing on the three rear thigh lames, with muted brown straps."""
import bpy,bmesh,json,math,ast,os,hashlib,shutil
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent;R=P.parents[2];W=R/'Saved/AssetEditSessions/20261012_Knight03Polish/Strap42';W.mkdir(exist_ok=True)
source=P/'Knight03_Construction.blend';backup=W/'Before';backup.mkdir(exist_ok=True)
if not (backup/source.name).exists():shutil.copy2(source,backup/source.name)
bpy.ops.wm.open_mainfile(filepath=str(source));sc=bpy.context.scene;assert sc.get('paladin_hamstring_lames_41')
for o in list(bpy.data.objects):
 if o.name.startswith('Paladin42 '):bpy.data.objects.remove(o,do_unlink=True)
D=json.loads((P/'ReferenceBasis/body_rest.json').read_text())
REFS={p:json.loads((P/'ReferenceBasis'/(n+'_rest.json')).read_text()) for p,n in [('knight','chest'),('pants','pants'),('glove','gloves'),('boot','boots')]}
PARTS={p:[o for o in bpy.data.objects if o.type=='MESH' and o.get('part')==p] for p in ['helmet','knight','pants','glove','boot']}
MATS=[bpy.data.materials[n] for n in ['Steel','Gold','DarkSteel','Leather','Mail','Edge','Cloth','TanLeather']]
tan=MATS[-1];tan.diffuse_color=(.152926,.063010,.045186,1)
tan.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=tan.diffuse_color
for file in ['plate_geometry.py','build_revision.py','refine_paladin_polish.py']:
 t=ast.parse((P/file).read_text());t.body=[n for n in t.body if isinstance(n,ast.FunctionDef)];exec(compile(t,file,'exec'),globals())
def digest(o):return hashlib.sha256(repr(([[*v.co,[(o.vertex_groups[g.group].name,g.weight) for g in v.groups]] for v in o.data.vertices],[(tuple(f.vertices),f.material_index) for f in o.data.polygons])).encode()).hexdigest()
guards=[o for o in PARTS['pants'] if o.name.startswith('Paladin41 ') and 'hamstring guard lame' in o.name]
assert len(guards)==6
unchanged={o.name:digest(o) for obs in PARTS.values() for o in obs if o not in guards}
made=[]
for ob in guards:
 side='l' if 'Paladin41 l ' in ob.name else 'r';sign=1 if side=='l' else -1;k=int(ob.name[-1]);lo,hi=[(78.0,83.8),(72.4,78.55),(66.8,72.95)][k]
 for f in ob.data.polygons:f.material_index=0
 tree,tris=bvh(ob);vs=[];ws=[];uv=[]
 # Square-cornered rectangular ring with a gently crowned cross-section.
 # Width 3.4mm at sides / 2.8mm at ends, height 0.8mm above the host plate.
 perimeter=[(i/40,0) for i in range(40)]+[(1,i/18) for i in range(18)]+[(1-i/40,1) for i in range(40)]+[(0,1-i/18) for i in range(18)]
 n=len(perimeter);steps=6
 for row in range(steps+1):
  t=row/steps;mx=.04+.34*t;mz=.04+.28*t;rise=.014+.066*math.sin(math.pi*t)**.65
  for u,v in perimeter:
   x=sign*(3.4+mx+(15-2*mx)*u);z=lo+mz+(hi-lo-2*mz)*v
   hit,normal,idx,d=tree.ray_cast(Vector((x,40,z)),Vector((0,-1,0)),80);assert hit is not None
   if normal.y<0:normal=-normal
   p=hit+normal*rise;vs.append(ueco(p));ws.append(transfer(ob,hit,tree,tris));uv.append((u*1.1,(z-66.8)/17*1.32))
 faces=[]
 for row in range(steps):
  for i in range(n):
   a=row*n+i;b=row*n+(i+1)%n;f=(a,b,b+n,a+n);faces.append(f if sign>0 else tuple(reversed(f)))
 rim=mesh('pants','Paladin42 '+side+' fitted rectangular hamstring guard gilt rim '+str(k),vs,faces,1,weights=ws,thick=.025,bevel=0,uv=uv)
 layer=rim.data.uv_layers.new(name='OrnamentUV')
 for d in layer.data:d.uv=(.125,.875)
 made.append(rim.name)
assert all(digest(bpy.data.objects[n])==h for n,h in unchanged.items())
sc['paladin_hamstring_gilt_rims_42']=1;sc['white_knight_revision']='white_knight_paladin_42'
bpy.context.preferences.filepaths.save_version=0;tmp=P/'Knight03_Construction.next.blend';bpy.ops.wm.save_as_mainfile(filepath=str(tmp));os.replace(tmp,source)
export(['pants'])
(P/'paladin_hamstring_gilt_rims_revision.json').write_text(json.dumps({'revision':42,'new_gold_rims':made,'width_cm':{'side':.34,'end':.28},'raised_crown_cm':.08,'brown_reference_srgb':'#6D473C','unchanged_geometry_objects':len(unchanged),'host_geometry_and_weights_preserved':True},indent=2))
print('HAMSTRING GILT RIMS 42 COMPLETE')
