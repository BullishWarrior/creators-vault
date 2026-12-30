extends Node
## Plays the real game through the same hand / grip inputs a headset gives it.
## godot --headless --xr-mode off --fixed-fps 72 --path . res://tests/run_tests.tscn [-- group]
var g: GameManager
var fails := 0
var total := 0

func ok(name: String, cond: bool, info := "") -> void:
	total += 1
	if not cond: fails += 1
	print("%s  %s   %s" % ["PASS" if cond else "FAIL", name, info])
func wait(sec: float) -> void:
	for i in int(sec * 72): await get_tree().physics_frame
func until(f: Callable, sec: float) -> bool:
	for i in int(sec * 72):
		if f.call(): return true
		await get_tree().physics_frame
	return false
func idle() -> void:
	g.rig.sim_move = Vector2.ZERO; g.rig.sim_jump = false; g.rig.sim_pull = false; g.rig.sim_throw = false; g.rig.sim_grip = [false, false]; g.rig.pitch = 0.0
func fresh(at := Vector3(-9, 0.85, 5.6), yaw := 0.0) -> void:
	idle(); await play(Modes.M.HUNT); g.monster.set_state(Monster.S.PATROL); g.monster.ai = false; g.monster.global_position = Vector3(11, 0, -6)
	g.player.teleport(at); g.rig.yaw = yaw; g.player.immune = 0.0; await wait(0.4)
func play(m: Modes.M) -> void: # skip the fade and the countdown
	g.modes.enter(m); g.modes.t = 3.0; await get_tree().process_frame; await get_tree().process_frame; g.modes.rob_cool = Tuning.PEACE
func grab_and_pull(h: int, where: Callable, sec := 1.6) -> bool: # look at it, squeeze, yank
	var p := g.player
	for k in int(sec * 72):
		look_at_point(where.call()); g.rig.sim_grip[h] = true; g.rig._last_grip = h; await get_tree().physics_frame
		if p.pulling[h] != null: break
	if p.pulling[h] == null: return false
	g.rig.sim_pull = true; g.rig.yaw += PI; return true
func look_at_point(p: Vector3) -> void:
	var d := p - g.player.global_position
	g.rig.yaw = atan2(-d.x, -d.z); g.rig.pitch = atan2(d.y, Vector2(d.x, d.z).length())
func flat(v: Vector3) -> Vector3: return Vector3(v.x, 0, v.z)

func _ready() -> void:
	g = load("res://main.tscn").instantiate(); add_child(g)
	while not g.ready_to_play: await get_tree().process_frame
	g.rig.scripted = true; g.settings.locked = true; g.settings.reset(); g.settings.apply(g)
	var which := OS.get_cmdline_user_args()
	for t in ["walk", "move", "arms", "monster", "rules", "lobby", "desk", "color", "bots", "fight", "drop", "him", "hunt"]:
		if which.is_empty() or t in which: await call("t_" + t)
	print("RESULT %d/%d passed" % [total - fails, total])
	get_tree().quit(1 if fails else 0)

func t_move() -> void:
	var p := g.player
	await fresh()
	ok("1 starts with two arms", p.arm_count() == 2)
	var h := p.global_position.y
	ok("  rests on the floor, does not sink or float", h > 0.6 and h < 0.95, "eye height %.2f" % h)
	var a := p.global_position; g.rig.yaw = 0.0; g.rig.sim_move = Vector2(0, 1); await wait(2.0)
	var two := flat(p.global_position - a).length(); idle(); await wait(1.5)
	ok("2 pushing off the floor moves the body", two > 2.5, "%.2f m in 2 s" % two)
	a = p.global_position; await wait(1.0)
	ok("  hands still = full stop, no drifting", flat(p.global_position - a).length() < 0.08, "%.3f m" % flat(p.global_position - a).length())
	await fresh(); var top := 0.0; g.rig.sim_jump = true
	for i in 72: await get_tree().physics_frame; top = maxf(top, p.global_position.y); if i == 20: g.rig.sim_jump = false
	ok("  both hands slam = jump", top > 1.15, "peak eye height %.2f" % top)
	# wall push: float next to the west wall and shove the wall with both hands
	await fresh(Vector3(-12.6, 0.8, 8.1) + Vector3(0.0, 0.0, 0.0), 0.0)
	await fresh(Vector3(4.6, 1.2, -4.2), -PI / 2) # column face at x 6.2
	p.teleport(Vector3(5.55, 1.3, -4.2)); p.velocity = Vector3(1.5, 1.5, 0); a = p.global_position
	g.rig.scripted = true; await push_wall(Vector3(1, 0, 0)); var vx := p.velocity.x; await wait(0.25)
	ok("3 pushing a wall reverses direction", vx < -0.8 and p.global_position.x < a.x, "x speed +1.5 -> %.2f" % vx)
	# climbing the red ladder with alternating grips
	await fresh(Vector3(12.1, 0.8, 4.2), PI); top = 0.0
	for k in 12:
		var i := k % 2
		g.rig.pitch = 0.72; g.rig.yaw = PI; g.rig.sim_pull = false; g.rig.sim_grip[i] = true
		await until(func(): return p.anchored[i], 0.6)
		g.rig.sim_grip[1 - i] = false; g.rig.sim_pull = true; await wait(0.45); top = maxf(top, p.global_position.y)
	ok("4 can climb hand over hand", top > 3.0, "reached %.2f m" % top); idle()
	# hands must never sink into solid things, at any angle or speed
	await fresh(); var bad := 0; seed(3)
	for k in 400:
		var dir := Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)).normalized(); var h2 := Vector3(12.0, 2.45, 5.6)
		var st := [0.004, 0.03, 0.2].pick_random() as float
		for q in 30: h2 = p._sweep(h2, (Vector3.UP + dir * 0.8).normalized() * st)[0]
		if h2.y > 2.625 and h2.y < 2.875 and h2.x > 8.3 and h2.x < 12.9 and h2.z > 4.9 and h2.z < 8.9: bad += 1
	ok("  hands never pass through solid things", bad == 0, "%d of 400 slipped in" % bad)
	# one slap, the way a person does it: hand comes down in front, sweeps back past the hip and lifts, 0.17 s
	var first := 0.0
	for n in [1, 2]:
		await fresh(Vector3(-10.8, 0.75, 2.2), -PI / 2); a = p.global_position
		for k in n: await slap(1); await wait(0.25)
		await wait(1.6); var far := flat(p.global_position - a).length()
		if n == 1: ok("  ONE slap really moves you", far > 2.2, "%.2f m" % far); first = far
		else: ok("  a second slap adds to your speed", far > first * 1.35, "%.2f m" % far)
	var bad_spots := 0
	for q in [Vector3(-13.3, 1, -1.8), Vector3(13.4, 1, 0), Vector3(0, 1, 9.6), Vector3(0, 1, -9.6), Vector3(-4, 1, 13)]: # shoved inside walls
		await fresh(); var dq: Vector3 = q - p.global_position; p.global_position = q; g.rig.global_position += dq; await wait(0.3)
		if not Player.legal(p.global_position) or p.velocity.length() > 3.0: bad_spots += 1
	ok("  squeezed into a wall = put back", bad_spots == 0, "%d bad" % bad_spots)
	# headset wakes up / controllers drop out: must not fling the player
	await fresh(); a = p.global_position; p.realign(); g.rig.hand_ok = [false, true]; await wait(0.5); g.rig.hand_ok = [true, true]; await wait(1.0)
	ok("  tracking dropouts do not launch you", p.global_position.distance_to(a) < 0.15, "%.2f m" % p.global_position.distance_to(a))
	# one arm, no arms
	await fresh(); p.detach(0); a = p.global_position; g.rig.sim_move = Vector2(0, 1); await wait(2.0)
	var one := flat(p.global_position - a).length(); idle()
	ok("6 one arm still moves, but slower", one > 0.7 and one < two * 0.85, "%.2f m vs %.2f m" % [one, two])
	await fresh(); p.detach(0); p.detach(1); a = p.global_position; g.rig.sim_move = Vector2(0, 1); await wait(2.0)
	var none := flat(p.global_position - a).length(); idle()
	ok("10 no arms: slow hops only", none > 0.5 and none < two * 0.75 and p.arm_count() == 0, "%.2f m" % none)
	await fresh(Vector3(-3.5, 1.7, 0.0)); a = p.global_position; await wait(1.5)
	ok("  conveyor carries the player", p.global_position.x - a.x > 0.6, "%.2f m" % (p.global_position.x - a.x))
	await fresh(Vector3(-11.9, 0.85, 7.9)); g.rig.yaw = PI / 2; g.rig.sim_move = Vector2(0, 1); await wait(2.5)
	ok("  cannot leave through walls", p.global_position.x > -13.0 and p.global_position.z < 9.0, str(p.global_position)); idle()

func push_wall(dir: Vector3) -> void: # drive the virtual controllers straight into a wall for a few ticks
	var r := g.rig
	r.sim_grip = [false, false]
	for k in 14:
		var reach := lerpf(0.35, 1.0, k / 10.0)
		for i in 2: r.hands[i].origin = r.head.origin + dir * minf(reach, 1.0) + Vector3(0, -0.2, -0.2 if i == 0 else 0.2)
		r.freeze_hands = true
		await get_tree().physics_frame
		if k == 11: for i in 2: r.hands[i].origin = r.head.origin + Vector3(0, -0.3, -0.2 if i == 0 else 0.2)
	r.freeze_hands = false

func t_arms() -> void:
	var p := g.player
	await fresh(); var a := p.detach(0); var l := g.spawn_arm("green", Vector3(-9, 0.4, 4.7)); await wait(0.6)
	ok("7a detached arm is a physics object", l.global_position.y < 0.35 and l is RigidBody3D, "y %.2f" % l.global_position.y)
	look_at_point(l.global_position); g.rig.sim_grip[1] = true
	var got := await until(func(): return p.held[1] == l, 1.5)
	ok("7 picks up a loose arm", got)
	g.rig.sim_pull = true; g.rig.pitch = 0.0; got = await until(func(): return p.arms[0] != null, 2.0)
	ok("8 snaps onto the empty shoulder", got and p.arms[0].color_name == "green", "any color fits"); idle()
	ok("  hand is empty afterwards", p.held[1] == null and g.loose().size() == 3, "%d loose" % g.loose().size())
	await fresh(); l = g.spawn_arm("blue", Vector3(-9, 0.4, 4.7)); await wait(0.4); look_at_point(l.global_position); g.rig.sim_grip[1] = true
	await until(func(): return p.held[1] == l, 1.5); g.rig.pitch = 0.2; await wait(0.3); var z := l.global_position; g.rig.sim_throw = true; await wait(0.1); idle(); await wait(1.0)
	ok("  arms can be thrown", l.global_position.distance_to(z) > 2.0, "%.1f m" % l.global_position.distance_to(z))
	await fresh(); p.set_arm(0, Arm.new("red", true)); p.set_arm(1, Arm.new("red", true)); p._check_turn()
	ok("  two rotten arms = you turn", p.turned and p.strength() > 1.3, "strength %.2f" % p.strength())
	var keep := p.detach(0); await wait(0.1); ok("  losing one turns you back", not p.turned and keep.rotten)
	await fresh(); p.pulling[1] = {"what": "self"}; p.hand_pos[1] = p.shoulder(0) + Vector3(0, 0, -0.6); p._pull(1)
	ok("  can pull your own arm off", p.arms[0] == null and p.held[1] != null)
	await fresh(Vector3(-9, 0.85, 5.6)); p.detach(0); p.detach(1); g.spawn_arm("cyan", Vector3(-9, 0.3, 4.4)); await wait(0.4); g.rig.yaw = 0.0; g.rig.sim_move = Vector2(0, 1)
	ok("  armless player hops onto a spare arm", await until(func(): return p.arm_count() == 1, 4.0)); idle()

func t_monster() -> void:
	var p := g.player; var m := g.monster
	await fresh(Vector3(-6, 0.85, 2.6)); m.global_position = Vector3(1.5, 0, 2.6); m.yaw = PI / 2; m.ai = true; m.set_state(Monster.S.IDLE)
	var saw := await until(func(): return m.state == Monster.S.CHASE, 3.0); ok("5a sees and chases the player", saw)
	var before := m.arm_total(); var r0 := m.reach()
	var hit := await until(func(): return p.arm_count() == 1, 10.0)
	ok("5 catch removes exactly one arm", hit and p.arm_count() == 1)
	ok("  and he wears it", m.arm_total() == before + 1, "%d -> %d" % [before, m.arm_total()])
	ok("11 his reach grows", m.reach() > r0 + 0.1, "%.2f -> %.2f m" % [r0, m.reach()])
	var tick := 0
	while m.state == Monster.S.RECOVER and tick < 400: tick += 1; await get_tree().physics_frame
	ok("  gives a three second escape", absf(tick / 72.0 - 3.0) < 0.25 and p.arm_count() == 1, "%.2f s" % (tick / 72.0))
	# yoink one back from behind
	await fresh(Vector3(-6, 0.85, 2.6)); m.global_position = Vector3(-6, 0, 1.0); m.yaw = 0.0; await wait(0.4)
	var slot := -1
	for i in 2: if m.stolen[i]: slot = i
	var n := m.arm_total(); var side := 1 if slot == 1 else 0; var v: ArmVisual = m.stolen_vis[slot]
	p.teleport(m.global_position + Vector3(1.15 if slot == 1 else -1.15, 1.0, 0.5)); p.frozen = false
	p.anchored = [false, false]
	var got := false
	for k in 80:
		p.velocity = Vector3.ZERO; look_at_point(v.wrist_w); g.rig.sim_grip[side] = true
		await get_tree().physics_frame
		if p.pulling[side] != null: got = true; break
	ok("9a grabs a stolen arm", got)
	ok("  a grab alone does not free it", m.arm_total() == n)
	g.rig.sim_pull = true; g.rig.yaw += PI
	var off := await until(func(): return m.arm_total() == n - 1, 1.5)
	ok("9 pulling hard rips it off", off and p.held[side] != null, "now holding it")
	ok("  he is stunned", m.state == Monster.S.STUN); idle()
	# hiding: inside a bin he loses you
	await fresh(Vector3(-9.6, 1.0, -7.3)); m.global_position = Vector3(-9.6, 0, -1.0); m.yaw = 0.0; await wait(0.3)
	ok("  a toy bin blocks his sight", not m.can_see())
	p.teleport(Vector3(-9.6, 0.85, -4.6)); await wait(0.1); ok("  but the open floor does not", m.can_see())
	# sound and bait
	await fresh(); m.ai = true; m.global_position = Vector3(4, 0, 6.6); m.yaw = -PI / 2; m.set_state(Monster.S.IDLE); g.noise(Vector3(8, 0, 2.6), 9.0)
	ok("  investigates noise", m.state == Monster.S.INVESTIGATE)
	await fresh(); m.global_position = Vector3(3, 0, 2.6); m.yaw = -PI / 2; m.goal = Vector3(11, 0, 1); m.ai = true; m.set_state(Monster.S.PATROL); n = m.arm_total(); g.spawn_arm("white", Vector3(5.0, 0.4, 2.6))
	ok("  walks to a loose arm and puts it on", await until(func(): return m.arm_total() == n + 1, 8.0))
	# out of reach
	await fresh(Vector3(10.6, 3.7, 6.9)); m.global_position = Vector3(9.6, 0, 3.4); m.ai = true; p.teleport(Vector3(9.5, 3.7, 5.4)); await wait(0.2); m.suspicion = 1.0; m.last_seen = p.global_position; m.set_state(Monster.S.CHASE)
	var shook := await until(func(): return p.velocity.length() > 1.2 and p.global_position.z < 5.1 or m.state == Monster.S.SLAM, 9.0)
	ok("  shakes down players camping up high", shook, Monster.NAMES[m.state])

func t_rules() -> void:
	var p := g.player; var m := g.monster
	await fresh(Vector3(-6, 0.85, 2.6)); ok("  heart hidden while he wears arms", not m.heart_open())
	for i in m.stolen.size(): m._clear(i)
	m.global_position = Vector3(-6, 0, 1.0); m.yaw = PI; await wait(0.6)
	ok("  chest opens with no arms left", m.heart_open())
	p.teleport(m.heart_pos() + Vector3(0, 0.1, 0.75)); var got := false
	for k in 80:
		p.velocity = Vector3.ZERO; look_at_point(m.heart_pos()); g.rig.sim_grip[1] = true
		await get_tree().physics_frame
		if p.pulling[1] != null: got = true; break
	ok("  heart can be grabbed", got and not g.over)
	g.rig.sim_pull = true; g.rig.yaw += PI; await until(func(): return g.over, 2.0)
	ok("12 pulling the heart out wins early", g.over and g.result == "win" and g.time_left > 0.0)
	await fresh(); p.detach(0); p.detach(1); g.monster_catch(); ok("  caught with no arms = lose", g.result == "lose")
	await fresh(); p.detach(0); g.time_left = 0.05; await wait(0.2); ok("  time runs out with one arm on = win", g.result == "win")
	await fresh(); ok("  a new round is clean", not g.over and p.arm_count() == 2 and m.arm_total() == 2 and g.loose().size() == 3)
	# last chance
	for l in g.loose(): l.queue_free()
	p.detach(0); p.detach(1); await wait(0.2)
	ok("  last arm gone: 8 second ring starts", g.modes.ring > 7.0 and g.modes.phase == Modes.P.PLAY)
	ok("  a spare drops close by", g.loose().any(func(l): return flat(l.global_position - p.global_position).length() < 4.5), "%d loose" % g.loose().size())
	p.attach(0, Arm.new("green")); await wait(0.1); ok("  snapping one on stops the ring", g.modes.ring == 0.0 and not g.over)
	p.detach(0); await wait(0.1); ok("  next ring is shorter", absf(g.modes.ring - 6.0) < 0.3, "%.1f" % g.modes.ring)
	for l in g.loose(): l.queue_free()
	await wait(6.2); ok("  ring empty = you lose", g.result == "lose")
	var stuck_spare := 0
	for k in 25:
		await fresh(Routes.new(p.get_world_3d().direct_space_state).pts.pick_random() if false else g.modes.routes.hall.any() + Vector3.UP * 0.85)
		var q := m.open_spot(p.global_position, 3.0); if absf(q.x) > 12.6 or absf(q.z) > 8.6 or flat(q - p.global_position).length() > 4.5 or m.astar.is_point_solid(m.cell(q)): stuck_spare += 1
	ok("  spares always land on open floor nearby", stuck_spare == 0, "%d of 25 bad" % stuck_spare)
	# he sniffs you out, and sleeps for the first five seconds
	await play(Modes.M.HUNT); await wait(3.0); ok("  he sleeps while you get away", m.state == Monster.S.SLEEP and m.ai); ok("  then wakes by himself", await until(func(): return m.state != Monster.S.SLEEP, 3.0))
	await fresh(); m.ai = true; m.set_state(Monster.S.IDLE); g.modes.sniff = 0.05; await wait(0.15); ok("  every 30 s he walks to where you are", m.state == Monster.S.INVESTIGATE and m.goal.distance_to(p.global_position) < 0.5)
	await fresh(); g.settings.v.him = 0; m.global_position = Vector3(0, 0, 6.0); p.teleport(Vector3(-9, 0.85, 6.0)); m.ai = true; m.last_seen = p.global_position; m.set_state(Monster.S.CHASE); m.suspicion = 1.0; await wait(1.0); var slow := m.speed; g.settings.v.him = 2; await wait(0.8); ok("  HIS SPEED setting works", m.speed > slow * 1.35, "%.1f vs %.1f" % [slow, m.speed]); g.settings.v.him = 1
	await fresh(Vector3(-6, 0.85, 2.6)); m.global_position = Vector3(-1, 0, 2.6); m.yaw = PI / 2; m.ai = true; m.set_state(Monster.S.CHASE); m.suspicion = 1.0
	var dk := Loot.new().setup(g, Vector3(4, 0.5, 2.6)); dk.thrown(Vector3(5, 0, 0)); await wait(1.2)
	ok("  a quacking duck pulls him off a chase", m.state == Monster.S.INVESTIGATE and m.global_position.x > -1.5, Monster.NAMES[m.state])
	await fresh()
	g.debug.show_collision(); g.debug.show_ranges(); await wait(0.1); var shown := g.debug._col.size(); g.debug.show_collision(); g.debug.show_ranges()
	ok("  debug collision and range views toggle", shown > 150 and g.debug._col.is_empty() and g.debug.ranges.is_empty(), "%d shapes" % shown)
	g.voice.fake = 0.9; await wait(0.3); ok("  mouth opens with voice level", g.voice.level > 0.7); g.voice.fake = 0.0; await wait(0.4); ok("  and closes again", g.voice.level < 0.05)

func t_hunt() -> void: # five random minutes of play: nothing may break, escape the room, or fall through the floor
	seed(int(OS.get_cmdline_user_args()[1]) if OS.get_cmdline_user_args().size() > 1 else 5); await fresh(); g.monster.ai = true; var states := {}; var bad := ""; var stuck := 0.0; var worst := 0.0; var last := g.monster.global_position; var caught := 0
	for k in 300 * 72:
		if k % 50 == 0:
			g.rig.yaw += randf_range(-1.0, 1.0); g.rig.pitch = randf_range(-0.6, 0.7); g.rig.sim_move = Vector2(randf_range(-0.4, 0.4), 1) if randf() < 0.8 else Vector2.ZERO
			g.rig.sim_jump = randf() < 0.15; g.rig.sim_grip = [randf() < 0.25, randf() < 0.25]; g.rig.sim_pull = randf() < 0.4; g.rig.sim_throw = randf() < 0.05
		await get_tree().physics_frame
		states[Monster.NAMES[g.monster.state]] = true
		var q := g.player.global_position
		if not q.is_finite() or not Player.legal(q): bad = str(q); break
		if g.player.velocity.length() > 14.0: bad = "speed %.1f" % g.player.velocity.length(); break
		if g.monster.state in [Monster.S.PATROL, Monster.S.INVESTIGATE] and g.monster.global_position.distance_to(last) < 0.001: stuck += 1.0 / 72; worst = maxf(worst, stuck)
		else: stuck = 0.0
		last = g.monster.global_position
		if g.over: caught += 1; await fresh(); g.monster.ai = true
		g.time_left = maxf(g.time_left, 60.0)
	ok("  5 minutes of random play stays sane", bad == "", bad + " rounds ended %d, states %s" % [caught, states.keys()])
	ok("  monster never freezes in place", worst < 2.5, "worst %.1f s" % worst)

func slap(h: int) -> void:
	var r := g.rig; r.freeze_hands = true; var fl := Basis(Vector3.UP, r.yaw)
	for k in 13:
		var q := k / 12.0
		r.hands[h].origin = r.head.origin + fl * Vector3(0.2 if h == 1 else -0.2, -0.5 - 0.3 * sin(minf(q * 1.25, 1.0) * PI * 0.62), lerpf(-0.35, 0.38, q))
		await get_tree().physics_frame
	for k in 6:
		r.hands[h].origin = r.hands[h].origin.lerp(r.head.origin + fl * Vector3(0.2 if h == 1 else -0.2, -0.4, 0.0), 0.5); await get_tree().physics_frame
	r.freeze_hands = false

func t_walk() -> void: # left stick
	var p := g.player; var r := g.rig
	await fresh(Vector3(-10.8, 0.75, 5.6), -PI / 2); r.freeze_hands = true; var tuck := func(): for i in 2: r.hands[i] = Transform3D(Basis(), r.head.origin + r.head.basis * Vector3(-0.25 if i == 0 else 0.25, -0.35, -0.3) * p.k)
	tuck.call(); await wait(0.4); var a := p.global_position; r.walk = Vector2(0, 1); await wait(1.0); var d := p.global_position - a
	ok("  stick forward walks where you look", d.x > 1.8 and d.x < 2.4 and absf(d.z) < 0.15, str(d)); ok("  the view goes with the body", (r.global_transform * r.head.origin).distance_to(p.global_position) < 0.02)
	r.walk = Vector2.ZERO; await wait(0.4); a = p.global_position; await wait(0.5); ok("  letting go stops you", p.global_position.distance_to(a) < 0.05)
	a = p.global_position; r.walk = Vector2(0, -1); await wait(0.6); d = p.global_position - a; r.walk = Vector2.ZERO; await wait(0.3); a = p.global_position; r.walk = Vector2(1, 0); await wait(0.3); var side := p.global_position - a; r.walk = Vector2.ZERO
	ok("  back and sideways work", d.x < -0.8 and side.z > 0.3, "%s %s" % [d, side])
	ok("  he catches a walker, not a swinger", Tuning.WALK_SPEED < Tuning.CHASE_SPEED)
	# hand resting on the floor while walking must not brake or launch you
	await fresh(Vector3(-8.6, 0.75, 5.6), -PI / 2); r.freeze_hands = true; tuck.call(); await wait(0.3)
	for q in 60: r.hands[1].origin = r.head.origin + r.head.basis * Vector3(0.25, lerpf(-0.35, -0.85, q / 59.0), -0.2); await get_tree().physics_frame
	await wait(0.6); a = p.global_position; r.walk = Vector2(0, 1); var top := 0.0; var fast := 0.0
	for q in 60: await get_tree().physics_frame; top = maxf(top, p.global_position.y); fast = maxf(fast, p.velocity.length())
	tuck.call()
	for q in 30: await get_tree().physics_frame; top = maxf(top, p.global_position.y); fast = maxf(fast, p.velocity.length())
	ok("  a hand brushing the floor neither brakes nor launches you", p.global_position.x - a.x > 1.6 and top < a.y + 0.15 and fast < 3.0, "%.1f m, rose %.2f, top speed %.1f" % [p.global_position.x - a.x, top - a.y, fast])
	# through walls? push into every wall for a while
	var bad := ""; seed(9)
	for q in 40: r.yaw = randf() * TAU; r.walk = Vector2(randf_range(-0.5, 0.5), 1); tuck.call(); await wait(1.2); if not Player.legal(p.global_position) or p.global_position.y < 0.5: bad = str(p.global_position)
	ok("  walking never gets you through a wall or floor", bad == "", bad); r.walk = Vector2.ZERO
	# swinging still beats walking and still launches with the stick held
	await fresh(Vector3(-10.8, 0.75, 5.6), -PI / 2); r.walk = Vector2(0, 1); a = p.global_position; await slap(1); await wait(0.5); var v := p.velocity.length(); ok("  a slap still launches you while walking", v > 2.8 or p.global_position.distance_to(a) > 2.0, "%.1f m/s, %.1f m" % [v, p.global_position.distance_to(a)]); r.walk = Vector2.ZERO
	await fresh(Vector3(-10.8, 0.75, 5.6), -PI / 2); p.detach(0); p.detach(1); await wait(0.3); a = p.global_position; r.walk = Vector2(0, 1); await wait(1.0); var slow := flat(p.global_position - a).length(); r.walk = Vector2.ZERO; ok("  no arms = half speed", slow > 0.7 and slow < 1.4, "%.1f m in 1 s" % slow)
	await play(Modes.M.HIM); await wait(0.8); r.yaw = PI / 2; a = p.global_position; r.walk = Vector2(0, 1); await wait(1.0); d = p.global_position - a; r.walk = Vector2.ZERO; ok("  HIM can walk too", flat(d).length() > 1.9, "%.1f m in 1 s" % flat(d).length())
	idle(); r.freeze_hands = false

func t_lobby() -> void: # the start of the game exactly as a new player meets it
	var p := g.player; idle(); g.modes.enter(Modes.M.LOBBY); g.rig.yaw = 0.0; await wait(0.5)
	ok("  starts in the lobby, facing the pedestals, nothing after you", g.modes.phase == Modes.P.LOBBY and p.global_position.z > 15.0 and not g.monster.visible and not g.factory.places.hall[0].visible)
	await wait(6.0); ok("  can wait there forever", g.modes.phase == Modes.P.LOBBY and p.arm_count() == 2)
	p.teleport(Vector3(-8.0, 0.85, 15.0)); await wait(0.3); var got := await grab_and_pull(1, func(): return g.lobby.posts[3].vis.wrist_w)
	ok("  practice dummy: grab and yoink its arm", got and await until(func(): return g.lobby.posts[3].vis == null, 2.0) and p.held[1] != null and g.modes._to < 0); idle()
	ok("  its arm grows back", await until(func(): return g.lobby.posts[3].vis != null, 7.0))
	var titles: Array = []
	for i in 3: titles.append(g.lobby.boards[i][0].text)
	ok("  three boards: be the monster, pvp, don't drop", titles == ["BE HIM", "ARM FIGHT", "DON'T DROP"], str(titles))
	for i in 3:
		g.modes.enter(Modes.M.LOBBY); await wait(0.3); p.teleport(Vector3(Lobby.PED_X[i], 0.85, 12.75)); await wait(0.3)
		var want: Modes.M = [Modes.M.HIM if g.modes.him_next else Modes.M.HUNT, Modes.M.FIGHT, Modes.M.DROP][i]
		await slap(1); await wait(0.3); var calm := g.modes._to < 0; p.teleport(Vector3(Lobby.PED_X[i], 0.85, 12.75)); await wait(0.2)
		got = await grab_and_pull(1, func(): return g.lobby.posts[i].vis.wrist_w); var went := await until(func(): return g.modes.mode == want, 3.0); idle()
		ok("  pedestal %d: pulling its arm starts %s" % [i + 1, Modes.M.keys()[want]], calm and got and went and g.modes.phase == Modes.P.READY)
	ok("  3-2-1, then the clock runs", await until(func(): return g.started, 4.0) and g.time_left > 85.0)
	g.modes.finish("lose", "TEST"); ok("  after the result you are back in the lobby", await until(func(): return g.modes.mode == Modes.M.LOBBY, 7.0) and p.global_position.z > 15.0)
	var base := g.get_child_count()
	for k in 20: g.modes.enter([Modes.M.HUNT, Modes.M.FIGHT, Modes.M.DROP, Modes.M.HIM][k % 4]); await wait(0.1); g.modes.enter(Modes.M.LOBBY); await wait(0.1)
	ok("  20 rounds leave nothing behind", g.get_child_count() == base, "%d -> %d nodes" % [base, g.get_child_count()])
	g.modes.start(Modes.M.FIGHT); await wait(1.0); g.modes.start(Modes.M.LOBBY); ok("  you can leave a round any time", await until(func(): return g.modes.mode == Modes.M.LOBBY, 2.0))
	await wait(0.4); p.teleport(Vector3(-11.1, 0.85, 11.0)); g.rig.yaw = 0.0; g.rig.sim_move = Vector2(0, 1); await wait(2.0); idle(); ok("  the factory door stays shut", p.global_position.z > 9.4, "z %.2f" % p.global_position.z)
	# free toys
	p.teleport(Vector3(-9, 0.85, 17.9)); g.rig.yaw = PI; await wait(0.3); g.shop._cool = 0.0; g.rig.freeze_hands = true; var stay := p.global_position; var fast := 0.0
	for k in 14:
		g.rig.hands[1].origin = g.rig.global_transform.affine_inverse() * (g.shop.buttons[1].global_position + Vector3(0, 0.1, -0.4).lerp(Vector3(0, 0, 0.03), k / 13.0)); await get_tree().physics_frame; fast = maxf(fast, p.velocity.length())
	await wait(0.1); g.rig.freeze_hands = false
	ok("  slapping the machine gives a duck and does not shove you", g.loot().size() == 1 and p.global_position.distance_to(stay) < 0.12 and fast < 0.3, "moved %.2f m, %.2f m/s" % [p.global_position.distance_to(stay), fast])
	var dk := Loot.new().setup(g, p.hand_pos[1]); p.hold(1, dk); g.rig.sim_grip[1] = true; await wait(0.1); dk.quack = 0.1; await wait(0.4); g.rig.sim_grip[1] = false; await wait(0.2)
	ok("  a duck that pops in your hand leaves the hand working", p.held[1] == null and not p.was_grip[1])
	for k in 12: g.shop.buy(k % 2); await wait(0.05)
	ok("  spamming it never fills the room", g.loose().size() + g.loot().size() <= 6, "%d things" % (g.loose().size() + g.loot().size()))
	g.spawn_arm("pink", Shop.BANK + Vector3(0, 0.3, 0)); await wait(0.6); ok("  the honk box honks", g.shop.honks > 0)
	var hid := ""; for q in [[Desk.C + Vector3(-0.7, 0.2, 0), "desk"], [Vector3(-11.3, 0.85, 13.1), "levers"], [Vector3(-9, 0.85, 17.9), "machine"], [Vector3(-11.9, 0.85, 11.9), "honk box"], [Vector3(-8.0, 0.85, 15.0), "dummy"]]:
		if not Player.legal(q[0]): hid += q[1] + " "
	ok("  everything in the lobby can be reached", hid == "", hid)
	var v: ArmVisual = p.vis[1]; v.set_curl(Vector3(1, 0, 0.5)); ok("  each finger bends on its own", v.mat.get_shader_parameter("curl") == Vector3(1, 0, 0.5))

func hand_to(h: int, w: Vector3) -> void: g.rig.hands[h].origin = g.rig.global_transform.affine_inverse() * w
func tap(id: String, sec := 0.12) -> void: # hand comes in, touches, leaves
	var k: Desk = g.desk; var b: Dictionary = k.btn[id]; var a := k.global_transform * Vector3(b.u, b.v, 0.3); var e := k.global_transform * Vector3(b.u, b.v, 0.0); var n := int(sec * 72)
	for i in n + 1: hand_to(1, a.lerp(e, float(i) / n)); await get_tree().physics_frame
	for i in 3: await get_tree().physics_frame
	for i in n + 1: hand_to(1, e.lerp(a, float(i) / n)); await get_tree().physics_frame
	await wait(0.15)

func t_desk() -> void:
	var p := g.player; var k := g.desk; var s := g.settings; g.modes.enter(Modes.M.LOBBY); s.reset(); p.teleport(Vector3(-1.95, 0.85, 13.4)); g.rig.yaw = -PI / 2; await wait(0.5)
	g.rig.freeze_hands = true; hand_to(0, p.global_position + Vector3(-0.2, -0.35, -0.2)); var at := p.global_position; var bad := ""; var vmax := 0.0
	for pg in Desk.PAGES:
		await tap(pg); if k.page != pg: bad += pg + " "
		for r in Desk.PAGES[pg].size():
			var key: String = Desk.PAGES[pg][r][0]; if key == "reset": continue
			for sg in ["-", "+"]:
				var was: int = s.v[key]; await tap("%d%s" % [r, sg], 0.1); vmax = maxf(vmax, p.velocity.length()); var top: int = Settings.TOP[key]
				var want := 1 - was if top == 1 else clampi(was + (1 if sg == "+" else -1), 0, top)
				if s.v[key] != want: bad += "%s%s(%d not %d) " % [key, sg, s.v[key], want]
	ok("  every desk button works with one tap", bad == "", bad)
	ok("  tapping never shoves you", p.global_position.distance_to(at) < 0.05 and vmax < 0.2, "%.3f m" % p.global_position.distance_to(at))
	k.page = "SOUND"; k.show_page(); s.v.volume = 5; var b: Dictionary = k.btn["0+"]; hand_to(1, k.global_transform * Vector3(b.u, b.v, 0.3)); await wait(0.1); hand_to(1, k.global_transform * Vector3(b.u, b.v, 0.0)); await wait(2.0)
	for i in 40: hand_to(1, k.global_transform * Vector3(lerpf(0.4, -0.4, i / 39.0), b.v, 0.0)); await get_tree().physics_frame
	ok("  resting or dragging a hand = one press", s.v.volume == 6, str(s.v.volume))
	s.apply(g); ok("  volume really changes", absf(AudioServer.get_bus_volume_db(0) - linear_to_db(0.6)) < 0.1)
	hand_to(1, k.global_transform * Vector3(0, 0, 0.4)); await wait(0.2); k.page = "GAME"; k.show_page(); s.v.him = 2
	await tap("2+"); var one: int = s.v.him; await tap("2+"); ok("  ALL NORMAL needs two taps", one == 2 and s.v.him == 1 and s.v.volume == 10)
	s.v.mic = 0; s.apply(g); g.voice.fake = 1.0; await wait(0.2); ok("  mic OFF = the game hears nothing", g.voice.raw == 0.0); s.v.mic = 1; s.apply(g); await wait(0.2); ok("  mic ON hears again", g.voice.raw == 1.0); g.voice.fake = 0.0
	s.v.hands = 0; var y0 := p.target_y(1); s.v.hands = 6; ok("  MY HANDS moves the hands", absf(p.target_y(1) - y0 - 0.3) < 0.01); s.v.hands = 3
	g.rig.freeze_hands = false; await fresh(Vector3(-10.8, 0.75, 2.2), -PI / 2); s.v.jumps = 0; var a := p.global_position; for q in 3: await slap(1); await wait(0.12)
	var v1 := p.velocity.length(); s.v.jumps = 1; ok("  BIG JUMPS OFF caps your speed", v1 <= Tuning.MAX_LAUNCH * Tuning.GENTLE_LAUNCH + 0.4, "%.1f m/s" % v1)
	# saving keeps everything that was in the file
	var t := Settings.new(); t.path = "user://test_progress.cfg"; t.cfg.set_value("you", "coins", 77); t.v.turn = 4; t.save(); var u := Settings.new(); u.path = t.path; u.load_all(); u.v.buzz = 0; u.save(); var w := Settings.new(); w.path = t.path; w.load_all()
	ok("  settings save without wiping old coins", w.cfg.get_value("you", "coins", 0) == 77 and w.v.turn == 4 and w.v.buzz == 0); DirAccess.remove_absolute(ProjectSettings.globalize_path(t.path))
	var wide := ""; for l in k.val_l + k.name_l:
		for key in Desk.WORDS: for word in Desk.WORDS[key]: l.text = word; if l.get_aabb().size.x > 0.56: wide += word + " "
	k.show_page(); ok("  all desk words fit", wide == "", wide); s.reset(); s.apply(g)

func t_color() -> void:
	var p := g.player; var c := g.station; g.modes.enter(Modes.M.LOBBY); var rc := Tuning.ROTTEN.linear_to_srgb(); var bad := 0
	for i in 1000: var q := Tuning.code_color("%03d" % i).linear_to_srgb(); if Vector3(q.r - rc.r, q.g - rc.g, q.b - rc.b).length() < 0.128 or minf(q.r, minf(q.g, q.b)) < 0.05 or maxf(q.r, maxf(q.g, q.b)) > 0.97: bad += 1
	ok("  all 1000 colors look alive, none rotten", bad == 0, "%d bad" % bad)
	ok("  old color names still load", Tuning.to_code("orange") == "940" and Tuning.to_code("149") == "149" and Tuning.to_code("junk") == "940" and Tuning.to_code(null) == "940" and Tuning.to_code("-12") == "940")
	p.set_arm(0, Arm.new("green")); var keep: ArmVisual = p.vis[1]; p.set_code("149"); var want := Tuning.code_color("149")
	ok("  code recolors you and your own arm at once", p.arms[1].tint == want and p.vis[1] == keep and keep.mat.get_shader_parameter("tint") == Vector3(want.r, want.g, want.b))
	ok("  but never an arm you took from someone", p.arms[0].tint == Tuning.COLORS.green)
	var mine := p.detach(1); p.set_code("900"); p.attach(1, mine); ok("  your own arm catches up when it snaps back on", p.arms[1].tint == Tuning.code_color("900"))
	p.set_code("540"); c.set_digits("540"); p.teleport(Vector3(-11.45, 0.85, 13.1)); g.rig.yaw = PI / 2; await wait(0.5); g.rig.freeze_hands = true; var at := p.global_position; var off := Vector3(0, 0.02, 0)
	hand_to(1, c.knob(0) + off); await wait(0.1); g.rig.sim_grip[1] = true; g.rig.grip[1] = true; await wait(0.05); var held: bool = p.pulling[1] != null and p.pulling[1].what == "lever"
	for i in 60: hand_to(1, Vector3(ColorStation.X, 0.32, 13.38) + Vector3(sin(ColorStation.ang(lerpf(5, 9, i / 59.0))), cos(ColorStation.ang(lerpf(5, 9, i / 59.0))), 0) * 0.28 + off); await get_tree().physics_frame
	g.rig.grip[1] = false; await wait(0.3); ok("  pushing the red lever to the end = 9", held and c.code() == "940" and p.tint == "940", c.code())
	ok("  levers never move your body", p.global_position.distance_to(at) < 0.1, "%.2f m" % p.global_position.distance_to(at))
	g.rig.grip[1] = true; hand_to(1, c.knob(1) + Vector3(0.6, 0.3, 0)); await wait(0.1); hand_to(1, c.knob(1) + off); await wait(0.2); ok("  a closed fist passing by grabs no lever", p.pulling[1] == null); g.rig.grip[1] = false; g.rig.freeze_hands = false; idle()

func t_bots() -> void:
	var p := g.player; var bad := ""
	for n in g.modes.routes: var r: Routes = g.modes.routes[n]; if r.good.size() < r.pts.size() - 8: bad += n + " "
	ok("  bots can reach their whole map", bad == "", bad)
	await play(Modes.M.FIGHT); var b := g.modes.bots[0]; g.modes.bots[1].out(); g.modes.bots[2].out(); b.cool = 999.0
	ok("  a bot starts with two arms", b.arm_count() == 2 and b.visible)
	var start := b.global_position; var far := 0.0; var out := 0; var kinds := {}; var jump := 0.0; var last := b.global_position
	g.time_left = 9999.0
	for k in 72 * 150:
		p.immune = 5.0; p.teleport(Vector3(40, 2.25, 5.9)) if k % 72 == 0 else null
		await get_tree().physics_frame; far = maxf(far, b.global_position.distance_to(start)); if not b.leg.is_empty(): kinds[b.leg.k] = true
		jump = maxf(jump, b.global_position.distance_to(last)); last = b.global_position
		if not Player.legal(b.global_position): out += 1
	ok("  it roams the pit by slapping and leaping", far > 7.0 and kinds.has("slap") and kinds.has("leap"), "%.1f m, %s" % [far, kinds.keys()])
	ok("  never leaves the room or teleports", out == 0 and jump < 0.25, "%d outside, biggest step %.2f m" % [out, jump])
	# rob it, the real way
	await play(Modes.M.FIGHT); b = g.modes.bots[0]; g.modes.bots[1].out(); g.modes.bots[2].out(); b.cool = 999.0; b.job = "still"; b.feet = Vector3(37, 0, 0); b.yaw = 0.0; await wait(0.2)
	p.teleport(b.global_position + Vector3(1.0, 0.1, 0.4)); await wait(0.1); var got := await grab_and_pull(1, func(): return b.vis[1].wrist_w if b.vis[1] else Vector3.ZERO)
	ok("  you can grab a bot's arm and rip it off", got and await until(func(): return b.arm_count() == 1, 2.0) and p.held[1] != null); idle()
	ok("  a thrown-away arm pops after 10 s", await until(func(): return g.loose().is_empty(), 13.0))
	b.take(0 if b.arms[0] else 1); g.modes.bots[1].state = Bot.B.IDLE # keep the round alive
	ok("  no arms: its ring runs", b.ring > 6.0); b.job = "fight"; g.spawn_arm("white", b.feet + Vector3(1.2, 0.3, 0.6)); ok("  it hops to a loose arm and puts it on", await until(func(): return b.arm_count() == 1, 7.5))
	b.immune = 0.0; b.take(0 if b.arms[0] else 1); for l in g.loose(): l.queue_free()
	ok("  no arm in time: it's out", await until(func(): return b.is_out(), 9.0))

func t_fight() -> void: # whole rounds with you doing nothing: the bots must fight, be fair and always finish
	var p := g.player; var ends := {}; var most := 0.0; var early := 0; var grew := 0; var two := 0; var robbed := 0; var steals := 0; var gap := 99.0; var n := 12
	for k in n:
		await play(Modes.M.FIGHT); g.rig.sim_move = Vector2.ZERO; var had := 2; var bsum := 6; var hit := -99.0
		while not g.over:
			await get_tree().physics_frame
			var all := p.arm_count() + g.loose().size(); var s := 0; for b in g.modes.bots: s += b.arm_count()
			if all + s > 8: grew += 1
			if s < bsum: steals += 1
			bsum = s
			if p.arm_count() < had:
				robbed += 1; if g.modes.t < Tuning.PEACE: early += 1
				gap = minf(gap, g.modes.t - hit); hit = g.modes.t
			had = p.arm_count()
			if g.modes.bots.filter(func(b): return b.target is Player).size() > 1: two += 1
			most = maxf(most, g.modes.t)
		ends[g.result] = ends.get(g.result, 0) + 1
	ok("  %d arm fights all end by the clock" % n, most <= Tuning.FIGHT_TIME + 0.1, "longest %.0f s, results %s" % [most, ends])
	ok("  arms never appear from nowhere", grew == 0); ok("  nobody touches you in the first 5 s", early == 0)
	ok("  only one bot goes for you at a time", two == 0); ok("  at least 3 s between robberies", gap > 3.0, "closest %.1f s" % gap)
	ok("  bots really rob: you and each other", robbed >= n / 2 and steals > n, "you %d times, bot arms lost %d in %d rounds" % [robbed, steals, n])
	await play(Modes.M.FIGHT); p.detach(0); p.detach(1); for b in g.modes.bots: b.out()
	await wait(0.1); ok("  nobody wins with no arms", g.result != "win")
	await play(Modes.M.FIGHT); var old: Bot = g.modes.bots[0]; old.state = Bot.B.WIND; old.target = g.modes.bots[1]; old.wind = 9.0; g.modes.bots[1].feet = old.feet; g.modes.bots[1].global_position = old.global_position; g.modes.enter(Modes.M.FIGHT); await wait(0.1)
	ok("  a grab from the last round never lands in the next", g.loose().is_empty() and p.arm_count() == 2)
	await play(Modes.M.FIGHT); for b in g.modes.bots: b.out()
	await wait(0.1); ok("  last one with an arm wins", g.result == "win")
	await play(Modes.M.FIGHT); for b in g.modes.bots: b.cool = 999.0
	g.time_left = 0.05; await wait(0.2); ok("  same number of arms at 0:00 = draw", g.result == "draw", g.result)
	await play(Modes.M.FIGHT); for b in g.modes.bots: b.cool = 999.0
	p.detach(0); g.time_left = 0.05; await wait(0.2); ok("  fewer arms at 0:00 = lose", g.result == "lose")

func t_drop() -> void:
	var p := g.player; await play(Modes.M.DROP); ok("  starts on the red ledge with 3 racers", p.global_position.y > 2.0 and g.modes.bots.size() == 3)
	p.teleport(Vector3(70, 1.6, 9.0)); g.modes.enter(Modes.M.DROP); await play(Modes.M.DROP); p.teleport(Vector3(71.2, 2.0, 5.0)); ok("  touching the floor = you lose", await until(func(): return g.over, 2.0) and g.result == "lose")
	await play(Modes.M.DROP); p.teleport(Vector3(69.0, 3.35, -13.3)); ok("  touching the green lamp wins", await until(func(): return g.over, 1.5) and g.result == "win" or await lamp())
	await play(Modes.M.DROP); ok("  standing still, the grinder gets you", await until(func(): return g.over, 25.0) and g.result == "lose")
	await play(Modes.M.DROP); g.player.frozen = true; g.player.global_position = Vector3(72.6, 3.35, -14.2); var at_end := 0.0
	while not g.over and g.modes.t < 95.0: await get_tree().physics_frame; at_end = g.factory.wall_z
	ok("  a round can never go on forever", g.over, "grinder reaches the end after %.0f s" % (Tuning.DROP_TIME - g.time_left)); p.frozen = false
	var done := 0; var fell := 0; var quick := 99.0
	for k in 8:
		await play(Modes.M.DROP); p.frozen = true; p.global_position = Vector3(72.6, 3.35, -14.2)
		for q in 72 * 80:
			await get_tree().physics_frame
			for b in g.modes.bots: if b.place == 1: quick = minf(quick, g.modes.t)
			if g.modes.bots.all(func(b): return b.is_out() or b.place > 0): break
		p.frozen = false; for b in g.modes.bots: if b.is_out(): fell += 1 
		for b in g.modes.bots: if b.place > 0: done += 1
	ok("  most racers make it, some fall", done > 8 and fell > 0, "%d made it, %d fell, fastest %.0f s" % [done, fell, quick])
	# every jump on the low route, with ordinary hand strokes
	var hop: Array = [[69.0, 12.0, 1.5]]; for q in g.factory.data.hop: hop.append([q[0], q[1], q[4]])
	hop.append([69.0, -12.4, 2.5]); var miss := ""
	for i in hop.size() - 1:
		var made := false
		for tries in 4:
			await play(Modes.M.DROP); for b in g.modes.bots: b.job = "still"
			p.teleport(Vector3(68.65, hop[i][2] + 0.8, hop[i][1] - (0.75 if i > 0 else 0.55))); g.rig.yaw = 0.0; await wait(0.4); await leap(0.15 + 0.12 * tries)
			for q in 72:
				await get_tree().physics_frame
				if g.over: break
				if p.global_position.z < hop[i + 1][1] + 1.45 and p.is_on_floor(): made = true; break
			if not made: pass
			idle(); if made: break
		if not made: miss += "%d->%d " % [i, i + 1]
	ok("  every jump on the low route can be made", miss == "", "missed: " + miss)

func leap(up: float) -> void: # both hands slap down in front and shove back past the hips, a little downward to get height
	var r := g.rig; r.freeze_hands = true
	for k in 14:
		var q := k / 13.0
		for h in 2: r.hands[h].origin = r.head.origin + Vector3(-0.22 if h == 0 else 0.22, lerpf(-0.45, -0.78, minf(q * 2.5, 1.0)) - up * maxf(0.0, q - 0.3), lerpf(-0.4, 0.42, q))
		await get_tree().physics_frame
	for k in 6:
		for h in 2: r.hands[h].origin = r.hands[h].origin.lerp(r.head.origin + Vector3(-0.22 if h == 0 else 0.22, -0.35, -0.1), 0.5)
		await get_tree().physics_frame
	r.freeze_hands = false

func lamp() -> bool:
	await play(Modes.M.DROP); g.player.teleport(Vector3(69.4, 3.35, -13.2)); g.rig.freeze_hands = true; await wait(0.2)
	for k in 20: hand_to(1, Modes.LAMP + Vector3(-0.2, 0, 0.1)); await get_tree().physics_frame
	g.rig.freeze_hands = false; return g.result == "win"

func t_him() -> void:
	var p := g.player; await play(Modes.M.LOBBY); await wait(1.0); var eye := p.global_position.y; await play(Modes.M.HIM); await wait(1.0)
	ok("  as HIM you are bigger", p.global_position.y > eye * 1.5 and p.vis[1].giant and g.rig.world_scale > 1.5, "eyes at %.2f m, was %.2f" % [p.global_position.y, eye])
	ok("  three sloths, six arms, no other monster", g.modes.bots.size() == 3 and not g.monster.visible and g.modes.bots.all(func(b): return b.arm_count() == 2))
	var a := p.global_position; g.rig.yaw = PI / 2; g.rig.sim_move = Vector2(0, 1); await wait(2.0); idle(); ok("  he moves by hand too", flat(p.global_position - a).length() > 3.0, "%.1f m in 2 s" % flat(p.global_position - a).length())
	var got_away := 0.0; var near := 0; var b: Bot
	for q in 15: await play(Modes.M.HIM); b = g.modes.bots[q % 3]; p.teleport(b.global_position + Vector3(3, 0.6, 0).rotated(Vector3.UP, q)); await wait(3.0); var d0 := b.global_position.distance_to(p.global_position); got_away += d0 / 15.0; near += int(d0 < 3.0)
	ok("  sloths run away from you", got_away > 5.0 and near <= 2, "%.1f m away on average after 3 s, %d of 15 still close" % [got_away, near])
	await play(Modes.M.HIM); b = g.modes.bots[0]; b.job = "still"; await wait(0.8); p.teleport(b.global_position + Vector3(1.7, 0.6, 0.3)); await wait(0.1); var got := await grab_and_pull(1, func(): return b.vis[1].wrist_w if b.vis[1] else Vector3.ZERO)
	ok("  you can rip their arms off", got and await until(func(): return b.arm_count() == 1, 2.0)); idle()
	for q in g.modes.bots: for i in 2: if q.arms[i]: q.take(i)
	await wait(0.1); ok("  all six arms = you win", g.result == "win"); ok("  next time he hunts you", not g.modes.him_next)
	await play(Modes.M.HIM); g.time_left = 0.05; await wait(0.2); ok("  time up with arms left = you lose", g.result == "lose")
	await play(Modes.M.LOBBY); await wait(1.0); ok("  back to being a sloth exactly", p.k == 1.0 and not p.vis[0].giant and absf(p.global_position.y - eye) < 0.03 and g.rig.world_scale == 1.0 and is_equal_approx(p.shape.radius, Tuning.HAND_RADIUS), "%.2f" % p.global_position.y)
	# three minutes of random play as HIM
	await play(Modes.M.HIM); seed(4); var bad := ""; var trapped := 0.0; var worst := 0.0; var last := p.global_position
	for k in 72 * 180:
		if k % 50 == 0: g.rig.yaw += randf_range(-1.2, 1.2); g.rig.pitch = randf_range(-0.5, 0.5); g.rig.sim_move = Vector2(randf_range(-0.4, 0.4), 1); g.rig.sim_jump = randf() < 0.2; g.rig.sim_grip = [randf() < 0.2, randf() < 0.2]; g.rig.sim_pull = randf() < 0.4
		await get_tree().physics_frame; g.time_left = 60.0; if g.over: await play(Modes.M.HIM)
		var q := p.global_position; if not q.is_finite() or not Player.legal(q): bad = str(q); break
		for w in g.modes.bots: if not w.is_out() and not Player.legal(w.global_position): bad = "bot " + str(w.global_position)
		trapped = 0.0 if q.distance_to(last) > 0.4 else trapped + 1.0 / 72; if trapped == 0.0: last = q
		worst = maxf(worst, trapped)
	idle(); ok("  3 minutes of random play as HIM stays sane", bad == "" and worst < 12.0, "%s longest in one spot %.0f s" % [bad, worst])
