"""Closed knight armet. Centimetres; UE +Y forward, Z up, body reference pose.
Static version has a local origin at head reference height. The skeletal conversion
restores that offset and uses the player's unmodified MetaHuman reference bones.
"""
import bpy,bmesh,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent
R=P.parents[2]
W=R/'Saved/AssetEditSessions/20261012_HelmetTorsoColor'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
parts=[];mats=[]
for n,c,r in [('Steel',(.19,.185,.172),.43),('Trim',(.34,.25,.12),.4),('Recess',(.035,.03,.026),.74),('Liner',(.026,.018,.012),.87)]:
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Metallic'].default_value=0 if n=='Liner' else 1;bs.inputs['Roughness'].default_value=r;mats.append(m)

def activate(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def finish(o,thick=0,bevel=.065,smooth=True):
 activate(o)
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
 if thick:
  center=Vector((0,-1,161.8))
  score=sum(f.calc_area()*f.normal.dot(f.calc_center_median()-center) for f in bm.faces)
  if score<0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
 bm.to_mesh(o.data);bm.free()
 if thick:
  mod=o.modifiers.new('Actual plate wall','SOLIDIFY');mod.thickness=thick;mod.offset=-1;mod.use_even_offset=True;mod.material_offset=2 if len(o.data.materials)>2 else 0;bpy.ops.object.modifier_apply(modifier=mod.name)
 if bevel:
  mod=o.modifiers.new('Worked plate edges','BEVEL');mod.width=bevel;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.5;bpy.ops.object.modifier_apply(modifier=mod.name)
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
 for f in o.data.polygons:f.use_smooth=smooth
 if smooth:
  mod=o.modifiers.new('Weighted panel normals','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=30;bpy.ops.object.modifier_apply(modifier=mod.name)
 return o
def mesh(name,vs,fs,mat=0,thick=0,bevel=.065,uvs=None):
 me=bpy.data.meshes.new(name);me.from_pydata([(x,-y,z) for x,y,z in vs],[],fs);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
 for m in mats:me.materials.append(m)
 me.uv_layers.new(name='UVMap')
 for f in me.polygons:
  f.material_index=mat
  for li in f.loop_indices:
   v=me.vertices[me.loops[li].vertex_index].co
   me.uv_layers[0].data[li].uv=uvs[me.loops[li].vertex_index] if uvs else ((v.x+20)/40,(v.z-145)/40)
 # Boundary distance survives import as wear data, including the real vent apertures.
 edge_count={}
 for face in fs:
  for a,b in zip(face,face[1:]+face[:1]):
   key=tuple(sorted((a,b)));edge_count[key]=edge_count.get(key,0)+1
 ids=set(v for e,n in edge_count.items() if n==1 for v in e)
 tree=KDTree(max(1,len(ids)))
 for n,vi in enumerate(ids):tree.insert(me.vertices[vi].co,n)
 tree.balance()
 col=me.color_attributes.new(name='Wear',type='FLOAT_COLOR',domain='POINT')
 for vi,v in enumerate(me.vertices):
  dist=tree.find(v.co)[2] if ids else 99
  wear=max(0,1-dist/.65)**1.3 if mat==0 else .35 if mat==1 else 0
  col.data[vi].color=(wear,0,0,1)
 parts.append(o);return finish(o,thick,bevel)

def shell(theta,phi,delta=0):
 s=math.sin(phi);c=math.cos(theta);a=abs(theta)
 ry=13.65 if c>=0 else 12.3
 # Broad forged ribs are part of the crown surface, not floating wire ornaments.
 ribs=0
 if .32<a<3.05:
  gate=math.sin(math.pi*(a-.32)/(3.05-.32))**.65
  for k in range(3):
   center=.47+k*.235+.28*math.sin((a-.32)/(3.05-.32)*math.pi)
   ribs+=gate*(.12*math.exp(-((phi-center)/.045)**2)-.13*math.exp(-((phi-center-.065)/.030)**2))
 d=delta+ribs
 x=(11.65+d)*math.sin(theta)*s
 y=1+(ry+d)*c*s
 z=161.8+(13.7+d)*math.cos(phi)
 # Two gently bevelled forehead planes meet at a restrained central arris.
 # The shaping fades out before the side hinges and never touches the rear.
 def smooth(t):
  t=max(0,min(1,t));return t*t*(3-2*t)
 gate=smooth((c-.25)/.75)*smooth((phi-.60)/.55)
 plane=16.25-.32*abs(x)-.63*(z-162.70)+delta*.85
 y+=(plane-y)*gate*.88
 return (x,y,z)
def low(theta):
 a=abs(math.atan2(math.sin(theta),math.cos(theta)))
 if a<1.05:return 162.70+.72*(a/1.05)**2
 if a<1.65:return 163.42-10.87*((a-1.05)/.6)
 return 152.55-1.2*(a-1.65)/(math.pi-1.65)
def phi_end(theta):return math.acos((low(theta)-161.8)/13.7)

# Continuous crown and rear skull with a shaped opening for the visor.
nu=144;nv=60;vs=[];uv=[]
for j in range(nv+1):
 for i in range(nu+1):
  th=-math.pi+2*math.pi*i/nu;ph=.018+(phi_end(th)-.018)*j/nv
  vs.append(shell(th,ph));uv.append((i/nu*3.7,j/nv*2.1))
fs=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
fs.append(tuple(range(nu,-1,-1)))
cap=mesh('Forged crown and closed rear',vs,fs,0,.38,.075,uv)

def visor(u,v,delta=0):
 th=(u*2-1)*1.42;a=abs(u*2-1)
 z0=147.5+9.4*a**1.02
 z1=162.12+1.35*a*a
 z=z0+(z1-z0)*v
 old_ry=12.35+3.25*math.sin(v*math.pi*.83)
 planar_ry=12.35+3.45*v+.30*math.sin(math.pi*v)
 ry=old_ry+(planar_ry-old_ry)*(1-a*a)
 # Broad cheek planes, a clear centre fold, and a straight sloping profile.
 # Keep both side attachment points and the slit height in their original place.
 ax=abs(math.sin(th))/math.sin(1.42)
 old_fac=.83*math.cos(th)+.17*(1-abs(math.sin(th)))
 planar_fac=1-ax/3 if ax<=.6 else .8-(ax-.6)*1.6879
 fac=old_fac+(planar_fac-old_fac)*.72
 keel=.75*(1-a)*math.sin(math.pi*v)
 return ((11.95+delta)*math.sin(th),1+(ry+delta)*fac+keel,z)
nu=160;nv=64;vs=[];uv=[]
for j in range(nv+1):
 for i in range(nu+1):vs.append(visor(i/nu,j/nv));uv.append((i/nu*2.0,j/nv*.78))
holes=[]
# Two rows of ten rectangular breaths, cut through the real plate wall.
for row,halfheight in [(.42,.080),(.73,.063)]:
 for center in [.185,.255,.325,.395,.465,.535,.605,.675,.745,.815]:holes.append((center-.023,center+.023,row-halfheight,row+halfheight))
fs=[]
for j in range(nv):
 for i in range(nu):
  u=(i+.5)/nu;v=(j+.5)/nv
  if any(a<=u<=b and c<=v<=d for a,b,c,d in holes):continue
  fs.append((j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i))
mask=mesh('Pierced closed face visor',vs,fs,0,.42,.075,uv)
backing_vs=[visor(i/80,j/32,-.72) for j in range(33) for i in range(81)]
backing_fs=[(j*81+i,j*81+i+1,(j+1)*81+i+1,(j+1)*81+i) for j in range(32) for i in range(80)]
mesh('Recessed dark visor lining',backing_vs,backing_fs,3,.08,0)

def band(name,points,width=.26,height=.13,mat=1):
 # Flattened, integral rolled edging with a rounded rectangular cross-section.
 vs=[];N=len(points);ring=8
 for i,p in enumerate(points):
  p=Vector(p);t=(Vector(points[min(N-1,i+1)])-Vector(points[max(0,i-1)])).normalized()
  normal=Vector((p.x,p.y-1,max(0,p.z-161.8)*.25)).normalized()
  b=t.cross(normal).normalized();normal=b.cross(t).normalized()
  taper=max(.08,math.sin(math.pi*i/(N-1))**.4) if 'fluting' in name else 1
  for j in range(ring):
   a=2*math.pi*j/ring;q=p+b*(math.cos(a)*width*taper)+normal*(math.sin(a)*height*taper);vs.append(tuple(q))
 fs=[(i*ring+j,i*ring+(j+1)%ring,(i+1)*ring+(j+1)%ring,(i+1)*ring+j) for i in range(N-1) for j in range(ring)]
 fs += [tuple(range(ring-1,-1,-1)),tuple((N-1)*ring+j for j in range(ring))]
 return mesh(name,vs,fs,mat,0,.02,[(sum((Vector(points[k])-Vector(points[k-1])).length for k in range(1,i+1))/20,j/ring*math.pi*(width+height)/20) for i in range(N) for j in range(ring)])

band('Visor upper rolled lip',[visor(i/100,1,.04) for i in range(101)],.16,.10)
band('Visor chin rolled lip',[visor(i/100,0,.04) for i in range(101)],.19,.11)
for u in [0,1]:band('Visor cheek border',[visor(u,i/50,.025) for i in range(51)],.16,.10)
band('Crown opening rim',[shell(t,phi_end(t),.035) for t in [-math.pi+2*math.pi*i/220 for i in range(221)]],.14,.095)

# Brow plate echoes the angular chevron and low overhanging forehead in the reference.
vs=[];uv=[];nx=80;ny=10
for j in range(ny+1):
 for i in range(nx+1):
  u=i/nx;t=(2*u-1)*1.22;p0=phi_end(t)
  a=abs(2*u-1)
  knots=[(0,.58),(.20,.52),(.48,.51),(.70,.42),(1,.25)]
  span=next(((aa,bb,cc,dd) for (aa,bb),(cc,dd) in zip(knots,knots[1:]) if aa<=a<=cc),(0,.52,1,.25))
  aa,bb,cc,dd=span;p1=p0-(bb+(dd-bb)*(a-aa)/(cc-aa))
  p=shell(t,p0+(p1-p0)*j/ny,.24)
  vs.append(p);uv.append((u*1.8,j/ny*.48))
fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
mesh('Raised angular brow plate',vs,fs,0,.22,.07,uv)
band('Brow chevron upper bevel',[vs[ny*(nx+1)+i] for i in range(nx+1)],.14,.095)

# Low, broad median forging, with thin brass-bound shoulders of the ridge.
ps=[]
for i in range(120):
 a=-.72+2.35*i/119;t=0 if a<0 else math.pi;ph=abs(a)
 p=shell(t,ph,.04);ps.append((p[0],p[1],p[2]+.10*math.sin(math.pi*i/119)))
band('Low crest central forging',ps,.46,.18,0)
for side in [-1,1]:
 band('Crest fine bound edge',[(x+side*.39,y,z-.015) for x,y,z in ps],.075,.045,1)

# Overlapping nape plates continue the shell naturally on the unseen rear.
for k in range(3):
 vs=[];uv=[];nx=64;ny=4
 for j in range(ny+1):
  for i in range(nx+1):
   t=1.57+math.pi*i/nx;z=157.4-k*2.4-j/ny*2.55
   rx=10.95+.18*k;ry=11.4+.25*k
   vs.append((rx*math.sin(t),1+ry*math.cos(t),z+.65*abs(math.sin(t))));uv.append((i/nx*1.9,j/ny*.145))
 fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
 mesh('Overlapping nape lame '+str(k),vs,fs,0,.25,.06,uv)
 band('Nape rolled edge '+str(k),vs[ny*(nx+1):],.18,.11)

def sphere(name,loc,scale,mat=1):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=(loc[0],-loc[1],loc[2]));o=bpy.context.object;o.name=name;o.scale=scale;activate(o);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for m in mats:o.data.materials.append(m)
 for f in o.data.polygons:f.material_index=mat
 parts.append(o);return finish(o,0,.01)
# Visor arms physically overlap the skull plate around a shared pivot axis.
# No separate protruding latch/lever: requested by the user.
for side in [-1,1]:
 pivot=(side*11.90,3.22,162.62)
 sphere('Visor integrated hinge ear',pivot,(.20,.83,.83),0)
 sphere('Flush brass pivot washer',(side*12.035,3.22,162.62),(.115,.59,.59),1)
 sphere('Pivot inset steel face',(side*12.12,3.22,162.62),(.06,.37,.37),0)
 sphere('Pivot centre peened rivet',(side*12.16,3.22,162.62),(.085,.17,.17),1)
 for y,z in [(-4.2,156.7),(-8.4,153.8)]:
  x=side*(10.9*math.sqrt(max(.05,1-((y-1)/12.2)**2)))
  sphere('Nape fastening rivet',(x,y,z),(.16,.16,.16),1)

# Dark leather lining is inset; it does not replace or hide any face geometry.
# A small top-side lining strip gives the slit an appropriately dark interior.
ps=[visor(i/80,.985,-.60) for i in range(81)]
band('Inset visor padded upper edge',ps,.17,.12,3)

# Inset padding remains inside the plate; the actual Face and neck stay visible.
vs=[];fs=[];nu=64;nv=24
for j in range(nv+1):
 ph=.025+(2.60-.025)*j/nv
 for i in range(nu+1):
  th=2*math.pi*i/nu;vs.append((9.5*math.sin(ph)*math.sin(th),1+11.7*math.sin(ph)*math.cos(th),162+12.0*math.cos(ph)))
fs=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
fs.append(tuple(range(nu,-1,-1)))
mesh('Closed dark padded hood',vs,fs,3,.10,0)
# Keep the actual Face neck visible. No artificial collar covers the exposed skin.

bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'Helmet_01_Construction.blend'))

# One material-indexed mesh, consistent normals, UVs and a practical static origin.
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=cap;bpy.ops.object.join();o=bpy.context.object;o.name='SM_helmet_01'
# User prefers a close, natural helmet silhouette; keep Face visible and hide Hair.
# Scale the finished plate construction, not the character or its reference bones.
for vertex in o.data.vertices:
 vertex.co.x*=.88;vertex.co.y=-(1+(-vertex.co.y-1)*.88);vertex.co.z=162.5+(vertex.co.z-162.5)*.90
mapping={i:[m.name for m in mats].index(m.name) for i,m in enumerate(o.data.materials)}
for f in o.data.polygons:f.material_index=mapping[f.material_index]
while len(o.data.materials)>len(mats):o.data.materials.pop(index=len(o.data.materials)-1)
bpy.context.scene.cursor.location=(0,0,155.79383344454413);bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
o.location=(0,0,0)
activate(o)
tri=o.modifiers.new('Deterministic triangles','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tri.name)
# Remove unused vertices left inside vent apertures.
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free()
dec=o.modifiers.new('Game mesh reduction','DECIMATE');dec.ratio=.25;dec.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=dec.name)
# Keep continuous design UVs on the large plates. Repair only the new thickness walls.
uvlayer=o.data.uv_layers[0]
for f in o.data.polygons:
 ids=list(f.loop_indices);uvs=[uvlayer.data[i].uv.copy() for i in ids]
 a,b,c=uvs
 det=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))
 if det<1e-7:
  a,b,c=[o.data.vertices[o.data.loops[i].vertex_index].co.copy() for i in ids]
  axis=(b-a).normalized();normal=(b-a).cross(c-a).normalized();other=normal.cross(axis)
  for i,v in zip(ids,[a,b,c]):uvlayer.data[i].uv=(.2+(v-a).dot(axis)/12,.2+(v-a).dot(other)/12)
weighted=o.modifiers.new('Final weighted normals','WEIGHTED_NORMAL');weighted.keep_sharp=True;bpy.ops.object.modifier_apply(modifier=weighted.name)
stats={'name':o.name,'vertices':len(o.data.vertices),'triangles':len(o.data.polygons),'materials':[m.name for m in mats],'static_to_skeletal_translation':[0,0,155.79383344454413],'bounds_static_cm':[[min(v.co[i] for v in o.data.vertices),max(v.co[i] for v in o.data.vertices)] for i in range(3)],'vent_apertures':20,'plate_thickness_cm':.38,'skeleton_source':'SKM_Nasim_BodyMesh','rigid_bone':'head','lower_lining_bones':['head','neck_01'],'revision':'Planar forehead and visor, swept V-shaped cheek/chin, preserved rear construction and flush hinges; intermediate torso/shoulder steel with original brass trim and wear', 'fit_policy':'Natural silhouette; Face visible, Hair hidden. No artificial neck collar.'}
(P/'helmet01_model_stats.json').write_text(json.dumps(stats,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'SM_helmet_01.blend'))
bpy.ops.export_scene.fbx(filepath=str(P/'SM_helmet_01.fbx'),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
print('HELMET_BUILT',json.dumps(stats))
