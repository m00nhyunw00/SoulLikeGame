"""Eagle knight plate harness. All authored measurements are centimetres in UE bind space.

Individual shaped plates stay editable in the construction file. Rigid plates use
their anatomical bone; flexible leather uses the player's measured skin weights.
"""
import bpy, bmesh, json, math, random, sys
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent
R=P.parents[2]
W=R/'Saved/AssetEditSessions/20261012_Knight03'
W.mkdir(parents=True,exist_ok=True)
random.seed(301)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.01
D=json.loads(((P/'ReferenceBasis/body_rest.json') if (P/'ReferenceBasis/body_rest.json').exists() else (W/'body_rest.json')).read_text())
BD={b['name']:b for b in D['bones']}
BP={n:Vector(b['world']['translation']) for n,b in BD.items()}
PARTS={n:[] for n in ['helmet','knight','glove','pants','boot']}
MATS=[]
for name,col,metal,rough in [('Steel',(.24,.255,.265),1,.34),('Gold',(.43,.295,.105),1,.37),('DarkSteel',(.075,.078,.083),1,.53),('Leather',(.028,.020,.014),0,.8),('Mail',(.095,.098,.102),1,.58),('Edge',(.31,.32,.33),1,.3)]:
    m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
    ns=m.node_tree.nodes;ls=m.node_tree.links;bs=ns.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    tex=ns.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=3.5;tex.inputs['Detail'].default_value=4
    ramp=ns.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=tuple(c*.55 for c in col)+(1,);ramp.color_ramp.elements[1].position=.82;ramp.color_ramp.elements[1].color=tuple(c*1.15 for c in col)+(1,)
    ls.new(tex.outputs['Fac'],ramp.inputs[0]);ls.new(ramp.outputs[0],bs.inputs['Base Color'])
    micro=ns.new('ShaderNodeTexNoise');micro.inputs['Scale'].default_value=140;micro.inputs['Detail'].default_value=2
    bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.035
    ls.new(micro.outputs['Fac'],bump.inputs['Height']);ls.new(bump.outputs[0],bs.inputs['Normal'])
    MATS.append(m)

def blendco(v): return Vector((v[0],-v[1],v[2]))
def ueco(v): return Vector((v[0],-v[1],v[2]))
def activate(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def matrix(t):
    q=t['rotation'];return Matrix.Translation(Vector(t['translation']))@Quaternion((q[3],q[0],q[1],q[2])).to_matrix().to_4x4()@Matrix.Diagonal(Vector((*t['scale'],1)))
def weights_for_bone(bone): return {bone:1.}
def add_weights(o,weights):
    groups={}
    for i,ws in enumerate(weights):
        for n,w in ws.items():
            if w<1e-6:continue
            if n not in groups:groups[n]=o.vertex_groups.new(name=n)
            groups[n].add([i],w,'REPLACE')
def finish(o,thick=0,bevel=.06):
    activate(o)
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    if thick:
        mod=o.modifiers.new('Forged wall thickness','SOLIDIFY');mod.thickness=thick;mod.offset=-1;mod.use_even_offset=False
        bpy.ops.object.modifier_apply(modifier=mod.name)
    if bevel:
        mod=o.modifiers.new('Soft forged edge','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.42
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for f in o.data.polygons:f.use_smooth=True
    mod=o.modifiers.new('Panel weighted normals','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=40
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return o
def mesh(part,name,vs,fs,mat=0,bone=None,weights=None,thick=.25,bevel=.05,uv=None):
    me=bpy.data.meshes.new(name);me.from_pydata([blendco(v) for v in vs],[],[tuple(reversed(f)) for f in fs]);me.update()
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    for m in MATS:me.materials.append(m)
    me.uv_layers.new(name='UVMap')
    for f in me.polygons:
        f.material_index=mat
        for li in f.loop_indices:
            vi=me.loops[li].vertex_index;v=vs[vi]
            me.uv_layers[0].data[li].uv=uv[vi] if uv else (v[0]/25+v[1]/60,v[2]/25)
    edgecount={}
    for f in fs:
        for a,b in zip(f,f[1:]+f[:1]):e=tuple(sorted((a,b)));edgecount[e]=edgecount.get(e,0)+1
    boundary={i for e,n in edgecount.items() if n==1 for i in e}
    tree=KDTree(max(1,len(boundary)))
    for j,i in enumerate(boundary):tree.insert(blendco(vs[i]),j)
    tree.balance()
    wear=me.color_attributes.new(name='Wear',type='FLOAT_COLOR',domain='POINT')
    for i,v in enumerate(me.vertices):
        d=tree.find(v.co)[2] if boundary else 10
        wear.data[i].color=(max(0,1-d/.5)*.8,.0,.0,1)
    add_weights(o,weights if weights is not None else [weights_for_bone(bone)]*len(vs))
    o['part']=part;PARTS[part].append(o)
    finish(o,thick,bevel)
    if bone:
        o['rigid_bone']=bone
        o.vertex_groups.get(bone).add(list(range(len(o.data.vertices))),1.,'REPLACE')
    return o
def grid(part,name,fn,nu,nv,mat=0,bone=None,thick=.28,bevel=.05,uvscale=(2,2)):
    vs=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
    fs=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    uv=[(i/nu*uvscale[0],j/nv*uvscale[1]) for j in range(nv+1) for i in range(nu+1)]
    return mesh(part,name,vs,fs,mat,bone,thick=thick,bevel=bevel,uv=uv)
def tube(part,name,path,r=.12,mat=1,bone=None,sides=6):
    vs=[];fs=[]
    for i,p in enumerate(path):
        p=Vector(p);t=(Vector(path[min(i+1,len(path)-1)])-Vector(path[max(i-1,0)])).normalized()
        axis=Vector((0,0,1)) if abs(t.z)<.9 else Vector((1,0,0));u=t.cross(axis).normalized();v=t.cross(u).normalized()
        rad=r(i/(len(path)-1)) if callable(r) else r
        for k in range(sides):vs.append(p+rad*(math.cos(k*2*math.pi/sides)*u+math.sin(k*2*math.pi/sides)*v))
    for i in range(len(path)-1):
        for k in range(sides):fs.append((i*sides+k,i*sides+(k+1)%sides,(i+1)*sides+(k+1)%sides,(i+1)*sides+k))
    fs.extend([tuple(range(sides-1,-1,-1)),tuple((len(path)-1)*sides+k for k in range(sides))])
    return mesh(part,name,vs,fs,mat,bone,thick=0,bevel=0)
def ellipsoid(part,name,center,radii,mat=0,bone=None,nu=24,nv=12):
    c=Vector(center)
    return grid(part,name,lambda u,v:c+Vector((radii[0]*math.sin(math.pi*(.004+.992*v))*math.cos(2*math.pi*u),radii[1]*math.sin(math.pi*(.004+.992*v))*math.sin(2*math.pi*u),radii[2]*math.cos(math.pi*(.004+.992*v)))),nu,nv,mat,bone,thick=0,bevel=0)
def rivet(part,p,bone,mat=1,r=.26):return ellipsoid(part,'Peened rivet',p,(r,r*.65,r),mat,bone,12,6)
def line(a,b,n=12):return [Vector(a).lerp(Vector(b),i/n) for i in range(n+1)]
def curve(points,n=40):
    ps=[Vector(p) for p in points];out=[]
    for i in range(n+1):
        t=i/n
        if len(ps)==3:out.append((1-t)**2*ps[0]+2*t*(1-t)*ps[1]+t*t*ps[2])
        else:out.append((1-t)**3*ps[0]+3*t*(1-t)**2*ps[1]+3*t*t*(1-t)*ps[2]+t**3*ps[3])
    return out
def frame(a,b):
    a=Vector(a);b=Vector(b);d=(b-a).normalized();front=Vector((0,1,0));front=(front-d*front.dot(d)).normalized();side=front.cross(d).normalized()
    return a,b,d,side,front
def limb_point(a,b,t,angle,rx,ry):
    a,b,d,s,f=frame(a,b);return a.lerp(b,t)+s*(rx*math.sin(angle))+f*(ry*math.cos(angle))
def cuff(part,name,a,b,t0,t1,r0,r1,bone,mat=0,arange=(-math.pi,math.pi),flute=.18,trim=True):
    # Measure actual skin cross-sections to keep the plate exterior clear of skin.
    aa,bb,dd,ss,ff=frame(a,b);length=(bb-aa).length
    skin=[]
    for p in bodypoints:
        q=p-aa;t=q.dot(dd)/length
        if t0-.06<t<t1+.06 and (q-dd*q.dot(dd)).length<19 and p.x*aa.x>0:
            skin.append((t,q.dot(ss),q.dot(ff)))
    fitting=[]
    for k in range(17):
        v=k/16;t=t0+(t1-t0)*v;rx=r0[0]*(1-v)+r1[0]*v;ry=r0[1]*(1-v)+r1[1]*v
        ratios=sorted(math.sqrt((x/rx)**2+(y/ry)**2) for tt,x,y in skin if abs(tt-t)<.065)
        factor=max(1.,ratios[int((len(ratios)-1)*.98)]+.08) if ratios else 1.
        fitting.append(min(factor,1.6))
    def fn(u,v):
        ang=arange[0]+u*(arange[1]-arange[0]);t=t0+(t1-t0)*v
        rx=r0[0]*(1-v)+r1[0]*v;ry=r0[1]*(1-v)+r1[1]*v
        k=min(15,int(v*16));q=v*16-k;fac=fitting[k]*(1-q)+fitting[k+1]*q
        rx*=fac;ry*=fac
        fl=flute*max(0,math.cos(ang*3))**4*math.sin(math.pi*v)
        return limb_point(a,b,t,ang,rx+fl,ry+fl)
    o=grid(part,name,fn,36,16,mat,bone,.22,.045,(2,1))
    if trim:
        for v in [0,1]:tube(part,name+' rolled border',[fn(i/64,v) for i in range(65)],.13,1,bone)
    return fn
def gilt_sweep(part,name,surface,center,slope,bone):
    def fn(u,v):
        t=center+slope*math.sin(2*math.pi*u)+.035*(v-.5)
        p=Vector(surface(u,max(0,min(1,t))))
        q1=Vector(surface(min(1,u+.001),max(0,min(1,t))));q2=Vector(surface(u,max(0,min(1,t+.001))))
        n=(q1-p).cross(q2-p).normalized()
        if part=='glove' and bone.startswith('lowerarm_'):
            side=bone[-1];axis=(BP['hand_'+side]-BP[bone]).normalized();radial=p-BP[bone];radial-=axis*radial.dot(axis)
            if n.dot(radial)<0:n=-n
        return p+n*.08
    grid(part,name,fn,64,2,1,bone,.12,.035,(2,.1))
