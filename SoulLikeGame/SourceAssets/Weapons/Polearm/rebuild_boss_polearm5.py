"""Reference-2 boss polearm: solid blade, cast lattice, continuous metal haft.

Executed in build_polearms45.py's modelling namespace for weapon 5 only.
The photo's upper point and the socket define the axis. Image coordinates align
the silhouette, carved relief and dedicated monochrome surface detail.
"""
from mathutils.bvhtree import BVHTree

axis=Vector((392-232,196-6)).normalized()
# Image y increases down. Convert photo to centimetres, with the cutting side -X.
axis=Vector((axis.x,-axis.y));cross=Vector((-axis.y,axis.x))
photo_origin=Vector((232,196));photo_scale=80/(Vector((392,6))-photo_origin).length
def P(q):
 d=Vector(q)-photo_origin
 return (-d.dot(cross)*photo_scale,44+d.dot(axis)*photo_scale)

def rounded_path(points,tips=(),amount=.18):
 result=[]
 for i,q in enumerate(points):
  if i in tips:
   result.append(q);continue
  prev=Vector(points[(i-1)%len(points)]);cur=Vector(q);nxt=Vector(points[(i+1)%len(points)])
  entry=cur+(prev-cur)*amount;leave=cur+(nxt-cur)*amount
  for j in range(5):
   t=j/4;r=(1-t)**2*entry+2*(1-t)*t*cur+t*t*leave
   result.append(tuple(r))
 return result

def distance_to_loop(p,loop):
 result=1e6
 for i,a in enumerate(loop):
  b=loop[(i+1)%len(loop)];d=b-a
  t=max(0,min(1,(p-a).dot(d)/max(d.length_squared,1e-10)))
  result=min(result,(p-a-d*t).length)
 return result

def sample_surface(ob):
 ob.data.update()
 tree=BVHTree.FromPolygons([v.co.copy() for v in ob.data.vertices],[list(p.vertices) for p in ob.data.polygons])
 def sample(x,z):
  p,_,_,_=tree.ray_cast(Vector((x,-12,z)),Vector((0,1,0)),24)
  return -p.y if p is not None else None
 return sample

def embossed_band(name,points,sample,width=.32,rise=.25,steps=8,material=5,taper=True):
 """Wide, shallow cast rib, seated below the surrounding surface at both feet.

 The trapezoidal crown differs from the previous thin tube/filigree treatment.
 Base shoulders are the same bronze as the blade; the crown catches gold light.
 """
 width*=1.5;rise*=1.35
 pts=path_curve(points,steps);N=len(pts);runs=[];run=[]
 for i,p in enumerate(pts):
  tangent=(pts[min(N-1,i+1)]-pts[max(0,i-1)]).normalized();perp=Vector((-tangent.y,tangent.x))
  fade=min(1,.05+min(i,N-1-i)/5) if taper else 1
  w=width*fade
  samples=[sample(*(p+perp*w*a)) for a in (-1,-.5,0,.5,1)]
  if any(h is None for h in samples):
   if len(run)>2:runs.append(run)
   run=[];continue
  run.append((p,perp,w,samples))
 if len(run)>2:runs.append(run)
 profile=[(-1,-.035),(-.78,.025),(-.5,.17),(0,.25),(.5,.17),(.78,.025),(1,-.035),(0,-.08)]
 for run in runs:
  for side in (-1,1):
   vs=[];fs=[];ids=[]
   for p,perp,w,hs in run:
    for across,height in profile:
     q=p+perp*w*across;h=sample(q.x,q.y)
     vs.append((q.x,side*(h+height*(rise/.25)),q.y))
   for i in range(len(run)-1):
    for j in range(8):
     fs.append((8*i+j,8*i+(j+1)%8,8*(i+1)+(j+1)%8,8*(i+1)+j))
     ids.append(material if j in (1,2,3,4) else 2)
   fs.extend([tuple(reversed(range(8))),tuple((len(run)-1)*8+j for j in range(8))]);ids.extend([2,2])
   mesh(name,vs,fs,indices=ids,smooth=True)

def elliptical_socket(name,rings,material=0,segments=48):
 vs=[];fs=[]
 for ring in rings:
  z,rx,ry=ring[:3];cx=ring[3] if len(ring)>3 else 0
  for j in range(segments):
   a=math.tau*j/segments;vs.append((cx+rx*math.cos(a),ry*math.sin(a),z))
 for i in range(len(rings)-1):
  for j in range(segments):fs.append((i*segments+j,i*segments+(j+1)%segments,(i+1)*segments+(j+1)%segments,(i+1)*segments+j))
 fs.extend([tuple(reversed(range(segments))),tuple((len(rings)-1)*segments+j for j in range(segments))])
 return mesh(name,vs,fs,material,smooth=True)

# Slim uninterrupted metal shaft. Grip dimensions stay at the measured original
# positions; the material is dark bronze rather than oversized black wraps.
haft=lathe('Continuous patinated bronze haft',[(-82,1.78),(30.65,1.78)],0,64)
for z0,z1 in [(-59.5,-17.4),(30,43.8)]:
 if z0>0:continue # The upper grip is welded directly into the blade root below.
 lathe('Original size bronze gripping sleeve',[(z0,1.82),(z0+.65,2.33),(z1-.65,2.33),(z1,1.82)],2,48)
 # Fine embedded joints instead of large gold bracelets and contrasting leather.
 for z in (z0+.75,z1-.75):
  lathe('Fine recessed grip edge',[(z-.09,2.331),(z+.09,2.331)],6,48)
 # Quiet longitudinal polished facets, all within the original gripping radius.
 # The upper sleeve is plain bronze: bright straight stripes distracted from
 # the blade/shaft junction. The approved lower grip decoration is retained.
 if z0>0:continue
 for j in range(6):
  a=math.tau*j/6;vs=[]
  for z in (z0+1.25,z1-1.25):
   for da in (-.014,.014):vs.append((2.336*math.cos(a+da),2.336*math.sin(a+da),z))
  ob=mesh('Grip chased vertical seam',vs,[(0,1,3,2)],5,smooth=True,closed=False)
  for f in ob.data.polygons:
   if f.normal.dot(Vector((f.center.x,f.center.y,0)))<0:f.flip()

# Socket evolves from the round shaft into a thin blade root; no bulb or cap.
# No overlapping socket or upper grip cap: blend_boss_socket.py creates one
# manifold surface with a tangent-matched round-to-blade transition.
# The neck itself forms a continuous bronze transition. Separate bright raised
# strips on the socket were distracting and have been removed at user request.

# Ordered clockwise photo silhouette. The rear crown has unequal swept spines
# sharing curved roots. The open throat belongs to the external silhouette.
outline=[(228,199),(238,185),(250,172),(260,159),(266,153),
 (262,150),(251,149),(246,146),(263,143),(268,140),
 (259,138),(233,139),(252,132),(265,131),
 (260,127),(236,122),(258,121),(270,124),
 (268,117),(250,106),(236,92),(259,105),(276,116),
 (278,102),(281,64),(285,92),(291,111),
 (302,102),(317,92),(330,79),(334,59),(340,71),
 (351,62),(365,45),(379,24),(392,6),
 (390,34),(385,60),(379,82),(373,98),(367,110),
 (355,117),(347,128),(333,145),(319,139),
 (323,126),(318,123),(310,127),(304,135),(301,143),
 (303,151),(310,161),(320,173),(329,182),
 (316,175),(306,169),(294,158),(287,157),(279,163),
 (267,172),(253,183),(240,196),(233,203)]
sharp_points={(233,139),(236,122),(236,92),(281,64),(334,59),(392,6),(329,182)}
tips=[i for i,q in enumerate(outline) if q in sharp_points]
boundary=[Vector(P(q)) for q in rounded_path(outline,tips,.18)]
# Constrained triangulation constructs the broad ground belt explicitly. A
# generic bevel modifier can collapse its width globally at tiny crown corners.
from mathutils.geometry import delaunay_2d_cdt
signed_area=sum(boundary[i].cross(boundary[(i+1)%len(boundary)]) for i in range(len(boundary)))
if signed_area<0:boundary.reverse()
def inside(q):
 yes=False
 for i,a in enumerate(boundary):
  b=boundary[(i+1)%len(boundary)]
  if (a.y>q.y)!=(b.y>q.y) and q.x<(b.x-a.x)*(q.y-a.y)/(b.y-a.y)+a.x:yes=not yes
 return yes
sculpt_script=W/'sculpt_boss_relief.py'
exec(compile(sculpt_script.read_text(),str(sculpt_script),'exec'),globals(),globals())
coords=list(boundary)
for i,p in enumerate(boundary):
 prev=boundary[(i-1)%len(boundary)];nxt=boundary[(i+1)%len(boundary)]
 tangent=(nxt-prev).normalized();normal=Vector((-tangent.y,tangent.x))
 for offset in (.42,.92,1.15):
  q=p+normal*offset
  if inside(q):coords.append(q)
for x in np.arange(-22,22.1,.26):
 for z in np.arange(42,124.1,.26):
  q=Vector((x+.031,z+.027))
  if inside(q):coords.append(q)
verts2,_,faces2,_,_,_=delaunay_2d_cdt(coords,[],[list(range(len(boundary)))],1,.00001,False)
# Split triangles at the exact ground/web boundary. Classifying whole
# triangles by their centres creates an unwanted saw-tooth material border.
vs=[];fs=[];ids=[];vertex_map={};edge_counts={};height_cache={}
def clip_level(poly,above):
 result=[]
 for i,current in enumerate(poly):
  previous=poly[i-1];da=previous[1]-.92;db=current[1]-.92
  ina=da>=0 if above else da<=0;inb=db>=0 if above else db<=0
  if ina!=inb:
   t=da/(da-db);result.append((previous[0].lerp(current[0],t),.92))
  if inb:result.append(current)
 return result

def vertex(q,d,side):
 height_key=(round(q.x,6),round(q.y,6),round(d,6))
 if height_key not in height_cache:height_cache[height_key]=sculpted_height(q,d)
 h=height_cache[height_key]
 point=(q.x,side*h,q.y);key=tuple(round(v,6) for v in point)
 if key not in vertex_map:vertex_map[key]=len(vs);vs.append(point)
 return vertex_map[key]

for face in faces2:
 poly=[(verts2[i],distance_to_loop(verts2[i],boundary)) for i in face]
 for above in (False,True):
  clipped=clip_level(poly,above)
  if len(clipped)<3:continue
  for side in (-1,1):
   indices=[vertex(q,d,side) for q,d in clipped]
   for k in range(1,len(indices)-1):
    tri=(indices[0],indices[k],indices[k+1])
    if len(set(tri))<3:continue
    fs.append(tri if side<0 else tuple(reversed(tri)));ids.append(7 if above else 8)
    for j,a in enumerate(tri):
     b=tri[(j+1)%3];edge=tuple(sorted((a,b)));edge_counts[edge]=edge_counts.get(edge,0)+1
# Close only the true outer perimeter; front and back are individually triangulated.
for (a,b),count in edge_counts.items():
 if count!=1 or vs[a][1]>=0 or vs[b][1]>=0:continue
 pa=vs[a];pb=vs[b]
 if abs(pa[1])>.018 or abs(pb[1])>.018:continue
 c=vertex(Vector((pb[0],pb[2])),0,1);d=vertex(Vector((pa[0],pa[2])),0,1)
 fs.append((a,b,c,d));ids.append(8)
body=mesh('Solid reference blade with continuous ground bevel',vs,fs,indices=ids)
for f in body.data.polygons:f.use_smooth=True
socket_script=W/'blend_boss_socket.py'
exec(compile(socket_script.read_text(),str(socket_script),'exec'),globals(),globals())
support=sample_surface(body)

# Relief is carved directly into the blade field; no separate grid or wire parts.

# Body and head share the original shaft axis. The point is x=0, so the whole
# blade has not been tilted forward to exaggerate the silhouette.
assert abs(P((392,6))[0])<1e-5

# A pointed forged foot grows directly out of the haft, not a hanging pommel.
# The reversed leaf follows the reference: narrow stem, swept shoulders, tip.
# A single continuous loft transitions from the round haft into the leaf blade;
# no separate sleeve ends across the visible face of the foot.
foot_part_start=len(parts)
left=[(-108,-.015),(-105,-1.35),(-102,-2.45),(-99,-3.20),(-96,-4.0),(-93,-3.35),(-90,-2.35),(-86,-1.78),(-82,-1.78)]
right=[(-108,.015),(-105,1.0),(-102,2.6),(-99,4.25),(-96,4.45),(-93,3.55),(-90,2.1),(-86,1.78),(-82,1.78)]
foot_script=W/'sculpt_boss_foot.py'
exec(compile(foot_script.read_text(),str(foot_script),'exec'),globals(),globals())
vs=[];fs=[];ids=[];segments=64;rows=105
for i in range(rows):
 z=-108+26*i/(rows-1);l=interpolate(left,z);r=interpolate(right,z)
 blend=max(0,min(1,(z+93)/7));blend=blend*blend*(3-2*blend)
 h=(.73*(1-blend)+1.78*blend)*min(1,max(.025,(z+108)/6))
 for j in range(segments):
  angle=math.tau*j/segments;c=math.cos(angle);sn=math.sin(angle);width=r if c>=0 else -l
  diamond_radius=1/(abs(c)/max(width,.01)+abs(sn)/max(h,.01))
  x=(1-blend)*diamond_radius*c+blend*width*c
  y=(1-blend)*diamond_radius*sn+blend*h*sn
  relief,_,_=foot_surface(x,z,l,r)
  if abs(y)>.00001:y+=math.copysign(relief,y)
  vs.append((x,y,z))
for i in range(rows-1):
 z=-108+26*(i+.5)/(rows-1)
 for j in range(segments):
  fs.append((i*segments+j,i*segments+(j+1)%segments,(i+1)*segments+(j+1)%segments,(i+1)*segments+j))
  ids.append(1 if z<-92 and j in (0,segments//2-1,segments//2,segments-1) else 0)
fs.extend([tuple(reversed(range(segments))),tuple((rows-1)*segments+j for j in range(segments))]);ids.extend([1,0])
point=mesh('One piece round to spear foot',vs,fs,indices=ids,smooth=True)
point['foot_sculpture']=True

# Reuse the head's antique-gold finishes without projecting its photographed
# ornament onto the smaller foot. The approved outline is retained; relief now
# grows out of this one surface instead of sitting on separate raised strips.
for ob in parts[foot_part_start:]:
 ob['foot_finish']=True
 ob['foot_relief']=ob!=point
 for f in ob.data.polygons:f.material_index=8 if f.material_index==1 else 7

# Weld the matching 64-sided stem rings and remove the internal end caps.
# Otherwise smooth shading averages those caps into a bright horizontal seam.
bm=bmesh.new();bm.from_mesh(point.data);bm.from_mesh(haft.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(abs(v.co.z+82)<.00001 for v in f.verts)],context='FACES_ONLY')
root_verts=[v for v in bm.verts if abs(v.co.z+82)<.00001]
bmesh.ops.remove_doubles(bm,verts=root_verts,dist=.00002)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.to_mesh(point.data);bm.free();point.data.update()
parts.remove(haft);bpy.data.objects.remove(haft,do_unlink=True)

boss_design={'reference_axis_origin_px':[232,196],'reference_axis_tip_px':[392,6],'blade_tip_cm':list(P((392,6))),'overall_length_cm':232,'through_holes':0,'blind_insets_per_side':2,'grip_radius_cm':2.33,'shaft_radius_cm':1.78,'grip_intervals_cm':[[-59.5,-17.4],[30,43.8]],'ornament':'Continuous sculpted raised spine and softly recessed cells from the reference guide','socket_finish':'Continuous bronze without bright shoulder or upper sleeve stripes'}
(W/'polearm5_reference_design.json').write_text(json.dumps(boss_design,indent=2))
