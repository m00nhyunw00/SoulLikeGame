"""Straight double-edged arming sword, photo reference; Unreal centimetres, +Y blade.
Grip pivot/oval and guard seat follow measured SM_Sword_1. Total length fits Sword 2/3 range.
"""
import bpy,math,json
from pathlib import Path
W=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
parts=[];mats=[]
for name,col,metal,rough in [('BladeSteel',(.53,.54,.55),1,.34),('HonedEdge',(.62,.63,.64),1,.25),('Brass',(.43,.31,.11),1,.34),('BlackLeather',(.023,.025,.026),0,.75)]:
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;mats.append(m)
def mesh(name,vs,fs,mat=0,indices=None,smooth=False):
 me=bpy.data.meshes.new(name);me.from_pydata([(x,-y,z) for x,y,z in vs],[],fs);me.update()
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 for m in mats:me.materials.append(m)
 for i,p in enumerate(me.polygons):p.material_index=indices[i] if indices else mat;p.use_smooth=smooth
 parts.append(ob);return ob
def bevel(ob,width=.06,segments=3):
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 m=ob.modifiers.new('Forged edge finishing','BEVEL');m.width=width;m.segments=segments;bpy.ops.object.modifier_apply(modifier=m.name)
 m=ob.modifiers.new('Planar fitting normals','WEIGHTED_NORMAL');m.keep_sharp=True;bpy.ops.object.modifier_apply(modifier=m.name)
 return ob
def oval(theta,rx,rz):return rx*math.cos(theta),rz*math.sin(theta)
def lathe(name,rings,mat,segments=32):
 vs=[]
 for y,rx,rz in rings:
  for j in range(segments):
   x,z=oval(j*2*math.pi/segments,rx,rz);vs.append((x,y,z))
 fs=[(i*segments+j,i*segments+(j+1)%segments,(i+1)*segments+(j+1)%segments,(i+1)*segments+j) for i in range(len(rings)-1) for j in range(segments)]
 fs.extend([tuple(reversed(range(segments))),tuple((len(rings)-1)*segments+j for j in range(segments))])
 return mesh(name,vs,fs,mat,smooth=True)
def plate(name,outline,z0,z1,mat=2):
 N=len(outline);vs=[(x,y,z) for z in (z0,z1) for x,y in outline]
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 return mesh(name,vs,fs,mat)
# Straight symmetric lenticular/hexagonal blade with two distinct narrow honed edges.
sections=[(16.3,4.85,.45),(20,4.8,.445),(40,4.5,.42),(65,4.15,.385),(90,3.80,.345),(108,3.42,.30),(114,2.65,.245),(119,1.40,.16),(122.8,.06,.018)]
profile=[(-.5,.025),(-.37,.64),(-.18,1),(.18,1),(.37,.64),(.5,.025),(.5,-.025),(.37,-.64),(.18,-1),(-.18,-1),(-.37,-.64),(-.5,-.025)]
vs=[(x*width,y,z*thick) for y,width,thick in sections for x,z in profile];fs=[];idx=[];N=len(profile)
for i in range(len(sections)-1):
 for j in range(N):
  fs.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j));idx.append(1 if j in (0,4,5,6,10,11) else 0)
fs.extend([tuple(reversed(range(N))),tuple((len(sections)-1)*N+j for j in range(N))]);idx.extend([0,1])
blade=mesh('Straight double edged blade',vs,fs,indices=idx)
# Compact pierced brass guard; stepped quillons sweep gently toward the blade.
right=[(0,13.05),(1.65,13.05),(2.8,13.8),(4.9,12.35),(6.8,11.45),(7.2,12.15),(6.75,16.0),(6.20,17.0),(5.45,16.65),(5.1,14.75),(3.3,15.25),(1.6,17.3),(0,17.55)]
outline=right+[(-x,y) for x,y in reversed(right[1:-1])]
guard=plate('Pierced brass crossguard',outline,-.94,.94)
# Correct outward normals before booleans; cut actual holes through both quillons.
bpy.context.view_layer.objects.active=guard;guard.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
for side in (-1,1):
 bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.46,depth=5,location=(side*6.1,-15.05,0));cut=bpy.context.object
 bpy.context.view_layer.objects.active=guard
 mod=guard.modifiers.new('Quillon pierced eye','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut;bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.data.objects.remove(cut,do_unlink=True)
bevel(guard,.16,3)
# Flush silver centre button, bronze rim, small langets seated against the blade faces.
for side in (-1,1):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=(0,-15.3,side*1.02))
 o=bpy.context.object;o.name='Guard centre steel inset';o.scale=(.93,.93,.12);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mats[0]);parts.append(o)
 for poly in o.data.polygons:poly.use_smooth=True
 langet=[(-.64,17.25),(.64,17.25),(.47,26),(.23,31.5),(0,34),(-.23,31.5),(-.47,26)]
 bevel(plate('Fitted brass langet',langet,side*.407,side*.475),.035,2)
# Oval leather grip: same palm centre and thickness as Sword 1; restrained wrap seams.
rings=[]
for i in range(13):
 y=-11.65+i*24.6/12;t=i/12;radius=1.76+.08*math.sin(t*math.pi)-.10*(1-t)
 rings.append((y,radius,radius*.705))
grip=lathe('Black leather grip',rings,3,24)
# Fine raised winding edge, seated in the leather; no oversized ropes.
points=[];turns=11.5
for j in range(278):
 t=j/277;y=-11.45+t*23.8;angle=turns*2*math.pi*t
 rad=1.76+.08*math.sin(t*math.pi)-.10*(1-t)
 x,z=oval(angle,rad+.022,rad*.705+.022);points.append((x,-y,z))
curve=bpy.data.curves.new('Leather winding seam','CURVE');curve.dimensions='3D';curve.bevel_depth=.027;curve.bevel_resolution=0
sp=curve.splines.new('POLY');sp.points.add(len(points)-1)
for p,c in zip(sp.points,points):p.co=(*c,1)
o=bpy.data.objects.new('Leather winding seam',curve);bpy.context.collection.objects.link(o);curve.materials.append(mats[3])
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');parts.append(bpy.context.object)
bevel(lathe('Guard grip collar',[(11.8,1.89,1.37),(13.18,1.89,1.37)],2),.06,2)
bevel(lathe('Pommel neck',[(-13.2,1.58,1.25),(-11.60,1.71,1.28)],2),.055,2)
# Rounded brass wheel pommel, matching the reference's circular cap.
pommel=lathe('Round brass pommel',[(-17.0,.12,.12),(-16.8,1.24,1.24),(-16.25,2.3,2.3),(-15.45,2.82,2.82),(-14.6,2.98,2.98),(-13.75,2.72,2.72),(-13.1,1.95,1.95),(-12.85,1.50,1.50)],2,48)
bevel(pommel,.025,2)
# UV islands sample existing Sword PBR atlas regions, with consistent detail scale.
for ob in parts:
 uv=ob.data.uv_layers.new(name='UVMap')
 for p in ob.data.polygons:
  for li in p.loop_indices:
   v=ob.data.vertices[ob.data.loops[li].vertex_index].co
   if ob==blade:u=(v.x+2.6)/5.2;vv=(-v.y-16)/108
   elif 'leather' in ob.name.lower() or 'winding' in ob.name.lower():u=(math.atan2(v.z,v.x)/(2*math.pi))%1;vv=(-v.y+12)/9
   else:u=(v.x+8)/16;vv=(-v.y+18)/55
   uv.data[li].uv=(.025+.95*u,.025+.95*vv)
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=blade;bpy.ops.object.join();o=bpy.context.object;o.name='SM_Sword_5'
# Consolidate duplicate slots before final export.
mapping={i:[m.name for m in mats].index(m.name) for i,m in enumerate(o.data.materials)}
for p in o.data.polygons:p.material_index=mapping[p.material_index]
while len(o.data.materials)>len(mats):o.data.materials.pop(index=len(o.data.materials)-1)
bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
tri=o.modifiers.new('Triangulate','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tri.name)
stats={'vertices':len(o.data.vertices),'triangles':len(o.data.polygons),'blade_axis':'+Y','cutting_edges':['+X','-X'],'grip_interval':[-11.65,12.95],'tip_y':122.8,'materials':[m.name for m in mats],'unreal_bounds':[[min(v.co.x for v in o.data.vertices),max(v.co.x for v in o.data.vertices)],[min(-v.co.y for v in o.data.vertices),max(-v.co.y for v in o.data.vertices)],[min(v.co.z for v in o.data.vertices),max(v.co.z for v in o.data.vertices)]]}
(W/'sword5_model_stats.json').write_text(json.dumps(stats,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(W/'SM_Sword_5.blend'))
bpy.ops.export_scene.fbx(filepath=str(W/'SM_Sword_5.fbx'),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
print('ARMING_SWORD_BUILT',json.dumps(stats))
