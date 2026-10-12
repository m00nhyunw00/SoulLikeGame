"""White Knight revision: authored visible plates; reference is fitting/skin only.

Run in Blender. The saved pre-redesign construction is a reversible input snapshot.
No original 1/2-series Unreal asset or geometry file is changed by this script.
"""
import bpy,bmesh,json,math,ast,shutil,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=P.parents[2];W=R/'Saved/AssetEditSessions/20261012_Knight03'
backup=P/'ReferenceBasis/white_redesign_base.blend'
assert backup.exists(),'The immutable construction input must accompany the editable source.'
bpy.ops.wm.open_mainfile(filepath=str(globals().get('WHITE_DESIGN_BASE',backup)));sc=bpy.context.scene
D=json.loads((P/'ReferenceBasis/body_rest.json').read_text())
REFS={p:json.loads((P/'ReferenceBasis'/(n+'_rest.json')).read_text()) for p,n in [('knight','chest'),('glove','gloves'),('pants','pants'),('boot','boots')]}
PARTS={p:[o for o in bpy.data.objects if o.type=='MESH' and o.get('part')==p] for p in ['helmet','knight','pants','glove','boot']}
MATS=[bpy.data.materials[n] for n in ['Steel','Gold','DarkSteel','Leather','Mail','Edge']]
cloth=bpy.data.materials.get('Cloth') or bpy.data.materials.new('Cloth');cloth.use_nodes=True
cloth.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.62,.64,.65,1)
cloth.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.82
MATS.append(cloth)
for filename in ['plate_geometry.py','build_revision.py']:
    tree=ast.parse((P/filename).read_text());tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef)];exec(compile(tree,filename,'exec'),globals())

def remove(part,predicate):
    for ob in list(PARTS[part]):
        if predicate(ob):PARTS[part].remove(ob);bpy.data.objects.remove(ob,do_unlink=True)

def materials(ob,index):
    ob.data.materials.clear()
    for m in MATS:ob.data.materials.append(m)
    for face in ob.data.polygons:face.material_index=index

# Fitting donors live in memory only. They do not become outer design surfaces.
DONORS={};KDS={};LIMB_PROFILES={}
for part in REFS:
    original=next(o for o in PARTS[part] if o.name.startswith('Reference-fitted'))
    original.data.calc_loop_triangles();tris=[tuple(t.vertices) for t in original.data.loop_triangles]
    verts=[v.co.copy() for v in original.data.vertices]
    names={g.index:g.name for g in original.vertex_groups}
    weights=[{names[g.group]:g.weight for g in v.groups} for v in original.data.vertices]
    DONORS[part]=(BVHTree.FromPolygons(verts,tris,all_triangles=True),verts,tris,weights)
    for sign in [-1,0,1]:
        pts=[(i,Vector(p)) for i,p in enumerate(REFS[part]['positions']) if not sign or p[0]*sign>0]
        kd=KDTree(len(pts))
        for i,p in pts:kd.insert(p,i)
        kd.balance();KDS[part,sign]=kd

def skin(part,ob):
    tree,pts,tris,ws=DONORS[part];groups={g.name:g for g in ob.vertex_groups}
    for vertex in ob.data.vertices:
        hit,n,idx,dist=tree.find_nearest(vertex.co);ids=tris[idx];a,b,c=[pts[i] for i in ids]
        ab=b-a;ac=c-a;ap=hit-a;aa=ab.dot(ab);bb=ab.dot(ac);cc=ac.dot(ac);den=aa*cc-bb*bb
        if abs(den)<1e-10:coeff=[1.,0.,0.]
        else:
            v=(cc*ap.dot(ab)-bb*ap.dot(ac))/den;w=(aa*ap.dot(ac)-bb*ap.dot(ab))/den;coeff=[max(0,1-v-w),max(0,v),max(0,w)]
        weight={}
        for i,t in zip(ids,coeff):
            for name,w in ws[i].items():weight[name]=weight.get(name,0)+t*w
        x=vertex.co.x
        weight={n:w for n,w in weight.items() if w>1e-7 and not (x>5 and n.endswith('_r') or x<-5 and n.endswith('_l'))}
        total=sum(weight.values());assert total>.1,(part,ob.name)
        for g in ob.vertex_groups:g.remove([vertex.index])
        for name,w in weight.items():
            if name not in groups:groups[name]=ob.vertex_groups.new(name=name)
            groups[name].add([vertex.index],w/total,'REPLACE')
    if 'rigid_bone' in ob:del ob['rigid_bone']

def trim(part,name,fn,bone,width=.105,edges=(0,1),mat=1):
    for v in edges:tube(part,name,[fn(i/80,v) for i in range(81)],width,mat,bone,8)

def small_rivets(part,fn,bone,us=(.04,.96),v=.88):
    for u in us:rivet(part,fn(u,v),bone,mat=5,r=.17)

def fitted_limb(part,a,b,t0,t1,r0,r1,lift=.45):
    """Smooth profile fitted to measured reference clearances, never its ornament."""
    a,b,axis,side,front=frame(a,b);length=(b-a).length;sign=1 if a.x>0 else -1
    samples=[]
    # FBX Blender vertex indices and Unreal readback indices are not equivalent.
    # Select by anatomical weights and spatial position, never by FBX indices.
    prefix={'knight':'upperarm_','glove':'lowerarm_','pants':'thigh_','boot':'calf_'}[part]
    bone_names=[x['name'] for x in REFS[part]['bones']]
    ref_bones={x['name']:Vector(x['world']['translation']) for x in REFS[part]['bones']}
    ends={'knight':('upperarm_','lowerarm_'),'glove':('lowerarm_','hand_'),'pants':('thigh_','calf_'),'boot':('calf_','foot_')}[part]
    for idx,pp in enumerate(REFS[part]['positions']):
        sample_side='l' if pp[0]>0 else 'r'
        influence=sum(w for bi,w in REFS[part]['weights'][idx] if bone_names[bi].startswith(prefix) and bone_names[bi].endswith('_'+sample_side))
        if influence<.45:continue
        sa,sb,sd,ss,sf=frame(ref_bones[ends[0]+sample_side],ref_bones[ends[1]+sample_side])
        p=Vector(pp);q=p-sa;t=q.dot(sd)/(sb-sa).length
        radius_limit=max(r0+r1)*(1.50 if part=='pants' else 2.3)
        if t0-.1<t<t1+.1 and (q-sd*q.dot(sd)).length<radius_limit:samples.append((t,abs(q.dot(ss)),max(0,q.dot(sf)),max(0,-q.dot(sf))))
    profile=[]
    for k in range(41):
        f=k/40;t=t0+(t1-t0)*f;near=[(x,y,z) for tt,x,y,z in samples if abs(tt-t)<.055]
        profile.append([max([max(1.4,(r0[min(j,1)]*(1-f)+r1[min(j,1)]*f)*.62)]+[q[j]+lift for q in near]) for j in range(3)])
    for _ in range(6):
        old=[p[:] for p in profile]
        for k in range(1,40):profile[k]=[.6*old[k][j]+.2*(old[k-1][j]+old[k+1][j]) for j in range(3)]
    # A shared cubic envelope removes inherited small bumps and gives both
    # limbs the same armour silhouette, while enclosing the measured sections.
    ts=np.linspace(0,1,41)
    for j in range(3):
        values=np.array([p[j] for p in profile]);fit=np.polyval(np.polyfit(ts,values,3),ts)
        fit+=max(0,float(np.max(values-fit)))+.10
        for k in range(41):profile[k][j]=float(fit[k])
    if part in LIMB_PROFILES:assert np.allclose(profile,LIMB_PROFILES[part]['radius_cm'],atol=1e-7),'Left/right cross-section mismatch: '+part
    else:LIMB_PROFILES[part]={'axis_fraction':[t0+(t1-t0)*k/40 for k in range(41)],'radius_cm':profile,'channels':['side','front','back'],'method':'paired anatomical measurements; smooth cubic enclosing profile'}
    def fn(theta,v,extra=0):
        f=max(0,min(1,v))*40;k=min(39,int(f));q=f-k
        rx=profile[k][0]*(1-q)+profile[k+1][0]*q;j=1 if math.cos(theta)>=0 else 2
        ry=profile[k][j]*(1-q)+profile[k+1][j]*q
        t=t0+(t1-t0)*v
        if part=='pants' and sign*side.x*math.sin(theta)<0:
            rx=min(rx,max(1.5,(abs(a.lerp(b,t).x)-1.15)/max(.1,abs(side.x))))
        p=limb_point(a,b,t,theta,rx+extra,ry+extra)
        if part=='pants':p.x=sign*max(.65,sign*p.x)
        return p
    return fn

def anatomical_skin(part,ob):
    """New rigid plate skin must not pick a neighbouring arm/corrective surface.

    Reference skin is retained on the flexible enclosure and existing digits.
    Newly authored plates follow their anatomical primary bones explicitly.
    """
    bones={b['name']:Vector(b['world']['translation']) for b in REFS[part]['bones']}
    groups={g.name:g for g in ob.vertex_groups};name=ob.name.lower();hint=ob.get('rigid_bone','')
    for v in ob.data.vertices:
        p=ueco(v.co);side='l' if p.x>0 else 'r'
        if part=='knight':
            if name.startswith('peened rivet') and hint.startswith(('upperarm_','lowerarm_')):ws={hint:1.}
            elif any(s in name for s in ['pauldron','shoulder','rerebrace']):ws={'upperarm_'+side:1.}
            elif any(s in name for s in ['couter','elbow']):ws={'lowerarm_'+side:1.}
            elif 'fauld' in name or 'waist' in name:ws={'pelvis':1.}
            else:
                t=max(0,min(1,(p.z-116)/24));t=t*t*(3-2*t)
                ws={'spine_03':1-t,'spine_05':t}
        elif part=='pants':
            if 'tasset' in name or 'rear lining' in name:
                t=max(0,min(1,(101-p.z)/20))*.55;ws={'pelvis':1-t,'thigh_'+side:t}
            elif 'poleyn' in name:
                t=max(0,min(1,(p.z-bones['calf_'+side].z+2)/9));ws={'calf_'+side:1-t,'thigh_'+side:t}
            else:ws={'thigh_'+side:1.}
        elif part=='glove':
            a=bones['lowerarm_'+side];b=bones['hand_'+side];t=(p-a).dot(b-a)/(b-a).length_squared
            f=max(0,min(1,(t-.88)/.17))*.8;ws={'lowerarm_'+side:1-f,'hand_'+side:f}
        else:
            if any(s in name for s in ['sabaton','instep','sole','heel']):
                t=max(0,min(1,(p.y-10)/10));ws={'foot_'+side:1-t,'ball_'+side:t}
            else:
                t=max(0,min(1,(14-p.z)/8));ws={'calf_'+side:1-t,'foot_'+side:t}
        for g in ob.vertex_groups:g.remove([v.index])
        for n,w in ws.items():
            if w<1e-7:continue
            if n not in groups:groups[n]=ob.vertex_groups.new(name=n)
            groups[n].add([v.index],w,'REPLACE')
    if 'rigid_bone' in ob:del ob['rigid_bone']

# Helmet keeps its fitted pointed sallet. All crown ornament, including feet,
# base, tail, old wing roots, and relief fragments, is removed by an allow-list.
keep=('Angular peak','Angular pointed','Articulated nape','Dark recessed','Flush gilt visor','Forged fluted sallet','Nape fine','Pierced lower','Pivot rivet','Sallet chased','Sallet medial','Sallet rolled','Visor rolled')
remove('helmet',lambda o:not o.name.startswith(keep))
set_rig('helmet')
def feather(name,a,b,c,width,normal,mat=1):
    path=curve([a,b,c],30);normal=Vector(normal).normalized()
    def fn(u,v):
        t=v*30;i=min(29,int(t));p=path[i].lerp(path[i+1],t-i)
        tangent=(path[min(30,i+1)]-path[max(0,i-1)]).normalized();across=tangent.cross(normal).normalized();q=2*u-1
        wid=width*math.sin(math.pi*(.022+.975*v))**.68*(1-.31*v)
        groove=.012*math.sin(v*math.pi*56+abs(q)*3.4)*abs(q)*(1-v)
        return p+across*(q*wid*(.73 if q<0 else 1))+normal*(.09*(1-abs(q))**4+.12*math.sin(math.pi*v)+groove)
    grid('helmet',name,fn,10,30,mat,'head',.085,.018,(.22,.85))
    tube('helmet',name+' tapered quill',[fn(.5,i/36)+normal*.025 for i in range(37)],lambda t:.052*(1-.82*t),5,'head',6)

for sign in [-1,1]:
    # Forewing emerges tangentially from a flush pivot casting. Primary feathers
    # follow a curved shoulder/elbow/wrist fan; tips vary in length and pitch.
    root=Vector((sign*10.35,.30,163.3));normal=Vector((sign,.10,.13)).normalized()
    for k in range(9):
        t=k/8
        a=root+Vector((sign*(.12+.60*t),-3.5*t,.3+4.4*t))
        tip=Vector((sign*(11.65+1.15*t),-13.2+3.0*t,164.4+11.8*t-.65*t*t))
        mid=a.lerp(tip,.53)+Vector((sign*.52,1.75,1.12))
        feather(f'White Knight temple primary {sign} {k}',a,mid,tip,1.57-.24*t,normal)
    for row in range(2):
        for k in range(6):
            t=k/5;a=root+Vector((sign*(.18+row*.12),-t*1.1,1.85*t+row*.12))
            tip=Vector((sign*(11.65+row*.15),-6.2+2.0*t-row*.8,164.1+6.4*t))
            feather(f'White Knight overlapping temple covert {sign} {row} {k}',a,a.lerp(tip,.5)+Vector((sign*.28,.2,.4)),tip,.78-.14*t,normal)
    tube('helmet','White Knight recessed temple shoulder',[root+Vector((sign*.20,-.45*i/24,2.15*i/24)) for i in range(25)],lambda t:.38-.16*t,1,'head',10)

# Retain only the fitted textile enclosure, replacing every exposed 2-series
# plate, strap ornament and atlas material. The enclosure is safety lining.
components=json.loads((P/'ReferenceBasis/reference_components.json').read_text())
for part in ['knight','pants']:
    original=next(o for o in PARTS[part] if o.name.startswith('Reference-fitted'))
    remove(part,lambda o:o!=original and not (part=='knight' and o.name.startswith(('Gorget','Peened rivet'))))
    # Recover original component indices from a temporary reference import.
    refname={'knight':'chest','pants':'pants'}[part];before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(P/'ReferenceBasis'/f'reference_{refname}.fbx'),use_anim=False,ignore_leaf_bones=True)
    added=set(bpy.data.objects)-before;basis=next(o for o in added if o.type=='MESH');activate(basis);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    keepcoords={tuple(round(c,3) for c in basis.data.vertices[i].co) for i in components[part][0]['ids']}
    for ob in added:bpy.data.objects.remove(ob,do_unlink=True)
    # Earlier axilla clearance was applied to some original points: retain those
    # by nearest-source membership rather than testing only exact coordinates.
    kd=KDTree(len(keepcoords))
    for i,co in enumerate(keepcoords):kd.insert(Vector(co),i)
    kd.balance();bm=bmesh.new();bm.from_mesh(original.data);bm.verts.ensure_lookup_table()
    doomed=[v for v in bm.verts if kd.find(v.co)[2]>(1.25 if part=='knight' else .02)]
    bmesh.ops.delete(bm,geom=doomed,context='VERTS');bm.to_mesh(original.data);bm.free()
    materials(original,4);original.name='White Knight fitted mail and padded enclosure '+part
    for face in original.data.polygons:
        for li in face.loop_indices:
            p=original.data.vertices[original.data.loops[li].vertex_index].co
            original.data.uv_layers[0].data[li].uv=(p.x/16+p.y/35,p.z/16)
    original['design_role']='coverage lining only; new outer silhouette and independent materials'

# Cuirass: full continuous enclosed oval, central keel, two asymmetrical swept
# flutes per side, scalloped armholes and narrow, rolled pale-gilt margins.
set_rig('knight');created=len(PARTS['knight'])
def cuirass(u,v):
    th=-math.pi+2*math.pi*u;front=max(0,math.cos(th));back=max(0,-math.cos(th));side=abs(math.sin(th))
    top=155.0-16.5*side**4-.3*back
    bottom=105.8+3.6*side-1.0*front**6;z=top*(1-v)+bottom*v
    width=19.8+2.05*math.sin(math.pi*v)-1.75*v
    x=width*math.sin(th);ry=13.8+9.0*(1-math.exp(-v*7))-3.0*v if front>0 else 14.5+9.0*(1-math.exp(-v*12))-4.0*v
    y=1.1+ry*math.cos(th)
    if front>0:
        q=abs(math.sin(th));relief=1.75*front**22*math.sin(math.pi*(.06+.88*v))
        for k in range(3):
            track=.17+.19*k+.41*v+.10*math.sin(math.pi*v)
            relief+=(.48-.045*k)*math.exp(-((q-track)/.068)**2)*math.sin(math.pi*v)**.7
            relief-=.13*math.exp(-((q-track-.082)/.033)**2)*math.sin(math.pi*v)
        y+=relief
    else:y-=.28*back**16*math.sin(math.pi*v)
    return Vector((x,y,z))
grid('knight','White Knight swept keeled breast and backplate',cuirass,256,96,0,'spine_04',.32,.065,(3.9,1.7))
trim('knight','White Knight cuirass rolled perimeter',cuirass,'spine_04',.14)
# An inset chase, rivets and recessed side straps are separate construction details.
for v in [.035,.967]:
    tube('knight','White Knight inset chased perimeter',[cuirass(i/128,v)+Vector((math.sin(-math.pi+2*math.pi*i/128),math.cos(-math.pi+2*math.pi*i/128),0))*.05 for i in range(129)],.033,2,'spine_04',5)
for sign in [-1,1]:
    for zlev in [.18,.73]:
        u=.5+sign*.243
        def strap(u2,v2,u=u,zlev=zlev):
            t=u+(u2-.5)*.038;p=cuirass(t,zlev+(v2-.5)*.075);th=-math.pi+2*math.pi*t
            return p+Vector((math.sin(th),math.cos(th),0))*.24
        grid('knight','White Knight recessed side fastening',strap,10,3,3,'spine_04',.12,.035,(.4,.12))
        for t in [.1,.9]:rivet('knight',strap(t,.5),'spine_04',5,.19)
# Three oblique plackart/fauld overlaps above independent tassets.
for layer in range(3):
    def fauld(u,v,layer=layer):
        th=-math.pi+2*math.pi*u;rx=20.4+layer*.85+.45*v;ry=19.3+layer*.55+.3*v
        return (rx*math.sin(th),2.3+ry*math.cos(th),111.5-layer*3.5-4.4*v-1.3*max(0,math.cos(th))**5)
    grid('knight','White Knight articulated waist lame '+str(layer),fauld,96,8,0,'pelvis',.26,.045,(3.6,.22))
    trim('knight','White Knight narrow fauld rolled hem',fauld,'pelvis',.095,edges=(1,))

for side,sign in [('l',1),('r',-1)]:
    a=BP['upperarm_'+side];b=BP['lowerarm_'+side];axis=(b-a).normalized()
    def bridge(u,v,sign=sign):
        x=sign*(8.0+(10.7+1.8*math.sin(math.pi*v))*u)
        y=13.8*math.cos(math.pi*v)
        z=146.0-3.0*u+7.7*math.sin(math.pi*v)**.75
        return (x,y,z)
    grid('knight',side+' White Knight forged clavicle bridge',bridge,32,42,0,'spine_05',.28,.07,(.65,1.3))
    for edge in [0,1]:tube('knight','White Knight clavicle bridge fine border',[bridge(edge,i/64) for i in range(65)],.10,1,'spine_05',8)
    for layer in range(5):
        def shoulder(u,v,layer=layer,a=a,b=b,sign=sign):
            th=-sign*math.pi/2+(u-.5)*3.95
            t=(-.325+.555*v) if layer==0 else (.12+(layer-1)*.135+.205*v)
            radius=12.0*math.sqrt(max(.002,1-((t-.13)/.46)**2)) if layer==0 else 10.4-3.2*max(0,t)
            # Each overlapping lame follows a convex cap, with tapered rear/front ends.
            return limb_point(a,b,t,th,radius*(.90+.10*math.sin(math.pi*u)),radius+.35)
        grid('knight',side+' White Knight five-lame pauldron '+str(layer),shoulder,48,14,0,'upperarm_'+side,.27,.055,(1.8,.36))
        trim('knight',side+' White Knight shoulder rolled lip',shoulder,'upperarm_'+side,.10,edges=(1,))
        small_rivets('knight',shoulder,'upperarm_'+side,us=(.075,.925),v=.65)
    # A low raised collar at the shoulder root matches the photo's gilt shoulder ridge.
    for rear in [False,True]:
        def guard(u,v,rear=rear,a=a,sign=sign):
            th=-sign*math.pi/2+(u-.5)*2.5
            p=limb_point(a,b,-.09+.17*v,th,10.75,11.1)
            p.z+=1.8*math.sin(math.pi*u)*(1-v)
            if rear:p.y-=1.1
            return p
        if not rear:
            grid('knight',side+' White Knight pauldron raised upper ridge',guard,40,7,0,'upperarm_'+side,.30,.05,(1.5,.18))
            trim('knight','White Knight shoulder ridge gilt piping',guard,'upperarm_'+side,.095,edges=(0,))
    upper=fitted_limb('knight',a,b,.66,.99,(7.0,7.5),(6.0,6.7),.45)
    def rerebrace(u,v):
        th=-math.pi+2*math.pi*u
        vv=v+.045*math.sin(th*sign)*math.sin(math.pi*v)
        return upper(th,vv,.24*max(0,math.cos(th*3))**8*math.sin(math.pi*v))
    grid('knight',side+' White Knight closed tapered rerebrace',rerebrace,56,24,0,'upperarm_'+side,.26,.05,(1.8,1.0))
    trim('knight','White Knight rerebrace lip',rerebrace,'upperarm_'+side,.10)
    # Convex elbow bowl and a pointed outer wing, rather than the old round badge.
    elbow=b
    def cop(u,v,elbow=elbow,sign=sign):
        th=-sign*math.pi/2+(u-.5)*4.7;ph=.40+2.2*v
        radial=6.5*math.sin(ph)
        return elbow+Vector((sign*2.3,-.25,0))+Vector((radial*math.sin(th),7.25*math.sin(ph)*math.cos(th),6.2*math.cos(ph)))
    grid('knight',side+' White Knight pointed couter bowl',cop,48,24,0,'lowerarm_'+side,.25,.06,(1.9,.8))
    trim('knight','White Knight elbow chased lip',cop,'lowerarm_'+side,.09)
    for up in [-1,1]:
        root=elbow+Vector((sign*6.7,-2.0,0))
        def petal(u,v,root=root,sign=sign,up=up):
            width=3.2*math.sin(math.pi*(.035+.96*v))**.65
            return root+Vector((sign*(v*3.4+.36*(1-abs(2*u-1))),width*(2*u-1),up*(1.4+5.4*v)))
        grid('knight',side+' White Knight swept elbow leaf '+str(up),petal,18,22,0,'lowerarm_'+side,.25,.045,(.4,.7))
        for edge in [0,1]:tube('knight','White Knight elbow leaf rolled edge',[petal(edge,i/36) for i in range(37)],.09,1,'lowerarm_'+side,7)
for ob in PARTS['knight'][created:]:
    if any(s in ob.name.lower() for s in ['pauldron','shoulder','rerebrace','couter','elbow']):skin('knight',ob)
    else:anatomical_skin('knight',ob)

# Forearms: slender fluted steel shells with three overlapping diagonal guards.
# Hands retain the independently authored articulated finger shells, with the
# same UV texel density and shared weathered silver finish as every other part.
remove('glove',lambda o:any(s in o.name for s in ['vambrace','Vambrace']))
set_rig('glove');created=len(PARTS['glove'])
for side,sign in [('l',1),('r',-1)]:
    a=BP['lowerarm_'+side];b=BP['hand_'+side];axis=(b-a).normalized()
    limb=fitted_limb('glove',a,b,.10,1.025,(6.15,6.4),(4.8,5.2),.48)
    def shell(u,v):
        th=-math.pi+2*math.pi*u
        ridge=.32*max(0,math.cos(th+sign*.75))**14*math.sin(math.pi*(.06+.88*v))
        return limb(th,v,ridge+.18*(1-v)**5)
    grid('glove',side+' White Knight fluted two-piece vambrace',shell,72,38,0,'lowerarm_'+side,.28,.065,(2.1,1.6))
    trim('glove','White Knight rolled vambrace opening',shell,'lowerarm_'+side,.11)
    for layer in range(3):
        def overlap(u,v,layer=layer):
            th=-sign*.80+(u-.5)*3.75;t=.18+layer*.23+.12*math.sin(th)+.095*v
            return limb(th,t,.30+.26*(1-v))
        grid('glove',side+' White Knight swept articulated forearm guard '+str(layer),overlap,56,8,0,'lowerarm_'+side,.23,.045,(1.5,.2))
        trim('glove','White Knight forearm guard fine border',overlap,'lowerarm_'+side,.085,edges=(1,))
        small_rivets('glove',overlap,'lowerarm_'+side,us=(.07,.93),v=.25)
    for seam in [-math.pi*.85,math.pi*.15]:
        tube('glove','White Knight vambrace recessed closure',[limb(seam,i/60,.07) for i in range(61)],.04,2,'lowerarm_'+side,5)
for ob in PARTS['glove'][created:]:skin('glove',ob)

# Pants: reference garment stays a neutral mail underlayer; all visible cuisses,
# knee defenses and long pointed split tassets have new topology and UVs.
set_rig('pants');created=len(PARTS['pants'])
for side,sign in [('l',1),('r',-1)]:
    a=BP['thigh_'+side];b=BP['calf_'+side]
    limb=fitted_limb('pants',a,b,.10,.97,(8.6,9.2),(6.7,7.5),.46)
    def kneeliner(u,v,b=b):
        th=2*math.pi*u;return b+Vector((6.7*math.sin(th),7.6*math.cos(th),8.0-17.0*v))
    grid('pants',side+' White Knight flexible poleyn joint enclosure',kneeliner,56,24,4,'calf_'+side,.16,.025,(2.3,.8))
    for rear in [False,True]:
        def cuisse(u,v,rear=rear):
            th=(-math.pi if rear else 0)+(u-.5)*3.22
            return limb(th,v,.30*max(0,math.cos(th))**14*math.sin(math.pi*v))
        grid('pants',side+' White Knight '+('rear' if rear else 'front')+' cuisse shell',cuisse,48,40,0,'thigh_'+side,.28,.055,(1.7,1.8))
        trim('pants','White Knight cuisse rolled lip',cuisse,'thigh_'+side,.095)
    for layer in range(2):
        def thigh_lame(u,v,layer=layer):
            th=(u-.5)*3.35;t=.32+layer*.27+.15*math.sin(th*sign)+.09*v
            return limb(th,t,.35+.20*(1-v))
        grid('pants',side+' White Knight oblique cuisse overlap '+str(layer),thigh_lame,56,9,0,'thigh_'+side,.24,.045,(1.8,.2))
        trim('pants','White Knight diagonal cuisse fine gilt lip',thigh_lame,'thigh_'+side,.13,edges=(1,))
    # Narrow shield knee, two moving lames and a restrained pointed lateral fin.
    for k in range(3):
        def knee(u,v,k=k,sign=sign,b=b):
            th=(u-.5)*3.35;z=b.z+6.2-k*4.5-5.9*v
            rx=8.05-.55*abs(k-1);ry=10.15-.7*abs(k-1)
            return (b.x+rx*math.sin(th),b.y+ry*math.cos(th)+.32*max(0,math.cos(th))**12,z-1.4*math.cos(th)**4*(v if k==2 else 0))
        grid('pants',side+' White Knight shield poleyn lame '+str(k),knee,48,12,0,'calf_'+side,.27,.055,(1.6,.4))
        trim('pants','White Knight poleyn rolled hem',knee,'calf_'+side,.10,edges=(1,))
    for rear in [False,True]:
        for leaf in range(2):
            def tasset(u,v,leaf=leaf,rear=rear,sign=sign):
                angle=.12+leaf*.62+.72*u
                x=sign*(2.6+19.5*math.sin(angle))
                y=(-(13.6+2.3*math.sin(math.pi*v)-2.0*v)*math.cos(angle)-1.2) if rear else (17.9*math.cos(angle)+2.0+2.0*v)
                top=104.1-1.8*leaf
                bottom=(87.8 if rear else 83.0)+3.0*leaf-(3.5 if rear else 8.3)*(1-abs(2*u-1))
                z=top*(1-v)+bottom*v
                y+=(.35*math.exp(-((u-.5)/.15)**2)*math.sin(math.pi*v))*(-1 if rear else 1)
                return (x,y,z)
            grid('pants',side+' White Knight split '+('rear' if rear else 'front')+' tasset leaf '+str(leaf),tasset,28,34,0,'thigh_'+side,.27,.06,(.65,1.2))
            trim('pants','White Knight pointed tasset bottom',tasset,'thigh_'+side,.075,edges=(1,),mat=5)
            for edge in [0,1]:tube('pants','White Knight tasset fine longitudinal rim',[tasset(edge,i/48) for i in range(49)],.07,5,'thigh_'+side,7)
            for u in [.2,.8]:
                pin=rivet('pants',tasset(u,.10),'thigh_'+side,5,.18);pin.name='White Knight tasset paired rivet'
    # A short woven lining hangs from the waist. The center vent and irregular
    # gravity folds remain below the curved seat plates, not rigid flat tabs.
    def rearcloth(u,v,sign=sign):
        x=sign*(.6+18.2*u+.95*v*math.sin(math.pi*u))
        top=103.0-2.0*u;bottom=80.2+2.6*u+.65*math.sin(u*math.pi*3+.4)
        z=top*(1-v)+bottom*v
        y=-13.8+6.1*u*u+1.6*v-1.55*math.sin(math.pi*v)
        y+=v*(.32*math.sin(u*math.pi*7+.6)+.17*math.sin(u*math.pi*13+v))
        return (x,y,z)
    grid('pants',side+' White Knight softly draped split rear lining',rearcloth,44,44,6,'pelvis',.10,.02,(1.2,1.45))
    tube('pants','White Knight woven rear lining stitched hem',[rearcloth(i/64,1) for i in range(65)],.055,6,'pelvis',6)
for ob in PARTS['pants'][created:]:
    if 'tasset' in ob.name or 'rear lining' in ob.name:anatomical_skin('pants',ob)
    else:skin('pants',ob)

# Boots: replace the old scalloped greaves, broad gold ornament and dense toe
# stripes with the photo's long faceted shin and a small number of fine lames.
remove('boot',lambda o:True);set_rig('boot');created=0
for side,sign in [('l',1),('r',-1)]:
    a=BP['calf_'+side];b=BP['foot_'+side]
    limb=fitted_limb('boot',a,b,.14,1.06,(7.4,7.8),(4.5,5.0),.42)
    for rear in [False,True]:
        def greave(u,v,rear=rear):
            th=(math.pi if rear else 0)+(u-.5)*3.30
            ridge=(.70*math.exp(-(th/.15)**2)-.09*math.exp(-((abs(th)-.38)/.08)**2))*math.sin(math.pi*(.04+.90*v)) if not rear else .08
            return limb(th,v,ridge)
        grid('boot',side+' White Knight '+('hinged rear' if rear else 'long keeled front')+' greave',greave,56,52,0,'calf_'+side,.30,.065,(1.6,2.0))
        for edge in [0,1]:tube('boot','White Knight long greave narrow side lip',[greave(edge,i/64) for i in range(65)],.10,1,'calf_'+side,8)
        trim('boot','White Knight greave rolled ankle opening',greave,'calf_'+side,.10)
    for level in [.20,.70]:
        for th in [-1.62,1.62]:
            p=limb(th,level,.2);rivet('boot',p,'calf_'+side,5,.24)
    # Measured foot envelope; bevelled pointed toe, articulated instep, heel.
    cx=sign*15.6
    def shoe(u,v):
        th=(u-.5)*math.pi;yy=-8.5+37.0*v
        width=5.6+1.4*math.sin(math.pi*v)-4.5*v**7
        height=8.0+6.3*math.exp(-((v-.32)/.24)**2)-6.3*v**3
        return (cx+width*math.sin(th),yy,.05+height*max(0,math.cos(th))**.80)
    grid('boot',side+' White Knight closed pointed sabaton',shoe,44,64,0,'foot_'+side,.28,.055,(1.3,1.8))
    def heel(u,v):
        p=Vector(shoe(u,0));p.z=.12+(p.z-.12)*(1-v);return p
    grid('boot',side+' White Knight enclosed heel cup',heel,44,12,0,'foot_'+side,.24,.045,(.85,.4))
    def sole_bottom(u,v):
        a=Vector(shoe(0,v));b=Vector(shoe(1,v));p=a.lerp(b,u);p.z=.10;return p
    grid('boot',side+' White Knight closed sabaton sole',sole_bottom,12,48,3,'foot_'+side,.2,.025,(.8,1.8))
    for k in range(4):
        def instep(u,v,k=k):
            p=Vector(shoe(u,.25+k*.115+.145*v));p.z+=.32+.12*(1-v);return p
        grid('boot',side+' White Knight four articulated instep lame '+str(k),instep,44,8,0,'foot_'+side,.20,.04,(1.3,.18))
        trim('boot','White Knight fine instep silver hem',instep,'foot_'+side,.075,edges=(1,),mat=5)
    def sole(u,v):
        th=2*math.pi*u;return (cx+(5.8+.5*math.sin(th))*math.sin(th),9.8+18.8*math.cos(th),.08+.60*v)
    grid('boot',side+' White Knight stitched sole welt',sole,72,3,3,'foot_'+side,.12,.035,(2.4,.1))
for ob in PARTS['boot']:skin('boot',ob)

# The reference garment contains raised padding and old sculpted plate relief.
# It is only a safety enclosure here: fit it inward to the actual naked player
# surface transformed into this part's reference bind, retaining its topology.
body_bones={b['name']:b for b in D['bones']}
for part in ['knight','pants','glove']:
    ref_bones={b['name']:b for b in REFS[part]['bones']}
    kd=KDTree(len(D['positions']))
    matrices={n:matrix(ref_bones[n]['world'])@matrix(body_bones[n]['world']).inverted() for n in ref_bones if n in body_bones}
    for i,(point,weights) in enumerate(zip(D['positions'],D['weights'])):
        p=Vector(point);out=Vector();total=0
        for bi,w in weights:
            b=D['bones'][bi]
            while b['name'] not in matrices and b['parent']>=0:b=D['bones'][b['parent']]
            if b['name'] in matrices:out+=(matrices[b['name']]@p)*w;total+=w
        kd.insert(out/total if total else p,i)
    kd.balance()
    lining=next(o for o in PARTS[part] if o.name.startswith(('White Knight fitted mail','Reference-fitted')))
    for v in lining.data.vertices:
        p=ueco(v.co);near,idx,dist=kd.find(p)
        if part=='glove':
            side='l' if p.x>0 else 'r'
            a=Vector(ref_bones['lowerarm_'+side]['world']['translation']);b=Vector(ref_bones['hand_'+side]['world']['translation'])
            if (p-a).dot(b-a)/(b-a).length_squared>.90:continue
        if dist>1.1:
            v.co=blendco(p+(near-p).normalized()*min(2.6,dist-1.1))
    lining.data.update()

exec(compile((P/'refine_white_coverage.py').read_text(),str(P/'refine_white_coverage.py'),'exec'),globals())
refine_white_coverage()
exec(compile((P/'refine_white_motion.py').read_text(),str(P/'refine_white_motion.py'),'exec'),globals())
refine_white_motion()
exec(compile((P/'refine_white_craft.py').read_text(),str(P/'refine_white_craft.py'),'exec'),globals())
refine_white_craft()
exec(compile((P/'refine_white_yoke.py').read_text(),str(P/'refine_white_yoke.py'),'exec'),globals())
refine_white_yoke()
exec(compile((P/'refine_white_back.py').read_text(),str(P/'refine_white_back.py'),'exec'),globals())
refine_white_back()
exec(compile((P/'refine_white_clearances.py').read_text(),str(P/'refine_white_clearances.py'),'exec'),globals())
refine_white_clearances()
exec(compile((P/'refine_white_joint_cleanup.py').read_text(),str(P/'refine_white_joint_cleanup.py'),'exec'),globals())
refine_white_joint_cleanup()
exec(compile((P/'refine_white_plate_fit.py').read_text(),str(P/'refine_white_plate_fit.py'),'exec'),globals())
refine_white_plate_fit()
exec(compile((P/'refine_white_arm_joints.py').read_text(),str(P/'refine_white_arm_joints.py'),'exec'),globals())
refine_white_arm_joints()
exec(compile((P/'refine_white_rear_drape.py').read_text(),str(P/'refine_white_rear_drape.py'),'exec'),globals())
refine_white_rear_drape()
exec(compile((P/'refine_white_attachment_finish.py').read_text(),str(P/'refine_white_attachment_finish.py'),'exec'),globals())
refine_white_attachment_finish()
exec(compile((P/'refine_white_shoulder_skin.py').read_text(),str(P/'refine_white_shoulder_skin.py'),'exec'),globals())
refine_white_shoulder_skin()
exec(compile((P/'refine_white_runtime_knees.py').read_text(),str(P/'refine_white_runtime_knees.py'),'exec'),globals())
refine_white_runtime_knees()
exec(compile((P/'refine_white_thigh_clearance.py').read_text(),str(P/'refine_white_thigh_clearance.py'),'exec'),globals())
refine_white_thigh_clearance()
exec(compile((P/'refine_white_collar_lining.py').read_text(),str(P/'refine_white_collar_lining.py'),'exec'),globals())
refine_white_collar_lining()
exec(compile((P/'refine_white_face_neck.py').read_text(),str(P/'refine_white_face_neck.py'),'exec'),globals())
refine_white_face_neck()
exec(compile((P/'refine_white_drop_seams.py').read_text(),str(P/'refine_white_drop_seams.py'),'exec'),globals())
refine_white_drop_seams()
exec(compile((P/'refine_white_chest_skirt.py').read_text(),str(P/'refine_white_chest_skirt.py'),'exec'),globals())
refine_white_chest_skirt()
exec(compile((P/'refine_white_waist_coverage.py').read_text(),str(P/'refine_white_waist_coverage.py'),'exec'),globals())
refine_white_waist_coverage()
exec(compile((P/'refine_white_plate_separation.py').read_text(),str(P/'refine_white_plate_separation.py'),'exec'),globals())
refine_white_plate_separation()
exec(compile((P/'refine_white_dorsal_surface.py').read_text(),str(P/'refine_white_dorsal_surface.py'),'exec'),globals())
refine_white_dorsal_surface()
exec(compile((P/'apply_white_knight_detail.py').read_text(),str(P/'apply_white_knight_detail.py'),'exec'),globals())
apply_white_knight_detail()

# A single physically scaled UV density on all metal, with no 2-series atlas.
for part,objects in PARTS.items():
    for ob in objects:
        ob.hide_render=False;ob['white_knight_revision']=1
        if not ob.data.uv_layers:ob.data.uv_layers.new(name='UVMap')
        if 'Wear' not in ob.data.color_attributes:
            attr=ob.data.color_attributes.new(name='Wear',type='FLOAT_COLOR',domain='POINT')
            for a in attr.data:a.color=(.06,0,0,1)
        ob.data.update()
        assert all(m.name in [x.name for x in MATS] for m in ob.data.materials),(ob.name,[m.name for m in ob.data.materials])
        if 'swept keeled breast' in ob.name:
            names={g.index:g.name for g in ob.vertex_groups}
            assert all(names[g.group].startswith('spine_') for v in ob.data.vertices for g in v.groups if g.weight>1e-6),'Cuirass must not inherit arm weights'
        if ob.name.startswith(('l White Knight','r White Knight')):
            side_sign=1 if ob.name.startswith('l ') else -1
            assert all(v.co.x*side_sign>0 for v in ob.data.vertices),'A fitted limb shell crossed the body midline: '+ob.name
# Shader preview matches the white silver / restrained champagne edge palette.
for mat,col,rough in [(MATS[0],(.68,.72,.76),.38),(MATS[1],(.69,.61,.42),.38),(MATS[2],(.16,.18,.21),.52),(MATS[3],(.15,.16,.18),.76),(MATS[4],(.24,.26,.28),.55),(MATS[5],(.78,.80,.82),.30)]:
    bs=mat.node_tree.nodes.get('Principled BSDF')
    for link in list(mat.node_tree.links):
        if link.to_node==bs and link.to_socket.name=='Base Color':mat.node_tree.links.remove(link)
    bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough
sc['white_knight_design']='No crown bird. New outer panels, pale silver finish, champagne wing castings.'
sc['white_knight_revision']='white_knight_redesign_37'
sc['white_export_optimization']=1
if (P/'white_knight_material_palette.json').exists() and (P/'T_knight_03_Ornament_Inlay.png').exists():
    tree=ast.parse((P/'setup_blender_preview.py').read_text());tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef)]
    exec(compile(tree,'setup_blender_preview.py','exec'),globals());setup_blender_preview()
bpy.ops.wm.save_as_mainfile(filepath=str(P/'Knight03_Construction.blend'));export()
model=json.loads((P/'knight03_model_stats.json').read_text());model['revision']=sc['white_knight_revision']
(P/'knight03_model_stats.json').write_text(json.dumps(model,indent=2))
(W/'white_redesign_build_result.txt').write_text('SUCCESS')
(P/'white_knight_fit_profiles.json').write_text(json.dumps(LIMB_PROFILES,indent=2))
(P/'white_redesign_provenance.json').write_text(json.dumps({'revision':1,'visible_outer_plates':'new authored topology, independent UV/materials','retained_reference_geometry':'fitted textile coverage lining only; no source atlas rendered','helmet_crown_bird_objects':0,'parts':{p:len(o) for p,o in PARTS.items()},'status':'awaiting Unreal validation'},indent=2))
