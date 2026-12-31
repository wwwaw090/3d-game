# Original game assets

These assets were created for the exploration demo; no third-party models or textures are required.

## Models

- `models/explorer.glb` — UV-mapped low-poly explorer character, origin at the feet
- `models/pillar.glb` — textured ruined stone pillar, normalized to one unit high
- `models/rock.glb` — textured low-poly rock, normalized to one unit high
- `models/crate.glb` — textured supply crate, normalized to one unit high

The GLB files contain UV coordinates, embedded PNG textures, and glTF materials, so they are self-contained. To regenerate the textures and models:

```sh
python3 tools/generate_textures.py
python3 tools/generate_models.py
```

Both generators use only Python's standard library.

## Textures

Runtime PNG textures:

- `textures/ground.png` — detailed tileable grass and soil
- `textures/stone.png` — detailed tileable stone blocks
- `textures/wood.png` — detailed tileable wood grain
- `textures/explorer_surface.png` — subtle fabric, stitching, and wear for the character
- `textures/explorer_emblem.png` — transparent character backpack emblem

Editable SVG source variants are also included for the ground, stone, wood, and emblem. Godot imports the PNG files as textures when the project is opened in the editor.
