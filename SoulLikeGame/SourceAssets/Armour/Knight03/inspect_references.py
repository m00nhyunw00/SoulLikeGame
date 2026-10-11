"""Snapshot live reference geometry and bind poses without changing source assets."""
import unreal, json, hashlib, collections
from pathlib import Path
R = Path(unreal.Paths.project_dir()).resolve()
W = R / 'Saved/AssetEditSessions/20261012_Knight03'
W.mkdir(parents=True, exist_ok=True)
U = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert U.get_game_world() is None
paths = {'body':'/Game/_Assets/Characters/MetaHumans/Nasim_High/Body/SKM_Nasim_BodyMesh', 'face':'/Game/_Assets/Characters/MetaHumans/Nasim_High/Face/SKM_Nasim_FaceMesh'}
paths.update({k:'/Game/_Assets/Armour/Meshes/'+v for k,v in [('chest','SKM_knight_01'),('pants','SKM_pants_05'),('boots','SKM_boot_04'),('gloves','SKM_glove_01'),('helmet','SKM_helmet_01')]})
def vec(v): return [v.x,v.y,v.z]
def trans(t): return {'translation':vec(t.translation), 'rotation':[t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w], 'scale':vec(t.scale3d)}
baseline_path = W/'baseline.json'
if not baseline_path.exists():
    protected = []
    for folder in ['Content/_Assets/Armour','Content/_Game/Blueprints','Content/_Assets/Characters/MetaHumans','Content/_Game/Maps']:
        protected += list((R/folder).rglob('*.uasset'))
    protected += list((R/'Content').rglob('*.umap'))
    baseline = {'dirty_content':[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()], 'dirty_maps':[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()], 'map':U.get_editor_world().get_path_name(), 'hashes':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}}
    baseline_path.write_text(json.dumps(baseline,indent=2))
summary = {}
for name,path in paths.items():
    (W/'reference_progress.txt').write_text(name)
    asset = unreal.load_asset(path); dm = unreal.DynamicMesh()
    _,ok = unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(asset,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD(lod_index=0))
    assert ok == unreal.GeometryScriptOutcomePins.SUCCESS
    _,vl,gaps = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm,False); assert not gaps
    pts = [vec(v) for v in unreal.GeometryScript_List.convert_vector_list_to_array(vl)]
    _,tl,gaps = unreal.GeometryScript_MeshQueries.get_all_triangle_indices(dm,False); assert not gaps
    tris = [vec(v) for v in unreal.GeometryScript_List.convert_triangle_list_to_array(tl)]
    _,infos = unreal.GeometryScript_BoneWeights.get_all_bones_info(dm)
    weights=[]; hist=collections.Counter(); used=collections.Counter()
    if name != 'face':
        for vi in range(len(pts)):
            _,ws,valid=unreal.GeometryScript_BoneWeights.get_vertex_bone_weights(dm,vi); assert valid
            ww=[[w.bone_index,w.weight] for w in ws if w.weight>1e-6]
            assert abs(sum(w[1] for w in ww)-1)<.002
            weights.append(ww); hist[len(ww)]+=1
            for bi,wt in ww: used[str(infos[bi].name)]+=1
    data={'path':path,'skeleton':asset.skeleton.get_path_name(),'positions':pts,'triangles':tris,'weights':weights,'bones':[{'name':str(b.name),'index':b.index,'parent':b.parent_index,'local':trans(b.local_transform),'world':trans(b.world_transform)} for b in infos], 'materials':[(str(s.material_slot_name),s.material_interface.get_path_name()) for s in asset.materials]}
    (W/(name+'_rest.json')).write_text(json.dumps(data))
    summary[name]={'vertices':len(pts),'triangles':len(tris),'bones':len(infos),'bounds':[[min(p[i] for p in pts),max(p[i] for p in pts)] for i in range(3)],'materials':data['materials'],'skeleton':data['skeleton'],'influence_histogram':dict(hist),'used_bones':dict(used)}
bp={}
for name in ['Chest2','Pants2','Boots2','Gloves2','Helmet2']:
    cls=unreal.EditorAssetLibrary.load_blueprint_class('/Game/_Game/Blueprints/Equipments/Armour/BP_'+name)
    obj=unreal.get_default_object(cls)
    try:
        mesh=obj.get_editor_property('mesh'); bp[name]={'component':mesh.get_path_name(),'mesh':mesh.skeletal_mesh_asset.get_path_name(),'relative':str(mesh.get_relative_transform())}
    except Exception as e: bp[name]={'inspection_error':str(e)}
summary['blueprints']=bp
(W/'reference_summary.json').write_text(json.dumps(summary,indent=2))
(W/'reference_progress.txt').write_text('COMPLETE')
print(json.dumps({k:{x:v[x] for x in ['vertices','triangles','bounds']} for k,v in summary.items() if k!='blueprints'}))
