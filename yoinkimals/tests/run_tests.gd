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
	idle(); g.shift = 2; g.new_round(); g.begin(); g.monster.set_state(Monster.S.PATROL); g.monster.ai = false; g.monster.global_position = Vector3(11, 0, -6)
	g.player.teleport(at); g.rig.yaw = yaw; g.player.immune = 0.0; await wait(0.4)
func look_at_point(p: Vector3) -> void:
	var d := p - g.player.global_position
	g.rig.yaw = atan2(-d.x, -d.z); g.rig.pitch = atan2(d.y, Vector2(d.x, d.z).length())
func flat(v: Vector3) -> Vector3: return Vector3(v.x, 0, v.z)

func _ready() -> void:
	g = load("res://main.tscn").instantiate(); add_child(g)
	while not g.ready_to_play: await get_tree().process_frame
	g.rig.scripted = true
	var which := OS.get_cmdline_user_args()
	for t in ["move", "arms", "monster", "rules", "safe", "hunt"]:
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
	ok("12 pulling the heart out wins", g.over and g.result == "win")
	await fresh(); p.detach(0); p.detach(1); g.monster_catch(); ok("  caught with no arms = lose", g.result == "lose")
	await fresh(); g.time_left = 0.05; await wait(0.2); ok("  time runs out = lose", g.result == "lose")
	await fresh(); ok("  restart gives a clean round", not g.over and p.arm_count() == 2 and m.arm_total() == g.start_arms() and g.loose().size() == 3)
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
		if g.over: caught += 1; g.new_round()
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

func t_safe() -> void: # the start of the game exactly as a new player meets it
	var p := g.player; var m := g.monster; idle(); g.shift = 1; g.new_round(); g.rig.yaw = 0.0; await wait(0.5)
	ok("  starts in the safe room, door shut, timer stopped", p.global_position.z > 10.0 and not g.started and g.time_left == Tuning.ROUND_TIME)
	await wait(20.0)
	ok("  can wait forever: he stays asleep and no time passes", m.state == Monster.S.SLEEP and g.time_left == Tuning.ROUND_TIME)
	p.teleport(Vector3(-11.1, 0.85, 11.0)); g.rig.sim_move = Vector2(0, 1); await wait(2.0); idle()
	ok("  closed door really blocks", p.global_position.z > 9.4, "z %.2f" % p.global_position.z)
	p.teleport(Vector3(-7.1, 1.0, 12.0)); await wait(0.3); var got := false
	for k in 100:
		look_at_point(g.room.dummy.wrist_w); g.rig.sim_grip[1] = true; await get_tree().physics_frame
		if p.pulling[1] != null: got = true; break
	g.rig.sim_pull = true; g.rig.yaw += PI
	ok("  practice dummy: grab and yoink its arm", got and await until(func(): return g.room.dummy == null, 2.0) and p.held[1] != null and g.step == 2)
	idle(); await wait(0.3); p.teleport(Vector3(-9.75, 1.0, 11.15)); got = false; await wait(0.2)
	for k in 100:
		look_at_point(g.room.handle_pos); g.rig.sim_grip[0] = true; await get_tree().physics_frame
		if p.pulling[0] != null: got = true; break
	g.rig.sim_pull = true; g.rig._last_grip = 0; g.rig.yaw += PI
	ok("  red handle opens the door and starts the round", got and await until(func(): return g.started, 2.0)); idle(); await wait(1.6)
	ok("  he is still asleep when you walk in", m.state == Monster.S.SLEEP and g.room.door.position.y > 2.0)
	p.teleport(Vector3(-11.1, 0.85, 11.0)); g.rig.yaw = 0.0; g.rig.sim_move = Vector2(0, 1); await wait(3.0); idle()
	ok("  you can go out through the open door", p.global_position.z < 8.9, "z %.2f" % p.global_position.z)
	m.wake(); m.global_position = Vector3(-11, 0, 6.5); m.yaw = PI; m.set_state(Monster.S.CHASE); m.suspicion = 1.0; p.teleport(Vector3(-11.1, 0.85, 10.6)); var arms := p.arm_count(); await wait(8.0)
	ok("  he cannot get you in the safe room", p.arm_count() == arms and m.global_position.z < 9.0 and not m.can_see())
	p.detach(0); p.detach(1); for l in g.loose(): l.queue_free()
	p.teleport(Vector3(-9, 0.85, 13.0)); g.rig.sim_grip = [false, false]
	ok("  armless in the safe room: a spare arm arrives", await until(func(): return p.arm_count() > 0 or not g.loose().is_empty(), 4.0))
	g.new_round(); await wait(0.2); ok("  first shift is easy, next one is harder", g.start_arms() == 2 and m.arm_total() == 2)
	g.begin(); g.inside_time = 999.0; m.ai = true; await wait(0.2); ok("  he wakes up by himself after a while", m.state != Monster.S.SLEEP)
	# loot, bank, shop
	await fresh(Vector3(-11.4, 0.85, 11.4)); var c0 := g.shop.coins; var duck: Loot = g.loot()[0]; p.hold(1, duck); g.rig.sim_grip[1] = true; g.rig.yaw = 0.9; await wait(0.2)
	ok("  a gold duck can be carried", p.held[1] == duck); duck.held_by = -1; p.held[1] = null; idle(); duck.freeze = false; duck.global_position = Shop.BANK + Vector3(0, 0.3, 0); await wait(0.6)
	ok("  Toy Bank pays for gold ducks", g.shop.coins == c0 + Tuning.DUCK_COINS, "+%d" % (g.shop.coins - c0))
	c0 = g.shop.coins; g.spawn_arm("pink", Shop.BANK + Vector3(0, 0.3, 0)); await wait(0.6); ok("  but not for free spare arms", g.shop.coins == c0)
	g.shop.coins = 0; ok("  no coins, no sale", not g.shop.buy(0)); g.shop.coins = 12; var nl := g.loose().size(); ok("  vending machine sells an arm", g.shop.buy(0) and g.loose().size() == nl + 1 and g.shop.coins == 2)
	g.shop.coins = 50; var tint := p.tint; g.shop.buy(2); ok("  and a new color", p.tint != tint)
	await fresh(Vector3(-9, 0.85, 14.9), PI); g.shop.coins = 20; g.shop._cool = 0.0; g.rig.freeze_hands = true
	for k in 14:
		g.rig.hands[1].origin = g.rig.global_transform.affine_inverse() * (g.shop.buttons[1].global_position + Vector3(0, 0.1, -0.4).lerp(Vector3(0, 0, 0.03), k / 13.0)); await get_tree().physics_frame
	await wait(0.1); g.rig.freeze_hands = false
	ok("  slapping the button buys a decoy", g.loot().any(func(l): return l.decoy) and g.shop.coins == 15, "coins %d" % g.shop.coins); idle()
	await fresh(Vector3(-6, 0.85, 2.6)); m.global_position = Vector3(-1, 0, 2.6); m.yaw = PI / 2; m.ai = true; m.set_state(Monster.S.CHASE); m.suspicion = 1.0
	var dk := Loot.new().setup(g, Vector3(4, 0.5, 2.6), 0, true); dk.thrown(Vector3(5, 0, 0)); await wait(1.2)
	ok("  a quacking decoy pulls him off a chase", m.state == Monster.S.INVESTIGATE and m.global_position.x > -1.5, Monster.NAMES[m.state])
	# fingers follow their own control
	var v: ArmVisual = p.vis[1]; v.set_curl(Vector3(1, 0, 0.5)); ok("  each finger bends on its own", v.mat.get_shader_parameter("curl") == Vector3(1, 0, 0.5))
