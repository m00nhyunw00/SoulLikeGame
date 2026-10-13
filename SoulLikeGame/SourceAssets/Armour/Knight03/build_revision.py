"""Reference-fitted eagle harness. Original 2-series surfaces keep their UVs and rig.

The original geometry is not scaled, decimated, or rebound. New plate pieces use
the corresponding reference bind pose. Helmet uses the measured Nasim head bind.
"""
from pathlib import Path
exec((Path(__file__).parent/'plate_geometry.py').read_text(),globals())
import shutil
from mathutils.bvhtree import BVHTree
BASE=P/'ReferenceBasis';BASE.mkdir(exist_ok=True)
REFS={}
for part,refname in [('knight','chest'),('pants','pants'),('boot','boots'),('glove','gloves')]:
    src=W/('reference_'+refname+'.fbx');dst=BASE/src.name
    if not dst.exists():shutil.copy2(src,dst)
    before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(dst),use_anim=False,ignore_leaf_bones=True)
    new=set(bpy.data.objects)-before
    o=next(o for o in new if o.type=='MESH')
    activate(o);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    o.parent=None;o.matrix_world=Matrix.Identity(4)
    for mod in list(o.modifiers):o.modifiers.remove(mod)
    for other in new:
        if other!=o:bpy.data.objects.remove(other,do_unlink=True)
    o.name='Reference-fitted '+refname;o['part']=part;o['basis']='Unmodified reference surface/UV/weights'
    # Keep atlas-aligned UVs, split normals and vertex weights intact.
    mat=bpy.data.materials.new('Ref'+refname.capitalize());mat.use_nodes=True
    nodes=mat.node_tree.nodes;links=mat.node_tree.links;bs=nodes.get('Principled BSDF')
    prefix={'chest':'T_chest_knight_01_a','pants':'T_legs_knight_01','boots':'T_legs_knight_01','gloves':'T_gloves_01'}[refname]
    texturefile=BASE/(prefix+'_D.tga')
    if not texturefile.exists():shutil.copy2(W/texturefile.name,texturefile)
    tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(texturefile),check_existing=True)
    links.new(tex.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Metallic'].default_value=.85;bs.inputs['Roughness'].default_value=.42
    o.data.materials.clear();o.data.materials.append(mat)
    o.data.uv_layers[0].name='UVMap'
    for f in o.data.polygons:f.material_index=0
    PARTS[part].append(o)
    referencefile=BASE/(refname+'_rest.json')
    if not referencefile.exists():shutil.copy2(W/referencefile.name,referencefile)
    ref=json.loads(referencefile.read_text());REFS[part]=ref
    (BASE/(refname+'_rig.json')).write_text(json.dumps({'path':ref['path'],'skeleton':ref['skeleton'],'bones':ref['bones']}))

def set_rig(part):
    global BP,BD
    ref=D if part=='helmet' else REFS[part]
    BD={b['name']:b for b in ref['bones']};BP={n:Vector(b['world']['translation']) for n,b in BD.items()}
def surface_tree(part):
    ob=PARTS[part][0];tree=KDTree(len(ob.data.vertices))
    for v in ob.data.vertices:tree.insert(ueco(v.co),v.index)
    tree.balance();return tree
def drape(part,point,margin=.4):
    ob=PARTS[part][0];tree=TREES[part]
    co,i,d=tree.find(Vector(point));normal=ueco(ob.data.vertices[i].normal)
    return co+normal*margin
TREES={part:surface_tree(part) for part in REFS}
BVHS={part:BVHTree.FromPolygons([v.co for v in objs[0].data.vertices],[list(f.vertices) for f in objs[0].data.polygons]) for part,objs in PARTS.items() if part in REFS}
def ray_surface(part,origin,direction,fallback,margin):
    origin=Vector(origin);direction=Vector(direction).normalized()
    hit,n,idx,d=BVHS[part].ray_cast(blendco(origin),blendco(direction),8)
    distance=d if hit is not None else fallback
    return origin+direction*(distance+margin)

# The cuirass and arms retain the reference's actual clearances. A closed gorget
# follows the neck and overlaps the existing padded shoulder yoke.
set_rig('knight')
neck=BP['neck_01'];chest=BP['spine_05'] if 'spine_05' in BP else BP['spine_04']
for k in range(3):
    z=neck.z-9.0+k*3.0;rx=11.4-k*1.35;ry=10.1-k*.9
    def collar(u,v,z=z,rx=rx,ry=ry):
        th=2*math.pi*u
        return (rx*(1-.13*v)*math.sin(th),neck.y+ry*(1-.12*v)*math.cos(th),z+4.1*v-.45*math.cos(th))
    bn='neck_01' if k==2 else 'spine_04'
    grid('knight','Gorget overlapping lame '+str(k),collar,72,8,0,bn,.24,.045,(2,.4))
    tube('knight','Gorget rolled edge',[collar(i/80,1) for i in range(81)],.14,1,bn,8)
    for u in [.20,.80]:rivet('knight',collar(u,.66),bn,r=.22)

# New broad pointed tassets over the reference's fitted under-skirt. Five long
# flutes are modelled in each plate; its thin raised rim follows the same curve.
set_rig('pants')
for side,sign in [('l',1),('r',-1)]:
    hip=BP['thigh_'+side]
    for rear in [False,True]:
        for layer in range(2):
            def tasset(u,v,sign=sign,rear=rear,layer=layer):
                x=sign*(3.4+15.3*u+.9*v)
                top=105.5-layer*6.5-2.3*u
                bottom=85.0-layer*3.0-6.8*(1-abs(2*u-1))
                z=top*(1-v)+bottom*v
                y=(16.4-3.2*u+1.1*math.sin(math.pi*u))*(-1 if rear else 1)+2.2
                y+=(.22*math.cos(8*math.pi*u)+.40*(1-abs(2*u-1))**8)*math.sin(math.pi*v)*(-1 if rear else 1)
                return (x,y,z)
            bn='thigh_'+side
            grid('pants',side+(' rear' if rear else ' front')+' pointed fluted tasset '+str(layer),tasset,42,20,0,bn,.25,.055,(1,1.3))
            for edge in [lambda t:tasset(t,1),lambda t:tasset(0,t),lambda t:tasset(1,t)]:tube('pants','Tasset fine rolled gold margin',[edge(i/48) for i in range(49)],.13,1,bn,7)
            for u in [.10,.88]:
                rivet('pants',tasset(u,.12),bn,r=.24)
                rivet('pants',tasset(u,.23),bn,r=.18)

# Plate gauntlets follow the reference gauntlets rather than body radius guesses.
set_rig('glove')
bodypoints=[Vector(v) for v in REFS['glove']['positions']]
for side,sign in [('l',1),('r',-1)]:
    elbow=BP['lowerarm_'+side];wrist=BP['hand_'+side]
    aa,bb,dd,ss,ff=frame(elbow,wrist);length=(bb-aa).length
    pts=[]
    for p in bodypoints:
        q=p-aa;t=q.dot(dd)/length
        if p.x*sign>0:pts.append((t,q.dot(ss),q.dot(ff)))
    def gauntlet(u,v):
        t=.20+.77*v;th=-math.pi+2*math.pi*u
        near=[(x,y) for tt,x,y in pts if abs(tt-t)<.055]
        rx=max([abs(x) for x,y in near]+[3.7])+.32
        ry=max([abs(y) for x,y in near]+[3.9])+.32
        ridge=.28*max(0,math.cos(th))**12
        return limb_point(elbow,wrist,t,th,rx+ridge,ry+ridge)
    grid('glove',side+' fitted fluted steel vambrace',gauntlet,56,30,0,'lowerarm_'+side,.23,.05,(2,1.4))
    for vv in [0,1]:tube('glove','Vambrace rolled gilt rim',[gauntlet(i/72,vv) for i in range(73)],.13,1,'lowerarm_'+side,7)
    for center in [.24,.65]:gilt_sweep('glove','Swept narrow vambrace band',gauntlet,center,.11,'lowerarm_'+side)
    mid=BP['middle_01_'+side];across=(BP['pinky_01_'+side]-BP['index_01_'+side]).normalized();along=(mid-wrist).normalized();normal=along.cross(across).normalized()
    if normal.x*sign<0:normal=-normal
    for k in range(4):
        def handplate(u,v,k=k):
            t=.09+k*.19+.26*v
            origin=wrist.lerp(mid,t)+across*((2*u-1)*3.25)
            return ray_surface('glove',origin,normal,2.0,.42+.12*(1-abs(2*u-1)))
        grid('glove',side+' articulated metacarpal lame '+str(k),handplate,16,5,0,'hand_'+side,.15,.035,(.6,.2))
        tube('glove','Metacarpal rolled rim',[handplate(i/24,1) for i in range(25)],.085,5,'hand_'+side,6)
    for finger in ['thumb','index','middle','ring','pinky']:
        for seg in [1,2,3]:
            bn=f'{finger}_{seg:02}_{side}';a=BP[bn]
            b=BP[f'{finger}_{seg+1:02}_{side}'] if seg<3 else a+(a-BP[f'{finger}_{seg-1:02}_{side}']).normalized()*2.1
            axis=(b-a).normalized();n=(normal-axis*normal.dot(axis)).normalized();q=axis.cross(n)
            def digit(u,v,a=a,b=b,n=n,q=q):
                th=-1.65+3.3*u
                return ray_surface('glove',a.lerp(b,.025+.95*v),n*math.cos(th)+q*math.sin(th),.90,.23)
            grid('glove',bn+' overlapping steel scale',digit,12,7,0,bn,.12,.025,(.3,.4))

# Helmet: a restrained sallet with a creased beak, sculpted temple wings and a
# compact eagle whose mantle joins curved, overlapping flight feathers.
set_rig('helmet')
def crown(u,v):
    th=-math.pi+2*math.pi*u
    bot=162.0 if abs(th)<1.05 else 153.6 if abs(th)<1.8 else 149.7
    ph=.003+(math.acos((bot-161.0)/13.1)-.003)*v
    rib=.13*math.cos(th*6)**12*math.sin(ph)**2
    return ((10.0+rib)*math.sin(th)*math.sin(ph),.15+(11.8+rib)*math.cos(th)*math.sin(ph),161.0+13.1*math.cos(ph))
grid('helmet','Forged fluted sallet skull',crown,96,44,0,'head',.30,.045,(3,2))
tube('helmet','Sallet rolled lower edge',[crown(i/128,1) for i in range(129)],.14,1,'head',8)
def brow(u,v):
    th=-1.55+3.10*u;c=max(0,math.cos(th));x=(10.25+1.0*v)*math.sin(th)
    y=.4+(11.9+7.3*v*c**6)*math.cos(th)
    z=166.5-4.4*v-1.5*c*v+1.15*(1-v)*c**9
    return (x,y,z)
grid('helmet','Creased beak brow and visor peak',brow,92,16,0,'head',.26,.055,(2,1))
tube('helmet','Peaked brow gilt fillet',[brow(i/100,1) for i in range(101)],.11,1,'head',7)
for sign in [-1,1]:
    # The brow relief is a shallow chased curve seated on the actual plate.
    for k in range(2):
        path=[]
        for i in range(49):
            t=i/48;u=.5+sign*(.09+.25*t);v=.17+k*.22+.15*math.sin(math.pi*t)
            p=Vector(brow(u,v));p.z+=.07;path.append(p)
        tube('helmet','Swept chased brow ornament',path,.075,1,'head',6)
def faceplate(u,v):
    th=-1.43+2.86*u;c=max(0,math.cos(th))
    return ((9.65-.25*v)*math.sin(th),.4+(12.7+1.1*math.sin(math.pi*v)-1.9*v)*math.cos(th)+.65*c**14,159.75-9.5*v+.8*abs(math.sin(th)))
nu,nv=88,24;vs=[faceplate(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)];fs=[]
for j in range(nv):
    for i in range(nu):
        hole=j in [11,12,17,18] and any(k<=i<k+2 for k in [16,23,30,37,49,56,63,70])
        if not hole:fs.append((j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i))
mesh('helmet','Pierced lower beak and cheek defense',vs,fs,0,'head',thick=.28,bevel=.03,uv=[(i/nu*2,j/nv) for j in range(nv+1) for i in range(nu+1)])
for vv in [0,1]:tube('helmet','Visor rolled rim',[faceplate(i/96,vv) for i in range(97)],.105,1,'head',7)
grid('helmet','Dark recessed ventilation liner',lambda u,v:Vector(faceplate(u,v))-Vector((0,.40,0)),64,20,2,'head',.10,0,(2,1))
for k in range(3):
    def nape(u,v,k=k):
        th=1.38+(2*math.pi-2.76)*u
        return ((10.0+.38*k+.48*v)*math.sin(th),.0+(11.0+.34*k+.42*v)*math.cos(th),155-k*2.55-3.45*v)
    grid('helmet','Articulated nape defense '+str(k),nape,64,8,0,'head',.22,.045,(2,.4))
    tube('helmet','Nape fine gilt border',[nape(i/72,1) for i in range(73)],.105,1,'head',7)

def plumage(name,controls,width,normal=(0,1,0),thick=.075,barbs=False):
    path=curve(controls,28);normal=Vector(normal).normalized()
    def f(u,v):
        pos=v*28;i=min(27,int(pos));p=path[i].lerp(path[i+1],pos-i)
        tangent=(path[min(28,i+1)]-path[max(0,i-1)]).normalized();cross=tangent.cross(normal).normalized()
        w=width*(math.sin(math.pi*(.018+.977*v))**.61)*(1-.30*v)
        x=2*u-1;ridge=.085*(1-abs(x))**3+.018*math.sin(2*math.pi*(v*24-abs(x)*.8))*abs(x)
        return p+cross*(x*w*(.87 if x<0 else 1))+normal*(ridge+.10*math.sin(math.pi*v))
    grid('helmet',name,f,8,28,1,'head',thick,.018,(.4,1))
    tube('helmet',name+' rachis',[f(.5,i/32)+normal*.04 for i in range(33)],lambda t:.055*(1-.90*t),1,'head',5)
    if barbs:
        for k in range(2,19):
            t=.06+k*.042
            for side in [-1,1]:
                points=[f(.5+side*.44*j/6,t+.047*j/6)+normal*.025 for j in range(7)]
                tube('helmet',name+' chased barb',points,.022,1,'head',4)
    return f

for sign in [-1,1]:
    ellipsoid('helmet','Flush gilt visor pivot',(sign*10.2,1.1,162),(.6,.91,.91),1,'head',24,12)
    ellipsoid('helmet','Pivot rivet',(sign*10.62,1.1,162),(.19,.36,.36),5,'head',16,10)
    # Broad backward-swept temple wing, large vanes merging into a root casting.
    for k in range(7):
        t=k/6
        plumage('Temple gilt wing vane '+str(sign)+' '+str(k),[(sign*10.0,1.1,163.0+t),(sign*(10.9+.3*t),-4.1,164.2+2.4*t),(sign*(11.3+.6*t),-12.4+2.0*t,163.0+9.0*t)],1.15-.16*t,normal=(sign,0,0),barbs=k in [1,3,5])

def loft(name,rings,mat=1):
    # Each ring: center, transverse radius, front-to-back radius. Closed ends.
    vs=[];fs=[];n=28
    for center,rx,ry in rings:
        for k in range(n):
            t=2*math.pi*k/n;vs.append(Vector(center)+Vector((rx*math.sin(t),ry*math.cos(t),0)))
    for j in range(len(rings)-1):
        for k in range(n):fs.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
    fs.extend([tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+k for k in range(n))])
    o=mesh('helmet',name,vs,fs,mat,'head',thick=0,bevel=0)
    activate(o);m=o.modifiers.new('Sculpted organic transitions','SUBSURF');m.levels=2;bpy.ops.object.modifier_apply(modifier=m.name)
    return o

loft('Eagle continuous breast mantle and neck',[
    ((0,-1.6,175.1),.6,.75),((0,-1.2,175.8),1.05,1.3),((0,-.7,177),1.75,1.95),((0,-.1,179),2.15,2.2),((0,.65,181),1.85,1.8),((0,1.2,182.8),1.20,1.18),((0,1.7,184.3),.94,.92),((0,2.1,185.4),.84,1.0),((0,2.4,186.0),.35,.5)])
loft('Eagle angular head',[
    ((0,2.4,184.6),.43,.7),((0,2.8,185.1),.91,1.38),((0,2.9,186.0),1.00,1.56),((0,2.5,186.7),.87,1.25),((0,2.3,187.0),.35,.6)])
mesh('helmet','Eagle hooked beak',[(-.56,4.0,186.65),(.56,4.0,186.65),(0,6.1,186.2),(0,6.0,185.1),(0,5.43,185.72),(-.40,4.3,185.68),(.40,4.3,185.68)],[(0,1,2),(0,2,3,4,5),(1,6,4,3,2),(5,4,6),(0,5,6,1)],1,'head',thick=0,bevel=.065)
for sign in [-1,1]:
    ellipsoid('helmet','Eagle deep-set eye',(sign*.90,3.38,186.2),(.13,.20,.145),2,'head',14,8)
    tube('helmet','Eagle fierce brow',curve([(sign*.95,3.82,186.58),(sign*1.04,3.19,186.69),(sign*.78,2.63,186.63)],20),.14,1,'head',7)
    # Short hocks and three gripping toes sit directly on the crest shoe.
    tube('helmet','Compact eagle hock',curve([(sign*1.25,.05,177.9),(sign*1.40,1.0,175.8),(sign*1.22,2.13,175.0)],18),lambda t:.34-.11*t,1,'head',10)
    for j in range(3):tube('helmet','Gripping hooked talon',curve([(sign*1.20,2.0,175.1),(sign*(.65+.55*j),3.15,174.8),(sign*(.65+.55*j),3.35,174.25)],16),lambda t:.145*(1-.72*t),1,'head',7)
    # A curved leading edge and a continuous inner web give the wing volume.
    spine=curve([(sign*1.6,-.5,181),(sign*8.0,-1.1,185),(sign*10.2,-3.0,195),(sign*8.0,-4.1,200)],48)
    tube('helmet','Curved eagle wing leading edge',spine,lambda t:.78*(1-.85*t),1,'head',10)
    def wingweb(u,v,sign=sign):
        pos=v*48;i=min(47,int(pos));c=spine[i].lerp(spine[i+1],pos-i)
        spread=(3.5*math.sin(math.pi*v)+1.0)*(1-v*.7)
        return c+Vector((sign*spread*u,-.42*u,-2.0*u*(1-v)))
    grid('helmet','Eagle cast wing web '+str(sign),wingweb,12,40,1,'head',.25,.035,(.8,1.8))
    for k in range(14):
        t=k/13
        a=(sign*(2.3+7.0*math.sin(t*math.pi*.63)),-.8-3.1*t,181.0+17.0*t)
        b=(sign*(8.5+8.0*math.sin(t*math.pi)),-1.6-3.0*t,181.0+18.6*t)
        e=(sign*(10.1+7.1*math.sin(t*math.pi)-2.3*t),-2.7-2.3*t,180.6+21.0*t)
        plumage('Eagle curved flight feather '+str(sign)+' '+str(k),[a,b,e],1.28-.52*t,barbs=True)
    for row in range(2):
        for k in range(10-row):
            t=k/(9-row);a=(sign*(1.7+6.0*t),-.04-row*.17,180.8+15.5*t)
            e=(sign*(4.8+7.6*t-row*.6),-.32-row*.17,180.7+17.7*t)
            plumage('Eagle overlapping covert '+str(sign)+str(row)+str(k),[a,Vector(a).lerp(Vector(e),.5)+Vector((0,.12,.6)),e],.82-.28*t)
for k in range(7):
    t=(k-3)/3
    plumage('Eagle tapered tail '+str(k),[(t*.65,-1.6,178),(t*2.1,-4.8,176.5),(t*3.5,-8.4,171.9+abs(t)*1.8)],.83,normal=(0,-.2,1))
for side,sign in [('l',1),('r',-1)]:
    for row in range(4):
        for col in range(3):
            x=sign*(.30+col*.49);z=178.2+row*1.45;y=1.45+.35*math.sin(row/3*math.pi)
            plumage('Eagle breast chased plumage '+side+str(row)+str(col),[(x,y,z+.9),(x*1.12,y+.18,z),(x*.88,y+.05,z-.85)],.35)

def studio():
    world=bpy.data.worlds.new('Neutral studio');sc.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.105,.11,1);world.node_tree.nodes['Background'].inputs[1].default_value=.5
    for name,pos,power,size in [('Key',(90,-150,235),1700000,110),('Fill',(-150,-20,140),1100000,120),('Rim',(40,110,230),1800000,100)]:
        ld=bpy.data.lights.new(name,'AREA');ld.energy=power;ld.size=size;ob=bpy.data.objects.new(name,ld);sc.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector((0,0,110))-ob.location).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.cameras.new('Camera');o=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(o);sc.camera=o;cam.type='ORTHO';cam.ortho_scale=225
    o.location=(270,-440,160);o.rotation_euler=(Vector((0,0,108))-o.location).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=True;sc.render.resolution_x=1050;sc.render.resolution_y=1400;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX'
    return o

def export(only_parts=None):
    stats=json.loads((P/'knight03_model_stats.json').read_text()) if only_parts else {'unit':'cm','parts':{}}
    stats['revision']=sc.get('white_knight_revision','photo_harness_v21')
    optimization=[]
    if sc.get('white_export_optimization'):
        exec(compile((P/'optimize_white_export.py').read_text(),str(P/'optimize_white_export.py'),'exec'),globals())
    offsets={'helmet':(0,0,155.7938385),'knight':(0,0,117.144),'pants':(0,0,62.502),'glove':(0,0,102.889),'boot':(0,0,0)}
    for part,objects in PARTS.items():
        if only_parts and part not in only_parts:continue
        copies=[]
        for o in objects:
            c=o.copy();c.data=o.data.copy();sc.collection.objects.link(c);copies.append(c)
            if c.data.uv_layers:c.data.uv_layers[0].name='UVMap'
            if sc.get('white_export_optimization') and part!='helmet':optimize_white_copy(c,optimization)
        bpy.ops.object.select_all(action='DESELECT')
        for o in copies:o.select_set(True)
        bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();o=copies[0];o.name='SM_'+part+'_03'
        m=o.modifiers.new('Explicit triangles','TRIANGULATE');m.keep_custom_normals=True;bpy.ops.object.modifier_apply(modifier=m.name)
        if part=='helmet':
            m=o.modifiers.new('Preserve silhouette with reduced interior tessellation','DECIMATE');m.ratio=.40;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=m.name)
        # No whole-mesh decimation: reference topology, seams and normals survive.
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.dissolve_degenerate(bm,dist=.000005,edges=bm.edges)
        bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
        activate(o)
        for group in o.vertex_groups:group.lock_weight=False
        bpy.ops.object.vertex_group_normalize_all(lock_active=False)
        # Degenerate-edge repair can interpolate a previously locked group in
        # Blender 5. Normalize the complete final vector before JSON/FBX export.
        for vertex in o.data.vertices:
            row=[(g.group,g.weight) for g in vertex.groups];total=sum(w for _,w in row)
            assert total>1e-8,(part,vertex.index,'unweighted export vertex')
            if abs(total-1)>1e-6:
                for group,weight in row:o.vertex_groups[group].add([vertex.index],weight/total,'REPLACE')
        positions=[list(ueco(v.co)) for v in o.data.vertices];groups={g.index:g.name for g in o.vertex_groups}
        weights=[[[groups[g.group],g.weight] for g in v.groups if g.weight>1e-6] for v in o.data.vertices]
        assert all(abs(sum(w for n,w in ws)-1)<.002 for ws in weights)
        ref=D if part=='helmet' else REFS[part]
        assert all(n in {b['name'] for b in ref['bones']} for ws in weights for n,w in ws)
        skin_path=P/(part+'_03_skin.json');skin_pending=skin_path.with_suffix('.export.json')
        skin_pending.write_text(json.dumps({'positions':positions,'weights':weights,'static_to_skeletal_translation':offsets[part],'rig_reference':ref['path']}))
        skin_pending.replace(skin_path)
        for v in o.data.vertices:v.co-=blendco(offsets[part])
        activate(o)
        bpy.ops.export_scene.fbx(filepath=str(P/(o.name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',global_scale=1.,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=True,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False)
        stats['parts'][part]={'static':o.name,'skeletal':'SKM_'+part+'_03','rig_reference':ref['path'],'rig_reference_key':'body' if ref['path']==D['path'] else {'knight':'chest','pants':'pants','glove':'gloves','boot':'boots'}[part],'skeleton':ref['skeleton'],'offset':offsets[part],'vertices':len(o.data.vertices),'triangles':len(o.data.polygons),'materials':[m.name for m in o.data.materials],'components':len(objects)}
        bpy.data.objects.remove(o,do_unlink=True)
    (P/'knight03_model_stats.json').write_text(json.dumps(stats,indent=2));print(json.dumps(stats))
    if optimization:
        report=P/'white_export_optimization_report.json'
        if only_parts and report.exists():
            optimization=[x for x in json.loads(report.read_text())['components'] if x['part'] not in only_parts]+optimization
        report.write_text(json.dumps({'source_construction_unchanged':True,'lining_not_decimated':True,'sample_surface_error_limit_cm':.035,'volume_error_limit':.025,'components':optimization},indent=2))

if __name__=='__main__':
    exec((P/'refine_helmet.py').read_text(),globals());refine_helmet(PARTS['helmet'])
    exec((P/'refine_photo_v8.py').read_text(),globals());apply_photo_refinement()
    exec((P/'refine_photo_v9.py').read_text(),globals());finish_photo_refinement()
    exec((P/'refine_harness_v10.py').read_text(),globals());refine_harness()
    exec((P/'refine_harness_v11.py').read_text(),globals());refine_photo_harness()
    exec((P/'refine_crest_v12.py').read_text(),globals());refine_crest()
    exec((P/'refine_harness_v13.py').read_text(),globals());finish_harness()
    exec((P/'refine_crest_v14.py').read_text(),globals());finish_crest()
    exec((P/'refine_skin_v15.py').read_text(),globals());refine_surface_skin()
    exec((P/'refine_gauntlets_v16.py').read_text(),globals());refine_gauntlets()
    exec((P/'seat_talons.py').read_text(),globals());seat_talons()
    exec((P/'refine_wings_v18.py').read_text(),globals());refine_wings()
    exec((P/'refine_gorget.py').read_text(),globals());refine_gorget()
    exec((P/'refine_underarm.py').read_text(),globals());refine_underarm()
    camera=studio();bpy.ops.wm.save_as_mainfile(filepath=str(P/'Knight03_Construction.blend'));export()
    # Only helmet has a different reference bind; render the helmet separately.
    for part,objs in PARTS.items():
        if part!='helmet':
            for o in objs:o.hide_render=True
    camera.data.ortho_scale=67;camera.location=(80,-135,183);camera.rotation_euler=(Vector((0,-1,175))-camera.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=1250;sc.render.resolution_y=1250;sc.render.filepath=str(W/'revision6_helmet_studio.png');bpy.ops.render.render(write_still=True)
    (W/'revision6_build_complete.txt').write_text('COMPLETE')
