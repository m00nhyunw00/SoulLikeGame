"""Bake technical relief maps from the dedicated height source, not from the photograph.
Produces a low-frequency displacement field plus residual tangent-space normals.
"""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
W=Path(__file__).resolve().parent
im=Image.open(W/'Shield3_Eagle_HeightSource.png').convert('L').resize((2048,2048),Image.Resampling.LANCZOS)
a=np.asarray(im,dtype=np.float32)/255
# Keep the whole cast applique raised; avoid treating dark carved grooves as holes.
mask=np.clip((a-.018)/.075,0,1)
full=(.14*mask+.40*a)*mask # relief in centimetres, maximum 5.4 mm
g=np.asarray(im.filter(ImageFilter.GaussianBlur(3.4)),dtype=np.float32)/255
mg=np.asarray(Image.fromarray(np.uint8(mask*255)).filter(ImageFilter.GaussianBlur(2.6)),dtype=np.float32)/255
macro=.14*mg+.40*g*mg
np.save(W/'shield3_macro_height.npy',macro)
residual=full-macro
dy,dx=np.gradient(residual)
h,w=a.shape
# UV covers a 48 x 66 cm rectangle; DirectX convention, rows increase downward.
n=np.stack((-dx*w/48,-dy*h/66,np.ones_like(a)),axis=-1)
n/=np.linalg.norm(n,axis=-1,keepdims=True)
Image.fromarray(np.uint8(np.clip(n*.5+.5,0,1)*255),'RGB').save(W/'T_Shield3_ReliefNormal.png')
# R=metal applique mask, G=local occlusion, B=height-based restrained surface variation.
ao=np.clip(.76+.24*a+.2*(1-mask),0,1)
Image.fromarray(np.uint8(np.stack([mask,ao,np.clip(.65+.35*a,0,1)],-1)*255),'RGB').save(W/'T_Shield3_ReliefMasks.png')
print('Baked relief',w,h,'max height cm',float(full.max()))
