class_name Desk extends Node3D
## The settings screen on the east wall. Page buttons on top, three rows below: < value >. Light taps, one touch = one press.
const C := Vector3(-1.24, 0.67, 13.4)
const PAGES := {"MOVE": [["walk", "STICK WALKING"], ["turn", "TURNING"], ["jumps", "BIG JUMPS"]], "HANDS": [["hands", "MY HANDS"], ["buzz", "BUZZ"]], "SOUND": [["volume", "VOLUME"], ["mic", "MY MIC"]], "GAME": [["him", "HIS SPEED"], ["spooky", "SPOOKY NOISE"], ["reset", "ALL NORMAL"]]}
const WORDS := {"turn": ["OFF", "SNAP 30", "SNAP 45", "SNAP 90", "SMOOTH"], "hands": ["LOWER 3", "LOWER 2", "LOWER 1", "NORMAL", "HIGHER 1", "HIGHER 2", "HIGHER 3"], "him": ["SLOW", "NORMAL", "FAST"]}
const ROWS := [0.07, -0.11, -0.29]
const ZONE := 0.065
var game: GameManager
var page := "MOVE"
var btn := {}                 ## id -> {node, u, v, press}
var name_l: Array[Label3D] = []
var val_l: Array[Label3D] = []
var tab_l := {}
var armed := [false, false]
var cool := 0.0
var sure := 0.0
var done := 0.0

func setup(g: GameManager) -> void:
	game = g
	transform = Transform3D(Basis(Vector3(0, 0, 1), Vector3(0.2588, 0.9659, 0), Vector3(-0.9659, 0.2588, 0)), C + Vector3(-0.9659, 0.2588, 0) * 0.03)
	var mat := Assets.material("character"); mat.set_shader_parameter("probe", Vector3(0.75, 0.68, 0.55))
	var add := func(id: String, u: float, v: float, t: String):
		var n := Node3D.new(); add_child(n); n.position = Vector3(u, v, 0); n.scale = Vector3.ONE * 0.6; Assets.part(n, "button", mat); btn[id] = {"node": n, "u": u, "v": v, "press": 0.0}
		if t != "": var l := _label(t, Vector3(0, 0, 0.054), 150, Color(0.05, 0.1, 0.05)); l.reparent(n, false); l.position = Vector3(0, 0, 0.054)
	var i := 0
	for p in PAGES: var u := -0.33 + 0.22 * i; add.call(p, u, 0.24, ""); tab_l[p] = _label(p, Vector3(u, 0.345, 0.004), 50, Color.WHITE); i += 1
	for r in 3:
		add.call("%d-" % r, -0.36, ROWS[r], "<"); add.call("%d+" % r, 0.36, ROWS[r], ">")
		name_l.append(_label("", Vector3(0, ROWS[r] + 0.05, 0.004), 42, Color(0.7, 0.85, 0.85))); val_l.append(_label("", Vector3(0, ROWS[r] - 0.015, 0.004), 72, Color.WHITE))
	_label("SOLO GAME. NO ONLINE YET.", Vector3(0, -0.39, 0.004), 34, Color(0.6, 0.7, 0.7))
	var s := _label("SETTINGS", Vector3(0, 0.55, -0.1), 130, Color(1, 0.86, 0.45)); s.position = Vector3(0, 0.52, 0.0)
	show_page()

func _label(t: String, at: Vector3, size: int, c: Color) -> Label3D:
	var l := Label3D.new(); l.text = t; l.font_size = size; l.pixel_size = 0.001; l.outline_size = 0; l.modulate = c; l.position = at; add_child(l); return l

func word(k: String) -> String:
	if k == "reset": return "DONE!" if done > 0.0 else "SURE? TAP >" if sure > 0.0 else "TAP > TWICE"
	var v: int = game.settings.v[k]
	if WORDS.has(k): return WORDS[k][v]
	if k == "volume": return str(v)
	if k == "mic" and v == 1 and OS.get_name() == "Android" and not OS.get_granted_permissions().has("android.permission.RECORD_AUDIO"): return "NOT ALLOWED"
	return "ON" if v == 1 else "OFF"

func show_page() -> void:
	for p in tab_l: tab_l[p].modulate = Color(1, 0.82, 0.25) if p == page else Color(0.75, 0.78, 0.78)
	for r in 3:
		var on: bool = r < PAGES[page].size(); name_l[r].text = PAGES[page][r][1] if on else ""; val_l[r].text = word(PAGES[page][r][0]) if on else ""
		btn["%d-" % r].node.visible = on and PAGES[page][r][0] != "reset"; btn["%d+" % r].node.visible = on

func press(id: String) -> void:
	btn[id].press = 1.0; cool = 0.2; var ok := true
	if PAGES.has(id): page = id
	else:
		var k: String = PAGES[page][int(id[0])][0]; var up := id[1] == "+"
		if k == "reset":
			if not up: return
			if sure > 0.0: game.settings.reset(); sure = 0.0; done = 2.0
			else: sure = 3.0
		elif Settings.TOP[k] == 1: game.settings.v[k] = 1 - game.settings.v[k]
		else: var v: int = game.settings.v[k]; var w := clampi(v + (1 if up else -1), 0, Settings.TOP[k]); ok = v != w; game.settings.v[k] = w
		game.settings.apply(game); game.settings.save()
	game.audio.play("snap" if ok else "pat", global_position, -6.0, 1.2); show_page()

func _process(dt: float) -> void:
	if not visible: return
	cool -= dt
	if sure > 0.0: sure -= dt; if sure <= 0.0: show_page()
	if done > 0.0: done -= dt; if done <= 0.0: show_page()
	for id in btn: var b: Dictionary = btn[id]; b.press = move_toward(b.press, 0.0, dt * 5.0); b.node.position.z = -0.02 * b.press
	for h in 2:
		if game.player.arms[h] == null: continue
		var q := global_transform.affine_inverse() * game.player.hand_pos[h]
		if q.z > 0.09 or absf(q.x) > 0.6 or absf(q.y) > 0.6: armed[h] = true
		elif armed[h] and q.z <= 0.075:
			armed[h] = false
			if cool > 0.0: continue
			for id in btn:
				if btn[id].node.visible and absf(q.x - btn[id].u) <= ZONE and absf(q.y - btn[id].v) <= ZONE: press(id); game.rig.rumble(h, 0.4, 0.05); break
