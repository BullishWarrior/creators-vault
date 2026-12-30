class_name SafeRoom extends Node3D
## Where every round starts. Practice dummy, spare arm, instructions, and the door you open yourself.
const TASKS := ["1. SLAP THE FLOOR, SWING YOUR HAND BEHIND YOU", "2. GRAB WOODEN HIM'S ARM AND PULL HARD", "3. READY? PULL THE RED HANDLE", "BRING GOLD DUCKS HOME TO THE TOY BANK"]
var game: GameManager
var door: Node3D
var door_shape: CollisionShape3D
var is_open := false
var handle: MeshInstance3D
var rope: MeshInstance3D
var handle_rest := Vector3(-9.75, 1.22, 10.42)
var handle_pos := Vector3(-9.75, 1.22, 10.42)
var handle_pull = null          ## a hand is pulling it
var dummy: ArmVisual
var dummy_pull = null
var task: Label3D
var mat: ShaderMaterial
var _t := 0.0

func setup(g: GameManager) -> void:
	game = g
	mat = Assets.material("character"); mat.set_shader_parameter("probe", Vector3(0.75, 0.68, 0.55))
	door = Node3D.new(); add_child(door); door.position = Vector3(-11.1, 0, 9.5)
	Assets.part(door, "door", mat)
	var b := StaticBody3D.new(); b.collision_layer = 1; b.collision_mask = 0; b.set_meta("grab", false); b.set_meta("vel", Vector3.ZERO); add_child(b)
	door_shape = CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(2.0, 2.4, 0.2); door_shape.shape = s; door_shape.position = Vector3(-11.1, 1.2, 9.5); b.add_child(door_shape)
	handle = Assets.part(self, "handle", mat)
	rope = MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 0.012; c.bottom_radius = 0.012; c.height = 1.0; c.radial_segments = 6; c.rings = 0; rope.mesh = c
	var rm := StandardMaterial3D.new(); rm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; rm.albedo_color = Color(0.75, 0.6, 0.2); rope.material_override = rm; add_child(rope)
	task = Label3D.new(); task.font_size = 96; task.pixel_size = 0.0014; task.outline_size = 24; task.modulate = Color(1, 0.93, 0.7); task.position = Vector3(-8.0, 3.06, 10.03); add_child(task)

func reset() -> void:
	is_open = false; door_shape.disabled = false; door.position.y = 0.0; handle_pull = null; dummy_pull = null
	if dummy: dummy.queue_free()
	dummy = ArmVisual.new(); add_child(dummy); dummy.setup(Arm.new("green"), 1); _pose()

func open() -> void: is_open = true; door_shape.set_deferred("disabled", true)

func take_dummy() -> Arm:
	var a := dummy.arm; dummy.queue_free(); dummy = null; return a

func show_step(i: int) -> void:
	if task.text == TASKS[i]: return
	task.text = TASKS[i]
	if i == 1 or i == 2: game.say("NEXT:\n" + TASKS[i].substr(3), 5.0)

func _pose() -> void:
	var o := Vector3(-7.06, 1.22, 11.22); var tip := o + Vector3(0.2, -0.38 + 0.02 * sin(_t * 1.6), 0.26)
	if dummy_pull != null: tip = dummy_pull; dummy_pull = null
	dummy.pose(o, Transform3D(ArmVisual.aim(o, tip, Vector3.UP), tip), Vector3.DOWN); dummy.light(game)

func _process(dt: float) -> void:
	_t += dt
	door.position.y = move_toward(door.position.y, 2.24 if is_open else 0.0, dt * (1.6 if is_open else 9.0))
	var goal := handle_rest + Vector3(0.03 * sin(_t * 1.3), 0, 0)
	if handle_pull != null: goal = handle_pull; handle_pull = null
	handle_pos = handle_pos.lerp(goal, minf(1.0, 16.0 * dt))
	handle.global_position = handle_pos
	var top := Vector3(-9.75, 2.74, 10.38); var end := handle_pos + Vector3.UP * 0.12; var d := end - top
	rope.global_transform = Transform3D(ArmVisual.aim(top, end, Vector3.FORWARD) * Basis(Vector3.RIGHT, PI / 2) * Basis.from_scale(Vector3(1, d.length(), 1)), (top + end) * 0.5)
	if dummy: _pose()
