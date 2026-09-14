"""Bake per-garment MetaHuman geometry-removal masks from the fitted surfaces."""
import bpy
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Saved/MetaHumanOutfitWork/fitted.blend'))
body=next(o for o in bpy.data.objects if o.type=='MESH' and o.get('source_group')=='body')
body.data.calc_loop_triangles()
uv=body.data.uv_layers[0].data
print('UV layers', [layer.name for layer in body.data.uv_layers], 'using', body.data.uv_layers[0].name)
print('UV RANGE', [min(v.uv[i] for v in uv) for i in range(2)], [max(v.uv[i] for v in uv) for i in range(2)])
points=[body.matrix_world@v.co for v in body.data.vertices]
print('BODY BOUNDS', [min(p[i] for p in points) for i in range(3)], [max(p[i] for p in points) for i in range(3)])
normals=[(body.matrix_world.to_3x3()@v.normal).normalized() for v in body.data.vertices]
size=2048
for obj in [o for o in bpy.data.objects if o.get('clothing_role')]:
    role=obj['clothing_role']
    pts=[obj.matrix_world@v.co for v in obj.data.vertices]
    print(role, 'BOUNDS', [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)])
    tree=BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices], [list(p.vertices) for p in obj.data.polygons])
    covered=[]
    for point,normal in zip(points,normals):
        hit=tree.ray_cast(point-normal*0.003,normal,0.12)
        covered.append(hit[0] is not None)
    print(role,'covered vertices',sum(covered))
    # Keep boundary skin and shrink the first interior ring to avoid visible cut edges.
    adjacent=[set() for _ in points]
    for edge in body.data.edges:
        a,b=edge.vertices
        adjacent[a].add(b)
        adjacent[b].add(a)
    interior=[covered[i] and all(covered[j] for j in adjacent[i]) for i in range(len(points))]
    pixels=np.ones((size,size,4),dtype=np.float32)
    body.data.calc_loop_triangles()
    print('triangles',len(body.data.loop_triangles),'fully covered',sum(all(covered[i] for i in t.vertices) for t in body.data.loop_triangles))
    count=0
    for tri in body.data.loop_triangles:
        ids=list(tri.vertices)
        if not all(covered[i] for i in ids):
            continue
        value=0.0 if all(interior[i] for i in ids) else 0.5
        coords=np.array([tuple(uv[i].uv) for i in tri.loops],dtype=np.float32)
        # MetaHuman body skin uses UDIM 1002 (U in [1,2]); the body mask is one tile.
        coords[:,0] -= 1.0
        coords *= size-1
        lo=np.maximum(0,np.floor(coords.min(axis=0)).astype(int))
        hi=np.minimum(size-1,np.ceil(coords.max(axis=0)).astype(int))
        if np.any(hi<lo): continue
        a,b,c=coords
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-8: continue
        y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
        u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den
        v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den
        inside=(u>=-0.01)&(v>=-0.01)&((u+v)<=1.01)
        region=pixels[lo[1]:hi[1]+1,lo[0]:hi[0]+1,:3]
        region[inside]=np.minimum(region[inside],value)
        count+=1
    image=bpy.data.images.new('BodyMask_'+role,width=size,height=size,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(pixels.ravel())
    image.filepath_raw=str(ROOT/'SourceAssets/Characters/MedievalPeasant/Nasim'/('T_Nasim_Peasant_'+role+'_BodyHidden.png'))
    image.file_format='PNG'
    image.save()
    print(role, 'covered faces',count)
