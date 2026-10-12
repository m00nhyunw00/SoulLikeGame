"""Replace revision39 rear guards with smooth, thigh-wrapped rectangular plates.

Preserves all accepted chest, apron, straps, hand and boot geometry/materials.
Run in Blender; safely replaces only its own rear guards on repeated runs.
"""
import bpy,bmesh,json,math,ast,os,time,hashlib,shutil,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent;R=P.parents[2]
W=R/'Saved/AssetEditSessions/20261012_Knight03Polish/Guard40';W.mkdir(exist_ok=True)
source=P/'Knight03_Construction.blend'
backup=W/'Before';backup.mkdir(exist_ok=True)
for name in ['Knight03_Construction.blend','SM_pants_03.fbx','pants_03_skin.json']:
 if not (backup/name).exists():shutil.copy2(P/name,backup/name)
bpy.ops.wm.open_mainfile(filepath=str(source));sc=bpy.context.scene
assert sc.get('paladin_hand_hamstring_39')
for ob in list(bpy.data.objects):
 if ob.type=='MESH' and ob.get('part')=='pants' and ob.name.startswith(('Paladin39 ','Paladin40 ')):
  bpy.data.objects.remove(ob,do_unlink=True)
D=json.loads((P/'ReferenceBasis/body_rest.json').read_text())
REFS={p:json.loads((P/'ReferenceBasis'/(n+'_rest.json')).read_text()) for p,n in [('knight','chest'),('pants','pants'),('glove','gloves'),('boot','boots')]}
PARTS={p:[o for o in bpy.data.objects if o.type=='MESH' and o.get('part')==p] for p in ['helmet','knight','pants','glove','boot']}
MATS=[bpy.data.materials[n] for n in ['Steel','Gold','DarkSteel','Leather','Mail','Edge','Cloth']]
for file in ['plate_geometry.py','build_revision.py','refine_paladin_polish.py']:
 tree=ast.parse((P/file).read_text());tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef)];exec(compile(tree,file,'exec'),globals())
def digest(o):
 return hashlib.sha256(repr(([[*v.co,[(o.vertex_groups[g.group].name,g.weight) for g in v.groups]] for v in o.data.vertices],[(tuple(f.vertices),f.material_index) for f in o.data.polygons])).encode()).hexdigest()
unchanged={o.name:digest(o) for obs in PARTS.values() for o in obs}
set_rig('pants');lining=next(o for o in PARTS['pants'] if 'runtime-fitted pants lining' in o.name);lt,lf=bvh(lining)
cx=10.9;half=7.5;bottom=66.8;top=83.8
def features(x,z):
 a=(x-cx)/half;b=(z-(top+bottom)/2)/((top-bottom)/2)
 return np.array([a**i*b**j for i in range(5) for j in range(4)])
# Fit a continuous forged surface instead of tracking the buttock crease or
# switching between maximum rays. The analytic surface has no horizontal seam.
samples=[];target=[]
for z in np.linspace(bottom,top,31):
 for x in np.linspace(cx-half,cx+half,31):
  hit,_,_,_=lt.ray_cast(Vector((x,35,z)),Vector((0,-1,0)),70)
  if hit is not None:samples.append(features(x,z));target.append(hit.y)
coef=np.linalg.lstsq(samples,target,rcond=None)[0]
residual=np.array(target)-np.array(samples)@coef
clearance=max(0,float(residual.max()))+.65
def depth(x,z):return float(features(x,z)@coef)+clearance
made=[]
for sign in [-1,1]:
 side='l' if sign>0 else 'r'
 tris=[f for f in lf if all(lining.data.vertices[i].co.x*sign>0 for i in f)]
 tree=BVHTree.FromPolygons([v.co for v in lining.data.vertices],tris,all_triangles=True)
 def sample(x,z):
  for step in range(21):
   sx=x+(sign*cx-x)*step*.025
   hit,_,_,_=tree.ray_cast(Vector((sx,35,z)),Vector((0,-1,0)),70)
   if hit is not None:return hit
  raise AssertionError(('lining ray missed',x,z))
 nu=48;nv=56;vs=[];ws=[];uv=[]
 for j in range(nv+1):
  z=bottom+(top-bottom)*j/nv
  for i in range(nu+1):
   x=sign*(cx-half+2*half*i/nu);y=depth(abs(x),z)
   vs.append(ueco(Vector((x,y,z))))
   ws.append(transfer(lining,sample(x,z),tree,tris));uv.append((i/nu*1.1,j/nv*1.32))
 faces=[]
 for j in range(nv):
  for i in range(nu):
   a=j*(nu+1)+i;f=(a,a+nu+1,a+nu+2,a+1)
   faces.append(f if sign>0 else tuple(reversed(f)))
 ob=mesh('pants','Paladin40 '+side+' fitted rectangular hamstring guard',vs,faces,0,weights=ws,thick=.24,bevel=.025,uv=uv)
 for f in ob.data.polygons:
  p=sum((ob.data.vertices[i].co for i in f.vertices),Vector())/len(f.vertices)
  edge=min(abs(abs(p.x)-(cx-half)),abs(abs(p.x)-(cx+half)),abs(p.z-bottom),abs(p.z-top))
  if edge<.60:f.material_index=1
 layer=ob.data.uv_layers.new(name='OrnamentUV')
 for d in layer.data:d.uv=(.125,.875)
 made.append(ob.name)
 pt,pf=bvh(ob)
 for dx in [-5.6,5.6]:
  hit,_,_,_=pt.ray_cast(Vector((sign*(cx+dx),35,75)),Vector((0,-1,0)),70)
  assert hit is not None
  start=len(PARTS['pants']);rivet('pants',ueco(hit+Vector((0,.09,0))),'thigh_'+side,1,.20)
  for r in PARTS['pants'][start:]:
   r.name='Paladin40 '+side+' hamstring strap rivet '+str(dx)
   replace_weights(r,[transfer(ob,v.co,pt,pf) for v in r.data.vertices]);made.append(r.name)
assert all(digest(bpy.data.objects[n])==h for n,h in unchanged.items())
sc['paladin_hamstring_fit_40']=1;sc['white_knight_revision']='white_knight_paladin_40'
bpy.context.preferences.filepaths.save_version=0
tmp=P/'Knight03_Construction.next.blend';bpy.ops.wm.save_as_mainfile(filepath=str(tmp))
os.replace(tmp,source)
export(['pants'])
report={'revision':40,'changed_objects':made,'unchanged_objects':len(unchanged),'projected_size_cm':[half*2,top-bottom],'bind_z_cm':[bottom,top],'surface_fit_max_residual_cm':float(residual.max()),'surface_clearance_y_cm':clearance,'gold_border_cm':.60,'wall_cm':.24,'vertical_relief_removed':True,'corner_radius_cm':0,'edge_bevel_cm':.025,'straps_hands_boots_apron_preserved':True,'surface':'continuous bicubic posterior thigh fit, no maximum-ray crease'}
(P/'paladin_hamstring_fit_revision.json').write_text(json.dumps(report,indent=2))
print('HAMSTRING FIT 40 COMPLETE',json.dumps(report))
