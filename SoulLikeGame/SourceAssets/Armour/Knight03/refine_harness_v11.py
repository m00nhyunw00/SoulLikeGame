"""Photo-specific swept breastplate, oblique cuisse bands and long greave ridges.

Every added plate is measured against the actual 2-series outer surface. Source
skin weights are transferred on the same limb, including corrective bones.
"""
def refine_photo_harness():
    from mathutils.bvhtree import BVHTree
    if any(o.get('photo_harness')==11 for o in PARTS['knight']):return
    surfaces={};donors={};created={p:len(obs) for p,obs in PARTS.items()}
    for part in ['knight','pants','boot']:
        ob=next(o for o in PARTS[part] if o.name.startswith('Reference-fitted'))
        surfaces[part]=BVHTree.FromPolygons([v.co for v in ob.data.vertices],[list(f.vertices) for f in ob.data.polygons])
        for sign in [-1,0,1]:
            pts=[(i,p) for i,p in enumerate(REFS[part]['positions']) if sign==0 or p[0]*sign>0]
            kd=KDTree(len(pts))
            for i,p in pts:kd.insert(Vector(p),i)
            kd.balance();donors[(part,sign)]=kd
    def front(part,x,z,offset=.25):
        hit,n,idx,d=surfaces[part].ray_cast(blendco((x,55,z)),blendco((0,-1,0)),90)
        assert hit is not None,(part,x,z)
        p=ueco(hit);p.y+=offset;return p
    # The plate follows the fitted cuirass with shallow swept, forged flutes.
    # Continuous front UVs replace the former generic gilded V-line ornament.
    nu,nv=64,56;points=[]
    for j in range(nv+1):
        v=j/nv
        for i in range(nu+1):
            u=(i/nu*2-1);width=13.9+2.0*math.sin(math.pi*v)-1.2*v
            top=146.0-3.0*abs(u)**1.5;bottom=111.8+2.4*abs(u)
            z=top*(1-v)+bottom*v;x=u*width
            p=front('knight',x,z,.30)
            # Three irregularly spaced S flutes, cut directly into the plate.
            for k in range(3):
                path=.13+.16*k+.47*v+.11*math.sin(math.pi*v)
                p.y+=(.22-.025*k)*math.exp(-((abs(u)-path)/.046)**2)*math.sin(math.pi*v)**.65
            p.y+=.30*max(0,1-abs(u)*12)*math.sin(math.pi*v)
            points.append(p)
    # Smooth small triangulation facets without shrinking the authored edges.
    for iteration in range(2):
        ys=[p.y for p in points]
        for j in range(1,nv):
            for i in range(1,nu):
                k=j*(nu+1)+i
                points[k].y=.68*ys[k]+.08*(ys[k-1]+ys[k+1]+ys[k-nu-1]+ys[k+nu+1])
    faces=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    mesh('knight','Photo swept continuous fluted breastplate',points,faces,0,'spine_04',thick=.18,bevel=.055,uv=[(i/nu*1.2,j/nv*1.6) for j in range(nv+1) for i in range(nu+1)])
    # The exposed sides sit within the existing armhole border, fine silver hems.
    for side in [0,nu]:tube('knight','Cuirass fitted silver side hem',[points[j*(nu+1)+side] for j in range(nv+1)],.075,5,'spine_04',6)
    tube('knight','Breastplate fine collar lip',[points[i] for i in range(nu+1)],.09,1,'spine_04',7)
    for sign in [-1,1]:
        for z in [143,114]:
            p=front('knight',sign*11.5,z,.46);rivet('knight',p,'spine_04',r=.16)
    # Two slanting gold ribbons on each thigh follow the photographed cuisses.
    refbones={b['name']:Vector(b['world']['translation']) for b in REFS['pants']['bones']}
    for sign,side in [(1,'l'),(-1,'r')]:
        a=refbones['thigh_'+side];b=refbones['calf_'+side]
        for level in [68.0,77.0]:
            def band(u,v,level=level,sign=sign,a=a,b=b):
                th=-1.33+2.66*u
                x=a.x+(b.x-a.x)*.5+sign*8.35*math.sin(th)
                z=level+sign*(x-a.x)*.53+(v-.5)*1.2
                return front('pants',x,z,.36)
            grid('pants',side+' oblique gilded cuisse ribbon',band,48,4,1,'thigh_'+side,.12,.028,(1.8,.12))
            for v in [0,1]:tube('pants','Cuisses silver inlaid band border',[band(i/56,v)+Vector((0,.015,0)) for i in range(57)],.055,5,'thigh_'+side,5)
        # Shape the large existing knee fan into a narrower functional side wing.
        ob=next(o for o in PARTS['pants'] if o.name.startswith('Reference-fitted'))
        for vertex in ob.data.vertices:
            p=ueco(vertex.co)
            if p.x*sign>18.1 and 45<p.z<62.2 and p.y>-6:
                p.x=sign*(18.1+(abs(p.x)-18.1)*.62)
                vertex.co=blendco(p)
    # Long, shallow central ridges articulate the greaves rather than widening them.
    for sign,side in [(1,'l'),(-1,'r')]:
        def ridge(u,v,sign=sign):
            z=12.0+28.0*v;x=sign*(14.0-1.1*v+(u-.5)*1.15*math.sin(math.pi*(.08+.84*v)))
            p=front('boot',x,z,.10+.20*(1-abs(2*u-1))**2);return p
        grid('boot',side+' long forged greave central ridge',ridge,6,48,5,'calf_'+side,.075,.022,(.15,1.4))
    # Transfer the surface donor weights after thickness/bevel generated vertices.
    for part in ['knight','pants','boot']:
        ref=REFS[part]
        for ob in PARTS[part][created[part]:]:
            groups={g.name:g for g in ob.vertex_groups}
            for vertex in ob.data.vertices:
                p=ueco(vertex.co);sign=0 if part=='knight' else (1 if p.x>0 else -1)
                _,idx,d=donors[(part,sign)].find(p)
                for group in ob.vertex_groups:group.remove([vertex.index])
                for bi,wt in ref['weights'][idx]:
                    name=ref['bones'][bi]['name']
                    if name not in groups:groups[name]=ob.vertex_groups.new(name=name)
                    groups[name].add([vertex.index],wt,'REPLACE')
            if 'rigid_bone' in ob:del ob['rigid_bone']
    for objs in PARTS.values():
        for ob in objs:ob['photo_harness']=11
