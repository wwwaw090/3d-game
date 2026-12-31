# Original game assets

These assets were created for the exploration demo; no third-party models or textures are required.

## Models

- `models/explorer.glb` — UV-mapped white-and-blue robot character, origin at the feet
- `models/pine.glb` — layered low-poly pine with separate needle and bark textures
- `models/grass.glb` — clump of low-poly meadow blades
- `models/flower.glb` — pale lavender-white meadow flower
- `models/flower_purple.glb` — purple meadow flower
- `models/canyon.glb` — tiered orange sandstone formation with a grassy ledge
- `models/pillar.glb` — textured ruined stone pillar, normalized to one unit high
- `models/rock.glb` — textured low-poly rock, normalized to one unit high
- `models/crate.glb` — textured supply crate, normalized to one unit high

The GLB files contain UV coordinates, embedded PNG textures, and glTF materials, so they are self-contained. Models with multiple surface types embed more than one PNG texture. To regenerate the textures and models:

```sh
python3 tools/generate_textures.py
python3 tools/generate_models.py
```

Both generators use only Python's standard library.

## Textures

Runtime PNG textures:

- `textures/ground.png` — bright tileable grass and soil
- `textures/stone.png` — detailed tileable stone blocks
- `textures/wood.png` — detailed tileable wood grain
- `textures/sandstone.png` — warm orange sandstone strata
- `textures/foliage.png` — green needle and meadow-blade surface
- `textures/bark.png` — brown pine bark grain
- `textures/robot_armor.png` — white armor panels and subtle wear
- `textures/explorer_surface.png` — retained fabric-surface source texture
- `textures/explorer_emblem.png` — transparent backpack emblem

Editable SVG source variants are also included for the ground, stone, wood, and emblem. Godot imports the PNG files as textures when the project is opened in the editor.
