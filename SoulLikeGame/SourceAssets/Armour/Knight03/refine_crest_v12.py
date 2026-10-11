"""Thin layered raptor plumage, a proud neck and shallow chased visor relief."""
def refine_crest():
    if any(o.get('crest_revision')==12 for o in PARTS['helmet']):return
    old=[]
    for ob in PARTS['helmet']:
        n=ob.name.lower()
        if any(key in n for key in ['eagle wing','eagle cast wing','eagle curved flight','eagle overlapping covert','eagle close breast','chased brow hook relief']):old.append(ob)
    for ob in old:PARTS['helmet'].remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
    for ob in PARTS['helmet']:
        n=ob.name.lower()
        if any(key in n for key in ['eagle broad angular head','eagle pronounced hooked','eagle narrow predatory','eagle overhanging angular','eagle cheek ridge','eagle beak mouth']):
            for v in ob.data.vertices:v.co.z+=1.15
        if 'eagle compact breast' in n:
            for v in ob.data.vertices:
                p=ueco(v.co)
                p.y=.1+(p.y-.1)*.88
                p.z+=1.15*max(0,min(1,(p.z-179)/3))
                v.co=blendco(p)
    def feather(name,controls,width,normal,relief=.045):
        path=curve(controls,32);normal=Vector(normal).normalized()
        def f(u,v):
            t=v*32;i=min(31,int(t));p=path[i].lerp(path[i+1],t-i)
            direction=(path[min(i+1,32)]-path[max(0,i-1)]).normalized();cross=direction.cross(normal).normalized()
            w=width*math.sin(math.pi*(.012+.983*v))**.86*(1-.38*v)
            q=2*u-1
            return p+cross*q*w+normal*(relief*(1-abs(q))**3+.018*math.sin(math.pi*v)+.007*math.sin(2*math.pi*(v*28-abs(q))))
        grid('helmet',name,f,10,32,1,'head',.085,.012,(.35,1.3))
        return f
    for sign in [-1,1]:
        pivot=Vector((sign*1.7,-.6,179.7));rot=Matrix.Rotation(-sign*math.radians(34),3,'Z')
        normal=rot@Vector((0,1,0))
        def tr(p):return pivot+rot@(Vector(p)-pivot)
        # A bent leading edge supports densely overlapped flight feathers.
        lead=curve([(sign*1.7,-.6,179.7),(sign*8.8,-1.5,184.4),(sign*9.7,-2.6,195.0),(sign*7.4,-3.5,199.1)],60)
        tube('helmet','Raptor organic leading edge '+str(sign),[tr(p) for p in lead],lambda t:.57*(1-.85*t),1,'head',9)
        for k in range(19):
            t=k/18;f=t*60;i=min(59,int(f));a=lead[i].lerp(lead[i+1],f-i)
            length=2.5+6.4*math.sin(math.pi*t)**.75
            b=a+Vector((sign*length*.65,-.20,1.05+1.8*t))
            e=a+Vector((sign*length,-.42,1.15+4.3*t))
            feather('Raptor overlapping primary '+str(sign)+' '+str(k),[tr(a),tr(b),tr(e)],.68-.13*t,normal)
        # Two short irregular covert rows mask every feather root naturally.
        for row in range(2):
            for k in range(16):
                t=(k+.2*row)/16;f=t*60;i=min(59,int(f));a=lead[i].lerp(lead[i+1],f-i)
                length=1.2+2.2*math.sin(math.pi*t)
                a+=Vector((sign*(.10+.78*row),.17+.16*row,.1))
                e=a+Vector((sign*length,-.03,.85+1.7*t))
                feather('Raptor mantle covert '+str(sign)+str(row)+str(k),[tr(a),tr(a.lerp(e,.55)+Vector((0,.08,.2))),tr(e)],.45-.08*t,normal,.027)
    # Small flush feather relief follows the actual breast surface rather than
    # hanging a flat array of scales in front of the bird.
    from mathutils.bvhtree import BVHTree
    body=next(o for o in PARTS['helmet'] if 'Eagle compact breast' in o.name)
    tree=BVHTree.FromPolygons([v.co for v in body.data.vertices],[list(f.vertices) for f in body.data.polygons])
    for row in range(6):
        for col in range(7):
            x=(col-3)*.59+(.13 if row%2 else 0);z=175.4+row*.94
            pts=[]
            for xx,zz in [(x,z+.62),(x*.98,z),(x*.91,z-.50)]:
                hit,n,idx,d=tree.ray_cast(blendco((xx,12,zz)),blendco((0,-1,0)),20)
                if hit is None:break
                p=ueco(hit);p.y+=.042;pts.append(p)
            if len(pts)==3:feather('Raptor flush breast plumage '+str(row)+str(col),pts,.27,(0,1,0),.018)
    # Shallow connected hook-like chased ornament on each side of the peak.
    def brow(u,v):
        th=-1.52+3.04*u;c=max(0,math.cos(th));pk=max(0,1-abs(th)/1.52)**1.15
        return Vector(((9.98+1.2*v)*math.sin(th),.3+(11.5+10*v*pk)*math.cos(th),(166+4*c**3)*(1-v)+(162.7-2*pk)*v))
    for sign in [-1,1]:
        paths=[[(.19,.23),(.17,.41),(.26,.49),(.30,.27)],[(.26,.18),(.24,.36),(.35,.47),(.38,.21)],[(.17,.49),(.21,.68),(.35,.61),(.38,.42)]]
        for j,coords in enumerate(paths):
            uv=curve([(.5+sign*u,v,0) for u,v in coords],48)
            tube('helmet','Sallet chased hooked flourish '+str(sign)+str(j),[brow(p.x,p.y)+Vector((sign*.027,.035,.025)) for p in uv],.046,2,'head',5)
    for ob in PARTS['helmet']:ob['crest_revision']=12
