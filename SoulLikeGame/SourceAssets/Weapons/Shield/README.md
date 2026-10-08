# SM_Shield_3 — heraldic heater shield

Photo-inspired black textile face, gilded borders, silver rivets and a raised double-headed eagle with crown and quartered escutcheon. The grip and forearm strap preserve the original Shield 1 geometry, UVs and local coordinates. Unreal units are centimetres; face is +Y and top is +Z. No BP/socket/animation edits are required to substitute the mesh in existing shield equipment.

## Editable sources

- `SM_Shield_3.blend` and `SM_Shield_3.fbx`: final model and permanent Unreal import source.
- `build_shield3.py`: Blender construction script, including curved backing, rims, rivets, sculpted relief and rear hardware.
- `Shield_ReferenceGeometry.json` / `Shield_ReferenceComponents.json`: measured original Shield 1/2 geometry needed to reproduce the rear grip. Source Unreal assets are unchanged.
- `Shield3_Eagle_HeightSource.png`: original dedicated grayscale relief artwork made with the built-in imagegen tool; it is not a render of the final shield.
- `bake_shield3_relief.py`: bake 2048-pixel technical masks and residual DirectX normal map from the height source; saves the macro displacement field used by Blender. Requires NumPy and Pillow.
- `setup_shield3_materials.py`: creates only Shield 3 materials and textures in Unreal. Uses original shield PBR textures for fittings and original M_Shield for rear hardware/backing.

Rebuild order: run `bake_shield3_relief.py` with project Python, then `build_shield3.py` with Blender. Use the skill's safe Unreal FBX import workflow; the production import script and test records are in `Saved/AssetEditSessions/20261008_HeraldicShield3/` on the author's machine.

Three material slots: HeraldicFace, GildedFittings, ReferenceBacking. The hero relief increases geometry cost relative to original shields: 38,279 triangles, versus 948 / 1,096 triangles for Shield 1 / 2. One LOD and one fitted convex collision hull follow the reference policy. The rear grip is unchanged; collision shape and automatic mass necessarily follow the new silhouette.

## Artwork generation

Built-in imagegen was used for the relief source, with the user's supplied shield photograph as a style reference for the central ornament. The source was then baked into displacement and normal/mask data; the photograph itself is not used as the mesh texture. Actual final screenshots are captured directly from Unreal.

Prompt:

> Use case: game texture. Create a production grayscale HEIGHT MAP for a sculpted medieval heraldic double-headed eagle brass applique. Square 2048x2048 image. Pure black uniform background exactly black, artwork centered with 8% black margin all around, fully front-on orthographic, perfectly upright and bilaterally balanced. The supplied shield photograph is stylistic reference ONLY for the central two-headed eagle, not for the shield, border, rivets, scene or illumination. Elegant natural bird anatomy, two slender curved feathered necks with left/right facing hooked-beak eagle heads, small crown centered above heads, symmetrically outspread upward arching layered wings, many individually carved flowing feathers and clear grouped flight feathers, small shield-shaped quartered escutcheon over breast, small symmetrical scrolling tail feathers and talons below. Cohesive refined late-medieval cast-metal relief, no crude icons, no thick wire outlines, no random bumps, no text. IMPORTANT this is geometry depth data, NOT a lit image of metal. Heights: black=empty/background, dim grey=lowest connected relief, medium grey=feather surfaces, bright grey=central raised feather ridges, whitish=highest rounded chest and crown. Every feather has smooth rounded sculpted height gradients with fine incised central barbs and clean crisp outline separation. No directional highlights, no cast shadows, no ambient background, no gold/color, no perspective, no checkerboard, no border, no actual shield body. Detailed enough for believable physically embossed metal when mapped onto a shield; graceful coherent continuous eagle silhouette, not disconnected fragments.

Generation returned a 1254 x 1254 source. Technical maps are resampled during baking to 2048 x 2048 for normal mipmapped Unreal texture use.
