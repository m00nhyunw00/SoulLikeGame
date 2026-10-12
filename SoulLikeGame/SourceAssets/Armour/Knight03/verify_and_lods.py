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
    if globals().get('regenerate_lods',True):
        assert st.set_lods(sm,unreal.StaticMeshReductionOptions(auto_compute_lod_screen_size=False,reduction_settings=[unreal.StaticMeshReductionSettings(percent_triangles=p,screen_size=s) for p,s in [(1.,1.),(.4,.35),(.14,.16),(.055,.06)]]))==4
        assert ss.regenerate_lod(sk,4,True,False)
    assert st.get_lod_count(sm)==4 and ss.get_lod_count(sk)==4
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
    reference_cross=[];reference_cross_sources=[];inherited_fitted_cross=[]
    body_centerline=[]
    clipped_centerline=[]
    if part in ['knight','pants'] and (P/'white_waist_coverage.json').exists():
        body_data=json.loads((P/'ReferenceBasis/body_lod1_rest.json').read_text())
        clipped_centerline=json.loads((P/'white_waist_coverage.json').read_text()).get('centerline_skin_provenance',{}).get(part,[])
        target_names={b['name'] for b in ref['bones']}
        for item in clipped_centerline:
            expected={};coeffs=item['body_source_coefficients']
            assert abs(sum(coeffs.values())-1)<1e-6
            for source_index,coef in coeffs.items():
                source_index=int(source_index);bp=body_data['positions'][source_index]
                assert abs(bp[0])<10 and 70<bp[2]<112 and coef>=0
                for bi,w in body_data['weights'][source_index]:
                    b=body_data['bones'][bi]
                    while b['name'] not in target_names and b['parent']>=0:b=body_data['bones'][b['parent']]
                    expected[b['name']]=expected.get(b['name'],0)+coef*w
            expected={n:w for n,w in expected.items() if w>1e-5}
            actual={n:w for n,w in item['weights'].items() if w>1e-5}
            assert expected.keys()==actual.keys() and max(abs(expected[n]-actual[n]) for n in expected)<1e-5
    if part=='pants' and (P/'white_knee_runtime_fit.json').exists():
        body_data=json.loads((P/'ReferenceBasis/body_lod1_rest.json').read_text())
        body_centerline=json.loads((P/'white_knee_runtime_fit.json').read_text()).get('centerline_skin_provenance',[])
        for item in body_centerline:
            # Independently prove that the complete skin vector came from the
            # measured player, then match only this local padded vertex below.
            expected={body_data['bones'][bi]['name']:w for bi,w in body_data['weights'][item['body_lod1_vertex']] if w>1e-5}
            actual={n:w for n,w in item['weights'].items() if w>1e-5}
            assert expected.keys()==actual.keys() and max(abs(expected[n]-actual[n]) for n in expected)<1e-5
            assert abs(body_data['positions'][item['body_lod1_vertex']][0])<8
            # Revision33 adds 0.06 cm to the hip clearance; the two original
            # front waist correctives now reach Z=106.058 in the pants bind.
            assert abs(item['position'][0])<10 and 80<item['position'][2]<106.2
    for ri,(pt,ws) in enumerate(zip(ref['positions'],ref['weights'])):
        names=[ref['bones'][bi]['name'] for bi,wt in ws if wt>1e-5]
        if (pt[0]>5 and any(n.endswith('_r') for n in names)) or (pt[0]<-5 and any(n.endswith('_l') for n in names)):
            reference_cross.append(pt)
            reference_cross_sources.append((ri,pt,{ref['bones'][bi]['name']:wt for bi,wt in ws if wt>1e-5}))
    for vi,p in enumerate(kv):
        _,ws,valid=unreal.GeometryScript_BoneWeights.get_vertex_bone_weights(kd,vi);assert valid
        ws=[w for w in ws if w.weight>1e-5];unweighted+=not bool(ws);maxinfluences=max(maxinfluences,len(ws));maxerror=max(maxerror,abs(sum(w.weight for w in ws)-1))
        names=[str(bones[w.bone_index].name) for w in ws]
        opposite=(p[0]>5 and any(n.endswith('_r') for n in names)) or (p[0]<-5 and any(n.endswith('_l') for n in names))
        if opposite:
            cross+=1
            if not any(math.dist(p,r)<.003 for r in reference_cross):
                # The central padded enclosure was offset from the original
                # donor. Preserve its legitimate small cross-spine corrective
                # blends only with exact complete-weight provenance nearby.
                # This exception cannot accept opposite arm/leg contamination.
                current={str(bones[w.bone_index].name):w.weight for w in ws}
                central=abs(p[0])<8 and ((part=='knight' and 145<p[2]<152) or (part in ['knight','pants'] and 94<p[2]<105))
                matches=[]
                if central:
                    for ri,pt,rw in reference_cross_sources:
                        distance=math.dist(p,pt)
                        if distance<=3.0 and set(current)==set(rw):
                            difference=max(abs(current[n]-rw[n]) for n in current)
                            if difference<.0001:matches.append((distance,ri,difference))
                if matches:
                    distance,ri,difference=min(matches)
                    inherited_fitted_cross.append({'vertex':vi,'reference_vertex':ri,'fitting_offset_cm':distance,'maximum_weight_difference':difference})
                else:
                    player_matches=[r for r in body_centerline if math.dist(p,r['position'])<.10 and set(current)=={n for n,w in r['weights'].items() if w>1e-5} and max(abs(current[n]-r['weights'][n]) for n in current)<.0001]
                    if player_matches:inherited_fitted_cross.append({'vertex':vi,'body_lod1_vertex':player_matches[0]['body_lod1_vertex'],'provenance':'exact measured player centerline skin vector; padded sleeve surface'})
                    else:
                        clipped_matches=[r for r in clipped_centerline if math.dist(p,r['position'])<.10 and set(current)=={n for n,w in r['weights'].items() if w>1e-5} and max(abs(current[n]-r['weights'][n]) for n in current)<.0001]
                        if clipped_matches:inherited_fitted_cross.append({'vertex':vi,'body_source_coefficients':clipped_matches[0]['body_source_coefficients'],'provenance':'independently reconstructed Body LOD1 skin at clipped waist/crotch lining vertex'})
                        else:unexpectedcross+=1
    assert unweighted==0 and maxerror<.002 and unexpectedcross==0,(part,unweighted,maxerror,cross,unexpectedcross)
    report={'static':sp,'skeletal':kp,'static_skeletal_vertex_max_error_cm':error,'static_skeletal_triangles_equal':True,'bone_hierarchy_and_bind_pose_match':True,'max_bind_translation_error_cm':binderror,'weight_max_sum_error':maxerror,'unweighted_vertices':unweighted,'cross_side_influences':cross,'max_influences':maxinfluences,'materials':[str(m.material_slot_name) for m in sk.materials],'lods':[],'tangents':[]}
    report['uv_channels']={'static':unreal.GeometryScript_MeshQueries.get_num_uv_sets(sd),'skeletal':unreal.GeometryScript_MeshQueries.get_num_uv_sets(kd)}
    assert min(report['uv_channels'].values())>=2,'Ornament atlas requires UV1 on both asset types'
    report['high_precision_tangent_basis']={'static':st.get_lod_build_settings(sm,0).use_high_precision_tangent_basis,'skeletal':ss.get_lod_build_settings(sk,0).use_high_precision_tangent_basis}
    assert all(report['high_precision_tangent_basis'].values())
    assert [m.material_interface for m in sk.materials]==[m.material_interface for m in sm.static_materials]
    report['preexisting_reference_cross_side_vertices']=len(reference_cross)
    report['unexpected_cross_side_vertices']=unexpectedcross
    report['inherited_centerline_correctives_on_fitted_lining']=inherited_fitted_cross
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
baseline=json.loads((W/globals().get('baseline_file','baseline.json')).read_text());changed=[path for path,h in baseline['hashes'].items() if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=h]
assert not changed,changed
result={'parts':reports,'protected_assets_unchanged':len(baseline['hashes']),'dirty_content':[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()],'dirty_maps':[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]}
(W/'verification_result.json').write_text(json.dumps(result,indent=2));(W/'verification_progress.txt').write_text('COMPLETE')
print(json.dumps({part:{'lods':r['lods'],'weight_max_sum_error':r['weight_max_sum_error']} for part,r in reports.items()}))
