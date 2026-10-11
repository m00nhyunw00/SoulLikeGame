"""Technical depth/normal bake from the dedicated unlit lion sculpt source.
No photograph colors or lighting are projected onto the finished shield.
"""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
W=Path(__file__).resolve().parent
N=2048
x=np.linspace(-34,34,N,dtype=np.float32)[None,:]
z=np.linspace(54,-52,N,dtype=np.float32)[:,None]
source=Image.open(W/'Shield4_Lion_HeightSource.png').convert('L').resize((2048,2048),Image.Resampling.LANCZOS)
def field(im):
 a=np.asarray(im,dtype=np.float32)/255
 u=np.broadcast_to((x/62+.5)*(N-1),(N,N));v=np.broadcast_to((.5-z/66)*(N-1),(N,N))
 inside=(u>=0)&(u<N-1)&(v>=0)&(v<N-1)
 ui=np.clip(u.astype(np.int32),0,N-2);vi=np.clip(v.astype(np.int32),0,N-2)
 du=np.clip(u-ui,0,1);dv=np.clip(v-vi,0,1)
 return ((1-du)*(1-dv)*a[vi,ui]+du*(1-dv)*a[vi,ui+1]+(1-du)*dv*a[vi+1,ui]+du*dv*a[vi+1,ui+1])*inside
a=field(source.filter(ImageFilter.GaussianBlur(1.0)))
g=field(source.filter(ImageFilter.GaussianBlur(6.0)))
lion=np.clip((a-.017)/.095,0,1)
macro_lion=np.clip((g-.017)/.095,0,1)
height=(.20*macro_lion+1.35*g)*macro_lion
fine=(.20*lion+1.35*a)*lion
# Clean chiselled border is depth data made from explicit design curves.
engraving=Image.new('L',(N,N));draw=ImageDraw.Draw(engraving)
raised=Image.new('L',(N,N));rd=ImageDraw.Draw(raised)
def px(p):return ((p[0]+34)/68*(N-1),(54-p[1])/106*(N-1))
def stroke(points,width=.15,image_draw=draw):
 image_draw.line([px(p) for p in points],fill=255,width=max(1,round(width*N/68)),joint='curve')
def bezier(points,steps=80):
 p=np.array(points,float);out=[]
 for t in np.linspace(0,1,steps):
  q=p.copy()
  for k in range(len(p)-1,0,-1):q[:k]=(1-t)*q[:k]+t*q[1:k+1]
  out.append(tuple(q[0]))
 return out
# Chased perimeter: broad shadowed channels with narrow cast shoulders, shaped
# to the existing heater outline. The approved lion sculpt is protected below.
def half_width(zz):
 if zz>=45:return 32-.007*(zz-45)**2
 return max(.12,32*max(0,1-((45-zz)/97)**2.9)**.70)
for s in (-1,1):
 perimeter=[(s*.941*half_width(zz),zz*.973) for zz in np.linspace(42,-44,150)]
 stroke(perimeter,.48,rd);stroke(perimeter,.19)
 inner=[(s*.899*half_width(zz),zz*.955) for zz in np.linspace(31,-39,130)]
 stroke(inner,.32,rd);stroke(inner,.13)
 # Shoulder scrollwork surrounds each round boss and curls toward the crest.
 shoulder=bezier([(s*26.9,33.0),(s*19.2,34.0),(s*17.5,42.8),(s*23.2,45.0)])
 stroke(shoulder,.50,rd);stroke(shoulder,.26)
 scroll=bezier([(s*23.2,45),(s*27.5,45.0),(s*28.7,40.8),(s*25.4,41.9),(s*25.3,43.6)])
 stroke(scroll,.44,rd);stroke(scroll,.23)
 # Tapered, pointed leaves emerge from one flowing shoulder stem.
 for shift in (0,2.8):
  leaf=bezier([(s*(20.6+shift*.20),40.0-shift),(s*17.0,42.8-shift),(s*18.2,44.3-shift)])+bezier([(s*18.2,44.3-shift),(s*20.3,42.8-shift),(s*(20.6+shift*.20),40.0-shift)])
  stroke(leaf,.38,rd);stroke(leaf,.16)
 stem=bezier([(s*26.9,33),(s*24.2,29.5),(s*28.6,26),(s*26.5,22)])
 stroke(stem,.42,rd);stroke(stem,.22)
 curl=bezier([(s*26.5,22),(s*24.9,21.2),(s*24.5,24.5),(s*26.1,24)])
 stroke(curl,.36,rd);stroke(curl,.17)
 top=[(s*8.5,46.7),(s*13,46.25),(s*17,45.7)]
 stroke(top,.36,rd);stroke([(s*8.6,45.8),(s*13,45.35),(s*16.9,44.8)],.20)
 # Repeated paired cuts give the narrow rim a deliberate engraved rhythm.
 for zz in np.arange(-36,32,4.2):
  wx=half_width(float(zz))
  stroke([(s*(wx*.965),zz+1),(s*(wx*.943),zz),(s*(wx*.965),zz-.9)],.18)
 # Broader angular double frame under the mane, as in the reference photo.
 lower=[(s*22.2,-28),(s*16.5,-34.5),(s*13,-33.8),(s*9.4,-38.6),(s*6.8,-37.4),(s*3.9,-41.4)]
 stroke(lower,.58,rd);stroke(lower,.25)
 stroke([(s*20.8,-28.3),(s*16.4,-32.7),(s*12.4,-32),(s*9.1,-36.3),(s*6.4,-35.3)],.20)
 foot=bezier([(s*3.8,-42.7),(s*8.2,-44.2),(s*9.4,-40.5),(s*7,-40.4),(s*6.5,-42.1)])
 stroke(foot,.42,rd);stroke(foot,.21)
# Upper escutcheon removed at the user's request; keep uninterrupted bronze.
eng=np.asarray(engraving.filter(ImageFilter.GaussianBlur(.7)),dtype=np.float32)/255
orn=np.asarray(raised.filter(ImageFilter.GaussianBlur(1.2)),dtype=np.float32)/255
# No new chasing crosses or alters the approved lion, including its silhouette.
lion_guard=np.asarray(Image.fromarray(np.uint8(lion>.02)*255).filter(ImageFilter.MaxFilter(11)),dtype=np.float32)/255
eng*=1-lion_guard;orn*=1-lion_guard
fine=fine-.085*eng+.11*orn
np.save(W/'shield4_macro_height.npy',height.astype(np.float32))
residual=np.clip(fine-height,-.11,.11)
dy,dx=np.gradient(residual)
normal=np.stack([-dx*N/68,-dy*N/106,np.ones_like(a)],-1)
normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
Image.fromarray(np.uint8(np.clip(normal*.5+.5,0,1)*255)).save(W/'T_Shield4_ReliefNormal.png')
lion_cavity=np.clip(.45+.55*a+2.8*(a-g),.16,1)
ao=np.clip(.86*(1-lion)+lion*lion_cavity-.65*eng+.08*orn,.16,1)
wear=np.clip(.42+.58*g+.48*orn,0,1)
# Deterministic, restrained oxidation and vertical polishing wear on the plate.
# Alpha is material variation only; it never displaces the shield silhouette.
rng=np.random.default_rng(410)
def noise_field(size,blur):
 im=Image.fromarray(rng.integers(0,256,(size,size),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC)
 return (np.asarray(im.filter(ImageFilter.GaussianBlur(blur)),dtype=np.float32)/255-.5)*2
patina=np.clip(.56+.15*noise_field(18,12)+.035*noise_field(100,3),.12,.94)
# Directional wear on the surrounding plate follows the reference's brushed,
# aged bronze. Protect every channel of the approved lion.
grain_image=Image.fromarray(rng.integers(0,256,(90,430),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC)
grain=(np.asarray(grain_image.filter(ImageFilter.GaussianBlur(.6)),dtype=np.float32)/255-.5)*2
streak_image=Image.fromarray(rng.integers(0,256,(18,170),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC)
streak=(np.asarray(streak_image.filter(ImageFilter.GaussianBlur(1.0)),dtype=np.float32)/255-.5)*2
width_at_z=np.where(z>=45,32*np.sqrt(np.maximum(0,1-((z-45)/7)**2)),32*np.maximum(0,1-(np.maximum(0,45-z)/97)**2.9)**.70)
edge_distance=np.maximum(0,width_at_z-np.abs(x))
edge_patina=np.exp(-edge_distance/1.5)
plate_only=1-lion_guard
patina=np.clip(patina+plate_only*(.035*grain+.025*streak-.23*edge_patina),.06,.95)
Image.fromarray(np.uint8(np.stack([np.clip(lion+orn,0,1),ao,wear,patina],-1)*255)).save(W/'T_Shield4_ReliefMasks.png')
print('Shield4 technical maps baked',height.shape,'height cm',float(height.min()),float(height.max()))
