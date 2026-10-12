"""Deterministic worn silver/gilt surface maps for Knight03, revision 38.

Uneven polish, soft tarnish, shallow fine scratches and sparse wider scuffs.
No large sculptural displacement; plate silhouettes and cloth maps unchanged.
"""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

P=Path(__file__).resolve().parent
N=2048
rng=np.random.default_rng(380312)

def noise(size):
    return np.asarray(Image.fromarray(rng.random((size,size),dtype=np.float32)).resize((N,N),Image.Resampling.BICUBIC)).copy()-.5

large,medium,grain,fine=[noise(s) for s in [11,57,270,1100]]
marks=Image.new('L',(N,N));draw=ImageDraw.Draw(marks)
for i in range(6500):
    x,y=rng.uniform(0,N,2)
    length=rng.uniform(3,25) if i%5 else rng.uniform(18,85)
    angle=rng.normal(np.pi/2,.45) if i%3 else rng.uniform(0,2*np.pi)
    draw.line((x,y,x+length*np.cos(angle),y+length*np.sin(angle)),fill=int(rng.integers(45,185)),width=2 if i%17==0 else 1)
scratches=np.asarray(marks,dtype=np.float32)/255
soft=np.asarray(marks.filter(ImageFilter.GaussianBlur(1.0)),dtype=np.float32)/255
patina=np.clip((medium+.5*large-.04)*1.7,0,1)
scuffs=np.clip((noise(130)+.45*medium-.15)*2,0,1)
base=.836+.016*large+.008*medium-.024*patina-.052*scratches-.012*scuffs
rough=.418+.055*large+.035*medium+.012*grain+.006*fine+.025*patina-.115*scratches+.040*scuffs
height=.008*grain+.010*fine-.65*scratches-.06*soft
dy,dx=np.gradient(height)
normal=np.stack((-dx,-dy,np.ones_like(dx)),axis=-1)
normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
color=np.stack((base*.993,base,base*1.008),axis=-1)
orm=np.stack((1-.07*patina,np.clip(rough,.25,.64),np.ones_like(base)),axis=-1)
for suffix,a in [('D',color),('N',normal*.5+.5),('ORM',orm)]:
    target=P/f'T_knight_03_Metal_{suffix}.png';pending=target.with_suffix('.pending.png')
    Image.fromarray(np.uint8(np.clip(a,0,1)*255)).save(pending);pending.replace(target)
report={'revision':38,'seed':380312,'resolution':N,'shared_by':['Steel','Gold','DarkSteel','Edge'],'roughness_percentiles':np.percentile(np.clip(rough,.25,.64),[1,5,50,95,99]).tolist(),'scratch_strokes':6500,'cloth_and_mail_maps_changed':False,'reference':'BP_Chest2 / SM_knight_01: variable polished wear and small scratches; original white/silver palette retained'}
(P/'paladin_worn_metal.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
