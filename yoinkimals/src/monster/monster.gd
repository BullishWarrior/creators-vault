class_name Monster extends Node3D
## HIM. A state machine that walks on two giant arms and wears everyone else's.
enum S {IDLE, PATROL, INVESTIGATE, CHASE, GRAB, RECOVER, SEARCH, STUN, SLAM, DEAD, SLEEP, NOTICE}
const NAMES := ["IDLE", "PATROL", "INVESTIGATE", "CHASE", "GRAB", "RECOVER", "SEARCH", "STUN", "SLAM", "DEAD", "SLEEP", "NOTICE"]
const SHOULDER_H := 1.72
const AL := 0.95
# where stolen arms are plugged in (monster space, relative to shoulder centre) and which way they dangle
const SLOTS := [[Vector3(-0.5, -0.42, 0.1), Vector3(-0.8, -0.1, 0.5)], [Vector3(0.5, -0.42, 0.1), Vector3(0.8, -0.1, 0.5)], [Vector3(0.0, -0.1, 0.62), Vector3(0.15, 0.1, 1.0)], [Vector3(-0.42, -0.78, 0.22), Vector3(-0.8, -0.25, 0.6)], [Vector3(0.42, -0.78, 0.22), Vector3(0.8, -0.25, 0.6)], [Vector3(0.1, 0.62, 0.35), Vector3(0.3, 1.0, 0.5)]]
var game: Node
var state := S.PATROL
var t := 0.0                 ## time in state
var ai := true
var yaw := 0.0
var stolen: Array = []       ## Arm or null, one per slot
var stolen_vis: Array = []
var _stretch: Array = []     ## Vector3 or null: a player is pulling this arm
var heart_pull = null
var last_seen := Vector3.ZERO
var goal := Vector3.ZERO
var suspicion := 0.0
var path: PackedVector2Array
var repath := 0.0
var astar := AStarGrid2D.new()
var speed := 0.0
var unreachable := 0.0
var stun_len := 2.4
var search_left := 0
var root: Node3D
var head: Node3D
var plate: MeshInstance3D
var heart: MeshInstance3D
var heart_mat: ShaderMaterial
var mat: ShaderMaterial
var mouth_mat: ShaderMaterial
var limbs: Array = []        ## [{upper, fore, hand, plant, from, k}]
var gait := 0.0
var clock := 0.0
var breath: AudioStreamPlayer3D
var growl := 3.0
var struck := false
var distracted := 0.0
var zzz: Label3D
var eyeball: MeshInstance3D
var eye_mat := Assets.material("character")
var rots := false            ## arms he wears go rotten (off in every mode right now)

func setup(g: Node) -> void:
	game = g
	mat = Assets.material("character"); mouth_mat = Assets.material("character"); heart_mat = Assets.material("character")
	heart_mat.set_shader_parameter("emit", 1.6)
	root = Node3D.new(); add_child(root)
	Assets.part(root, "monster_body", mat)
	plate = Assets.part(root, "monster_plate", mat)
	heart = Assets.part(root, "heart", heart_mat)
	head = Node3D.new(); root.add_child(head)
	Assets.part(head, "monster_head", mat); Assets.part(head, "monster_mouth", mouth_mat)
	for s in ["l", "r"]:
		var d := {"upper": Assets.part(self, "monster_upper", mat), "fore": Assets.part(self, "monster_fore", mat), "hand": Assets.part(self, "monster_hand_" + s, mat), "plant": Vector3.ZERO, "from": Vector3.ZERO, "cur": Vector3.ZERO, "k": 1.0}
		for q in ["upper", "fore", "hand"]: d[q].top_level = true
		limbs.append(d)
	for i in SLOTS.size(): stolen.append(null); stolen_vis.append(null); _stretch.append(null)
	eyeball = Assets.part(head, "monster_eye", eye_mat)
	zzz = Label3D.new(); zzz.text = "Z z z"; zzz.font_size = 120; zzz.pixel_size = 0.0028; zzz.billboard = BaseMaterial3D.BILLBOARD_ENABLED; zzz.modulate = Color(0.75, 0.9, 1.0); add_child(zzz)
	breath = game.audio.loop3d("heart", root, Vector3(0, -0.4, -0.3), -14.0, 9.0)

func build_nav() -> void: # grid path-finding: a cell is blocked if his body would touch something there
	astar.region = Rect2i(0, 0, 52, 36); astar.cell_size = Vector2(0.5, 0.5); astar.offset = Vector2(-12.75, -8.75)
	astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; astar.update()
	var q := PhysicsShapeQueryParameters3D.new(); var s := CylinderShape3D.new(); s.radius = 0.5; s.height = 1.7
	q.shape = s; q.collision_mask = 1
	for x in 52: for z in 36:
		q.transform.origin = Vector3(-12.75 + x * 0.5, 1.15, -8.75 + z * 0.5)
		astar.set_point_solid(Vector2i(x, z), not get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty())

func cell(p: Vector3) -> Vector2i: # nearest walkable cell
	var c := Vector2i(clampi(roundi((p.x + 12.75) * 2), 0, 51), clampi(roundi((p.z + 8.75) * 2), 0, 35))
	if not astar.is_point_solid(c): return c
	for r in range(1, 9):
		var best := Vector2i(-1, -1); var bd := 1e9
		for x in range(-r, r + 1): for z in range(-r, r + 1):
			if maxi(absi(x), absi(z)) != r: continue
			var k := c + Vector2i(x, z)
			if astar.is_in_boundsv(k) and not astar.is_point_solid(k):
				var d := Vector2(astar.get_point_position(k)).distance_to(Vector2(p.x, p.z))
				if d < bd: bd = d; best = k
		if best.x >= 0: return best
	return c

func reset(at: Vector3) -> void:
	global_position = at; yaw = 0.0
	for i in stolen.size(): _clear(i)
	var names := ["pink", "cyan", "green", "blue", "yellow", "purple"]; names.shuffle()
	for i in 2: wear(Arm.new(names[i]))
	visible = true; ai = false
	set_state(S.SLEEP); suspicion = 0.0; heart.visible = true; root.visible = true
	for i in 2: limbs[i].plant = _rest(i); limbs[i].cur = _rest(i); limbs[i].k = 1.0

## Out of the game: hidden, silent, nothing to grab.
func park() -> void:
	for i in stolen.size(): _clear(i)
	ai = false; visible = false; set_state(S.DEAD); global_position = Vector3(10.0, 0, -4.6); breath.volume_db = -80.0

## Every now and then he smells where you are, so hiding in one spot forever does not work.
func sniff() -> void:
	if not ai or state in [S.CHASE, S.GRAB, S.STUN, S.RECOVER, S.SLAM, S.DEAD, S.NOTICE, S.SLEEP]: return
	goal = game.player.global_position; set_state(S.INVESTIGATE); game.audio.play("growl", eye(), 9.0, 0.6); game.say("SNIFF SNIFF... HE SMELLS YOU", 2.0)

## Open floor about this far from p.
func open_spot(p: Vector3, d: float) -> Vector3:
	var a0 := randf() * TAU
	for k in 12:
		var q := p + Vector3(cos(a0 + k * TAU / 12), 0, sin(a0 + k * TAU / 12)) * d; q.y = 0.6
		if absf(q.x) < 12.4 and absf(q.z) < 8.4 and not astar.is_point_solid(Vector2i(clampi(roundi((q.x + 12.75) * 2), 0, 51), clampi(roundi((q.z + 8.75) * 2), 0, 35))) and (k > 8 or _clear_line(p, q)): return Vector3(q.x, 0, q.z)
	var c := Vector2(astar.get_point_position(cell(p))); return Vector3(c.x, 0, c.y)

func arm_total() -> int:
	var n := 0
	for a in stolen: if a: n += 1
	return n
func reach() -> float: return Tuning.BASE_REACH + Tuning.REACH_PER_ARM * arm_total()
func heart_open() -> bool: return arm_total() == 0 and state != S.DEAD
func heart_pos() -> Vector3: return root.global_transform * Vector3(0, -0.41, -0.5)
func eye() -> Vector3: return global_position + Vector3(0, 2.25, 0) + _fwd() * 0.4
func _fwd() -> Vector3: return Vector3(-sin(yaw), 0, -cos(yaw))
func _clear(i: int) -> void:
	stolen[i] = null; _stretch[i] = null
	if stolen_vis[i]: stolen_vis[i].queue_free(); stolen_vis[i] = null

func wear(a: Arm) -> int:
	for i in stolen.size():
		if stolen[i] == null:
			a.worn = 0.0; stolen[i] = a
			var v := ArmVisual.new(); game.add_child(v); v.setup(a, i % 2); v.size = 1.0; stolen_vis[i] = v
			return i
	return -1

func take(slot: int) -> Arm:
	var a: Arm = stolen[slot]; _clear(slot)
	stun(Tuning.STUN_LAST if arm_total() == 0 else Tuning.STUN_YOINK)
	return a

func stretch(slot: int, p: Vector3) -> void: _stretch[slot] = p

func set_state(s: S) -> void: state = s; t = 0.0; struck = false
func stun(sec: float) -> void:
	stun_len = sec; set_state(S.STUN); game.audio.play("shriek", global_position + Vector3.UP * 2, 4.0)

func safe() -> bool: return game.player.global_position.z > Tuning.SAFE_Z
## A quacking decoy beats everything except a grab he already started.
func lure(p: Vector3) -> void:
	if not ai or p.z > Tuning.SAFE_Z or state in [S.GRAB, S.STUN, S.RECOVER, S.DEAD, S.SLAM] or global_position.distance_to(p) > 13.0: return
	distracted = 1.6; suspicion = 0.0; goal = p
	if state != S.INVESTIGATE: set_state(S.INVESTIGATE)

func wake() -> void:
	if state == S.SLEEP: suspicion = 0.0; goal = Vector3(-4, 0, 4); set_state(S.PATROL); game.audio.play("roar", eye(), 5.0, 0.75); game.say("HE'S AWAKE", 2.0)

func hear(p: Vector3, loud: float) -> void:
	if p.z > Tuning.SAFE_Z: return
	if state == S.SLEEP:
		if ai and global_position.distance_to(p) < loud * 0.7: wake(); goal = p; set_state(S.INVESTIGATE)
		return
	if not ai or state in [S.CHASE, S.GRAB, S.STUN, S.RECOVER, S.SLAM, S.DEAD, S.NOTICE]: return
	if global_position.distance_to(p) < loud: goal = p; set_state(S.INVESTIGATE)

func can_see() -> bool:
	var pl: Player = game.player
	if pl.turned or safe(): return false
	var to := pl.global_position - eye(); var flat := Vector3(to.x, 0, to.z)
	if to.length() > Tuning.SIGHT or flat.normalized().dot(_fwd()) < Tuning.FOV_DOT: return false
	return _clear_line(eye(), pl.global_position) or _clear_line(eye(), pl.global_position + Vector3.DOWN * 0.45)

func _clear_line(a: Vector3, b: Vector3) -> bool:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1)).is_empty()

func _move(to: Vector3, sp: float, dt: float) -> bool: # returns true once arrived
	repath -= dt
	if repath <= 0.0 or path.is_empty():
		repath = 0.35; path = astar.get_point_path(cell(global_position), cell(to), true)
		if path.size() > 1: path.remove_at(0)
	if path.is_empty(): return true
	var me := Vector2(global_position.x, global_position.z)
	while path.size() > 1 and me.distance_to(path[0]) < 0.35: path.remove_at(0)
	var d := path[0] - me
	if path.size() == 1 and d.length() < 0.3: speed = 0.0; return true
	speed = move_toward(speed, sp, dt * 5.0)
	var step := d.limit_length(speed * dt); global_position += Vector3(step.x, 0, step.y)
	_face(Vector3(d.x, 0, d.y), 5.0, dt)
	return false

func _face(d: Vector3, k: float, dt: float) -> void:
	if d.length() > 0.05: yaw = lerp_angle(yaw, atan2(-d.x, -d.z), 1.0 - exp(-k * dt))

func _physics_process(dt: float) -> void:
	if not game.ready_to_play: return
	t += dt; clock += dt
	if game.over or not ai:
		if not game.over: _worn(dt)
		speed = 0.0; return
	_worn(dt)
	var pl: Player = game.player
	var dist := Vector2(pl.global_position.x - global_position.x, pl.global_position.z - global_position.z).length()
	var sees := can_see()
	if state in [S.IDLE, S.PATROL, S.INVESTIGATE, S.SEARCH]:
		var near := not pl.turned and not safe() and dist < Tuning.SMELL and _clear_line(global_position + Vector3.UP * 1.6, pl.global_position)
		distracted -= dt
		if distracted <= 0.0: suspicion = clampf(suspicion + dt * (2.6 * (1.4 - dist / Tuning.SIGHT) if sees else (4.0 if near else -0.5)), 0.0, 1.0)
		if suspicion >= 1.0:
			set_state(S.NOTICE); last_seen = pl.global_position; unreachable = 0.0
			game.audio.play("roar", eye(), 6.0); game.on_spotted()
	match state:
		S.SLEEP:
			speed = 0.0
			if game.inside_time > Tuning.SLEEP_TIME: wake()
		S.NOTICE: # he stands up and roars first, so you always get a head start
			speed = 0.0; _face(pl.global_position - global_position, 6.0, dt); last_seen = pl.global_position
			if t > Tuning.NOTICE_TIME: set_state(S.CHASE)
		S.IDLE:
			speed = 0.0
			if t > 1.8: goal = Vector3(randf_range(-11, 11), 0, randf_range(-7, 7)); set_state(S.PATROL)
		S.PATROL:
			var l := _spot_arm()
			if l: goal = l.global_position; set_state(S.INVESTIGATE)
			elif _move(goal, Tuning.PATROL_SPEED, dt) or t > 16.0: set_state(S.IDLE)
		S.INVESTIGATE:
			_collect()
			if _move(goal, Tuning.INVESTIGATE_SPEED, dt) or t > 12.0: search_left = 2; _next_search(goal)
		S.SEARCH:
			_collect()
			if _move(goal, Tuning.INVESTIGATE_SPEED, dt):
				yaw += sin(clock * 2.2) * dt * 1.6 # look around
				if t > 2.6:
					search_left -= 1
					if search_left <= 0: set_state(S.IDLE); suspicion = 0.0
					else: _next_search(global_position)
			elif t > 10.0: set_state(S.IDLE)
		S.CHASE:
			if sees: last_seen = pl.global_position; suspicion = 1.0
			else: suspicion -= dt * 0.4
			if pl.turned or safe(): suspicion = 0.0; search_left = 1; _next_search(Vector3(-6, 0, 5)); return
			var arrived := _move(last_seen, Tuning.CHASE_SPEED * Tuning.HIM_SPEEDS[game.settings.v.him] + Tuning.SPEED_PER_ARM * arm_total() + (0.5 if heart_open() else 0.0), dt)
			if dist < reach() * 0.92 and _reachable(): set_state(S.GRAB); game.audio.play("growl", eye(), 5.0, 1.2); return
			var perched: bool = pl.global_position.y > 1.9 and dist < 4.0 # he can smell you up there
			if perched: suspicion = maxf(suspicion, 0.3)
			if (sees or perched) and arrived or (sees and dist < 2.6 and not _reachable()):
				unreachable += dt
				if unreachable > 2.6: unreachable = 0.0; set_state(S.SLAM); game.audio.play("roar", eye(), 6.0, 0.8)
			if suspicion <= 0.0 or (arrived and not sees and not perched): search_left = 3; _next_search(last_seen)
		S.GRAB: # readable wind-up, then the swipe
			speed = 0.0; _face(pl.global_position - global_position, 4.0 if t < Tuning.WINDUP * 0.7 else 0.0, dt)
			if t >= Tuning.WINDUP and not struck:
				struck = true
				var to := pl.global_position - global_position; to.y = 0
				if dist < reach() and not safe() and _reachable() and to.normalized().dot(_fwd()) > 0.25 and pl.immune <= 0.0 and not pl.turned:
					game.monster_catch(); set_state(S.RECOVER)
				else: game.audio.play("step", global_position, 0.0, 1.3)
			if state == S.GRAB and t > Tuning.WINDUP + 0.75: set_state(S.CHASE)
		S.RECOVER: # he stops to admire his new arm
			speed = 0.0
			if t > Tuning.ESCAPE_TIME: suspicion = 0.4; search_left = 2; _next_search(last_seen)
		S.STUN:
			speed = 0.0
			if t > stun_len: suspicion = 1.0; last_seen = pl.global_position; set_state(S.CHASE) if not safe() else set_state(S.IDLE); game.audio.play("roar", eye(), 6.0)
		S.SLAM: # you are out of reach, so he shakes you off
			speed = 0.0; _face(pl.global_position - global_position, 4.0, dt)
			if t > 1.1 and not struck:
				struck = true; game.audio.play("step", global_position, 8.0, 0.7)
				if dist < 5.5 and pl.global_position.y > 1.3:
					var d := pl.global_position - global_position; d.y = 0
					pl.knock(-d.normalized() * 1.2 + Vector3(randf_range(-1, 1), 1.0, randf_range(-1, 1)), 1.1); game.say("HE SHOOK YOU OFF", 1.5)
			if t > 1.9: set_state(S.CHASE)
	zzz.visible = state == S.SLEEP; zzz.position = Vector3(0.35, 2.5 + 0.08 * sin(clock * 1.4), 0.0)
	growl -= dt
	if growl < 0.0 and state == S.SLEEP: growl = 3.4; game.audio.play("growl", eye(), -6.0, 0.5) # snoring
	if growl < 0.0 and state not in [S.STUN, S.DEAD]:
		growl = randf_range(4.0, 9.0) if state != S.CHASE else randf_range(2.0, 3.5); game.audio.play("growl", eye(), 0.0)

func _reachable() -> bool:
	var p: Vector3 = game.player.global_position
	return p.y - 0.45 < 2.35 + 0.1 * arm_total() and (_clear_line(global_position + Vector3.UP * 1.7, p) or _clear_line(global_position + Vector3.UP * 1.7, p + Vector3.DOWN * 0.45))

func _next_search(around: Vector3) -> void: # checks the hiding places closest to where he lost you
	var h: Array = game.factory.hides.duplicate(); h.sort_custom(func(a, b): return a.distance_to(around) < b.distance_to(around))
	goal = h[randi() % 2] if randf() < 0.65 and h[0].distance_to(around) < 6.0 else around + Vector3(randf_range(-3, 3), 0, randf_range(-3, 3))
	set_state(S.SEARCH)

func _spot_arm() -> LooseArm: # thrown arms work as bait
	if arm_total() >= Tuning.MAX_ARMS: return null
	for l in game.loose():
		if l.held_by < 0 and l.global_position.z < Tuning.SAFE_Z and l.global_position.y < 1.0 and l.global_position.distance_to(global_position) < 5.0 and _clear_line(eye(), l.global_position + Vector3.UP * 0.15): return l
	return null

func _collect() -> void:
	for l in game.loose():
		if l.held_by < 0 and l.global_position.y < 1.6 and Vector2(l.global_position.x - global_position.x, l.global_position.z - global_position.z).length() < 1.3 and arm_total() < Tuning.MAX_ARMS:
			wear(l.arm); l.queue_free(); game.audio.play("snap", global_position + Vector3.UP, 2.0, 0.7); game.say("HE PUT IT ON", 1.6)
			set_state(S.IDLE); return

func _worn(dt: float) -> void:
	if rots: for i in stolen.size():
		if stolen[i] and not stolen[i].rotten:
			stolen[i].worn += dt
			if stolen[i].worn > Tuning.ROT_TIME: stolen[i].rot(); stolen_vis[i].refresh()

func _rest(i: int) -> Vector3:
	var b := Basis(Vector3.UP, yaw); var s := -1.0 if i == 0 else 1.0
	return global_position + b * Vector3(s * 0.78, 0.1, -0.55) + _fwd() * speed * 0.22

func _process(dt: float) -> void:
	if not visible: return
	var b := Basis(Vector3.UP, yaw)
	var hurt := 1.0 if state == S.STUN else 0.0
	var bob := 0.045 * sin(gait * TAU * 2.0) * minf(speed, 1.0) + 0.02 * sin(clock * 1.7)
	var lean := -0.1 * minf(speed / 2.5, 1.0) + hurt * 0.16 * sin(clock * 26.0) * exp(-t)
	var crouch := 0.0
	if state == S.GRAB: crouch = -0.18 * clampf(t / Tuning.WINDUP, 0, 1); lean -= 0.25 * clampf((t - Tuning.WINDUP) * 8.0, 0, 1)
	if state == S.SLEEP: crouch = -0.42 + 0.05 * sin(clock * 1.4); lean = -0.42
	if state == S.NOTICE: crouch = 0.2; lean = 0.12
	if state == S.SLAM: crouch = 0.25 * clampf(t, 0, 1) if t < 1.1 else -0.2
	if state == S.DEAD: crouch = -1.0 * clampf(t * 0.9, 0, 1); lean = -0.7 * clampf(t * 0.9, 0, 1)
	root.global_transform = Transform3D(b * Basis.from_euler(Vector3(lean, 0, 0.05 * sin(gait * TAU))), global_position + Vector3(0, SHOULDER_H + bob + crouch, 0))
	# head tracks the player when interested, otherwise sways
	var look := Vector3(0.08 * sin(clock * 0.9), 0.5 * sin(clock * 0.6), 0.12 * sin(clock * 0.7))
	if state == S.SLEEP: look = Vector3(-0.55, 0.15, 0.25)
	elif state in [S.CHASE, S.GRAB, S.SLAM, S.NOTICE]:
		var d := root.global_transform.affine_inverse() * (game.player.global_position as Vector3) - Vector3(0, 0.6, 0)
		look = Vector3(clampf(atan2(d.y, Vector2(d.x, d.z).length()), -0.7, 0.6), clampf(atan2(-d.x, -d.z), -0.9, 0.9), 0.15 * sin(clock * 9.0))
	elif state == S.RECOVER: look = Vector3(-0.35, 0.8, 0.3)
	elif state == S.DEAD: look = Vector3(-0.5, 0.3, 0.4)
	head.rotation = Vector3(lerp_angle(head.rotation.x, look.x, minf(1, 7 * dt)), lerp_angle(head.rotation.y, look.y, minf(1, 7 * dt)), lerp_angle(head.rotation.z, look.z, minf(1, 7 * dt)))
	var jaw := 0.12 + 0.05 * sin(clock * 2.0)
	if state in [S.CHASE, S.GRAB, S.STUN, S.SLAM, S.NOTICE]: jaw = 0.75 + 0.25 * sin(clock * 13.0)
	mouth_mat.set_shader_parameter("open", jaw)
	# chest plate swings open when he has no stolen arms left
	var open := heart_open()
	plate.position = plate.position.lerp(Vector3(0, -0.85, -0.05) if open else Vector3.ZERO, minf(1, 5 * dt))
	plate.rotation.x = lerpf(plate.rotation.x, 1.0 if open else 0.0, minf(1, 5 * dt))
	var beat := 1.25 + 0.14 * maxf(0.0, sin(clock * 6.0))
	heart.scale = Vector3.ONE * beat; heart.global_position = heart_pull if heart_pull != null else root.global_transform * Vector3(0, -0.41, -0.34)
	heart_pull = null; heart.visible = open
	breath.volume_db = 4.0 if open else -16.0
	# giant arms: planted hands stay put while the body travels, then step
	gait = fmod(gait + dt * (0.28 + speed * 0.36) * signf(speed), 1.0)
	for i in 2:
		var L: Dictionary = limbs[i]; var s := -1.0 if i == 0 else 1.0
		var rest := _rest(i)
		if L.cur.distance_to(rest) > 3.0: L.cur = rest; L.plant = rest; L.k = 1.0
		if L.k >= 1.0 and L.plant.distance_to(rest) > 0.62 and limbs[1 - i].k >= 0.75: L.from = L.cur; L.k = 0.0
		if L.k < 1.0:
			L.k = minf(1.0, L.k + dt * (2.6 + speed)); L.plant = rest
			L.cur = L.from.lerp(rest, smoothstep(0.0, 1.0, L.k)) + Vector3.UP * 0.32 * sin(L.k * PI)
			if L.k >= 1.0: game.audio.play("step", L.cur, -3.0 if state == S.CHASE else -8.0)
		else: L.cur = L.cur.lerp(L.plant, minf(1, 12 * dt))
		var target: Vector3 = L.cur; var hb := b
		if state == S.GRAB:
			var up := root.global_transform * Vector3(s * 0.95, 0.75, -0.5)
			var hit: Vector3 = game.player.global_position + Vector3.DOWN * 0.2
			target = target.lerp(up, smoothstep(0.0, Tuning.WINDUP * 0.7, t)) if t < Tuning.WINDUP * 0.85 else up.lerp(hit, clampf((t - Tuning.WINDUP * 0.85) * 9.0, 0, 1))
			hb = b * Basis(Vector3.RIGHT, 0.7 if t < Tuning.WINDUP * 0.85 else -0.2)
		elif state == S.SLAM: target = root.global_transform * Vector3(s * 0.6, 1.3, -0.4) if t < 1.05 else global_position + b * Vector3(s * 0.5, 0.1, -1.1)
		elif state == S.STUN: target = root.global_transform * Vector3(s * (0.75 + 0.1 * sin(clock * 21.0 + i)), 0.55 + 0.15 * sin(clock * 17.0), -0.45)
		elif state == S.DEAD: target = global_position + b * Vector3(s * 1.2, 0.1, -0.6)
		_limb(L, root.global_transform * Vector3(s * 0.56, 0, 0), target, hb, b * Vector3(s * 0.7, 0.25, 0.7))
	var p: Vector3 = game.factory.probe(global_position + Vector3.UP * 1.5)
	mat.set_shader_parameter("probe", p); mouth_mat.set_shader_parameter("probe", p)
	eye_mat.set_shader_parameter("emit", (0.25 if state == S.SLEEP else 0.0 if state == S.DEAD else 1.5 + 0.5 * sin(clock * 7.0) if state in [S.CHASE, S.GRAB, S.NOTICE] else 1.0))
	mat.set_shader_parameter("flash", maxf(0.0, 0.7 - t * 4.0) if state == S.STUN else 0.0)
	# stolen arms wriggle and grab at the air
	for i in stolen.size():
		var v: ArmVisual = stolen_vis[i]
		if v == null: continue
		var q := root.global_transform; var o: Vector3 = q * SLOTS[i][0]; var dir: Vector3 = (q.basis * SLOTS[i][1]).normalized()
		var w := Vector3(sin(clock * 2.3 + i * 2.0), sin(clock * 3.1 + i), cos(clock * 2.7 + i * 1.3)) * 0.13
		var tip := o + dir * 0.5 + w
		var stretchy = _stretch[i]
		if stretchy != null: tip = stretchy; _stretch[i] = null
		v.pose(o, Transform3D(ArmVisual.aim(o, tip, Vector3.UP), tip), Vector3.DOWN)
		var g := clock * (0.8 if state == S.SLEEP else 4.0) + i * 2.0
		v.set_curl(Vector3(0.5 + 0.5 * sin(g), 0.5 + 0.5 * sin(g + 0.9), 0.5 + 0.5 * sin(g + 1.8))); v.light(game)

func _limb(L: Dictionary, sh: Vector3, wrist: Vector3, hb: Basis, pole: Vector3) -> void:
	var d := maxf(sh.distance_to(wrist), 0.1); var k := maxf(1.0, d / (AL * 1.97)); var a := AL * k
	var dir := (wrist - sh) / d; var h := sqrt(maxf(0.0, a * a - d * d * 0.25))
	var p := (pole - dir * pole.dot(dir)).normalized(); var e := sh + dir * d * 0.5 + p * h
	L.upper.global_transform = Transform3D(ArmVisual.aim(sh, e, Vector3.UP) * Basis.from_scale(Vector3(1, 1, k)), sh)
	L.fore.global_transform = Transform3D(ArmVisual.aim(e, wrist, Vector3.UP) * Basis.from_scale(Vector3(1, 1, k)), e)
	L.hand.global_transform = Transform3D(hb, wrist)
