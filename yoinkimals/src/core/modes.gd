class_name Modes extends Node
## The games you start from the pedestals: what the goal is, the clock, the last chance, who won, and the way back to the lobby.
enum M {LOBBY, HUNT, FIGHT, DROP, HIM}
enum P {LOBBY, READY, PLAY, DONE}
const GOAL := {M.LOBBY: "", M.HUNT: "KEEP AN ARM", M.FIGHT: "BE THE LAST WITH AN ARM", M.DROP: "TOUCH THE GREEN LAMP", M.HIM: "TAKE ALL 6 ARMS"}
const TIP := {M.HUNT: "HE WANTS YOUR ARMS. RUN!\nOR RIP HIS OFF FOR HIS HEART", M.FIGHT: "GRIP THEIR ARMS AND PULL", M.DROP: "DON'T TOUCH THE FLOOR", M.HIM: "YOU ARE HIM. GRIP THEIR ARMS AND PULL"}
const TIME := {M.LOBBY: 0.0, M.HUNT: Tuning.HUNT_TIME, M.FIGHT: Tuning.FIGHT_TIME, M.DROP: Tuning.DROP_TIME, M.HIM: Tuning.HIM_TIME}
const AREA := {M.LOBBY: "lobby", M.HUNT: "hall", M.FIGHT: "pit", M.DROP: "cross", M.HIM: "hall"}
const SPAWN := {M.LOBBY: Vector3(-6.0, 0.85, 16.9), M.HUNT: Vector3(-9.0, 0.85, 5.6), M.FIGHT: Vector3(40.0, 2.25, 5.9), M.DROP: Vector3(69.0, 2.35, 13.6), M.HIM: Vector3(10.2, 1.5, -3.1)}
const YAW := {M.LOBBY: 0.0, M.HUNT: -0.8, M.FIGHT: 0.0, M.DROP: 0.0, M.HIM: PI / 2}
const CREW := [["BOBO", "149"], ["MIMI", "946"], ["TOTO", "970"]]
const LAMP := Vector3(70, 3.34, -13.6)
var game: GameManager
var mode := M.LOBBY
var phase := P.LOBBY
var t := 0.0                    ## seconds in this phase
var time_left := 0.0
var ring := 0.0                 ## last chance: seconds left to touch an arm
var rings := 0
var home := SPAWN[M.LOBBY] as Vector3
var bots: Array[Bot] = []
var robber: Bot = null          ## the one bot allowed to go for you right now
var rob_cool := 0.0
var places := 0
var him_next := true            ## pedestal 1 takes turns: you are HIM, then he hunts you
var last := {}                  ## pedestal -> how your last round ended
var routes := {}
var sniff := 0.0
var clock: Label3D
var arrow: Label3D
var fade: MeshInstance3D
var _black := 0.0
var _to := -1                   ## mode waiting for the screen to go black
var _beep := 0

func setup(g: GameManager) -> void:
	game = g
	clock = _label(74, Color(1, 0.95, 0.8)); arrow = _label(150, Color(0.5, 1.0, 0.4)); arrow.text = "v"; arrow.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	fade = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(3, 3); fade.mesh = q; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = Color(0, 0, 0, 0); m.no_depth_test = true; m.render_priority = 90; fade.material_override = m; g.rig.camera.add_child(fade); fade.position.z = -0.4; fade.visible = false

func _label(size: int, c: Color) -> Label3D:
	var l := Label3D.new(); l.font_size = size; l.pixel_size = 0.0011; l.outline_size = 20; l.no_depth_test = true; l.render_priority = 9; l.modulate = c; l.visible = false; add_child(l); return l

## Route maps are found once, behind the loading screen.
func build_routes() -> void:
	var sp := game.get_world_3d().direct_space_state
	var h := Routes.new(sp); h.fill(Vector3(-11.6, 0, -8), Vector3(11.8, 0, 8), 2.1)
	for p in [Vector3(-11.2, 2.83, -3.6), Vector3(-11.2, 2.83, -1.8), Vector3(-11.2, 2.83, 0), Vector3(-11.2, 2.83, 1.8), Vector3(-11.6, 1.2, 3.75), Vector3(-10.4, 0.9, 3.55), Vector3(-9.0, 2.95, 0), Vector3(-7.0, 3.1, 0), Vector3(-5.0, 3.25, 0), Vector3(-3.0, 3.4, 0), Vector3(-1.25, 3.53, 0), Vector3(0, 3.74, 0), Vector3(1.25, 3.53, 0.4), Vector3(3.2, 3.35, 2.56), Vector3(5.0, 3.26, 4.05), Vector3(6.8, 3.12, 5.56), Vector3(8.9, 2.83, 7.3), Vector3(10.6, 2.83, 7.0), Vector3(12.0, 2.83, 6.2), Vector3(7.2, 0.84, 8.15), Vector3(7.25, 1.55, 8.1), Vector3(5.9, 1.1, 7.7), Vector3(5.5, 1.83, 7.9), Vector3(-4.6, 0.8, 6.3)]: h.add(p)
	h.build(); routes["hall"] = h
	var pit := Routes.new(sp); pit.fill(Vector3(33.8, 0, -6.2), Vector3(46.2, 0, 6.2), 2.0)
	for p in [Vector3(39.1, 1, -0.8), Vector3(40.9, 1, 0.8), Vector3(36.3, 1.1, -2.4), Vector3(43.7, 1.1, -2.4), Vector3(36.3, 1.1, 2.4), Vector3(43.7, 1.1, 2.4)]: pit.add(p)
	for z in [-2.3, 0.0, 2.3]: for x in [33.7, 46.3]: pit.add(Vector3(x, 1.4, z))
	for x in [36.8, 39.0, 41.0, 43.2]: pit.add(Vector3(x, 1.4, 5.9))
	for x in [35.8, 37.9, 40.0, 42.1, 44.2]: pit.add(Vector3(x, 2.8, -5.9))
	for z in [-1.7, 1.7]:
		var prev := -1
		for x in [36.0, 38.0, 40.0, 42.0, 44.0]:
			var i := pit.add(Vector3(x, 3.6, z), true); if prev >= 0: pit.force(prev, i)
			prev = i
	var a := pit.add(Vector3(40, 0, -4.1)); var b := pit.add(Vector3(40, 2.8, -5.3)); pit.force(a, b)
	pit.build(); routes["pit"] = pit
	var c := Routes.new(sp); for x in [67.5, 69.0, 71.0, 72.6]: c.add(Vector3(x, 1.5, 13.6)); c.add(Vector3(x, 1.5, 11.9) if x < 72 else Vector3(72.3, 2.0, 11.9))
	for q in game.factory.data.hop: c.add(Vector3(q[0], q[4], q[1] + 0.6)); c.add(Vector3(q[0], q[4], q[1] - 0.6))
	c.add(Vector3(72.3, 1.7, 0)); c.add(Vector3(69.0, 2.5, -12.2)); c.add(Vector3(70.6, 2.5, -12.6))
	c.build(); routes["cross"] = c

## Pedestal 1 is one or the other, in turns.
func pick(ped: int) -> void: start([M.HIM if him_next else M.HUNT, M.FIGHT, M.DROP][ped])

func start(m: M) -> void: # fades to black, then the new place
	if _to >= 0: return
	_to = m; game.audio.play("musicbox" if m != M.LOBBY else "snap", game.player.global_position, -4.0, 1.6)

func enter(m: M) -> void:
	for l in game.loose() + game.loot(): l.queue_free()
	for b in bots: b.queue_free()
	bots.clear(); robber = null; rob_cool = Tuning.PEACE; places = 0; ring = 0.0; rings = 0; sniff = Tuning.SNIFF_EVERY; _beep = 0
	mode = m; phase = P.LOBBY if m == M.LOBBY else P.READY; t = 0.0; time_left = TIME[m]; home = SPAWN[m]
	game.over = false; game.result = ""; game.inside_time = 0.0; game.msg_t = 0.0
	game.show_area(AREA[m])
	game.player.set_size(Tuning.HIM_SCALE if m == M.HIM else 1.0); game.player.reset(home, YAW[m]); clock.visible = false; clock.text = ""; arrow.visible = false
	game.monster.park()
	match m:
		M.LOBBY: game.lobby.reset(); game.spawn_arm("pink", Vector3(-2.0, 0.75, 17.8))
		M.HUNT:
			game.monster.reset(Vector3(10.0, 0, -4.6))
			for q in [["yellow", Vector3(-2.6, 1.6, 3.2)], ["blue", Vector3(4.5, 0.4, -5.6)], ["cyan", Vector3(-6.4, 0.4, 6.6)]]: game.spawn_arm(q[0], q[1])
		M.FIGHT: _crew([Vector3(33.7, 1.4, 0), Vector3(40, 2.8, -5.9), Vector3(46.3, 1.4, 0)], "fight", [-PI / 2, PI, PI / 2])
		M.DROP: game.factory.wall_z = 16.2; _crew([Vector3(67.5, 1.5, 13.6), Vector3(71.0, 1.5, 13.6), Vector3(72.6, 1.5, 13.6)], "race", [0.0, 0.0, 0.0])
		M.HIM: _crew([Vector3(-9.0, 0, 5.4), Vector3(-6.0, 0, 2.6), Vector3(-9.6, 0, -4.4)], "flee", [-1.0, -1.3, -1.6])
	if phase == P.READY: game.say(TIP[m], 4.5)

func _crew(at: Array, job: String, yaws: Array) -> void:
	for i in 3:
		var b := Bot.new().setup(game, routes[AREA[mode]], CREW[i][0], CREW[i][1], at[i], job); b.yaw = yaws[i]; b.lane = [-0.6, 0.0, 0.6][i]; bots.append(b)
		if Tuning.to_code(game.player.tint) == CREW[i][1]: b.recolor("162")

func others(me) -> Array:
	var o: Array = [game.player]; o.append_array(bots); return o.filter(func(q): return q != me and not (q is Bot and q.is_out()))
func may_rob_player() -> bool: return robber == null and rob_cool <= 0.0
func release(b: Bot) -> void: if robber == b: robber = null; rob_cool = Tuning.ATTACK_GAP

func bot_yoink(b: Bot, who) -> void:
	if who is Bot:
		var have: Array = [0, 1].filter(func(i): return who.arms[i] != null); b.gain(who.take(have.pick_random())); return
	var p: Player = who; var mine: Array = [0, 1].filter(func(i): return p.arms[i] != null)
	b.gain(p.detach(mine.pick_random())); p.immune = Tuning.ESCAPE_TIME; game.audio.play("yelp", p.global_position, 2.0)
	game.say("%s YOINKED YOUR ARM!" % b.nick, 2.0)

func finished(_b: Bot) -> int: places += 1; return places

func finish(r: String, why: String) -> void:
	if phase == P.DONE or phase == P.LOBBY: return
	phase = P.DONE; t = 0.0; ring = 0.0; game.over = true; game.result = r; clock.visible = false; arrow.visible = false
	var used: float = TIME[mode] - time_left; var ped: int = {M.HUNT: 0, M.HIM: 0, M.FIGHT: 1, M.DROP: 2}[mode]
	var c: ConfigFile = game.settings.cfg; var key: String = M.keys()[mode].to_lower(); var note := ""
	if r == "win":
		c.set_value("modes", key + "_wins", int(c.get_value("modes", key + "_wins", 0)) + 1)
		if mode in [M.DROP, M.HIM]:
			var best: float = c.get_value("modes", key + "_best", 0.0)
			if best <= 0.0 or used < best: c.set_value("modes", key + "_best", used); note = "\nNEW BEST"
			note = "\n%.1f SECONDS" % used + note
	if ped == 0: him_next = mode == M.HUNT; c.set_value("modes", "him_next", him_next)
	last[ped] = {"win": "YOU WON", "lose": "YOU LOST", "draw": "DRAW"}[r]
	game.save(); game.audio.play("win" if r == "win" else "lose", game.player.global_position, 4.0)
	game.say(why + note + "\n" + last[ped] + "!", 6.0)

## What the pedestal boards say: [title, rule, status].
func board(ped: int) -> Array:
	var c: ConfigFile = game.settings.cfg; var s: String = last.get(ped, "PULL THE ARM TO PLAY")
	match ped:
		0: return ["BE HIM", "YOU: TAKE ALL 6 ARMS\nIN 2 MINUTES" if him_next else "HIS TURN: KEEP AN ARM\nFOR 2 MINUTES", s, _wins(c, "him") + _wins(c, "hunt")]
		1: return ["ARM FIGHT", "BE THE LAST\nWITH AN ARM", s, _wins(c, "fight")]
	return ["DON'T DROP", "REACH THE GREEN LAMP\nDON'T TOUCH THE FLOOR", s, _wins(c, "drop")]
func _wins(c: ConfigFile, k: String) -> int: return int(c.get_value("modes", k + "_wins", 0))

func _process(dt: float) -> void:
	if not game.ready_to_play: return
	_black = move_toward(_black, 1.0 if _to >= 0 else 0.0, dt * 4.0); fade.visible = _black > 0.0; fade.material_override.albedo_color.a = _black
	if _to >= 0 and _black >= 1.0: var m := _to; _to = -1; enter(m)
	t += dt
	match phase:
		P.READY:
			var n := ceili(3.0 - t); if n != _beep: _beep = n; game.audio.play("snap", game.player.global_position, -6.0, 1.0 + 0.15 * (3 - n))
			_show("%s\nSTARTS IN %d" % [GOAL[mode], maxi(n, 1)]); arrow.visible = false
			if mode == M.HUNT: _point(game.monster.global_position, 2.7, "HIM\nv")
			if mode == M.DROP: _point(LAMP, 0.65)
			if t >= 3.0: phase = P.PLAY; t = 0.0; game.audio.play("bang", game.player.global_position, -2.0, 1.4); game.started = true; if mode == M.HUNT: game.monster.ai = true
		P.PLAY: _play(dt)
		P.DONE: if t > 4.5 and _to < 0: start(M.LOBBY)
	game.started = phase == P.PLAY

func _play(dt: float) -> void:
	time_left -= dt; rob_cool -= dt; game.inside_time += dt
	if robber != null and (not is_instance_valid(robber) or robber.is_out()): robber = null
	var p := game.player; var n := p.arm_count(); var alive := bots.filter(func(b): return not b.is_out())
	_last_chance(dt, n)
	if phase != P.PLAY: return
	match mode:
		M.HUNT:
			sniff -= dt; if sniff <= 0.0: sniff = Tuning.SNIFF_EVERY; game.monster.sniff()
			if time_left <= 0.0: finish("win" if n > 0 else "lose", "YOU KEPT AN ARM" if n > 0 else "NO ARMS LEFT. HE KEEPS YOU")
			if t < 6.0 and ring <= 0.0: _point(game.monster.global_position, 2.7, "HIM\nv")
			_show("KEEP AN ARM: %s\nYOU HAVE %d%s" % [_clock(), n, "   HIS HEART IS OPEN!" if game.monster.heart_open() else "   HE HAS %d" % game.monster.arm_total()])
		M.FIGHT:
			for l in game.loose(): if l.life == INF: l.life = Tuning.ARM_LIFE
			if alive.is_empty() and n > 0: finish("win", "YOU'RE THE LAST WITH AN ARM"); return
			if time_left <= 0.0:
				if alive.is_empty(): finish("lose", "TIME'S UP. NOBODY HAS AN ARM"); return
				var top: Bot = alive[0]; for b in alive: if b.arm_count() > top.arm_count(): top = b
				var m := top.arm_count(); finish("win" if n > m else "draw" if n == m else "lose", "TIME'S UP. YOU HAVE %d, %s HAS %d" % [n, top.nick, m])
			else: _show("MOST ARMS WINS: %s\nYOU %d   %s" % [_clock(), n, "   ".join(bots.map(func(b): return "%s %s" % [b.nick, b.dots()]))])
		M.DROP:
			var w: float = game.factory.wall_z
			if t > Tuning.WALL_DELAY: w -= Tuning.WALL_SPEED * dt; game.factory.wall_z = w
			if int(t * 2.0) != int((t - dt) * 2.0) and t > Tuning.WALL_DELAY: game.audio.play("step", Vector3(70, 1.5, w), 4.0, 0.6)
			for b in alive: if b.place == 0 and b.global_position.z > w - 0.9: b.out(true)
			var got := p.global_position.distance_to(LAMP) < 0.75; for i in 2: got = got or p.arms[i] != null and p.hand_pos[i].distance_to(LAMP) < 0.45
			if got: finish("win", "YOU MADE IT! " + ["1ST", "2ND", "3RD", "4TH"][mini(places, 3)] + " PLACE")
			elif p.global_position.y < Tuning.DROP_Y: finish("lose", "YOU TOUCHED THE FLOOR")
			elif p.global_position.z > w - 0.95: finish("lose", "THE GRINDER GOT YOU")
			elif time_left <= 0.0: finish("lose", "TIME'S UP")
			else:
				if ring <= 0.0: _point(LAMP, 0.65)
				var gap := w - 0.95 - p.global_position.z
				_show("REACH THE GREEN LAMP: %s\n%s" % [_clock(), "GRINDER STARTS IN %d" % ceili(Tuning.WALL_DELAY - t) if t < Tuning.WALL_DELAY else "GRINDER RIGHT BEHIND YOU!" if gap < 2.0 else "GRINDER %d M BEHIND" % int(gap)])
		M.HIM:
			var left := 0; for b in bots: left += b.arm_count()
			for b in bots: b.tag.no_depth_test = t > 45.0
			if left == 0: finish("win", "YOU TOOK EVERY ARM")
			elif time_left <= 0.0: finish("lose", "TIME'S UP. THEY KEPT %d" % left)
			else: _show("TAKE EVERY ARM: %s\n%d TO GO" % [_clock(), left])

func _last_chance(dt: float, n: int) -> void: # no arms: a few seconds to hop onto one
	arrow.visible = false
	if n > 0 or mode == M.HIM: ring = 0.0; return
	var p := game.player.global_position
	if ring <= 0.0:
		ring = Tuning.LAST_CHANCE[mini(rings, 2)]; rings += 1
		if mode == M.HUNT and game.loose().filter(func(l): return l.held_by < 0 and l.global_position.distance_to(p) < 6.0 and l.global_position.y < 1.2).is_empty(): game.spawn_arm("green", game.monster.open_spot(p, 3.0) + Vector3.UP * 1.6)
	ring -= dt
	var best = null; var bd := 99.0
	for l in game.loose(): if l.held_by < 0 and l.global_position.distance_to(p) < bd: bd = l.global_position.distance_to(p); best = l
	if best != null: _point(best.global_position, 0.55)
	game.say("NO ARMS! TOUCH ONE!\n%d" % ceili(ring) + ("\n(TRIGGER = HOP)" if game.rig.vr else "\n(SPACE = HOP)"), 0.2)
	if ring <= 0.0: ring = 0.0; finish("lose", "NO ARMS LEFT")

## A bouncing arrow you can see through walls, the same size to your eye near or far.
func _point(at: Vector3, up: float, s := "v") -> void:
	var d := at.distance_to(game.player.global_position); arrow.text = s; arrow.visible = true; arrow.modulate = Color(1, 0.35, 0.25) if s != "v" else Color(0.5, 1.0, 0.4)
	arrow.pixel_size = 0.0011 * clampf(d * 0.5, 1.0, 14.0); arrow.global_position = at + Vector3.UP * (up + 75.0 * arrow.pixel_size + 0.08 * sin(t * 9.0))

func _clock() -> String: return "%d:%02d" % [int(maxf(ceilf(time_left), 0)) / 60, int(maxf(ceilf(time_left), 0)) % 60]

func _show(s: String) -> void: # floats high in view and drifts after you, never glued to your face
	clock.text = s; var k := game.player.k; var f := -(game.rig.global_basis * game.rig.head.basis).z; f.y = 0; f = f.normalized() if f.length() > 0.1 else Vector3.FORWARD
	var p := game.player.global_position; var at := p + (f * 1.6 + Vector3.UP * 0.8) * k
	clock.pixel_size = 0.0011 * k; clock.modulate = Color(1, 0.4, 0.25) if phase == P.PLAY and time_left < 10.5 else Color(1, 0.95, 0.8)
	clock.global_position = at if not clock.visible or clock.global_position.distance_to(at) > 3.0 * k else clock.global_position.lerp(at, minf(1, 0.09)); clock.visible = true
	if clock.global_position.distance_to(p) > 0.2: clock.look_at(clock.global_position * 2.0 - p, Vector3.UP)
