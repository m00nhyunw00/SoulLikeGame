"""Technical maps and symmetric sculpt fields; no reference-photo color projection."""
from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np,json
W=Path(__file__).resolve().parent
def gray(path,box=None,size=(1024,1024)):
 im=Image.open(W/path).convert('L')
 if box:im=im.crop(tuple(round(v*s) for v,s in zip(box,[im.width,im.height,im.width,im.height])))
 im=im.resize(size,Image.Resampling.LANCZOS)
 a=np.asarray(im,dtype=np.float32)/255
 return (a+a[:,::-1])*.5
def blur(a,r):return np.asarray(Image.fromarray(np.uint8(np.clip(a,0,1)*255)).filter(ImageFilter.GaussianBlur(r)),dtype=np.float32)/255
guard=gray('Sword6_Guard_SculptSource.png',size=(1400,700))
pommel=gray('Sword6_GripPommel_SculptSource.png',(.24,.01,.76,.36),(768,1024))
grip=gray('Sword6_GripPommel_SculptSource.png',(.365,.36,.635,.858),(512,1536))
blade_source=gray('Sword6_Engraving_HeightSource.png',size=(1024,2048))
def sampled(a,u,v):
 xx=np.clip(u,0,1)*(a.shape[1]-1);yy=np.clip(v,0,1)*(a.shape[0]-1)
 ix=np.minimum(xx.astype(np.int32),a.shape[1]-2);iy=np.minimum(yy.astype(np.int32),a.shape[0]-2)
 tx=xx-ix;ty=yy-iy
 return ((1-tx)*(1-ty)*a[iy,ix]+tx*(1-ty)*a[iy,ix+1]+(1-tx)*ty*a[iy+1,ix]+tx*ty*a[iy+1,ix+1])
# One contour-following field covers the blade without separate wing patches.
xx=np.linspace(-7.5,7.5,1024,dtype=np.float32)[None,:]
yy=np.linspace(126,21,2048,dtype=np.float32)[:,None]
profile=json.loads((W/'sword6_blade_profile.json').read_text())['half_outline_cm']
width=[]
for y in yy[:,0]:
 hits=[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(profile,profile[1:]) if min(a[1],b[1])<=y<=max(a[1],b[1]) and a[1]!=b[1]]
 width.append(max(hits+[.035]))
dy=105/2047
radius=round(1.5/dy)
kernel=np.exp(-.5*(np.arange(-radius,radius+1)*dy/.45)**2);kernel/=kernel.sum()
flow_width=np.convolve(np.pad(width,(radius,radius),mode='edge'),kernel,mode='valid')[:,None]
# Cut between interior crossing stems and smoothly overlap the ends into a
# periodic height field. No terminal blank margin or mirrored turnaround.
lo,hi=.112,.917
src=blade_source[round(lo*len(blade_source)):round(hi*len(blade_source))].copy()
overlap=round(.08*len(blade_source))
tile=src[:-overlap].copy()
t=np.linspace(0,1,overlap,dtype=np.float32)[:,None];t=t*t*(3-2*t)
tile[:overlap]=src[-overlap:]*(1-t)+src[:overlap]*t
tile=np.concatenate([tile,tile[:1]],axis=0)
source_size=Image.open(W/'Sword6_Engraving_HeightSource.png').size
aspect=source_size[1]/source_size[0]*(len(tile)-1)/len(blade_source)
cycles=np.cumsum(dy/(2*np.maximum(flow_width[::-1],.8)*aspect),axis=0)[::-1]+.18
blade=sampled(tile,.5+.35*xx/np.maximum(flow_width,.1),np.mod(cycles,1))
blade=blade.astype(np.float32)
fields={'guard':guard,'pommel':pommel,'grip':grip,'blade':blade}
for name,a in fields.items():
 np.save(W/(name+'6_sculpt.npy'),a)
 np.save(W/(name+'6_macro.npy'),blur(a,3.2 if name in ['guard','pommel'] else 5))
def technical(a,extent,depth,macro_depth):
 # Fine normals retain carved leaf edges. Macro depth is represented in geometry.
 g=blur(a,3.2 if extent[0]>5 else 5)
 h=a*depth-g*macro_depth
 dy,dx=np.gradient(h)
 n=np.stack((-dx*a.shape[1]/extent[0],-dy*a.shape[0]/extent[1],np.ones_like(a)),-1)
 n/=np.linalg.norm(n,axis=-1,keepdims=True)
 cavity=np.clip(.68+.32*a+2.5*(a-blur(a,10)),.18,1)
 wear=np.clip((a-.12)/.75,0,1)
 return np.uint8(np.clip(n*.5+.5,0,1)*255),np.uint8(np.stack((wear,cavity,np.clip(.55+.15*(1-a),0,1)),-1)*255)
N=2048;atlas_n=np.zeros((N,N,3),np.uint8);atlas_n[:]=(128,128,255)
atlas_m=np.zeros((N,N,3),np.uint8);atlas_m[:]=(0,180,170)
regions={'guard':[0,0,2048,1024],'grip':[0,1040,768,2048],'pommel':[800,1040,2048,2048]}
for name,extent,depth,macro in [('guard',(36,18),.85,.60),('grip',(3.6,24),.14,.08),('pommel',(8,9.8),.62,.45)]:
 nn,mm=technical(fields[name],extent,depth,macro)
 x0,y0,x1,y1=regions[name]
 atlas_n[y0:y1,x0:x1]=np.array(Image.fromarray(nn).resize((x1-x0,y1-y0),Image.Resampling.LANCZOS))
 atlas_m[y0:y1,x0:x1]=np.array(Image.fromarray(mm).resize((x1-x0,y1-y0),Image.Resampling.LANCZOS))
Image.fromarray(atlas_n).save(W/'T_Sword6_BronzeNormal.png');Image.fromarray(atlas_m).save(W/'T_Sword6_BronzeMasks.png')
nn,mm=technical(blade,(15,105),.12,.055)
Image.fromarray(nn).save(W/'T_Sword6_EngravingNormal.png');Image.fromarray(mm).save(W/'T_Sword6_EngravingMasks.png')
(W/'sword6_sculpt_layout.json').write_text(json.dumps({'atlas_size':N,'regions':regions,'source_note':'Dedicated AI grayscale sculpt guides, symmetrized; geometry macro plus residual normal, authored PBR masks.'},indent=2))
print('Symmetric sculpt fields and technical maps baked')
