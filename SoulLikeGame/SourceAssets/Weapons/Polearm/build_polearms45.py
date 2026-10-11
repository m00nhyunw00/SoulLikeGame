"""Photo-inspired crescent partisan (4) and brass boss glaive (5).
Centimetres; original Polearm 1/2 pivot, +Z shaft, -X primary cutting side.
Both assets are authored at scale 1. The boss's component scaling is not baked in.
Run with Blender --background --python this_file.py -- --weapon 4 (or 5).
"""
import bpy,bmesh,math,json,sys
from pathlib import Path
from mathutils import Vector
W=Path(__file__).resolve().parent
NUMBER=int(sys.argv[sys.argv.index('--weapon')+1]) if '--weapon' in sys.argv else 4
assert NUMBER in (4,5)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
bpy.context.preferences.filepaths.save_version=0
parts=[]
palette=[('ForgedMetal',(.12,.15,.17) if NUMBER==4 else (.44,.29,.13),1,.38),('HonedEdge',(.65,.68,.70) if NUMBER==4 else (.73,.62,.42),1,.26),('Brass',(.42,.28,.11),1,.39),('Leather',(.028,.020,.016),0,.73),('Wood',(.04,.034,.027),0,.62),('Inlay',(.62,.43,.18) if NUMBER==4 else (.79,.65,.39),1,.31),('Recess',(.025,.031,.038),1,.47)]
mats=[]
for name,col,metal,rough in palette:
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;mats.append(m)

def finish_normals(ob,sharp=False):
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
 if sharp:
  for p in ob.data.polygons:p.use_smooth=True
  bpy.context.view_layer.objects.active=ob
  mod=ob.modifiers.new('Preserve forged facets','EDGE_SPLIT');mod.split_angle=math.radians(27);mod.use_edge_angle=True
  bpy.ops.object.modifier_apply(modifier=mod.name)

def mesh(name,vs,fs,mat=0,indices=None,smooth=False,closed=True):
 me=bpy.data.meshes.new(name);me.from_pydata([(x,-y,z) for x,y,z in vs],[],fs);me.update()
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 for m in mats:me.materials.append(m)
 for i,p in enumerate(me.polygons):p.material_index=indices[i] if indices else mat;p.use_smooth=smooth
 parts.append(ob)
 if closed:finish_normals(ob)
 return ob

def bevel(ob,width=.08,segments=3):
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 mod=ob.modifiers.new('Machined edge','BEVEL');mod.width=width;mod.segments=segments
 bpy.ops.object.modifier_apply(modifier=mod.name)
 mod=ob.modifiers.new('Face weighted normals','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=40;bpy.ops.object.modifier_apply(modifier=mod.name)
 return ob

def lathe(name,rings,mat=0,segments=40,ellipse=1):
 vs=[(r*math.cos(j*2*math.pi/segments),r*ellipse*math.sin(j*2*math.pi/segments),z) for z,r in rings for j in range(segments)]
 fs=[(i*segments+j,i*segments+(j+1)%segments,(i+1)*segments+(j+1)%segments,(i+1)*segments+j) for i in range(len(rings)-1) for j in range(segments)]
 fs.extend([tuple(reversed(range(segments))),tuple((len(rings)-1)*segments+j for j in range(segments))])
 return mesh(name,vs,fs,mat,smooth=True)

def interpolate(keys,z):
 for i in range(len(keys)-1):
  a,x=keys[i];b,y=keys[i+1]
  if a<=z<=b:
   t=(z-a)/(b-a);m0=(y-keys[max(0,i-1)][1])/(b-keys[max(0,i-1)][0]);m1=(keys[min(i+2,len(keys)-1)][1]-x)/(keys[min(i+2,len(keys)-1)][0]-a)
   return (2*t**3-3*t*t+1)*x+(t**3-2*t*t+t)*(b-a)*m0+(-2*t**3+3*t*t)*y+(t**3-t*t)*(b-a)*m1
 return keys[0][1] if z<keys[0][0] else keys[-1][1]

def path_curve(points,steps=8):
 out=[]
 for i in range(len(points)-1):
  a=Vector(points[max(0,i-1)]);b=Vector(points[i]);c=Vector(points[i+1]);d=Vector(points[min(i+2,len(points)-1)])
  for j in range(steps):
   t=j/steps;out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 out.append(Vector(points[-1]));return out

def inlay(name,points,height,width=.20,mat=5,underlay=False):
 # Thin flush bands, not round wires; conform to the blade's distal taper.
 if underlay:inlay(name+' dark chased channel',points,lambda z:height(z)-.016,width+.12,6)
 pts=path_curve(points);N=len(pts)
 for side in (-1,1):
  vs=[]
  for i,p in enumerate(pts):
   tangent=(pts[min(N-1,i+1)]-pts[max(0,i-1)]).normalized();perp=Vector((-tangent.y,tangent.x));fade=min(1,.08+min(i,N-1-i)/3)
   for sign in (-1,1):
    q=p+perp*(sign*width*fade);vs.append((q.x,side*(height(q.y)+.035),q.y))
  fs=[(i*2,i*2+1,i*2+3,i*2+2) for i in range(N-1)]
  ob=mesh(name,vs,fs,mat,closed=False)
  # Mirroring Unreal Y for FBX changes the desired Blender outward normal.
  for face in ob.data.polygons:
   if face.normal.y*(-side)<0:face.flip()

def plate(name,outline,half=1,mat=2,edge=.08):
 N=len(outline);vs=[(x,y,z) for y in (-half,half) for x,z in outline]
 fs=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 ob=mesh(name,vs,fs,mat)
 return bevel(ob,edge) if edge else ob

def blade(name,rows,half,cut_side=-1,double=False):
 # Ten-point closed cross-section: blunt spine, broad web, tapered honed edge.
 vs=[];fs=[];idx=[]
 for z,left,right in rows:
  width=max(.004,right-left);h=half(z);bw=min(1.30,width*.22);sw=min(.36,width*.12)
  if double:
   cross=[(left,.012),(left+bw,h*.60),(left+width*.48,h),(right-bw,h*.60),(right,.012)]
  elif cut_side<0:
   cross=[(left,.013),(left+.18*bw,h*.21),(left+bw,h),(right-sw,h),(right,h*.70)]
  else:
   cross=[(left,h*.70),(left+sw,h),(right-bw,h),(right-.18*bw,h*.21),(right,.013)]
  for x,y in cross+[(x,-y) for x,y in reversed(cross)]:vs.append((x,y,z))
 for i in range(len(rows)-1):
  for j in range(10):
   fs.append((i*10+j,i*10+(j+1)%10,(i+1)*10+(j+1)%10,(i+1)*10+j))
   idx.append(1 if (double and j in (0,3,4,5,8,9)) or (not double and j in ((0,1,7,8,9) if cut_side<0 else (2,3,4,5,6))) else 0)
 fs.extend([tuple(reversed(range(10))),tuple((len(rows)-1)*10+j for j in range(10))]);idx.extend([0,1])
 # Separate the ten longitudinal ground facets for normals. Smoothing across
 # their boundaries used to bend broad planar highlights into horizontal bands.
 split_vs=[];split_fs=[];split_m=[]
 for j in range(10):
  offset=len(split_vs)
  for i in range(len(rows)):
   split_vs.extend([vs[i*10+j],vs[i*10+(j+1)%10]])
  for i in range(len(rows)-1):
   split_fs.append((offset+2*i,offset+2*i+1,offset+2*i+3,offset+2*i+2));split_m.append(idx[i*10+j])
 for row_index in (0,len(rows)-1):
  offset=len(split_vs);split_vs.extend(vs[row_index*10:row_index*10+10])
  split_fs.append(tuple(range(offset,offset+10)));split_m.append(0)
 ob=mesh(name,split_vs,split_fs,indices=split_m,closed=False,smooth=True);ob['blade']=True
 for face in ob.data.polygons:
  if face.index>=len(split_fs)-2:
   face.use_smooth=False;desired=Vector((0,0,-1 if face.index==len(split_fs)-2 else 1))
  else:
   row_i=min(len(rows)-1,max(0,round((face.center.z-rows[0][0])/(rows[-1][0]-rows[0][0])*(len(rows)-1))))
   desired=Vector((face.center.x-(rows[row_i][1]+rows[row_i][2])/2,face.center.y,0))
  if face.normal.dot(desired)<0:face.flip()
 return ob

def rivet(x,z,height,radius=.23):
 for side in (-1,1):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=1,location=(x,-side*height,z));o=bpy.context.object;o.name='Seated peened rivet';o.scale=(radius,.10,radius)
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  for m in mats:o.data.materials.append(m)
  for p in o.data.polygons:p.material_index=1;p.use_smooth=True
  parts.append(o)

# Boss revision has its own reference-traced head, continuous metal haft and foot.
# Polearm 4 retains its original production path below without any geometry change.
if NUMBER==5:
 boss_script=W/'rebuild_boss_polearm5.py'
 exec(compile(boss_script.read_text(),str(boss_script),'exec'),globals(),globals())

else:
 # Measured original Polearm 2: radius 1.78 cm, grip sleeves at -59.5..-17.4 and 30..43.8.
 rear_shortening=8 if NUMBER==5 else 0
 lathe('Dark ash shaft',[(-103+rear_shortening,1.78),(46,1.78)],4)
 for z0,z1 in [(-59.5,-17.4),(30,43.8)]:
  lathe('Bound oval leather grip',[(z0,2.20),(z0+.45,2.33),(z1-.45,2.33),(z1,2.20)],3)
  # Narrow overlapping leather seam seated on the sleeve.
  turns=(z1-z0)/2.9;steps=int(turns*24);vs=[]
  for j in range(steps+1):
   t=j/steps;a=2*math.pi*turns*t
   for dz in (-.055,.055):vs.append((2.343*math.cos(a),2.343*math.sin(a),z0+(z1-z0)*t+dz))
  fs=[(2*j,2*j+1,2*j+3,2*j+2) for j in range(steps)]
  o=mesh('Leather lap seam',vs,fs,3,closed=False,smooth=True)
  # Explicit outward orientation of the open seam.
  for f in o.data.polygons:
   if f.normal.dot(Vector((f.center.x,f.center.y,0)))<0:f.flip()
  for z in (z0-.5,z1+.5):
   lathe('Grip ferrule',[(z-.6,2.28),(z-.3,2.59),(z+.3,2.59),(z+.6,2.28)],2)
   lathe('Ferrule incised line',[(z-.09,2.603),(z+.09,2.603)],0)
 lathe('Shaft foot socket',[(z+rear_shortening,r) for z,r in [(-105,1.4),(-103,2.1),(-101.4,2.4),(-100.5,2.4),(-99.8,1.8)]],2)
 lathe('Tapered head socket',[(43.5,1.8),(44,2.4),(45.5,2.7),(46.5,2.4),(52,2.1),(55,1.8)],2)
 for z in (45,48.5,52):lathe('Socket turned bands',[(z-.18,2.57 if z<47 else 2.3),(z+.18,2.57 if z<47 else 2.3)],5)

 head_script=W/'sculpt_polearm_heads.py'
 exec(compile(head_script.read_text(),str(head_script),'exec'),globals(),globals())
 if NUMBER==5:
  # Shorten only the tail behind the lower hand; both original grip intervals stay put.
  for ob in parts:
   if min(v.co.z for v in ob.data.vertices)<-109 and ob.name.startswith('Matched leaf') or ob.name.startswith('Finial sculpted'):
    for v in ob.data.vertices:v.co.z+=rear_shortening

# Shared atlas regions are selected in the Unreal material; UVs keep detail scale stable.
for ob in parts:
 if NUMBER==5:
  paint=ob.data.color_attributes.new(name='SculptedFinish',type='FLOAT_COLOR',domain='CORNER')
  finish_cache={}
 if not ob.data.uv_layers:uv=ob.data.uv_layers.new(name='UVMap')
 else:uv=ob.data.uv_layers.active
 for face in ob.data.polygons:
  for li in face.loop_indices:
   v=ob.data.vertices[ob.data.loops[li].vertex_index].co
   if NUMBER==5 and face.material_index>=7:
    q=photo_point(Vector((v.x,v.z)));u=q.x/400;vv=1-q.y/460
   elif face.material_index in (3,4) or (NUMBER==5 and v.z<43):u=(math.atan2(v.y,v.x)/math.tau)%1;vv=(v.z+114)/28
   else:u=(v.x+34)/70*.94+.03;vv=(v.z-43)/78*.94+.03
   uv.data[li].uv=(u,vv)
   if NUMBER==5:
    if ob.get('foot_finish'):
     _,tone,wear=foot_surface(v.x,v.z,interpolate(left,v.z),interpolate(right,v.z))
     if face.material_index==8:tone=max(tone,.76)
     foot_blend=max(0,min(1,(-v.z-82)/8));foot_blend=foot_blend*foot_blend*(3-2*foot_blend)
     root_kind=max(0,min(1,(-v.z-87)/3));root_kind=root_kind*root_kind*(3-2*root_kind)
     if face.material_index==8:
      foot_blend=max(0,min(1,(-v.z-92)/6));foot_blend=foot_blend*foot_blend*(3-2*foot_blend)
      tone=(1-foot_blend)*.64+foot_blend*tone
     paint.data[li].color=(tone,wear,foot_blend,root_kind)
    elif face.material_index>=7:
     key=(round(v.x,6),round(v.z,6))
     if key not in finish_cache:
      p=Vector((v.x,v.z));finish_cache[key]=sculpted_finish(p,distance_to_loop(p,boundary))
     tone,wear=finish_cache[key]
     blend=max(0,min(1,(v.z-49)/11));blend=blend*blend*(3-2*blend)
     paint.data[li].color=((1-blend)*.76+blend*tone,(1-blend)*.16+blend*wear,blend,1)
    else:paint.data[li].color=(1,1,1,1)
bpy.ops.object.select_all(action='DESELECT')
for ob in parts:ob.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();weapon=bpy.context.object;weapon.name=f'SM_Polearm_{NUMBER}'
bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# Normals were established per closed part before joining; do not reorient open inlays.
mod=weapon.modifiers.new('Game triangulation','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=mod.name)
stats={'name':weapon.name,'scale':1,'vertices':len(weapon.data.vertices),'triangles':len(weapon.data.polygons),'bounds_cm':[[min(v.co[k] for v in weapon.data.vertices),max(v.co[k] for v in weapon.data.vertices)] for k in range(3)],'grip_intervals_cm':[[-59.5,-17.4],[30,43.8]],'shaft_radius_cm':1.78,'cutting_axis':'-X; Polearm 4 has an additional +X edge','materials':[m.name for m in mats]}
(W/f'polearm{NUMBER}_model_stats.json').write_text(json.dumps(stats,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(W/f'SM_Polearm_{NUMBER}.blend'))
bpy.ops.export_scene.fbx(filepath=str(W/f'SM_Polearm_{NUMBER}.fbx'),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False,colors_type='LINEAR' if NUMBER==5 else 'SRGB')
print('WEAPON_COMPLETE',json.dumps(stats))
