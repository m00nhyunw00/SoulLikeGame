"""Distance LODs, actual asset/bind/skin/tangent correspondence, and owned saves."""
import unreal,json,math,hashlib
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();P=R/'SourceAssets/Armour/Knight03';W=R/'Saved/AssetEditSessions/20261012_Knight03'
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is None
parts=globals().get('parts',['helmet','knight','glove','pants','boot'])
st=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem);ss=unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
model=json.loads((P/'knight03_model_stats.json').read_text());ref=json.loads((W/'body_rest.json').read_text());reports={}
def read(asset,lod=0,render=False):
    dm=unreal.DynamicMesh();fn=unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh if isinstance(asset,unreal.SkeletalMesh) else unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh
    _,ok=fn(asset,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(request_tangents=True),unreal.GeometryScriptMeshReadLOD(lod_index=lod,lod_type=unreal.GeometryScriptLODType.RENDER_DATA if render else unreal.GeometryScriptLODType.SOURCE_MODEL));assert ok==unreal.GeometryScriptOutcomePins.SUCCESS
    _,vl,gaps=unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm,False);assert not gaps
    return dm,[[v.x,v.y,v.z] for v in unreal.GeometryScript_List.convert_vector_list_to_array(vl)]
for part in parts:
    ref=json.loads((W/(model['parts'][part].get('rig_reference_key','body')+'_rest.json')).read_text())
    (W/'verification_progress.txt').write_text(part+' LODs')
    sp='/Game/_Assets/Armour/Meshes/SM_'+part+'_03';kp='/Game/_Assets/Armour/Meshes/SKM_'+part+'_03'
    sm=unreal.load_asset(sp);sk=unreal.load_asset(kp);assert sm and sk
    assert st.set_lods(sm,unreal.StaticMeshReductionOptions(auto_compute_lod_screen_size=False,reduction_settings=[unreal.StaticMeshReductionSettings(percent_triangles=p,screen_size=s) for p,s in [(1.,1.),(.4,.35),(.14,.16),(.055,.06)]]))==4
    assert ss.regenerate_lod(sk,4,True,False)
    sd,sv=read(sm);kd,kv=read(sk);off=model['parts'][part]['offset']
    assert len(sv)==len(kv) and sd.get_triangle_count()==kd.get_triangle_count()
    error=max(math.dist(b,[a[i]+off[i] for i in range(3)]) for a,b in zip(sv,kv));assert error<.002,error
    _,bones=unreal.GeometryScript_BoneWeights.get_all_bones_info(kd);assert len(bones)==len(ref['bones'])
    binderror=0.
    for b,r in zip(bones,ref['bones']):
        assert str(b.name)==r['name'] and b.parent_index==r['parent']
        binderror=max(binderror,math.dist([b.world_transform.translation.x,b.world_transform.translation.y,b.world_transform.translation.z],r['world']['translation']))
    assert binderror<.002
    maxerror=0.;cross=0;unexpectedcross=0;unweighted=0;maxinfluences=0
    reference_cross=[]
    for pt,ws in zip(ref['positions'],ref['weights']):
        names=[ref['bones'][bi]['name'] for bi,wt in ws if wt>1e-5]
        if (pt[0]>5 and any(n.endswith('_r') for n in names)) or (pt[0]<-5 and any(n.endswith('_l') for n in names)):
            reference_cross.append(pt)
    for vi,p in enumerate(kv):
        _,ws,valid=unreal.GeometryScript_BoneWeights.get_vertex_bone_weights(kd,vi);assert valid
        ws=[w for w in ws if w.weight>1e-5];unweighted+=not bool(ws);maxinfluences=max(maxinfluences,len(ws));maxerror=max(maxerror,abs(sum(w.weight for w in ws)-1))
        names=[str(bones[w.bone_index].name) for w in ws]
        opposite=(p[0]>5 and any(n.endswith('_r') for n in names)) or (p[0]<-5 and any(n.endswith('_l') for n in names))
        if opposite:
            cross+=1
            if not any(math.dist(p,r)<.003 for r in reference_cross):unexpectedcross+=1
    assert unweighted==0 and maxerror<.002 and unexpectedcross==0,(part,unweighted,maxerror,cross,unexpectedcross)
    report={'static':sp,'skeletal':kp,'static_skeletal_vertex_max_error_cm':error,'static_skeletal_triangles_equal':True,'bone_hierarchy_and_bind_pose_match':True,'max_bind_translation_error_cm':binderror,'weight_max_sum_error':maxerror,'unweighted_vertices':unweighted,'cross_side_influences':cross,'max_influences':maxinfluences,'materials':[str(m.material_slot_name) for m in sk.materials],'lods':[],'tangents':[]}
    assert [m.material_interface for m in sk.materials]==[m.material_interface for m in sm.static_materials]
    report['preexisting_reference_cross_side_vertices']=len(reference_cross)
    report['unexpected_cross_side_vertices']=unexpectedcross
    for lod in range(4):
        sd,sv=read(sm,lod,True);kd,kv=read(sk,lod,True)
        report['lods'].append({'lod':lod,'static_triangles':sd.get_triangle_count(),'skeletal_triangles':kd.get_triangle_count()})
        if lod==0:
            for name,dm in [('static',sd),('skeletal',kd)]:
                _,tx,ty,valid,gaps=unreal.GeometryScript_Normals.get_mesh_per_vertex_tangents(dm,False)
                bad=sum(v.length()<.001 for vl in [tx,ty] for v in unreal.GeometryScript_List.convert_vector_list_to_array(vl))
                assert valid and bad==0,(part,name,bad)
                report['tangents'].append({'type':name,'invalid':bad})
    report['convex_collision_count']=st.get_convex_collision_count(sm);report['physics_asset']=str(sk.get_editor_property('physics_asset'))
    assert sk.get_editor_property('physics_asset') is None
    for path in [sp,kp]:assert unreal.EditorAssetLibrary.save_asset(path,only_if_is_dirty=False)
    reports[part]=report;(P/(part+'_03_verification.json')).write_text(json.dumps(report,indent=2))
baseline=json.loads((W/'baseline.json').read_text());changed=[path for path,h in baseline['hashes'].items() if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=h]
assert not changed,changed
result={'parts':reports,'protected_assets_unchanged':len(baseline['hashes']),'dirty_content':[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()],'dirty_maps':[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]}
(W/'verification_result.json').write_text(json.dumps(result,indent=2));(W/'verification_progress.txt').write_text('COMPLETE')
print(json.dumps({part:{'lods':r['lods'],'weight_max_sum_error':r['weight_max_sum_error']} for part,r in reports.items()}))
