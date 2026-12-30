class_name GameManager extends Node3D
## Wires everything together and owns the round: timer, win, lose, messages.
const SPAWN := Vector3(-9.3, 0.85, 14.2)
var factory: Factory
var room: SafeRoom
var shop: Shop
const DUCKS := [Vector3(-12.2, 1.15, -2.0), Vector3(-7.0, 0.5, -7.2), Vector3(4.9, 0.3, -8.35), Vector3(10.6, 3.05, 7.4), Vector3(5.5, 2.0, 7.9), Vector3(-5.0, 1.2, 0.0), Vector3(2.6, 1.2, 6.6)]
const BIG_DUCKS := [Vector3(10.6, 0.4, -3.4), Vector3(9.0, 0.4, -7.4)]
var player: Player
var monster: Monster
var rig: InputRig
var audio: AudioManager
var voice: VoiceSystem
var debug: DebugOverlay
var over := false
var over_t := 0.0
var time_left := Tuning.ROUND_TIME
var msg: Label3D
var msg_t := 0.0
var ready_to_play := false
var loading: LoadingScreen
var result := ""
var started := false       ## false while you are getting ready in the safe room: door shut, no timer, he sleeps
var inside_time := 0.0     ## seconds spent on the factory floor this round
var shift := 1             ## goes up every win: more arms, faster him
var best := 0.0            ## fastest win, seconds
var step := 0              ## practice step on the safe room board
var _rescue := 0.0
var shadow: Array[MeshInstance3D] = []
var _hold := 0.0
var _voice_noise := 0.0

func _ready() -> void:
	player = Player.new()
	rig = InputRig.new(); add_child(rig)
	_start_xr()
	rig.setup(player)
	loading = LoadingScreen.new(); rig.camera.add_child(loading)
	await _stage(0.1, "BUILDING THE FACTORY")
	audio = AudioManager.new(); add_child(audio)
	voice = VoiceSystem.new(); add_child(voice)
	factory = Factory.new(); add_child(factory)
	room = SafeRoom.new(); add_child(room); room.setup(self)
	shop = Shop.new(); add_child(shop); shop.setup(self)
	var c := ConfigFile.new()
	if c.load("user://progress.cfg") == OK: shift = maxi(1, c.get_value("you", "shift", 1)); best = c.get_value("you", "best", 0.0); shop.coins = c.get_value("you", "coins", 0); player.tint = c.get_value("you", "color", "orange")
	await _stage(0.4, "SEWING YOUR ARMS ON")
	add_child(player); player.setup(self); player.rig = rig
	for i in 2: shadow.append(_blob(0.45 if i == 0 else 1.15))
	msg = Label3D.new(); msg.font_size = 64; msg.pixel_size = 0.0011; msg.outline_size = 18; msg.no_depth_test = true; msg.render_priority = 10
	msg.modulate = Color(1, 0.86, 0.45); msg.width = 900; msg.autowrap_mode = TextServer.AUTOWRAP_WORD; msg.visible = false; add_child(msg)
	await _stage(0.6, "WAKING HIM UP")
	monster = Monster.new(); add_child(monster); monster.setup(self)
	debug = DebugOverlay.new(); add_child(debug); debug.setup(self)
	for i in 3: await get_tree().physics_frame
	monster.build_nav()
	await _stage(0.8, "TURNING THE LIGHTS ON")
	audio.ambience()
	audio.loop3d("belt", factory, Vector3(0, 0.8, 0), -7.0, 14.0); audio.loop3d("buzz", factory, Vector3(3.6, 5, -3.2), -9.0, 9.0)
	voice.start()
	new_round()
	for i in 12: await get_tree().process_frame # the world draws behind the loading screen, so shaders compile now and not mid-chase
	loading.step(1.0, "SLAP THE FLOOR TO MOVE. SQUEEZE TO GRAB.")
	while loading.time < 3.0 or (rig.vr and not rig.tracking()):
		if rig.vr and not rig.tracking(): loading.status.text = "PUT THE HEADSET ON"
		await get_tree().process_frame
	new_round()
	loading.fade_out()
	ready_to_play = true
	get_tree().create_timer(0.8).timeout.connect(func(): if not started: _welcome())

func _stage(p: float, text: String) -> void:
	loading.step(p, text)
	for i in 2: await get_tree().process_frame

func _start_xr() -> void:
	var xr := XRServer.find_interface("OpenXR")
	if xr and xr.is_initialized():
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		get_viewport().use_xr = true
		xr.render_target_size_multiplier = 1.0
		if xr.has_signal("session_begun"): xr.session_begun.connect(func():
			var rates: Array = xr.get_available_display_refresh_rates()
			if rates.has(72.0): xr.set_display_refresh_rate(72.0))

func _blob(r: float) -> MeshInstance3D: # soft fake shadow: far cheaper than real shadows
	var m := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2.ONE * r * 2.0; q.orientation = PlaneMesh.FACE_Y
	var g := GradientTexture2D.new(); var c := Gradient.new(); c.colors = PackedColorArray([Color(0, 0, 0, 0.62), Color(0, 0, 0, 0)]); g.gradient = c
	g.fill = GradientTexture2D.FILL_RADIAL; g.fill_from = Vector2(0.5, 0.5); g.fill_to = Vector2(0.5, 0.0); g.width = 64; g.height = 64
	var s := StandardMaterial3D.new(); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.albedo_texture = g
	m.mesh = q; m.material_override = s; add_child(m); return m

func new_round() -> void:
	for l in loose(): l.queue_free()
	over = false; over_t = 0.0; result = ""; time_left = Tuning.ROUND_TIME
	for l in loot(): l.queue_free()
	for d in DUCKS: Loot.new().setup(self, d, Tuning.DUCK_COINS)
	for d in BIG_DUCKS: Loot.new().setup(self, d, Tuning.BIG_DUCK_COINS)
	started = false; inside_time = 0.0; step = 0; room.reset()
	player.reset(SPAWN, 0.0)
	monster.reset(Vector3(10.0, 0, -4.6))
	spawn_arm("yellow", Vector3(-2.6, 1.6, 3.2)); spawn_arm("blue", Vector3(10.6, 3.4, 7.2)) # spares
	spawn_arm("pink", Vector3(-6.6, 0.75, 13.4))
	if ready_to_play: _welcome()

func _welcome() -> void: say("SHIFT %d\nYOU'RE SAFE IN HERE.\nTAKE YOUR TIME." % shift, 5.0)

func start_arms() -> int: return mini(1 + shift, 5)

## The red handle was pulled: the door opens and the round really starts.
func begin() -> void:
	if started or over: return
	started = true; time_left = Tuning.ROUND_TIME; step = 3; room.open()
	audio.play("bang", Vector3(-11.1, 1.5, 9.5), 4.0); say("HE'S ASLEEP. SNEAK UP, YOINK HIS ARMS.\nGOLD DUCKS = COINS.", 5.0)

func on_practice() -> void:
	step = maxi(step, 2); say("YOINK! JUST LIKE THAT.", 2.5)

func save() -> void:
	if rig.scripted: return
	var c := ConfigFile.new(); c.set_value("you", "shift", shift); c.set_value("you", "best", best); c.set_value("you", "coins", shop.coins); c.set_value("you", "color", player.tint); c.save("user://progress.cfg")

func loose() -> Array: return get_children().filter(func(c): return c is LooseArm and not c.is_queued_for_deletion())
func loot() -> Array: return get_children().filter(func(c): return c is Loot and not c.is_queued_for_deletion())
func spawn_arm(c: String, at: Vector3, rotten := false, vel := Vector3.ZERO) -> LooseArm: return LooseArm.new().setup(self, Arm.new(c, rotten), at, vel)
func say(s: String, sec := 2.0) -> void: msg.text = s; msg_t = sec
func noise(at: Vector3, loud: float) -> void: if monster and not over: monster.hear(at, loud)

func monster_catch() -> void:
	var have: Array = [0, 1].filter(func(i): return player.arms[i] != null)
	var away := player.global_position - monster.global_position; away.y = 0
	if have.is_empty(): lose("NO ARMS LEFT. HE KEEPS YOU."); return
	var i: int = have.pick_random()
	var a := player.detach(i)
	var slot := monster.wear(a)
	if slot < 0: LooseArm.new().setup(self, a, player.shoulder(i), Vector3.UP * 3.0, i)
	else: voice.speak_from(monster.stolen_vis[slot].hand)
	audio.play("yelp", player.global_position, 4.0)
	player.immune = Tuning.ESCAPE_TIME; player.knock(away.normalized() * 4.4 + Vector3.UP * 2.4, 0.25)
	say("HE YOINKED YOUR ARM!\nRUN!" if player.arm_count() > 0 else "NO ARMS! HOP ONTO A SPARE ONE!\n(TRIGGER / SPACE)", 3.0)

func yoink_from_monster(slot: int, hand: int) -> void:
	var a := monster.take(slot)
	audio.play("rip", player.hand_pos[hand], 5.0); rig.rumble(hand, 1.0, 0.3)
	player.hold(hand, LooseArm.new().setup(self, a, player.hand_pos[hand], Vector3.ZERO, slot % 2))
	var n := monster.arm_total()
	say("YOINK!\n%d TO GO" % n if n > 0 else "YOINK! HIS CHEST IS OPEN.\nGET THE HEART!", 2.6)

func on_attached(a: Arm) -> void: say("ROTTEN ARM: STRONGER.\nDON'T WEAR TWO." if a.rotten and player.rotten_count() == 1 else "CLUNK.", 2.0)
func on_spotted() -> void: say("HE SEES YOU", 1.2)
func on_turned() -> void: say("YOU'RE TURNING INTO HIM!\nGRIP YOUR OWN SHOULDER AND PULL!", 5.0)

func win() -> void:
	if over: return
	over = true; result = "win"; monster.set_state(Monster.S.DEAD); audio.play("win", player.global_position, 4.0); audio.play("shriek", monster.global_position, 4.0, 0.6)
	for i in monster.stolen.size(): monster._clear(i)
	var used := Tuning.ROUND_TIME - time_left; var record := best <= 0.0 or used < best
	if record: best = used
	shift += 1; shop.coins += Tuning.HEART_COINS; save()
	say("YOU GOT HIS HEART!\nTIME %d:%02d%s\n+%d COINS\nNEXT: SHIFT %d. HE GETS WORSE." % [int(used) / 60, int(used) % 60, "  NEW BEST" if record else "", Tuning.HEART_COINS, shift], 999.0)
func lose(why: String) -> void:
	if over: return
	over = true; result = "lose"; audio.play("lose", player.global_position, 4.0); say(why + "\nYOU LOSE", 999.0)

func _process(dt: float) -> void:
	if not ready_to_play: return
	var hb := rig.global_basis * rig.head.basis; var f := -hb.z
	msg_t -= dt; msg.visible = msg_t > 0.0
	var at := player.global_position + f * 1.25 + Vector3.UP * 0.12
	msg.global_position = at if not msg.visible or msg.global_position.distance_to(at) > 1.6 else msg.global_position.lerp(at, minf(1, 5 * dt))
	if msg.global_position.distance_to(player.global_position) > 0.1: msg.look_at(msg.global_position * 2.0 - player.global_position, Vector3.UP)
	for i in 2:
		var p := player.global_position if i == 0 else monster.global_position + Vector3.UP
		var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + Vector3.DOWN * 4.0, 1))
		shadow[i].visible = not r.is_empty()
		if not r.is_empty(): shadow[i].global_position = r.position + Vector3.UP * 0.03
	if over:
		over_t += dt
		if over_t > 1.5 and msg.text.find("AGAIN") < 0: msg.text += "\n\n" + ("HOLD B + Y TO PLAY AGAIN" if rig.vr else "PRESS R TO PLAY AGAIN")
	elif started:
		time_left -= dt
		if player.global_position.z < Tuning.SAFE_Z: inside_time += dt
		if time_left <= 0.0: lose("TIME'S UP. HE KEEPS THEM.")
	elif step == 0 and player.global_position.distance_to(SPAWN) > 1.4: step = 1
	# armless and hiding in the safe room: a spare arm drops in, so you are never stuck
	_rescue = _rescue + dt if player.arm_count() == 0 and player.global_position.z > 9.5 and not over and loose().filter(func(l): return l.global_position.z > 9.5).is_empty() else 0.0
	if _rescue > 2.0: _rescue = 0.0; spawn_arm("cyan", Vector3(-9.0, 2.2, 13.0))
	room.show_step(step)
	factory.board.text = "%d:%02d   ARMS LEFT: %d" % [int(maxf(time_left, 0)) / 60, int(maxf(time_left, 0)) % 60, monster.arm_total()]
	_hold = _hold + dt if rig.restart else 0.0
	if _hold > (0.8 if rig.vr else 0.0) and (over_t > 1.5 or not over): _hold = -99.0; new_round()
	if _hold < -1.0 and not rig.restart: _hold = 0.0
	_voice_noise -= dt
	if voice.raw > 0.75 and _voice_noise < 0.0: _voice_noise = 0.6; noise(player.global_position, 9.0) # he hears you scream
