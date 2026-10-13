"""Author a seamless dark-grey, interlocking steel-ring PBR surface for set 3.

Surface detail only: no vertex displacement, silhouette growth or rig changes.
Optional first argument is the draft output directory.
"""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image

P=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
P.mkdir(parents=True,exist_ok=True)
N=2048
y,x=np.mgrid[:N,:N].astype(np.float32)
height=np.zeros((N,N),dtype=np.float32)
coverage=np.zeros_like(height)
# Two opposing slants, staggered by half a link. The oblique torus surface
# overlaps the next row; its raised wire, hollow centre and contact shadow are
# separate from the dark backing rather than a flat printed dot pattern.
for row_offset in [-1,0,1]:
 row=np.floor(y/32)+row_offset
 v=y-(row+.5)*32
 u=(x+(row%2)*32)%64-32
 u=u+(row%2*2-1)*v*.24
 radius=np.sqrt((u/26.0)**2+(v/24.0)**2)
 wire=np.clip(1-((radius-1)/.17)**2,0,1)**.5
 z=wire*4.2+(row%2*2-1)*u*.035
 z=np.where(wire>0,z,0)
 height=np.maximum(height,z)
 coverage=np.maximum(coverage,wire)
rng=np.random.default_rng(4303)
grain=rng.normal(0,.007,(N,N)).astype(np.float32)
base=.265+.23*coverage+grain
rgb=np.stack((base*.96,base*.985,base),axis=-1)
dx=(np.roll(height,-1,1)-np.roll(height,1,1))*.5
dy=(np.roll(height,-1,0)-np.roll(height,1,0))*.5
normal=np.stack((-dx,-dy,np.ones_like(dx)),axis=-1)
normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
orm=np.stack((.62+.38*coverage,.66-.15*coverage+grain,.35+.60*coverage),axis=-1)
for suffix,arr in [('D',rgb),('N',normal*.5+.5),('ORM',orm)]:
 Image.fromarray(np.uint8(np.clip(arr,0,1)*255)).save(P/f'T_knight_03_Mail_{suffix}.png')
(P/'chainmail_surface_revision.json').write_text(json.dumps({
 'revision':43,'resolution':N,'links_per_u_repeat':32,
 'material':'slightly dark grey linked steel rings over dark backing',
 'changes_geometry':False,'displacement':False,'procedural_seed':4303,
 'normal_strength':1.0,'detail_tiling':1.0,'tint':[1,1,1,1],
 'roughness_bias':0.0,'edge_wear':0.0
},indent=2))
print('CHAINMAIL MAPS COMPLETE',P)
