class_name Lobby extends Node3D
## Where you start and come back to: three pedestals, each with an arm to yoink, and a wooden dummy to practise the same pull on.
const PED_X := [-8.2, -6.0, -3.8]
const TINT := [Color(0.8, 0.65, 1.0), Color(1.0, 0.6, 0.5), Color(0.6, 1.0, 0.6)]
var game: GameManager
var door: Node3D
var mat: ShaderMaterial
var posts: Array = []          ## [{base, tip, color, vis, pull, back}]: 0..2 pedestals, 3 the dummy
var boards: Array = []
var _t := 0.0

func _label(t: String, at: Vector3, size: int, c: Color, px := 0.0014) -> Label3D:
	var l := Label3D.new(); l.text = t; l.font_size = size; l.pixel_size = px; l.outline_size = 0; l.modulate = c; l.position = at; add_child(l); return l

func setup(g: GameManager) -> void:
	game = g
	mat = Assets.material("character"); mat.set_shader_parameter("probe", Vector3(0.75, 0.68, 0.55))
	door = Node3D.new(); add_child(door); door.position = Vector3(-11.1, 0, 9.5); Assets.part(door, "door", mat)
	var b := StaticBody3D.new(); b.collision_layer = 1; b.collision_mask = 0; b.set_meta("grab", false); b.set_meta("vel", Vector3.ZERO); add_child(b)
	var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(2.0, 2.4, 0.2); c.shape = s; c.position = Vector3(-11.1, 1.2, 9.5); b.add_child(c)
	for i in 3:
		posts.append({"base": Vector3(PED_X[i], 0.44, 11.6), "tip": Vector3(PED_X[i], 0.98, 11.62), "color": ["purple", "red", "green"][i], "vis": null, "pull": null, "back": 0.0})
		var x: float = PED_X[i]
		boards.append([_label("", Vector3(x, 1.93, 10.1), 160, TINT[i], 0.0016), _label("", Vector3(x, 1.58, 10.1), 88, Color(1, 0.96, 0.86)), _label("", Vector3(x, 1.18, 10.1), 76, Color(1, 0.8, 0.3))])
	posts.append({"base": Vector3(-8.16, 1.22, 14.22), "tip": Vector3(-7.9, 0.9, 14.5), "color": "green", "vis": null, "pull": null, "back": 0.0})
	_label("ARMS ARE YOUR LIFE. DON'T LOSE THEM ALL.", Vector3(-6, 2.66, 10.1), 130, Color(1, 0.86, 0.45), 0.0017)
	var pr := _label("PRACTICE: SQUEEZE GRIP\nON HIS ARM AND PULL", Vector3(-8.6, 2.28, 14.2), 80, Color(1, 0.93, 0.7)); pr.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y; pr.outline_size = 34

func reset() -> void:
	for p in posts: p.pull = null; p.back = 0.0; _grow(p)
	for i in 3:
		var b: Array = game.modes.board(i); boards[i][0].text = b[0]; boards[i][1].text = b[1]; boards[i][2].text = b[2] + ("\nWINS: %d" % b[3] if b[3] > 0 else "")

func _grow(p: Dictionary) -> void:
	if p.vis == null: p.vis = ArmVisual.new(); add_child(p.vis); p.vis.setup(Arm.new(p.color), 1); _pose(p, 0)

func take(i: int) -> Arm:
	var a: Arm = posts[i].vis.arm; posts[i].vis.queue_free(); posts[i].vis = null; posts[i].back = 5.0; return a

func _pose(p: Dictionary, i: int) -> void: # they wave at you
	var tip: Vector3 = p.tip + Vector3(0.1 * sin(_t * 2.2 + i * 1.7), 0.02 * sin(_t * 4.4), 0)
	if p.pull != null: tip = p.pull; p.pull = null
	var v: ArmVisual = p.vis; v.pose(p.base, Transform3D(ArmVisual.aim(p.base, tip, Vector3.BACK), tip), Vector3.RIGHT); v.light(game)

func _process(dt: float) -> void:
	if not visible: return
	_t += dt
	for i in posts.size():
		var p: Dictionary = posts[i]
		if p.vis: _pose(p, i)
		elif p.back > 0.0: p.back -= dt; if p.back <= 0.0: _grow(p); game.audio.play("squeak", p.base, -4.0)
