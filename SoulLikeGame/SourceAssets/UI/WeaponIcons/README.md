# Equipment UI icons

15 icons rendered from the equipment Blueprints' actual `MeshAsset` references:
6 player swords, 4 player polearms, 1 boss polearm, and 4 player shields.
`BP_Fist` is excluded. Existing equipment assets and their icon references are unchanged.

- Destination: `/Game/_Assets/UI/T_<equipment-name>_Icon`
- Source: matching 512 x 512 RGBA PNG files in this directory
- UI compression: `TC_EDITOR_ICON`, sRGB, no mipmaps, never stream, clamp addressing
- Swords: diagonal, blade tip through approximately half the grip
- Polearms: diagonal close-up of head, socket, and short shaft section
- Shields: upright, complete front silhouette
- `preview.html`: self-contained gallery with dark, light, and checker backgrounds
- `manifest.json`: Blueprint/mesh/output mapping and framing
- `png_validation.json` and `unreal_validation.json`: resolution, alpha, asset settings, UMG brush checks

## Reproduction

Load `render_icons.py` as a Python module inside Unreal Editor, retain that module
in `sys.modules`, allow shader compilation to finish, and call `render_all()`.
The renderer uses temporary actors and transient render resources, then removes
its actors and restores selection. It reads `equipment_sources.json` and preserves
the captured source material overrides. Recheck the mapping if equipment changes.

`import_icons.py` imports new assets and deliberately rejects an existing icon name.
For batch import use UnrealEditor-Cmd with `-run=pythonscript`, the script path,
`-unattended -nullrhi`, and `-ExecCmds="Interchange.FeatureFlags.Import.Enable 0"`.
The legacy TextureFactory avoids the Interchange nested-task assertion encountered
when invoking synchronous imports from a Rider game-thread task in UE 5.8.

The final PNGs are direct Unreal renders with a GPU-generated opacity mask.
No generated replacement designs or image painting are used.
