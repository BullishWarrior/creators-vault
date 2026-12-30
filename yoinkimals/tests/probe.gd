extends Node
## Prints how well each route map connects. godot --headless ... res://tests/probe.tscn
func _ready() -> void:
	var g: GameManager = load("res://main.tscn").instantiate(); add_child(g)
	while not g.ready_to_play: await get_tree().process_frame
	for n in g.modes.routes:
		var r: Routes = g.modes.routes[n]; var kinds := {}; for e in r.links: kinds[r.links[e].k] = kinds.get(r.links[e].k, 0) + 1
		var bad := []; for i in r.pts.size(): for s in [0]: if r.air.get_id_path(s, i).is_empty() or r.air.get_id_path(i, s).is_empty(): bad.append(r.pts[i])
		var hall_floor := r.pts.filter(func(p): return p.y < 0.1).size()
		print(n, " points ", r.pts.size(), " floor ", hall_floor, " links ", kinds, " usable ", r.good.size(), " cut off: ", bad)
	get_tree().quit()
