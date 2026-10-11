"""Continuous blade sculpture sampled from the restored reference.

Executed before blade triangulation in rebuild_boss_polearm5.py. This changes
actual surface height and normals, rather than adding wire-like pieces.
"""
import numpy as np
for name,col,rough in [('SculptedHead',(.22,.145,.055),.4),('SculptedEdge',(.30,.21,.085),.31)]:
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=1;bs.inputs['Roughness'].default_value=rough
 mats.append(m)

guide=bpy.data.images.load(str(W/'T_Polearm5_ReliefGuide.png'),check_existing=True)
guide.colorspace_settings.name='Non-Color'
IW,IH=guide.size;pixels=np.empty(IW*IH*4,dtype=np.float32);guide.pixels.foreach_get(pixels);pixels=pixels.reshape(IH,IW,4)
def photo_point(q):
 return photo_origin+axis*((q.y-44)/photo_scale)-cross*(q.x/photo_scale)
def sample_guide(q):
 p=photo_point(q);x=p.x/400*(IW-1);y=(1-p.y/460)*(IH-1)
 rgb=np.zeros(3)
 for dx,dy,weight in [(0,0,4),(-2,0,2),(2,0,2),(0,-2,2),(0,2,2),(-2,-2,1),(-2,2,1),(2,-2,1),(2,2,1)]:
  xx=max(0,min(IW-2,x+dx));yy=max(0,min(IH-2,y+dy));ix=int(xx);iy=int(yy);a=xx-ix;b=yy-iy
  rgb+=weight*((1-a)*(1-b)*pixels[iy,ix,:3]+a*(1-b)*pixels[iy,ix+1,:3]+(1-a)*b*pixels[iy+1,ix,:3]+a*b*pixels[iy+1,ix+1,:3])
 rgb/=16
 value=float(rgb@np.array([.2126,.7152,.0722]))
 if rgb[2]-rgb[0]>.10 and value>.50:value=.10
 return max(0,min(1,(value-.08)/.84))

centre_curve=path_curve([P(p) for p in [(240,193),(256,176),(269,158),(276,144),(286,129),(304,114),(321,91),(333,63)]],9)

# Analytic curved ribs share the blade's vertices. Unlike displacement from
# photographed lighting, these remain smooth under a moving real light.
ribs=[
 ([(238,195),(253,179),(267,163),(275,145),(282,130),(300,119),(318,100),(332,75),(334,61)],.53,.23),
 ([(245,191),(262,176),(280,161),(291,145),(304,133),(321,116),(336,95),(339,73)],.50,.20),
 ([(252,183),(265,171),(278,154),(282,140),(291,126),(307,112),(324,91),(334,61)],.32,.15),
 ([(290,117),(303,118),(316,121),(329,118),(342,107),(357,87),(373,57),(390,12)],.57,.18),
 ([(298,130),(313,138),(325,137),(339,130),(351,116),(363,91),(380,48),(391,11)],.48,.17),
 ([(302,137),(306,148),(317,164),(327,180)],.55,.22),
 ([(298,117),(283,120),(274,128),(268,138),(271,149),(280,158)],.55,.25),
 ([(289,113),(276,117),(265,123),(257,134),(260,145),(270,157)],.50,.19),
 ([(277,123),(280,111),(282,91),(281,65)],.48,.22),
 ([(272,128),(261,117),(249,106),(237,94)],.50,.21),
 ([(267,134),(254,126),(238,123)],.43,.20),
 ([(266,138),(252,137),(234,139)],.43,.19),
 ([(269,148),(258,147),(248,146)],.36,.14),
 # Unequal arches on the central shell, following the reference's swept cells.
 ([(326,82),(332,81),(337,83),(341,91)],.40,.16),
 ([(319,91),(328,89),(335,94),(339,104)],.44,.18),
 ([(310,103),(320,99),(329,104),(333,117)],.44,.19),
 ([(300,113),(310,108),(319,113),(324,128)],.44,.18),
 ([(289,123),(299,118),(309,123),(315,138)],.42,.17),
 ([(280,134),(289,132),(299,138),(307,153)],.40,.16),
 ([(275,144),(282,145),(290,154),(297,162)],.40,.17),
 ([(267,161),(275,166),(281,163)],.36,.14),
 ([(259,172),(266,177),(271,174)],.34,.14),
 ([(250,183),(256,186),(259,182)],.33,.13),
 # Only two light reinforcement arches on the outer crescent.
 ([(354,57),(362,61),(374,65),(384,66)],.44,.16),
 ([(343,73),(353,78),(366,83),(378,85)],.45,.16),
]
segments=[]
for path,width,rise in ribs:
 curve=path_curve([P(p) for p in path],8)
 for i,a in enumerate(curve[:-1]):
  b=curve[i+1];segments.append((a,b,width,rise))
RA=np.array([[a.x,a.y] for a,b,w,r in segments]);RD=np.array([[b.x-a.x,b.y-a.y] for a,b,w,r in segments])
RL=(RD*RD).sum(1);RW=np.array([w for a,b,w,r in segments]);RH=np.array([r for a,b,w,r in segments])

def rib_height(q):
 delta=np.array([q.x,q.y])-RA
 t=np.clip((delta*RD).sum(1)/np.maximum(RL,1e-10),0,1)
 dist2=((delta-RD*t[:,None])**2).sum(1)
 return float(np.max(RH*np.exp(-dist2/(RW*RW))))

# Rounded sunk cells give the crown its sculpted, organic construction.
# They never open through the blade or use a separate black material.
cells=[(278,119,1.1,1.4,-18),(270,123,1.05,1.15,-35),(264,129,.9,1.1,-50),
 (263,137,1.0,1.0,0),(265,144,.85,1.05,25),(271,152,.95,1.10,35),
 (277,146,1.15,1.65,20),(284,138,1.15,1.50,25),(294,128,1.05,1.8,30),
 (305,120,1.10,1.85,30),(315,111,1.05,1.65,20),(326,99,1.0,1.6,20),
 (333,88,.8,1.4,12)]
cell_data=[]
for x,y,rx,rz,angle in cells:
 q=Vector(P((x,y)));a=math.radians(angle);cell_data.append((q,rx,rz,math.cos(a),math.sin(a)))
def cell_depth(q):
 depth=0
 for c,rx,rz,co,si in cell_data:
  delta=q-c;x=delta.x*co-delta.y*si;z=delta.x*si+delta.y*co
  radius=(x/rx)**2+(z/rz)**2
  depth=max(depth,.23*math.exp(-radius*1.5))
 return depth

# Two shallow, solid-bottom chased insets on the broad crescent. Their soft
# shoulders meet the blade, unlike the former oversized cut-through holes.
blade_insets=[(Vector(P((350,91))),2.0,2.8,math.radians(32)),(Vector(P((338,117))),1.6,2.25,math.radians(28))]
def inset_depth(q):
 result=0
 for p,rx,rz,a in blade_insets:
  d=q-p;co=math.cos(a);si=math.sin(a);x=d.x*co-d.y*si;z=d.x*si+d.y*co
  radius=(x/rx)**2+(z/rz)**2
  result=max(result,.21*math.exp(-radius*1.65))
 return result

def sculpted_finish(q,d):
 # A continuous worn-bronze gradient follows the actual sculpture; no separate
 # bright wire material and no opaque black decal on the sunk portions.
 spine=min(1,shell_mass(q)/.31)
 crown=math.exp(-((q.y-69)/11)**4)*math.exp(-(q.x/15)**4)
 panel=max(spine,crown)
 rib=min(1,rib_height(q)/.19)
 cavity=min(1,(cell_depth(q)+inset_depth(q))/.20)
 tone=.79-.29*panel+.32*rib-.21*cavity
 wear=max(rib,min(1,d/.92)*.2)
 edge=min(1,max(0,(d-.8)/.8));edge=edge*edge*(3-2*edge)
 tone=(1-edge)*.9+edge*tone
 return max(.30,min(.98,tone)),max(0,min(1,wear))
def shell_mass(q):
 best=1e9;parameter=0
 for i,a in enumerate(centre_curve[:-1]):
  b=centre_curve[i+1];d=b-a;t=max(0,min(1,(q-a).dot(d)/max(d.length_squared,1e-9)));dist=(q-a-d*t).length
  if dist<best:best=dist;parameter=(i+t)/(len(centre_curve)-1)
 width=2.0+2.0*math.sin(math.pi*parameter)**.8
 envelope=max(0,1-(best/width)**2)**2
 ends=min(1,parameter*8,(1-parameter)*9)
 return .56*envelope*max(0,ends)

def sculpted_height(q,d):
 fade=max(0,min(1,(q.y-52)/10));fade=fade*fade*(3-2*fade)
 # Continuous smooth sculpture: broad shell, shallow ribs and rounded cells.
 # Photographic highlights are not interpreted as bumps in the actual metal.
 relief=rib_height(q)-cell_depth(q)-inset_depth(q)
 dome=.24*(1-math.exp(-max(0,d)/3.5))
 h=.76+fade*(dome+shell_mass(q)+relief)
 # Blend the ground perimeter into the sculpted body; never displace the edge.
 edge=min(1,max(0,d/.92))
 h=.017+(max(.40,h)-.017)*edge
 if q.y>114:h*=max(.035,(124-q.y)/10)
 return h
