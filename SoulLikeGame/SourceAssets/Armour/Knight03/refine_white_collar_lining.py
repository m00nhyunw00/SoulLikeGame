"""Seat the flexible trapezius underlayer beneath the existing gorget.

Conform the donor collar padding to the actual player, including its skin
weights. No extra metal bridge is added at the moving shoulder connection.
"""

def refine_white_collar_lining():
    if sc.get('white_collar_lining')==1:return
    from mathutils.bvhtree import BVHTree
    data=json.loads((P/'ReferenceBasis/body_lod1_rest.json').read_text())
    source={b['name']:b for b in data['bones']};target={b['name']:b for b in REFS['knight']['bones']}
    transforms={n:matrix(b['world'])@matrix(source[n]['world']).inverted() for n,b in target.items()}
    points=[];weights=[]
    for pos,original in zip(data['positions'],data['weights']):
        ws={};out=Vector()
        for bi,w in original:
            b=data['bones'][bi]
            while b['name'] not in target and b['parent']>=0:b=data['bones'][b['parent']]
            n=b['name'];ws[n]=ws.get(n,0)+w
        for n,w in ws.items():out+=(transforms[n]@Vector(pos))*w
        points.append(out);weights.append(ws)
    tris=data['triangles'];volume=sum(points[a].dot(points[b].cross(points[c])) for a,b,c in tris)
    sign=1 if volume>0 else -1
    tree=BVHTree.FromPolygons(points,tris,all_triangles=True);count=0
    for ob in PARTS['knight']:
        if not ob.name.startswith('White Knight fitted mail'):continue
        groups={g.name:g for g in ob.vertex_groups};names={g.index:g.name for g in ob.vertex_groups}
        for v in ob.data.vertices:
            p=ueco(v.co)
            if p.z<134 or abs(p.x)>24:continue
            blend=min(1,max(0,(p.z-134)/4))*min(1,max(0,(24-abs(p.x))/3))
            if blend<=0:continue
            hit,n,idx,dist=tree.find_nearest(p);ids=tris[idx];a,b,c=[points[i] for i in ids]
            ab=b-a;ac=c-a;ap=hit-a;den=ab.dot(ab)*ac.dot(ac)-ab.dot(ac)**2
            if abs(den)<1e-12:coef=[1,0,0]
            else:
                q=(ac.dot(ac)*ap.dot(ab)-ab.dot(ac)*ap.dot(ac))/den
                r=(ab.dot(ab)*ap.dot(ac)-ab.dot(ac)*ap.dot(ab))/den
                coef=[max(0,1-q-r),max(0,q),max(0,r)]
            v.co=blendco(p.lerp(hit+n.normalized()*(sign*.40),blend))
            ws={names[g.group]:g.weight*(1-blend) for g in v.groups}
            for i,k in zip(ids,coef):
                for name,w in weights[i].items():ws[name]=ws.get(name,0)+w*k*blend
            # Keep the original central spine blend but never mix shoulders.
            fitted_x=v.co.x
            ws={n:w for n,w in ws.items() if w>1e-7 and not (fitted_x>4.9 and n.endswith('_r') or fitted_x<-4.9 and n.endswith('_l'))}
            total=sum(ws.values());assert total>.1
            for g in ob.vertex_groups:g.remove([v.index])
            for name,w in ws.items():
                if name not in groups:groups[name]=ob.vertex_groups.new(name=name)
                groups[name].add([v.index],w/total,'REPLACE')
            count+=1
        finish(ob,0,0)
    sc['white_collar_lining']=1
    (P/'white_collar_lining_fit.json').write_text(json.dumps({'revision':27,'fitted_vertices':count,'clearance_cm':.40,'basis':'Body LOD1 surface and interpolated skin weights in exact chest reference bind','metal_bridge_added':False,'shared_body_or_skeleton_changed':False,'verification':'awaiting actual front/back and raised-arm review'},indent=2))
