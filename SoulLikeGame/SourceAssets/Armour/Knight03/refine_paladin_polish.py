"""Revision 38: fitted cuirass, bonded gilt chasing and tracked poleyn envelope.

Run in Blender against the editable revision 37 construction. Does not regenerate
the set or modify the reference meshes. Export helmet, chest and pants pairs.
"""
import bpy,bmesh,json,math,ast,sys,os,time,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=P.parents[2];W=R/'Saved/AssetEditSessions/20261012_Knight03Polish'
source=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else P/'Knight03_Construction.blend'
bpy.ops.wm.open_mainfile(filepath=str(source));sc=bpy.context.scene
assert not sc.get('paladin_polish_38'),'Already applied; restore own baseline before iterating'
D=json.loads((P/'ReferenceBasis/body_rest.json').read_text())
REFS={p:json.loads((P/'ReferenceBasis'/(n+'_rest.json')).read_text()) for p,n in [('knight','chest'),('pants','pants'),('glove','gloves'),('boot','boots')]}
PARTS={p:[o for o in bpy.data.objects if o.type=='MESH' and o.get('part')==p] for p in ['helmet','knight','pants','glove','boot']}
MATS=[bpy.data.materials[n] for n in ['Steel','Gold','DarkSteel','Leather','Mail','Edge','Cloth']]
for file in ['plate_geometry.py','build_revision.py']:
 tree=ast.parse((P/file).read_text());tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef)];exec(compile(tree,file,'exec'),globals())
def bvh(o):
 o.data.calc_loop_triangles();tris=[tuple(t.vertices) for t in o.data.loop_triangles]
 return BVHTree.FromPolygons([v.co for v in o.data.vertices],tris,all_triangles=True),tris
def weights(o,v):return {o.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-7}
def transfer(o,p,tree,tris):
 hit,n,idx,d=tree.find_nearest(p);ids=tris[idx];a,b,c=[o.data.vertices[i].co for i in ids]
 ab=b-a;ac=c-a;ap=hit-a;aa=ab.dot(ab);bb=ab.dot(ac);cc=ac.dot(ac);den=aa*cc-bb*bb
 if abs(den)<1e-12:coeff=[1.,0.,0.]
 else:
  v=(cc*ap.dot(ab)-bb*ap.dot(ac))/den;q=(aa*ap.dot(ac)-bb*ap.dot(ab))/den;coeff=[max(0,1-v-q),max(0,v),max(0,q)]
 out={}
 for i,t in zip(ids,coeff):
  for name,value in weights(o,o.data.vertices[i]).items():out[name]=out.get(name,0)+value*t
 total=sum(out.values());return {n:v/total for n,v in out.items() if v/total>1e-7}
def replace_weights(o,rows):
 o.vertex_groups.clear();add_weights(o,rows)
report={'revision':38,'changed_parts':['helmet','knight','pants','glove'],'shared_materials_changed':True,'body_hidden':False}

# Remove fine freestanding wire decoration on both forearms. Preserve the
# broader gilt inlay strips, solid feather plates and their silver edges.
removed_forearm=[]
for o in list(PARTS['glove']):
 if any(s in o.name for s in ['forearm feather central chase','forearm guard fine border','rolled vambrace opening']):
  removed_forearm.append(o.name);PARTS['glove'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
report['forearm_cleanup']={'removed_thin_gold_wires':removed_forearm,'broad_inlay_and_feather_plates_preserved':True}

# Sharpen the lower face defense independently of the brow. The central
# folded ridge projects below the peak; cheek edges and the eye slit stay put.
mask_names=('Pierced lower beak','Visor rolled rim','Dark recessed ventilation liner')
for o in PARTS['helmet']:
 if not o.name.startswith(mask_names):continue
 for v in o.data.vertices:
  p=v.co;center=max(0,1-abs(p.x)/9.6)
  height=max(0,min(1,(p.z-150.0)/9.75))
  p.y-=3.2*center**1.15*(.58+.42*height)
 finish(o,0,0)
report['face_defense']={'central_ridge_projection_cm':3.2,'cheek_edges_preserved':True,'brow_unchanged':True}

# Skin envelope in the unchanged mannequin reference bind, in Blender space.
bd=json.loads((P/'ReferenceBasis/body_lod1_rest.json').read_text());src={b['name']:b for b in bd['bones']};dst={b['name']:b for b in REFS['knight']['bones']}
trans={n:matrix(b['world'])@matrix(src[n]['world']).inverted() for n,b in dst.items()}
bodypoints=[]
for p,ws in zip(bd['positions'],bd['weights']):
 q=Vector();total=0
 for bi,value in ws:
  b=bd['bones'][bi]
  while b['name'] not in dst and b['parent']>=0:b=bd['bones'][b['parent']]
  if b['name'] in trans:q+=(trans[b['name']]@Vector(p))*value;total+=value
 bodypoints.append(blendco(q/max(total,1e-8)))
bodytree=BVHTree.FromPolygons(bodypoints,bd['triangles'],all_triangles=True)
torso_terms=['breastplate','dorsal','cuirass','plackart','chased sweep','silver chase edge','side fastening']
deformed=[];maxdelta=0
back_z=np.array([101,111,121,136,145,151,155,161],dtype=float)
back_values=np.array([0,.10,.25,.31,.35,.29,.20,0])
# Natural cubic interpolation keeps the depth and its slope continuous through
# the upper back; linear bands and an X-dependent shoulder hold made grooves.
h=np.diff(back_z);a=np.zeros((8,8));rhs=np.zeros(8);a[0,0]=a[-1,-1]=1
for i in range(1,7):
 a[i,i-1]=h[i-1];a[i,i]=2*(h[i-1]+h[i]);a[i,i+1]=h[i]
 rhs[i]=6*((back_values[i+1]-back_values[i])/h[i]-(back_values[i]-back_values[i-1])/h[i-1])
back_second=np.linalg.solve(a,rhs)
def back_depth(z):
 if z<=101 or z>=161:return 0.
 i=min(6,max(0,int(np.searchsorted(back_z,z))-1));d=h[i];l=back_z[i+1]-z;r=z-back_z[i]
 return max(0,float(back_second[i]*l**3/(6*d)+back_second[i+1]*r**3/(6*d)+(back_values[i]-back_second[i]*d*d/6)*l/d+(back_values[i+1]-back_second[i+1]*d*d/6)*r/d))
for o in PARTS['knight']:
 name=o.name.lower();lining='fitted mail and padded enclosure knight' in name or 'continuous fitted waist undershirt' in name
 selected=lining or any(s in name for s in torso_terms)
 if name.startswith('peened rivet'):
  center=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices);selected=abs(center.x)<22 and 111<center.z<152
 if not selected:continue
 for v in o.data.vertices:
  p=v.co.copy();front=p.y<0;depth=abs(p.y)
  strength=float(np.interp(p.z,[101,111,121,136,145,151,155,161],[0,.06,.13,.16,.10,.04,0,0])) if front else back_depth(p.z)
  edge=max(0,min(1,(26-abs(p.x))/7));strength*=edge*edge*(3-2*edge)
  # Keep the shoulder opening seated. Deform lining and wall together with a
  # smooth cage; per-vertex body-ray clamping imprints anatomical bumps on steel.
  shoulder=max(0,min(1,(p.z-134)/10))*max(0,min(1,(abs(p.x)-10)/6))
  if front or lining:strength*=1-shoulder
  y=p.y*(1-strength)
  v.co.y=y;maxdelta=max(maxdelta,abs(y-p.y))
 finish(o,0,0);deformed.append(o.name)
# Lower only the high front neckline, with a smooth falloff into the chest.
# Move its existing finishing strips with the plate, without shrinking shoulders.
for o in PARTS['knight']:
 if not any(s in o.name.lower() for s in ['breastplate','cuirass','silver chase edge']):continue
 for v in o.data.vertices:
  p=v.co
  if p.y>=0 or p.z<=140:continue
  t=max(0,min(1,(p.z-140)/15));side=max(0,1-(abs(p.x)/20)**4)
  p.z-=2.4*t*t*(3-2*t)*side
 finish(o,0,0)
report['front_neckline']={'lowering_cm':2.4,'falloff_start_z_cm':140,'shoulders_unchanged':True}
# Fit the dorsal shell to the measured Body + Face envelope, not a guessed
# percentage shrink. Smooth broad crowns bridge the anatomical spinal dip;
# the upper neck tapers to the actual traps rather than retaining a tall hump.
def smooth_profile(z,knots,values):
 i=max(0,min(len(knots)-2,int(np.searchsorted(knots,z))-1))
 t=max(0,min(1,(z-knots[i])/(knots[i+1]-knots[i])))
 slopes=np.gradient(np.array(values,dtype=float),np.array(knots,dtype=float))
 d=knots[i+1]-knots[i]
 return (2*t**3-3*t*t+1)*values[i]+(t**3-2*t*t+t)*d*slopes[i]+(-2*t**3+3*t*t)*values[i+1]+(t**3-t*t)*d*slopes[i+1]
dorsals=sorted([o for o in PARTS['knight'] if 'sculpted dorsal overlap' in o.name],key=lambda o:o.name)
trees=[bvh(o)[0] for o in dorsals]
attachments=[]
for o in PARTS['knight']:
 if 'dorsal swept gilt hem' in o.name:attachments.append((o,int(o.name[-1])))
 elif o.name.startswith('Peened rivet'):
  c=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
  distance,layer=min((tree.find_nearest(c)[3],i) for i,tree in enumerate(trees))
  if c.y>0 and distance<.65:attachments.append((o,layer))
def fitted_delta(p,layer):
 tree=trees[layer]
 hit=tree.ray_cast(Vector((p.x,70,p.z)),Vector((0,-1,0)),140)[0]
 if hit is None:hit=tree.find_nearest(p)[0]
 center=tree.ray_cast(Vector((0,70,p.z)),Vector((0,-1,0)),140)[0]
 if center is None:center=tree.find_nearest(Vector((0,20,p.z)))[0]
 target=smooth_profile(p.z,[105,110,115,120,125,130,135,140,145,150,154,161],[12.25,12.35,12.5,12.7,12.9,13.0,13.1,13.0,12.9,11.6,8.8,7.2])
 ratio=max(0,min(1,hit.y/max(.1,center.y)))
 # Broaden shoulder cross section while preserving its original side seam.
 crown=1-(1-ratio)**2.5
 target_y=target*crown+layer*.16
 return target_y-hit.y
for o,layer in list(zip(dorsals,range(3)))+attachments:
 for v in o.data.vertices:v.co.y+=fitted_delta(v.co.copy(),layer)
 finish(o,0,0)
# The helmet already protects the neck. Remove the separate chest gorget,
# its rolled gold rings and the rivets that belonged to those rings.
gorgets=[o for o in PARTS['knight'] if o.name.startswith('Gorget')]
gtrees=[bvh(o)[0] for o in gorgets]
remove_gorget=list(gorgets)+[o for o in PARTS['knight'] if 'runtime-fitted gorget underlining' in o.name]
for o in PARTS['knight']:
 if not o.name.startswith('Peened rivet'):continue
 c=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
 if gtrees and min(t.find_nearest(c)[3] for t in gtrees)<.55:remove_gorget.append(o)
for o in remove_gorget:PARTS['knight'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
# The old continuous shell's back rim survives in the baseline even though
# that shell was replaced. Keep its seated front half; remove the floating arc.
for o in PARTS['knight']:
 if not o.name.startswith('White Knight cuirass rolled perimeter'):continue
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0001,plane_co=(0,0,0),plane_no=(0,1,0),clear_outer=True,clear_inner=False)
 ends=[e for e in bm.edges if e.is_boundary]
 if ends:bmesh.ops.holes_fill(bm,edges=ends,sides=0)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();finish(o,0,0)
# A close-fitting, continuous neckline follows below the helmet's nape. It
# stays low at the shoulders and does not add a second collar or gold loop.
def back_top(x):return 152.9-.015*x*x
dorsal=dorsals[0]
bm=bmesh.new();bm.from_mesh(dorsal.data)
for v in bm.verts:v.co.z+=.015*v.co.x*v.co.x
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0001,plane_co=(0,0,152.9),plane_no=(0,0,1),clear_outer=True,clear_inner=False)
edges=[e for e in bm.edges if e.is_boundary and all(abs(v.co.z-152.9)<.003 for v in e.verts)]
if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
for v in bm.verts:v.co.z-=.015*v.co.x*v.co.x
bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(dorsal.data);bm.free();finish(dorsal,0,.035)
# Flexible lining must remain inside the newly fitted shell, with a smooth
# clearance allowance. It retains its original anatomical skin weights.
newtrees=[bvh(o)[0] for o in dorsals]
for o in PARTS['knight']:
 if not any(term in o.name.lower() for term in ['fitted mail and padded enclosure knight','continuous fitted waist undershirt']):continue
 for v in o.data.vertices:
  if v.co.y<=0:continue
  hits=[t.ray_cast(Vector((v.co.x,70,v.co.z)),Vector((0,-1,0)),140)[0] for t in newtrees]
  ys=[h.y for h in hits if h]
  if ys:v.co.y=min(v.co.y,max(ys)-.65)
 finish(o,0,0)
report['cuirass']={'deformed_objects':deformed,'method':'Measured Body+Face envelope; nearly straight shallow dorsal depth profile removes the alternating shoulder/back/waist bulges. Low neckline below helmet nape, no separate gorget','center_depth_cm_at_z135':13.1,'backplate_top_z_cm':152.9,'backplate_top_curve':'152.9 - 0.015*x*x','body_face_max_depth_cm_at_z135':11.91,'neck_and_arm_meshes_preserved':True}

# The previous broad rear plate concealed bare shoulder skin beyond the old
# undershirt. Fit flexible mail gussets to that actual Body surface; do not
# bulge the new plate or hide the character to close the opening.
normals=[Vector() for p in bodypoints];volume=0.
for a,b,c in bd['triangles']:
 n=(bodypoints[b]-bodypoints[a]).cross(bodypoints[c]-bodypoints[a]);volume+=bodypoints[a].dot(bodypoints[b].cross(bodypoints[c]))
 for i in [a,b,c]:normals[i]+=n
orientation=1 if volume>0 else -1
chosen={i for i,p in enumerate(bodypoints) if abs(p.x)<37 and 118<p.z<157}
faces=[tuple(f) if orientation>0 else tuple(reversed(f)) for f in bd['triangles'] if all(i in chosen for i in f)]
used=sorted({i for f in faces for i in f});lookup={vi:i for i,vi in enumerate(used)};gusset_weights=[]
for i in used:
 ws={}
 for bi,value in bd['weights'][i]:
  bone=bd['bones'][bi]
  while bone['name'] not in dst and bone['parent']>=0:bone=bd['bones'][bone['parent']]
  ws[bone['name']]=ws.get(bone['name'],0)+value
 gusset_weights.append(ws)
set_rig('knight')
mesh('knight','Paladin38 body-fitted shoulder and underarm mail',[ueco(bodypoints[i]+normals[i].normalized()*(orientation*.55)) for i in used],[tuple(lookup[i] for i in f) for f in faces],4,weights=gusset_weights,thick=.08,bevel=0)
# Face also supplies the visible trapezius/neck skin. Its lower surface must
# follow the same mapped skin influences, not rigid shoulder or spine weights.
fd=json.loads((P/'ReferenceBasis/face_lod1_rest.json').read_text());fs={b['name']:b for b in fd['bones']}
ft={n:matrix(b['world'])@matrix(fs[n]['world']).inverted() for n,b in dst.items() if n in fs};fp=[];fw=[]
for raw,original in zip(fd['positions'],fd['weights']):
 q=Vector();ws={}
 for bi,value in original:
  b=fd['bones'][bi]
  while b['name'] not in ft and b['parent']>=0:b=fd['bones'][b['parent']]
  q+=(ft[b['name']]@Vector(raw))*value;ws[b['name']]=ws.get(b['name'],0)+value
 fp.append(blendco(q));fw.append(ws)
fn=[Vector() for p in fp];volume=0
for a,b,c in fd['triangles']:
 n=(fp[b]-fp[a]).cross(fp[c]-fp[a]);volume+=fp[a].dot(fp[b].cross(fp[c]))
 for i in [a,b,c]:fn[i]+=n
orientation=1 if volume>0 else -1
faces=[tuple(f) if orientation>0 else tuple(reversed(f)) for f in fd['triangles'] if all(fd['positions'][i][2]<151.5 and fp[i].z>128 for i in f)]
used=sorted({i for f in faces for i in f});lookup={vi:i for i,vi in enumerate(used)}
mesh('knight','Paladin38 face-fitted trapezius mail',[ueco(fp[i]+fn[i].normalized()*(orientation*.55)) for i in used],[tuple(lookup[i] for i in f) for f in faces],4,weights=[fw[i] for i in used],thick=.08,bevel=0)
report['shoulder_gussets']={'material':'Mail','source':'visible Body and Face LOD1 surface and mapped corrective weights','clearance_cm':.55,'purpose':'Continuous shoulder/underarm/trapezius lining during arm raise, without hiding Body or Face'}

# Local upper-corner allowance and matching shoulder motion. Keep the fitted
# central/lower back unchanged instead of inflating the whole dorsal shell.
upper=dorsals[0]
bodymail=next(o for o in PARTS['knight'] if o.name=='Paladin38 body-fitted shoulder and underarm mail')
facemail=next(o for o in PARTS['knight'] if o.name=='Paladin38 face-fitted trapezius mail')
bt,bf=bvh(bodymail);ftree,ffaces=bvh(facemail)
def shoulder_blend(p):
 s=max(0,min(1,abs(p.x)/4));t=max(0,min(1,(p.z-126)/11))
 return s*s*(3-2*s)*t*t*(3-2*t)
rows=[]
for v in upper.data.vertices:
 p=v.co;factor=shoulder_blend(p);old=weights(upper,v)
 donor,tree,tris=(facemail,ftree,ffaces) if p.z>145 and abs(p.x)<16 else (bodymail,bt,bf)
 sampled=transfer(donor,p,tree,tris);blend=.98*factor
 rows.append({n:old.get(n,0)*(1-blend)+sampled.get(n,0)*blend for n in old.keys()|sampled.keys()})
 p.y+=.42*factor
replace_weights(upper,rows);finish(upper,0,0)
ut,uf=bvh(upper)
for o,layer in attachments:
 if layer!=0 or not o.name.startswith('Peened rivet'):continue
 for v in o.data.vertices:v.co.y+=.42*shoulder_blend(v.co)
 replace_weights(o,[transfer(upper,v.co,ut,uf) for v in o.data.vertices])
report['upper_shoulder_fit']={'local_extra_depth_cm':.42,'area':'upper outer dorsal corners only','skin':'smooth corner blend to actual Body/Face shoulder weights','central_and_lower_back_unchanged':True}

# Knee plates track the padded corrective knee surface instead of blending only
# thigh/calf. The lining itself retains its continuous skin-covering geometry.
lining=next(o for o in PARTS['pants'] if 'runtime-fitted pants lining' in o.name)
def seat_allowance(p):return .95*max(0,min(1,(p.z-77)/7,(107-p.z)/6))*max(0,min(1,p.y/3))
for v in lining.data.vertices:v.co.y+=seat_allowance(v.co)
finish(lining,0,0);lt,lf=bvh(lining)
report['seat_lining']={'extra_rear_allowance_cm':.95,'waist_and_thigh_tapered':True,'purpose':'Cover Body underwear during deep hip flexion, without hiding Body'}
knee=[]
for o in PARTS['pants']:
 if 'poleyn' not in o.name.lower():continue
 rows=[]
 for v in o.data.vertices:
  p=v.co.copy();hit,n,idx,dist=lt.find_nearest(p)
  # Outward knee facing direction. Existing plate silhouette remains the base.
  radial=p-hit
  if radial.length<.001:radial=Vector((0,-1,0))
  radial.normalize()
  if radial.y>0:radial.y=-abs(radial.y);radial.normalize()
  # 0.7cm clearance including inner wall and the deformed lining thickness.
  if dist<.85:v.co=hit+radial*.85
  v.co.y-=.55*max(0,1-abs(p.z-48)/14)
  rows.append(transfer(lining,p,lt,lf))
 replace_weights(o,rows);finish(o,0,0);knee.append(o.name)
report['knees']={'objects':knee,'knee_lining_unchanged':True,'method':'Barycentric transfer from same-side padded Body corrective skin, with inner wall allowance','minimum_rest_shell_gap_cm':.85}

# The posterior cuisses share the hip corrective envelope during deep flexion.
# Keep their matching hems on the same skin instead of rigid thigh-only motion.
posterior=[]
for o in list(PARTS['pants']):
 if 'posterior cuisse' not in o.name:continue
 # Low posterior lames collide with the folded calf. Leave the popliteal
 # flexion area in continuous padded lining, retaining the front and side shells.
 if o.name.endswith((' 1',' 2')):
  PARTS['pants'].remove(o);bpy.data.objects.remove(o,do_unlink=True);continue
 rows=[]
 for v in o.data.vertices:
  p=v.co.copy();hit,n,idx,dist=lt.find_nearest(p);radial=p-hit
  if radial.length>.001 and dist<.65:v.co=hit+radial.normalized()*.65
  rows.append(transfer(lining,p,lt,lf))
 replace_weights(o,rows);finish(o,0,0);posterior.append(o.name)
report['posterior_cuisses']={'objects':posterior,'method':'Removed posterior lames that blocked deep knee flexion; continuous padded rear thigh, front and side cuisses unchanged'}

# One broad fastening band per thigh closes the open rear of the cuisse.
# It follows the padded leg's skin, leaving the hamstring and knee fold free.
set_rig('pants');thigh_fasteners=[]
for sign in [-1,1]:
 side='l' if sign>0 else 'r'
 ids={v.index for v in lining.data.vertices if v.co.x*sign>0}
 side_tris=[f for f in lf if all(i in ids for i in f)]
 side_tree=BVHTree.FromPolygons([v.co for v in lining.data.vertices],side_tris,all_triangles=True)
 section=[v.co for v in lining.data.vertices if v.co.x*sign>0 and 72<v.co.z<77]
 cx=(min(p.x for p in section)+max(p.x for p in section))/2
 cy=(min(p.y for p in section)+max(p.y for p in section))/2
 def band_surface(u,v):
  theta=-1.94+3.88*u;z=75.0+(v-.5)*3.5
  direction=Vector((math.sin(theta),math.cos(theta),0));center=Vector((cx,cy,z))
  hit,n,idx,dist=side_tree.ray_cast(center+direction*35,-direction,35)
  assert hit is not None,('thigh band ray',side,u,v)
  return hit+direction*.42
 nu,nv=96,6;vs=[];ws=[];uv=[]
 for i in range(nu+1):
  for j in range(nv+1):
   p=band_surface(i/nu,j/nv);vs.append(ueco(p));ws.append(transfer(lining,p,lt,lf));uv.append((i/nu*1.2,j/nv*.18))
 faces=[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
 band=mesh('pants','Paladin38 '+side+' broad cuisse fastening band',vs,faces,3,weights=ws,thick=.18,bevel=.04,uv=uv);thigh_fasteners.append(band.name)
 shell=next(o for o in PARTS['pants'] if o.name==side+' White Knight front cuisse shell');sht,shf=bvh(shell)
 for end in [0,1]:
  # The medial end tucks beneath the cuisse. Only the visible lateral end
  # needs a raised anchor; a medial bridge crosses the folded inner thigh.
  if end != (1 if sign>0 else 0):continue
  vertices=[];rows=[];texcoords=[]
  for i in range(13):
   t=i/12
   for j in range(7):
    p=band_surface(end,j/6);hit,n,idx,dist=sht.find_nearest(p)
    radial=Vector((hit.x-cx,hit.y-cy,0))
    if n.dot(radial)<0:n=-n
    target=hit+n*.22;q=p.lerp(target,t)
    a=transfer(lining,p,lt,lf);b=transfer(shell,hit,sht,shf)
    rows.append({k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in set(a)|set(b)})
    vertices.append(ueco(q));texcoords.append((t*.22,j/6*.18))
  faces=[(i*7+j,(i+1)*7+j,(i+1)*7+j+1,i*7+j+1) for i in range(12) for j in range(6)]
  mesh('pants','Paladin38 '+side+' cuisse riveted strap anchor '+str(end),vertices,faces,3,weights=rows,thick=.15,bevel=.025,uv=texcoords)
  p=band_surface(end,.5);hit,n,idx,dist=sht.find_nearest(p)
  if n.dot(Vector((hit.x-cx,hit.y-cy,0)))<0:n=-n
  start=len(PARTS['pants']);rivet('pants',ueco(hit+n*.30),'thigh_'+side,1,.23)
  for ob in PARTS['pants'][start:]:replace_weights(ob,[transfer(shell,v.co,sht,shf) for v in ob.data.vertices])
 # Paired narrow stitched hems, following the same curvature and weights.
 for vv in [.07,.93]:
  start=len(PARTS['pants']);path=[ueco(band_surface(i/96,vv)+Vector((0,.035,0))) for i in range(97)]
  tube('pants','Paladin38 '+side+' cuisse band stitched welt',path,.035,5,'thigh_'+side,5)
  for ob in PARTS['pants'][start:]:replace_weights(ob,[transfer(lining,v.co,lt,lf) for v in ob.data.vertices])
 # A restrained rectangular buckle on the outer-rear quarter, plus its tongue.
 u=.73 if sign>0 else .27
 loop=[(.035,-.40),(.035,.40),(-.035,.40),(-.035,-.40),(.035,-.40)]
 path=[ueco(band_surface(u+du,.5+dv)+Vector((sign*.07,.07,0))) for du,dv in loop]
 start=len(PARTS['pants']);tube('pants','Paladin38 '+side+' cuisse strap buckle',path,.10,1,'thigh_'+side,8)
 tube('pants','Paladin38 '+side+' cuisse buckle tongue',[ueco(band_surface(u,.12)),ueco(band_surface(u,.85))],.06,1,'thigh_'+side,6)
 for ob in PARTS['pants'][start:]:replace_weights(ob,[transfer(lining,v.co,lt,lf) for v in ob.data.vertices])
report['thigh_fasteners']={'bands':thigh_fasteners,'width_cm':3.5,'count_per_leg':1,'material':'Leather with fine edge stitching and gold buckle','skin':'same-side padded leg barycentric weights','knee_flexion_area_uncovered':True}

# Continue the existing lower back plate down to the cloth attachment. This
# is a continuous surface, not another free-standing ring across a black gap.
# Its upper edge stays untouched; the lower edge transitions to the pelvis.
lower=dorsals[2];oldtree,oldtris=bvh(lower)
edge_x=np.linspace(-20.25,20.25,325);edge_z=[]
for x in edge_x:
 samples=[float(z) for z in np.linspace(104,121,69) if oldtree.ray_cast(Vector((float(x),70,float(z))),Vector((0,-1,0)),140)[0] is not None]
 lo=(min(samples)-.3) if samples else 118.;hi=lo+.6
 for _ in range(16):
  z=(lo+hi)/2
  if oldtree.ray_cast(Vector((float(x),70,z)),Vector((0,-1,0)),140)[0] is None:lo=z
  else:hi=z
 edge_z.append(hi)
lower_rows=[]
for vert in lower.data.vertices:
 p=vert.co.copy();bottom=float(np.interp(p.x,edge_x,edge_z))
 t=max(0,min(1,(120.3-p.z)/max(1.,120.3-bottom)))
 ease=t*t*(3-2*t);z=p.z-(bottom-100.2)*ease
 y_bottom=12.2*math.sqrt(max(.015,1-(abs(p.x)/21.0)**4))
 y=p.y*(1-ease)+y_bottom*ease
 # Preserve the forged wall thickness on the inner side of the plate.
 outer=oldtree.ray_cast(Vector((p.x,70,p.z)),Vector((0,-1,0)),140)[0]
 if outer is not None:y-=max(0,outer.y-p.y)*ease
 vert.co=Vector((p.x,y,z))
 w=weights(lower,vert);pelvis={'pelvis':1.0}
 blend=max(0,min(1,(110-z)/7));blend=blend*blend*(3-2*blend)
 lower_rows.append({n:w.get(n,0)*(1-blend)+pelvis.get(n,0)*blend for n in set(w)|set(pelvis)})
replace_weights(lower,lower_rows);finish(lower,0,0)
lower_tree,lower_tris=bvh(lower)
# Remove rear halves of the obsolete waist rings and belt hardware where the
# continuous shell now covers them. Keep side/front articulation and fasteners.
removed_waist=[]
for ob in list(PARTS['knight']):
 if not any(s in ob.name for s in ['articulated waist lame','narrow fauld rolled hem','waist leather belt','waist belt stitched','waist forged buckle','buckle tongue']):continue
 bm=bmesh.new();bm.from_mesh(ob.data)
 unwanted=[f for f in bm.faces if f.calc_center_median().y>0 and abs(f.calc_center_median().x)<18.0]
 if unwanted:
  bmesh.ops.delete(bm,geom=unwanted,context='FACES');bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
  boundary=[e for e in bm.edges if e.is_boundary]
  if boundary:bmesh.ops.holes_fill(bm,edges=boundary,sides=0)
  bm.to_mesh(ob.data);ob.data.update();removed_waist.append(ob.name)
 bm.free()
 if not ob.data.polygons:PARTS['knight'].remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
 else:finish(ob,0,0)
report['waist_connection']={'construction':'Lower dorsal plate continuously extends to the waist hem; former detached rear fauld and rear belt sections removed under this shell. Front and side fauld articulation retained.','hem_z_cm':100.2,'rear_depth_at_hem_cm':12.2,'skin':'Continuous torso-to-pelvis transition; cloth upper seam samples this exact shell','removed_rear_sections':removed_waist}
report['cuirass'].pop('lower_back_target_depth_at_z106_cm',None)

# Wider existing raised borders, projected back onto their own plate. The
# surface/weights are sampled from that same plate so relief cannot float.
newgold=[]
def ribbon(name,plate,path,width,front=True):
 tree,tris=bvh(plate);sgn=-1 if front else 1
 points=[];ws=[];uv=[];nu=len(path)-1;nv=4
 for i,p in enumerate(path):
  tangent=(path[min(i+1,nu)]-path[max(0,i-1)]).normalized();side=Vector((-tangent.z,0,tangent.x)).normalized()
  taper=.30+.70*max(0.,math.sin(math.pi*i/nu))**.35
  for j in range(nv+1):
   q=p+side*((j/nv-.5)*width*taper)
   hit,n,idx,dist=tree.ray_cast(Vector((q.x,sgn*70,q.z)),Vector((0,-sgn,0)),140)
   if hit is None:hit,n,idx,dist=tree.find_nearest(q)
   if n.y*sgn<0:n=-n
   pos=hit+n*(.065+.045*math.sin(math.pi*j/nv))
   points.append(ueco(pos));ws.append(transfer(plate,hit,tree,tris));uv.append((i/nu*1.8,j/nv*.12))
 faces=[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
 ob=mesh(plate['part'],'Paladin38 '+name,points,faces,1,weights=ws,thick=.055,bevel=0,uv=uv)
 # Neutral UV1 retains metal micro-detail without stamping another large motif.
 detail=ob.data.uv_layers.new(name='OrnamentUV')
 for d in detail.data:d.uv=(.125,.875)
 ob['ornament_role']='surface-bonded gilt relief';newgold.append(ob.name);return ob

def forged_relief(name,plate,path,width,material=0,height=.24):
 tree,tris=bvh(plate);pts=[];ws=[];uv=[];nu=len(path)-1;nv=10
 for i,p in enumerate(path):
  tangent=(path[min(nu,i+1)]-path[max(0,i-1)]).normalized();side=Vector((-tangent.z,0,tangent.x)).normalized()
  taper=max(.035,math.sin(math.pi*i/nu))**.48
  for j in range(nv+1):
   t=2*j/nv-1;q=p+side*(t*width*.5*taper)
   hit,n,idx,d=tree.ray_cast(Vector((q.x,70,q.z)),Vector((0,-1,0)),140)
   if hit is None:hit,n,idx,d=tree.find_nearest(q)
   if n.y<0:n=-n
   lift=.025+height*(1-abs(t))**1.3*taper
   pts.append(ueco(hit+n*lift));ws.append(transfer(plate,hit,tree,tris));uv.append((i/nu*1.5,j/nv*.25))
 faces=[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
 ob=mesh('knight','Paladin38 '+name,pts,faces,material,weights=ws,thick=.045,bevel=0,uv=uv)
 detail=ob.data.uv_layers.new(name='OrnamentUV')
 for d in detail.data:d.uv=(.125,.875)
 return ob
def bez2(ps,n=70):return curve([(x,0,z) for x,z in ps],n)
breast=next(o for o in PARTS['knight'] if 'swept keeled breastplate' in o.name)
back=next(o for o in PARTS['knight'] if 'sculpted dorsal overlap 0' in o.name)
plackart=next(o for o in PARTS['knight'] if 'raised swept plackart' in o.name)
# A broad, shallow gold facing follows the actual new neckline, with the
# same skin weights as the plate. No wire hoop spans empty shoulder space.
for o in list(PARTS['knight']):
 if o.name=='White Knight cuirass rolled perimeter':
  PARTS['knight'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
def neckline_facing(plate,front):
 tree,tris=bvh(plate);sgn=-1 if front else 1;pts=[];ws=[];uv=[];nu=144;nv=4
 for i in range(nu+1):
  x=-19.1+38.2*i/nu;lo=125.;hi=160.
  for _ in range(20):
   mid=(lo+hi)*.5
   if tree.ray_cast(Vector((x,sgn*60,mid)),Vector((0,-sgn,0)),120)[0] is None:hi=mid
   else:lo=mid
  width=.68*(.70+.30*math.sin(math.pi*i/nu))
  for j in range(nv+1):
   z=lo-.07-width*j/nv
   hit,n,idx,d=tree.ray_cast(Vector((x,sgn*60,z)),Vector((0,-sgn,0)),120)
   assert hit is not None,('neckline facing',front,x,z)
   if n.y*sgn<0:n=-n
   pts.append(ueco(hit+n*(.055+.025*math.sin(math.pi*j/nv))))
   ws.append(transfer(plate,hit,tree,tris));uv.append((i/nu*2,j/nv*.10))
 faces=[(i*5+j,(i+1)*5+j,(i+1)*5+j+1,i*5+j+1) for i in range(nu) for j in range(nv)]
 ob=mesh('knight','Paladin38 seated '+('front' if front else 'back')+' neckline gold facing',pts,faces,1,weights=ws,thick=.06,bevel=0,uv=uv)
 detail=ob.data.uv_layers.new(name='OrnamentUV')
 for d in detail.data:d.uv=(.125,.875)
 newgold.append(ob.name)
neckline_facing(breast,True);neckline_facing(back,False)
report['neckline_finishing']={'width_cm':.68,'relief_cm':.08,'front_and_back':True,'weights':'same-plate barycentric','obsolete_wire_perimeter_removed':True}
# Swept plackart frame, leaving the silver fields open.
for sign in [-1,1]:
 ribbon('plackart swept border '+str(sign),plackart,bez2([(sign*.7,132.3),(sign*7.2,124.0),(sign*16.1,120.4)]),1.05)
# Replace the rigid posterior apron and its doubled lining by one short cloth
# skirt. A continuous panel is softly gathered at the waist, without a center
# split or independent metal tassets. Gold finishing is shallow embroidery.
for o in list(PARTS['knight']):
 if any(s in o.name for s in ['continuous rear tasset','continuous rear apron','continuous short rear lining','continuous rear lining stitched']):
  PARTS['knight'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
def cloth(u,v):
 t=2*u-1;x=(16.5+1.6*v)*t
 top=104.8-.8*t*t;hem=87.8+2.3*t*t
 z=top*(1-v)+hem*v
 y=-2.0-9.0*math.sqrt(max(.04,1-(x/20.0)**2))
 fold=(.20*math.cos(t*math.pi*4)+.08*math.cos(t*math.pi*8))*math.sin(math.pi*v*.84)
 return (x,y-.45-fold,z)
apron=grid('knight','Paladin38 continuous white cloth rear skirt',cloth,88,38,6,'pelvis',.07,0,(1.5,.85))
for v in apron.data.vertices:v.co.y+=seat_allowance(v.co)*max(0,min(1,(100-v.co.z)/6))
rows=[]
for v in apron.data.vertices:
 # Follow the fitted trouser seat and its corrective hip bones. A low fixed
 # thigh blend leaves the cloth behind during a tight roll and cuts the legs.
 ws=transfer(lining,v.co,lt,lf)
 upper=transfer(lower,v.co,lower_tree,lower_tris)
 t=max(0,min(1,(v.co.z-100.0)/3.0));t=t*t*(3-2*t)
 rows.append({n:ws.get(n,0)*(1-t)+upper.get(n,0)*t for n in set(ws)|set(upper)})
replace_weights(apron,rows)
for edge in [0,1]:
 path=[blendco(cloth(edge,i/70)) for i in range(71)]
 ribbon('rear skirt embroidered side '+str(edge),apron,path,.64,False)
path=[blendco(cloth(i/100,.975)) for i in range(101)]
ribbon('rear skirt embroidered hem',apron,path,.74,False)
# Nested corner stitching follows the folds without adding weight to the skirt.
for sign in [-1,1]:
 ribbon('rear skirt corner embroidery '+str(sign),apron,bez2([(sign*12.5,90.0),(sign*15.9,90.1),(sign*16.0,94.0)],48),.32,False)
report['rear_skirt']={'material':'Cloth','single_continuous_panel':True,'metal_apron_removed':True,'length_cm':17,'gold_finishing':'shallow .055cm embroidered hem and corners','skin':'Barycentric transfer from continuous fitted trouser seat with hip corrective bones'}
# Selected gilt plate surfaces, rather than covering the silver fields with
# repeated symbols. Keep the broad breast/back plates and leg shells silver.
for ob in PARTS['knight']:
 if ob.name=='Gorget overlapping lame 1':
  for face in ob.data.polygons:face.material_index=1
for ob in PARTS['pants']:
 if 'shield poleyn lame 1' in ob.name:
  for face in ob.data.polygons:face.material_index=1
# Nonfigurative fitted edge relief: broad tapered sweeps follow the forged
# panel outline, leaving the central silver field open. No cross or shield.
for sign in [-1,1]:
 ribbon('breast swept shoulder fillet '+str(sign),breast,bez2([(sign*1.8,150),(sign*9.3,149),(sign*13.2,139.5)],84),.78)
 path=bez2([(sign*15.2,145.5),(sign*10.5,141.8),(sign*3.3,132.2)],100)
 rib=forged_relief('swept dorsal forged flute '+str(sign),back,path,1.7,0,.26)
 ribbon('dorsal flute gilt inset '+str(sign),rib,path,.44,False)
forged_relief('dorsal tapered medial keel',back,bez2([(0,149),(0,140),(0,132)],90),2.4,0,.24)
# Resume the outer upper-back gold sweep only below the second plate seam.
# Leave the entire middle field blank; no separate vertical lower relief.
for sign in [-1,1]:
 x=sign*14.8;lo=113.;hi=125.
 for _ in range(20):
  z=(lo+hi)/2
  if lower_tree.ray_cast(Vector((x,70,z)),Vector((0,-1,0)),140)[0] is None:hi=z
  else:lo=z
 path=bez2([(x,lo-.85),(sign*13.3,110.8),(sign*8.8,100.6)],110)
 ribbon('lower continued axillary gilt sweep '+str(sign),lower,path,.78,False)
# Replace hidden or floating old hems by facings sampled from each visible
# plate edge, inheriting exactly that plate's weights and relief surface.
for o in list(PARTS['knight']):
 if 'dorsal swept gilt hem' in o.name:
  PARTS['knight'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
def dorsal_edge_facing(plate,top,width,name):
 tree,tris=bvh(plate);pts=[];ws=[];uv=[];nu=144;nv=5
 for i in range(nu+1):
  x=-19+38*i/nu
  zs=[z for z in np.linspace(98,156,117) if tree.ray_cast(Vector((x,70,float(z))),Vector((0,-1,0)),140)[0] is not None]
  assert zs,('dorsal edge',plate.name,x)
  a,b=(max(zs),max(zs)+.6) if top else (min(zs)-.6,min(zs))
  for _ in range(18):
   mid=(a+b)/2;found=tree.ray_cast(Vector((x,70,mid)),Vector((0,-1,0)),140)[0] is not None
   if found==top:a=mid
   else:b=mid
  edge=a if top else b
  for j in range(nv+1):
   z=edge+(-1 if top else 1)*(.075+width*j/nv)
   hit,n,idx,d=tree.ray_cast(Vector((x,70,z)),Vector((0,-1,0)),140)
   assert hit is not None,('facing ray',plate.name,x,z)
   if n.y<0:n=-n
   pts.append(ueco(hit+n*(.055+.035*math.sin(math.pi*j/nv))))
   ws.append(transfer(plate,hit,tree,tris));uv.append((i/nu*2,j/nv*.15))
 faces=[(i*6+j,(i+1)*6+j,(i+1)*6+j+1,i*6+j+1) for i in range(nu) for j in range(nv)]
 ob=mesh('knight','Paladin38 '+name,pts,faces,1,weights=ws,thick=.045,bevel=0,uv=uv)
 detail=ob.data.uv_layers.new(name='OrnamentUV')
 for d in detail.data:d.uv=(.125,.875)
 newgold.append(ob.name)
for layer in [1,2]:dorsal_edge_facing(dorsals[layer],True,.62,'dorsal overlap seated gold facing '+str(layer))
dorsal_edge_facing(dorsals[2],False,.62,'dorsal bottom seated gold facing')
report['back_detail']={'design':'paired swept forged flutes, tapered silver medial keel and continuous seated gilt plate boundaries; no figurative emblem or repeated herringbone','flute_relief_cm':.26,'flute_width_cm':1.7,'gilt_inset_width_cm':.44,'edge_facing_width_cm':.62,'old_floating_hems_removed':True,'weights':'same-plate barycentric'}
report['back_detail']['lower_sweeps']={'width_cm':.78,'design':'Paired seated gold curves continue the visual flow of the upper outer/axillary ornament, starting just below the second seam and reaching the bottom hem. Middle field between the two seams stays blank; lower vertical flutes removed.'}
report['gold']={'added_surface_reliefs':newgold,'max_relief_cm':.11,'main_width_cm':[.64,1.05],'design':'Nonfigurative tapered shoulder fillets and swept plate borders; selected gold knee plates; silver majority; no crosses, shield symbols or herringbone'}
# Rebuild the helmet wings as a curved feather fan with a connected leading
# shoulder. Broad asymmetric vanes overlap; no evenly spaced broom-like spikes.
for o in list(PARTS['helmet']):
 if any(s in o.name.lower() for s in ['temple primary','temple covert','temple shoulder']):
  PARTS['helmet'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
set_rig('helmet');wing_start=len(PARTS['helmet'])
def angel_feather(name,controls,width,sign,mat=1):
 path=curve(controls,36);normal=Vector((sign,0,0))
 def surface(u,v):
  q=v*36;i=min(35,int(q));p=path[i].lerp(path[i+1],q-i)
  tangent=(path[min(36,i+1)]-path[max(0,i-1)]).normalized();cross=tangent.cross(normal).normalized();t=2*u-1
  # Full, soft shoulder with taper only in the last quarter of each vane.
  width_at=width*(math.sin(math.pi*(.035+.96*v))**.48)*(1-.16*v)
  camber=.11*(1-t*t)+.035*math.cos(10*math.pi*v-abs(t)*2)*(abs(t)**2)
  return p+cross*(t*width_at*(.82 if t<0 else 1))+normal*camber
 ob=grid('helmet',name,surface,12,36,mat,'head',.095,.015,(.24,.8))
 tube('helmet',name+' fine gilt shaft',[surface(.51,i/40)+normal*.022 for i in range(41)],lambda t:.04*(1-.75*t),1,'head',6)
 return ob
for sign in [-1,1]:
 root=Vector((sign*10.4,.45,163.2))
 lead=curve([root,(sign*11.7,-1.2,170.5),(sign*12.1,-7.4,176.4),(sign*12.6,-12.7,175.8)],64)
 # A continuous cast web underneath the overlapping coverts seats the fan.
 def web(u,v):
  i=min(63,int(v*64));p=lead[i].lerp(lead[i+1],v*64-i)
  return p+Vector((sign*.10*u,-2.4*u*math.sin(math.pi*v),-2.1*u*math.sin(math.pi*v)))
 grid('helmet','Paladin38 angel wing shoulder web '+str(sign),web,14,64,1,'head',.13,.02,(.6,1.1))
 tube('helmet','Paladin38 angel curved leading ridge '+str(sign),lead,lambda t:(.40*(1-t/.38)+.16*t/.38) if t<.38 else .16*(1-.65*(t-.38)/.62),1,'head',10)
 tips=[(-13.0,175.8),(-15.0,173.7),(-15.7,171.0),(-15.1,168.3),(-13.5,165.9),(-11.1,163.9),(-8.2,162.8)]
 for k,(y,z) in enumerate(tips):
  t=k/6;a=Vector((sign*(11.5-.5*t),-5.7+5.7*t,172.7-8.5*t));tip=Vector((sign*(12.6-.45*t),y,z))
  mid=a.lerp(tip,.55)+Vector((sign*.30,-.25,1.10))
  angel_feather('Paladin38 angel broad primary '+str(sign)+' '+str(k),[a,mid,tip],1.17+.12*math.sin(t*math.pi),sign,0 if k in [1,3,5] else 1)
 for k in range(6):
  t=k/5;i=int((.12+.65*t)*64);a=lead[i]+Vector((sign*.23,.12,-.1));tip=a+Vector((sign*.32,-3.8,-2.0-.3*t))
  angel_feather('Paladin38 angel layered covert '+str(sign)+' '+str(k),[a,a.lerp(tip,.5)+Vector((sign*.15,0,.30)),tip],.85,sign,1)
 # Curved mounting shoe seated against the actual helmet shell, with a wide
 # cast root and two rivets. Its outer boss joins the thickened feather stem.
 skull=next(o for o in PARTS['helmet'] if o.name=='Forged fluted sallet skull');stree,_=bvh(skull)
 def shoe(u,v):
  z=162.5+5.7*v;y=.20+2.0*v+(2*u-1)*1.65*(.72+.28*math.sin(math.pi*v))
  hit=stree.ray_cast(Vector((sign*35,y,z)),Vector((-sign,0,0)),60)[0]
  assert hit is not None,('wing shoe ray',u,v)
  hit.x+=sign*(.16+1.40*math.sin(math.pi*u)**.7*math.sin(math.pi*v)**.55)
  return ueco(hit)
 grid('helmet','Paladin38 seated wing mounting shoe '+str(sign),shoe,20,30,1,'head',.20,.035,(.24,.5))
 for v in [.16,.80]:
  pos=Vector(shoe(.5,v));pos.x+=sign*.05
  ob=ellipsoid('helmet','Paladin38 wing mounting rivet '+str(sign),pos,(.15,.24,.24),5,'head',12,8)

report['nape_finish']={'method':'Separate chest gorget, gold rings and matching rivets removed. Original helmet nape retained. Back neckline fits below helmet without an added collar or connector.','body_face_visible':True}
for ob in PARTS['helmet'][wing_start:]:
 detail=ob.data.uv_layers.get('OrnamentUV') or ob.data.uv_layers.new(name='OrnamentUV')
 for d in detail.data:d.uv=(.125,.875)
report['helmet_wings']={'design':'Connected curved shoulder, broad interleaved primary feathers, overlapping gold coverts and recessed shafts; no crown bird','components':len(PARTS['helmet'])-wing_start,'attachment':'head, unchanged original Nasim bind'}
exec(compile((P/'refine_paladin_side_closure.py').read_text(),'refine_paladin_side_closure.py','exec'),globals())
sc['paladin_polish_38']=1;sc['white_knight_revision']='white_knight_paladin_38'
bpy.context.preferences.filepaths.save_version=0
pending=P/'Knight03_Construction.next.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(pending))
for attempt in range(5):
 try:os.replace(pending,P/'Knight03_Construction.blend');break
 except PermissionError:
  if attempt==4:raise
  time.sleep(.4*(attempt+1))
export(['helmet','knight','pants','glove'])
(P/'paladin_polish_revision.json').write_text(json.dumps(report,indent=2))
(W/'build_done.txt').write_text('SUCCESS')
print('PALADIN POLISH COMPLETE',len(newgold),maxdelta)
