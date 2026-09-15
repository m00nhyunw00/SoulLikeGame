"""Configure compatible automatic LODs for the player and the assembled source BP.

Run via run_editor_task.schedule after repair_skin_assemble.py completes.
Private LOD assets keep the project's other MetaHumans unchanged.
"""
import json
from pathlib import Path
import unreal

ROOT = Path(unreal.Paths.project_dir())
(ROOT / 'Saved/MetaHumanRepair').mkdir(parents=True, exist_ok=True)
DEST = '/Game/_Game/Characters/Nasim/LOD'
thresholds = [1.0, 0.04, 0.018, 0.008]

def custom_lods(source_path, name):
    destination = DEST + '/' + name
    asset = unreal.load_asset(destination) if unreal.EditorAssetLibrary.does_asset_exist(destination) else unreal.EditorAssetLibrary.duplicate_asset(source_path, destination)
    assert asset
    groups = list(asset.get_editor_property('lod_groups'))
    assert len(groups) == 4, (name, len(groups))
    for i, group in enumerate(groups):
        screen = group.get_editor_property('screen_size')
        screen.set_editor_property('default', thresholds[i])
        group.set_editor_property('screen_size', screen)
        group.set_editor_property('lod_hysteresis', 0.01 if i else 0.0)
    asset.set_editor_property('lod_groups', groups)
    unreal.EditorAssetLibrary.save_loaded_asset(asset)
    return asset

body_lods = custom_lods('/Game/MetaHumans/Common/Body/IdentityTemplate/Body_LODSettings_High', 'LOD_Nasim_Body')
face_lods = custom_lods('/Game/MetaHumans/Common/Face/Face_LODSettings_High', 'LOD_Nasim_Face')
cloth_lods = custom_lods('/Game/MetaHumans/Common/Body/IdentityTemplate/Body_LODSettings_High', 'LOD_Nasim_Clothing')

# The clothing uses the same bone filters as the body. Regeneration transfers
# weights from removed corrective joints to retained parents at each LOD.
mesh_editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
meshes = [('/Game/MetaHumans/Nasim_High/Body/SKM_Nasim_BodyMesh', body_lods),
          ('/Game/MetaHumans/Nasim_High/Face/SKM_Nasim_FaceMesh', face_lods)]
meshes += [('/Game/MetaHumans/Clothing/MedievalPeasant/Nasim/Meshes/SK_Nasim_Peasant_' + role, cloth_lods)
           for role in ['Torso', 'Legs', 'Feet']]
report = {'thresholds': thresholds, 'meshes': {}}
for path, settings in meshes:
    mesh = unreal.load_asset(path)
    mesh.set_editor_property('lod_settings', settings)
    assert mesh_editor.regenerate_lod(mesh, new_lod_count=4, regenerate_even_if_imported=False)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    report['meshes'][path] = {'settings': settings.get_path_name(),
                             'vertices': [mesh_editor.get_num_verts(mesh, i) for i in range(4)]}

sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for bp_path, body_name in [('/Game/_Game/Blueprints/BP_Player', 'CharacterMesh0'),
                           ('/Game/MetaHumans/Nasim_High/BP_Nasim_High', 'Body')]:
    bp = unreal.load_asset(bp_path)
    components = {}
    for handle in sub.k2_gather_subobject_data_for_blueprint(bp):
        obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle))
        if obj:
            components[obj.get_name().removesuffix('_GEN_VARIABLE')] = obj
    # Assembly replaces generated assets. External BPs can otherwise retain
    # orphaned /Engine/Transient meshes, old skin materials, or null grooms.
    for role, mesh_path in {
            body_name: '/Game/MetaHumans/Nasim_High/Body/SKM_Nasim_BodyMesh',
            'Face': '/Game/MetaHumans/Nasim_High/Face/SKM_Nasim_FaceMesh'}.items():
        mesh = unreal.load_asset(mesh_path)
        assert mesh, mesh_path
        components[role].set_editor_property('skeletal_mesh_asset', mesh)
    for role, asset_name in {'Hair': 'Hair_S_SweptUp', 'Eyebrows': 'Eyebrows_M_FlatThick',
                             'Eyelashes': 'Eyelashes_S_Sparse', 'Mustache': 'Mustache_S_Full',
                             'Beard': 'Beard_S_Full'}.items():
        component = components[role]
        groom = unreal.load_asset('/Game/MetaHumans/Nasim_High/Grooms/' + asset_name)
        binding = unreal.load_asset('/Game/MetaHumans/Nasim_High/Grooms/' + asset_name + '_Binding')
        assert groom and binding, role
        component.set_editor_property('groom_asset', groom)
        component.set_editor_property('binding_asset', binding)
    lod = next(o for o in components.values() if isinstance(o, unreal.LODSyncComponent))
    entries = list(lod.get_editor_property('components_to_sync'))
    for entry in entries:
        if str(entry.name) in ['Mesh', 'Body', 'CharacterMesh0']:
            entry.name = body_name
    entries = [e for e in entries if str(e.name) in components]
    lod.set_editor_property('components_to_sync', entries)
    lod.set_editor_property('num_lods', 4)
    lod.set_editor_property('forced_lod', -1)
    mappings = {}
    for name in [body_name, 'Face', 'Torso', 'Legs', 'Feet']:
        mappings[name] = unreal.LODMappingData(mapping=[0, 1, 2, 3])
    for name in ['Hair', 'Eyebrows', 'Eyelashes', 'Mustache', 'Beard']:
        if name in components:
            mappings[name] = unreal.LODMappingData(mapping=[1, 3, 5, 7])
    lod.set_editor_property('custom_lod_mapping', mappings)
    body = components[body_name]
    body.set_editor_property('visibility_based_anim_tick_option', unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    report[bp_path] = {'num_lods': 4, 'mappings': {str(k): list(v.mapping) for k, v in mappings.items()}}

(ROOT / 'Saved/MetaHumanRepair/lod_repair.json').write_text(json.dumps(report, indent=2))
print('Compatible automatic body, face, clothing and hair LODs configured.')
