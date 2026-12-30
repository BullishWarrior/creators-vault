class_name Loot extends RigidBody3D
## Things you carry home: gold ducks for the Toy Bank, and decoy ducks that quack so he runs to them.
var game: GameManager
var decoy := false
var value := 0
var held_by := -1
var held_time := 0.0
var quack := 0.0         ## seconds of quacking left
var _next := 0.0
var _mat: ShaderMaterial
var _f := 0

func setup(g: GameManager, at: Vector3, coins: int, is_decoy := false) -> Loot:
	game = g; value = coins; decoy = is_decoy
	collision_layer = 4; collision_mask = 1 | 4; mass = 0.8; continuous_cd = true; linear_damp = 0.2; angular_damp = 1.5
	var pm := PhysicsMaterial.new(); pm.bounce = 0.4; pm.friction = 0.8; physics_material_override = pm
	var k := 1.5 if coins > Tuning.DUCK_COINS else 1.0
	var c := CollisionShape3D.new(); var s := SphereShape3D.new(); s.radius = 0.095 * k; c.shape = s; add_child(c)
	_mat = Assets.material("character"); _mat.set_shader_parameter("tint", Vector3(1.6, 0.35, 1.9) if decoy else Vector3(1.25, 1.1, 0.9)); _mat.set_shader_parameter("emit", 0.0 if decoy else 0.28)
	Assets.part(self, "duck", _mat).scale = Vector3.ONE * k
	g.add_child(self); global_position = at; rotation.y = randf() * TAU
	return self

func nearest(_p: Vector3) -> Vector3: return global_position
func thrown(v: Vector3) -> void: if decoy and v.length() > 1.5: quack = 7.0; _next = 0.0

func _process(dt: float) -> void:
	if held_by >= 0: held_time += dt
	_f += 1
	if _f % 8 == 0: _mat.set_shader_parameter("probe", game.factory.probe(global_position))
	if quack > 0.0:
		quack -= dt; _next -= dt
		if _next <= 0.0:
			_next = 0.45; game.audio.play("squeak", global_position, 5.0, 0.75); game.monster.lure(global_position)
			if held_by < 0: apply_central_impulse(Vector3(randf_range(-0.6, 0.6), 1.6, randf_range(-0.6, 0.6)))
		if quack <= 0.0: queue_free()
	if global_position.y < -2.0: global_position = Vector3(0, 2, 3)
