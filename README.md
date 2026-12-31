# 3D Exploration Demo

A small, self-contained Godot 4.7.2 exploration prototype with an original textured white-and-blue robot and a bright stylized canyon meadow. The UV-mapped models and PNG textures are included in the repo, so there are no external art or audio assets to download.

The environment includes layered pine trees, grass clumps, white and purple flowers, orange sandstone formations, and wooden supply props. The beacon objective, third-person camera, movement, jumping, HUD, and reset controls are retained.

## Run

1. Open `project.godot` in **Godot 4.7.2**.
2. Allow Godot to import the project if it asks.
3. Press **F5** to run the main scene.

## Controls

- **WASD** or **arrow keys** — move relative to the camera
- **Space** — jump
- **Left click** — capture the mouse for camera look
- **Mouse movement** — orbit the camera while captured
- **Mouse wheel** — zoom
- **Esc** — release the mouse
- **R** — reset the player and objective

## Objective

Find and touch the **golden beacon** in the far corner of the small arena. The HUD shows your distance to it. When you reach it, the beacon turns green and the objective is complete.

## Assets

- `assets/models/explorer.glb` — UV-mapped, textured white-and-blue robot character
- `assets/models/pine.glb`, `grass.glb`, `flower.glb`, and `flower_purple.glb` — layered vegetation
- `assets/models/canyon.glb` — tiered orange sandstone formation with a grassy ledge
- `assets/models/pillar.glb`, `rock.glb`, and `crate.glb` — textured level props
- `assets/textures/` — ground, stone, wood, sandstone, foliage, bark, robot-armor, and emblem textures
- `tools/generate_textures.py` and `tools/generate_models.py` — regenerate the original assets using only Python's standard library

See `assets/README.md` for asset details. Primitive fallbacks remain in the scripts if an asset cannot be imported.

## Project layout

- `scenes/main.tscn` — main scene entry point
- `scripts/main.gd` — world, canyon and meadow, model props, HUD, objective state, and reset logic
- `scripts/player.gd` — robot model, movement, gravity, and jumping
- `scripts/camera_rig.gd` — third-person follow, orbit, and zoom camera
- `scripts/objective.gd` — beacon visuals, detection, and completion state

The next natural additions are more levels, collectibles, animation, and a save/checkpoint system.
