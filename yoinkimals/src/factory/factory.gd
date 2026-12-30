class_name Factory extends Node3D
## Static world: baked meshes, colliders, flicker, moving belts with toys, light probes, mirror and scoreboard.
var data: Dictionary
var mats: Array[ShaderMaterial] = []
var flick := Vector2.ONE
var hides: Array[Vector3] = []
var toys: MultiMeshInstance3D
var cleats: MultiMeshInstance3D
var toy_t := PackedFloat32Array()
var rollers := 0.0
var _probe := PackedFloat32Array()
var board: Label3D
var _t := 0.0

func _ready() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string("res://assets/gen/factory.json"))
	var wm := Assets.material("world"); mats.append(wm)
	for i in 8:
		if FileAccess.file_exists("res://assets/gen/factory_%d.ymesh" % i): Assets.part(self, "factory_%d" % i, wm)
	var gm := Assets.material("glow"); mats.append(gm); Assets.part(self, "factory_glow", gm)
	var sm := Assets.material("sign"); mats.append(sm); Assets.part(self, "factory_signs", sm)
	for v in data.probe.d: _probe.append(v)
	for h in data.hides: hides.append(Vector3(h[0], h[1], h[2]))
	_colliders()
	_belt_toys(); _cleats()
	board = Label3D.new(); board.font_size = 120; board.pixel_size = 0.004; board.outline_size = 24
	board.modulate = Color(1.0, 0.75, 0.3); board.position = Vector3(1.48, 3.62, 0); board.rotation.y = PI / 2
	board.position = Vector3(-1.62, 3.95, 0); board.rotation.y = -PI / 2; board.double_sided = true
	add_child(board)

func _colliders() -> void:
	var bodies := {}
	for c in data.col:
		var vel: Vector3 = Vector3.ZERO if c.get("vel") == null else Vector3(c.vel[0], c.vel[1], c.vel[2])
		var key := "%s|%s" % [c.get("grab", false), vel]
		if not bodies.has(key):
			var b := StaticBody3D.new(); b.collision_layer = 1; b.collision_mask = 0
			b.constant_linear_velocity = vel
			b.set_meta("grab", c.get("grab", false)); b.set_meta("vel", vel)
			add_child(b); bodies[key] = b
		var s := CollisionShape3D.new()
		match c.t:
			"box":
				var q := BoxShape3D.new(); q.size = Vector3(c.s[0], c.s[1], c.s[2]); s.shape = q
				s.position = Vector3(c.c[0], c.c[1], c.c[2])
				s.basis = Basis(Vector3.UP, c.r[1]) * Basis(Vector3.RIGHT, c.r[0]) * Basis(Vector3.BACK, c.r[2])
			"cyl":
				var a := Vector3(c.a[0], c.a[1], c.a[2]); var e := Vector3(c.b[0], c.b[1], c.b[2])
				var y := CylinderShape3D.new(); y.radius = c.rad; y.height = a.distance_to(e); s.shape = y
				s.position = (a + e) * 0.5
				s.basis = ArmVisual.aim(a, e, Vector3.UP) * Basis(Vector3.RIGHT, PI / 2)
			"sph":
				var o := SphereShape3D.new(); o.radius = c.rad; s.shape = o
				s.position = Vector3(c.c[0], c.c[1], c.c[2])
		bodies[key].add_child(s)

func _belt_toys() -> void: # one draw call for every toy riding the belts
	toys = MultiMeshInstance3D.new()
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = Assets.mesh("sloth_head")
	mm.instance_count = 16; toys.multimesh = mm
	var m := Assets.material("character"); m.set_shader_parameter("tint", Vector3(0.95, 0.5, 0.08)); m.set_shader_parameter("probe", Vector3(0.55, 0.5, 0.42))
	toys.material_override = m; toys.custom_aabb = AABB(Vector3(-9, 0, -3), Vector3(19, 3, 9)); add_child(toys)
	for i in 16: toy_t.append(i / 11.0 if i < 11 else (i - 11) / 5.0)

func _cleats() -> void: # raised bars that show the rubber belt moving, one draw call
	cleats = MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = Assets.mesh("cleat"); mm.instance_count = 40
	cleats.multimesh = mm; var m := Assets.material("character"); m.set_shader_parameter("probe", Vector3(0.5, 0.46, 0.4)); cleats.material_override = m
	cleats.custom_aabb = AABB(Vector3(-9, 0, -3), Vector3(19, 3, 9)); add_child(cleats)

func probe(p: Vector3) -> Vector3:
	var g: Dictionary = data.probe; var n: Array = g.n
	var x := clampi(roundi(p.x + 13.0), 0, n[0] - 1); var y := clampi(roundi((p.y - 0.4) / 1.5), 0, n[1] - 1); var z := clampi(roundi(p.z + 9.0), 0, n[2] - 1)
	var i := int((y * n[2] * n[0] + z * n[0] + x) * 5)
	var r := _probe[i + 3] * flick.x; var w := _probe[i + 4] * flick.y
	return Vector3(_probe[i] + r + w * 0.6, _probe[i + 1] + r * 0.1 + w * 0.92, _probe[i + 2] + r * 0.06 + w) * 1.5 + Vector3(0.05, 0.06, 0.07)

func _process(dt: float) -> void:
	_t += dt
	flick.x = 0.35 + 0.65 * (0.5 + 0.5 * sin(_t * 3.4)) * (0.4 if fmod(_t, 7.3) < 0.18 else 1.0)
	flick.y = 0.12 if (fmod(_t, 5.1) < 0.1 or fmod(_t, 5.1) > 4.86 or fmod(_t * 1.7, 9.0) < 0.22) else 0.95 + 0.05 * sin(_t * 40.0)
	for m in mats: m.set_shader_parameter("flick", flick)
	for i in 40:
		var on := i < 28; var n := 28 if on else 12; var k := i if on else i - 28
		var cb = data.belts[0 if on else 1]; var ca := Vector3(cb.a[0], cb.a[1], cb.a[2]); var ce := Vector3(cb.b[0], cb.b[1], cb.b[2])
		var at := ca.lerp(ce, fmod(float(k) / n + _t * 0.7 / ca.distance_to(ce), 1.0))
		cleats.multimesh.set_instance_transform(i, Transform3D(Basis() if on else Basis(Vector3.UP, PI / 2), at))
	for i in 16:
		var b = data.belts[0 if i < 11 else 1]
		var a := Vector3(b.a[0], b.a[1], b.a[2]); var e := Vector3(b.b[0], b.b[1], b.b[2])
		toy_t[i] = fmod(toy_t[i] + dt * 0.7 / a.distance_to(e), 1.0)
		var s := 0.62 * clampf(minf(toy_t[i], 1.0 - toy_t[i]) * 24.0, 0.01, 1.0)
		var q := Basis(Vector3.UP, i * 1.9) * Basis(Vector3.RIGHT, 0.5 * sin(i * 2.4)) * Basis.from_scale(Vector3.ONE * s)
		toys.multimesh.set_instance_transform(i, Transform3D(q, a.lerp(e, toy_t[i]) + Vector3(sin(i * 5.0) * 0.12, 0.15, cos(i * 3.0) * 0.12 if i < 11 else 0.0)))
