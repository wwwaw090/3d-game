extends Node3D

## Follows the player and provides a simple orbit/zoom camera.

const MIN_DISTANCE := 3.5
const MAX_DISTANCE := 10.0
const MOUSE_SENSITIVITY := 0.003

var target: Node3D
var camera: Camera3D
var yaw := 0.0
var pitch := 0.35
var distance := 6.0


func _ready() -> void:
	camera = Camera3D.new()
	camera.name = "Camera3D"
	camera.fov = 65.0
	camera.near = 0.1
	camera.far = 100.0
	camera.current = true
	add_child(camera)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _process(_delta: float) -> void:
	if target == null or not is_instance_valid(target):
		return

	global_position = target.global_position + Vector3(0.0, 1.0, 0.0)
	rotation.y = yaw

	var horizontal_distance := cos(pitch) * distance
	var vertical_distance := sin(pitch) * distance
	camera.position = Vector3(0.0, vertical_distance, horizontal_distance)
	camera.look_at(global_position, Vector3.UP)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			yaw -= event.relative.x * MOUSE_SENSITIVITY
			pitch = clampf(pitch + event.relative.y * MOUSE_SENSITIVITY, 0.12, 1.05)
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_LEFT:
				Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
				get_viewport().set_input_as_handled()
			MOUSE_BUTTON_WHEEL_UP:
				distance = maxf(MIN_DISTANCE, distance - 0.5)
			MOUSE_BUTTON_WHEEL_DOWN:
				distance = minf(MAX_DISTANCE, distance + 0.5)
	elif event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ESCAPE or event.physical_keycode == KEY_ESCAPE:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			get_viewport().set_input_as_handled()


func reset_camera() -> void:
	yaw = 0.0
	pitch = 0.35
	distance = 6.0
