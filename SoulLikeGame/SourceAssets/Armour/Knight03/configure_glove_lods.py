"""Conservative glove LODs preserve coverage and articulated finger boundaries."""
import unreal,json
from pathlib import Path
R=Path(unreal.Paths.project_dir()).resolve();W=R/'Saved/AssetEditSessions/20261012_Knight03'
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is None
path='/Game/_Assets/Armour/Meshes/LOD_knight_03_Gloves'
registry=W/'glove_lod_owned.json'
if unreal.EditorAssetLibrary.does_asset_exist(path):
    assert registry.exists() and json.loads(registry.read_text())==[path]
    settings=unreal.load_asset(path)
else:
    factory=unreal.DataAssetFactory();factory.set_editor_property('data_asset_class',unreal.SkeletalMeshLODSettings)
    settings=unreal.AssetToolsHelpers.get_asset_tools().create_asset('LOD_knight_03_Gloves','/Game/_Assets/Armour/Meshes',unreal.SkeletalMeshLODSettings,factory)
    assert settings
    registry.write_text(json.dumps([path]))
sk=unreal.load_asset('/Game/_Assets/Armour/Meshes/SKM_glove_03');assert sk
subsystem=unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
create_lods=subsystem.get_lod_count(sk)<4
groups=[]
for ratio,screen in [(1.,1.),(.5,.35),(.3,.16),(.22,.06)]:
    reduction=unreal.SkeletalMeshOptimizationSettings()
    for key,value in dict(num_of_triangles_percentage=ratio,base_lod=0,max_bones_per_vertex=8,lock_edges=True,enforce_bone_boundaries=True,merge_coincident_vert_bones=True,volume_importance=.8).items():reduction.set_editor_property(key,value)
    group=unreal.SkeletalMeshLODGroupSettings();screen_size=unreal.PerPlatformFloat();screen_size.set_editor_property('default',screen)
    for key,value in dict(reduction_settings=reduction,screen_size=screen_size,sections_to_prioritize=[] if create_lods else [1,2,3],weight_of_prioritization=10.).items():group.set_editor_property(key,value)
    groups.append(group)
settings.set_editor_property('lod_groups',groups)
assert unreal.EditorAssetLibrary.save_asset(path,only_if_is_dirty=False)
# The Python property invokes BlueprintSetter SetLODSettings, which copies
# reduction settings into source models. set_editor_property only writes the pointer.
sk.lod_settings=settings
assert subsystem.regenerate_lod(sk,4,True,False)
if create_lods:
    # UE 5.8 reduction checks prioritized sections against the destination model
    # before populating a newly added LOD. Create the model entries first; then
    # enable section priorities and regenerate the now-existing models.
    for group in groups:group.set_editor_property('sections_to_prioritize',[1,2,3])
    settings.set_editor_property('lod_groups',groups)
    assert unreal.EditorAssetLibrary.save_asset(path,only_if_is_dirty=False)
    sk.lod_settings=settings
    assert subsystem.regenerate_lod(sk,4,True,False)
assert unreal.EditorAssetLibrary.save_loaded_asset(sk,only_if_is_dirty=False)
print('Glove LOD coverage configuration saved.')
