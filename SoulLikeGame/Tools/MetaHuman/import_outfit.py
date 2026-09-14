"""Run in the Unreal Editor Python console after fit_outfit.py."""
import unreal
from pathlib import Path

ROOT = Path(unreal.Paths.project_dir())
SOURCE = ROOT / 'SourceAssets/Characters/MedievalPeasant'
DEST = '/Game/MetaHumans/Clothing/MedievalPeasant'
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
mesh_paths = []
reimported = set()
for role in ['Torso', 'Legs', 'Feet']:
    name = 'SK_Nasim_Peasant_' + role
    task = unreal.AssetImportTask()
    task.filename = str(SOURCE / 'Nasim' / (name + '.fbx'))
    task.destination_path = DEST + '/Nasim/Meshes'
    task.destination_name = name
    task.automated = True
    task.replace_existing = True
    task.replace_existing_settings = True
    task.save = True
    task.factory = unreal.FbxFactory()
    options = unreal.FbxImportUI()
    options.automated_import_should_detect_type = False
    options.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH
    options.import_as_skeletal = True
    options.import_mesh = True
    options.import_materials = False
    options.import_textures = False
    options.import_animations = False
    options.create_physics_asset = False
    options.skeletal_mesh_import_data.import_mesh_lods = False
    options.skeletal_mesh_import_data.import_uniform_scale = 1.0
    options.skeletal_mesh_import_data.convert_scene_unit = True
    options.skeletal_mesh_import_data.convert_scene = True
    options.skeletal_mesh_import_data.force_front_x_axis = False
    options.skeletal_mesh_import_data.set_editor_property('update_skeleton_reference_pose', True)
    options.skeletal_mesh_import_data.set_editor_property('use_t0_as_ref_pose', False)
    options.skeletal_mesh_import_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    task.options = options
    target = task.destination_path + '/' + name
    existing = unreal.load_asset(target) if unreal.EditorAssetLibrary.does_asset_exist(target) else None
    if not existing or existing.get_bounds().sphere_radius < 5:
        if existing and isinstance(existing.get_editor_property('asset_import_data'), unreal.FbxSkeletalMeshImportData):
            old_data = existing.get_editor_property('asset_import_data')
            old_data.import_uniform_scale = 1.0
            old_data.convert_scene_unit = True
            old_data.set_editor_property('update_skeleton_reference_pose', True)
        asset_tools.import_asset_tasks([task])
        reimported.add(target)
    mesh = unreal.load_asset(target)
    assert isinstance(mesh, unreal.SkeletalMesh), (target, list(task.imported_object_paths))
    mesh_paths.append(target)
    print('IMPORTED MESH', target, mesh.get_bounds())

maps = {
    'Pants': 'LP_DefaultMaterial',
    'Tunic': 'Tunic_LP_DefaultMaterial',
    'Shoulders': 'Shoulders_LP_DefaultMaterial',
    'Boots': 'Boots_LP_DefaultMaterial',
}
materials = {}
for part, prefix in maps.items():
    mat_path = DEST + '/Materials/M_Peasant_' + part
    mat = unreal.load_asset(mat_path) if unreal.EditorAssetLibrary.does_asset_exist(mat_path) else None
    if not mat:
        mat = asset_tools.create_asset('M_Peasant_' + part, DEST + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
        for index, (channel, output) in enumerate([
            ('BaseColor', unreal.MaterialProperty.MP_BASE_COLOR),
            ('Normal', unreal.MaterialProperty.MP_NORMAL),
            ('Roughness', unreal.MaterialProperty.MP_ROUGHNESS),
            ('Metallic', unreal.MaterialProperty.MP_METALLIC),
        ]):
            source_file = SOURCE / 'textures' / (prefix + '_' + channel + '.png')
            if not source_file.exists():
                continue
            tex_name = 'T_Peasant_' + part + '_' + channel
            tex_path = DEST + '/Textures/' + tex_name
            task = unreal.AssetImportTask()
            task.filename = str(source_file)
            task.destination_path = DEST + '/Textures'
            task.destination_name = tex_name
            task.automated = True
            task.factory = unreal.TextureFactory()
            task.save = True
            task.replace_existing = False
            if not unreal.EditorAssetLibrary.does_asset_exist(tex_path):
                asset_tools.import_asset_tasks([task])
            tex = unreal.load_asset(tex_path)
            assert tex, tex_path
            tex.set_editor_property('max_texture_size', 2048)
            tex.set_editor_property('srgb', channel == 'BaseColor')
            if channel == 'Normal':
                tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
            elif channel in ['Roughness', 'Metallic']:
                tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS)
            tex.modify()
            unreal.EditorAssetLibrary.save_loaded_asset(tex)
            node = unreal.MaterialEditingLibrary.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -400, index * 250)
            node.texture = tex
            if channel == 'Normal':
                node.sampler_type = unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL
            elif channel in ['Roughness', 'Metallic']:
                node.sampler_type = unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
            unreal.MaterialEditingLibrary.connect_material_property(node, 'RGB' if channel in ['BaseColor', 'Normal'] else 'R', output)
        unreal.MaterialEditingLibrary.recompile_material(mat)
        unreal.EditorAssetLibrary.save_loaded_asset(mat)
    materials[part] = mat

subsystem = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
for path in mesh_paths:
    mesh = unreal.load_asset(path)
    slots = list(mesh.get_editor_property('materials'))
    for slot in slots:
        name = str(slot.material_slot_name)
        assert name in materials, name
        slot.material_interface = materials[name]
    mesh.set_editor_property('materials', slots)
    if subsystem.get_lod_count(mesh) < 4 or path in reimported:
        assert subsystem.regenerate_lod(mesh, new_lod_count=4, regenerate_even_if_imported=True)
    unreal.EditorAssetLibrary.set_metadata_tag(mesh, 'SoulLikeGame.ClothingRole', mesh.get_name().split('_')[-1])
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    print('READY', path, 'LODs', subsystem.get_lod_count(mesh), 'VERTICES', [subsystem.get_num_verts(mesh, i) for i in range(4)])
unreal.EditorAssetLibrary.save_directory(DEST, only_if_is_dirty=True, recursive=True)
