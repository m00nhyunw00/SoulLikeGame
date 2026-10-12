"""Author the original seamless worn-steel detail maps.
Base calibration: sRGB median ~0.40, roughness ~0.56, variable oxide/metal.
Keep these maps unchanged for the 2026-10-12 intermediate torso/shoulder finish;
MI_helmet_01_Steel's Tint supplies that darker final colour without changing wear.
"""
import numpy as np
from PIL import Image
from pathlib import Path
P=Path(__file__).resolve().parent;N=2048;rng=np.random.default_rng(11342)
def blur(a,s):
 f=np.fft.fftfreq(N);g=np.exp(-2*np.pi**2*s*s*(f[:,None]**2+f[None,:]**2));return np.fft.ifft2(np.fft.fft2(a)*g).real.astype('float32')
def field(s):
 a=blur(rng.standard_normal((N,N)).astype('float32'),s);return a/(a.std()+1e-8)
broad=field(80);clouds=field(22);mid=field(5);grain=field(.7)
oxide=np.clip((broad+.3*clouds-.35)*.56,0,.95)
scuff=np.clip((mid+.35*grain-1.55)*5.0,0,1)
scratch=np.zeros((N,N),np.float32);groove=scratch.copy()
for i in range(3500):
 x,y=rng.integers(0,N,2);length=int(rng.uniform(650,1500) if i<28 else rng.uniform(8,240));angle=rng.uniform(-np.pi,np.pi)
 t=np.arange(length);bend=rng.uniform(-.000004,.000004)*t*t
 xx=np.rint(x+t*np.cos(angle)-bend*np.sin(angle)).astype(int)%N;yy=np.rint(y+t*np.sin(angle)+bend*np.cos(angle)).astype(int)%N
 strength=rng.uniform(.25,1)*(np.sin(np.pi*(t+.5)/length)**.35)
 scratch[yy,xx]=np.maximum(scratch[yy,xx],strength)
 if i%4==0:groove[yy,xx]=np.maximum(groove[yy,xx],strength)
scratch=blur(scratch,.55);groove=blur(groove,.85)
pits=np.clip((field(1.1)-1.55)*1.1,0,1)*(.3+.7*oxide)
base=.417+.004*clouds+.005*mid+.003*grain-.042*oxide-.024*pits+.05*scuff+.22*scratch-.075*groove
rgb=np.stack([base*1.009+oxide*.007,base,base*.985-oxide*.008],-1)
height=.008*mid+.003*grain-.06*pits-.06*groove+.008*scuff
dx=(np.roll(height,-1,1)-np.roll(height,1,1))*1.8;dy=(np.roll(height,-1,0)-np.roll(height,1,0))*1.8
normal=np.stack([-dx,dy,np.ones_like(dx)],-1);normal/=np.linalg.norm(normal,axis=2,keepdims=True);normal=normal*.5+.5
rough=np.clip(.54+.018*clouds+.06*oxide+.035*pits-.10*scuff-.12*scratch,.29,.83)
orm=np.stack([np.clip(1-.11*pits-.07*groove,0,1),rough,np.clip(1-.25*oxide-.15*pits,.20,1)],-1)
for suffix,a in [('D',rgb),('N',normal),('ORM',orm)]:Image.fromarray(np.uint8(np.clip(a,0,1)*255)).save(P/('T_helmet_01_'+suffix+'.png'))
print('Authored 2048 px shoulder-matched weathered plate maps')
