# Polearm 4 / 5 source

- `SM_Polearm_4`: dark steel twin crescents, straight diamond-section spear,
  cast brass dragon-and-foliage mounting. The crescent horns open away from the shaft.
- `SM_Polearm_5`: reference-traced antique-gold glaive with a raised central shell,
  softly chased cells, unequal swept crown spines, a continuous bronze haft and
  spear-shaped foot. The head's ribs and sunk cells belong to one continuous
  sculpted surface, with no separate bright wire overlay or through holes.

Both meshes use centimetres, original Polearm 1/2 grip positions and a scale of 1.
Polearm 5's reference socket at image pixel (232,196) and tip at (392,6) define
its axis. The tip is at local X=0, Z=124 cm and the foot ends at Z=-108 cm, giving
232 cm overall length, compared with Polearm 4's 230 cm. Grip sleeve dimensions
and intervals stay at the measured original values. The boss's 1.5 component
scale is not baked in.

Run in Blender 4.5:

```text
blender --background --python build_polearms45.py -- --weapon 4
blender --background --python build_polearms45.py -- --weapon 5
```

`sculpt_polearm_heads.py` constructs head 4; `rebuild_boss_polearm5.py` constructs
the current head, metal shaft and integrated foot for weapon 5.
`sculpt_boss_relief.py` defines the smooth shell, curved ribs, solid-bottom insets
and continuous vertex-painted patina. `blend_boss_socket.py` welds the unornamented
blade root into a tangent-matched round grip instead of overlapping capped parts.
Its narrow neck stays on the shaft axis; the correction fades out below Z=65 cm,
leaving the main upper blade unchanged. Matching stem rings and removed internal
caps also eliminate the spear foot's shaft seam without changing the grip radius.
The accepted main blade, lower haft and spear-foot outline are retained.
`sculpt_boss_foot.py` replaces the foot's separate line strips with shallow,
flowing relief in the surface itself. Its color masks follow those actual curves.
The old pierced design is superseded. `polearm5_reference_design.json` records
the axis, grip constraints and solid-blade policy. `setup_polearms45_materials.py`
builds the dedicated Unreal material family using the existing Polearm atlas;
`setup_boss_polearm5_materials.py` applies the current finish only to 5. The head
uses its own master and two instances; the approved haft materials stay intact.
The narrow bright socket strips, upper sleeve stripes and its top incised seam
are removed. Ground-face color and roughness fade into the round socket, so the
material boundaries do not create a new horizontal cut across the welded surface.
The spear foot uses the same antique-gold family as the head. Its round stem
fades into the haft finish, and coincident overlapping shaft faces are removed.
`T_Polearm5_ReliefGuide.png` is an AI-restored interpretation of the supplied
low-resolution reference, not recovered original pixels. It is retained as source
provenance, but is no longer projected onto the final material: its painted lines
did not align perfectly with the actual sculpture. Final patina and ridge polish
follow the geometry's vertex masks; subtle micro finish comes from the original
Polearm metal atlas. Geometry uses deliberate smooth curves, not displacement
of the photograph's lighting. The guide's provenance and full prompt
are recorded in `reference-restoration-prompt.txt`.
FBX imports preserve authored normals and tangents. Import materials/textures
is disabled; slot names map to `MI_Polearm4_*` or `MI_Polearm5_*`. Head 5's FBX
colors are exported in linear space and imported with Vertex Color = Replace;
R controls patina, G polished ridge roughness, and B blends the ground finish
into the common socket metal; alpha chooses the head/foot root finish.
Preserve these authored colors.

The Unreal assets have one LOD and one fitted convex collision hull, matching
the original Polearm 2 policy and body/render settings. Start socket and grip
transforms are retained; the end socket follows each new blade tip.
The two weapons retain the same measured grip positions and sleeve radius;
weapon 5 uses bronze sleeves to match the reference's continuous metal shaft.

These are substantially more detailed than the original 370/612-triangle
Polearms: source counts are about 57k/80k triangles, with seven/nine material
slots respectively. The current weapon 5 LOD0 imports at 79,199 triangles.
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
