"""Symmetric ornate sword in cm: +Y blade, original oval grip centered at origin."""
import bpy,bmesh,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
W=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
parts=[];mats=[]
for name,color in [('EngravedSteel',(.32,.34,.36)),('ChasedBrass',(.27,.16,.065))]:
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Metallic'].default_value=1;bs.inputs['Roughness'].default_value=.48;mats.append(m)
fields={k:np.load(W/(k+'6_sculpt.npy')) for k in ['blade','guard','grip','pommel']}
macros={k:np.load(W/(k+'6_macro.npy')) for k in fields};layout=json.loads((W/'sword6_sculpt_layout.json').read_text())
def sample(a,u,v):
 h,w=a.shape;xx=max(0,min(w-1.00001,u*(w-1)));yy=max(0,min(h-1.00001,v*(h-1)))
 i=int(xx);j=int(yy);tx=xx-i;ty=yy-j
 return float((1-tx)*(1-ty)*a[j,i]+tx*(1-ty)*a[j,i+1]+(1-tx)*ty*a[j+1,i]+tx*ty*a[j+1,i+1])
def atlas(name,u,v):
 x0,y0,x1,y1=layout['regions'][name];N=layout['atlas_size'];return ((x0+u*(x1-x0))/N,1-(y0+v*(y1-y0))/N)
def mesh(name,vs,fs,uvs,colors,mat=1):
 me=bpy.data.meshes.new(name);me.from_pydata([(x,-y,z) for x,y,z in vs],[],fs);me.update()
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 for m in mats:me.materials.append(m)
 me.uv_layers.new(name='UVMap');me.color_attributes.new(name='SurfaceMask',type='FLOAT_COLOR',domain='CORNER')
 uv=me.uv_layers['UVMap'];co=me.color_attributes['SurfaceMask']
 for p in me.polygons:
  p.material_index=mat;p.use_smooth=True
  for li in p.loop_indices:
   vi=me.loops[li].vertex_index;uv.data[li].uv=uvs[vi];co.data[li].color=colors[vi]
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();parts.append(ob);return ob
def solid_from_field(name,width,y0,length,nx,ny,depth):
 a=fields[name];g=macros[name];threshold=.085;vv=[];edges=[];lookup={}
 def add(q):
  key=(round(q[0],6),round(q[1],6))
  if key not in lookup:lookup[key]=len(vv);vv.append(Vector(((q[0]-.5)*width,y0+q[1]*length)))
  return lookup[key]
 grid=np.array([[sample(a,i/nx,j/ny) for i in range(nx+1)] for j in range(ny+1)])
 for j in range(ny):
  for i in range(nx):
   q=[(i/nx,j/ny),((i+1)/nx,j/ny),((i+1)/nx,(j+1)/ny),(i/nx,(j+1)/ny)]
   vals=[grid[j,i],grid[j,i+1],grid[j+1,i+1],grid[j+1,i]];cross=[]
   for k in range(4):
    nxt=(k+1)%4
    if (vals[k]>threshold)!=(vals[nxt]>threshold):
     t=(threshold-vals[k])/(vals[nxt]-vals[k]);cross.append((q[k][0]+(q[nxt][0]-q[k][0])*t,q[k][1]+(q[nxt][1]-q[k][1])*t))
   for k in range(0,len(cross)-1,2):edges.append((add(cross[k]),add(cross[k+1])))
 for j in range(1,ny):
  for i in range(1,nx):
   if grid[j,i]>threshold:add((i/nx,j/ny))
 points,_,faces,_,_,_=delaunay_2d_cdt(vv,edges,[],0,.00002,False)
 faces=[f for f in faces if sample(a,sum(points[k].x for k in f)/len(f)/width+.5,(sum(points[k].y for k in f)/len(f)-y0)/length)>threshold]
 # Split disconnected face fans at a contour pinch before giving it thickness.
 # Each cast surface then closes independently instead of sharing a four-face wall.
 points=list(points);faces=[list(f) for f in faces];incident=[[] for _ in points]
 for fi,f in enumerate(faces):
  for k in f:incident[k].append(fi)
 for k,ids in enumerate(incident):
  neighbours={};pending=set(ids);fans=[]
  for fi in ids:
   f=faces[fi];at=f.index(k)
   for other in (f[at-1],f[(at+1)%len(f)]):neighbours.setdefault(other,[]).append(fi)
  adjacency={fi:set() for fi in ids}
  for edgefaces in neighbours.values():
   for fi in edgefaces:adjacency[fi].update(edgefaces)
  while pending:
   stack=[pending.pop()];fan=[]
   while stack:
    fi=stack.pop();fan.append(fi)
    for nextface in adjacency[fi]&pending:pending.remove(nextface);stack.append(nextface)
   fans.append(fan)
  for fan in fans[1:]:
   replacement=len(points);points.append(points[k].copy())
   for fi in fan:faces[fi]=[replacement if q==k else q for q in faces[fi]]
 vs=[];uv=[];cols=[]
 for side in [1,-1]:
  for p in points:
   u=p.x/width+.5;v=(p.y-y0)/length;h=sample(g,u,v);thick=.12+.20*min(1,max(0,(h-threshold)/.18))+depth*h
   vs.append((p.x,p.y,side*thick));uv.append(atlas(name,u,v));cols.append((h,0,1,1))
 n=len(points);ff=[tuple(f) for f in faces]+[tuple(n+k for k in reversed(f)) for f in faces];counts={}
 for f in faces:
  for j,k in enumerate(f):
   key=tuple(sorted((k,f[(j+1)%len(f)])));counts[key]=counts.get(key,0)+1
 for (a0,b0),count in counts.items():
  if count==1:ff.append((a0,b0,b0+n,a0+n))
 return mesh('Solid carved '+name,vs,ff,uv,cols)
# Exact mirrored silhouette: three matching hooked pairs and a long tapered point.
profile=json.loads((W/'sword6_blade_profile.json').read_text())
half=profile['half_outline_cm']
raw=[Vector(p) for p in half]+[Vector((-x,y)) for x,y in reversed(half[:-1])]
sharp=[Vector(p) for p in profile['sharp_points_cm']];boundary=[]
for i,p in enumerate(raw):
 prev=raw[i-1];nxt=raw[(i+1)%len(raw)]
 if any((p-q).length<.01 for q in sharp):arc=[p]
 else:
  r=min(.42,(p-prev).length*.20,(nxt-p).length*.20);a=p+(prev-p).normalized()*r;b=p+(nxt-p).normalized()*r
  arc=[Vector((1-t)**2*a+2*(1-t)*t*p+t*t*b) for t in np.linspace(0,1,5)]
 for q in arc:
  if boundary:
   last=boundary[-1];steps=max(1,math.ceil((q-last).length/.30));boundary.extend(last+(q-last)*j/steps for j in range(1,steps))
  boundary.append(q)
last=boundary[-1];first=boundary[0];steps=math.ceil((first-last).length/.30);boundary.extend(last+(first-last)*j/steps for j in range(1,steps))
if sum(p.cross(boundary[(i+1)%len(boundary)]) for i,p in enumerate(boundary))<0:boundary.reverse()
ba=np.array(boundary);bb=np.roll(ba,-1,axis=0);delta=bb-ba;den=np.maximum(np.sum(delta*delta,axis=1),1e-9)
def inside(q):
 x,y=q;yes=False
 for a,b in zip(ba,bb):
  if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:yes=not yes
 return yes
def dist(q):
 t=np.clip(np.sum((np.array(q)-ba)*delta,axis=1)/den,0,1);return float(np.min(np.linalg.norm(ba+t[:,None]*delta-np.array(q),axis=1)))
def width_at(y):
 hits=[]
 for a,b in zip(ba,bb):
  if (a[1]<=y<b[1]) or (b[1]<=y<a[1]):hits.append(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]))
 return max([abs(q) for q in hits]+[.03])
coords=list(boundary)
for x in np.arange(-7.2,7.201,.32):
 for y in np.arange(21.16,126,.32):
  q=Vector((float(x),float(y)))
  if inside(q):coords.append(q)
for i,p in enumerate(boundary):
 d=(boundary[(i+1)%len(boundary)]-boundary[i-1]).normalized();normal=Vector((-d.y,d.x))
 for inset in [.22,.55,.82]:
  q=p+normal*inset
  if inside(q):coords.append(q)
points,_,faces,_,_,_=delaunay_2d_cdt(coords,[],[list(range(len(boundary)))],1,.00002,False)
vs=[];uv=[];cols=[]
for side in [1,-1]:
 for p in points:
  d=dist(p);edge=1-min(1,d/.66);v=(p.y-21)/105
  # Planar scrollwork covers both the central blade and every projecting wing.
  u=.5+p.x/15;g=sample(macros['blade'],u,1-v)
  h=.027+(.47-.19*v)*min(1,d/.66)+.055*g*(1-edge);vs.append((p.x,p.y,side*h));uv.append((u,v));cols.append((edge,0,0,1))
n=len(points);fs=[tuple(f) for f in faces]+[tuple(n+k for k in reversed(f)) for f in faces];counts={}
for f in faces:
 for i,a in enumerate(f):
  key=tuple(sorted((a,f[(i+1)%len(f)])));counts[key]=counts.get(key,0)+1
for (a,b),count in counts.items():
 if count==1:fs.append((a,b,b+n,a+n))
blade=mesh('Symmetric silver hooked blade',vs,fs,uv,cols,0)
solid_from_field('guard',36,8,18,250,125,.60)
# Original palm interval and oval grip section; shallow carving on front and back.
nr=160;ns=64;vs=[];uv=[];cols=[]
for i in range(nr+1):
 t=i/nr;y=-12+24.75*t
 for j in range(ns):
  a=2*math.pi*j/ns;u=.5+.5*math.cos(a);g=sample(macros['grip'],u,t);rx=1.70+.04*math.sin(math.pi*t)+.06*g;rz=1.17+.04*math.sin(math.pi*t)+.08*g
  vs.append((rx*math.cos(a),y,rz*math.sin(a)));uv.append(atlas('grip',u,t));cols.append((g,0,1,1))
fs=[(i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j) for i in range(nr) for j in range(ns)];fs+=[tuple(range(ns-1,-1,-1)),tuple(nr*ns+j for j in range(ns))]
mesh('Chased acanthus oval grip',vs,fs,uv,cols)
def lathe(name,rings,n=56):
 vs=[];uv=[];colors=[]
 for y,rx,rz,wear in rings:
  for j in range(n):
   a=2*math.pi*j/n;vs.append((rx*math.cos(a),y,rz*math.sin(a)));uv.append((.05,.05));colors.append((wear,0,0,1))
 fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rings)-1) for j in range(n)];fs+=[tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+j for j in range(n))]
 return mesh(name,vs,fs,uv,colors)
for y in [-12.5,12.25]:
 lathe('Profiled bronze collar',[(y-.25,1.70,1.20,.3),(y-.15,1.90,1.37,.8),(y+.03,1.94,1.40,.9),(y+.20,1.86,1.34,.35),(y+.67,1.86,1.34,.45),(y+.82,1.94,1.40,.9),(y+1.0,1.90,1.37,.8),(y+1.1,1.70,1.20,.3)])
 for j in range(24):
  a=2*math.pi*j/24;bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=4,radius=.13,location=(1.89*math.cos(a),-(y+.43),1.37*math.sin(a)));ob=bpy.context.object;ob.name='Integral collar beading'
  for m in mats:ob.data.materials.append(m)
  for p in ob.data.polygons:p.material_index=1;p.use_smooth=True
  ob.data.uv_layers.new(name='UVMap');co=ob.data.color_attributes.new(name='SurfaceMask',type='FLOAT_COLOR',domain='CORNER')
  for cc in co.data:cc.color=(.8,0,0,1)
  parts.append(ob)
solid_from_field('pommel',8,-22,10.1,104,140,.45)
bpy.ops.object.select_all(action='DESELECT')
for ob in parts:ob.select_set(True)
bpy.context.view_layer.objects.active=blade;bpy.ops.object.join();o=bpy.context.object;o.name='SM_Sword_6'
mapping={i:[m.name for m in mats].index(m.name) for i,m in enumerate(o.data.materials)}
for p in o.data.polygons:p.material_index=mapping[p.material_index]
while len(o.data.materials)>len(mats):o.data.materials.pop(index=len(o.data.materials)-1)
bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
tr=o.modifiers.new('Export triangles','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tr.name)
for layer in list(o.data.uv_layers):
 if layer.name!='UVMap':o.data.uv_layers.remove(layer)
o.data.uv_layers.new(name='LightmapUV');o.data.uv_layers.active_index=1
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.003);bpy.ops.object.mode_set(mode='OBJECT');o.data.uv_layers.active_index=0;o.data.uv_layers['UVMap'].active_render=True
stats={'vertices':len(o.data.vertices),'triangles':len(o.data.polygons),'materials':[m.name for m in mats],'bilateral_design':True,'grip_interval_cm':[-12,12.75],'blade_tip_cm':[0,126,0],'bounds_cm':[[min(v.co.x for v in o.data.vertices),max(v.co.x for v in o.data.vertices)],[min(-v.co.y for v in o.data.vertices),max(-v.co.y for v in o.data.vertices)],[min(v.co.z for v in o.data.vertices),max(v.co.z for v in o.data.vertices)]]}
(W/'sword6_model_stats.json').write_text(json.dumps(stats,indent=2));bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(W/'SM_Sword_6.blend'))
bpy.ops.export_scene.fbx(filepath=str(W/'SM_Sword_6.fbx'),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,mesh_smooth_type='FACE',colors_type='LINEAR',add_leaf_bones=False,bake_anim=False)
print('SYMMETRIC_SWORD6_BUILT',json.dumps(stats))
