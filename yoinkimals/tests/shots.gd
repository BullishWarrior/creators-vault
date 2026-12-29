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
	g.rig.scripted = true; g.monster.ai = false; g.debug.help.visible = false
	var cam := Camera3D.new(); add_child(cam); cam.fov = 75
	var snap := func(n: String): g.msg.visible = false; RenderingServer.render_loop_enabled = true; for i in 3: await get_tree().process_frame
	var views := {"wide": [Vector3(-11.5, 5.2, 8.2), Vector3(3, 0.8, -3)], "belt": [Vector3(-6.0, 1.7, 3.0), Vector3(0.4, 1.9, 0)], "bins": [Vector3(-5.6, 2.0, -2.4), Vector3(-5.9, 0.5, -8)], "lair": [Vector3(6.6, 1.9, -1.4), Vector3(11.4, 1.0, -7.6)], "climb": [Vector3(3.6, 1.7, 3.6), Vector3(10.5, 2.4, 7.6)], "west": [Vector3(-6.5, 1.7, 1.4), Vector3(-12.6, 1.6, 1.0)], "giant": [Vector3(-6.6, 1.3, 4.6), Vector3(-9.6, 1.3, 8.6)], "vent": [Vector3(0.0, 0.7, -7.2), Vector3(5, 0.55, -8.4)]}
	for n in views:
		cam.make_current(); cam.global_position = views[n][0]; cam.look_at(views[n][1])
		await snap.call(n); await _save(out + "/v_%s.png" % n)
	g.monster.global_position = Vector3(-5, 0, 3.2); g.monster.yaw = 0.3
	for q in [["monster", Vector3(-6.2, 1.1, -0.2), Vector3(-5, 1.45, 3.2)], ["monster_back", Vector3(-3.0, 1.5, 6.0), Vector3(-5, 1.3, 3.2)]]:
		for i in 20: await get_tree().process_frame
		cam.global_position = q[1]; cam.look_at(q[2]); await snap.call(""); await _save(out + "/v_%s.png" % q[0])
	g.rig.camera.make_current(); g.player.teleport(Vector3(-11.4, 1.0, 6.2)); g.rig.yaw = PI / 2; g.monster.global_position = Vector3(6, 0, 3); g.rig.sim_grip = [false, true]; g.voice.fake = 0.6
	for i in 40: await get_tree().process_frame
	await snap.call(""); await _save(out + "/v_mirror.png")
	print("mirror ", g.player.mirror.visible, g.player.mirror.global_transform, g.player.head_vis.global_transform)
	g.debug.perf.visible = true; g.player.teleport(Vector3(-4.6, 0.9, 4.4)); g.monster.global_position = Vector3(-5.4, 0, 1.6); g.monster.yaw = PI; g.monster.state = Monster.S.CHASE; g.rig.yaw = 0.2; g.rig.sim_grip = [true, true]
	for i in 30: await get_tree().process_frame
	await snap.call(""); await _save(out + "/v_fp.png")
	get_tree().quit()
