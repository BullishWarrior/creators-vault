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
	var only := OS.get_cmdline_user_args().slice(1)
	var shot := func(n: String, at: Vector3, to: Vector3, fov := 75.0):
		cam.make_current(); cam.fov = fov; cam.global_position = at; cam.look_at(to); await snap.call(n); await _save(out + "/v_%s.png" % n)
	var first := func(n: String):
		g.rig.camera.make_current(); g.rig.camera.fov = 90; RenderingServer.render_loop_enabled = true
		for i in 3: await get_tree().process_frame
		await _save(out + "/v_%s.png" % n)
	var wait := func(n: int):
		for i in n: await get_tree().process_frame
	if only.is_empty() or "lobby" in only:
		await first.call("spawn")
		for q in [["ped", Vector3(-6, 1.0, 14.0), Vector3(-6, 1.5, 10)], ["desk", Vector3(-2.3, 0.95, 13.4), Vector3(-1, 0.75, 13.4)], ["levers", Vector3(-11.0, 0.95, 13.6), Vector3(-12.6, 0.8, 13.9)], ["shop", Vector3(-7.6, 1.1, 15.4), Vector3(-9.4, 1.1, 19)], ["east", Vector3(-9.5, 1.7, 16.5), Vector3(-1, 1.2, 12.5)], ["dummy", Vector3(-7.4, 1.0, 15.6), Vector3(-8.7, 1.2, 14.2)], ["west", Vector3(-6, 1.8, 16.5), Vector3(-13, 1.0, 12.5)]]: await shot.call(q[0], q[1], q[2])
		g.player.teleport(Vector3(-11.45, 0.85, 13.1)); g.rig.yaw = PI / 2; g.voice.fake = 0.6; g.rig.sim_grip = [false, true]; await wait.call(40); await first.call("mirror"); g.voice.fake = 0.0; g.rig.sim_grip = [false, false]
	if only.is_empty() or "hall" in only:
		g.modes.enter(Modes.M.HUNT); await wait.call(90); await first.call("hunt_start")
		await wait.call(130); g.monster.ai = false; g.monster.set_state(Monster.S.CHASE); g.monster.global_position = Vector3(-6.6, 0, 1.6); g.monster.yaw = 2.6; await wait.call(20)
		g.debug.perf.visible = true; await first.call("hunt_him"); g.debug.perf.visible = false
		await shot.call("him_close", Vector3(-8.0, 1.5, 4.0), Vector3(-6.6, 1.5, 1.6), 60.0)
		for q in [["hall", Vector3(-11.5, 5.6, 8.2), Vector3(1, 1.6, -1)], ["bridge", Vector3(-10.9, 3.7, -2.5), Vector3(0, 3.0, 0.5)], ["bridge2", Vector3(3.0, 4.6, 7.0), Vector3(6.0, 3.0, 3.0)]]: await shot.call(q[0], q[1], q[2])
	if only.is_empty() or "pit" in only:
		g.modes.enter(Modes.M.FIGHT); g.rig.yaw = 0.0; await wait.call(100); await first.call("fight_start"); await wait.call(900); g.debug.perf.visible = true; await first.call("fight_mid"); g.debug.perf.visible = false
		await shot.call("pit", Vector3(33.8, 5.2, 6.2), Vector3(41, 0.8, -1.5)); await wait.call(200); await shot.call("pit2", Vector3(46.2, 4.4, -2.0), Vector3(39, 0.8, 0.5))
		for k in 3:
			var b: Bot = g.modes.bots[k]; var o := Vector3(0.9, 0.35, -1.3); if not Player.legal(b.global_position + o): o = Vector3(-0.9, 0.35, 1.3)
			if not b.is_out(): await shot.call("bot%d" % k, b.global_position + o, b.global_position + Vector3.DOWN * 0.2, 65.0)
	if only.is_empty() or "cross" in only:
		g.modes.enter(Modes.M.DROP); g.rig.yaw = 0.0; await wait.call(100); await first.call("drop_start"); await wait.call(500); await shot.call("cross", Vector3(73.4, 5.6, 14.2), Vector3(69, 1.4, 0)); g.debug.perf.visible = true; await first.call("drop_mid"); g.debug.perf.visible = false
		g.factory.wall_z = 13.0; await wait.call(3); await shot.call("wall", Vector3(69.5, 2.6, 4.0), Vector3(70, 2.6, 14)); await shot.call("lamp", Vector3(69.0, 3.6, -8.5), Vector3(70, 3.0, -13.6))
	if only.is_empty() or "him" in only:
		g.modes.enter(Modes.M.HIM); g.rig.yaw = PI / 2; await wait.call(260); var b2: Bot = g.modes.bots[0]; b2.job = "still"; await wait.call(60); g.player.teleport(b2.global_position + Vector3(1.9, 0.7, 0.3)); g.rig.yaw = PI / 2 - 0.1; g.rig.pitch = -0.35; await wait.call(20); g.debug.perf.visible = true; await first.call("him_fp"); g.debug.perf.visible = false
	get_tree().quit()
