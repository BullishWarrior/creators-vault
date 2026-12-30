class_name Shop extends Node3D
## Lobby toys, all free: a machine that hands out spare arms and quacking ducks, and a box that honks when you throw things in.
const BANK := Vector3(-12.45, 0.8, 10.95)
const ITEMS := ["SPARE ARM", "TOY DUCK"]
const ORDER := ["red", "blue", "green", "yellow", "purple", "pink", "cyan", "white"]
var game: GameManager
var screen: Label3D
var buttons: Array[Node3D] = []
var honks := 0
var _cool := 0.0
var _press := [0.0, 0.0]

func _label(t: String, at: Vector3, size: int, c: Color) -> Label3D:
	var l := Label3D.new(); l.text = t; l.font_size = size; l.pixel_size = 0.001; l.outline_size = 0; l.modulate = c; l.position = at; l.rotation.y = PI; add_child(l); return l

func setup(g: GameManager) -> void:
	game = g
	var mat := Assets.material("character"); mat.set_shader_parameter("probe", Vector3(0.75, 0.68, 0.55))
	for i in 2:
		var x := -8.55 - i * 0.9 # left to right as you face the machine
		_label(ITEMS[i], Vector3(x, 1.4, 18.55), 110, Color(0.12, 0.08, 0.06))
		var b := Node3D.new(); add_child(b); b.position = Vector3(x, 1.12, 18.53); b.rotation.y = PI; buttons.append(b); Assets.part(b, "button", mat)
	screen = _label("FREE TOYS", Vector3(-9, 1.78, 18.55), 170, Color(1.0, 0.8, 0.25))

func buy(i: int) -> void:
	_press[i] = 1.0; _cool = 2.0; game.audio.play("snap", buttons[i].global_position, -4.0, 0.7)
	var old := game.loose() + game.loot(); if old.size() >= 6: for o in old: if o.held_by < 0: o.queue_free(); break
	var at := Vector3(-9.0, 0.55, 18.1)
	if i == 0: game.spawn_arm(ORDER.pick_random(), at)
	else: Loot.new().setup(game, at)

func _process(dt: float) -> void:
	if not visible: return
	_cool -= dt
	for i in 2: _press[i] = move_toward(_press[i], 0.0, dt * 4.0); buttons[i].position.z = 18.53 + 0.035 * _press[i]
	for o in game.loose() + game.loot():
		if o.global_position.distance_to(BANK) < 0.42:
			if o.held_by >= 0: game.player.held[o.held_by] = null
			o.queue_free(); honks += 1; game.audio.play("squeak", BANK, 6.0, 0.5); game.say("HONK! %d" % honks, 1.2)
	if _cool > 0.0: return
	for h in 2:
		if game.player.arms[h] == null: continue
		for i in 2: if game.player.hand_pos[h].distance_to(buttons[i].global_position) < 0.15: buy(i); game.player.rig.rumble(h, 0.8, 0.08); return
