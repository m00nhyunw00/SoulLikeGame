"""Weld the approved blade root into an uninterrupted round grip/socket.

Executed in rebuild_boss_polearm5.py after the original sculpted head exists.
The root below Z=56 is replaced and its centreline correction fades out by Z=65.
The accepted head above that and lower haft remain; no whole-weapon remeshing.
"""
cut_z=56.0
tree=BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices],
                         [list(f.vertices) for f in body.data.polygons])
bm=bmesh.new();bm.from_mesh(body.data)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
 plane_co=(0,0,cut_z),plane_no=(0,0,1),dist=1e-7,clear_inner=True)
# The clipped bevel triangulation contains coincident float-roundoff splits.
# Weld only 0.00002 cm duplicates before extending the boundary, not a remesh.
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00002)
cut_edges=[e for e in bm.edges if e.is_boundary and
           all(abs(v.co.z-cut_z)<1e-5 for v in e.verts)]
cut_verts=set(v for e in cut_edges for v in e.verts)
assert cut_edges and len(cut_edges)==len(cut_verts),'Expected one closed blade section'
cx=(min(v.co.x for v in cut_verts)+max(v.co.x for v in cut_verts))/2
rx=max(abs(v.co.x-cx) for v in cut_verts)
ry=max(abs(v.co.y) for v in cut_verts)
ring=sorted(cut_verts,key=lambda v:math.atan2(v.co.y/ry,(v.co.x-cx)/rx))
assert all(any(e.other_vert(v)==ring[(i+1)%len(ring)] for e in v.link_edges)
           for i,v in enumerate(ring)),'Section order is not a single convex loop'
angles=[math.atan2(v.co.y/ry,(v.co.x-cx)/rx) for v in ring]
tops=[v.co.copy() for v in ring]
edge_materials=[next(e.link_faces[0].material_index for e in v.link_edges
                    if e.other_vert(v)==ring[(i+1)%len(ring)])
                for i,v in enumerate(ring)]
# Estimate the same radial surface just above the splice for a tangent-matched
# Hermite loft. The preserved top vertices themselves are never moved.
slopes=[]
for p in tops:
 direction=Vector((p.x-cx,p.y,0)).normalized()
 hit,_,_,_=tree.ray_cast(Vector((cx,0,cut_z+.25)),direction,20)
 assert hit is not None,'Missing next blade cross-section'
 slopes.append(Vector(((hit.x-p.x)/.25,(hit.y-p.y)/.25,0)))

rows=[(30.0,1.82),(30.15,1.90),(30.4,2.20),(30.65,2.33),
      (32,2.33),(35,2.33),(39,2.33),(43.8,2.33)]
loft=[]
for z,r in rows:
 loft.append([bm.verts.new((r*math.cos(a),r*math.sin(a),z)) for a in angles])
height=cut_z-43.8
for i in range(1,33):
 t=i/33;z=43.8+height*t;new=[]
 for a,p,m in zip(angles,tops,slopes):
  start=Vector((2.33*math.cos(a),2.33*math.sin(a),43.8))
  q=(2*t**3-3*t*t+1)*start+(-2*t**3+3*t*t)*p+(t**3-t*t)*height*m
  q.z=z;new.append(bm.verts.new(q))
 loft.append(new)
loft.append(ring)
for lower,upper in zip(loft,loft[1:]):
 for i in range(len(ring)):
  j=(i+1)%len(ring);f=bm.faces.new((lower[i],lower[j],upper[j],upper[i]))
  f.material_index=edge_materials[i];f.smooth=True
cap=bm.faces.new(tuple(reversed(loft[0])));cap.material_index=7
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
assert all(not e.is_boundary for e in bm.edges),'Open edge after socket weld'
bm.to_mesh(body.data);bm.free();body.data.update()
# Keep the narrow connecting neck centred on the haft axis. The reference's
# blade-root centre drifted forward by about 1.55 cm; a seamless curved loft
# preserved that lean. Remove this drift below the first crown branches and
# fade the correction out inside the broader head, leaving Z>=65 untouched.
axis_vertices=np.array([v.co[:] for v in body.data.vertices])
axis_edges=np.array([e.vertices[:] for e in body.data.edges])
ea=axis_vertices[axis_edges[:,0]];eb=axis_vertices[axis_edges[:,1]]
axis_z=np.linspace(43.8,58.0,143);axis_x=[]
for z in axis_z:
 cross_mask=((ea[:,2]<=z)&(eb[:,2]>z))|((eb[:,2]<=z)&(ea[:,2]>z))
 aa=ea[cross_mask];bb=eb[cross_mask]
 section=aa+(bb-aa)*((z-aa[:,2])/(bb[:,2]-aa[:,2]))[:,None]
 axis_x.append(float((section[:,0].min()+section[:,0].max())/2))
axis_slope=(axis_x[-1]-axis_x[-3])/(axis_z[-1]-axis_z[-3])
for v in body.data.vertices:
 z=v.co.z
 if z<=43.8 or z>=65:continue
 if z<=58:offset=float(np.interp(z,axis_z,axis_x))
 else:
  fade=(z-58)/7;fade=1-fade*fade*(3-2*fade)
  offset=(axis_x[-1]+axis_slope*(z-58))*fade
 v.co.x-=offset
body.data.update()
body.name='Continuous sculpted blade and welded round socket'
body['integrated_socket']=True
print('SOCKET_WELDED',len(ring),'section vertices; axis aligned through Z58; main blade above Z65 preserved')
