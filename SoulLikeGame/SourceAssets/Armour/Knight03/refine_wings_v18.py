"""Continuous curved cast feathers with clean, unwarped overlapping vanes."""
def refine_wings():
    if any(o.get('wings_revision')==18 for o in PARTS['helmet']):return
    for ob in list(PARTS['helmet']):
        if any(s in ob.name.lower() for s in ['raptor overlapping primary','raptor mantle covert','raptor organic leading','raptor continuous layered']):
            PARTS['helmet'].remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
    def feather(name,controls,width,normal):
        path=curve(controls,32);normal=Vector(normal).normalized()
        def f(u,v):
            f=v*32;i=min(31,int(f));p=path[i].lerp(path[i+1],f-i)
            tangent=(path[min(32,i+1)]-path[max(0,i-1)]).normalized();cross=tangent.cross(normal).normalized()
            q=2*u-1;w=width*math.sin(math.pi*(.012+.983*v))**.58*(1-.30*v)
            return p+cross*(q*w*(.92 if q<0 else 1))+normal*(.035*(1-abs(q))**3+.018*math.sin(math.pi*v))
        grid('helmet',name,f,10,32,1,'head',.08,.014,(.3,1.3))
    for sign in [-1,1]:
        pivot=Vector((sign*1.7,-.6,179.7));rot=Matrix.Rotation(-sign*math.radians(34),3,'Z');normal=rot@Vector((0,1,0))
        def tr(p):return pivot+rot@(Vector(p)-pivot)
        lead=curve([(sign*1.7,-.6,179.7),(sign*8.8,-1.5,184.4),(sign*9.7,-2.6,195),(sign*7.4,-3.5,199.1)],60)
        tube('helmet','V18 sculpted curved wing spar '+str(sign),[tr(p) for p in lead],lambda t:.55*(1-.85*t),1,'head',9)
        for k in range(19):
            t=k/18;f=t*60;i=min(59,int(f));a=lead[i].lerp(lead[i+1],f-i);length=2.5+6.4*math.sin(math.pi*t)**.75
            b=a+Vector((sign*length*.72,-.28,.35+.80*t));e=a+Vector((sign*length,-.42,1.15+4.3*t))
            feather('V18 overlapping curved flight '+str(sign)+' '+str(k),[tr(a),tr(b),tr(e)],1.17-.15*t,normal)
        for row in range(2):
            for k in range(17):
                t=(k+.15*row)/17;f=t*60;i=min(59,int(f));a=lead[i].lerp(lead[i+1],f-i)
                length=1.3+2.2*math.sin(math.pi*t);a+=Vector((sign*(.1+.78*row),.17+.16*row,.1));e=a+Vector((sign*length,-.05,.85+1.7*t))
                feather('V18 wing mantle covert '+str(sign)+str(row)+str(k),[tr(a),tr(a.lerp(e,.60)+Vector((0,.035,-.13))),tr(e)],.78-.08*t,normal)
        def web(u,v,lead=lead,sign=sign,pivot=pivot,rot=rot):
            f=v*60;i=min(59,int(f));a=lead[i].lerp(lead[i+1],f-i);length=(2.5+6.4*math.sin(math.pi*v)**.75)*.66
            p=a+Vector((sign*length*u,-.14-.27*u,(1.15+4.3*v)*.62*u))
            return pivot+rot@(p-pivot)
        grid('helmet','V18 curved feather root casting '+str(sign),web,14,40,1,'head',.12,.025,(.8,1.7))
    for ob in PARTS['helmet']:ob['wings_revision']=18
