"""Fill the wing mantle and widen thin vanes into overlapping flight feathers."""
def finish_crest():
    if any(o.get('crest_revision')==14 for o in PARTS['helmet']):return
    for ob in PARTS['helmet']:
        name=ob.name.lower()
        if 'raptor overlapping primary' in name or 'raptor mantle covert' in name:
            # The feather was built as regular eleven-vertex rows, but Solidify
            # adds a back copy. Project each vertex to the swept rachis direction
            # and widen across it, preserving the thin forged cross section.
            vertices=ob.data.vertices;n=33*11
            centers=[sum((vertices[j*11+i].co for i in range(11)),Vector())/11 for j in range(33)]
            for vertex in vertices:
                k=min(range(33),key=lambda j:(vertex.co-centers[j]).length_squared)
                tangent=(centers[min(32,k+1)]-centers[max(0,k-1)]).normalized()
                sign=1 if vertex.co.x>0 else -1
                rot=Matrix.Rotation(-sign*math.radians(34),3,'Z');normal=blendco(rot@Vector((0,1,0)))
                cross=tangent.cross(normal).normalized();q=(vertex.co-centers[k]).dot(cross)
                vertex.co+=cross*q*(.80 if 'primary' in name else .60)
        if 'eagle gripping forward claw' in name or 'eagle rear gripping hallux' in name:
            vertices=ob.data.vertices
            for start in range(0,len(vertices),10):
                ring=list(vertices[start:start+10])
                if len(ring)!=10:continue
                center=sum((v.co for v in ring),Vector())/10
                for v in ring:v.co=center+(v.co-center)*1.4
        if 'sallet chased hooked flourish' in name:
            for polygon in ob.data.polygons:polygon.material_index=0
    for sign in [-1,1]:
        pivot=Vector((sign*1.7,-.6,179.7));rot=Matrix.Rotation(-sign*math.radians(34),3,'Z')
        lead=curve([(sign*1.7,-.6,179.7),(sign*8.8,-1.5,184.4),(sign*9.7,-2.6,195),(sign*7.4,-3.5,199.1)],60)
        def web(u,v,sign=sign,pivot=pivot,rot=rot,lead=lead):
            f=v*60;i=min(59,int(f));a=lead[i].lerp(lead[i+1],f-i)
            length=(2.5+6.4*math.sin(math.pi*v)**.75)*.72
            p=a+Vector((sign*length*u,-.12-.28*u,(1.15+4.3*v)*.72*u))
            return pivot+rot@(p-pivot)
        grid('helmet','Raptor continuous layered wing mantle '+str(sign),web,16,48,1,'head',.13,.025,(.8,1.8))
    for ob in PARTS['helmet']:ob['crest_revision']=14
