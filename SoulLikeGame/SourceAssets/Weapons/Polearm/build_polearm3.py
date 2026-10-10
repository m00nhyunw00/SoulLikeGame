import bpy, math, json
from pathlib import Path
from mathutils import Vector

W = Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.scale_length = 0.01
parts=[]
specs=[('BlackSteel',(0.055,0.068,0.076),.88,.46),('HonedEdge',(.26,.29,.30),.95,.32),('AgedBronze',(.115,.095,.062),.82,.46),('DarkLeather',(.026,.019,.015),0,.76),('CharredWood',(.033,.025,.020),0,.66)]
mats=[]
for name,col,metal,rough in specs:
    m=bpy.data.materials.new(name); m.diffuse_color=(*col,1); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*col,1); bs.inputs['Metallic'].default_value=metal; bs.inputs['Roughness'].default_value=rough
    tex=m.node_tree.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=50; tex.inputs['Detail'].default_value=2
    bump=m.node_tree.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.13; bump.inputs['Distance'].default_value=.015
    m.node_tree.links.new(tex.outputs['Fac'],bump.inputs['Height']); m.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    mats.append(m)

def mesh_obj(name,verts,faces,mat=0,face_mats=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    for m in mats: me.materials.append(m)
    for i,p in enumerate(me.polygons): p.material_index=face_mats[i] if face_mats else mat; p.use_smooth=smooth
    parts.append(ob); return ob

def lathe(name,rings,mat=0,segments=32):
    vs=[(r*math.cos(2*math.pi*j/segments),r*math.sin(2*math.pi*j/segments),z) for z,r in rings for j in range(segments)]
    fs=[]
    for i in range(len(rings)-1):
        for j in range(segments): fs.append((i*segments+j,i*segments+(j+1)%segments,(i+1)*segments+(j+1)%segments,(i+1)*segments+j))
    fs += [tuple(reversed(range(segments))),tuple((len(rings)-1)*segments+j for j in range(segments))]
    ob=mesh_obj(name,vs,fs,mat)
    # Physical-scale cylindrical UVs, with cap mapping.
    uv=ob.data.uv_layers.new(name='UVMap')
    for p in ob.data.polygons:
        for li in p.loop_indices:
            idx=ob.data.loops[li].vertex_index; row=idx//segments; j=idx%segments
            u=j/segments
            if p.index < (len(rings)-1)*segments and p.index%segments==segments-1 and j==0: u=1
            uv.data[li].uv=(u*.3,(rings[row][0]+114)/50)
    return ob

def curve(name,coords,radius,mat=2):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.resolution_u=2; cu.bevel_depth=radius; cu.bevel_resolution=0; cu.resolution_u=4
    sp=cu.splines.new('POLY'); sp.points.add(len(coords)-1)
    for p,c in zip(sp.points,coords):p.co=(*c,1)
    ob=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(ob); cu.materials.append(mats[mat])
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob; bpy.ops.object.convert(target='MESH')
    # Normalize material indices into the common palette.
    ob=bpy.context.object; ob.data.materials.clear()
    for m in mats:ob.data.materials.append(m)
    for p in ob.data.polygons:p.material_index=mat; p.use_smooth=True
    parts.append(ob); return ob

def catmull(values,n=6):
    out=[]
    for i in range(len(values)-1):
        p0=Vector(values[max(0,i-1)]);p1=Vector(values[i]);p2=Vector(values[i+1]);p3=Vector(values[min(len(values)-1,i+2)])
        for j in range(n):
            t=j/n
            out.append(tuple(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)))
    out.append(values[-1]);return out

# The grip axis, pivot and working shaft intervals match SM_Polearm_2.
lathe('Shaft',[(-103,1.78),(46,1.78)],4)
lathe('Pommel',[(-113.934,1.55),(-113.6,2.65),(-112.8,3.25),(-111.7,3.40),(-109,3.1),(-106,2.35),(-102.5,2.1),(-101,2.6),(-100,2.6),(-99.6,1.85)])
for z0,z1 in [(-59.5,-17.4),(30,43.8)]:
    lathe('LeatherGrip',[(z0,2.20),(z0+.45,2.33),(z1-.45,2.33),(z1,2.20)],3)
    turns=(z1-z0)/2.7
    pts=[]
    for j in range(int(turns*20)+1):
        t=j/(int(turns*20));a=t*turns*2*math.pi; pts.append((2.337*math.cos(a),2.337*math.sin(a),z0+t*(z1-z0)))
    curve('LeatherWrapSeam',pts,.032,3)
    for z in (z0-.5,z1+.5):
        lathe('GripFerrule',[(z-.6,2.28),(z-.32,2.60),(z+.32,2.60),(z+.6,2.28)])
        lathe('FerruleInlay',[(z-.11,2.612),(z+.11,2.612)],2)


# Revision 3: smooth authored silhouette and planar blade web, sharpened on -X.
# Build in the old coordinate convention then rotate all geometry 180 degrees about Z.
cut_keys=[(49,4.02),(65,4.45),(80,4.85),(89,4.7),(96,3.0),(102,-.25),(108,-5.6),(113.92,-15.38)]
# Spine segments meet in intentional teeth; cubic curves remove trace noise.
back_segments=[[(49,-3.51),(57,-3.8),(65,-3.6),(70,-4.5)],[(70,-4.5),(72,-5.3),(74,-6.9),(74.90,-8.67)],[(74.90,-8.67),(75.2,-7.0),(75.6,-6.7),(76.3,-6.7)],[(76.3,-6.7),(78,-6.65),(79.8,-7.2),(81.3,-10.63)],[(81.3,-10.63),(81.7,-9.1),(82.4,-9.2),(83.2,-9.5)],[(83.2,-9.5),(85,-10.0),(87.8,-12.5),(88.84,-13.83)],[(88.84,-13.83),(90,-11.6),(92.3,-8.0),(95.8,-7.65)],[(95.8,-7.65),(100,-7.6),(107.4,-10.65),(113.92,-15.38)]]
def hermite(keys,z):
 for i in range(len(keys)-1):
  a,x=keys[i];b,y=keys[i+1]
  if a<=z<=b:
   t=(z-a)/(b-a);m0=(keys[i+1][1]-keys[max(0,i-1)][1])/(keys[i+1][0]-keys[max(0,i-1)][0]);m1=(keys[min(i+2,len(keys)-1)][1]-keys[i][1])/(keys[min(i+2,len(keys)-1)][0]-keys[i][0])
   return (2*t**3-3*t*t+1)*x+(t**3-2*t*t+t)*(b-a)*m0+(-2*t**3+3*t*t)*y+(t**3-t*t)*(b-a)*m1
 return keys[-1][1]
rows=[]
for seg in back_segments:
 for j in range(22):
  t=j/22;z=sum(seg[k][0]*((1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3)[k] for k in range(4));back=sum(seg[k][1]*((1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3)[k] for k in range(4));cut=hermite(cut_keys,z)
  rows.append((z,back,cut))
rows.append((113.92,-15.389,-15.38))
def blade_half_thickness(z):
 # A substantial root and spine, with gradual distal taper toward the point (cm).
 return (.66-.20*max(0,min(1,(z-49)/64.92)))*max(.015,min(1,(113.93-z)/2.4))

def cross(z,l,r):
 width=r-l;taper=max(.015,min(1,(113.93-z)/2.4));bw=min(1.05,width*.21);sw=min(.34,width*.12)
 half=blade_half_thickness(z)
 return [(l,half*.70),(l+sw,half),(r-bw,half),(r-.20*bw,half*.208333),(r,.013*taper)]
vs=[];fs=[];fm=[]
# Separate longitudinal strips keep broad faces planar and the bevel crisp.
for side in [-1,1]:
 for band in range(4):
  off=len(vs)
  for z,l,r in rows:
   cr=cross(z,l,r)
   for k in [band,band+1]:x,y=cr[k];vs.append((x,side*y,z))
  for i in range(len(rows)-1):
   f=(off+i*2,off+i*2+2,off+i*2+3,off+i*2+1);fs.append(f[::-1] if side==-1 else f);fm.append(1 if band>=2 else 0)
for sideindex in [0,4]:
 off=len(vs)
 for z,l,r in rows:
  x,y=cross(z,l,r)[sideindex];vs.extend([(x,-y,z),(x,y,z)])
 for i in range(len(rows)-1):
  f=(off+i*2,off+i*2+2,off+i*2+3,off+i*2+1);fs.append(f if sideindex==0 else f[::-1]);fm.append(0 if sideindex==0 else 1)
# Seal the small root and tip cross-sections; the root remains seated inside the socket.
for row,reverse in [(rows[0],True),(rows[-1],False)]:
 z,l,r=row;cr=cross(z,l,r);off=len(vs)
 vs.extend([(x,y,z) for x,y in cr]+[(x,-y,z) for x,y in reversed(cr)])
 f=tuple(range(off,off+10));fs.append(f[::-1] if reverse else f);fm.append(0)
blade=mesh_obj('ForgedBlade',vs,fs,face_mats=fm)
region=blade.data.attributes.new('BladeSurface',type='INT',domain='FACE')
for value in region.data:value.value=1
uv=blade.data.uv_layers.new(name='UVMap')
for poly in blade.data.polygons:
 for li in poly.loop_indices:
  v=blade.data.vertices[blade.data.loops[li].vertex_index].co;uv.data[li].uv=((v.x+16)/22*.94+.02,(v.z-49)/65*.94+.02)
# A tapered, fully solid socket encloses the blade tang. No floating thin cheeks.
def bevel(ob,width=.12):
 bpy.context.view_layer.objects.active=ob
 mod=ob.modifiers.new('MachinedEdge','BEVEL');mod.width=width;mod.segments=3
 bpy.ops.object.modifier_apply(modifier=mod.name)
 mod=ob.modifiers.new('WeightedNormals','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=50
 bpy.ops.object.modifier_apply(modifier=mod.name)
 return ob
lathe('SocketBase',[(43.5,1.85),(44,2.38),(44.5,2.58),(46.0,2.58),(46.6,2.8),(48,2.8)],0,48)
lathe('SocketBronzeRing',[(44.1,2.42),(44.28,2.60),(44.53,2.60),(44.72,2.48)],2,48)
guard=lathe('SolidGuard',[(47.2,5.35),(47.45,5.75),(47.7,5.9),(48.2,5.9),(48.5,5.65),(48.7,5.25)],0,64)
for v in guard.data.vertices:v.co.y*=.66
rim=lathe('GuardInlaidRim',[(47.76,5.91),(48.05,5.91)],2,64)
for v in rim.data.vertices:v.co.y*=.66
# Flattened octagonal ferrule: gradual round shaft -> blade seat.
rings=[(48.25,3.65,1.90),(49,3.75,1.60),(51.5,3.85,1.25),(54.8,3.7,1.03),(55.2,3.58,.93)]
n=8;vv=[]
for z,rx,ry in rings:
 for j in range(n):a=2*math.pi*j/n+math.pi/8;vv.append((rx*math.cos(a),ry*math.sin(a),z))
ff=[]
for i in range(len(rings)-1):
 for j in range(n):ff.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
ff.extend([tuple(reversed(range(n))),tuple((len(rings)-1)*n+j for j in range(n))]);socket=bevel(mesh_obj('TangSocket',vv,ff,0, smooth=False),.12)
# Fitted face plates with bronze inset frames and physical rivets.
def plate(side):
 outline=[(-3.28,49.3),(3.28,49.3),(3.24,54.55),(2.70,56.4),(1.35,55.55),(0,54.9),(-1.35,55.55),(-2.7,56.4),(-3.24,54.55)]
 def face_y(z):return 1.70-(min(z,55.2)-49.3)*.087
 verts=[(x,side*(face_y(z)+depth),z) for depth in [-.16,0] for x,z in outline];N=len(outline)
 faces=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 ob=bevel(mesh_obj('SocketFace',verts,faces,2,smooth=False),.075)
 # Rivets are low domes seated in plate, not floating spheres.
 for x,z in [(-2.45,50.3),(2.45,50.3),(-2.12,53.55),(2.12,53.55)]:
  bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=1,location=(x,side*(face_y(z)+.04),z));ob=bpy.context.object;ob.name='SocketRivet';ob.scale=(.22,.09,.22)
  ob.data.materials.append(mats[0]);parts.append(ob)
for side in [-1,1]:plate(side)
# Shallow flat brass inlays sit flush on the planar web instead of round wire.
S=64.92/(637-8)
def P(x,y,depth=0):return ((120-x)*S,depth,49+(637-y)*S)
ornaments=[
[(199,70),(184,104),(161,144),(136,174),(120,208),(112,248),(114,285),(109,323),(113,355),(109,393),(115,431),(112,468),(118,503),(112,536)],
[(173,126),(181,132),(171,150),(151,166),(151,189),(167,210),(155,235),(176,254),(190,256)],
[(143,171),(128,191),(129,214),(138,214),(143,198),(137,192)],
[(160,242),(138,251),(121,268),(134,281),(159,272),(178,280),(186,267)],
[(182,288),(157,295),(130,289),(118,302),(128,317),(146,313),(159,326)],
[(171,337),(150,344),(129,347),(122,365),(134,380),(151,376),(154,367),(143,365),(138,370)],
[(160,399),(142,400),(124,413),(123,431),(139,438),(150,426),(140,418),(132,424)],
[(151,452),(134,453),(122,465),(127,482),(139,487),(139,475),(131,472)],
[(133,507),(122,501),(116,512),(124,529),(129,531)],
]
def ribbon(name,coords,half_width,side):
 pts=catmull(coords,10);vs=[]
 for i,p in enumerate(pts):
  a=Vector(pts[max(i-1,0)]);b=Vector(pts[min(i+1,len(pts)-1)]);d=(b-a).normalized();perp=Vector((-d.z,0,d.x));t=i/(len(pts)-1);rad=half_width*min(1,.10+min(t,1-t)*12)
  vs.extend([tuple(Vector(p)+perp*rad),tuple(Vector(p)-perp*rad)])
 faces=[(i*2,i*2+1,i*2+3,i*2+2) if side==-1 else (i*2+2,i*2+3,i*2+1,i*2) for i in range(len(pts)-1)]
 ob=mesh_obj(name,vs,faces,2,smooth=False)
 return ob
for side in [-1,1]:
 for j,line in enumerate(ornaments):
  coords=[P(x,y) for x,y in line]
  ribbon('FlushBronzeInlay',[(x,side*(blade_half_thickness(z)+.013),z) for x,_,z in coords],.115 if j else .16,side)
# All ornamental geometry stays within the blade. The old thin spine hook is omitted.
# Standard UVs for fittings/shaft sample texture patches from the existing Polearm PBR atlas.
for ob in parts:
 if ob==blade:continue
 if ob.data.uv_layers:uv=ob.data.uv_layers.active
 else:uv=ob.data.uv_layers.new(name='UVMap')
 for poly in ob.data.polygons:
  for li in poly.loop_indices:
   v=ob.data.vertices[ob.data.loops[li].vertex_index].co
   if 'Shaft' in ob.name or 'Leather' in ob.name or 'Ferrule' in ob.name or 'Pommel' in ob.name or ob.name.startswith('Grip'):
    uv.data[li].uv=((math.atan2(v.y,v.x)/(2*math.pi))%1,(v.z+114)/24)
   else:uv.data[li].uv=((v.x+17)/24*.96+.02,(v.z-43)/72*.96+.02)
# Join, rotate around unchanged shaft axis to present cutting edge -X, then recompute normals.
bpy.ops.object.select_all(action='DESELECT')
for ob in parts:ob.select_set(True)
bpy.context.view_layer.objects.active=blade;bpy.ops.object.join();weapon=bpy.context.object;weapon.name='SM_Polearm_3'
bpy.context.scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
for v in weapon.data.vertices:v.co.x*=-1;v.co.y*=-1
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
# Disconnected bevel strips have no enclosed volume for automatic normal orientation.
# Explicitly orient blade faces outward after the common normals pass, including the spine.
weapon.data.update()
for face,region in zip(weapon.data.polygons,weapon.data.attributes['BladeSurface'].data):
 if not region.value:continue
 z=face.center.z
 if abs(face.normal.z)>.999 and (z<49.001 or z>113.919):
  if face.normal.z*(1 if z>100 else -1)<0:face.flip()
 else:
  i=min(range(len(rows)),key=lambda j:abs(rows[j][0]-z))
  centre_x=-(rows[i][1]+rows[i][2])/2
  if face.normal.dot(Vector((face.center.x-centre_x,face.center.y,0)))<0:face.flip()
weapon.data.attributes.remove(weapon.data.attributes['BladeSurface'])
weapon.data.update()
tri=weapon.modifiers.new('Triangulate','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tri.name)
stats={'vertices':len(weapon.data.vertices),'triangles':len(weapon.data.polygons),'bounds':[[min(v.co[k] for v in weapon.data.vertices),max(v.co[k] for v in weapon.data.vertices)] for k in range(3)],'cutting_side':'-X','hook':False,'planar_web':True,'materials':[m.name for m in weapon.data.materials]}
(W/'model_stats.json').write_text(json.dumps(stats,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(W/'SM_Polearm_3.blend'))
bpy.ops.export_scene.fbx(filepath=str(W/'SM_Polearm_3.fbx'),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,axis_forward='-Y',axis_up='Z',use_mesh_modifiers=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
print('QUALITY_REVISION',json.dumps(stats))
