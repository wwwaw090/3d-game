# 3D Exploration Demo

A small, self-contained Godot 4.7.2 exploration prototype. It uses only primitive Godot meshes, so there are no external art or audio assets to download.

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

## Project layout

- `scenes/main.tscn` — main scene entry point
- `scripts/main.gd` — world, HUD, objective state, and reset logic
- `scripts/player.gd` — character mesh, movement, gravity, and jumping
- `scripts/camera_rig.gd` — third-person follow, orbit, and zoom camera
- `scripts/objective.gd` — beacon visuals, detection, and completion state

The next natural additions are a proper character model, more levels, collectibles, and a save/checkpoint system.
