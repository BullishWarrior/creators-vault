class_name Shop extends Node3D
## Toy Bank (ducks and stolen arms in, coins out) and the vending machine. Coins are saved between games.
const BANK := Vector3(-12.45, 0.8, 10.95)
const ITEMS := [["SPARE ARM", 10], ["DECOY DUCK", 5], ["NEW COLOR", 15]]
const ORDER := ["orange", "red", "blue", "green", "yellow", "purple", "pink", "cyan", "white", "black"]
var game: GameManager
var coins := 0
var screen: Label3D
var buttons: Array[Node3D] = []
var _cool := 0.0
var _press := [0.0, 0.0, 0.0]
var _flash := 0.0

func _label(t: String, at: Vector3, size: int, c: Color) -> Label3D:
	var l := Label3D.new(); l.text = t; l.font_size = size; l.pixel_size = 0.001; l.outline_size = 0; l.modulate = c; l.position = at; l.rotation.y = PI; add_child(l); return l

func setup(g: GameManager) -> void:
	game = g
	var mat := Assets.material("character"); mat.set_shader_parameter("probe", Vector3(0.75, 0.68, 0.55))
	for i in 3:
		var x := -8.35 - i * 0.65 # left to right as you face the machine
		_label("%s\n%d COINS" % ITEMS[i], Vector3(x, 1.37, 15.55), 84, Color(0.12, 0.08, 0.06))
		var b := Node3D.new(); add_child(b); b.position = Vector3(x, 1.08, 15.53); b.rotation.y = PI; buttons.append(b); Assets.part(b, "button", mat)
	screen = _label("", Vector3(-9, 1.78, 15.55), 170, Color(1.0, 0.8, 0.25))

func pay(n: int, why: String) -> void:
	coins += n; game.audio.play("musicbox" if n >= 20 else "snap", game.player.global_position, 0.0, 1.5); game.say("%s  +%d COINS" % [why, n], 2.0); game.save()

func deposit(o: RigidBody3D) -> void:
	var n: int = o.value if o is Loot else o.arm.worth
	if o.held_by >= 0: game.player.held[o.held_by] = null
	o.queue_free(); pay(n, "GOLD DUCK" if o is Loot else "HIS ARM")

func buy(i: int) -> bool:
	_press[i] = 1.0; _cool = 0.7; game.audio.play("snap", buttons[i].global_position, -4.0, 0.7)
	if coins < ITEMS[i][1]: screen.text = "NEED %d" % ITEMS[i][1]; _flash = 1.4; return false
	coins -= ITEMS[i][1]
	var out := Vector3(-9.0, 0.55, 15.1)
	match i:
		0: game.spawn_arm(ORDER.pick_random(), out)
		1: Loot.new().setup(game, out, 0, true); game.say("THROW IT. HE CHASES THE QUACK.", 3.0)
		2:
			game.player.set_tint(ORDER[(ORDER.find(game.player.tint) + 1) % ORDER.size()])
			for k in 2:
				var a: Arm = game.player.arms[k]
				if a and not a.rotten: game.player.set_arm(k, Arm.new(game.player.tint))
	game.save(); return true

func _process(dt: float) -> void:
	_cool -= dt; _flash -= dt
	if _flash <= 0.0: screen.text = "COINS  %d" % coins
	for i in 3:
		_press[i] = move_toward(_press[i], 0.0, dt * 4.0); buttons[i].position.z = 15.53 + 0.035 * _press[i]
	if game.over: return
	for o in game.loose() + game.loot():
		if o.global_position.distance_to(BANK) < 0.42 and (o is Loot and o.value > 0 or o is LooseArm and o.arm.worth > 0): deposit(o)
	if _cool > 0.0: return
	for h in 2:
		if game.player.arms[h] == null: continue
		for i in 3:
			if game.player.hand_pos[h].distance_to(buttons[i].global_position) < 0.15: buy(i); game.player.rig.rumble(h, 0.8, 0.08); return
