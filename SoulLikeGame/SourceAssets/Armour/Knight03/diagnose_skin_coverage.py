"""CPU skin visibility diagnostic using a bone snapshot read from actual Unreal.

This locates likely fit defects; it is not a substitute for the rendered review.
No face/head masking and no changes to the original player asset are performed.
"""
import bpy,json,collections
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;W=P.parents[2]/'Saved/AssetEditSessions/20261012_Knight03'
bpy.ops.wm.open_mainfile(filepath=str(P/'Knight03_Construction.blend'))
pose=json.loads((W/'white_idle_pose.json').read_text())
def matrix(t):
    q=t['rotation'];return Matrix.Translation(Vector(t['translation']))@Quaternion((q[3],q[0],q[1],q[2])).to_matrix().to_4x4()
refs={part:json.loads((P/'ReferenceBasis'/(name+'_rest.json')).read_text()) for part,name in [('helmet','body'),('knight','chest'),('pants','pants'),('glove','gloves'),('boot','boots')]}
if bpy.context.scene.get('white_glove_body_bind'):refs['glove']=refs['helmet']
transforms={part:{b['name']:matrix(pose[b['name']])@matrix(b['world']).inverted() for b in ref['bones'] if b['name'] in pose} for part,ref in refs.items()}
verts=[];faces=[]
for o in bpy.data.objects:
    part=o.get('part')
    if o.type!='MESH' or part not in transforms:continue
    tr=transforms[part];names={g.index:g.name for g in o.vertex_groups};offset=len(verts)
    for v in o.data.vertices:
        p=Vector((v.co.x,-v.co.y,v.co.z));out=Vector()
        for g in v.groups:
            if g.weight>1e-7:out+=(tr[names[g.group]]@p)*g.weight
        verts.append(out)
    faces.extend([tuple(i+offset for i in poly.vertices) for poly in o.data.polygons])
armour=BVHTree.FromPolygons(verts,faces)
body_lod=globals().get('body_lod',1)
body=json.loads((P/'ReferenceBasis/body_lod1_rest.json').read_text()) if body_lod==1 else refs['helmet']
tr=transforms['helmet'];bodyverts=[]
for p,weights in zip(body['positions'],body['weights']):
    out=Vector();p=Vector(p)
    for bi,wt in weights:out+=(tr[body['bones'][bi]['name']]@p)*wt
    bodyverts.append(out)
bodytree=BVHTree.FromPolygons(bodyverts,body['triangles'],all_triangles=True)
directions=[Vector(v).normalized() for v in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(1,1,.2),(-1,-1,.2)]]
failures=[];counts=collections.Counter();visible=0
for i in range(0,len(bodyverts),2):
    if not 1.0<body['positions'][i][2]<145:continue
    p=bodyverts[i];uncovered=0;views=0
    for direction in directions:
        origin=p+direction*250
        hit,_,_,distance=bodytree.ray_cast(origin,-direction,250.1)
        if hit is None or distance<249.9:continue
        views+=1
        hit,_,_,distance=armour.ray_cast(origin,-direction,250.1)
        if hit is None or distance>250.05:uncovered+=1
    if views:visible+=1
    if uncovered:
        bone=body['bones'][max(body['weights'][i],key=lambda x:x[1])[0]]['name']
        counts[bone]+=1;failures.append({'vertex':i,'rest':body['positions'][i],'posed':list(p),'bone':bone,'exposed_views':uncovered})
report={'diagnostic_only':True,'body_source_lod':body_lod,'pose':'actual Unreal MM_Idle 0.5s','visible_sample_vertices':visible,'potential_exposed_vertices':len(failures),'by_dominant_bone':dict(counts.most_common()),'samples':failures}
(W/'white_skin_coverage_diagnostic.json').write_text(json.dumps(report,indent=2))
print(json.dumps({k:v for k,v in report.items() if k!='samples'}))
