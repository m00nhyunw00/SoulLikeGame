"""Photo-inspired katana. Coordinates specified in Unreal centimetres, +Y along blade.
Grip matches Sword 1's -12..13 cm interval and 3.75 x 2.62 cm oval section.
Run with Blender --background --python build_sword4.py -- --edge -1 (or 1).
"""
import bpy,math,json,sys,bisect
from pathlib import Path
W=Path(__file__).resolve().parent
EDGE=int(sys.argv[sys.argv.index('--edge')+1]) if '--edge' in sys.argv else 1
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
parts=[]
specs=[('BladeSteel',(.40,.43,.46),1,.28),('HonedEdge',(.57,.60,.63),1,.22),('BlackIron',(.026,.03,.033),1,.4),('BlackWrap',(.012,.016,.020),0,.74),('RaySkin',(.54,.51,.39),0,.8),('Brass',(.31,.22,.09),1,.35)]
mats=[]
for name,col,metal,rough in specs:
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;mats.append(m)
def mesh(name,verts,faces,mat=0,indices=None,smooth=False):
 # Mirror Y for Blender FBX -> Unreal conversion, preserve the grip origin.
 me=bpy.data.meshes.new(name);me.from_pydata([(EDGE*x,-y,z) for x,y,z in verts],[],faces);me.update()
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 for m in mats:me.materials.append(m)
 for i,p in enumerate(me.polygons):p.material_index=indices[i] if indices else mat;p.use_smooth=smooth
 parts.append(ob);return ob
def bevel(ob,width=.05,segments=3):
 bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 m=ob.modifiers.new('Machined edge bevel','BEVEL');m.width=width;m.segments=segments
 bpy.ops.object.modifier_apply(modifier=m.name)
 n=ob.modifiers.new('Weighted fitting normals','WEIGHTED_NORMAL');n.keep_sharp=True;bpy.ops.object.modifier_apply(modifier=n.name);ob.select_set(False)
 return ob
def oval(theta,rx,rz,power=2.7):
 c,s=math.cos(theta),math.sin(theta)
 return rx*math.copysign(abs(c)**(2/power),c),rz*math.copysign(abs(s)**(2/power),s)
def fitting(name,rings,mat,segments=48,power=2.7,edge=.04):
 vs=[]
 for y,rx,rz in rings:
  for j in range(segments):
   x,z=oval(j*2*math.pi/segments,rx,rz,power);vs.append((x,y,z))
 fs=[(i*segments+j,i*segments+(j+1)%segments,(i+1)*segments+(j+1)%segments,(i+1)*segments+j) for i in range(len(rings)-1) for j in range(segments)]
 fs.extend([tuple(reversed(range(segments))),tuple((len(rings)-1)*segments+j for j in range(segments))])
 ob=mesh(name,vs,fs,mat,smooth=True)
 if edge:bevel(ob,edge)
 return ob
# Refined shinogi-zukuri cross section. No displacement on the broad blade planes.
ys=[18+i*(65/52) for i in range(53)]+[84,85,86,87,88,89,89.7,90.2]
vs=[];fs=[];fm=[]
for y in ys:
 t=(y-18)/72.2;cx=-3.65*t*t
 width=3.25-.85*min(t,.90)
 if y>83:width*=max(.012,((90.2-y)/7.2)**.70)
 thick=(.36-.17*t)*min(1,max(.04,(90.2-y)/4))
 # Spine -> shinogi ridge -> cutting facet -> edge -> opposite side.
 profile=[(-.5,.70),(-.18,1),(.30,.29),(.50,.028),(.50,-.028),(.30,-.29),(-.18,-1),(-.5,-.70)]
 # Tip moves toward the spine, creating a recognisable kissaki rather than round end.
 if y>83:cx-=.58*(1-width/(3.25-.85*min(t,.90)))
 for xx,zz in profile:vs.append((cx+width*xx,y,thick*zz))
for i in range(len(ys)-1):
 for j in range(8):
  fs.append((i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j));fm.append(1 if j in (2,3,4) else 0)
fs.extend([tuple(reversed(range(8))),tuple((len(ys)-1)*8+j for j in range(8))]);fm.extend([0,1])
blade=mesh('Forged katana blade',vs,fs,indices=fm,smooth=False)
# Geometric smoothing only along length; keep deliberate planar cross-section boundaries.
for e in blade.data.edges:
 a,b=e.vertices
 if a//8==b//8:e.use_edge_sharp=False
 else:e.use_edge_sharp=True
for p in blade.data.polygons:p.use_smooth=True
split=blade.modifiers.new('Preserve blade facets','EDGE_SPLIT');split.use_edge_angle=False;split.use_edge_sharp=True
bpy.context.view_layer.objects.active=blade;bpy.ops.object.modifier_apply(modifier=split.name)
# Subdued brass habaki, tight seating through seppa and iron tsuba.
fitting('Habaki',[(15.40,1.75,.65),(15.6,1.75,.65),(18.12,1.65,.47)],5,32,3.5,.055)
fitting('Upper seppa',[(15.2,2.15,1.12),(15.43,2.15,1.12)],5,48,2.7,.035)
fitting('Oval iron tsuba',[(14.30,3.72,2.70),(15.12,3.72,2.70)],2,64,2,.10)
fitting('Lower seppa',[(14.07,2.12,1.35),(14.29,2.12,1.35)],5,48,2.7,.03)
fitting('Fuchi',[(12.73,1.97,1.36),(14.1,1.97,1.36)],2,48,2.8,.06)
fitting('Grip core', [(-12.15,1.59,1.01),(-10.8,1.65,1.05),(0,1.66,1.06),(11.75,1.75,1.10),(12.95,1.76,1.11)],4,48,2.8,.0)
fitting('Kashira', [(-14.05,1.73,1.19),(-13.6,1.85,1.27),(-12.15,1.85,1.27)],2,48,2.8,.065)
fitting('Pommel brass lip',[(-12.31,1.85,1.27),(-12.13,1.85,1.27)],5,48,2.8,.02)
# Actual broad, flat, crossed tsuka-ito, with alternating over/under relief.
# Pale core remains visible as regular small diamonds on both faces.
arc_xy=[oval(j*2*math.pi/1024,1.72,1.12,3.6) for j in range(1025)]
arc_s=[0.]
for j in range(1,len(arc_xy)):arc_s.append(arc_s[-1]+math.dist(arc_xy[j-1],arc_xy[j]))
def wrap_oval(theta,rx,rz):
 s=((theta/(2*math.pi))%1)*arc_s[-1];j=max(1,bisect.bisect_left(arc_s,s));t=(s-arc_s[j-1])/(arc_s[j]-arc_s[j-1])
 return ((arc_xy[j-1][0]*(1-t)+arc_xy[j][0]*t)*rx/1.72,(arc_xy[j-1][1]*(1-t)+arc_xy[j][1]*t)*rz/1.12)
for direction in (-1,1):
 verts=[];faces=[];N=240;pitch=2.9
 for i in range(N+1):
  y=-12.15+25.0*i/N;theta=direction*2*math.pi*(y+12.15)/pitch+(math.pi if direction==-1 else 0)
  over=.027*math.cos(2*theta)*(1 if direction==1 else -1)
  rx=1.64+.12*(y+12.15)/25+.095+over;rz=1.05+.06*(y+12.15)/25+.075+over
  for side in (-1,1):
   x,z=wrap_oval(theta,rx,rz);verts.append((x,max(-12.15,min(12.88,y+side*1.02)),z))
 for i in range(N):faces.append((i*2,i*2+1,i*2+3,i*2+2))
 ob=mesh('Black crossed silk binding',verts,faces,3,smooth=True)
 bpy.context.view_layer.objects.active=ob
 solid=ob.modifiers.new('Silk band thickness','SOLIDIFY');solid.thickness=.045;solid.offset=0;bpy.ops.object.modifier_apply(modifier=solid.name)
 bevel(ob,.017,1)
# Two restrained brass mekugi pins, sunk flush through the binding, not floating ornaments.
for y in (-6.5,7.0):
 for side in (-1,1):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=1,location=(0,-y,side*1.095))
  ob=bpy.context.object;ob.name='Mekugi';ob.scale=(.15,.15,.04);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  ob.data.materials.append(mats[5]);parts.append(ob)
# Texture patches reuse the original Sword atlas. UVs cover meaningful surface lengths.
for ob in parts:
 uv=ob.data.uv_layers.new(name='UVMap')
 for p in ob.data.polygons:
  for li in p.loop_indices:
   v=ob.data.vertices[ob.data.loops[li].vertex_index].co
   if ob==blade:u=(v.x*EDGE+5)/7;vv=(-v.y-18)/73
   elif 'binding' in ob.name:u=(math.atan2(v.z,v.x)/(2*math.pi))%1;vv=(-v.y+14)/5.65
   else:u=(v.x+4)/8;vv=(-v.y+15)/35
   uv.data[li].uv=(.03+.94*u,.03+.94*vv)
# Recalculate mirrored geometry, then merge to one object without changing grip origin.
bpy.ops.object.select_all(action='DESELECT')
for ob in parts:ob.select_set(True)
bpy.context.view_layer.objects.active=blade;bpy.ops.object.join();weapon=bpy.context.object;weapon.name='SM_Sword_4'
bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
tri=weapon.modifiers.new('Triangulate','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tri.name)
# Remove duplicate material slots introduced by the tiny pins.
for p in weapon.data.polygons:
 name=weapon.data.materials[p.material_index].name;p.material_index=[m.name for m in mats].index(name)
while len(weapon.data.materials)>len(mats):weapon.data.materials.pop(index=len(weapon.data.materials)-1)
stats={'vertices':len(weapon.data.vertices),'triangles':len(weapon.data.polygons),'cutting_edge_unreal_x':EDGE,'unreal_bounds':[[min(v.co.x for v in weapon.data.vertices),max(v.co.x for v in weapon.data.vertices)],[min(-v.co.y for v in weapon.data.vertices),max(-v.co.y for v in weapon.data.vertices)],[min(v.co.z for v in weapon.data.vertices),max(v.co.z for v in weapon.data.vertices)]],'grip_reference':'SM_Sword_1, -12..13 cm, 3.75 x 2.62 cm','materials':[m.name for m in weapon.data.materials]}
(W/'sword4_model_stats.json').write_text(json.dumps(stats,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(W/'SM_Sword_4.blend'))
bpy.ops.export_scene.fbx(filepath=str(W/'SM_Sword_4.fbx'),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
print('KATANA_BUILT',json.dumps(stats))
