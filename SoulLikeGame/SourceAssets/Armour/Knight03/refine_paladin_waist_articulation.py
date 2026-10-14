"""Revision44: pelvis fauld / torso cuirass lap joint and rolled arm openings.

Blender --background --python this_file -- <revision43.blend> <output_directory>
Only chest is exported. Other four parts are verified byte-for-byte geometrically.
"""
import bpy,bmesh,ast,json,math,sys,hashlib,shutil,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
SOURCE=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:];assert len(args) in [2,3]
OUT=Path(args[1]);OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=args[0]);sc=bpy.context.scene
assert sc.get('paladin_reference_fit_43') and not sc.get('paladin_waist_44')
P=SOURCE
D=json.loads((P/'ReferenceBasis/body_rest.json').read_text())
REFS={p:json.loads((P/'ReferenceBasis'/(n+'_rest.json')).read_text()) for p,n in [('knight','chest'),('pants','pants'),('glove','gloves'),('boot','boots')]}
PARTS={p:[o for o in bpy.data.objects if o.type=='MESH' and o.get('part')==p] for p in ['helmet','knight','pants','glove','boot']}
MATS=[bpy.data.materials[n] for n in ['Steel','Gold','DarkSteel','Leather','Mail','Edge','Cloth','TanLeather']]
for f in ['plate_geometry.py','build_revision.py','refine_paladin_polish.py']:
 t=ast.parse((P/f).read_text());t.body=[n for n in t.body if isinstance(n,ast.FunctionDef)];exec(compile(t,f,'exec'),globals())
def digest(o):
 return hashlib.sha256(repr(([[*v.co,[(o.vertex_groups[g.group].name,g.weight) for g in v.groups]] for v in o.data.vertices],[(tuple(f.vertices),f.material_index) for f in o.data.polygons])).encode()).hexdigest()
protected={o.name:digest(o) for p in ['helmet','pants','glove','boot'] for o in PARTS[p]}
report={'revision':44,'changed_parts':['knight'],'protected_objects':len(protected),'new':[],'changed':[],'removed':[]}
def remove(o):
 report['removed'].append(o.name);PARTS['knight'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
def neutral(o):
 layer=o.data.uv_layers.get('OrnamentUV') or o.data.uv_layers.new(name='OrnamentUV')
 for item in layer.data:item.uv=(.125,.875)
def ss(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)
# Consistent torso-only skin avoids nearest-reference arm and thigh influences
# pulling the rigid shell away from its adjacent panel during attacks/running.
def torso(p):
 z=p.z
 a=ss((z-113.5)/10.5);b=ss((z-123)/10)
 joint=ss((z-112.)/14.)
 return {n:w for n,w in {'pelvis':1-joint,'spine_02':joint*.72*(1-a),'spine_03':joint*(.28*(1-a)+a*(1-b)*.45),'spine_04':joint*a*((1-b)*.55+b)}.items() if w>1e-7}
def setskin(o,fn):
 replace_weights(o,[fn(v.co) for v in o.data.vertices])
 if 'rigid_bone' in o:del o['rigid_bone']
def pelvis(p):return {'pelvis':1.}
old=next(o for o in PARTS['knight'] if o.name=='Paladin43 continuous anatomical back and flank cuirass')
oldverts=[v.co.copy() for v in old.data.vertices[:145*93]]
assert len(old.data.vertices)==2*145*93
def top(th):
 return smooth_profile(abs(th),[0,.50,.80,1.03,1.25,1.50,1.75,2.12],[152.5,151.8,149.0,136.0,129.0,127.0,129.0,139.0])
def rawpoint(th,z):
 fi=max(0,min(144,(th+2.12)/4.24*144));i=min(143,int(fi));u=fi-i
 def col(k):
  h=oldverts[92*145+k].z;fj=max(0,min(92,(z-99.9)/(h-99.9)*92));j=min(91,int(fj))
  return oldverts[j*145+k].lerp(oldverts[(j+1)*145+k],fj-j)
 return col(i).lerp(col(i+1),u)
def radial(p):return Vector((p.x,p.y,0)).normalized()
def shell(th,z,lower=False):
 p=rawpoint(th,z)
 if lower:p+=radial(p)*(.46+.32*ss((z-107)/5))
 else:p-=radial(p)*(1.6*(1-ss((z-104.6)/9.4)))
 return p
def panel(name,z0,z1,lower=False):
 nu,nv=144,(26 if lower else 84);vs=[];ws=[];uv=[]
 for j in range(nv+1):
  for i in range(nu+1):
   th=-2.12+4.24*i/nu;high=top(th) if z1 is None else z1;z=z0+(high-z0)*j/nv
   p=shell(th,z,lower);vs.append(ueco(p));ws.append(pelvis(p) if lower else torso(p));uv.append((i/nu*2.2,(z-99.9)/52.6*2))
 fs=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
 o=mesh('knight',name,vs,fs,0,weights=ws,thick=.28,bevel=0,uv=uv);neutral(o);setskin(o,pelvis if lower else torso)
 report['new'].append(o.name);return o
upper=panel('Paladin44 upper articulated back and flank cuirass',104.6,None)
lower=panel('Paladin44 pelvis mounted posterior fauld',99.9,112.0,True)
remove(old)
# The original breast geometry, shoulder plates and metal finish are preserved.
# Its skin and the adjoining back now use the exact same torso field.
terms=['breastplate','breast swept shoulder','front neckline','plackart','silver chase edge','dorsal','back neckline','recessed side fastening']
for o in list(PARTS['knight']):
 if not any(t in o.name.lower() for t in terms):continue
 if 'dorsal bottom' in o.name:
  for v in o.data.vertices:v.co+=radial(v.co)*.46
  setskin(o,pelvis)
 else:setskin(o,torso)
 report['changed'].append(o.name)
# Divide decorative strips across the mechanical joint as well; no long strip
# may bridge separately moving plates. Both cut ends hide under the belt.
for o in list(PARTS['knight']):
 if 'lower continued axillary' not in o.name:continue
 for low in [False,True]:
  ob=o.copy();ob.data=o.data.copy();sc.collection.objects.link(ob);PARTS['knight'].append(ob);ob.name='Paladin44 '+('lower' if low else 'upper')+' divided gilt sweep '+o.name[-2:]
  bm=bmesh.new();bm.from_mesh(ob.data)
  cut=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,110.0 if low else 111.0),plane_no=(0,0,1),clear_outer=low,clear_inner=not low)
  edges=[e for e in cut['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
  if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
  bm.to_mesh(ob.data);bm.free()
  if low:
   for v in ob.data.vertices:v.co+=radial(v.co)*(.46+.32*ss((v.co.z-107)/5))
  else:
   for v in ob.data.vertices:v.co-=radial(v.co)*(1.6*(1-ss((v.co.z-104.6)/9.4)))
  setskin(ob,pelvis if low else torso);finish(ob,0,0);report['new'].append(ob.name)
 remove(o)
# Rear belt continues the existing 3 cm front leather belt at the same height.
# Slightly overlapping side ends avoid hairline cracks while retaining buckles.
def beltpoint(th,z):return shell(th,z,True)+radial(rawpoint(th,z))*.22
vs=[];uv=[];nu,nv=144,6
for j in range(nv+1):
 for i in range(nu+1):
  th=-1.38+2.76*i/nu;z=108.3+3*j/nv;p=beltpoint(th,z);vs.append(ueco(p));uv.append((i/nu*2,z/25))
fs=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
belt=mesh('knight','Paladin44 continuous rear waist leather belt',vs,fs,3,'pelvis',thick=.15,bevel=.035,uv=uv);neutral(belt);report['new'].append(belt.name)
for z in [108.6,111.0]:
 path=[ueco(beltpoint(-1.39+2.78*i/144,z)+radial(beltpoint(-1.39+2.78*i/144,z))*.025) for i in range(145)]
 o=tube('knight','Paladin44 rear belt matching stitched welt',path,.034,6,'pelvis',6);neutral(o)
# Small rolled upper fauld lip makes the joint intentional without a broad band.
path=[ueco(shell(-2.12+4.24*i/160,111.93,True)) for i in range(161)]
o=tube('knight','Paladin44 seated posterior fauld gold roll',path,.10,1,'pelvis',10);neutral(o)
# The arm openings retain clearance and gain a rounded, attached gold return.
# A broad seated facing and a small rolled outer edge replace the raw wall.
for sign in [-1,1]:
 nu,nv=104,3;vs=[];ws=[];uv=[]
 for i in range(nu+1):
  th=sign*(.82+1.30*i/nu);z=top(th)
  for j in range(nv+1):
   p=shell(th,z-.40*j/nv)+radial(rawpoint(th,z))*.045;vs.append(ueco(p));ws.append(torso(p));uv.append((i/nu, j/nv*.03))
 fs=[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
 o=mesh('knight','Paladin44 smooth armhole seated gold facing '+str(sign),vs,fs,1,weights=ws,thick=.055,bevel=0,uv=uv);neutral(o);setskin(o,torso)
 path=[ueco(shell(sign*(.81+1.31*i/128),top(sign*(.81+1.31*i/128))-.035)) for i in range(129)]
 o=tube('knight','Paladin44 rounded armhole gold return '+str(sign),path,.115,1,'spine_04',10);neutral(o);setskin(o,torso)
 report['new'] += [x.name for x in PARTS['knight'][-2:]]
# Keep upper cloth attachment on the pelvis, as on the front waist armour.
lining_count=0
for o in PARTS['knight']:
 if not any(n in o.name.lower() for n in ['mail','undershirt','lining']):continue
 rows=[];changed=False
 for v in o.data.vertices:
  p=v.co.copy();row={o.vertex_groups[g.group].name:g.weight for g in v.groups}
  alpha=ss((p.z-109)/3)*ss((135-p.z)/3)*ss((20-abs(p.x))/2)*ss((p.y-1)/2)
  if alpha>1e-6:
   th=math.atan2(p.x,p.y)
   if abs(th)<2.12 and p.z<top(th)-1:
    h=shell(th,p.z);radius=Vector((p.x,p.y,0)).length;limit=Vector((h.x,h.y,0)).length-.85
    if radius>limit:v.co-=radial(p)*(radius-limit)*alpha
    desired=torso(p);row={n:row.get(n,0)*(1-alpha)+desired.get(n,0)*alpha for n in set(row)|set(desired)}
    # Covered cloth moves with the same torso panel. Opposite-side corrective
    # contributions are folded into the spine in this covered region only.
    opposite='_r' if p.x>5 else ('_l' if p.x<-5 else None)
    for n in list(row):
     if opposite and n.endswith(opposite):row['spine_04']=row.get('spine_04',0)+row.pop(n)
    total=sum(row.values());row={n:w/total for n,w in row.items() if w>1e-7};changed=True;lining_count+=1
  rows.append(row)
 if changed:replace_weights(o,rows);finish(o,0,0);report['changed'].append(o.name)
report['covered_rear_lining']={'adjusted_vertices':lining_count,'minimum_radial_seat_cm':.85,'shared_torso_skin':True,'shoulder_opening_kept_flexible':True,'body_mesh_unchanged':True}
for o in PARTS['knight']:
 if 'rear skirt' not in o.name:continue
 for v in o.data.vertices:
  if v.co.z>=105:
   for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
   group=o.vertex_groups.get('pelvis') or o.vertex_groups.new(name='pelvis');group.add([v.index],1.,'REPLACE')
assert all(digest(bpy.data.objects[n])==h for n,h in protected.items())
for o in PARTS['knight']:
 assert all(abs(sum(g.weight for g in v.groups)-1)<.002 and all(g.weight>=0 for g in v.groups) for v in o.data.vertices),o.name
report.update({'joint':{'upper_bottom_cm':104.6,'pelvis_fauld_top_cm':112.,'bind_overlap_cm':7.4,'belt_height_cm':[108.3,111.3],'hidden_sliding_tab_inset_cm':1.6,'lower_skin':'pelvis 1.0','upper_skin':'shared torso-only spine_02/03/04; concealed overlap eases to pelvis below belt'},'protected_parts_unchanged':True,'armpit':{'gold_facing_width_cm':.40,'rolled_edge_radius_cm':.115,'arm_bone_influence_removed_from_torso':True}})
sc['paladin_waist_44']=1;sc['white_knight_revision']='white_knight_paladin_44';bpy.context.preferences.filepaths.save_version=0
for name in ['knight03_model_stats.json','white_export_optimization_report.json','optimize_white_export.py']:shutil.copy2(SOURCE/name,OUT/name)
P=OUT
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Knight03_Construction.blend'),compress=True)
if len(args)==2:export(['knight'])
(OUT/'paladin_waist_articulation_revision.json').write_text(json.dumps(report,indent=2))
print('WAIST44_COMPLETE',flush=True)
