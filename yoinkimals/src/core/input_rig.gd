class_name InputRig extends XROrigin3D
## Gives the player one head pose, two hand poses and buttons, from a headset OR from mouse + keyboard.
## The desktop mode only fakes where the controllers are: the same movement, grabbing and yoinking code runs on top.
var vr := false
var camera: Camera3D
var ctl: Array[XRController3D] = []
var head := Transform3D()                         ## tracking space
var hands: Array[Transform3D] = [Transform3D(), Transform3D()]
var grip: Array[bool] = [false, false]
var curl: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]   ## outer finger = grip, inner finger = trigger, thumb = buttons / stick
var hop := false
var turn := 0.0
var restart := false
# desktop
var yaw := 0.0
var pitch := 0.0
var sim_move := Vector2.ZERO                      ## tests write these directly
var sim_jump := false
var sim_grip: Array[bool] = [false, false]
var sim_pull := false
var sim_throw := false
var scripted := false
var freeze_hands := false                         ## tests drive the hands directly
var _phase := 0.0
var _jump_t := -1.0
var _last_grip := 1
var player: Player
var _snap := false
var _was_tracked := false
var walk := Vector2.ZERO                          ## left stick: x right, y forward
var walk_on := true
var turn_mode := 2                                ## 0 off, 1..3 snap, 4 smooth
var buzz := true
var k := 1.0                                      ## how big you are: 1 as a sloth, more as HIM
var resync := 0                                   ## ticks to keep lining the headset up with the body after a size change
var smooth := false                               ## this tick turned smoothly
var hand_ok: Array[bool] = [true, true]           ## false while a controller is not tracked

func setup(p: Player) -> void:
	player = p
	var xr := XRServer.find_interface("OpenXR")
	vr = xr != null and xr.is_initialized()
	if vr:
		var c := XRCamera3D.new(); camera = c
		for t in ["left_hand", "right_hand"]:
			var h := XRController3D.new(); h.tracker = t; h.pose = "grip"; add_child(h); ctl.append(h)
	else:
		camera = Camera3D.new(); camera.fov = 82.0
	camera.near = 0.07; camera.far = 45.0
	add_child(camera); camera.make_current()
	hands[0].origin = Vector3(-0.25, -0.35, -0.3); hands[1].origin = Vector3(0.25, -0.35, -0.3)

func set_scale_k(v: float) -> void: # a bigger player = a smaller-looking world, with hands, height and eye distance all matching
	k = v; world_scale = v; resync = 4; camera.near = 0.07 * v
	if not vr: hands[0].origin = head.origin + Vector3(-0.25, -0.35, -0.3) * v; hands[1].origin = head.origin + Vector3(0.25, -0.35, -0.3) * v

func rumble(h: int, amp: float, sec: float) -> void:
	if vr and buzz: ctl[h].trigger_haptic_pulse("haptic", 0.0, clampf(amp, 0, 1), sec, 0.0)

func _unhandled_input(e: InputEvent) -> void:
	if vr or scripted: return
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		yaw -= e.relative.x * 0.0028; pitch = clampf(pitch - e.relative.y * 0.0028, -1.5, 1.5)
	if e is InputEventMouseButton and e.pressed: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if e.is_action_pressed("ui_cancel"): Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func tick(dt: float) -> void:
	if vr: _vr()
	else: _desktop(dt)

func tracking() -> bool:
	var tr := XRServer.get_tracker("head") as XRPositionalTracker
	var tp: XRPose = tr.get_pose("default") if tr else null
	return tp != null and tp.has_tracking_data

func _vr() -> void:
	var tracked := tracking()
	if not tracked: turn = 0.0; walk = Vector2.ZERO; smooth = false; _was_tracked = false; hop = false; restart = false; grip = [false, false]; return
	var jumped := head.origin.distance_to(camera.position) > 0.5 # recentred, or the headset just woke up
	head = camera.transform
	if resync > 0: resync -= 1; jumped = true
	if not _was_tracked or jumped: _was_tracked = true; player.realign()
	hop = false; restart = true
	for i in 2:
		var c := ctl[i]
		hand_ok[i] = c.get_has_tracking_data()
		if not hand_ok[i]: hands[i] = Transform3D(Basis(Vector3.UP, head.basis.get_euler(EULER_ORDER_YXZ).y), head.origin) * Transform3D(Basis(), Vector3(-0.25 if i == 0 else 0.25, -0.4, -0.25) * k)
		if hand_ok[i]:
			# grip pose -> palm-down hand pose, fingers forward
			# OpenXR grip: rod runs along Z (thumb side -Z), palm faces inward. Fingers point about 60 degrees off the rod.
			hands[i] = c.transform * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(-60.0)) * Basis(Vector3.BACK, (PI if i == 0 else -PI) * 0.5), Vector3.ZERO)
		grip[i] = c.get_float("grip") > (0.35 if grip[i] else 0.55)
		var th := c.is_button_pressed("ax_touch") or c.is_button_pressed("by_touch") or c.is_button_pressed("primary_touch") or c.is_button_pressed("ax_button") or c.is_button_pressed("by_button")
		curl[i] = Vector3(c.get_float("grip"), c.get_float("trigger"), move_toward(curl[i].z, 1.0 if th else 0.0, 0.16))
		hop = hop or c.get_float("trigger") > 0.6 or c.is_button_pressed("ax_button")
		restart = restart and c.is_button_pressed("by_button")
	var st := ctl[0].get_vector2("primary"); var push := clampf((st.length() - 0.18) / 0.72, 0.0, 1.0) # small nudges and stick drift do nothing
	walk = st.normalized() * push if walk_on and hand_ok[0] else Vector2.ZERO
	var sx := ctl[1].get_vector2("primary").x
	turn = 0.0; smooth = turn_mode == 4
	if smooth: turn = -signf(sx) * maxf(absf(sx) - 0.15, 0.0) / 0.85 * PI / 2 / 72.0
	elif absf(sx) > 0.7 and not _snap: turn = -signf(sx) * Settings.TURNS[turn_mode]; _snap = true
	elif absf(sx) < 0.4: _snap = false

func _desktop(dt: float) -> void:
	turn = 0.0
	var mv := sim_move; var jump := sim_jump; var pull := sim_pull
	if not scripted:
		mv = Vector2(float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)), float(Input.is_physical_key_pressed(KEY_W)) - float(Input.is_physical_key_pressed(KEY_S)))
		jump = Input.is_physical_key_pressed(KEY_SPACE); pull = Input.is_physical_key_pressed(KEY_E)
		var cap := Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
		sim_grip[0] = cap and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
		sim_grip[1] = cap and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)
		sim_throw = Input.is_physical_key_pressed(KEY_F)
		restart = Input.is_physical_key_pressed(KEY_R)
	head = Transform3D(Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch), head.origin)
	camera.transform = head
	var flat := Basis(Vector3.UP, yaw)
	var dir := flat * Vector3(mv.x, 0, -mv.y).limit_length(1.0)
	hop = jump or (mv.length() > 0.1 and player.arm_count() == 0)
	if jump and _jump_t < 0.0: _jump_t = 0.0
	if _jump_t >= 0.0:
		_jump_t += dt
		if _jump_t > 0.42 and not jump: _jump_t = -1.0
	_phase = fmod(_phase + dt / 0.44, 1.0) if mv.length() > 0.1 else 0.0
	if freeze_hands: return
	for i in 2:
		var s := -1.0 if i == 0 else 1.0
		if sim_grip[i] and not grip[i]: _last_grip = i
		var t := flat * Vector3(s * 0.27, -0.42, -0.34)                       # relaxed
		var b := flat
		if _jump_t >= 0.0 and _jump_t < 0.2:                                   # both hands slam down
			t = flat * Vector3(s * 0.26, lerpf(-0.5, -1.22, clampf(_jump_t / 0.13, 0, 1)), -0.08) - dir * 0.35 * clampf(_jump_t / 0.13, 0, 1)
		elif mv.length() > 0.1 and not sim_grip[i]:                            # alternating push strokes
			var q := fmod(_phase + i * 0.5, 1.0)
			if q < 0.5: t = flat * Vector3(s * 0.26, -0.8, 0) + dir * lerpf(0.42, -0.42, q * 2.0)
			else: t = flat * Vector3(s * 0.26, -0.8 + 0.34 * sin((q - 0.5) * TAU), 0) + dir * lerpf(-0.42, 0.42, (q - 0.5) * 2.0)
		if sim_grip[i]:
			b = head.basis
			t = head.basis * Vector3(s * 0.1, -0.06, -0.92)                    # reach where you look
			if player.held[i] != null: t = head.basis * Vector3(s * 0.22, -0.22, -0.55)
			if pull and _last_grip == i:
				t = flat * Vector3(s * 0.12, -0.42, -0.1)                      # yank to chest
				if player.held[i] != null: t = flat * Vector3(-s * 0.2, -0.24, 0.05) # bring to the other shoulder
			if player.anchored[i] and not pull: t = (hands[i].origin - head.origin) / k
		var goal := Transform3D(b, head.origin + t * k)
		var sp := 14.0 * dt if (sim_grip[i] or _jump_t < 0.0) else 1.0
		if mv.length() > 0.1 and not sim_grip[i]: sp = maxf(sp, 0.55)
		hands[i] = Transform3D(goal.basis, hands[i].origin.lerp(goal.origin, clampf(sp, 0, 1)))
		grip[i] = sim_grip[i]
		curl[i] = curl[i].move_toward(Vector3.ONE if sim_grip[i] else Vector3.ONE * 0.12, 0.2)
	if sim_throw:
		for i in 2: if player.held[i] != null: player.throw_held(i, head.basis * Vector3(0, 0.25, -1) * 7.5); sim_grip[i] = false; grip[i] = false
