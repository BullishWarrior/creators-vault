extends Node
## Renders views of the game to PNG:  godot --path . res://tests/shots.tscn -- out_dir
func _save(p: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(p)
	RenderingServer.render_loop_enabled = false

func _ready() -> void:
	RenderingServer.render_loop_enabled = false # only draw frames that get saved; needs --fixed-fps 60, remove if GPU particles are added
	var out: String = OS.get_cmdline_user_args()[0]
	var g: GameManager = load("res://main.tscn").instantiate(); add_child(g)
	while not g.ready_to_play: await get_tree().process_frame
	for i in 70: await get_tree().process_frame
	g.rig.scripted = true; g.monster.ai = false; g.debug.help.visible = false
	var cam := Camera3D.new(); add_child(cam); cam.fov = 75
	var snap := func(n: String): g.msg.visible = false; RenderingServer.render_loop_enabled = true; for i in 3: await get_tree().process_frame
	var views := {"spawn": [Vector3(-9.3, 0.75, 14.4), Vector3(-9.0, 1.3, 10)], "door": [Vector3(-9.0, 1.2, 13.6), Vector3(-11.6, 1.3, 10)], "shop": [Vector3(-9.6, 1.1, 13.0), Vector3(-8.8, 1.1, 16)], "east": [Vector3(-10.5, 1.2, 13.6), Vector3(-6, 1.3, 12.0)], "wide": [Vector3(-11.5, 5.2, 8.2), Vector3(3, 0.8, -3)], "belt": [Vector3(-6.0, 1.7, 3.0), Vector3(0.4, 1.4, 0)], "west": [Vector3(-6.5, 1.7, 1.4), Vector3(-12.0, 1.6, 6.5)], "lair": [Vector3(6.6, 1.9, -1.0), Vector3(10.4, 1.0, -5.6)]}
	for n in views:
		cam.make_current(); cam.global_position = views[n][0]; cam.look_at(views[n][1])
		await snap.call(n); await _save(out + "/v_%s.png" % n)
	g.monster.ai = false; g.monster.set_state(Monster.S.PATROL); g.monster.global_position = Vector3(-5, 0, 3.2); g.monster.yaw = 0.3; g.player.teleport(Vector3(-9, 0.85, 7))
	for q in [["monster", Vector3(-6.2, 1.1, -0.2), Vector3(-5, 1.45, 3.2)], ["monster_back", Vector3(-3.0, 1.5, 6.0), Vector3(-5, 1.3, 3.2)]]:
		for i in 20: await get_tree().process_frame
		cam.global_position = q[1]; cam.look_at(q[2]); await snap.call(""); await _save(out + "/v_%s.png" % q[0])
	g.rig.camera.make_current(); g.player.teleport(Vector3(-11.4, 0.85, 13.1)); g.rig.yaw = PI / 2; g.monster.global_position = Vector3(6, 0, 3); g.rig.sim_grip = [false, true]; g.voice.fake = 0.6
	for i in 40: await get_tree().process_frame
	await snap.call(""); await _save(out + "/v_mirror.png")
	print("mirror ", g.player.mirror.visible, g.player.mirror.global_transform, g.player.head_vis.global_transform)
	g.debug.perf.visible = true; g.player.teleport(Vector3(-4.6, 0.9, 4.4)); g.monster.global_position = Vector3(-5.4, 0, 1.6); g.monster.yaw = PI; g.monster.state = Monster.S.CHASE; g.rig.yaw = 0.2; g.rig.sim_grip = [true, true]
	for i in 30: await get_tree().process_frame
	await snap.call(""); await _save(out + "/v_fp.png")
	g.monster.global_position = Vector3(9, 0, -5); g.debug.perf.visible = false
	for q in [["fingers_open", Vector3(0, 0, 0)], ["fingers_grip", Vector3(1, 0, 0)], ["fingers_trig", Vector3(0, 1, 0)], ["fingers_thumb", Vector3(0, 0, 1)], ["fingers_fist", Vector3.ONE]]:
		g.player.teleport(Vector3(-9, 0.9, 13.5)); g.rig.yaw = 0.0; g.rig.pitch = -0.35; g.rig.sim_grip = [false, false]; g.rig.freeze_hands = true
		g.rig.hands[0] = Transform3D(Basis(), g.rig.head.origin + Vector3(-0.17, -0.2, -0.34)); g.rig.hands[1] = Transform3D(Basis(), g.rig.head.origin + Vector3(0.17, -0.2, -0.34)); g.rig.curl = [q[1], q[1]]
		for i in 8: await get_tree().process_frame
		cam.make_current(); cam.fov = 40; cam.global_position = g.player.hand_pos[1] + Vector3(-0.42, 0.22, -0.34); cam.look_at(g.player.hand_pos[1] + Vector3(0, -0.02, -0.03))
		await snap.call(""); await _save(out + "/f_%s.png" % q[0])
	get_tree().quit()
