"""Photo silhouette correction: hooked eagle, gripping feet, swept temple wings,
and a true angular visor point. Executed in the construction builder globals.
"""
def apply_photo_refinement():
    if any(o.get('photo_refinement')==8 for o in PARTS['helmet']):return
    remove=[]
    for o in PARTS['helmet']:
        n=o.name.lower()
        eagle='eagle' in n and not any(x in n for x in ['wing','flight feather','covert','tail'])
        if eagle or any(x in n for x in ['compact eagle hock','gripping hooked talon','temple gilt wing','creased beak brow','peaked brow gilt','swept chased brow']):remove.append(o)
    for o in remove:PARTS['helmet'].remove(o);bpy.data.objects.remove(o,do_unlink=True)
    # Sweeping the paired wings backward gives the near wing a broad silhouette
    # and the far wing an edge view, as in the supplied three-quarter painting.
    for o in list(PARTS['helmet']):
        if not any(x in o.name.lower() for x in ['eagle wing','eagle curved flight','eagle overlapping covert']):continue
        mean=sum(v.co.x for v in o.data.vertices)/len(o.data.vertices);sign=1 if mean>0 else -1
        pivot=Vector((sign*1.6,-.5,181));angle=-sign*math.radians(40);rot=Matrix.Rotation(angle,3,'Z')
        for v in o.data.vertices:
            p=ueco(v.co);p=pivot+rot@(p-pivot);p.z-=.7;v.co=blendco(p)
    def sharp_brow(u,v):
        th=-1.52+3.04*u;a=abs(th);c=max(0,math.cos(th))
        peak=max(0,1-a/1.52)**1.15
        x=(9.98+1.2*v)*math.sin(th)
        y=.3+(11.5+10.0*v*peak)*math.cos(th)
        top=166.0+4.0*c**3
        bottom=162.7-2.0*peak
        z=top*(1-v)+bottom*v
        return (x,y,z)
    grid('helmet','Angular pointed sallet peak',sharp_brow,96,24,0,'head',.26,.035,(2,1.2))
    tube('helmet','Angular peak narrow gilt lip',[sharp_brow(i/120,1) for i in range(121)],.105,1,'head',7)
    # Raised medial crease and compact hooked relief replace the smile-like arcs.
    tube('helmet','Sallet medial ridge',[Vector(sharp_brow(.5,i/40))+Vector((0,.055,.055)) for i in range(41)],lambda t:.09*(1-.65*t),5,'head',6)
    for sign in [-1,1]:
        for k in range(2):
            controls=[(.5+sign*.24,.16+k*.10),(.5+sign*.19,.32+k*.10),(.5+sign*.29,.48+k*.10),(.5+sign*.33,.26+k*.10)]
            coords=curve([(u,v,0) for u,v in controls],36)
            tube('helmet','Chased brow hook relief',[Vector(sharp_brow(p.x,p.y))+Vector((sign*.045,.06,.04)) for p in coords],.085,5,'head',6)
        # A broad, tapered cast wing fitted to the temple; vanes overlap along a
        # continuous root instead of forming an array of detached straight spikes.
        for k in range(8):
            t=k/7
            a=(sign*(9.7+.10*t),1.4-.8*t,162.5+1.4*t)
            b=(sign*(11.1+.4*t),-4.8-1.0*t,163.4+4.0*t)
            e=(sign*(11.4+.4*t),-8.3-4.9*t,161.5+11.0*t)
            plumage('Photo temple overlapping vane '+str(sign)+' '+str(k),[a,b,e],1.35-.27*t,normal=(sign,0,.12),thick=.12,barbs=k in [2,4,6])
        # Small coverts soften the connection to the pivot and crown.
        for k in range(5):
            t=k/4
            plumage('Photo temple root covert '+str(sign)+' '+str(k),[(sign*10.0,1.6,163+t),(sign*10.9,-1.3,164.1+2*t),(sign*11.4,-5.1,163.5+4.0*t)],.71,normal=(sign,0,0),thick=.12)
    loft('Eagle compact breast and muscular mantle',[
        ((0,-1.3,175.0),.6,.7),((0,-.9,175.6),1.7,1.55),((0,-.3,177.2),2.55,2.2),((0,.1,178.9),2.85,2.5),((0,.45,180.2),2.55,2.45),((0,1.0,181.2),1.9,1.8),((0,1.65,182.2),1.28,1.35),((0,2.2,182.9),.8,1.0)])
    loft('Eagle broad angular head',[
        ((0,2.6,181.7),.55,.9),((0,3.15,182.2),1.10,1.6),((0,3.25,183.0),1.19,1.75),((0,3.0,183.65),1.0,1.45),((0,2.65,183.9),.40,.8)])
    # A continuous hook, thick at the cere and narrow at the downturned tip.
    path=[((0,4.15,183.3),.70,.54),((0,4.80,183.25),.58,.50),((0,5.50,183.0),.44,.42),((0,5.97,182.56),.28,.32),((0,6.04,182.0),.16,.21),((0,5.83,181.7),.025,.03)]
    vs=[];fs=[];n=20
    for center,rx,rz in path:
        for k in range(n):
            a=2*math.pi*k/n;vs.append(Vector(center)+Vector((rx*math.sin(a),0,rz*math.cos(a))))
    for j in range(len(path)-1):
        for k in range(n):fs.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
    fs.extend([tuple(range(n-1,-1,-1)),tuple((len(path)-1)*n+k for k in range(n))])
    mesh('helmet','Eagle pronounced hooked beak',vs,fs,1,'head',thick=0,bevel=.025)
    for sign in [-1,1]:
        # Narrow slanted eye seated beneath an overhanging brow casting.
        eye=[(sign*1.15,3.10,183.26),(sign*1.14,3.80,183.03),(sign*1.13,3.42,182.92),(sign*1.16,3.03,183.13)]
        mesh('helmet','Eagle narrow predatory eye',eye,[(0,1,2,3)],2,'head',thick=.05,bevel=.02)
        tube('helmet','Eagle overhanging angular brow',curve([(sign*1.07,2.83,183.45),(sign*1.27,3.42,183.41),(sign*1.09,4.0,183.11)],24),lambda t:.20-.04*t,1,'head',9)
        tube('helmet','Eagle cheek ridge',curve([(sign*1.1,3.0,182.45),(sign*1.24,3.58,182.45),(sign*.57,4.3,182.38)],22),.12,1,'head',7)
        tube('helmet','Eagle beak mouth seam',curve([(sign*.69,4.05,182.59),(sign*.43,4.85,182.52),(sign*.23,5.62,182.40)],18),.035,2,'head',5)
        # Feathered thighs hide the proximal leg. Only a short, stout scaled
        # tarsus is exposed, with long curved talons following the helmet surface.
        loft('Eagle feathered thigh '+str(sign),[((sign*1.60,.40,175.0),.35,.45),((sign*1.72,.45,176.0),.68,.85),((sign*1.45,.25,177.2),.70,.92),((sign*1.20,.15,178.0),.3,.45)])
        ankle=Vector((sign*1.9,1.92,174.3))
        tube('helmet','Eagle short scaled tarsus',curve([(sign*1.70,.75,175.8),(sign*1.99,1.4,174.8),ankle],20),lambda t:.38-.08*t,1,'head',12)
        def skullz(x,y):return 161+13.1*math.sqrt(max(.01,1-(x/10)**2-((y-.15)/11.8)**2))
        for j in range(3):
            end=Vector((sign*(.85+1.14*j),4.45+.40*(1-abs(j-1)),0));end.z=skullz(end.x,end.y)-.055
            middle=ankle.lerp(end,.55);middle.z=skullz(middle.x,middle.y)+.29
            path=curve([ankle,middle+Vector((0,0,.30)),end],26)
            tube('helmet','Eagle gripping forward claw '+str(sign)+str(j),path,lambda t:.25*(1-.80*t),1,'head',10)
            for k in range(4):
                center=path[4+k*4]
                tube('helmet','Raised toe scale',[center+Vector((sign*s,0,.13)) for s in [-.18,-.09,0,.09,.18]],.045,1,'head',5)
        end=Vector((sign*3.3,-.80,0));end.z=skullz(end.x,end.y)-.06
        middle=ankle.lerp(end,.5);middle.z=skullz(middle.x,middle.y)+.34
        tube('helmet','Eagle rear gripping hallux',curve([ankle,middle,end],24),lambda t:.23*(1-.8*t),1,'head',10)
    # Dense breast feather relief follows the fuller body and continues up the
    # neck; length is varied to avoid a repeated leaf or scale pattern.
    for row in range(4):
        for col in range(7-row//2):
            count=7-row//2;x=(col-(count-1)/2)*.62;z=176.3+row*1.33
            y=.2+2.4*math.sqrt(max(.15,1-(x/2.85)**2))
            plumage('Eagle close breast feather '+str(row)+str(col),[(x,y-.08,z+.8),(x*1.04,y+.17,z),(x*.92,y+.05,z-.8)],.32+.035*((row+col)%3),normal=(0,1,0),thick=.07)
    for o in PARTS['helmet']:o['photo_refinement']=8
