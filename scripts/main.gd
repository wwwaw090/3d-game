extends Node3D

const PlayerScript = preload("res://scripts/player.gd")
const CameraRigScript = preload("res://scripts/camera_rig.gd")
const ObjectiveScript = preload("res://scripts/objective.gd")

const SPAWN_POSITION = Vector3(0.0, 0.15, 12.0)
const OBJECTIVE_POSITION = Vector3(12.0, 0.0, -10.0)
const GROUND_TEXTURE = "res://assets/textures/ground.svg"
const STONE_TEXTURE = "res://assets/textures/stone.svg"
const WOOD_TEXTURE = "res://assets/textures/wood.svg"
const PILLAR_MODEL = "res://assets/models/pillar.glb"
const ROCK_MODEL = "res://assets/models/rock.glb"
const CRATE_MODEL = "res://assets/models/crate.glb"

var player
var camera_rig
var objective
var status_label: Label
var distance_label: Label
var objective_complete := false


func _ready() -> void:
	_setup_environment()
	_setup_ground()
	_setup_boundaries()
	_setup_landmarks()
	_setup_player_and_camera()
	_setup_objective()
	_setup_ui()


func _process(_delta: float) -> void:
	if player == null or objective == null or objective_complete:
		return

	var distance: float = player.global_position.distance_to(objective.global_position)
	if distance_label != null:
		distance_label.text = "Distance: %.1f m" % distance

	# The Area3D handles normal detection; this is a small distance fallback.
	if distance < 2.0:
		objective.complete()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_R or event.physical_keycode == KEY_R:
			_reset_demo()
			get_viewport().set_input_as_handled()


func _setup_player_and_camera() -> void:
	player = PlayerScript.new()
	player.name = "Player"
	player.position = SPAWN_POSITION
	add_child(player)

	camera_rig = CameraRigScript.new()
	camera_rig.name = "CameraRig"
	camera_rig.target = player
	add_child(camera_rig)
	player.camera_rig = camera_rig


func _setup_objective() -> void:
	objective = ObjectiveScript.new()
	objective.name = "GoldenBeacon"
	objective.position = OBJECTIVE_POSITION
	add_child(objective)
	objective.reached.connect(_on_objective_reached)


func _setup_environment() -> void:
	var world_environment := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_SKY

	var sky := Sky.new()
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color(0.12, 0.25, 0.48)
	sky_material.sky_horizon_color = Color(0.65, 0.78, 0.88)
	sky_material.ground_bottom_color = Color(0.12, 0.18, 0.16)
	sky_material.ground_horizon_color = Color(0.65, 0.78, 0.88)
	sky.sky_material = sky_material
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.65, 0.75, 0.9)
	environment.ambient_light_energy = 0.65
	world_environment.environment = environment
	add_child(world_environment)

	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	sun.rotation_degrees = Vector3(-55.0, -35.0, 0.0)
	sun.light_color = Color(1.0, 0.92, 0.75)
	sun.light_energy = 1.2
	sun.shadow_enabled = true
	add_child(sun)


func _setup_ground() -> void:
	var ground := StaticBody3D.new()
	ground.name = "Ground"
	ground.position = Vector3(0.0, -0.2, 0.0)
	ground.collision_layer = 1
	ground.collision_mask = 0
	add_child(ground)

	var ground_mesh := MeshInstance3D.new()
	var box_mesh := BoxMesh.new()
	box_mesh.size = Vector3(40.0, 0.4, 40.0)
	ground_mesh.mesh = box_mesh
	ground_mesh.material_override = _make_textured_material(
		Color(0.72, 0.82, 0.68), GROUND_TEXTURE, 8.0
	)
	ground.add_child(ground_mesh)

	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = box_mesh.size
	collision.shape = shape
	ground.add_child(collision)

	# A subtle grid makes movement and scale easy to read.
	for index in range(-4, 5):
		_add_flat_box(
			Vector3(index * 4.0, 0.012, 0.0),
			Vector3(0.035, 0.024, 40.0),
			Color(0.24, 0.40, 0.31)
		)
		_add_flat_box(
			Vector3(0.0, 0.012, index * 4.0),
			Vector3(40.0, 0.024, 0.035),
			Color(0.24, 0.40, 0.31)
		)


func _setup_boundaries() -> void:
	_add_wall(Vector3(-20.0, 0.5, 0.0), Vector3(0.4, 1.0, 40.0))
	_add_wall(Vector3(20.0, 0.5, 0.0), Vector3(0.4, 1.0, 40.0))
	_add_wall(Vector3(0.0, 0.5, -20.0), Vector3(40.0, 1.0, 0.4))
	_add_wall(Vector3(0.0, 0.5, 20.0), Vector3(40.0, 1.0, 0.4))


func _setup_landmarks() -> void:
	_add_obstacle(
		Vector3(-7.0, 1.2, 2.0), Vector3(1.4, 2.4, 1.4),
		Color(0.48, 0.52, 0.55), PILLAR_MODEL
	)
	_add_obstacle(
		Vector3(5.0, 0.75, 4.0), Vector3(1.5, 1.5, 1.5),
		Color(0.55, 0.32, 0.14), CRATE_MODEL
	)
	_add_obstacle(
		Vector3(-4.0, 0.8, -8.0), Vector3(1.6, 1.6, 1.6),
		Color(0.38, 0.42, 0.45), ROCK_MODEL
	)

	# Flat stones form a loose visual trail toward the beacon.
	var path_points = [
		Vector2(0.0, 8.0),
		Vector2(2.0, 5.0),
		Vector2(4.0, 2.0),
		Vector2(6.0, -1.0),
		Vector2(8.0, -4.0),
		Vector2(10.0, -7.0),
	]
	for point in path_points:
		_add_flat_box(
			Vector3(point.x, 0.025, point.y),
			Vector3(1.25, 0.05, 1.25),
			Color(0.72, 0.68, 0.55), STONE_TEXTURE
		)

	# A wooden sign marks the spawn area and demonstrates the wood texture.
	_add_obstacle(
		Vector3(2.0, 0.6, 9.0), Vector3(0.18, 1.2, 0.18),
		Color(0.36, 0.20, 0.10)
	)
	_add_obstacle(
		Vector3(2.0, 1.25, 9.0), Vector3(1.4, 0.7, 0.12),
		Color(0.82, 0.62, 0.38), "", WOOD_TEXTURE
	)


func _setup_ui() -> void:
	var layer := CanvasLayer.new()
	layer.name = "UI"
	add_child(layer)

	var root := Control.new()
	root.name = "HUD"
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var panel := PanelContainer.new()
	panel.position = Vector2(24.0, 24.0)
	panel.size = Vector2(480.0, 174.0)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var panel_style := StyleBoxFlat.new()
	panel_style.bg_color = Color(0.025, 0.045, 0.08, 0.88)
	panel_style.corner_radius_top_left = 12
	panel_style.corner_radius_top_right = 12
	panel_style.corner_radius_bottom_left = 12
	panel_style.corner_radius_bottom_right = 12
	panel.add_theme_stylebox_override("panel", panel_style)
	root.add_child(panel)

	var content := VBoxContainer.new()
	content.mouse_filter = Control.MOUSE_FILTER_IGNORE
	content.add_theme_constant_override("separation", 8)
	panel.add_child(content)

	var title := Label.new()
	title.text = "3D EXPLORATION DEMO"
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title.add_theme_font_size_override("font_size", 24)
	title.add_theme_color_override("font_color", Color(0.75, 0.9, 1.0))
	content.add_child(title)

	status_label = Label.new()
	status_label.text = "Reach the golden beacon."
	status_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	status_label.add_theme_font_size_override("font_size", 19)
	status_label.add_theme_color_override("font_color", Color(1.0, 0.85, 0.35))
	content.add_child(status_label)

	distance_label = Label.new()
	distance_label.text = "Distance: --"
	distance_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	distance_label.add_theme_font_size_override("font_size", 17)
	distance_label.add_theme_color_override("font_color", Color(0.85, 0.9, 0.95))
	content.add_child(distance_label)

	var controls := Label.new()
	controls.text = "WASD / arrows: move   |   Space: jump   |   Click + mouse: look\n"
	controls.text += "Wheel: zoom   |   Esc: release mouse   |   R: restart"
	controls.mouse_filter = Control.MOUSE_FILTER_IGNORE
	controls.anchor_left = 0.0
	controls.anchor_right = 1.0
	controls.anchor_top = 1.0
	controls.anchor_bottom = 1.0
	controls.offset_left = 20.0
	controls.offset_right = -20.0
	controls.offset_top = -64.0
	controls.offset_bottom = -16.0
	controls.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	controls.add_theme_font_size_override("font_size", 16)
	controls.add_theme_color_override("font_color", Color(0.95, 0.95, 0.95))
	controls.add_theme_color_override("font_outline_color", Color(0.02, 0.03, 0.06))
	controls.add_theme_constant_override("outline_size", 4)
	root.add_child(controls)


func _on_objective_reached() -> void:
	objective_complete = true
	status_label.text = "OBJECTIVE COMPLETE!\nYou reached the beacon. Press R to restart."
	status_label.add_theme_color_override("font_color", Color(0.45, 1.0, 0.55))
	distance_label.text = "Exploration complete"


func _reset_demo() -> void:
	objective_complete = false
	player.reset_position(SPAWN_POSITION)
	objective.reset_objective()
	camera_rig.reset_camera()
	status_label.text = "Reach the golden beacon."
	status_label.add_theme_color_override("font_color", Color(1.0, 0.85, 0.35))
	distance_label.text = "Distance: --"


func _add_wall(position: Vector3, size: Vector3) -> void:
	var wall := StaticBody3D.new()
	wall.position = position
	wall.collision_layer = 1
	wall.collision_mask = 0
	add_child(wall)

	var mesh_instance := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	mesh_instance.mesh = box
	mesh_instance.material_override = _make_textured_material(
		Color(0.78, 0.82, 0.85), STONE_TEXTURE, 2.0
	)
	wall.add_child(mesh_instance)

	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	collision.shape = shape
	wall.add_child(collision)


func _add_obstacle(
	center: Vector3, size: Vector3, color: Color, model_path: String = "",
	texture_path: String = ""
) -> void:
	var body := StaticBody3D.new()
	body.position = center
	body.collision_layer = 1
	body.collision_mask = 0
	add_child(body)

	var model_added := false
	if model_path != "":
		model_added = _add_model_visual(
			body, model_path, Vector3(0.0, -size.y * 0.5, 0.0), size
		) != null
	if not model_added:
		var mesh_instance := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = size
		mesh_instance.mesh = box
		var material := _make_material(color)
		if texture_path != "":
			material = _make_textured_material(color, texture_path, 1.0)
		mesh_instance.material_override = material
		body.add_child(mesh_instance)

	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	collision.shape = shape
	body.add_child(collision)


func _add_flat_box(
	position: Vector3, size: Vector3, color: Color, texture_path: String = ""
) -> void:
	var mesh_instance := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	mesh_instance.mesh = box
	mesh_instance.position = position
	var material := _make_material(color)
	if texture_path != "":
		material = _make_textured_material(color, texture_path, 1.0)
	mesh_instance.material_override = material
	add_child(mesh_instance)


func _add_model_visual(
	parent: Node, path: String, local_position: Vector3, visual_scale: Vector3
) -> Node3D:
	var resource = load(path)
	if resource is PackedScene:
		var instance := resource.instantiate() as Node3D
		if instance == null:
			return null
		instance.name = "LevelAsset"
		instance.position = local_position
		instance.scale = visual_scale
		parent.add_child(instance)
		return instance
	if resource is Mesh:
		var mesh_instance := MeshInstance3D.new()
		mesh_instance.mesh = resource
		mesh_instance.position = local_position
		mesh_instance.scale = visual_scale
		parent.add_child(mesh_instance)
		return mesh_instance
	return null


func _make_textured_material(
	color: Color, texture_path: String, uv_scale: float = 1.0
) -> StandardMaterial3D:
	var material := _make_material(color)
	var texture = load(texture_path)
	if texture is Texture2D:
		material.albedo_texture = texture
		material.uv1_scale = Vector3(uv_scale, uv_scale, 1.0)
	return material


func _make_material(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.85
	return material
