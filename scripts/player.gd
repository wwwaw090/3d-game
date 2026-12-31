extends CharacterBody3D

## A small third-person character. The origin is at the character's feet.

const SPEED := 5.5
const JUMP_VELOCITY := 5.2
const GRAVITY := 18.0
const EXPLORER_MODEL = "res://assets/models/explorer.glb"
const EXPLORER_EMBLEM = "res://assets/textures/explorer_emblem.png"

var camera_rig: Node3D
var jump_requested := false


func _ready() -> void:
	add_to_group("player")
	collision_layer = 1
	collision_mask = 1
	floor_snap_length = 0.2

	var collision := CollisionShape3D.new()
	var capsule_shape := CapsuleShape3D.new()
	capsule_shape.radius = 0.38
	capsule_shape.height = 1.8
	collision.shape = capsule_shape
	collision.position = Vector3(0.0, 0.9, 0.0)
	add_child(collision)

	# Use the authored model when available, with a primitive fallback.
	if not _add_character_model():
		_add_primitive_body()
		_add_face()
	_add_emblem()


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= GRAVITY * delta
	elif velocity.y < 0.0:
		velocity.y = 0.0

	if jump_requested and is_on_floor():
		velocity.y = JUMP_VELOCITY
	jump_requested = false

	# Read the keys directly so the demo also works without a custom InputMap.
	var input_dir := Vector2.ZERO
	if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
		input_dir.x -= 1.0
	if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
		input_dir.x += 1.0
	if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP):
		input_dir.y -= 1.0
	if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN):
		input_dir.y += 1.0
	if input_dir.length_squared() > 1.0:
		input_dir = input_dir.normalized()

	# Move relative to the camera, not relative to the character's rotation.
	var move_basis := Basis.IDENTITY
	if camera_rig != null and is_instance_valid(camera_rig):
		move_basis = camera_rig.global_transform.basis
	var direction := move_basis * Vector3(input_dir.x, 0.0, input_dir.y)
	direction.y = 0.0

	if direction.length_squared() > 0.001:
		direction = direction.normalized()
		velocity.x = direction.x * SPEED
		velocity.z = direction.z * SPEED
		rotation.y = atan2(-direction.x, -direction.z)
	else:
		velocity.x = 0.0
		velocity.z = 0.0

	move_and_slide()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_SPACE or event.physical_keycode == KEY_SPACE:
			jump_requested = true
			get_viewport().set_input_as_handled()


func reset_position(spawn: Vector3) -> void:
	global_position = spawn
	velocity = Vector3.ZERO
	rotation = Vector3.ZERO
	jump_requested = false


func _add_character_model() -> bool:
	var resource = load(EXPLORER_MODEL)
	if resource is PackedScene:
		var model := resource.instantiate() as Node3D
		if model == null:
			return false
		model.name = "ExplorerModel"
		add_child(model)
		return true
	if resource is Mesh:
		var mesh_instance := MeshInstance3D.new()
		mesh_instance.name = "ExplorerModel"
		mesh_instance.mesh = resource
		add_child(mesh_instance)
		return true
	return false


func _add_primitive_body() -> void:
	var body_mesh := MeshInstance3D.new()
	var capsule_mesh := CapsuleMesh.new()
	capsule_mesh.radius = 0.38
	capsule_mesh.height = 1.8
	body_mesh.mesh = capsule_mesh
	body_mesh.position = Vector3(0.0, 0.9, 0.0)
	body_mesh.material_override = _make_material(Color(0.16, 0.55, 0.85))
	add_child(body_mesh)


func _add_face() -> void:
	# A small face makes the character's facing direction easy to see.
	var face := MeshInstance3D.new()
	var face_mesh := BoxMesh.new()
	face_mesh.size = Vector3(0.42, 0.16, 0.08)
	face.mesh = face_mesh
	face.position = Vector3(0.0, 1.50, -0.36)
	face.material_override = _make_material(Color(0.95, 0.95, 0.75))
	add_child(face)


func _add_emblem() -> void:
	var texture = load(EXPLORER_EMBLEM)
	if not (texture is Texture2D):
		return

	var emblem := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(0.34, 0.34)
	emblem.mesh = quad
	emblem.position = Vector3(0.0, 1.0, 0.405)
	var material := StandardMaterial3D.new()
	material.albedo_texture = texture
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	emblem.material_override = material
	add_child(emblem)


func _make_material(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.7
	return material
