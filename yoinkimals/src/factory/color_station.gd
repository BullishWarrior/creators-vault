class_name ColorStation extends Node3D
## Three levers in front of the mirror, red green blue, 0 to 9 each. Three digits are your color code.
const X := -11.88
const Z := [13.38, 13.10, 12.82]
const RGB := [Color(1, 0.12, 0.08), Color(0.1, 0.9, 0.15), Color(0.15, 0.35, 1)]
var game: GameManager
var d := [9, 4, 0]
var rod: Array[MeshInstance3D] = []
var num: Array[Label3D] = []
var big: Array[Label3D] = []
var note: Label3D
var swatch: ShaderMaterial
var hold: Array = [null, null, null]      ## angle a hand is dragging it to this frame
var _was := [false, false, false]

func setup(g: GameManager) -> void:
	game = g
	for i in 3:
		var m := Assets.material("character"); m.set_shader_parameter("probe", Vector3(0.8, 0.75, 0.7)); m.set_shader_parameter("tint", Vector3(RGB[i].r, RGB[i].g, RGB[i].b)); m.set_shader_parameter("emit", 0.25)
		var r := Assets.part(self, "lever", m); r.position = Vector3(X, 0.32, Z[i]); rod.append(r)
		num.append(_label(Vector3(-11.735, 0.17, Z[i]), 120, RGB[i].lightened(0.5)))
		big.append(_label(Vector3(-12.955, 1.36, 15.2 - i * 0.3), 330, RGB[i].lightened(0.35)))
	_label(Vector3(-12.955, 1.73, 14.9), 110, Color(1, 0.9, 0.6)).text = "YOUR COLOR"
	note = _label(Vector3(-12.955, 1.0, 14.75), 60, Color(0.85, 0.85, 0.8))
	swatch = Assets.material("character"); swatch.set_shader_parameter("probe", Vector3(0.75, 0.68, 0.55)); var s := MeshInstance3D.new(); var q := SphereMesh.new(); q.radius = 0.1; q.height = 0.2; q.radial_segments = 14; q.rings = 8
	s.mesh = q; var u := StandardMaterial3D.new(); u.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.material_override = u; s.position = Vector3(-12.93, 1.0, 15.28); add_child(s); set_meta("ball", u)

func _label(at: Vector3, size: int, c: Color) -> Label3D:
	var l := Label3D.new(); l.font_size = size; l.pixel_size = 0.001; l.outline_size = 0; l.modulate = c; l.position = at; l.rotation.y = PI / 2; add_child(l); return l

func set_digits(c: String) -> void: for i in 3: d[i] = int(c[i]); show_code()
func code() -> String: return "%d%d%d" % d
static func ang(q: float) -> float: return deg_to_rad(45.0 - 10.0 * q)
func knob(i: int) -> Vector3: return rod[i].global_transform * Vector3(0, 0.28, 0)
func show_code() -> void:
	for i in 3: num[i].text = str(d[i]); big[i].text = str(d[i])
	note.text = "TOO ROTTEN, NUDGED" if Tuning.nudged(code()) else "PULL THE LEVERS"
	get_meta("ball").albedo_color = Tuning.code_color(code()).linear_to_srgb()

func drag(i: int, p: Vector3) -> void:
	var raw := (45.0 - rad_to_deg(atan2(p.x - X, maxf(p.y - 0.32, 0.02)))) / 10.0; hold[i] = ang(clampf(raw, 0, 9))
	if absf(raw - d[i]) > 0.6:
		var n := clampi(roundi(raw), 0, 9)
		if n != d[i]: d[i] = n; game.audio.play("snap", knob(i), -8.0, 0.8 + n * 0.08); game.player.set_code(code()); show_code()

func _process(dt: float) -> void:
	if not visible: return
	for i in 3:
		var a: float = hold[i] if hold[i] != null else ang(d[i])
		rod[i].rotation.z = lerp_angle(rod[i].rotation.z, -a, minf(1, 20 * dt))
		if _was[i] and hold[i] == null: game.save()
		_was[i] = hold[i] != null; hold[i] = null
