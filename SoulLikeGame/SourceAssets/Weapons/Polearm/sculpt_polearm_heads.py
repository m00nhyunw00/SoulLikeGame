"""Photo-traced head silhouettes and seated, solid cast-metal relief.

Executed by build_polearms45.py in its modelling namespace. Pixel coordinates
below describe authored paths on reference 2, not image pixels used as texture.
"""
from mathutils.bvhtree import BVHTree

def smooth_outline(points,steps=5):
 return [(v.x,v.y) for v in path_curve(points+[points[0]],steps)[:-1]]

def surface_sampler(objects):
 trees=[]
 for ob in objects:
  ob.data.update()
  trees.append(BVHTree.FromPolygons([v.co.copy() for v in ob.data.vertices],[list(p.vertices) for p in ob.data.polygons],all_triangles=False))
 def sample(x,z):
  heights=[]
  for tree in trees:
   hit,_,_,_=tree.ray_cast(Vector((x,-12,z)),Vector((0,1,0)),24)
   if hit is not None:heights.append(-hit.y)
  return max(heights) if heights else None
 return sample

def relief(name,points,width=.28,rise=.12,mat=5,sample=None,base=.9,steps=6):
 """Closed flattened relief seated in the forged face; no open floating wires."""
 pts=path_curve(points,steps);N=len(pts);segments=8
 # A missing support surface cuts a run at the opening instead of bridging air.
 runs=[];run=[]
 for i,p in enumerate(pts):
  t=(pts[min(N-1,i+1)]-pts[max(0,i-1)]).normalized();perp=Vector((-t.y,t.x))
  ww=width*min(1,.13+min(i,N-1-i)/3)
  support=[sample(*(p+perp*s*ww)) if sample else base for s in (-1,0,1)]
  if any(h is None for h in support):
   if len(run)>1:runs.append(run)
   run=[];continue
  run.append((p,perp,ww,max(support)))
 if len(run)>1:runs.append(run)
 for run in runs:
  if sum((run[i][0]-run[i-1][0]).length for i in range(1,len(run)))<.70:continue
  for side in (-1,1):
   vs=[];fs=[]
   for p,perp,ww,h in run:
    for j in range(segments):
     ang=math.tau*j/segments;q=p+perp*(math.cos(ang)*ww)
     vs.append((q.x,side*(h+.018+rise*math.sin(ang)),q.y))
   for i in range(len(run)-1):
    for j in range(segments):fs.append((i*segments+j,i*segments+(j+1)%segments,(i+1)*segments+(j+1)%segments,(i+1)*segments+j))
   fs.extend([tuple(reversed(range(segments))),tuple((len(run)-1)*segments+j for j in range(segments))])
   mesh(name,vs,fs,mat,smooth=True)

def oval(name,x,z,width,height,depth,at,mat=2):
 for side in (-1,1):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1,location=(x,-side*at,z))
  o=bpy.context.object;o.name=name;o.scale=(width,depth,height)
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  for m in mats:o.data.materials.append(m)
  for p in o.data.polygons:p.material_index=mat;p.use_smooth=True
  parts.append(o)

def leaf_relief(name,points,width,base,mat=2):
 pts=path_curve(points,5);N=len(pts)
 for side in (-1,1):
  vs=[];fs=[]
  for i,p in enumerate(pts):
   t=(pts[min(N-1,i+1)]-pts[max(0,i-1)]).normalized();perp=Vector((-t.y,t.x));shape=max(.02,math.sin(math.pi*i/(N-1)))**.75
   for across in (-1,0,1):
    q=p+perp*(across*width*shape)
    vs.append((q.x,side*(base+.09+(.36 if across==0 else 0)*shape),q.y))
  for i in range(N-1):
   for j in range(2):fs.append((3*i+j,3*i+j+1,3*(i+1)+j+1,3*(i+1)+j))
  ob=mesh(name,vs,fs,mat,closed=False,smooth=True)
  for face in ob.data.polygons:
   if face.normal.y*(-side)<0:face.flip()
  bpy.context.view_layer.objects.active=ob
  mod=ob.modifiers.new('Cast leaf thickness','SOLIDIFY');mod.thickness=.10;mod.offset=-1
  bpy.ops.object.modifier_apply(modifier=mod.name)

if NUMBER==4:
 lathe('Cast fluted butt cap',[(-113.934,.05),(-113,1.0),(-111.3,2.30),(-109,2.72),(-106.8,2.15),(-104,1.5)],2,40)
 for a in range(8):
  ang=math.tau*a/8
  # Quiet longitudinal fluting of the counterweight.
  vs=[]
  for z,r in [(-112,1.8),(-110,2.70),(-108,2.61),(-106,1.98)]:
   for d in (-.025,.025):vs.append(((r+.025)*math.cos(ang+d),(r+.025)*math.sin(ang+d),z))
  o=mesh('Butt cap chased flute',vs,[(0,1,3,2),(2,3,5,4),(4,5,7,6)],5,closed=False)
  for f in o.data.polygons:
   if f.normal.dot(Vector((f.center.x,f.center.y,0)))<0:f.flip()
 # Reference 1 crescents open OUTWARD: their waists are near the central stem,
 # and both pointed horns sweep away from it. The first draft reversed this.
 def inner_width(z):return 24-15*math.sin(math.pi*(z-50)/46)
 def outer_width(z):return 24-9*math.sin(math.pi*(z-50)/46)+.005
 def ch(z):
  t=max(.015,min(1,(z-50)/5,(96-z)/5));return .67*t*t*(3-2*t)
 bases=[]
 for side in (-1,1):
  rows=[]
  for j in range(129):
   z=50+46*j/128;i=inner_width(z);o=outer_width(z)
   rows.append((z,side*o if side<0 else i,side*i if side<0 else o))
  ob=blade('Outward opening forged crescent',rows,ch,side);bases.append(ob)
  # Fine recessed chase and a narrow polished bead sit behind the honed edge.
  path=[(side*inner_width(z)+side*1.12,z) for z in [55,59,64,69,74,79,84,89,93]]
  samp=surface_sampler([ob]);relief('Crescent fine chased inner bead',path,.105,.045,5,samp)
  # Peened fasteners follow the structural heel; no large flat support triangles.
  for z in (66,70,74,78,82):
   x=side*(inner_width(z)+.55);rivet(x,z,ch(z)+.02,.16)
 def spear_width(z):
  if z<83:return 2.45+(z-76)/7*1.75
  return .018+4.182*(116-z)/33
 sh=lambda z:.78*min(1,max(.015,(116-z)/7))
 rows=[(z,-spear_width(z),spear_width(z)) for z in [76+j*40/160 for j in range(161)]]
 spear=blade('Straight ground central diamond spear',rows,sh,double=True)
 # Narrow central casting, two scroll-shaped bridges and folded acanthus leaves.
 root=plate('Sculpted central mounting socket',smooth_outline([(-2.1,49),(-3.1,55),(-3.1,62),(-2.8,69),(-2.1,76),(0,81),(2.1,76),(2.8,69),(3.1,62),(3.1,55),(2.1,49)]),1.05,2,.15)
 relief('Socket centre moulding',[(0,49),(0,54),(0,59)],.48,.25,5,base=1.08)
 for side in (-1,1):
  # Cast dragon bodies curl around the shaft and visibly join the blade heels.
  curve=[(side*1.1,53),(side*4,55),(side*4.7,59),(side*2.8,63),(side*3.5,67),(side*7,69),(side*11.3,69)]
  relief('Cast dragon curving neck',curve,.80,.50,2,base=1.02,steps=9)
  relief('Dragon spine highlight',curve,.18,.10,5,base=1.54,steps=9)
  upper=[(side*1.2,65),(side*2.7,71),(side*5.9,76),(side*8.7,76.7),(side*11,75.2)]
  relief('Cast upper scroll arm',upper,.68,.39,2,base=.87,steps=9)
  # Dark channels and overlapping leaf-shaped scales give genuine cast relief.
  for j in range(7):
   z=55+j*1.65;x=side*(2.7+1.1*math.sin(j*.86))
   leaf_relief('Overlapping dragon scale',[(x-side*.7,z-1),(x,z),(x+side*.7,z+.8)],.46,1.56,5 if j%3==0 else 2)
  for line,ww in [([(4.7,58),(7.1,61),(8.1,65)],1.05), ([(5,62),(8.9,64),(10.2,67)],1.10), ([(4,71),(6.4,72.7),(9.1,73)],1.1), ([(2.1,51),(4.4,52.2),(5.9,54.6)],.70)]:
   leaf_relief('Chased acanthus blade support',[(side*x,z) for x,z in line],ww,1.16)
   relief('Acanthus fine central vein',[(side*x,z) for x,z in line],.105,.06,5,base=1.58)
  # Paired small sculpted dragon masks: brow, muzzle, nostril and swept horns.
  oval('Dragon mask cranium',side*7.8,69.6,1.3,1.7,.48,1.12,2)
  oval('Dragon elongated muzzle',side*9.3,68.9,1.48,.57,.34,1.33,2)
  oval('Dragon nostril recess',side*10,69.05,.18,.12,.035,1.65,6)
  oval('Dragon eye socket',side*8.35,70.2,.30,.16,.045,1.57,6)
  oval('Dragon polished eye',side*8.4,70.2,.095,.08,.055,1.60,5)
  relief('Dragon heavy brow',[(side*7.2,70.55),(side*8.05,70.55),(side*8.9,70.18)],.21,.11,5,base=1.60)
  relief('Dragon swept horn',[(side*6.9,70.5),(side*5.6,72.3),(side*6.1,74.2)],.33,.28,2,base=1.48)
  relief('Dragon jaw chased line',[(side*7.7,68.2),(side*9.0,68.22),(side*10.2,68.65)],.10,.045,6,base=1.53)
  relief('Dragon curling whisker',[(side*9.9,68.5),(side*11.2,67.8),(side*10.8,66.4),(side*9.8,66.1)],.15,.13,5,base=1.45)
 # Central blossom terminates the join below the spear; small petals, not diamonds.
 oval('Central cast seal',0,73.8,1.55,2.2,.42,1.2,6)
 for j in range(8):
  a=math.tau*j/8;leaf_relief('Lotus seal petal',[(0,73.8),(.85*math.cos(a),73.8+1.1*math.sin(a)),(1.45*math.cos(a),73.8+1.8*math.sin(a))],.34,1.59,5)
 oval('Seal centre',0,73.8,.39,.42,.19,1.80,2)
 # The spear remains dark tempered steel with only a thin ground central ridge.
 samp=surface_sampler([spear])
 for side in (-1,1):relief('Spear etched ridge border',[(side*.35,82),(side*.45,91),(side*.32,104),(side*.08,112)],.055,.023,1,samp)
else:
 # Trace reference 2 around its actual shaft axis, ignoring the illustrated grip.
 # The tip stays nearly on-axis; the first draft bent the entire head sideways.
 axis=Vector((.672,-.74055));axis.normalize();cross=Vector((-axis.y,axis.x));origin=Vector((226,201))
 tip=Vector((393,5));SCALE=(116-47)/(tip-origin).dot(axis)
 def P(point):
  d=Vector(point)-origin;return (-d.dot(cross)*SCALE*1.18,47+d.dot(axis)*SCALE*1.15)
 outline=[(222,198),(236,185),(246,172),(254,160),(260,151),(248,144),(233,139),(255,136),(264,130),(245,127),(234,124),(258,121),(268,116),(257,106),(244,95),(269,108),(276,110),(278,101),(281,67),(286,101),(291,107),(303,98),(320,85),(332,73),(335,57),(341,68),(352,60),(365,44),(381,24),(393,5),(388,44),(382,71),(374,94),(363,111),(351,115),(345,129),(334,124),(329,135),(319,140),(312,136),(307,138),(301,146),(306,156),(317,169),(331,181),(312,174),(292,156),(282,157),(274,167),(261,178),(246,188),(230,207)]
 # Broad face is warm dark bronze; ground perimeter and sculpted lattice are bright.
 # Round only the long cutting contour; keep purposeful crown points crisp.
 a=outline.index((393,5));b=outline.index((351,115))
 smooth_edge=[tuple(v) for v in path_curve(outline[a:b+1],5)]
 outline=outline[:a]+smooth_edge+outline[b+1:]
 tips={(233,139),(234,124),(244,95),(281,67),(335,57),(393,5),(331,181)}
 rounded=[]
 for i,q in enumerate(outline):
  if q in tips:rounded.append(q);continue
  prev=Vector(outline[(i-1)%len(outline)]);cur=Vector(q);nxt=Vector(outline[(i+1)%len(outline)])
  entry=cur+(prev-cur)*.23;leave=cur+(nxt-cur)*.23
  for j in range(5):
   t=j/4;r=(1-t)**2*entry+2*(1-t)*t*cur+t*t*leave;rounded.append(tuple(r))
 outline=rounded
 body=plate('Photo traced swept and pierced glaive', [P(q) for q in outline],.82,0,0)
 # Organic lancet openings, placed in the broad web with generous intact ligaments.
 holes=[[(311,116),(318,107),(327,105),(331,110),(327,120),(319,127),(314,126)],[(334,101),(340,91),(351,84),(359,85),(360,92),(351,104),(341,109)],[(363,72),(366,61),(374,51),(380,47),(377,62),(372,74),(368,80)]]
 for points in holes:
  cutter=plate('Pierced leaf cutter',smooth_outline([P(q) for q in points],5),3,0,0)
  bpy.context.view_layer.objects.active=body;mod=body.modifiers.new('Organic pierced lancet','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
  bpy.ops.object.modifier_apply(modifier=mod.name);parts.remove(cutter);bpy.data.objects.remove(cutter,do_unlink=True)
 # Bevel the actual forged body and opening walls, preserving their solid thickness.
 bpy.context.view_layer.objects.active=body;mod=body.modifiers.new('Ground edge and lancet rims','BEVEL');mod.width=.38;mod.segments=3;mod.material=1;mod.affect='EDGES';mod.use_clamp_overlap=False
 bpy.ops.object.modifier_apply(modifier=mod.name)
 # Keep a strong web but grind the actual external perimeter to a knife edge.
 # Hole walls retain full thickness; they are not cutting surfaces.
 boundary=[Vector(P(q)) for q in outline]
 for v in body.data.vertices:
  p=Vector((v.co.x,v.co.z));dist=1000
  for j,a in enumerate(boundary):
   b=boundary[(j+1)%len(boundary)];ab=b-a
   t=max(0,min(1,(p-a).dot(ab)/max(ab.length_squared,1e-8)))
   dist=min(dist,(p-a-ab*t).length)
  if dist<.40:v.co.y=math.copysign(.013+(abs(v.co.y)-.013)*max(0,min(1,dist/.40)),v.co.y)
  if v.co.z>119:v.co.y*=max(.035,(126.35-v.co.z)/7.35)
 body.data.update();finish_normals(body)
 # A planar forged face must keep a planar normal after triangulation.
 # Smooth only the small perimeter bevels; broad faces remain exactly flat.
 for face in body.data.polygons:face.use_smooth=abs(face.normal.y)<.985
 mod=body.modifiers.new('Broad plane weighted normals','WEIGHTED_NORMAL');mod.keep_sharp=True;bpy.ops.object.modifier_apply(modifier=mod.name)
 support=surface_sampler([body])
 tracery_script=W/'polearm5_filigree.py'
 exec(compile(tracery_script.read_text(),str(tracery_script),'exec'),globals(),globals())
 # Small flush pins reinforce the layered collar; raised jewel is metal, no glow.
 for q in [(237,193),(250,180),(263,163),(280,129),(305,99)]:
  x,z=P(q);h=support(x,z)
  if h is not None:rivet(x,z,h+.11,.21)
 # Blade socket is faceted and interlocks with the head, preserving hand clearance.
 collar=plate('Cast slotted neck sleeve',smooth_outline([(-2,43.8),(-3,48),(-3.1,53),(0,57),(3.1,53),(3,48),(2,43.8)]),1.05,2,.18)
 for side in (-1,1):relief('Neck sleeve chased border',[(side*1.4,45),(side*2,49),(side*1.5,53),(0,55)],.16,.10,5,base=1.07)
 # Matching pointed finial and miniature pierced-looking dark field at the butt.
 widths=[(-113.934,.02),(-111.5,1.4),(-108,3.1),(-104,3.35),(-101,1.3),(-99,1.1)]
 rows=[(z,-interpolate(widths,z),interpolate(widths,z)) for z in [-113.934+j*14.934/56 for j in range(57)]]
 ob=blade('Matched leaf shaped counterweight',rows,lambda z:.57*min(1,max(.02,(z+113.934)/4)),double=True)
 sup=surface_sampler([ob])
 for side in (-1,1):relief('Finial sculpted leaf vein',[(0,-112),(side*1.9,-108),(side*1.7,-104),(0,-100)],.14,.07,5,sup)
