"""Photo-inspired ornate lion shield. Unreal centimetres, face +Y, top +Z.
Rear grip and forearm strap retain measured Shield 1 coordinates and atlas UVs.
"""
import bpy,bmesh,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
W=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
parts=[];mats=[]
for name,col,metal,rough in [('LionFace',(.43,.25,.085),1,.42),('GildedFittings',(.48,.30,.075),1,.35),('ReferenceBacking',(.17,.10,.048),0,.75)]:
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*col,1)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;mats.append(m)
height=np.load(W/'shield4_macro_height.npy');HH,WW=height.shape
ref=json.loads((W/'Shield_ReferenceGeometry.json').read_text())['1'][0]
components=json.loads((W/'Shield_ReferenceComponents.json').read_text())['1']
rv=np.array(ref['vertices']);rn=np.array(ref['normals']);ru=np.array(ref['uv']);rt=np.array(ref['triangles']).reshape(-1,3)
body_ids=set(components[0]['ids'])
rear_tri=[tri for tri in rt if int(tri[0]) in body_ids and rn[tri,1].mean()<-.4]
def backing_uv(x,z):
 q=np.array([x*.62,z*.70]);best=None;bestdist=1e20
 for tri in rear_tri:
  v=rv[tri][:,[0,2]];A=np.column_stack((v[1]-v[0],v[2]-v[0]))
  if abs(np.linalg.det(A))<1e-7:continue
  b,c=np.linalg.solve(A,q-v[0]);weights=np.array([1-b-c,b,c]);weights=np.maximum(weights,0);weights/=weights.sum()
  distance=np.linalg.norm(weights@v-q)
  if distance<bestdist:bestdist=distance;best=weights@ru[tri]
  if distance<1e-5:break
 assert best is not None
 return float(best[0]),float(1-best[1])
def relief(x,z):
 u=x/68+.5;v=(z-1)/106+.5
 if not (0<=u<=1 and 0<=v<=1):return 0.
 px=u*(WW-1);py=(1-v)*(HH-1);i=min(WW-2,int(px));j=min(HH-2,int(py));a=px-i;b=py-j
 return float((1-a)*(1-b)*height[j,i]+a*(1-b)*height[j,i+1]+(1-a)*b*height[j+1,i]+a*b*height[j+1,i+1])
def surface(x,z):return 1.05+3.7*max(0,1-(x/34)**2)*(1-.18*(z/54)**2)
def mesh(name,vs,fs,mat=0,uvs=None,smooth=True,color=(1,1,1,1)):
 me=bpy.data.meshes.new(name);me.from_pydata([(x,-y,z) for x,y,z in vs],[],fs);me.update()
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 for m in mats:me.materials.append(m)
 me.color_attributes.new(name='FittingTint',type='FLOAT_COLOR',domain='CORNER');me.uv_layers.new(name='UVMap')
 for p in me.polygons:
  p.material_index=mat;p.use_smooth=smooth
  for li in p.loop_indices:
   vi=me.loops[li].vertex_index;x,y,z=vs[vi]
   me.uv_layers['UVMap'].data[li].uv=uvs[vi] if uvs is not None else ((x/68+.5),(z-1)/106+.5)
   me.color_attributes['FittingTint'].data[li].color=color
 parts.append(ob);return ob
def bevel(ob,width=.12,segments=2):
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 mod=ob.modifiers.new('Finished edges','BEVEL');mod.width=width;mod.segments=segments;bpy.ops.object.modifier_apply(modifier=mod.name)
 return ob
# Cross sections define the broad shoulders, straight top, curved sides and pointed foot.
def width(z):
 if z>45:return max(.12,32*math.sqrt(max(0,1-((z-45)/7)**2)))
 return max(.12,32*max(0,1-((45-z)/97)**2.9)**.70)
# Regular sculpt grid preserves the raised mane and the smooth surrounding plate.
NX=160;NZ=256;vs=[];fs=[]
for j in range(NZ+1):
 z=-52+104*j/NZ;half=width(z)
 for i in range(NX+1):
  x=half*(2*i/NX-1);vs.append((x,surface(x,z)+relief(x,z),z))
for j in range(NZ):
 for i in range(NX):
  a=j*(NX+1)+i;fs.append((a,a+1,a+NX+2,a+NX+1))
front=mesh('Sculpted lion and chased bronze face',vs,fs)
bpy.context.view_layer.objects.active=front;front.select_set(True)
tri=front.modifiers.new('Triangulate relief','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tri.name)
# Keep the regular sculpt grid: collapse decimation bridges raised mane tips
# to distant background points and creates broad false dents in the bronze.
# Back plate carries the original shield's grip and its existing worn metal finish.
vs=[];fs=[];uvs=[];BX=16;BZ=40
for j in range(BZ+1):
 z=-52+104*j/BZ
 for i in range(BX+1):
  x=width(z)*(2*i/BX-1);vs.append((x,surface(x,z)-2.35,z))
  # Transfer the original back-face UV field to retain its physical detail density.
  uvs.append(backing_uv(x,z))
for j in range(BZ):
 for i in range(BX):
  a=j*(BX+1)+i;fs.append((a+BX+1,a+BX+2,a+1,a))
back=mesh('Curved metal backing',vs,fs,2,uvs)
# Ordered outer contour with uniform arclength; exactly seated rim and inner fillet.
contour=[]
for j in range(513):
 z=52-104*j/512;contour.append((width(z),z))
for j in range(1,513):
 z=-52+104*j/512;contour.append((-width(z),z))
def band(name,scale0,scale1,lift0,lift1,backside=False):
 vv=[]
 for scale,lift in ((scale0,lift0),(scale1,lift1)):
  for x,z in contour:
   x*=scale;z*=scale;vv.append((x,surface(x,z)+lift,z))
 n=len(contour);ff=[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
 ob=mesh(name,vv,ff,1,smooth=True)
 ob['surface_side']='wall' if scale0==scale1 else ('back' if lift0<0 else 'front')
 return ob
band('Outer rolled brass lip',1,.974,.20,.31)
band('Wide dark rim bed',.974,.91,.31,.16).data.materials[1]=mats[0]
band('Inner fine brass fillet',.889,.875,.23,.23)
band('Rear brass lip',1,.972,-2.40,-2.49)
# Exterior wall, closed all around.
band('Solid edge wall',1,1,.20,-2.35)
# Outer arclength rivets: silver domes with a small brass seat.
def sphere(name,x,y,z,scale,mat=1,col=(1,1,1,1),segments=16,rings=8):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,radius=1,location=(x,-y,z));ob=bpy.context.object;ob.name=name;ob.scale=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for m in mats:ob.data.materials.append(m)
 for p in ob.data.polygons:p.material_index=mat;p.use_smooth=True
 co=ob.data.color_attributes.new(name='FittingTint',type='FLOAT_COLOR',domain='CORNER')
 for c in co.data:c.color=col
 parts.append(ob);return ob
def sample_loop(spacing):
 pts=np.array(contour+[contour[0]]);d=np.linalg.norm(np.diff(pts,axis=0),axis=1);cum=np.r_[0,np.cumsum(d)]
 total=cum[-1];count=round(total/spacing)
 for t in np.linspace(0,total,count,endpoint=False):
  j=min(len(d)-1,np.searchsorted(cum,t,side='right')-1);a=(t-cum[j])/d[j];yield tuple(pts[j]*(1-a)+pts[j+1]*a)
# Three stepped cast bosses reproduce the reference's shoulder and foot studs.
for x,z in ((-25.0,38.0),(25.0,38.0),(0.0,-43.0)):
 vv=[];nn=48
 profile=[(0,.61),(.65,.64),(.98,.50),(1.13,.22),(1.32,.17),(1.45,.44),(1.69,.46),(1.90,.19),(2.12,.12)]
 for r,h in profile:
  for j in range(nn):
   ang=2*math.pi*j/nn;xx=x+r*math.cos(ang);zz=z+r*math.sin(ang)
   vv.append((xx,surface(xx,zz)+h,zz))
 ff=[(i*nn+j,i*nn+(j+1)%nn,(i+1)*nn+(j+1)%nn,(i+1)*nn+j) for i in range(len(profile)-1) for j in range(nn)]
 ob=mesh('Stepped bronze heraldic stud',vv,ff,1,smooth=True)
 for poly in ob.data.polygons:
  if poly.normal.y>0:poly.flip()
# Exact existing rear hardware geometry preserves grip position, thickness and UVs.
for index,component in enumerate(components[1:]):
 ids=component['ids'];mapping={old:i for i,old in enumerate(ids)};ff=[]
 for a,b,c in np.array(ref['triangles']).reshape(-1,3):
  if int(a) in mapping:ff.append(tuple(mapping[int(t)] for t in (a,b,c)))
 ob=mesh('Original grip and strap '+str(index),[ref['vertices'][i] for i in ids],ff,2,[(ref['uv'][i][0],1-ref['uv'][i][1]) for i in ids])
 for poly in ob.data.polygons:
  expected=Vector((0,0,0))
  for vi in poly.vertices:
   n=ref['normals'][ids[vi]];expected+=Vector((n[0],-n[1],n[2]))
  if poly.normal.dot(expected)<0:poly.flip()
# Fitted backing pads bridge the brackets to the curved board without moving the grip.
for x,z in ((-11.1,28),(11.1,28),(-11.2,3.5),(11.2,3.5),(-11.2,12.5),(11.2,12.5)):
 y0=.95 if z==28 else 1.25;y1=surface(x,z)-2.2
 if y1>y0:
  bpy.ops.mesh.primitive_cube_add(size=1,location=(x,-(y0+y1)/2,z));ob=bpy.context.object;ob.name='Fitted rear bracket pad';ob.scale=(2.1,y1-y0,2.4);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  for m in mats:ob.data.materials.append(m)
  for p in ob.data.polygons:p.material_index=1
  parts.append(ob);bevel(ob,.16,2)
# Consolidate to a single editable mesh with three material slots.
front['surface_side']='front';back['surface_side']='back'
for ob in parts:
 side=ob.get('surface_side')
 if not side:continue
 for poly in ob.data.polygons:
  if side=='front' and poly.normal.y>0:poly.flip()
  elif side=='back' and poly.normal.y<0:poly.flip()
  elif side=='wall':
   center=sum((ob.data.vertices[i].co for i in poly.vertices),Vector())/len(poly.vertices)
   if poly.normal.dot(Vector((center.x,0,center.z)))<0:poly.flip()
bpy.ops.object.select_all(action='DESELECT')
for ob in parts:ob.select_set(True)
bpy.context.view_layer.objects.active=front;bpy.ops.object.join();o=bpy.context.object;o.name='SM_Shield_4'
mapping={i:[m.name for m in mats].index(m.name) for i,m in enumerate(o.data.materials)}
for p in o.data.polygons:p.material_index=mapping[p.material_index]
while len(o.data.materials)>len(mats):o.data.materials.pop(index=len(o.data.materials)-1)
bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# Preserve explicit front/back and source-hardware winding: open relief surfaces
# must not be blindly reoriented by an automatic closed-volume normal operation.
# Open front/back surfaces need explicit known outward normal orientation.
for p in o.data.polygons:
 if p.material_index==0 and p.normal.y>0:p.flip()
tri=o.modifiers.new('Final triangles','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tri.name)
bm=bmesh.new();bm.from_mesh(o.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-9],context='FACES_ONLY')
bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bm.to_mesh(o.data);bm.free()
# Re-establish the exact planar relief parameterization after collapse/interpolation.
for p in o.data.polygons:
 if p.material_index==0:
  for li in p.loop_indices:
   v=o.data.vertices[o.data.loops[li].vertex_index].co
   o.data.uv_layers['UVMap'].data[li].uv=(v.x/68+.5,(v.z-1)/106+.5)
# Independent lightmap UVs; production UV0 remains unaltered.
o.data.uv_layers.new(name='LightmapUV');o.data.uv_layers.active_index=1
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.005);bpy.ops.object.mode_set(mode='OBJECT');o.data.uv_layers.active_index=0
# Use the continuous sculpt surface's derivative instead of averaging the large
# reduced background triangles with a high neighbouring mane tip.
custom=[tuple(n.vector) for n in o.data.corner_normals]
for poly in o.data.polygons:
 if poly.material_index!=0:continue
 for li in poly.loop_indices:
  v=o.data.vertices[o.data.loops[li].vertex_index].co;x,z=v.x,v.z;h=.10
  dx=((surface(x+h,z)+relief(x+h,z))-(surface(x-h,z)+relief(x-h,z)))/(2*h)
  dz=((surface(x,z+h)+relief(x,z+h))-(surface(x,z-h)+relief(x,z-h)))/(2*h)
  custom[li]=tuple(Vector((-dx,-1,-dz)).normalized())
o.data.normals_split_custom_set(custom)
stats={'vertices':len(o.data.vertices),'triangles':len(o.data.polygons),'front_axis':'+Y','grip_reference':'SM_Shield_1 unchanged coordinates and UV','materials':[m.name for m in mats],'bounds_cm':[[min(v.co.x for v in o.data.vertices),max(v.co.x for v in o.data.vertices)],[min(-v.co.y for v in o.data.vertices),max(-v.co.y for v in o.data.vertices)],[min(v.co.z for v in o.data.vertices),max(v.co.z for v in o.data.vertices)]]}
(W/'shield4_model_stats.json').write_text(json.dumps(stats,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(W/'SM_Shield_4.blend'))
bpy.ops.export_scene.fbx(filepath=str(W/'SM_Shield_4.fbx'),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False,colors_type='LINEAR')
print('SHIELD4_BUILT',json.dumps(stats))
