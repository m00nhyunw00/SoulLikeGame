"""Persist the repaired character's generated dependencies after validation."""
import unreal
assert unreal.EditorAssetLibrary.save_directory('/Game/MetaHumans/Nasim_High', only_if_is_dirty=True, recursive=True)
assert unreal.EditorAssetLibrary.save_directory('/Game/_Game/Characters/Nasim/LOD', only_if_is_dirty=True, recursive=True)
assert unreal.EditorAssetLibrary.save_asset('/Game/_Game/Blueprints/BP_Player', only_if_is_dirty=True)
remaining = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
             if p.get_name().startswith('/Game/MetaHumans/Nasim_High/')]
print('Remaining character packages:', remaining)
