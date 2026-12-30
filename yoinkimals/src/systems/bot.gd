class_name Bot extends Node3D
## A sloth that plays with you. It is a puppet on a route map: hands plant on the ground and the body swings past them,
## the way you move. This node sits at its eyes, like the player's does.
enum B {IDLE, GO, WIND, OUT, FLY}
var game: GameManager
var nick := "BOBO"
var code := "149"
var job := "fight"                 ## fight, flee or race
var routes: Routes
var state := B.IDLE
var arms: Array = [null, null]
var vis: Array = [null, null]
var pull: Array = [null, null]     ## Vector3 while somebody tugs that arm
var feet := Vector3.ZERO           ## the surface it stands on (or the bar it hangs from)
var hang := false
var at := -1                       ## route point it is on, -1 between points
var way: Array = []
var leg := {}
var leg_t := 0.0
var leg_len := 1.0
var from := Vector3.ZERO
var from_hang := false
var hop_i := 0
var yaw := 0.0
var stun := 0.0
var immune := 0.0
var cool := 0.0                    ## until it may rob somebody again
var wind := 0.0
var target = null                  ## Player or Bot it wants to rob
var hunt_t := 0.0
var ring := 0.0                    ## last chance seconds left
var rings := 0
var tired := 5.0
var lane := 0.0                    ## racers keep to their own side so they never stand inside each other
var place := 0                     ## finish order in the race
var speed := Tuning.BOT_SPEED
var hands: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var plant: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var body: MeshInstance3D
var head: MeshInstance3D
var springs: Array = []
var mat: ShaderMaterial
var tag: Label3D
var _think := 0.0
var _rest := 0.0
var _t := 0.0
var _vel := Vector3.ZERO
var _last := Vector3.ZERO

func setup(g: GameManager, r: Routes, n: String, c: String, p: Vector3, what: String) -> Bot:
	game = g; routes = r; nick = n; code = c; job = what; feet = p
	g.add_child(self)
	mat = Assets.material("character"); var q := Tuning.color_of(c); mat.set_shader_parameter("tint", Vector3(q.r, q.g, q.b))
	body = Assets.part(self, "sloth_body", mat); head = Assets.part(self, "sloth_talk", mat); body.top_level = true; head.top_level = true
	for i in 2:
		var s := Assets.part(body, "spring", mat); s.position = _sh(i); s.rotation.y = 0.0 if i == 1 else PI; springs.append(s)
		set_arm(i, Arm.new(c))
	tag = Label3D.new(); tag.font_size = 72; tag.pixel_size = 0.0017; tag.outline_size = 20; tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED; tag.modulate = Tuning.color_of(c).linear_to_srgb().lightened(0.35); add_child(tag); tag.position.y = 0.52
	_think = randf() * 0.25; cool = randf_range(3.0, 6.0); tired = randf_range(3.0, 6.0); global_position = _eye(feet, false); _last = global_position
	for i in 2: hands[i] = _rest_hand(i)
	return self

func _sh(i: int) -> Vector3: return Vector3((-1.0 if i == 0 else 1.0) * 0.225, -0.234, 0.156)
func shoulder(i: int) -> Vector3: return body.global_transform * _sh(i)
func arm_count() -> int: return int(arms[0] != null) + int(arms[1] != null)
func is_out() -> bool: return state == B.OUT
static func _eye(f: Vector3, h: bool) -> Vector3: return f + Vector3.UP * (-0.45 if h else Tuning.BOT_EYE)
func dots() -> String: return "OUT" if is_out() else ["%d..." % ceili(ring) if ring > 0.0 else "0", "1", "2"][arm_count()]

func set_arm(i: int, a: Arm) -> void:
	arms[i] = a; if vis[i]: vis[i].queue_free(); vis[i] = null
	if a: vis[i] = ArmVisual.new(); add_child(vis[i]); vis[i].size = 0.66; vis[i].setup(a, i)
	springs[i].visible = a == null
	if a: ring = 0.0

## Somebody pulled an arm off. Returns it.
func take(i: int) -> Arm:
	var a: Arm = arms[i]; set_arm(i, null); pull[i] = null
	stun = 0.7; immune = 2.5; way.clear(); target = null; wind = 0.0
	if state == B.WIND: state = B.IDLE
	game.modes.release(self); game.audio.play("yelp", global_position, 2.0, randf_range(1.1, 1.4)); game.audio.play("rip", global_position, 2.0)
	if arm_count() == 0: ring = Tuning.LAST_CHANCE[mini(rings, 2)]; rings += 1
	return a

func gain(a: Arm) -> void: # keep it on an empty shoulder, else fling it away
	for i in 2: if arms[i] == null: set_arm(i, a); game.audio.play("snap", global_position, 0.0); return
	LooseArm.new().setup(game, a, global_position + Vector3.UP * 0.3, Vector3(randf_range(-3, 3), 3.5, randf_range(-3, 3)))

func out(fell := false) -> void:
	if state == B.OUT: return
	for i in 2: set_arm(i, null)
	state = B.OUT; way.clear(); leg = {}; ring = 0.0; visible = false; game.modes.release(self)
	game.audio.play("yelp", global_position, 3.0, 1.5); game.audio.play("pat", global_position, 3.0, 0.6); if game.modes.phase == Modes.P.PLAY: game.say(nick + (" FELL IN!" if fell else " IS OUT!"), 1.8)

func go(p: Vector3, ground := false) -> bool:
	if not leg.is_empty(): return false
	way = routes.path(feet, at, p, ground); return not way.is_empty()

func _next() -> void:
	if way.is_empty(): leg = {}; state = B.IDLE if state == B.GO else state; return
	leg = way.pop_front(); if job == "race": leg.p.x += lane
	from = feet; from_hang = hang; leg_t = 0.0; hop_i = -1
	if state != B.WIND: state = B.GO
	var a := _eye(from, from_hang); var b := _eye(leg.p, leg.hang); var d := a.distance_to(b)
	match leg.k:
		"leap": leg_len = Routes.arc_time(a, b, leg.h); game.audio.play("pat", feet, -6.0)
		"climb": leg_len = maxf(0.25, d / 1.5)
		_: leg_len = maxf(0.12, d / (speed if arm_count() > 0 else 1.1))
	var dir := b - a; if Vector2(dir.x, dir.z).length() > 0.1: yaw = atan2(-dir.x, -dir.z)
	if leg.k == "leap": _plant_at(from, 0.1)
	if job == "race" and leg.k == "leap" and randf() < 0.035 and game.modes.phase == Modes.P.PLAY: leg["miss"] = true

func _plant_at(p: Vector3, ahead: float) -> void:
	var b := Basis(Vector3.UP, yaw)
	for i in 2: plant[i] = p + b * Vector3(-0.27 if i == 0 else 0.27, 0.05, -ahead)

func _rest_hand(i: int) -> Vector3: return feet + (Vector3.UP * 0.02 if hang else Vector3.UP * 0.06) + Basis(Vector3.UP, yaw) * Vector3(-0.25 if i == 0 else 0.25, 0, 0.0 if hang else -0.25)

func _travel(dt: float) -> void:
	leg_t += dt; var u := minf(leg_t / leg_len, 1.0); var a := _eye(from, from_hang); var b := _eye(leg.p, leg.hang); var fw := Basis(Vector3.UP, yaw)
	var p := a.lerp(b, u); var goal: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
	match leg.k:
		"leap":
			p = Routes.arc(a, b, leg.h, u)
			for i in 2: goal[i] = plant[i] if u < 0.22 else p + fw * Vector3(-0.3 if i == 0 else 0.3, 0.12 - 0.5 * u, -0.45)
			if leg.has("miss") and u > 0.7: state = B.FLY; _vel = (b - a) / leg_len * 0.4; leg = {}; return
		"climb": # hand over hand
			if absf(b.y - a.y) > 0.6: p = Vector3(a.x, b.y, a.z).lerp(b, clampf(u * 4.0 - 3.0, 0, 1)) if u > 0.75 else a.lerp(Vector3(a.x, b.y, a.z), u / 0.75)
			var s := a.distance_to(b) * u / 0.45
			for i in 2:
				var k := floorf((s + i) / 2.0) * 2.0 - i + 1.0; var q := clampf(k * 0.45 / maxf(a.distance_to(b), 0.1), 0, 1)
				goal[i] = from.lerp(leg.p, q) + Vector3.UP * 0.02 if from_hang or leg.hang else p + fw * Vector3(-0.15 if i == 0 else 0.15, 0.35 if int(k) % 2 == 0 else 0.1, -0.3)
		_: # low arcs. The hands stay where they slapped until the body has swung past
			var n := maxi(1, roundi(a.distance_to(b) / 1.7)); var h := clampf(u * n, 0.0, n - 0.0001); var i0 := int(h); var f := h - i0; var hop := leg_len / n
			p.y += minf(0.42, 4.9 * hop * hop * 0.25 * 2.0) * 4.0 * f * (1.0 - f)
			if i0 != hop_i: hop_i = i0; _plant_at(from.lerp(leg.p, float(i0) / n), 0.38); game.audio.play("pat" if arm_count() > 0 else "squeak", p, -11.0)
			for i in 2: goal[i] = plant[i] if f < 0.55 else p + fw * Vector3(-0.27 if i == 0 else 0.27, -0.3 - 0.35 * f, -0.5)
	global_position = p
	for i in 2: hands[i] = hands[i].lerp(goal[i], minf(1.0, 22.0 * dt))
	if u >= 1.0:
		feet = leg.p; hang = leg.hang; at = leg.id; leg = {}; global_position = _eye(feet, hang)
		if job == "race" and not way.is_empty(): _rest = randf_range(0.5, 1.5) # catches its breath on every platform
		else: _next()

func _physics_process(dt: float) -> void:
	if state == B.OUT or is_queued_for_deletion(): return # one from the last round must not grab into the next
	_t += dt; immune = maxf(0.0, immune - dt); cool -= dt; _rest -= dt
	if state == B.FLY:
		_vel.y -= 9.8 * dt; global_position += _vel * dt
		for i in 2: hands[i] = global_position + Vector3(0.4 * (i * 2 - 1), 0.5 + 0.2 * sin(_t * 20.0 + i), 0)
		if global_position.y < Tuning.DROP_Y: out(true)
		return
	var playing := game.modes.phase == Modes.P.PLAY
	if ring > 0.0 and playing:
		ring -= dt
		if ring <= 0.0: out(); return
	if arm_count() < 2 and playing and job == "fight":
		for l in game.loose():
			if l.held_by < 0 and l.nearest(global_position + Vector3.DOWN * 0.4).distance_to(global_position + Vector3.DOWN * 0.4) < (0.5 if arm_count() == 0 else 0.62): var a: Arm = l.arm; l.queue_free(); gain(a); break
	if stun > 0.0: stun -= dt
	if not leg.is_empty(): _travel(dt)
	elif playing and stun <= 0.0 and _rest <= 0.0 and not way.is_empty() and state != B.WIND: _next()
	else:
		global_position = _eye(feet, hang)
		for i in 2: hands[i] = hands[i].lerp(_rest_hand(i), minf(1, 9 * dt))
	if state == B.WIND:
		if playing: _winding(dt)
		else: _give_up()
	_think -= dt
	if _think <= 0.0 and playing: _think = 0.25; think()

func _near(p) -> float: return global_position.distance_to(p.global_position)

func think() -> void:
	if stun > 0.0 or state == B.WIND: return
	match job:
		"race": _race()
		"flee": _flee()
		_: _fight()

func _race() -> void:
	speed = 2.1
	if leg.is_empty() and way.is_empty() and place == 0:
		if feet.z < -11.0: place = game.modes.finished(self)
		else: go(routes.pts[routes.pts.size() - 1])

func _flee() -> void: # you are HIM: get as far away as the map allows
	var h: Vector3 = game.player.global_position; var d := global_position.distance_to(h)
	if arm_count() == 0:
		if way.is_empty() and leg.is_empty(): _wander(true)
		return
	tired -= 0.25; speed = 1.6 if tired < 0.0 and d > 2.6 else 3.3 if d < 6.0 else 2.4
	if tired < -1.5: tired = randf_range(3.5, 6.0)
	if not leg.is_empty():
		if d < 3.0 and way.size() > 0 and way[0].p.distance_to(h) < feet.distance_to(h): way.clear()
		return
	if way.is_empty() and (d < 7.5 or randf() < 0.2):
		var best := -99.0; var pick: Array = []
		for k in 8: # the first step counts most: never start by running at him
			var p: Vector3 = routes.any(); var w: Array = routes.path(feet, at, p, false)
			if w.is_empty(): continue
			var step: Vector3 = w[0].p; var gain_d := Vector2(step.x - h.x, step.z - h.z).length() - Vector2(feet.x - h.x, feet.z - h.z).length()
			var s := p.distance_to(h) - 0.35 * p.distance_to(feet) + p.y * 0.6 + (3.0 * minf(gain_d, 1.5) if d < 6.0 else 0.0)
			if s > best: best = s; pick = w
		way = pick

func _wander(ground := false) -> void: go(routes.any(), ground)

func _best_arm(reach: float) -> LooseArm:
	var b: LooseArm = null; var bd := reach
	for l in game.loose(): if l.held_by < 0 and _near(l) < bd and l.linear_velocity.length() < 3.0: bd = _near(l); b = l
	return b

func _to_thing(p: Vector3, ground := false) -> bool:
	var s = routes.surface(p + Vector3.UP * 0.15); return s != null and go(s, ground)

func _fight() -> void:
	var n := arm_count(); speed = Tuning.BOT_SPEED
	if target != null and (not is_instance_valid(target) or target.arm_count() == 0 or hunt_t > 7.0): _give_up()
	if target != null: hunt_t += 0.25
	if target != null and _near(target) < Tuning.BOT_REACH * 0.95 and target.immune <= 0.0 and leg.is_empty(): state = B.WIND; wind = 0.0; way.clear(); game.audio.play("growl", global_position, -2.0, 1.8); return
	if not leg.is_empty():
		if target != null and way.size() > 1 and _near(target) < 2.5: way.clear()
		return
	if n < 2:
		var l := _best_arm(9.0)
		if l and _to_thing(l.global_position, n == 0): return
		if n == 0: _wander(true); return
	if target == null and cool <= 0.0: _pick_target()
	if target != null:
		speed = 3.0
		if _to_thing(target.global_position): return
	var danger = null
	for o in game.modes.others(self): if o.arm_count() > 0 and _near(o) < 2.2 and (o is Player or o.target == self): danger = o
	if danger != null or way.is_empty() and randf() < 0.35: _wander()

func _pick_target() -> void:
	var best := 99.0
	for o in game.modes.others(self):
		if o.arm_count() == 0 or o.immune > 0.0 or o is Player and not game.modes.may_rob_player(): continue
		var s := _near(o) * randf_range(0.6, 1.4) - (1.0 if o is Player else 0.0)
		if s < best: best = s; target = o
	hunt_t = 0.0
	if target is Player: game.modes.robber = self

func _give_up() -> void: target = null; cool = randf_range(2.0, 5.0); game.modes.release(self); if state == B.WIND: state = B.IDLE

func _winding(dt: float) -> void: # arms go up, you see it coming, then it grabs
	if target == null or not is_instance_valid(target): _give_up(); return
	wind += dt; var d: Vector3 = target.global_position - global_position; yaw = lerp_angle(yaw, atan2(-d.x, -d.z), minf(1, 10 * dt)); var b := Basis(Vector3.UP, yaw)
	for i in 2: hands[i] = hands[i].lerp(global_position + b * Vector3(-0.3 if i == 0 else 0.3, 0.45, -0.15) if wind < Tuning.WINDUP * 0.85 else target.global_position + Vector3.DOWN * 0.2, minf(1, 14 * dt))
	if wind < Tuning.WINDUP: return
	state = B.IDLE; var t = target
	if _near(t) < Tuning.BOT_REACH and t.immune <= 0.0 and t.arm_count() > 0: game.modes.bot_yoink(self, t)
	else: game.audio.play("pat", global_position, -4.0, 1.4)
	_give_up(); cool = randf_range(3.5, 7.0)

func _process(dt: float) -> void:
	if state == B.OUT: return
	var look := yaw; var scared := stun > 0.0 or ring > 0.0 or job == "flee" and game.modes.phase == Modes.P.PLAY and _near(game.player) < 4.5
	var v := (global_position - _last) / maxf(dt, 0.001); _last = global_position
	var by := Basis(Vector3.UP, yaw); var wob := Vector3(v.z, 0, -v.x).limit_length(6.0) * 0.03
	body.global_transform = body.global_transform.interpolate_with(Transform3D(Basis.from_euler(wob) * by, global_position + by * Vector3(0, -0.03, 0.04)), minf(1, 20 * dt)) if body.global_position.distance_to(global_position) < 1.0 else Transform3D(by, global_position)
	if target != null and is_instance_valid(target): var d: Vector3 = target.global_position - global_position; look = atan2(-d.x, -d.z)
	var turn := clampf(wrapf(look - yaw, -PI, PI), -1.1, 1.1) + (0.25 * sin(_t * 1.3) if v.length() < 0.2 else 0.0)
	head.global_transform = Transform3D(by * Basis(Vector3.UP, turn) * Basis(Vector3.BACK, 0.12 * sin(_t * 24.0) if stun > 0.0 else 0.0), body.global_transform * Vector3(0, 0.03, -0.04))
	mat.set_shader_parameter("open", 0.9 if scared or state == B.WIND else 0.0)
	mat.set_shader_parameter("probe", game.factory.probe(global_position))
	tag.text = "%s %s" % [nick, dots()] if state != B.WIND else "!"
	for i in 2:
		if vis[i] == null: continue
		var h := hands[i]; if pull[i] != null: h = pull[i]; pull[i] = null
		var up := state == B.WIND
		vis[i].pose(shoulder(i), Transform3D(by * Basis(Vector3.RIGHT, 0.9 if up else 0.0), h), by * Vector3(-0.6 if i == 0 else 0.6, -0.7, 0.45)); vis[i].light(game)
		vis[i].set_curl(Vector3.ONE * (0.8 if hang or not leg.is_empty() and leg.k == "climb" else 0.1))

func recolor(c: String) -> void: # never the same color as you
	code = c; var q := Tuning.color_of(c); mat.set_shader_parameter("tint", Vector3(q.r, q.g, q.b)); tag.modulate = q.linear_to_srgb().lightened(0.35)
	for i in 2: if arms[i]: set_arm(i, Arm.new(c))
