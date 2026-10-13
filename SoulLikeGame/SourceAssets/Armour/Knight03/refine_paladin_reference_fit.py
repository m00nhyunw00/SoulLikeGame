"""Revision 43. Continuous cuirass/cuisses, fitted against the unchanged set 2 rig.

Run in Blender 5.0: --python this_file -- <revision42 construction.blend>.
The revision42 baseline is retained in ReferenceBasis/paladin42_fit_base.blend.
Only knight and pants are exported. Other construction objects are hash checked.
"""
import bpy,bmesh,json,math,ast,os,sys,hashlib,shutil,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=P.parents[2]
W=R/'Saved/AssetEditSessions/20261013_Knight03_Fit'
backup=Path(json.loads((W/'external_task_storage.json').read_text(encoding='utf-8-sig'))['backup_directory']) if (W/'external_task_storage.json').exists() else W/'Before'
source=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else P/'ReferenceBasis/paladin42_fit_base.blend'
bpy.ops.wm.open_mainfile(filepath=str(source));sc=bpy.context.scene
assert not sc.get('paladin_reference_fit_43')
D=json.loads((P/'ReferenceBasis/body_rest.json').read_text())
REFS={p:json.loads((P/'ReferenceBasis'/(n+'_rest.json')).read_text()) for p,n in [('knight','chest'),('pants','pants'),('glove','gloves'),('boot','boots')]}
PARTS={p:[o for o in bpy.data.objects if o.type=='MESH' and o.get('part')==p] for p in ['helmet','knight','pants','glove','boot']}
MATS=[bpy.data.materials[n] for n in ['Steel','Gold','DarkSteel','Leather','Mail','Edge','Cloth','TanLeather']]
for file in ['plate_geometry.py','build_revision.py','refine_paladin_polish.py']:
 t=ast.parse((P/file).read_text());t.body=[n for n in t.body if isinstance(n,ast.FunctionDef)];exec(compile(t,file,'exec'),globals())
def digest(o):
 return hashlib.sha256(repr(([[*v.co,[(o.vertex_groups[g.group].name,g.weight) for g in v.groups]] for v in o.data.vertices],[(tuple(f.vertices),f.material_index) for f in o.data.polygons])).encode()).hexdigest()
protected={o.name:digest(o) for part in ['helmet','glove','boot'] for o in PARTS[part]}
report={'revision':43,'changed_parts':['knight','pants'],'protected_objects':len(protected),'removed':[],'changed':[],'new':[]}
def remove(o):
 report['removed'].append(o.name);PARTS[o['part']].remove(o);bpy.data.objects.remove(o,do_unlink=True)
def neutral_uv(o):
 layer=o.data.uv_layers.get('OrnamentUV') or o.data.uv_layers.new(name='OrnamentUV')
 for item in layer.data:item.uv=(.125,.875)
def ss(t):
 t=max(0.,min(1.,t));return t*t*(3-2*t)
def profile(z,zs,vs):return smooth_profile(z,zs,vs)
def normalized(ws):
 ws={n:max(0,w) for n,w in ws.items() if w>1e-6};s=sum(ws.values());return {n:w/s for n,w in ws.items()}
# Derive the shared longitudinal skin field from the actual 2-series torso.
# Use the reference plate's own skin, including its controlled shoulder blend.
# Adjacent panels and chasing share this field rather than separate seam weights.
ref=REFS['knight'];nodes=[100,106,114,122,130];skin_nodes=[]
ref_vertices=[blendco(p) for p in ref['positions']]
ref_triangles=[tuple(f) for f in ref['triangles'] if all(abs(ref_vertices[i].x)<24 and 97<ref_vertices[i].z<157 for i in f)]
ref_tree=BVHTree.FromPolygons(ref_vertices,ref_triangles,all_triangles=True)
ref_rows=[{ref['bones'][bi]['name']:w for bi,w in row} for row in ref['weights']]
def reference_skin(p):
 hit,n,idx,d=ref_tree.find_nearest(p);ids=ref_triangles[idx];a,b,c=[ref_vertices[i] for i in ids]
 ab=b-a;ac=c-a;ap=hit-a;aa=ab.dot(ab);bb=ab.dot(ac);cc=ac.dot(ac);den=aa*cc-bb*bb
 if abs(den)<1e-12:coeff=[1,0,0]
 else:
  v=(cc*ap.dot(ab)-bb*ap.dot(ac))/den;q=(aa*ap.dot(ac)-bb*ap.dot(ab))/den;coeff=[max(0,1-v-q),max(0,v),max(0,q)]
 ws={}
 for i,t in zip(ids,coeff):
  for name,value in ref_rows[i].items():ws[name]=ws.get(name,0)+value*t
 return normalized(ws)
for z in nodes:
 ws={};total=0
 for p,row in zip(ref['positions'],ref['weights']):
  if abs(p[0])>16 or abs(p[2]-z)>5:continue
  k=math.exp(-((p[2]-z)/2.5)**2)
  for bi,w in row:
   n=ref['bones'][bi]['name']
   if n not in ['pelvis','spine_01','spine_02','spine_03','spine_04']:n='spine_04'
   ws[n]=ws.get(n,0)+k*w
  total+=k
 skin_nodes.append(normalized(ws))
def torso_skin(p):
 return reference_skin(p)
report['torso_reference_skin']={'method':'One continuous barycentric field from the unchanged Chest2 surface; no Body-derived muscle skin or independently painted back seam weights','height_nodes_cm':nodes,'reference_spine_summary':skin_nodes}
def upper_front_delta(p):
 return Vector((0,-p.y*.25*ss((p.z-135)/17)*ss(-p.y/7),0))
front_terms=['breastplate','breast swept shoulder','front neckline','plackart','silver chase edge']
for o in PARTS['knight']:
 if not any(n in o.name.lower() for n in front_terms):continue
 for v in o.data.vertices:v.co+=upper_front_delta(v.co)
 replace_weights(o,[torso_skin(v.co) for v in o.data.vertices]);finish(o,0,0);report['changed'].append(o.name)
breast=next(o for o in PARTS['knight'] if 'swept keeled breastplate' in o.name)
fronttree,fronttris=bvh(breast)
# One continuous posterior/lateral shell eliminates vertical inter-plate seams.
old_back=[o for o in PARTS['knight'] if 'sculpted dorsal overlap' in o.name or 'fitted continuous side plate' in o.name]
oldtrees=[bvh(o)[0] for o in old_back]
for o in list(PARTS['knight']):
 if 'dorsal overlap seated gold facing' in o.name:remove(o)
back_decor=[]
for o in PARTS['knight']:
 if o in old_back:continue
 if any(n in o.name.lower() for n in ['dorsal','back neckline','lower continued axillary']):back_decor.append(o)
 elif o.name.startswith('Peened rivet'):
  c=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
  if 100<c.z<150 and c.y>0 and min(t.find_nearest(c)[3] for t in oldtrees)<.7:back_decor.append(o)
for o in old_back:remove(o)
# Smooth structural sections retain Chest2's silhouette while omitting its
# separate belt/lame steps; these must not become duplicate bands in our shell.
back_knots=[99.9,106,114,122,130,138,145,153]
back_angles=np.linspace(-2.20,2.20,193)
back_sections=np.zeros((len(back_knots),len(back_angles)))
for j,z in enumerate(back_knots):
 for i,theta in enumerate(back_angles):
  d=Vector((math.sin(theta),math.cos(theta),0));samples=[]
  for dz in [-.65,0,.65]:
   for extra in [0,-1,1,-2,2,-3,3,-5,5]:
    h=ref_tree.ray_cast(Vector((0,0,z+dz+extra))+d*60,-d,60)[0]
    if h is not None:break
   if h is not None:samples.append(h.dot(d))
  assert samples,('Chest2 profile unavailable',theta,z)
  back_sections[j,i]=float(np.median(samples))
# Angular fairing removes tiny reference ornaments, retaining broad forged
# scapular planes and the inward lumbar curve instead of replacing it by a dome.
for _ in range(10):back_sections[:,1:-1]=(back_sections[:,:-2]+2*back_sections[:,1:-1]+back_sections[:,2:])/4
def back_top(theta):
 t=abs(theta)
 return profile(t,[0,.50,.80,1.03,1.25,1.50,1.75,2.12],[152.5,151.8,149.0,136.0,129.0,127.0,129.0,139.0])
def back_point(theta,z):
 # Sample the actual Chest2 triangles. This preserves the scapular planes,
 # lumbar inset and turned flank instead of rounding the whole back into an
 # ellipse. Only sub-centimetre forged-wall clearance is added.
 d=Vector((math.sin(theta),math.cos(theta),0))
 radii=[float(np.interp(theta,back_angles,row)) for row in back_sections]
 p=Vector((0,0,z))+d*(profile(z,back_knots,radii)+.35)
 # At the front edge, tuck the shell inside the existing breastplate. The
 # broad blend keeps its tangent continuous around the flank.
 t=ss((abs(theta)-1.68)/.44)
 if t:
  h=fronttree.ray_cast(Vector((0,0,z))+d*60,-d,60)[0]
  if h:
   q=h-d*.12;p=p.lerp(q,t)
 return p
nu,nv=144,92;vs=[];ws=[];uv=[]
for j in range(nv+1):
 for i in range(nu+1):
  th=-2.12+4.24*i/nu;z=99.9+(back_top(th)-99.9)*j/nv;p=back_point(th,z)
  vs.append(ueco(p));ws.append(torso_skin(p));uv.append((i/nu*2.2,j/nv*2))
fs=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
back=mesh('knight','Paladin43 continuous anatomical back and flank cuirass',vs,fs,0,weights=ws,thick=.28,bevel=0,uv=uv);neutral_uv(back)
back.data.normals_split_custom_set_from_vertices([v.normal[:] for v in back.data.vertices])
# Bevel interpolation can extrapolate skin values on closely spaced reference
# ridges. Sample the finished wall as well so every generated vertex is valid.
replace_weights(back,[torso_skin(v.co) for v in back.data.vertices])
report['new'].append(back.name);bt,bf=bvh(back)
# Retain the established silver/gold chasing and reseat it onto the new shell.
# A common skin field keeps the decoration bonded during animation.
for o in back_decor:
 for v in o.data.vertices:
  p=v.co.copy();d=Vector((p.x,p.y,0)).normalized();origin=Vector((0,0,p.z))+d*70
  hits=[t.ray_cast(origin,-d,70)[0] for t in oldtrees];hits=[h for h in hits if h is not None]
  old=max(hits,key=lambda h:Vector((h.x,h.y,0)).length) if hits else p
  lift=max(-.12,min(.8,(p-old).dot(d)))
  h,n,idx,dist=bt.ray_cast(origin,-d,70)
  if h is None:h,n,idx,dist=bt.find_nearest(p)
  if n.dot(d)<0:n=-n
  v.co=h+n*(lift+.025)
 replace_weights(o,[normalized(transfer(back,v.co,bt,bf)) for v in o.data.vertices]);finish(o,0,0);report['changed'].append(o.name)
# Side fastening belongs to the same steel shell, not the upper-arm skin.
for o in PARTS['knight']:
 if 'recessed side fastening' in o.name or (o.name.startswith('Peened rivet') and all(106<v.co.z<121 and abs(v.co.x)>17 for v in o.data.vertices)):
  replace_weights(o,[torso_skin(v.co) for v in o.data.vertices])
# Fit the cloth to BOTH unchanged trouser sets in the mannequin bind.
lining=next(o for o in PARTS['pants'] if 'runtime-fitted pants lining' in o.name);lt,lf=bvh(lining)
p1=json.loads((P/'ReferenceBasis/pants1_rest.json').read_text());src={b['name']:b for b in p1['bones']};dst={b['name']:b for b in REFS['knight']['bones']}
trans={n:matrix(b['world'])@matrix(src[n]['world']).inverted() for n,b in dst.items() if n in src}
p1points=[]
for raw,row in zip(p1['positions'],p1['weights']):
 q=Vector();total=0
 for bi,w in row:
  b=p1['bones'][bi]
  while b['name'] not in trans and b['parent']>=0:b=p1['bones'][b['parent']]
  q+=(trans[b['name']]@Vector(raw))*w;total+=w
 p1points.append(blendco(q/total))
p1tree=BVHTree.FromPolygons(p1points,p1['triangles'],all_triangles=True)
def skirt_cage(p):
 q=p.copy();t=max(0,min(1,(104.8-p.z)/17.0));q.z=110.2-26.4*t
 q.x*=1.06-.18*ss((q.z-96.5)/9.0)
 h1=p1tree.ray_cast(Vector((q.x,60,q.z)),Vector((0,-1,0)),100)[0]
 h3=lt.ray_cast(Vector((q.x,60,q.z)),Vector((0,-1,0)),100)[0]
 # Fit the complete contour, without flattening existing cloth folds.
 envelope=max([h.y for h in [h1,h3] if h is not None]+[q.y-1.0])
 q.y=max(q.y,envelope+.90)
 if q.z>100:
  h=bt.ray_cast(Vector((q.x,60,q.z)),Vector((0,-1,0)),100)[0]
  if h is not None:
   # Tuck the hidden waistband under the cuirass, retaining the 1-series
   # trouser clearance. Its exposed lower drape keeps its original breadth.
   floor=max([r.y+.35 for r in [h1,h3] if r is not None]+[-100])
   q.y=max(floor,min(q.y,h.y-.45))
 return q
apron=next(o for o in PARTS['knight'] if 'continuous white cloth rear skirt' in o.name)
at,af=bvh(apron)
for o in [apron]+[o for o in PARTS['knight'] if 'rear skirt' in o.name and o!=apron]:
 for v in o.data.vertices:
  old=v.co.copy()
  if o==apron:v.co=skirt_cage(old)
  else:
   hit,n,idx,dist=at.find_nearest(old);v.co=skirt_cage(hit)+(old-hit)
 rows=[]
 for v in o.data.vertices:
  ws=transfer(lining,v.co,lt,lf);t=ss((v.co.z-102)/6);upper=torso_skin(v.co)
  rows.append(normalized({n:ws.get(n,0)*(1-t)+upper.get(n,0)*t for n in set(ws)|set(upper)}))
 replace_weights(o,rows);finish(o,0,0);report['changed'].append(o.name)
report['rear_skirt']={'visible_hem_extension_cm':4.0,'hidden_waist_overlap_cm':5.4,'fit_sources':['unchanged pants1','unchanged pants3 lining'],'body_hidden':False}
# Replace the segmented posterior lames with complete, welded thigh shells.
remove_terms=['hamstring guard','broad cuisse fastening band','cuisse band stitched welt','cuisse riveted strap anchor','lateral gold strap buckle','gold buckle prong']
for o in list(PARTS['pants']):
 if any(t in o.name for t in remove_terms):remove(o)
newgold=[]
for sign,side in [(1,'l'),(-1,'r')]:
 front=next(o for o in PARTS['pants'] if o.name==side+' White Knight front cuisse shell');ft,ff=bvh(front)
 same_tris=[f for f in lf if all(lining.data.vertices[i].co.x*sign>0 for i in f)]
 legtree=BVHTree.FromPolygons([v.co for v in lining.data.vertices],same_tris,all_triangles=True)
 def center(z):
  section=[v.co for v in lining.data.vertices if v.co.x*sign>0 and abs(v.co.z-z)<2.2]
  if len(section)<4:section=[v.co for v in lining.data.vertices if v.co.x*sign>0 and abs(v.co.z-z)<5]
  return Vector(((min(p.x for p in section)+max(p.x for p in section))/2,(min(p.y for p in section)+max(p.y for p in section))/2,z))
 zs=np.linspace(51,90,100);centers=np.array([tuple(center(z)) for z in zs])
 for axis in [0,1]:centers[:,axis]=np.polyval(np.polyfit((zs-70)/20,centers[:,axis],2),(zs-70)/20)
 def cen(z):return Vector((float(np.interp(z,zs,centers[:,0])),float(np.interp(z,zs,centers[:,1])),z))
 # Fit smooth radial sections instead of reproducing each low-poly lining
 # facet. A uniform allowance preserves clearance without reintroducing ridges.
 na=160;radial=np.zeros((len(zs),na))
 for j,z in enumerate(zs):
  c=cen(z)
  for i in range(na):
   th=2*math.pi*i/na;d=Vector((sign*math.sin(th),math.cos(th),0))
   h=legtree.ray_cast(c+d*45,-d,45)[0]
   if h is None:h=legtree.find_nearest(c+d*10)[0]
   radial[j,i]=(h-c).dot(d)
 # Low-order longitudinal and angular fit suppresses both vertical facets and
 # horizontal muscle/triangulation ridges. No global maximum-error inflation:
 # one crotch outlier must not enlarge the entire thigh by several centimetres.
 smooth=np.zeros_like(radial)
 for i in range(na):smooth[:,i]=np.polyval(np.polyfit((zs-70)/20,radial[:,i],3),(zs-70)/20)
 fft=np.fft.rfft(smooth,axis=1);fft[:,6:]=0;smooth=np.fft.irfft(fft,n=na,axis=1)
 allowance=.85
 def smooth_radius(th,z):
  a=(th%(2*math.pi))*na/(2*math.pi);i=int(a);t=a-i
  return float(np.interp(z,zs,smooth[:,i%na]*(1-t)+smooth[:,(i+1)%na]*t))+allowance
 def thigh_skin(p):
  sampled=transfer(lining,p,legtree,same_tris)
  sampled={n:w for n,w in sampled.items() if not n.endswith('_'+('r' if side=='l' else 'l'))}
  blend=.88*ss((p.z-54)/15)
  return normalized({n:sampled.get(n,0)*blend+(1-blend if n=='thigh_'+side else 0) for n in set(sampled)|{'thigh_'+side}})
 def cuisse(theta,v):
  frontness=(1-math.cos(theta))/2
  bottom=64.5-13.1*frontness;top=min(84.6+5.1*frontness,89.7-10.0*ss(max(0,-math.sin(theta))/.5))
  z=bottom+(top-bottom)*v;c=cen(z);d=Vector((sign*math.sin(theta),math.cos(theta),0))
  r=smooth_radius(theta,z)
  fh=ft.ray_cast(c+d*45,-d,45)[0]
  if fh is not None:
   t=ss((-math.cos(theta)+.12)/.65);r=max(r,(fh-c).dot(d)*t+r*(1-t))
  return c+d*r
 nu,nv=128,68;vs=[];ws=[];uv=[]
 for j in range(nv+1):
  for i in range(nu):
   th=2*math.pi*i/nu
   p=cuisse(th,j/nv);vs.append(ueco(p));ws.append(thigh_skin(p));uv.append((i/nu*2,j/nv*1.5))
 fs=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv) for i in range(nu)]
 if sign<0:fs=[tuple(reversed(f)) for f in fs]
 ob=mesh('pants','Paladin43 '+side+' continuous wraparound cuisse',vs,fs,0,weights=ws,thick=.25,bevel=0,uv=uv);neutral_uv(ob);report['new'].append(ob.name)
 ob.data.normals_split_custom_set_from_vertices([v.normal[:] for v in ob.data.vertices])
 ct,cf=bvh(ob)
 # Reseat existing diagonal front overlays, their edges and nearby rivets.
 for deco in list(PARTS['pants']):
  if deco in [front,ob] or 'lining' in deco.name:continue
  selected=('oblique cuisse' in deco.name or 'diagonal cuisse' in deco.name or 'cuisse rolled lip' in deco.name or deco.name.startswith('Peened rivet'))
  if not selected:continue
  avg=sum((v.co for v in deco.data.vertices),Vector())/len(deco.data.vertices)
  if avg.x*sign<=0 or avg.z<53:continue
  for v in deco.data.vertices:
   p=v.co.copy();c=cen(p.z);d=Vector((p.x-c.x,p.y-c.y,0)).normalized();origin=c+d*50
   old=ft.ray_cast(origin,-d,50)[0];h,n,idx,dist=ct.ray_cast(origin,-d,50)
   if h is None:h,n,idx,dist=ct.find_nearest(p)
   lift=max(.035,min(.8,(p-old).dot(d))) if old else .09
   if n.dot(d)<0:n=-n
   v.co=h+n*lift
  replace_weights(deco,[thigh_skin(v.co) for v in deco.data.vertices]);finish(deco,0,0);report['changed'].append(deco.name)
 remove(front)
 # Sculpted paired gold sweeps and a shallow embossed central keel: generous
 # silver fields, clear paladin ornament, no stacked rear flap construction.
 cx=cen(75).x
 for s in [-1,1]:
  path=curve([(cx+s*6.2,0,81.5),(cx+s*5.0,0,74.0),(cx+s*.6,0,69.1)],64)
  deco=ribbon('43 '+side+' posterior cuisse gilt sweep '+str(s),ob,path,.65,False);deco.name=deco.name.replace('Paladin38 ','Paladin43 ')
  report['new'].append(deco.name)
 # Gold rolled top and the articulated, upward curved back-of-knee opening.
 for end in [0,1]:
  path=[ueco(cuisse(2*math.pi*i/128,end)) for i in range(129)]
  edge=tube('pants','Paladin43 '+side+' cuisse '+('upper' if end else 'knee flexion')+' gilt rim',path,.11,1,'thigh_'+side,8)
  replace_weights(edge,[thigh_skin(v.co) for v in edge.data.vertices]);neutral_uv(edge);report['new'].append(edge.name)
 # Soft relief, visible as alternating light and shade along the rear crown.
 pts=[];uv=[];ws=[];nu2,nv2=60,8
 for i in range(nu2+1):
  z=70.2+11.0*i/nu2;taper=math.sin(math.pi*i/nu2)**.6
  for j in range(nv2+1):
   x=cx+(2*j/nv2-1)*.7*taper
   h,n,idx,dist=ct.ray_cast(Vector((x,50,z)),Vector((0,-1,0)),100);assert h
   if n.y<0:n=-n
   p=h+n*(.03+.20*(1-abs(2*j/nv2-1))*taper)
   pts.append(ueco(p));ws.append(thigh_skin(p));uv.append((i/nu2,j/nv2))
 faces=[(i*(nv2+1)+j,(i+1)*(nv2+1)+j,(i+1)*(nv2+1)+j+1,i*(nv2+1)+j+1) for i in range(nu2) for j in range(nv2)]
 keel=mesh('pants','Paladin43 '+side+' posterior forged spear relief',pts,faces,0,weights=ws,thick=.045,bevel=0,uv=uv);neutral_uv(keel);report['new'].append(keel.name)
report['cuisses']={'closed_circumference':True,'single_side_skin_only':True,'rear_knee_opening_bind_z_cm':64.5,'posterior_extension_cm':2.4,'radial_section_smoothing':True,'new_wall_thickness_cm':.25,'lining_preserved':True}
# Final cloth fitting deliberately follows the finished, reduced cuisses.
# Preserve the hidden waistband and the 4 cm longer hem; the exposed drape
# clears both the unchanged 1-series trousers and the new 3-series steel.
cloth_tree,cloth_faces=bvh(apron)
cuisses=[bvh(o)[0] for o in PARTS['pants'] if 'continuous wraparound cuisse' in o.name]
def finished_cloth_point(p):
 q=p.copy()
 if p.z>=99.5:return q
 hits=[t.ray_cast(Vector((p.x,60,p.z)),Vector((0,-1,0)),100)[0] for t in cuisses]
 hits=[h for h in hits if h is not None]
 if hits:q.y=max(q.y,max(h.y for h in hits)+.55)
 return q
for ob in [apron]+[o for o in PARTS['knight'] if 'rear skirt' in o.name and o!=apron]:
 for v in ob.data.vertices:
  old=v.co.copy()
  if ob==apron:v.co=finished_cloth_point(old)
  else:
   h,n,i,dist=cloth_tree.find_nearest(old);v.co=finished_cloth_point(h)+(old-h)
 finish(ob,0,0)
report['rear_skirt']['final_fit_after_thigh_resize']=True
report['rear_skirt']['outer_cuisse_clearance_cm']=.55
report['surface_finish']={'back':'one fair Chest2-derived shell, no copied waist belt or lame steps','removed_horizontal_overlap_facings':True,'thigh':'cubic longitudinal / five-harmonic section fit','thigh_radial_allowance_cm':.85}
assert all(digest(bpy.data.objects[n])==h for n,h in protected.items())
report['finished_wall_skin_repairs']=[]
for part in ['knight','pants']:
 for ob in PARTS[part]:
  invalid=[v.index for v in ob.data.vertices if any(g.weight<0 for g in v.groups) or abs(sum(g.weight for g in v.groups)-1)>.002]
  if not invalid:continue
  rows=[{ob.vertex_groups[g.group].name:g.weight for g in v.groups} for v in ob.data.vertices]
  for i in invalid:
   p=ob.data.vertices[i].co
   rows[i]=torso_skin(p) if part=='knight' else normalized(transfer(lining,p,lt,lf))
  replace_weights(ob,rows)
  report['finished_wall_skin_repairs'].append({'object':ob.name,'vertices':len(invalid)})
print('FINISHED_WALL_SKIN',report['finished_wall_skin_repairs'],flush=True)
assert all(all(g.weight>=0 for g in v.groups) and abs(sum(g.weight for g in v.groups)-1)<.002 for p in ['knight','pants'] for o in PARTS[p] for v in o.data.vertices)
sc['paladin_reference_fit_43']=1;sc['white_knight_revision']='white_knight_paladin_43'
bpy.context.preferences.filepaths.save_version=0
output=backup.parent/'Draft';output.mkdir(parents=True,exist_ok=True)
for name in ['knight03_model_stats.json','white_export_optimization_report.json','optimize_white_export.py']:
 shutil.copy2(P/name,output/name)
P=output
tmp=P/'Knight03_Construction.next.blend';bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True);os.replace(tmp,P/'Knight03_Construction.blend')
export(['knight','pants'])
(P/'paladin_reference_fit_revision.json').write_text(json.dumps(report,indent=2))
print('REFERENCE FIT 43 COMPLETE')
