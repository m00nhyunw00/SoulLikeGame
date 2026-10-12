"""Add broad strap-mounted rear thigh plates and gild dorsal hand lames.

Run in Blender on the accepted revision38 source, never on an applied copy.
Optional argument after -- is the source construction blend.
"""
import bpy,bmesh,json,math,ast,os,sys,time,hashlib,shutil
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent;R=P.parents[2]
W=R/'Saved/AssetEditSessions/20261012_Knight03Polish/HandHamstring39';W.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
source=Path(next((a for a in args if not a.startswith('--')),str(P/'Knight03_Construction.blend')))
bpy.ops.wm.open_mainfile(filepath=str(source));sc=bpy.context.scene
guard_update='--guard-update' in sys.argv
assert sc.get('paladin_side_closure') and (guard_update or not sc.get('paladin_hand_hamstring_39'))
if guard_update:
 for ob in list(bpy.data.objects):
  if ob.type=='MESH' and ob.get('part')=='pants' and ob.name.startswith('Paladin39 '):bpy.data.objects.remove(ob,do_unlink=True)
backup=W/'Before';backup.mkdir(exist_ok=True)
for name in ['Knight03_Construction.blend','SM_glove_03.fbx','SM_pants_03.fbx','glove_03_skin.json','pants_03_skin.json','knight03_model_stats.json']:
 if not (backup/name).exists():shutil.copy2(P/name,backup/name)
D=json.loads((P/'ReferenceBasis/body_rest.json').read_text())
REFS={p:json.loads((P/'ReferenceBasis'/(n+'_rest.json')).read_text()) for p,n in [('knight','chest'),('pants','pants'),('glove','gloves'),('boot','boots')]}
PARTS={p:[o for o in bpy.data.objects if o.type=='MESH' and o.get('part')==p] for p in ['helmet','knight','pants','glove','boot']}
MATS=[bpy.data.materials[n] for n in ['Steel','Gold','DarkSteel','Leather','Mail','Edge','Cloth']]
for file in ['plate_geometry.py','build_revision.py','refine_paladin_polish.py']:
 tree=ast.parse((P/file).read_text());tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef)];exec(compile(tree,file,'exec'),globals())
def digest(o):
 return hashlib.sha256(repr(([[*v.co,[(o.vertex_groups[g.group].name,g.weight) for g in v.groups]] for v in o.data.vertices],[(tuple(f.vertices),f.material_index) for f in o.data.polygons])).encode()).hexdigest()
unchanged={o.name:digest(o) for part,obs in PARTS.items() for o in obs if 'overlapping dorsal hand lame' not in o.name}
def hamstring_relief(plate,name,path,width,height):
 tree,tris=bvh(plate);pts=[];rows=[];uv=[];nu=len(path)-1;nv=12
 for i,p in enumerate(path):
  tangent=(path[min(nu,i+1)]-path[max(0,i-1)]).normalized();across=Vector((-tangent.z,0,tangent.x)).normalized()
  taper=max(.035,math.sin(math.pi*i/nu))**.48
  for j in range(nv+1):
   t=2*j/nv-1;q=p+across*(t*width*.5*taper)
   hit,n,idx,d=tree.ray_cast(Vector((q.x,70,q.z)),Vector((0,-1,0)),140);assert hit is not None
   if n.y<0:n=-n
   pts.append(ueco(hit+n*(.025+height*(1-abs(t))**1.3*taper)));rows.append(transfer(plate,hit,tree,tris));uv.append((i/nu*1.5,j/nv*.25))
 faces=[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
 ob=mesh('pants',name,pts,faces,0,weights=rows,thick=.045,bevel=0,uv=uv)
 layer=ob.data.uv_layers.new(name='OrnamentUV')
 for d in layer.data:d.uv=(.125,.875)
 return ob
hands=[]
for o in PARTS['glove']:
 if 'overlapping dorsal hand lame' in o.name:
  for f in o.data.polygons:f.material_index=1
  hands.append(o.name)
assert len(hands)==8
set_rig('pants');lining=next(o for o in PARTS['pants'] if 'runtime-fitted pants lining' in o.name);lt,lf=bvh(lining)
made=[]
for sign in [-1,1]:
 side='l' if sign>0 else 'r'
 ids={v.index for v in lining.data.vertices if v.co.x*sign>0}
 tris=[f for f in lf if all(i in ids for i in f)]
 tree=BVHTree.FromPolygons([v.co for v in lining.data.vertices],tris,all_triangles=True)
 section=[v.co for v in lining.data.vertices if v.co.x*sign>0 and 74<v.co.z<78]
 cx=(min(p.x for p in section)+max(p.x for p in section))/2
 slope=(BP['calf_'+side].x-BP['thigh_'+side].x)/(BP['calf_'+side].z-BP['thigh_'+side].z)
 def center_x(z):return cx+slope*(z-77.1)
 skin_samples={}
 supports={}
 def back_support(z):
  key=round(z,5)
  if key not in supports:
   ys=[]
   for dx in [-7.2,-5.4,-3.6,-1.8,0,1.8,3.6,5.4,7.2]:
    h,_,_,_=tree.ray_cast(Vector((center_x(z)+dx,35,z)),Vector((0,-1,0)),50)
    if h is not None:ys.append(h.y+.028*dx*dx)
   assert ys
   supports[key]=max(ys)+.95
  return supports[key]
 # Broad, nearly rectangular rear guard with only small corner radii.
 # The gold border is assigned directly to this same curved plate perimeter.
 def outline(a):
  c,s=math.cos(a),math.sin(a);z=11.0*math.copysign(abs(s)**.18,s)
  return 7.8*math.copysign(abs(c)**.18,c),z
 def point(t,a,outset=0):
  x,z=outline(a);z=78.1+z*t;x=center_x(z)+x*t
  hit,n,idx,dist=tree.ray_cast(Vector((x,35,z)),Vector((0,-1,0)),50)
  if hit is None:
   # A few millimetres of protective overhang may extend beyond the padding.
   # Sample the adjacent rear surface without clipping the rectangular edge.
   for step in range(1,21):
    sx=x+(center_x(z)-x)*step*.025
    hit,n,idx,dist=tree.ray_cast(Vector((sx,35,z)),Vector((0,-1,0)),50)
    if hit is not None:break
  assert hit is not None,('rear plate ray',side,x,z)
  # A rear guard follows a shallow forged arc, rather than curling its broad
  # rectangular corners around the narrowing thigh into the lining.
  y=back_support(z)-.028*(x-center_x(z))**2
  medial=max(0,min(1,(-sign*(x-center_x(z))-4.6)/3.2))
  y+=1.1*medial*medial*(3-2*medial)
  p=Vector((x,y+outset,z));skin_samples[(p.x,p.z)]=hit.copy();return p
 def surface(name,radii,mat,thick,center=False):
  n=96;vs=[];rows=[];uv=[];faces=[]
  if center:
   p=point(0,0);vs.append(ueco(p));rows.append(transfer(lining,skin_samples[(p.x,p.z)],tree,tris));uv.append((.5,.5))
  offset=len(vs)
  for t in radii:
   for k in range(n):
    a=2*math.pi*k/n;p=point(t,a,.055 if mat==1 else 0)
    vs.append(ueco(p));rows.append(transfer(lining,skin_samples[(p.x,p.z)],tree,tris));uv.append(((p.x-cx)/18+.5,(p.z-78.1)/18+.5))
  if center:faces.extend((0,1+k,1+(k+1)%n) for k in range(n))
  for j in range(len(radii)-1):
   for k in range(n):
    a=offset+j*n+k;b=offset+j*n+(k+1)%n;faces.append((a,a+n,b+n,b))
  ob=mesh('pants','Paladin39 '+side+' '+name,vs,faces,mat,weights=rows,thick=thick,bevel=.035,uv=uv)
  layer=ob.data.uv_layers.new(name='OrnamentUV')
  for v in layer.data:v.uv=(.125,.875)
  made.append(ob.name);return ob
 plate=surface('short hamstring plate',[i/30 for i in range(1,31)],0,.24,True)
 # The perimeter is part of the plate itself, so no separate facing can sink
 # beneath its surface or detach under pose deformation. Its rolled side wall
 # carries the same gold material through the full thickness.
 for face in plate.data.polygons:
  center=sum((plate.data.vertices[i].co for i in face.vertices),Vector())/len(face.vertices)
  nz=(center.z-78.1)/11.0;nx=(center.x-center_x(center.z))/7.8
  radial=(abs(nx)**(2/.18)+abs(nz)**(2/.18))**(.18/2)
  if radial>.90:face.material_index=1
 for offset in [-3.4,0,3.4]:
  half=9.7 if offset==0 else 8.6
  path=[Vector((center_x(78.1-half+2*half*i/80)+offset,0,78.1-half+2*half*i/80)) for i in range(81)]
  ob=hamstring_relief(plate,'Paladin39 '+side+' hamstring vertical forged flute '+str(offset),path,2.2 if offset==0 else 1.8,.34)
  made.append(ob.name)
 pt,pf=bvh(plate)
 for dx in [-3.5,3.5]:
  hit,n,idx,dist=pt.ray_cast(Vector((cx+dx,40,75)),Vector((0,-1,0)),60)
  assert hit is not None
  start=len(PARTS['pants']);rivet('pants',ueco(hit+Vector((0,.08,0))),'thigh_'+side,1,.20)
  for ob in PARTS['pants'][start:]:
   ob.name='Paladin39 '+side+' hamstring strap rivet '+str(dx)
   replace_weights(ob,[transfer(plate,v.co,pt,pf) for v in ob.data.vertices]);made.append(ob.name)
assert all(digest(bpy.data.objects[n])==h for n,h in unchanged.items())
sc['paladin_hand_hamstring_39']=1
previous=json.loads((P/'paladin_hand_hamstring_revision.json').read_text()) if guard_update else {}
report={'revision':39,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'gold_dorsal_hand_lames':hands,'added_rear_thigh_parts':made,'unchanged_existing_objects':len(unchanged),'fingers_and_straps_unchanged':True,'plate_dimensions_cm':[15.6,22.0],'plate_thickness_cm':.24,'gold_facing_width_cm':[.78,1.10],'design':'Broad nearly rectangular silver rear-thigh guards over the existing straps, no connection to front cuisses; only small rounded corners, two strap-line rivets, knee fold free','skin':'Same-side rear lining ray-sampled barycentric weights; reference bind unchanged'}
if 'gold_boot_accents' in previous:report['gold_boot_accents']=previous['gold_boot_accents']
report['hamstring_relief']={'count_per_plate':3,'material':'silver','height_cm':.34,'method':'Same tapered forged-flute profile as upper back, oriented vertically; exact plate surface and barycentric weights, no painted ornament'}
bpy.context.preferences.filepaths.save_version=0
tmp=P/'Knight03_Construction.next.blend';bpy.ops.wm.save_as_mainfile(filepath=str(tmp))
for i in range(5):
 try:os.replace(tmp,P/'Knight03_Construction.blend');break
 except PermissionError:
  if i==4:raise
  time.sleep(.4*(i+1))
export(['pants'] if guard_update else ['pants','glove'])
(P/'paladin_hand_hamstring_revision.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('HAND HAMSTRING 39 COMPLETE')
