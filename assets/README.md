# Original game assets

These assets were created for the exploration demo; no third-party models or textures are required.

## Models

- `models/explorer.glb` — low-poly explorer character, origin at the feet
- `models/pillar.glb` — ruined stone pillar, normalized to one unit high
- `models/rock.glb` — low-poly rock, normalized to one unit high
- `models/crate.glb` — supply crate, normalized to one unit high

The models use embedded glTF materials and require no external model files. They can be regenerated with:

```sh
python3 tools/generate_models.py
```

## Textures

- `textures/ground.svg` — tileable grass and soil
- `textures/stone.svg` — tileable stone blocks
- `textures/wood.svg` — tileable wood planks
- `textures/explorer_emblem.svg` — transparent character backpack emblem

Godot imports the SVG files as textures when the project is opened in the editor.
