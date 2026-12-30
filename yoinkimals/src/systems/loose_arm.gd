class_name LooseArm extends RigidBody3D
## A detached arm: a real physics object that can be thrown, carried by belts, picked up and snapped on.
var arm: Arm
var vis: ArmVisual
var held_by := -1        ## player hand index, or -1
var held_time := 0.0
var game: Node
var _quiet := 0.0
var life := INF          ## seconds left on the floor before it pops (arm fight only)

func setup(g: Node, a: Arm, at: Vector3, vel := Vector3.ZERO, side := 1) -> LooseArm:
	game = g; arm = a
	collision_layer = 4; collision_mask = 1 | 4
	mass = 1.2; continuous_cd = true; angular_damp = 1.5; linear_damp = 0.15
	var pm := PhysicsMaterial.new(); pm.bounce = 0.35; pm.friction = 0.8; physics_material_override = pm
	for z in [0.17, -0.17]:
		var c := CollisionShape3D.new(); var s := CapsuleShape3D.new()
		s.radius = 0.085; s.height = 0.42; c.shape = s
		c.rotation.x = PI / 2; c.position = Vector3(0, 0.03, z); add_child(c)
	vis = ArmVisual.new(); add_child(vis); vis.setup(a, side)
	g.add_child(self)
	global_position = at; linear_velocity = vel
	angular_velocity = Vector3(randf_range(-5, 5), randf_range(-5, 5), randf_range(-5, 5))
	contact_monitor = true; max_contacts_reported = 2
	body_entered.connect(_thud)
	return self

func _thud(_b: Node) -> void:
	if linear_velocity.length() > 1.2 and _quiet <= 0.0:
		_quiet = 0.25
		game.audio.play("pat", global_position, -4.0, 0.8)
		game.noise(global_position, 6.0)

func socket_end() -> Vector3: return global_transform * Vector3(0, 0, 0.3)
func hand_end() -> Vector3: return global_transform * Vector3(0, 0, -0.35)
func nearest(p: Vector3) -> Vector3: return Geometry3D.get_closest_point_to_segment(p, socket_end(), hand_end())

func _process(dt: float) -> void:
	_quiet -= dt
	if held_by >= 0: held_time += dt; vis.visible = true; life = maxf(life, 5.0)
	elif life < INF:
		life -= dt; vis.visible = life > 3.0 or fmod(life, 0.3) > 0.12
		if life <= 0.0: game.audio.play("pat", global_position, 0.0, 1.5); queue_free()
	var b := global_basis
	vis.pose(socket_end(), Transform3D(b, global_transform * Vector3(0, 0, -0.27)), b.y)
	vis.light(game)
	if global_position.y < -2.0: global_position = game.modes.home + Vector3.UP
