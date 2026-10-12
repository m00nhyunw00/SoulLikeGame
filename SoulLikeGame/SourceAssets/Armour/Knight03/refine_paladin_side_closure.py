"""Fitted side closure and gold forearm feathers, using the current chest bind."""

def refine_paladin_side_closure():
 assert not sc.get('paladin_side_closure'),'Side closure already applied'
 def width(z):
  return smooth_profile(z,[100,108,118,128,138],[19.3,19.1,19.6,20.5,21.0])
 def wrap(p):
  if p.y<0:return 0.
  t=max(0,min(1,p.y/9));s=max(0,min(1,(p.z-129)/8))
  return min(0,width(p.z)-abs(p.x))*(1-t*t*(3-2*t))*(1-s*s*(3-2*s))
 # Turn the lateral ends into the fitted side wall instead of retaining broad
 # square tabs. Move the seated decorations by the identical smooth field.
 wrapped=[]
 for ob in PARTS['knight']:
  if not any(n in ob.name for n in ['dorsal','lower continued axillary','Peened rivet']):continue
  changed=False
  for v in ob.data.vertices:
   d=wrap(v.co)
   if d:
    v.co.x+=(1 if v.co.x>0 else -1)*d;changed=True
  if changed:finish(ob,0,0);wrapped.append(ob.name)
 plates=[o for o in PARTS['knight'] if any(n in o.name for n in ['swept keeled breastplate','raised swept plackart','sculpted dorsal overlap','articulated waist lame'])]
 surfaces=[(o,*bvh(o)) for o in plates]
 def sample(sign,angle,z):
  d=Vector((sign*math.cos(angle),math.sin(angle),0));origin=Vector((0,0,z))+d*60
  hits=[]
  for ob,tree,tris in surfaces:
   h,n,idx,dist=tree.ray_cast(origin,-d,60)
   if h is not None:hits.append((dist,ob,tree,tris,h))
  if hits:
   _,ob,tree,tris,h=min(hits,key=lambda x:x[0])
  else:
   candidates=[s for s in surfaces if ('dorsal' in s[0].name)==(angle>0)]
   _,ob,tree,tris,h=min((s[1].find_nearest(origin)[3],s[0],s[1],s[2],s[1].find_nearest(origin)[0]) for s in candidates)
  return h,transfer(ob,h,tree,tris)
 set_rig('knight');made=[]
 for sign in [-1,1]:
  pts=[];rows=[];uv=[];nu=64;nv=64
  for j in range(nv+1):
   v=j/nv
   for i in range(nu+1):
    u=i/nu;angle=-.68+1.36*u
    # Rounded U-shaped armhole, long smooth wrap, and a seated waist overlap.
    top=132.4+5.7*abs(2*u-1)**1.65
    bottom=102.7+1.0*math.sin(math.pi*u)
    z=top*(1-v)+bottom*v;rx=width(z);ry=18.7 if angle<0 else 13.8
    radius=1/math.sqrt((math.cos(angle)/rx)**2+(math.sin(angle)/ry)**2)
    d=Vector((sign*math.cos(angle),math.sin(angle),0))
    p=Vector((0,0,z))+d*radius
    fh,fw=sample(sign,-.68,z);bh,bw=sample(sign,.68,z)
    # The ends tuck under the existing front/back armor. A smooth side curve
    # spans the opening; no separate free-floating strip terminates at the hip.
    end=max(0,(abs(2*u-1)-.55)/.45);end=end*end*(3-2*end)
    h=fh if u<.5 else bh;target=max(1.,math.hypot(h.x,h.y)-.34)
    radius=radius*(1-end)+target*end;p=Vector((0,0,z))+d*radius
    rows.append({n:fw.get(n,0)*(1-u)+bw.get(n,0)*u for n in set(fw)|set(bw)})
    pts.append(ueco(p));uv.append((u*.85,v*1.35))
  faces=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
  ob=mesh('knight','Paladin38 '+('right' if sign>0 else 'left')+' fitted continuous side plate',pts,faces,0,weights=rows,thick=.25,bevel=.045,uv=uv)
  detail=ob.data.uv_layers.new(name='OrnamentUV')
  for item in detail.data:item.uv=(.125,.875)
  made.append(ob.name)
 feathers=[]
 for ob in PARTS['glove']:
  if 'swept outer forearm feather' not in ob.name:continue
  for face in ob.data.polygons:face.material_index=1
  feathers.append(ob.name)
 report['side_closure']={'plates':made,'design':'Continuous silver side wall with rounded underarm cutout and underlapping front/back joins; squared dorsal tabs tucked into the side curve','wall_thickness_cm':.25,'wrapped_existing_parts':wrapped,'weights':'Interpolated weights from the adjacent actual front and dorsal plates; original reference bind preserved'}
 report['forearm_feathers']={'gold_plates':feathers,'fine_silver_edge_highlights_preserved':True,'existing_worn_gold_material':True}
 sc['paladin_side_closure']=1

refine_paladin_side_closure()
