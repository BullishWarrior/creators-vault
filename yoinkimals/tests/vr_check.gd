extends Node
## Runs the real game inside any OpenXR runtime (tested with Monado's simulated headset). 
func _ready() -> void:
	var g: GameManager = load("res://main.tscn").instantiate(); add_child(g)
	while not g.ready_to_play: await get_tree().process_frame
	g.monster.ai = false
	var t0 := Time.get_ticks_msec(); var lo := 9.0; var hi := -9.0; var gap := 0.0; var start := g.player.global_position
	while Time.get_ticks_msec() - t0 < 8000:
		await get_tree().process_frame
		if Time.get_ticks_msec() - t0 > 3000:
			lo = minf(lo, g.player.global_position.y); hi = maxf(hi, g.player.global_position.y)
			gap = maxf(gap, (g.rig.global_transform * g.rig.camera.position).distance_to(g.player.global_position))
	var seen := XRServer.world_origin * g.rig.camera.position # where the headset picture is really drawn from
	print("VR  drawn from ", seen, "  body at ", g.player.global_position)
	print("VR  ", "PASS" if seen.distance_to(g.player.global_position) < 0.05 and g.rig.vr and g.rig._was_tracked and gap < 0.02 and lo > 0.6 and hi < 0.95 and (g.player.global_position - start).length() < 0.6 else "FAIL")
	print("VR  running=", g.rig.vr, " headset tracked=", g.rig._was_tracked, " stereo views=", XRServer.primary_interface.get_view_count(), " eye target=", XRServer.primary_interface.get_render_target_size())
	print("VR  eye height ", lo, "..", hi, "  moved ", (g.player.global_position - start).length(), "  camera vs body gap ", gap)
	for i in 2: print("VR  hand ", i, " tracked=", g.rig.ctl[i].get_has_tracking_data(), " raw=", g.rig.ctl[i].transform, " world=", g.player.hand_pos[i], " touching=", g.player.touching[i], " fingers=", -g.player.hand_basis[i].z, " palm=", -g.player.hand_basis[i].y)
	get_tree().quit()
