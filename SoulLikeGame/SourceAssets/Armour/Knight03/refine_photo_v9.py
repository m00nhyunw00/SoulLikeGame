"""Keep the wing web aligned with its feathers and seat the eagle low."""
def finish_photo_refinement():
    if any(o.get('photo_refinement')==9 for o in PARTS['helmet']):return
    for o in PARTS['helmet']:
        n=o.name.lower()
        if 'eagle cast wing web' in n:
            sign=1 if sum(v.co.x for v in o.data.vertices)>0 else -1
            pivot=Vector((sign*1.6,-.5,181));rot=Matrix.Rotation(-sign*math.radians(40),3,'Z')
            for v in o.data.vertices:
                p=ueco(v.co);p=pivot+rot@(p-pivot);p.z-=.7;v.co=blendco(p)
        if any(x in n for x in ['eagle compact breast','eagle broad angular head','eagle pronounced hooked','eagle narrow predatory','eagle overhanging angular','eagle cheek ridge','eagle beak mouth','eagle close breast']):
            for v in o.data.vertices:v.co.z-=.75
        if 'chased brow hook relief' in n:
            for f in o.data.polygons:f.material_index=2
        o['photo_refinement']=9
