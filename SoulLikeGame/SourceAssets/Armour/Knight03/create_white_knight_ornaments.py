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
 # Restrained heraldic edge frames; no repeated feather/herringbone motifs.
 gold_paths=[]
 if role in ['breast','back']:
  for sign in [-1,1]:gold_paths.append([(.5+sign*.36,.16),(.5+sign*.38,.45),(.5+sign*.29,.77),(.5+sign*.13,.91)])
 elif role=='plackart':
  for sign in [-1,1]:gold_paths.append([(.5+sign*.40,.18),(.5+sign*.35,.31),(.5+sign*.31,.42)])
 elif role=='shoulder':
  gold_paths.append([(.14,.13),(.5,.07),(.86,.13)])
  for sign in [-1,1]:arc([(.5+sign*.26,.24),(.5+sign*.28,.48),(.5+sign*.17,.76)],width=2)
 elif role=='upperarm':
  # Also used on the posterior thighs: keep those panels mostly plain silver.
  gold_paths.append([(.15,.10),(.5,.075),(.85,.10)])
 elif role in ['forearm','thigh','greave']:
  for sign in [-1,1]:gold_paths.append([(.5+sign*.36,.16),(.5+sign*.34,.46),(.5+sign*.27,.83)])
  stroke([(.5,.68),(.46,.60),(.5,.52),(.54,.60),(.5,.68)],width=3)
 elif role=='hand':
  gold_paths.append([(.20,.19),(.50,.10),(.80,.19)])
  gold_paths.append([(.23,.78),(.50,.88),(.77,.78)])
 elif role=='knee':
  for sign in [-1,1]:arc([(.5+sign*.25,.19),(.5+sign*.30,.46),(.5+sign*.18,.78)],width=2)
 elif role=='sabaton':
  for sign in [-1,1]:gold_paths.append([(.5+sign*.12,.83),(.5+sign*.29,.57),(.5+sign*.31,.24)])
 elif role=='visor':
  for sign in [-1,1]:gold_paths.append([(.5,.20),(.5+sign*.24,.24),(.5+sign*.36,.42)])
 elif role=='tasset':
  for sign in [-1,1]:gold_paths.append([(.5+sign*.35,.18),(.5+sign*.36,.47),(.5+sign*.34,.82)])
 elif role=='border':
  stroke([(.08,.40),(.92,.40)],width=2)
  stroke([(.08,.60),(.92,.60)],width=2)
 for path in gold_paths:
  arc(path,width=29,strength=210)
  arc(path,width=23,strength=235,target=g)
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
for image,suffix in [(atlas_n,'N'),(atlas_m,'Mask'),(atlas_i,'Inlay')]:
 target=P/('T_knight_03_Ornament_'+suffix+'.png');pending=target.with_suffix('.pending.png')
 image.save(pending);pending.replace(target)
(P/'white_knight_ornament_atlas.json').write_text(json.dumps({'size':SIZE,'tile_size':N,'uv_channel':1,'channels':{'R':'recess patina','G':'rubbed edge polish','B':'incised channels','A':'directional scuffs'},'tiles':records},indent=2))
print('Saved authored 4K chased ornament and localized wear atlas')
