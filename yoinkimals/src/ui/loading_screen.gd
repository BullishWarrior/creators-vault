class_name LoadingScreen extends Node3D
## Dark dome around the player's head. Hides the world until it is loaded, warmed up and the headset is tracking.
var title: Label3D
var status: Label3D
var bar: MeshInstance3D
var back: MeshInstance3D
var dome: StandardMaterial3D
var time := 0.0
var progress := 0.0
var _shown := 0.0
var _fade := -1.0

func _mat(c: Color, prio: int) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = c; m.no_depth_test = true; m.cull_mode = BaseMaterial3D.CULL_DISABLED; m.render_priority = prio; return m

func _quad(size: Vector2, c: Color, prio: int) -> MeshInstance3D:
	var i := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = size; i.mesh = q; i.material_override = _mat(c, prio); add_child(i); return i

func _label(size: int, c: Color, y: float) -> Label3D:
	var l := Label3D.new(); l.font_size = size; l.pixel_size = 0.0012; l.modulate = c; l.outline_size = 0
	l.no_depth_test = true; l.render_priority = 110; l.position = Vector3(0, y, -1.6); add_child(l); return l

func _ready() -> void:
	var s := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3.ONE * 4.0; s.mesh = b
	dome = _mat(Color(0.02, 0.04, 0.045), 100); s.material_override = dome; add_child(s)
	title = _label(150, Color(1.0, 0.55, 0.12), 0.16); title.text = "YOINKIMALS"
	status = _label(44, Color(0.9, 0.87, 0.78), -0.14); status.text = "LOADING"
	back = _quad(Vector2(0.9, 0.05), Color(0.16, 0.2, 0.2), 105); back.position = Vector3(0, 0, -1.6)
	bar = _quad(Vector2(0.9, 0.05), Color(1.0, 0.55, 0.12), 106); bar.position = Vector3(0, 0, -1.6)

func step(p: float, text: String) -> void: progress = p; status.text = text
func fade_out() -> void: _fade = 0.35

func _process(dt: float) -> void:
	time += dt
	_shown = move_toward(_shown, progress, dt * 1.2)
	bar.scale.x = maxf(_shown, 0.001); bar.position.x = -0.45 * (1.0 - _shown)
	if _fade > 0.0:
		_fade -= dt
		var a := clampf(_fade / 0.35, 0.0, 1.0)
		for m in [dome, bar.material_override, back.material_override]: m.albedo_color.a = a
		title.modulate.a = a; status.modulate.a = a
		if _fade <= 0.0: queue_free()
