class_name DebugOverlay extends CanvasLayer
## F1 debug panel, F3 performance. In VR: click the left stick for the performance readout.
var game: GameManager
var perf: Label
var panel: PanelContainer
var perf3d: Label3D
var help: Label
var _was := false
var ranges: Array[MeshInstance3D] = []

func setup(g: GameManager) -> void:
	game = g
	perf = Label.new(); perf.position = Vector2(12, 8); perf.visible = false; add_child(perf)
	help = Label.new(); help.position = Vector2(12, 560); help.modulate = Color(1, 1, 1, 0.8)
	help.text = "CLICK to start    MOUSE look    WASD push along    SPACE jump / hop\nHOLD LEFT or RIGHT MOUSE: grab with that hand    E: pull / bring arm to shoulder    F: throw\nR back to lobby    V fake voice    F1 debug    F3 stats    H hide this"
	help.visible = not g.rig.vr; add_child(help)
	perf3d = Label3D.new(); perf3d.font_size = 40; perf3d.pixel_size = 0.0008; perf3d.visible = false; perf3d.no_depth_test = true; g.rig.camera.add_child(perf3d); perf3d.position = Vector3(-0.25, 0.22, -0.9)
	panel = PanelContainer.new(); panel.position = Vector2(1000, 12); panel.visible = false; add_child(panel)
	var v := VBoxContainer.new(); panel.add_child(v)
	var b := func(t: String, f: Callable): var q := Button.new(); q.text = t; q.focus_mode = Control.FOCUS_NONE; q.pressed.connect(f); v.add_child(q)
	b.call("Lobby", func(): g.modes.start(Modes.M.LOBBY))
	b.call("Be HIM", func(): g.modes.start(Modes.M.HIM))
	b.call("He hunts you", func(): g.modes.start(Modes.M.HUNT))
	b.call("Arm fight", func(): g.modes.start(Modes.M.FIGHT))
	b.call("Don't drop", func(): g.modes.start(Modes.M.DROP))
	b.call("Spawn arm", func(): g.spawn_arm(Tuning.COLORS.keys().pick_random(), front(1.0)))
	b.call("Spawn rotten arm", func(): g.spawn_arm("white", front(1.0), true))
	b.call("Detach left arm", func(): detach(0))
	b.call("Detach right arm", func(): detach(1))
	b.call("Restore both arms", func(): for i in 2: g.player.set_arm(i, Arm.new(g.player.tint, false, true)))
	b.call("Monster to me", func(): g.monster.global_position = Vector3(front(3.0).x, 0, front(3.0).z))
	b.call("Toggle monster AI", func(): g.monster.ai = not g.monster.ai; g.say("AI " + ("ON" if g.monster.ai else "OFF"), 1.0))
	b.call("Strip his arms", func(): for i in g.monster.stolen.size(): g.monster._clear(i))
	b.call("Show ranges", show_ranges)
	b.call("Show collision", show_collision)
	b.call("Test voice", func(): g.voice.fake = 0.0 if g.voice.fake > 0 else 0.8)

func front(d: float) -> Vector3: return game.player.global_position - (game.rig.global_basis * game.rig.head.basis).z * d
func detach(i: int) -> void:
	if game.player.arms[i]: LooseArm.new().setup(game, game.player.detach(i), game.player.shoulder(i), Vector3.UP * 2.0, i)

var _col: Array[Node] = []
func show_collision() -> void:
	if _col.size() > 0:
		for c in _col: if is_instance_valid(c): c.queue_free()
		_col.clear(); return
	for c in game.find_children("*", "CollisionShape3D", true, false):
		var m := MeshInstance3D.new(); m.mesh = c.shape.get_debug_mesh(); c.add_child(m); _col.append(m)

func show_ranges() -> void:
	if ranges.size() > 0:
		for r in ranges: r.queue_free()
		ranges.clear(); return
	for d in [[Tuning.SIGHT, Color.YELLOW], [game.monster.reach(), Color.RED], [Tuning.SMELL, Color.ORANGE]]:
		var m := MeshInstance3D.new(); var t := TorusMesh.new(); t.outer_radius = d[0]; t.inner_radius = d[0] - 0.05
		var s := StandardMaterial3D.new(); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.albedo_color = d[1]
		m.mesh = t; m.material_override = s; game.monster.add_child(m); m.position.y = 0.05; ranges.append(m)

func _unhandled_key_input(e: InputEvent) -> void:
	if not e.pressed or e.echo: return
	match e.physical_keycode:
		KEY_F1: panel.visible = not panel.visible; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if panel.visible else Input.MOUSE_MODE_CAPTURED
		KEY_F3: perf.visible = not perf.visible
		KEY_H: help.visible = not help.visible

func text() -> String:
	return "%d FPS  %.1f ms\nDRAWS %d  TRIS %dk\nPHYSICS OBJECTS %d\nHIM: %s  reach %.2f\nMIC %s %.2f" % [Engine.get_frames_per_second(), Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0 + Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000, Performance.get_monitor(Performance.PHYSICS_3D_ACTIVE_OBJECTS), Monster.NAMES[game.monster.state], game.monster.reach(), "ON" if game.voice.active else "OFF", game.voice.level]

func _process(_dt: float) -> void:
	if not game.rig.vr and not game.rig.scripted: game.voice.fake = 0.9 * absf(sin(Time.get_ticks_msec() * 0.012)) if Input.is_physical_key_pressed(KEY_V) else (0.0 if not panel.visible else game.voice.fake)
	if game.rig.vr:
		var c: bool = game.rig.ctl[0].is_button_pressed("primary_click")
		if c and not _was: perf3d.visible = not perf3d.visible
		_was = c
		if perf3d.visible: perf3d.text = text()
	if perf.visible: perf.text = text()
