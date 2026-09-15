"""Add local knee clearance without removing skin or changing skin weights.

Run through run_editor_task.schedule. Geometry hashes prevent double inflation.
"""
import hashlib
import json
import math
from pathlib import Path
import unreal

root = Path(unreal.Paths.project_dir())
report_path = root / 'Saved/MetaHumanRepair/pants_clearance.json'
report_path.parent.mkdir(parents=True, exist_ok=True)
mesh = unreal.load_asset('/Game/MetaHumans/Clothing/MedievalPeasant/Nasim/Meshes/SK_Nasim_Peasant_Legs')
dynamic = unreal.DynamicMesh()
_, outcome = unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(
    mesh, dynamic, unreal.GeometryScriptCopyMeshFromAssetOptions(request_tangents=True),
    unreal.GeometryScriptMeshReadLOD(lod_index=0))
assert outcome == unreal.GeometryScriptOutcomePins.SUCCESS
_, positions, gaps = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dynamic, False)
assert not gaps
points = list(unreal.GeometryScript_List.convert_vector_list_to_array(positions))

def geometry_hash(values):
    return hashlib.sha256(json.dumps([[round(p.x, 4), round(p.y, 4), round(p.z, 4)] for p in values]).encode()).hexdigest()

tag = 'SoulLikeGame.KneeClearanceGeometry'
before_hash = geometry_hash(points)
already_applied = unreal.EditorAssetLibrary.get_metadata_tag(mesh, tag) == before_hash
if not already_applied:
    weights = unreal.SkinWeightModifier()
    assert weights.set_skeletal_mesh(mesh)
    before_weights = [dict(weights.get_vertex_weights(i)) for i in range(weights.get_num_vertices())]
    _, normal_list, valid, gaps = unreal.GeometryScript_Normals.get_mesh_per_vertex_normals(dynamic)
    assert valid and not gaps
    normals = list(unreal.GeometryScript_List.convert_vector_list_to_array(normal_list))
    adjusted = 0
    for index, point in enumerate(points):
        # Nasim's knee joint is z=47.876 cm in the bind pose. Smoothly fade
        # into the existing cloth above/below the knee; leave cuffs/waist alone.
        distance = abs(point.z - 47.876) / 18.0
        if distance < 1.0:
            amount = 1.2 * (0.5 + 0.5 * math.cos(math.pi * distance))
            points[index] = point + normals[index] * amount
            adjusted += 1
    unreal.GeometryScript_MeshEdits.set_all_mesh_vertex_positions(
        dynamic, unreal.GeometryScript_List.convert_array_to_vector_list(points))
    _, outcome = unreal.GeometryScript_AssetUtils.copy_mesh_to_skeletal_mesh(
        dynamic, mesh, unreal.GeometryScriptCopyMeshToAssetOptions(
            use_original_vertex_order=True, enable_recompute_normals=True,
            enable_recompute_tangents=True), unreal.GeometryScriptMeshWriteLOD(lod_index=0))
    assert outcome == unreal.GeometryScriptOutcomePins.SUCCESS
    after = unreal.SkinWeightModifier()
    assert after.set_skeletal_mesh(mesh)
    assert after.get_num_vertices() == len(before_weights)
    for index, original in enumerate(before_weights):
        current = dict(after.get_vertex_weights(index))
        assert original.keys() == current.keys(), index
        assert all(abs(original[b] - current[b]) < 0.0001 for b in original), index
    editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    assert editor.regenerate_lod(mesh, new_lod_count=4, regenerate_even_if_imported=False)
    # The asset conversion quantizes positions to float32. Hash the stored
    # geometry, not the pre-conversion Python values, for repeatable detection.
    stored = unreal.DynamicMesh()
    _, outcome = unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(
        mesh, stored, unreal.GeometryScriptCopyMeshFromAssetOptions(request_tangents=True),
        unreal.GeometryScriptMeshReadLOD(lod_index=0))
    assert outcome == unreal.GeometryScriptOutcomePins.SUCCESS
    _, stored_positions, gaps = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(stored, False)
    assert not gaps
    after_hash = geometry_hash(unreal.GeometryScript_List.convert_vector_list_to_array(stored_positions))
    unreal.EditorAssetLibrary.set_metadata_tag(mesh, tag, after_hash)
    assert unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    report_path.write_text(json.dumps({'vertices_adjusted': adjusted,
        'maximum_offset_cm': 1.2, 'knee_z_cm': 47.876, 'falloff_radius_cm': 18.0,
        'before_geometry': before_hash, 'after_geometry': after_hash,
        'skin_weights_preserved': True}, indent=2))
    print('Knee clearance repaired:', adjusted, 'vertices; skin weights preserved.')
else:
    print('Knee clearance already applied; skipped.')
