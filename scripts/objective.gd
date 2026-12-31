extends Area3D

## The golden beacon. Touching it completes the demo objective.

signal reached

var completed := false

var _core: MeshInstance3D
var _core_material: StandardMaterial3D
var _beam_material: StandardMaterial3D
var _light: OmniLight3D
var _time := 0.0


func _ready() -> void:
	collision_layer = 0
	collision_mask = 1
	monitoring = true

	var collision := CollisionShape3D.new()
	var sphere := SphereShape3D.new()
	sphere.radius = 1.5
	collision.shape = sphere
	collision.position = Vector3(0.0, 1.0, 0.0)
	add_child(collision)

	_add_base()
	_add_beacon()
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	_time += delta
	if _core != null:
		_core.rotation.y += delta * 1.8
		_core.position.y = 1.8 + sin(_time * 2.0) * 0.12
	if _light != null and not completed:
		_light.light_energy = 1.8 + sin(_time * 2.0) * 0.25


func _add_base() -> void:
	var base := MeshInstance3D.new()
	var cylinder := CylinderMesh.new()
	cylinder.top_radius = 1.0
	cylinder.bottom_radius = 1.0
	cylinder.height = 0.18
	base.mesh = cylinder
	base.position = Vector3(0.0, 0.09, 0.0)
	base.material_override = _make_material(Color(0.28, 0.24, 0.12))
	add_child(base)


func _add_beacon() -> void:
	var beam := MeshInstance3D.new()
	var beam_mesh := CylinderMesh.new()
	beam_mesh.top_radius = 0.12
	beam_mesh.bottom_radius = 0.35
	beam_mesh.height = 2.8
	beam.mesh = beam_mesh
	beam.position = Vector3(0.0, 1.5, 0.0)
	_beam_material = _make_material(Color(1.0, 0.75, 0.15, 0.35), true)
	beam.material_override = _beam_material
	add_child(beam)

	_core = MeshInstance3D.new()
	var sphere_mesh := SphereMesh.new()
	sphere_mesh.radius = 0.45
	sphere_mesh.height = 0.9
	_core.mesh = sphere_mesh
	_core.position = Vector3(0.0, 1.8, 0.0)
	_core_material = _make_material(Color(1.0, 0.78, 0.18), true)
	_core.material_override = _core_material
	add_child(_core)

	_light = OmniLight3D.new()
	_light.position = Vector3(0.0, 1.8, 0.0)
	_light.light_color = Color(1.0, 0.65, 0.15)
	_light.light_energy = 2.0
	_light.omni_range = 5.0
	add_child(_light)


func _on_body_entered(body: Node3D) -> void:
	if completed or not body.is_in_group("player"):
		return
	complete()


func complete() -> void:
	if completed:
		return
	completed = true
	monitoring = false

	if _core_material != null:
		_core_material.albedo_color = Color(0.25, 1.0, 0.45)
		_core_material.emission = Color(0.25, 1.0, 0.45)
	if _beam_material != null:
		_beam_material.albedo_color = Color(0.25, 1.0, 0.45, 0.18)
		_beam_material.emission = Color(0.25, 1.0, 0.45)
	if _light != null:
		_light.light_color = Color(0.25, 1.0, 0.45)
		_light.light_energy = 2.5

	reached.emit()


func reset_objective() -> void:
	completed = false
	monitoring = true
	_time = 0.0
	if _core != null:
		_core.position.y = 1.8
	if _core_material != null:
		_core_material.albedo_color = Color(1.0, 0.78, 0.18)
		_core_material.emission = Color(1.0, 0.78, 0.18)
	if _beam_material != null:
		_beam_material.albedo_color = Color(1.0, 0.75, 0.15, 0.35)
		_beam_material.emission = Color(1.0, 0.75, 0.15)
	if _light != null:
		_light.light_color = Color(1.0, 0.65, 0.15)
		_light.light_energy = 2.0


func _make_material(color: Color, glow: bool = false) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	if color.a < 1.0:
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if glow:
		material.emission_enabled = true
		material.emission = Color(color.r, color.g, color.b, 1.0)
		material.emission_energy_multiplier = 2.0
	return material
