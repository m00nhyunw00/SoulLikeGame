"""Authored PBR white-silver surface. New deterministic maps, not a reused atlas."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
P=Path(__file__).parent;N=2048;rng=np.random.default_rng(30324)
def noise(size):
    return np.asarray(Image.fromarray(rng.random((size,size),dtype=np.float32)).resize((N,N),Image.Resampling.BICUBIC)).copy()-.5
large=noise(9);medium=noise(64);hammer=noise(300);fine=noise(1000)
scuff=Image.new('L',(N,N));draw=ImageDraw.Draw(scuff)
for i in range(3800):
    x,y=rng.integers(0,N,2);length=rng.integers(3,70);slope=rng.uniform(-.65,.65)
    draw.line((int(x),int(y),int(x+length*slope),int(y+length)),fill=int(rng.integers(20,135)),width=1 if i%8 else 2)
scratches=np.asarray(scuff,dtype=np.float32)/255
scuffsoft=np.asarray(scuff.filter(ImageFilter.GaussianBlur(1.2)),dtype=np.float32)/255
patina=np.clip((medium+.20*large-.08)*2.4,0,1)
base=.842+.010*large+.006*medium+.002*fine-.014*patina-.035*scratches
rough=.405+.005*large+.006*medium+.003*hammer+.002*fine+.009*patina-.06*scratches+.03*scuffsoft
height=.010*hammer+.014*fine-.20*scratches-.025*scuffsoft
dy,dx=np.gradient(height);normal=np.stack((-dx,-dy,np.ones_like(dx)),axis=-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
color=np.stack((base*.993,base,base*1.008),axis=-1)
orm=np.stack((1-.065*patina,np.clip(rough,.20,.65),np.ones_like(base)),axis=-1)
for suffix,a in [('D',color),('N',normal*.5+.5),('ORM',orm)]:Image.fromarray(np.uint8(np.clip(a,0,1)*255)).save(P/f'T_knight_03_Metal_{suffix}.png')
print('White-silver PBR maps saved; roughness range',float(rough.min()),float(rough.max()))
y,x=np.mgrid[:N,:N].astype(np.float32)
warp=np.sin(x*np.pi*.52);weft=np.sin(y*np.pi*.52)
weave=.035*(warp+weft)+.03*hammer
base=.775+.018*large+.01*medium+.012*(warp+weft)
dy,dx=np.gradient(weave);normal=np.stack((-dx,-dy,np.ones_like(dx)),axis=-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
color=np.stack((base*.99,base,base*1.008),axis=-1);orm=np.stack((np.ones_like(base),.83+.025*medium,np.zeros_like(base)),axis=-1)
for suffix,a in [('D',color),('N',normal*.5+.5),('ORM',orm)]:Image.fromarray(np.uint8(np.clip(a,0,1)*255)).save(P/f'T_knight_03_Cloth_{suffix}.png')
