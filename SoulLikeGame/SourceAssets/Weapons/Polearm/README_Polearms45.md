# Polearm 4 / 5 source

- `SM_Polearm_4`: dark steel twin crescents, straight diamond-section spear,
  cast brass dragon-and-foliage mounting. The crescent horns open away from the shaft.
- `SM_Polearm_5`: swept pierced brass glaive, restrained flowing tracery and
  continuous opening rims. Dedicated brass finish derives from the boss armor tint.

Both meshes use centimetres, original Polearm 1/2 grip positions and a scale of 1.
Polearm 5's head was enlarged by 15% in length and 18% in width; its tail behind
the lower hand was shortened by 8 cm. Its final overall length is about 232 cm,
compared with Polearm 4's 230 cm. The boss's 1.5 component scale is not baked in.

Run in Blender 4.5:

```text
blender --background --python build_polearms45.py -- --weapon 4
blender --background --python build_polearms45.py -- --weapon 5
```

`sculpt_polearm_heads.py` constructs the heads; `polearm5_filigree.py` defines
the ordered boss-blade ornament. `setup_polearms45_materials.py` builds only the
dedicated Unreal material family using the existing Polearm texture atlas.
FBX imports preserve authored normals and tangents. Import materials/textures
is disabled; slot names map to `MI_Polearm4_*` or `MI_Polearm5_*`.

The Unreal assets have one LOD and one fitted convex collision hull, matching
the original Polearm 2 policy and body/render settings. Start socket and grip
transforms are retained; the end socket follows each new blade tip.
The grip leather geometry is shared identically between the two new weapons.

These are substantially more detailed than the original 370/612-triangle
Polearms: source counts are about 57k/39k triangles with seven material slots.
The cast ornament is geometry rather than a baked normal-map substitute.
No claim of equal rendering cost is made; no additional LODs are generated.
Only meshes/materials and editable sources are authored, without equipment BP
or combat logic changes.

Validation in Unreal included player front/back equipment poses, light/heavy
attack poses, boss equipment at its runtime scale, sampled boss heavy/whirlwind
cut directions, and physics drops. The primary cutting strokes lead with the
cutting edge. Some existing player collision-notify windows extend into the
reverse recovery motion; these animation windows were not changed. Damage and
parry gameplay were not tested as part of this mesh-only change.
