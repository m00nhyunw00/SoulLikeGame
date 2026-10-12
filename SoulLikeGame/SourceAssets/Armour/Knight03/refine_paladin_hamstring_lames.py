"""Three overlapping rear thigh lames, tan connecting straps and lateral buckles.

Run on revision40+ in Blender. Keeps the validated gluteal and knee boundaries.
"""
import bpy,bmesh,json,math,ast,os,hashlib,shutil
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent;R=P.parents[2];W=R/'Saved/AssetEditSessions/20261012_Knight03Polish/Guard41';W.mkdir(exist_ok=True)
source=P/'Knight03_Construction.blend';backup=W/'Before';backup.mkdir(exist_ok=True)
if not (backup/source.name).exists():shutil.copy2(source,backup/source.name)
# Always start from this task's complete, validated revision40 baseline.
bpy.ops.wm.open_mainfile(filepath=str(backup/source.name));sc=bpy.context.scene
assert sc.get('paladin_hamstring_fit_40')
D=json.loads((P/'ReferenceBasis/body_rest.json').read_text())
REFS={p:json.loads((P/'ReferenceBasis'/(n+'_rest.json')).read_text()) for p,n in [('knight','chest'),('pants','pants'),('glove','gloves'),('boot','boots')]}
PARTS={p:[o for o in bpy.data.objects if o.type=='MESH' and o.get('part')==p] for p in ['helmet','knight','pants','glove','boot']}
MATS=[bpy.data.materials[n] for n in ['Steel','Gold','DarkSteel','Leather','Mail','Edge','Cloth']]
tan=bpy.data.materials.get('TanLeather') or bpy.data.materials['Leather'].copy();tan.name='TanLeather';tan.diffuse_color=(.152926,.063010,.045186,1)
tan.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.152926,.063010,.045186,1)
MATS.append(tan)
for file in ['plate_geometry.py','build_revision.py','refine_paladin_polish.py']:
 t=ast.parse((P/file).read_text());t.body=[n for n in t.body if isinstance(n,ast.FunctionDef)];exec(compile(t,file,'exec'),globals())
def digest(o):return hashlib.sha256(repr(([[*v.co,[(o.vertex_groups[g.group].name,g.weight) for g in v.groups]] for v in o.data.vertices],[(tuple(f.vertices),f.material_index) for f in o.data.polygons])).encode()).hexdigest()
changed_terms=['Paladin40 ','broad cuisse fastening band','cuisse riveted strap anchor','cuisse strap buckle','cuisse buckle tongue']
unchanged={o.name:digest(o) for obs in PARTS.values() for o in obs if not any(t in o.name for t in changed_terms)}
straps=[]
for o in PARTS['pants']:
 if any(t in o.name for t in ['broad cuisse fastening band','cuisse riveted strap anchor']):
  o.data.materials.append(tan)
  for f in o.data.polygons:f.material_index=len(o.data.materials)-1
  straps.append(o.name)
for o in list(PARTS['pants']):
 if any(t in o.name for t in ['cuisse strap buckle','cuisse buckle tongue']):
  PARTS['pants'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
set_rig('pants');lining=next(o for o in PARTS['pants'] if 'runtime-fitted pants lining' in o.name);lt,lf=bvh(lining)
made=[]
for sign in [-1,1]:
 side='l' if sign>0 else 'r';base=next(o for o in PARTS['pants'] if o.name=='Paladin40 '+side+' fitted rectangular hamstring guard');bt,bf=bvh(base)
 # Same rear-thigh envelope, split into three vertically overlapping lames.
 for k,(lo,hi,lift) in enumerate([(78.0,83.8,.58),(72.4,78.55,.30),(66.8,72.95,.02)]):
  nu=40;nv=20;vs=[];ws=[];uv=[]
  for j in range(nv+1):
   z=lo+(hi-lo)*j/nv
   for i in range(nu+1):
    x=sign*(3.4+15*i/nu)
    # Avoid sampling the bevel wall at the exact outer boundary.
    sx=sign*min(18.375,max(3.425,abs(x)));sz=min(83.775,max(66.825,z))
    hit,n,idx,d=bt.ray_cast(Vector((sx,40,sz)),Vector((0,-1,0)),80);assert hit is not None
    p=Vector((x,hit.y+lift,z));vs.append(ueco(p));ws.append(transfer(base,hit,bt,bf));uv.append((i/nu*1.1,(z-66.8)/17*1.32))
  fs=[]
  for j in range(nv):
   for i in range(nu):
    a=j*(nu+1)+i;f=(a,a+nu+1,a+nu+2,a+1);fs.append(f if sign>0 else tuple(reversed(f)))
  ob=mesh('pants','Paladin41 '+side+' fitted rectangular hamstring guard lame '+str(k),vs,fs,0,weights=ws,thick=.22,bevel=.025,uv=uv)
  for f in ob.data.polygons:
   p=sum((ob.data.vertices[i].co for i in f.vertices),Vector())/len(f.vertices)
   if min(abs(abs(p.x)-3.4),abs(abs(p.x)-18.4))<.57 or abs(p.z-hi)<(.50 if k==0 else .12) or abs(p.z-lo)<(.50 if k==2 else .23):f.material_index=1
  layer=ob.data.uv_layers.new(name='OrnamentUV')
  for d in layer.data:d.uv=(.125,.875)
  made.append(ob.name)
 # Put the buckle in the exposed lateral gap, rather than behind the new plate.
 ids={v.index for v in lining.data.vertices if v.co.x*sign>0};tris=[f for f in lf if all(i in ids for i in f)]
 tree=BVHTree.FromPolygons([v.co for v in lining.data.vertices],tris,all_triangles=True)
 section=[v.co for v in lining.data.vertices if v.co.x*sign>0 and 72<v.co.z<77]
 cx=(min(p.x for p in section)+max(p.x for p in section))/2;cy=(min(p.y for p in section)+max(p.y for p in section))/2
 def pos(theta,z):
  d=Vector((math.sin(theta),math.cos(theta),0));c=Vector((cx,cy,z));hit,_,_,_=tree.ray_cast(c+d*35,-d,35);assert hit is not None
  return hit+d*.79
 theta=sign*1.47;dt=.19;zl=73.4;zh=76.6
 path=[]
 corners=[(theta-dt,zl),(theta-dt,zh),(theta+dt,zh),(theta+dt,zl),(theta-dt,zl)]
 for a,b in zip(corners,corners[1:]):
  for i in range(9):
   t=i/9;path.append(ueco(pos(a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t)))
 path.append(path[0]);start=len(PARTS['pants'])
 tube('pants','Paladin41 '+side+' lateral gold strap buckle',path,.17,1,'thigh_'+side,8)
 tube('pants','Paladin41 '+side+' gold buckle prong',[ueco(pos(theta-dt,75)),ueco(pos(theta+dt*.75,75))],.095,1,'thigh_'+side,8)
 for ob in PARTS['pants'][start:]:replace_weights(ob,[transfer(lining,v.co,tree,tris) for v in ob.data.vertices]);made.append(ob.name)
for o in list(PARTS['pants']):
 if o.name.startswith('Paladin40 '):PARTS['pants'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
assert all(digest(bpy.data.objects[n])==h for n,h in unchanged.items())
sc['paladin_hamstring_lames_41']=1;sc['white_knight_revision']='white_knight_paladin_41'
bpy.context.preferences.filepaths.save_version=0;tmp=P/'Knight03_Construction.next.blend';bpy.ops.wm.save_as_mainfile(filepath=str(tmp));os.replace(tmp,source)
export(['pants'])
(P/'paladin_hamstring_lames_revision.json').write_text(json.dumps({'revision':41,'changed_parts':['pants'],'new_objects':made,'tan_straps':straps,'unchanged_objects':len(unchanged),'lames_per_leg':3,'overlap_cm':.55,'total_bind_z_cm':[66.8,83.8],'dedicated_material':'MI_knight_03_TanLeather','original_leather_preserved':True},indent=2))
print('HAMSTRING LAMES 41 COMPLETE')
