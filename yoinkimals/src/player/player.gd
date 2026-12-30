class_name Player extends CharacterBody3D
## Hand-driven movement. This node sits at the player's eyes; the capsule hangs below it.
## Each tick: hands sweep toward the real controllers, whatever they hit stays put, and the body moves the opposite way.
var game: Node
var rig: InputRig
var arms: Array = [null, null]                 ## Arm or null
var vis: Array = [null, null]                  ## ArmVisual
var twin: Array = [null, null]                 ## mirror copies
var hand_pos: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var hand_basis: Array[Basis] = [Basis(), Basis()]
var touching: Array[bool] = [false, false]
var anchored: Array[bool] = [false, false]
var anchor_vel: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var anchor_time: Array[float] = [0.0, 0.0]
var held: Array = [null, null]                 ## LooseArm or Loot
var pulling: Array = [null, null]              ## {what, slot / arm index}
var was_grip: Array[bool] = [false, false]
var no_grip := 0.0
var settle: Array[float] = [0.0, 0.0]          ## seconds a hand stays harmless after tracking (re)starts
var hop_cd := 0.0
var immune := 0.0
var turned := false
var turned_t := 0.0
var body_yaw := 0.0
var hist: Array[Vector3] = []
var hand_hist: Array = [[], []]
var body_vis: Node3D
var head_vis: Node3D
var mat: ShaderMaterial
var mouth_mat: ShaderMaterial
var lids: MeshInstance3D
var lid_mat: ShaderMaterial
var spring: Array = []
var mirror: Node3D
var tint := "940"
var _stride := 0.0
var _walked := false                             ## the speed you have came from the stick
var k := 1.0                                    ## body size: 1 as a sloth, HIM_SCALE when you play as him
var cap_shape: CollisionShape3D
var frozen := false
var blink := 2.0
var shape := SphereShape3D.new()
var _was_touch := false
var _off_floor := false
var _good := Vector3(-6.0, 0.85, 16.9)
var _ghost: Array[MeshInstance3D] = []

func setup(g: Node) -> void:
	game = g
	collision_layer = 2; collision_mask = 1
	motion_mode = CharacterBody3D.MOTION_MODE_GROUNDED
	floor_max_angle = deg_to_rad(50.0); safe_margin = 0.01
	var c := CollisionShape3D.new(); var s := CapsuleShape3D.new()
	s.radius = 0.19; s.height = 0.86; c.shape = s; c.position.y = -0.29; add_child(c); cap_shape = c
	shape.radius = Tuning.HAND_RADIUS
	mat = Assets.material("character"); mouth_mat = Assets.material("character"); lid_mat = Assets.material("character")
	body_vis = Node3D.new(); add_child(body_vis); body_vis.top_level = true
	Assets.part(body_vis, "sloth_body", mat)
	mirror = Node3D.new(); g.add_child(mirror)            # reflected copy behind the mirror frame
	Assets.part(mirror, "sloth_body", mat)
	head_vis = Node3D.new(); g.add_child(head_vis)
	Assets.part(head_vis, "sloth_head", mat); Assets.part(head_vis, "sloth_mouth", mouth_mat)
	lids = Assets.part(head_vis, "sloth_lids", lid_mat)
	for i in 2:
		var sp := Assets.part(body_vis, "spring", mat); sp.position = shoulder_local(i); sp.rotation.y = 0.0 if i == 1 else PI; spring.append(sp)
	set_tint(tint)

func set_tint(n: String) -> void:
	tint = n
	var c: Color = Tuning.ROTTEN if turned else Color(0.1, 0.075, 0.17) if k > 1.0 else Tuning.color_of(n)
	for m in [mat, mouth_mat, lid_mat]: m.set_shader_parameter("tint", Vector3(c.r, c.g, c.b))

## The color levers: your body and your own arms change, arms you took from others do not.
func set_code(c: String) -> void:
	set_tint(c)
	for i in 2: if arms[i] and arms[i].own: _own_color(i)
func _own_color(i: int) -> void:
	var a: Arm = arms[i]; a.color_name = tint; if a.rotten: return
	a.tint = Tuning.color_of(tint); vis[i].refresh(); twin[i].refresh()

func set_size(v: float) -> void:
	if v == k: return
	k = v; shape.radius = Tuning.HAND_RADIUS * k; cap_shape.shape.height = 0.86 * k; cap_shape.shape.radius = 0.19 * minf(k, 1.5); cap_shape.position.y = -0.29 * k
	rig.set_scale_k(k); set_tint(tint)

func shoulder_local(i: int) -> Vector3: return Vector3((-1.0 if i == 0 else 1.0) * 0.225, -0.234, 0.156)
func shoulder(i: int) -> Vector3: return body_vis.global_transform * shoulder_local(i)
func arm_count() -> int: return int(arms[0] != null) + int(arms[1] != null)
func rotten_count() -> int: return int(arms[0] != null and arms[0].rotten) + int(arms[1] != null and arms[1].rotten)
func strength() -> float:
	return (Tuning.ONE_ARM_BOOST if arm_count() == 1 else 1.0) * pow(Tuning.ROTTEN_BOOST, rotten_count())

func reset(at: Vector3, yaw: float) -> void:
	for i in 2:
		if held[i]: held[i].queue_free(); held[i] = null
		set_arm(i, Arm.new(tint, false, true)); pulling[i] = null; anchored[i] = false; touching[i] = false; was_grip[i] = false
	turned = false; set_tint(tint); immune = 3.0; velocity = Vector3.ZERO; hist.clear(); frozen = false
	rig.tick(0.0)
	if rig.vr:
		var hy := rig.head.basis.get_euler(EULER_ORDER_YXZ).y
		rig.global_transform = Transform3D(Basis(Vector3.UP, yaw - hy), Vector3.ZERO)
	else: rig.yaw = yaw; rig.pitch = 0.0; rig.global_transform = Transform3D(); rig.tick(0.0)
	teleport(at)
	body_yaw = yaw

## Tracking (re)started: keep the body where it is, and turn the world so the player faces the way the game wants.
func realign() -> void:
	rig.global_transform = Transform3D(Basis(Vector3.UP, body_yaw - rig.head.basis.get_euler(EULER_ORDER_YXZ).y), Vector3.ZERO)
	teleport(global_position); settle = [0.4, 0.4]

func teleport(at: Vector3) -> void:
	global_position = at; velocity = Vector3.ZERO
	rig.global_position += at - rig.global_transform * rig.head.origin
	for i in 2: hand_pos[i] = rig.global_transform * rig.hands[i].origin; anchored[i] = false
	if legal(at): _good = at
	reset_physics_interpolation()

func set_arm(i: int, a: Arm) -> void:
	arms[i] = a
	for l in [vis, twin]:
		if l[i]: l[i].queue_free(); l[i] = null
	if a:
		vis[i] = ArmVisual.new(); game.add_child(vis[i]); vis[i].size = Tuning.HAND_SIZE if k == 1.0 else 0.8; vis[i].setup(a, i, k > 1.0)
		twin[i] = ArmVisual.new(); game.add_child(twin[i]); twin[i].size = Tuning.HAND_SIZE; twin[i].setup(a, i)
	spring[i].visible = a == null

func attach(i: int, a: Arm) -> void:
	set_arm(i, a); hand_pos[i] = shoulder(i)
	if a.own: _own_color(i)
	game.audio.play("snap", shoulder(i), 2.0)
	rig.rumble(i, 1.0, 0.18); rig.rumble(1 - i, 0.4, 0.1)
	_check_turn()

## Removes an arm and returns it. The caller decides whether it drops, flies or lands on the monster.
func detach(i: int) -> Arm:
	var a: Arm = arms[i]
	drop_held(i); pulling[i] = null; anchored[i] = false; touching[i] = false
	set_arm(i, null)
	game.audio.play("rip", shoulder(i), 3.0)
	rig.rumble(1 - i, 1.0, 0.35); rig.rumble(i, 1.0, 0.5)
	_check_turn()
	return a

func _check_turn() -> void:
	var now := rotten_count() == 2
	if now and not turned:
		turned = true; turned_t = Tuning.TURNED_TIME; set_tint(tint)
		game.audio.play("turn", global_position, 3.0)
	elif not now and turned:
		turned = false; set_tint(tint); game.say("YOU'RE YOU AGAIN", 2.5)

func drop_held(i: int, vel := Vector3.ZERO) -> void:
	var l = held[i]
	if l == null: return
	held[i] = null; l.held_by = -1; l.freeze = false
	l.linear_velocity = vel; l.angular_velocity = Vector3(vel.z, 0, -vel.x) * 1.6

func throw_held(i: int, vel: Vector3) -> void:
	if held[i] is Loot: held[i].thrown(vel)
	drop_held(i, vel); no_grip = 0.15

func hold(i: int, l: RigidBody3D) -> void:
	if l.held_by >= 0 and held[l.held_by] == l: held[l.held_by] = null
	held[i] = l; l.held_by = i; l.held_time = 0.0
	l.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC; l.freeze = true
	rig.rumble(i, 0.6, 0.08); game.audio.play("squeak", hand_pos[i], -8.0)

func knock(v: Vector3, sec := 0.5) -> void:
	velocity = v; no_grip = sec; hist.clear(); _was_touch = false
	for i in 2: anchored[i] = false; pulling[i] = null

func _sweep(from: Vector3, motion: Vector3) -> Array: # [end point, hit?, normal, collider]
	var sp := get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape; q.collision_mask = 1; q.margin = 0.0
	# a cast that starts inside something reports no hit, so first back out of any overlap
	for k in 3:
		q.transform.origin = from
		var o := sp.get_rest_info(q)
		if o.is_empty(): break
		from += o.normal * maxf(shape.radius - (from - o.point).dot(o.normal) + 0.001, 0.001)
	q.transform.origin = from; q.motion = motion
	var f := sp.cast_motion(q)
	if f.is_empty() or f[0] >= 1.0: return [from + motion, false, Vector3.UP, null]
	q.motion = Vector3.ZERO; q.transform.origin = from + motion * f[1]; q.margin = 0.015
	var r := sp.get_rest_info(q)
	var n: Vector3 = r.get("normal", -motion.normalized())
	return [from + motion * f[0] + n * 0.001, true, n, instance_from_id(r.collider_id) if r.has("collider_id") else null]

func _shift(d: Vector3) -> Vector3: # move the body with collision, sliding along walls; returns what really happened
	var a := global_position
	for k in 3:
		if d.length() < 0.0002: break
		var c := move_and_collide(d, false, 0.01)
		if c == null: break
		d = c.get_remainder().slide(c.get_normal())
	return global_position - a

## True where a player can really be, never inside a wall.
static func legal(p: Vector3) -> bool:
	if p.y < 0.2: return false
	if p.x > 55.0: return p.x > 66.1 and p.x < 73.9 and absf(p.z) < 14.9 and p.y < 6.95       # shredder
	if p.x > 20.0: return p.x > 33.1 and p.x < 46.9 and absf(p.z) < 6.9 and p.y < 5.95       # pit
	if p.z > 9.0: return p.x > -12.9 and p.x < -1.1 and p.z > 10.1 and p.z < 18.9 and p.y < 3.15 # lobby
	return absf(p.x) < 12.9 and absf(p.z) < 8.9 and p.y < 6.95                               # factory hall

## Physics can squeeze a fast body between a prop and a wall. If that happens, go back to the last good spot.
func _stay_inside() -> void:
	if legal(global_position): _good = global_position; return
	var d := _good - global_position
	global_position = _good; rig.global_position += d; velocity *= 0.3; hist.clear()
	for i in 2: hand_pos[i] = rig.global_transform * rig.hands[i].origin; anchored[i] = false; settle[i] = 0.15

func target_y(i: int) -> float: return (rig.global_transform * rig.hands[i]).origin.y + Tuning.HAND_STEP * (game.settings.v.hands - 3) * k # where a hand wants to be

func _mean(k: int) -> Vector3:
	var s := Vector3.ZERO; k = mini(k, hist.size())
	for i in k: s += hist[hist.size() - 1 - i]
	return s / maxi(k, 1)

func _physics_process(dt: float) -> void:
	if rig == null or frozen: return
	rig.tick(dt)
	immune = maxf(0.0, immune - dt); no_grip = maxf(0.0, no_grip - dt); hop_cd = maxf(0.0, hop_cd - dt)
	_stay_inside()
	if rig.turn != 0.0:
		var pv := global_position
		rig.global_transform = Transform3D(Basis(), pv) * Transform3D(Basis(Vector3.UP, rig.turn), Vector3.ZERO) * Transform3D(Basis(), -pv) * rig.global_transform
		body_yaw += rig.turn
		for i in hist.size(): hist[i] = hist[i].rotated(Vector3.UP, rig.turn)
		for i in 2:
			if rig.smooth and anchored[i]: continue # a gentle turn must not make you drop the bar
			hand_pos[i] = pv + (hand_pos[i] - pv).rotated(Vector3.UP, rig.turn); anchored[i] = false
	# 1. follow the real head, blocked by walls
	var want := rig.global_transform * rig.head.origin
	_shift(want - global_position)
	rig.global_position += global_position - want
	# 2. hands
	var push := Vector3.ZERO; var n := 0; var belt := Vector3.ZERO
	var target: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
	for i in 2:
		var t := rig.global_transform * rig.hands[i]
		hand_basis[i] = t.basis.orthonormalized()
		var sh := shoulder(i); t.origin += Vector3.UP * Tuning.HAND_STEP * (game.settings.v.hands - 3) * k # MY HANDS on the desk
		target[i] = sh + (t.origin - sh).limit_length(Tuning.MAX_REACH * k)
		touching[i] = false
		settle[i] = maxf(settle[i] - dt, 0.0) if rig.hand_ok[i] else 0.3
		if arms[i] == null or settle[i] > 0.0: hand_pos[i] = target[i]; anchored[i] = false; continue
		if anchored[i]:
			hand_pos[i] += anchor_vel[i] * dt; anchor_time[i] += dt
			var slip_off := arm_count() == 1 and anchor_time[i] > Tuning.ONE_ARM_GRIP_TIME and not is_on_floor()
			if not rig.grip[i] or no_grip > 0.0 or slip_off or hand_pos[i].distance_to(target[i]) > Tuning.UNSTICK * 1.3 * k:
				anchored[i] = false
				if slip_off: no_grip = 0.4; game.say("ONE ARM CAN'T HANG ON", 1.2)
			else: touching[i] = true
		if not anchored[i]:
			if hand_pos[i].distance_to(target[i]) > Tuning.UNSTICK * k: hand_pos[i] = sh
			var m := target[i] - hand_pos[i] + Vector3.DOWN * 2.0 * Tuning.GRAVITY * dt * dt
			var r := _sweep(hand_pos[i], m)
			if r[1]:
				var c = r[3]; var calm: bool = c != null and c.has_meta("calm") # buttons stop your hand but never shove you
				touching[i] = not calm
				var vel: Vector3 = c.get_meta("vel", Vector3.ZERO) if c else Vector3.ZERO
				var rest: Vector3 = (target[i] - r[0]).slide(r[2]) * Tuning.SLIP + vel * dt
				var sp := (hand_pos[i] - target[i]).length() / dt
				hand_pos[i] = _sweep(r[0], rest)[0]
				if not hand_hist[i].is_empty() and hand_hist[i][-1] == 0.0 and sp > 1.0 and not calm:
					game.audio.play("pat", hand_pos[i], clampf(-20.0 + sp * 2.5, -20.0, -3.0))
					rig.rumble(i, clampf(sp * 0.09, 0.1, 0.6), 0.04)
					if sp > 3.4: game.noise(hand_pos[i], clampf(sp * 1.1, 0.0, 8.0))
			else: hand_pos[i] = target[i]
		hand_hist[i].append(1.0 if touching[i] else 0.0)
		if hand_hist[i].size() > 3: hand_hist[i].pop_front()
		if touching[i]: push += hand_pos[i] - target[i]; n += 1
	# 3. body
	var a0 := global_position
	var go := _walk_dir() # the left stick, along the floor
	if n > 0:
		var moved := _shift((push / n).limit_length(0.35 * k))
		rig.global_position += moved
		if go != Vector3.ZERO and not anchored[0] and not anchored[1] and test_move(global_transform, Vector3.DOWN * 0.3 * k): # a hand brushing the floor slides along instead of braking you
			var w := _shift(go * dt); rig.global_position += w
			for i in 2: hand_pos[i] += w
		hist.append(moved / dt)
		velocity = Vector3.ZERO; _walked = false
		_off_floor = push.y > 0.0
	else:
		if _was_touch and hist.size() > 0:
			# the speed you leave with: your recent speed, flight before the slap included, or the slap itself if that was faster
			var avg := _mean(Tuning.MEMORY); var hit := _mean(4)
			if hit.length() > avg.length(): avg = hit
			if avg.length() > Tuning.MIN_LAUNCH:
				var cap := Tuning.ONE_ARM_MAX if arm_count() == 1 else Tuning.MAX_LAUNCH * pow(Tuning.ROTTEN_BOOST, rotten_count()) * (1.15 if k > 1.0 else 1.0)
				if game.settings.v.jumps == 0: cap *= Tuning.GENTLE_LAUNCH
				velocity = (avg * Tuning.PUSH_BOOST * strength()).limit_length(cap)
				if _off_floor: velocity.y = maxf(velocity.y, Vector2(velocity.x, velocity.z).length() * Tuning.LIFT)
		velocity.y -= Tuning.GRAVITY * dt
		var flat_v := Vector3(velocity.x, 0, velocity.z); var strolling := go != Vector3.ZERO and flat_v.length() <= go.length() * 1.1
		if go == Vector3.ZERO and _walked and is_on_floor(): # let go of the stick = stop
			flat_v = flat_v.move_toward(Vector3.ZERO, 16.0 * dt); velocity.x = flat_v.x; velocity.z = flat_v.z; _walked = flat_v != Vector3.ZERO
		elif strolling: # full grip on the floor, a little steering in the air
			flat_v = flat_v.move_toward(go, (16.0 if is_on_floor() else 4.0) * dt); velocity.x = flat_v.x; velocity.z = flat_v.z; _walked = true; _steps(dt)
		elif is_on_floor():
			var f := exp(-Tuning.FLOOR_FRICTION * (3.5 if Vector2(velocity.x, velocity.z).length() < 0.7 else 1.0) * dt); velocity.x *= f; velocity.z *= f
		if arm_count() == 0 and rig.hop and is_on_floor() and hop_cd <= 0.0:
			hop_cd = Tuning.HOP_COOLDOWN
			var f2 := -(rig.global_basis * rig.head.basis).z; f2.y = 0
			velocity = f2.normalized() * Tuning.HOP_SPEED.x + Vector3.UP * Tuning.HOP_SPEED.y
			game.audio.play("squeak", global_position, -4.0, 0.7)
		var p0 := global_position
		move_and_slide()
		for k in get_slide_collision_count():
			var col := get_slide_collision(k).get_collider()
			if col and col.has_meta("vel"): belt = col.get_meta("vel")
		hist.append((global_position - p0) / dt - (flat_v if strolling else Vector3.ZERO)) # walking alone must not turn a light touch into a launch
		if belt != Vector3.ZERO: _shift(belt * dt)
		rig.global_position += global_position - p0
	while hist.size() > Tuning.MEMORY: hist.pop_front()
	_was_touch = n > 0
	if global_position.y < -3.0: teleport(game.modes.home)
	# free hands follow the body move immediately, so they never lag behind
	for i in 2:
		if arms[i] and not touching[i]: hand_pos[i] = _sweep(hand_pos[i], global_position - a0)[0]
	_stay_inside()
	_grips(dt)
	if turned:
		turned_t -= dt
		if turned_t <= 0.0: game.modes.finish("lose", "YOU TURNED INTO HIM")

func _walk_dir() -> Vector3:
	if rig.walk == Vector2.ZERO: return Vector3.ZERO
	var f := -(rig.global_basis * rig.head.basis).z; f.y = 0
	if f.length() < 0.2: f = -(Basis(Vector3.UP, body_yaw)).z # looking straight down or up
	f = f.normalized(); var side := f.cross(Vector3.UP)
	return (f * rig.walk.y + side * rig.walk.x) * Tuning.WALK_SPEED * (1.25 if k > 1.0 else 1.0) * (Tuning.WALK_NO_ARMS if arm_count() == 0 else 1.0)

func _steps(dt: float) -> void:
	if not is_on_floor(): return
	_stride += Vector2(velocity.x, velocity.z).length() * dt
	if _stride > 0.75 * k: _stride = 0.0; game.audio.play("pat", global_position + Vector3.DOWN * 0.7 * k, -16.0, 0.8); game.noise(global_position, 2.0)

func _grips(dt: float) -> void:
	for i in 2:
		if not is_instance_valid(held[i]): held[i] = null # whatever was in this hand is gone
		var g: bool = rig.grip[i] and arms[i] != null and no_grip <= 0.0
		if g and not was_grip[i]: _grab(i)
		elif not g and was_grip[i]:
			if held[i] is Loot: held[i].thrown(_throw_vel(i))
			if held[i]: drop_held(i, _throw_vel(i))
			pulling[i] = null
		elif g and held[i] == null and pulling[i] == null and not anchored[i]: _grab(i, true)
		was_grip[i] = g
		if vis[i]: vis[i].set_curl(rig.curl[i])
		if twin[i]: twin[i].set_curl(rig.curl[i])
		hand_hist2(i, dt)
		if held[i]:
			var l = held[i]
			l.global_transform = Transform3D(hand_basis[i] * Basis(Vector3.UP, PI * 0.5 * (1 if i == 1 else -1)), hand_pos[i] + hand_basis[i] * Vector3(0, -0.06, -0.12) * k)
			if l is LooseArm and l.held_time > 0.3:
				for k in 2:
					if arms[k] == null and minf(l.socket_end().distance_to(shoulder(k)), hand_pos[i].distance_to(shoulder(k))) < Tuning.SNAP_RADIUS:
						var a: Arm = l.arm
						held[i] = null; l.queue_free(); attach(k, a); game.on_attached(a); break
		if pulling[i]: _pull(i)
	if arm_count() == 0: # no hands left: hop onto an arm and it magnetically clunks on
		for l in game.loose():
			if l.held_by < 0 and l.nearest(global_position + Vector3.DOWN * 0.5).distance_to(global_position + Vector3.DOWN * 0.5) < 0.5:
				var a: Arm = l.arm; l.queue_free(); attach(1, a); game.on_attached(a); break

var _ph: Array = [[], []]
func hand_hist2(i: int, dt: float) -> void:
	_ph[i].append(hand_pos[i] / dt)
	if _ph[i].size() > 6: _ph[i].pop_front()
func _throw_vel(i: int) -> Vector3:
	if _ph[i].size() < 2: return Vector3.ZERO
	return ((_ph[i][-1] - _ph[i][0]) / (_ph[i].size() - 1) * 1.35).limit_length(12.0)

func _grab(i: int, hold_only := false) -> void:
	var p := hand_pos[i] + hand_basis[i] * Vector3(0, -0.02, -0.06) * k
	var r := Tuning.GRAB_RADIUS * (1.0 if rig.vr else 1.7) * k
	var m: Monster = game.monster
	if game.modes.phase == Modes.P.LOBBY:
		if not hold_only:
			for q in 3: if game.station.knob(q).distance_to(p) < (0.14 if rig.vr else 0.3) and not (pulling[1 - i] != null and pulling[1 - i].get("lever", -1) == q): _start_pull(i, {"what": "lever", "lever": q}); return
		for q in 4:
			var v: ArmVisual = game.lobby.posts[q].vis
			if v and Geometry3D.get_closest_point_to_segment(p, v.shoulder_w, v.wrist_w).distance_to(p) < r: _start_pull(i, {"what": "post", "slot": q}); return
	var near := r; var prey: Bot = null; var limb := 0
	for b in game.modes.bots:
		if b.is_out() or b.job == "race" or game.modes.phase != Modes.P.PLAY: continue
		for q in 2: if b.vis[q]:
			var bd: float = Geometry3D.get_closest_point_to_segment(p, b.vis[q].shoulder_w, b.vis[q].wrist_w).distance_to(p)
			if bd < near: near = bd; prey = b; limb = q
	if prey: _start_pull(i, {"what": "bot", "bot": prey, "slot": limb}); return
	if m.heart_open() and m.heart_pos().distance_to(p) < r: _start_pull(i, {"what": "heart"}); return
	var best := r; var slot := -1
	for k in m.stolen.size():
		if m.stolen[k]:
			var d: float = Geometry3D.get_closest_point_to_segment(p, m.stolen_vis[k].shoulder_w, m.stolen_vis[k].wrist_w).distance_to(p)
			if d < best: best = d; slot = k
	if slot >= 0: _start_pull(i, {"what": "stolen", "slot": slot}); return
	var pick: RigidBody3D = null; best = r
	for l in game.loose() + game.loot():
		if l.held_by == i: continue
		var d: float = l.nearest(p).distance_to(p)
		if d < best: best = d; pick = l
	if pick: hold(i, pick); return
	if hold_only and not (touching[i]): return
	# grip the world: rails, shelves, pipes, blocks
	var q := PhysicsShapeQueryParameters3D.new(); var s := SphereShape3D.new(); s.radius = 0.12; q.shape = s; s.radius *= k
	q.transform.origin = hand_pos[i]; q.collision_mask = 1
	for c in get_world_3d().direct_space_state.intersect_shape(q, 4):
		if c.collider.get_meta("grab", false):
			anchored[i] = true; anchor_vel[i] = c.collider.get_meta("vel", Vector3.ZERO); anchor_time[i] = 0.0
			rig.rumble(i, 0.5, 0.05); return
	# nothing else in reach and you grip your own shoulder: start pulling that arm off
	if not hold_only and k == 1.0 and game.modes.phase != Modes.P.LOBBY and arms[1 - i] and not anchored[1 - i] and p.distance_to(shoulder(1 - i)) < 0.2: _start_pull(i, {"what": "self"}); return

func _start_pull(i: int, d: Dictionary) -> void:
	d["from"] = hand_pos[i]; pulling[i] = d
	rig.rumble(i, 0.8, 0.1); game.audio.play("squeak", hand_pos[i], -2.0, 0.8)

func _pull(i: int) -> void:
	var d: Dictionary = pulling[i]; var m: Monster = game.monster; var at := Vector3.ZERO; var need := Tuning.YOINK_PULL * k
	if d.what == "lever":
		if game.modes.phase != Modes.P.LOBBY or game.station.knob(d.lever).distance_to(hand_pos[i]) > 0.45: pulling[i] = null; return
		game.station.drag(d.lever, hand_pos[i]); return
	match d.what:
		"heart":
			if not m.heart_open(): pulling[i] = null; return
			at = m.heart_pos()
			if not d.has("rest"): d["rest"] = at.distance_to(hand_pos[i])
		"stolen":
			if m.stolen[d.slot] == null: pulling[i] = null; return
			at = m.stolen_vis[d.slot].shoulder_w
			if not d.has("rest"): d["rest"] = at.distance_to(hand_pos[i])
		"post":
			var post: Dictionary = game.lobby.posts[d.slot]
			if post.vis == null or game.modes.phase != Modes.P.LOBBY: pulling[i] = null; return
			at = post.base; post.pull = hand_pos[i]; need = 0.24 # lobby arms come off easily
			if not d.has("rest"): d["rest"] = at.distance_to(hand_pos[i])
		"bot":
			if not is_instance_valid(d.bot) or d.bot.arms[d.slot] == null or game.modes.phase != Modes.P.PLAY: pulling[i] = null; return
			at = d.bot.shoulder(d.slot); d.bot.pull[d.slot] = hand_pos[i]
			if not d.has("rest"): d["rest"] = at.distance_to(hand_pos[i])
		"self":
			if arms[1 - i] == null: pulling[i] = null; return
			at = shoulder(1 - i); need = Tuning.SELF_PULL
	var stretch := at.distance_to(hand_pos[i]) - float(d.get("rest", 0.0))
	d["stretch"] = stretch
	if d.what == "stolen": m.stretch(d.slot, hand_pos[i])
	elif d.what == "heart": m.heart_pull = hand_pos[i]
	if stretch > 0.04: rig.rumble(i, clampf(stretch / need, 0.1, 1.0), 0.03)
	if stretch < need: return
	pulling[i] = null
	match d.what:
		"heart": game.win()
		"post": game.yoink_post(d.slot, i)
		"bot": game.yoink_from_bot(d.bot, d.slot, i)
		"stolen": game.yoink_from_monster(d.slot, i)
		"self":
			var a := detach(1 - i)
			hold(i, LooseArm.new().setup(game, a, hand_pos[i], Vector3.ZERO, 1 - i))

func _process(dt: float) -> void:
	if rig == null: return
	var hb := rig.global_basis * rig.head.basis
	var fwd := -hb.z; if absf(fwd.y) > 0.9: fwd = hb.y * -signf(fwd.y)
	body_yaw = lerp_angle(body_yaw, atan2(-fwd.x, -fwd.z), 1.0 - exp(-10.0 * dt))
	var by := Basis(Vector3.UP, body_yaw)
	var wob := Vector3(velocity.z, 0, -velocity.x) * 0.02
	body_vis.global_transform = Transform3D(Basis.from_euler(Vector3(wob.x, 0, wob.z)) * by * Basis.from_scale(Vector3.ONE * k), global_position + by * Vector3(0, -0.03, 0.04) * k)
	var p: Vector3 = game.factory.probe(global_position)
	for m in [mat, mouth_mat, lid_mat]: m.set_shader_parameter("probe", p)
	var v: float = game.voice.level
	mouth_mat.set_shader_parameter("open", maxf(v, 0.9 if immune > 1.8 and arm_count() < 2 else 0.0))
	blink -= dt
	if blink < 0.0: blink = randf_range(1.8, 4.5)
	lids.visible = blink < 0.13 and v < 0.7 # closed eyes, shown only for a blink
	for i in 2:
		if vis[i]:
			var pole := by * Vector3(-0.6 if i == 0 else 0.6, -0.7, 0.45)
			var h := Transform3D(hand_basis[i], hand_pos[i] + hand_basis[i].z * 0.045 * k) # the contact point is the palm, not the wrist
			vis[i].pose(shoulder(i), h, pole); vis[i].light(game)
	# mirror: only drawn when you are near it
	var near := global_position.x < -6.5 and global_position.z > 9.4
	mirror.visible = near; head_vis.visible = near
	for i in 2: if twin[i]: twin[i].visible = near
	if near:
		var refl := Transform3D(Basis.from_scale(Vector3(-1, 1, 1)), Vector3(-26.0, 0, 0))
		mirror.global_transform = refl * body_vis.global_transform
		head_vis.global_transform = refl * Transform3D(hb, global_position)
		for i in 2:
			if twin[i]:
				for q in [[twin[i].upper, vis[i].upper], [twin[i].fore, vis[i].fore], [twin[i].hand, vis[i].hand]]:
					q[0].global_transform = refl * q[1].global_transform; q[0].visible = near
				twin[i].mat.set_shader_parameter("probe", p)
	else:
		for i in 2: if twin[i]: for q in [twin[i].upper, twin[i].fore, twin[i].hand]: q.visible = false
