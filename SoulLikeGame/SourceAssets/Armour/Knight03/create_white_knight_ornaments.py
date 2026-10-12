"""Author a dedicated 4K detail atlas for fitted Knight03 plates.

The atlas is placed by panel role through UV1. Curved chased channels, restrained
raised leaves, abrasion and protected-seam patina are independent of UV0 metal.
No photograph or 2-series texture is pasted on the mesh.
"""
from pathlib import Path
import json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).parent;N=1024;SS=3;SIZE=N*4;rng=np.random.default_rng(30373)
atlas_n=Image.new('RGB',(SIZE,SIZE),(128,128,255));atlas_m=Image.new('RGBA',(SIZE,SIZE),(0,0,0,0));atlas_i=Image.new('L',(SIZE,SIZE))
roles=['neutral','breast','plackart','shoulder','upperarm','forearm','hand','thigh','knee','greave','sabaton','visor','tasset','back','border','neutral_spare']
records=[]
def bezier(ps,n=180):
 p=np.asarray(ps,dtype=float);t=np.linspace(0,1,n)[:,None]
 if len(p)==3:return (1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2]
 return (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
for tile,role in enumerate(roles):
 cuts=Image.new('L',(N*SS,N*SS));raised=Image.new('L',(N*SS,N*SS));inlay=Image.new('L',(N*SS,N*SS));d=ImageDraw.Draw(cuts);r=ImageDraw.Draw(raised);g=ImageDraw.Draw(inlay)
 def stroke(points,width=2,strength=215,target=d):
  a=np.asarray(points);target.line([(float(x*N*SS),float((1-y)*N*SS)) for x,y in a],fill=strength,width=width*SS,joint='curve')
 def arc(ps,**kw):stroke(bezier(ps),**kw)
 def leaf(cx,cy,sx,sy,flip=1):
  for side in [-1,1]:
   arc([(cx,cy),(cx+side*sx,cy+sy*.35),(cx+side*sx*.6,cy+sy*.80),(cx,cy+sy)],width=3,strength=180)
  arc([(cx,cy+.03*sy),(cx+.06*sx*flip,cy+.5*sy),(cx,cy+sy*.95)],width=3,strength=170,target=r)
  for t in [.23,.42,.60,.75]:
   for side in [-1,1]:arc([(cx,cy+sy*t),(cx+side*sx*.3,cy+sy*(t+.10)),(cx+side*sx*.62*math.sin(math.pi*t),cy+sy*(t+.13))],width=1,strength=150)
 if role=='breast':
  # The current separate breastplate occupies the full tile width. Converging
  # curved channels continue the forged ribs without a repeated leaf stamp.
  for sign in [-1,1]:
   for k in range(3):arc([(.5+sign*.018,.13),(.5+sign*(.08+k*.025),.33),(.5+sign*(.25+k*.045),.58),(.5+sign*(.29+k*.055),.92)],width=3 if k==0 else 2,strength=210)
 elif role=='plackart':
  for sign in [-1,1]:
   for k in range(3):arc([(.5+sign*.02,.12),(.5+sign*.045,.38),(.5+sign*(.33+k*.032),.37),(.5+sign*(.36+k*.028),.83)],width=2,strength=205)
 elif role in ['shoulder','upperarm','forearm','thigh']:
  for sign in [-1,1]:
   for k in range(3):arc([(.5+sign*.015,.08),(.5+sign*.06,.38),(.5+sign*(.26+k*.055),.45),(.5+sign*(.30+k*.045),.88)],width=3 if k==0 else 2,strength=195)
 elif role in ['knee','hand']:
  for k in [-1,0,1]:arc([(.5+k*.07,.14),(.5+k*.11,.46),(.5+k*.12,.84)],width=2,strength=185)
  for sign in [-1,1]:arc([(.5+sign*.05,.12),(.5+sign*.30,.35),(.5+sign*.40,.73),(.5+sign*.27,.88)],width=3,strength=190)
 elif role=='greave':
  for sign in [-1,1]:
   for k in range(2):arc([(.5+sign*.015,.10),(.5+sign*(.02+k*.06),.31),(.5+sign*(.22+k*.03),.50),(.5+sign*(.19+k*.05),.94)],width=2,strength=215)
 elif role=='sabaton':
  for sign in [-1,1]:arc([(.5+sign*.025,.96),(.5+sign*.07,.75),(.5+sign*.25,.45),(.5+sign*.30,.17)],width=2,strength=195)
 elif role=='visor':
  for sign in [-1,1]:
   arc([(.5,.12),(.5+sign*.10,.16),(.5+sign*.37,.24),(.5+sign*.36,.73)],width=3,strength=200)
 elif role=='tasset':
  arc([(.5,.12),(.5,.54),(.5,.90)],width=2,strength=190)
  for sign in [-1,1]:arc([(.5+sign*.08,.14),(.5+sign*.28,.46),(.5+sign*.27,.76),(.5+sign*.29,.92)],width=2,strength=195)
 elif role=='back':
  for sign in [-1,1]:
   for k in range(3):arc([(.5+sign*(.018+k*.012),.10),(.5+sign*(.07+k*.038),.40),(.5+sign*(.25+k*.052),.67),(.5+sign*(.23+k*.053),.92)],width=2,strength=210)
 elif role=='border':
  for i in range(12):
   cx=(i+.5)/12;leaf(cx,.16,.025,.67)
 # Selected narrow gilded channels sit inside wider incised grooves. The
 # remaining engraving stays silver: accents do not flood the white plate.
 gold_paths=[]
 if role=='breast':
  for sign in [-1,1]:gold_paths.append([(.5+sign*.020,.22),(.5+sign*.065,.42),(.5+sign*.15,.64),(.5+sign*.20,.87)])
 elif role=='plackart':
  for sign in [-1,1]:gold_paths.append([(.5+sign*.026,.16),(.5+sign*.07,.34),(.5+sign*.22,.43),(.5+sign*.30,.64)])
 elif role in ['forearm','thigh','greave']:
  for sign in [-1,1]:gold_paths.append([(.5+sign*.015,.20),(.5+sign*.05,.43),(.5+sign*.15,.60),(.5+sign*.18,.80)])
 elif role in ['knee','tasset']:
  for sign in [-1,1]:gold_paths.append([(.5,.24),(.5+sign*.13,.43),(.5+sign*.17,.68)])
 elif role=='back':
  for sign in [-1,1]:gold_paths.append([(.5+sign*.016,.20),(.5+sign*.05,.45),(.5+sign*.14,.68),(.5+sign*.20,.82)])
 for path in gold_paths:
  arc(path,width=5,strength=230)
  arc(path,width=2,strength=235,target=g)
 active=role not in ['neutral','neutral_spare']
 cut=np.asarray(cuts.filter(ImageFilter.GaussianBlur(.55*SS)).resize((N,N),Image.Resampling.LANCZOS),dtype=np.float32)/255
 relief=np.asarray(raised.filter(ImageFilter.GaussianBlur(1.2*SS)).resize((N,N),Image.Resampling.LANCZOS),dtype=np.float32)/255
 scratch=Image.new('L',(N,N));sd=ImageDraw.Draw(scratch)
 if active:
  # Scuffs collect on accessible hems and the convex plate center, not uniformly.
  for i in range(230):
   u=float(rng.uniform(.035,.965));v=float(rng.beta(.65,3.3))
   if i%4==0:v=1-v
   length=float(rng.uniform(.003,.030));slope=float(rng.uniform(-.9,.9))
   sd.line((u*N,v*N,(u+length*slope)*N,(v+length)*N),fill=int(rng.integers(25,150)),width=1)
 scuff=np.asarray(scratch,dtype=np.float32)/255
 yy,xx=np.mgrid[:N,:N].astype(np.float32);u=xx/(N-1);v=yy/(N-1)
 edge=np.minimum.reduce([u,1-u,v,1-v])
 low=np.asarray(Image.fromarray(rng.random((28,28),dtype=np.float32)).resize((N,N),Image.Resampling.BICUBIC))
 patina=(np.exp(-edge*95)*(.16+.48*low)+cut*.35)*active
 polishmask=(np.exp(-edge*145)*(.12+.32*(1-low))+scuff*.6)*active
 # Millimetre-scale relief, normal derivatives scaled to an ~25 cm plate.
 height=-cut*.075+relief*.052-scuff*.018
 gy,gx=np.gradient(height);normal=np.stack((-gx*N/25,gy*N/25,np.ones_like(gx)),axis=-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
 packed=np.stack([np.clip(patina,0,1),np.clip(polishmask,0,1),cut,scuff],axis=-1)
 pos=((tile%4)*N,(tile//4)*N)
 atlas_n.paste(Image.fromarray(np.uint8(np.clip(normal*.5+.5,0,1)*255)),pos)
 atlas_m.paste(Image.fromarray(np.uint8(np.clip(packed,0,1)*255)),pos)
 atlas_i.paste(inlay.filter(ImageFilter.GaussianBlur(.32*SS)).resize((N,N),Image.Resampling.LANCZOS),pos)
 records.append({'tile':tile,'role':role,'max_recess_cm':.075,'max_relief_cm':.052,'curve_supersampling':SS,'gold_inlaid_curves':len(gold_paths),'wear':'hem abrasion and protected-channel patina'})
atlas_n.save(P/'T_knight_03_Ornament_N.png');atlas_m.save(P/'T_knight_03_Ornament_Mask.png');atlas_i.save(P/'T_knight_03_Ornament_Inlay.png')
(P/'white_knight_ornament_atlas.json').write_text(json.dumps({'size':SIZE,'tile_size':N,'uv_channel':1,'channels':{'R':'recess patina','G':'rubbed edge polish','B':'incised channels','A':'directional scuffs'},'tiles':records},indent=2))
print('Saved authored 4K chased ornament and localized wear atlas')
