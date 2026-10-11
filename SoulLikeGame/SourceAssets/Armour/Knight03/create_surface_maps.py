"""Deterministic authored PBR microstructure; no reference colour atlas is reused."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
P=Path(__file__).resolve().parent
N=2048
rng=np.random.default_rng(303)
def noise(size):
    a=rng.random((size,size),dtype=np.float32)
    return np.asarray(Image.fromarray(a,mode='F').resize((N,N),Image.Resampling.BICUBIC)).copy()
def save(kind,base,rough,height,metal):
    dy,dx=np.gradient(height)
    normal=np.stack((-dx,-dy,np.ones_like(dx)),axis=-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    rgb=np.repeat(base[:,:,None],3,axis=2)
    orm=np.stack((np.ones_like(base),np.clip(rough,0,1),np.full_like(base,metal)),axis=-1)
    for suffix,arr in [('D',rgb),('N',normal*.5+.5),('ORM',orm)]:
        Image.fromarray(np.uint8(np.clip(arr,0,1)*255),'RGB').save(P/f'T_knight_03_{kind}_{suffix}.png')
    return {'base_min':float(base.min()),'base_max':float(base.max())}
large=noise(12)-.5;medium=noise(90)-.5;fine=noise(660)-.5
sc=Image.new('L',(N,N),0);draw=ImageDraw.Draw(sc)
for i in range(2300):
    x,y=map(int,rng.integers(0,N,2));length=int(rng.integers(5,85));slope=float(rng.uniform(-.8,.8))
    draw.line((x,y,x+length,y+int(length*slope)),fill=int(rng.integers(25,110)),width=1)
scratches=np.asarray(sc,dtype=np.float32)/255
base=.55+.025*large+.013*medium+.006*fine-.019*scratches
save('Metal',base,.43+.035*large+.025*medium+.008*fine-.04*scratches,.06*fine+.025*medium-.14*scratches,1.)
leather=noise(350)-.5
save('Leather',.30+.05*large+.045*leather,.78+.13*leather,.6*leather+.12*medium,0.)
y,x=np.mgrid[:N,:N].astype(np.float32)
# Four-in-one rows of oval links, with alternating slant and a raised top arc.
px=x/32.;py=y/26.;row=np.floor(py);u=(px+(row%2)*.5)%1-.5;v=py%1-.5
dist=np.sqrt((u/.42)**2+(v/.33)**2)
link=np.exp(-((dist-1)/.13)**2)
mail=.19+.20*link+.018*medium
save('Mail',mail,.64-.17*link+.04*fine,link*2.1+.13*fine,1.)
print('Created 9 dedicated 2K surface maps')
