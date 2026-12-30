class_name Loot extends RigidBody3D
## A rubber duck. Throw it and it quacks, and he goes to look.
var game: GameManager
var held_by := -1
var held_time := 0.0
var quack := 0.0         ## seconds of quacking left
var _next := 0.0
var _mat: ShaderMaterial
var _f := 0

func setup(g: GameManager, at: Vector3) -> Loot:
	game = g
	collision_layer = 4; collision_mask = 1 | 4; mass = 0.8; continuous_cd = true; linear_damp = 0.2; angular_damp = 1.5
	var pm := PhysicsMaterial.new(); pm.bounce = 0.4; pm.friction = 0.8; physics_material_override = pm
	var c := CollisionShape3D.new(); var s := SphereShape3D.new(); s.radius = 0.095; c.shape = s; add_child(c)
	_mat = Assets.material("character"); _mat.set_shader_parameter("tint", Vector3(1.25, 1.1, 0.9)); _mat.set_shader_parameter("emit", 0.2)
	Assets.part(self, "duck", _mat)
	g.add_child(self); global_position = at; rotation.y = randf() * TAU
	return self

func nearest(_p: Vector3) -> Vector3: return global_position
func thrown(v: Vector3) -> void: if v.length() > 1.5: quack = 7.0; _next = 0.0

func _process(dt: float) -> void:
	if held_by >= 0: held_time += dt
	_f += 1
	if _f % 8 == 0: _mat.set_shader_parameter("probe", game.factory.probe(global_position))
	if quack > 0.0:
		quack -= dt; _next -= dt
		if _next <= 0.0:
			_next = 0.45; game.audio.play("squeak", global_position, 5.0, 0.75); game.monster.lure(global_position)
			if held_by < 0: apply_central_impulse(Vector3(randf_range(-0.6, 0.6), 1.6, randf_range(-0.6, 0.6)))
		if quack <= 0.0: _pop()
	if global_position.y < -2.0: _pop()

func _pop() -> void:
	if held_by >= 0: game.player.held[held_by] = null; held_by = -1
	queue_free()
