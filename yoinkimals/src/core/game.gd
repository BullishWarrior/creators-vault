class_name GameManager extends Node3D
## Wires everything together. The rules of each game are in Modes.
var factory: Factory
var lobby: Lobby
var shop: Shop
var desk: Desk
var station: ColorStation
var modes: Modes
var settings := Settings.new()
var player: Player
var monster: Monster
var rig: InputRig
var audio: AudioManager
var voice: VoiceSystem
var debug: DebugOverlay
var over := false              ## this round has a result
var started := false           ## the clock is running
var result := ""
var inside_time := 0.0         ## seconds played this round
var msg: Label3D
var msg_t := 0.0
var ready_to_play := false
var loading: LoadingScreen
var shadow: Array[MeshInstance3D] = []
var _hold := 0.0
var _voice_noise := 0.0
var time_left: float:
	get: return modes.time_left
	set(v): modes.time_left = v

func _ready() -> void:
	settings.load_all()
	player = Player.new(); player.tint = Tuning.to_code(settings.cfg.get_value("you", "color", "940"))
	rig = InputRig.new(); add_child(rig)
	_start_xr()
	rig.setup(player)
	loading = LoadingScreen.new(); rig.camera.add_child(loading)
	await _stage(0.1, "BUILDING THE FACTORY")
	audio = AudioManager.new(); add_child(audio)
	voice = VoiceSystem.new(); add_child(voice)
	factory = Factory.new(); add_child(factory)
	modes = Modes.new(); add_child(modes); modes.setup(self); modes.him_next = settings.cfg.get_value("modes", "him_next", true)
	lobby = Lobby.new(); add_child(lobby); lobby.setup(self)
	shop = Shop.new(); add_child(shop); shop.setup(self)
	desk = Desk.new(); add_child(desk); desk.setup(self)
	station = ColorStation.new(); add_child(station); station.setup(self); station.set_digits(player.tint)
	settings.apply(self)
	await _stage(0.4, "SEWING YOUR ARMS ON")
	add_child(player); player.setup(self); player.rig = rig
	for i in 5: shadow.append(_blob(1.15 if i == 1 else 0.45))
	msg = Label3D.new(); msg.font_size = 56; msg.pixel_size = 0.0011; msg.outline_size = 18; msg.no_depth_test = true; msg.render_priority = 10
	msg.modulate = Color(1, 0.86, 0.45); msg.width = 900; msg.autowrap_mode = TextServer.AUTOWRAP_WORD; msg.visible = false; add_child(msg)
	await _stage(0.6, "WAKING HIM UP")
	monster = Monster.new(); add_child(monster); monster.setup(self)
	debug = DebugOverlay.new(); add_child(debug); debug.setup(self)
	for i in 3: await get_tree().physics_frame
	monster.build_nav(); modes.build_routes()
	await _stage(0.8, "TURNING THE LIGHTS ON")
	audio.ambience()
	audio.loop3d("belt", factory, Vector3(0, 0.8, 0), -7.0, 14.0); audio.loop3d("buzz", factory, Vector3(3.6, 5, -3.2), -9.0, 9.0)
	voice.start()
	modes.enter(Modes.M.LOBBY); show_area("all")
	for i in 12: await get_tree().process_frame # the world draws behind the loading screen, so shaders compile now and not mid-chase
	loading.step(1.0, "LEFT STICK WALKS. SLAP THE FLOOR TO FLY. SQUEEZE TO GRAB.")
	while loading.time < 3.0 or (rig.vr and not rig.tracking()):
		if rig.vr and not rig.tracking(): loading.status.text = "PUT THE HEADSET ON"
		await get_tree().process_frame
	modes.enter(Modes.M.LOBBY)
	loading.fade_out()
	ready_to_play = true
	get_tree().create_timer(0.8).timeout.connect(func(): if modes.mode == Modes.M.LOBBY and msg_t <= 0.0: say("PICK A GAME.\nPULL AN ARM OFF A PEDESTAL.", 5.0))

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

func show_area(a: String) -> void:
	factory.show_area(a)
	for n in [lobby, shop, desk, station]: n.visible = a in ["lobby", "all"]

func save() -> void:
	settings.cfg.set_value("you", "color", player.tint); settings.save()

func loose() -> Array: return get_children().filter(func(c): return c is LooseArm and not c.is_queued_for_deletion())
func loot() -> Array: return get_children().filter(func(c): return c is Loot and not c.is_queued_for_deletion())
func spawn_arm(c: String, at: Vector3, rotten := false, vel := Vector3.ZERO) -> LooseArm: return LooseArm.new().setup(self, Arm.new(c, rotten), at, vel)
func say(s: String, sec := 2.0) -> void: msg.text = s; msg_t = sec
func noise(at: Vector3, loud: float) -> void: if monster and not over: monster.hear(at, loud)

## HE caught you.
func monster_catch() -> void:
	var have: Array = [0, 1].filter(func(i): return player.arms[i] != null)
	var away := player.global_position - monster.global_position; away.y = 0
	if have.is_empty(): modes.finish("lose", "NO ARMS LEFT. HE KEEPS YOU"); return
	var i: int = have.pick_random()
	var a := player.detach(i)
	var slot := monster.wear(a)
	if slot < 0: LooseArm.new().setup(self, a, player.shoulder(i), Vector3.UP * 3.0, i)
	else: voice.speak_from(monster.stolen_vis[slot].hand)
	audio.play("yelp", player.global_position, 4.0)
	player.immune = Tuning.ESCAPE_TIME; player.knock(away.normalized() * 4.4 + Vector3.UP * 2.4, 0.25)
	say("HE YOINKED YOUR ARM!\nRUN!", 3.0)

func yoink_from_monster(slot: int, hand: int) -> void:
	var a := monster.take(slot)
	audio.play("rip", player.hand_pos[hand], 5.0); rig.rumble(hand, 1.0, 0.3)
	player.hold(hand, LooseArm.new().setup(self, a, player.hand_pos[hand], Vector3.ZERO, slot % 2))
	var n := monster.arm_total()
	say("YOINK!\n%d TO GO" % n if n > 0 else "YOINK! HIS CHEST IS OPEN.\nGET THE HEART!", 2.6)

func yoink_from_bot(b: Bot, slot: int, hand: int) -> void:
	var a := b.take(slot); rig.rumble(hand, 1.0, 0.3)
	var l := LooseArm.new().setup(self, a, player.hand_pos[hand], Vector3.ZERO, slot); player.hold(hand, l)
	if modes.mode == Modes.M.HIM: l.life = 5.0
	say("YOINK!" + ("" if b.arm_count() > 0 else "\n%s HAS NO ARMS!" % b.nick), 1.6)

## A pedestal arm or the practice dummy's arm came off in your hand.
func yoink_post(i: int, hand: int) -> void:
	audio.play("rip", player.hand_pos[hand], 5.0); rig.rumble(hand, 1.0, 0.3)
	player.hold(hand, LooseArm.new().setup(self, lobby.take(i), player.hand_pos[hand], Vector3.ZERO, 1))
	if i < 3: modes.pick(i)
	else: say("YOINK! JUST LIKE THAT.\nNOW PICK A GAME.", 3.0)

func on_attached(_a: Arm) -> void: if modes.phase == Modes.P.PLAY: say("CLUNK. GOT AN ARM.", 1.4)
func on_spotted() -> void: say("HE SEES YOU", 1.2)

func win() -> void:
	if over: return
	monster.set_state(Monster.S.DEAD); audio.play("shriek", monster.global_position, 4.0, 0.6)
	for i in monster.stolen.size(): monster._clear(i)
	modes.finish("win", "YOU PULLED OUT HIS HEART")

func _process(dt: float) -> void:
	if not ready_to_play: return
	var hb := rig.global_basis * rig.head.basis; var f := -hb.z; var k := player.k
	msg_t -= dt; msg.visible = msg_t > 0.0; msg.pixel_size = 0.0011 * k
	var at := player.global_position + (f * 1.25 + Vector3.DOWN * 0.3) * k
	msg.global_position = at if not msg.visible or msg.global_position.distance_to(at) > 1.6 * k else msg.global_position.lerp(at, minf(1, 5 * dt))
	if msg.global_position.distance_to(player.global_position) > 0.1: msg.look_at(msg.global_position * 2.0 - player.global_position, Vector3.UP)
	for i in 5:
		var on := i == 0 or i == 1 and monster.visible or i > 1 and i - 2 < modes.bots.size() and not modes.bots[i - 2].is_out()
		shadow[i].visible = on
		if not on: continue
		var p := player.global_position if i == 0 else monster.global_position + Vector3.UP if i == 1 else modes.bots[i - 2].global_position
		var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + Vector3.DOWN * 5.0, 1))
		shadow[i].visible = not r.is_empty()
		if not r.is_empty(): shadow[i].global_position = r.position + Vector3.UP * 0.03
	factory.board.text = modes.clock.text if started else ""
	_hold = _hold + dt if rig.restart else 0.0
	if _hold > (0.8 if rig.vr else 0.0): _hold = -99.0; modes.start(Modes.M.LOBBY)
	if _hold < -1.0 and not rig.restart: _hold = 0.0
	_voice_noise -= dt
	if voice.raw > 0.75 and _voice_noise < 0.0: _voice_noise = 0.6; noise(player.global_position, 9.0) # he hears you scream
