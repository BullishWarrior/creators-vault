class_name Routes extends RefCounted
## Where bots can go in one place, and how: "slap" along the ground, "leap" through the air, "climb" along bars and ladders.
## Points are surfaces to stand on, or bars to hang from. Links are found by sweeping the real colliders, so they cannot lie.
var space: PhysicsDirectSpaceState3D
var pts: Array[Vector3] = []
var hang: Array[bool] = []
var links := {}                    ## Vector2i(a, b) -> {k, h}
var air := AStar3D.new()           ## everything
var low := AStar3D.new()           ## ground only, for armless hopping
var good: Array[int] = []          ## points you can get to and away from
var _q := PhysicsShapeQueryParameters3D.new()

func _init(s: PhysicsDirectSpaceState3D) -> void:
	space = s; var b := SphereShape3D.new(); b.radius = 0.19; _q.shape = b; _q.collision_mask = 1

func add(p: Vector3, bar := false) -> int: pts.append(p); hang.append(bar); return pts.size() - 1

## Floor points on a grid, wherever a sloth fits.
func fill(a: Vector3, b: Vector3, step: float) -> void:
	var nx := int((b.x - a.x) / step); var nz := int((b.z - a.z) / step)
	for i in nx + 1: for j in nz + 1:
		var p := Vector3(lerpf(a.x, b.x, float(i) / nx), a.y, lerpf(a.z, b.z, float(j) / nz))
		if fits(p): add(p)

func fits(p: Vector3) -> bool:
	for y in [0.3, 0.62]:
		_q.transform.origin = p + Vector3.UP * y; _q.motion = Vector3.ZERO
		if not space.intersect_shape(_q, 1).is_empty(): return false
	return stands(p)

func stands(p: Vector3) -> bool: # is there really something to stand on here
	return not space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.5, p + Vector3.DOWN * 0.35, 1)).is_empty()

## What is under this point, or null.
func surface(p: Vector3):
	var r := space.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + Vector3.DOWN * 7.0, 1)); return r.position if not r.is_empty() else null

func _clear(a: Vector3, b: Vector3) -> bool:
	_q.transform.origin = a; _q.motion = b - a; var f := space.cast_motion(_q); return f.is_empty() or f[0] >= 0.999

## The way from one surface to another, {} when there is none.
func link(a: Vector3, b: Vector3, ha := false, hb := false) -> Dictionary:
	var dy := b.y - a.y; var d := Vector2(b.x - a.x, b.z - a.z).length()
	if d < 0.05 and absf(dy) < 0.05: return {"k": "slap", "h": 0.0}
	if not ha and not hb and d < 3.6 and absf(dy) < maxf(0.25, d * 0.2):
		var good := true; var n := int(d / 0.45)
		for i in range(1, n):
			if not stands(a.lerp(b, float(i) / n)): good = false; break
		if good and _clear(a + Vector3.UP * 0.32, b + Vector3.UP * 0.32) and _clear(a + Vector3.UP * 0.66, b + Vector3.UP * 0.66): return {"k": "slap", "h": 0.0}
	if d > 3.7 or dy > 1.75 or dy < -4.2: return {}
	var ea := a + Vector3.UP * (-0.8 if ha else 0.38); var eb := b + Vector3.UP * (-0.8 if hb else 0.38) # middle of the body
	for h in [0.4, 0.9, 1.4]:
		var ok := true; var last := ea
		for i in range(1, 9):
			var p := arc(ea, eb, h, i / 8.0)
			if not _clear(last, p): ok = false; break
			last = p
		if ok: return {"k": "leap", "h": h}
	return {}

## A thrown path: h metres above the higher end. u is 0..1 in time.
static func arc(a: Vector3, b: Vector3, h: float, u: float) -> Vector3:
	var top := maxf(a.y, b.y) + h; var up := sqrt(2.0 * (top - a.y) / 9.8); var dn := sqrt(2.0 * (top - b.y) / 9.8)
	var t := u * (up + dn); var p := a.lerp(b, u); p.y = a.y + 9.8 * up * t - 4.9 * t * t; return p
static func arc_time(a: Vector3, b: Vector3, h: float) -> float:
	var top := maxf(a.y, b.y) + h; return sqrt(2.0 * (top - a.y) / 9.8) + sqrt(2.0 * (top - b.y) / 9.8)

func force(a: int, b: int, k := "climb") -> void:
	links[Vector2i(a, b)] = {"k": k, "h": 0.0}; links[Vector2i(b, a)] = {"k": k, "h": 0.0}

func build() -> void:
	for i in pts.size(): air.add_point(i, pts[i]); low.add_point(i, pts[i])
	for i in pts.size(): for j in pts.size():
		if i == j or pts[i].distance_to(pts[j]) > 5.4 or links.has(Vector2i(i, j)): continue
		var l := link(pts[i], pts[j], hang[i], hang[j])
		if not l.is_empty(): links[Vector2i(i, j)] = l
	for e in links:
		air.connect_points(e.x, e.y, false)
		if links[e].k == "slap": low.connect_points(e.x, e.y, false)
	var hub := 0; var most := -1
	for i in pts.size(): var n := air.get_point_connections(i).size(); if n > most: most = n; hub = i
	for i in pts.size(): if not air.get_id_path(hub, i).is_empty() and not air.get_id_path(i, hub).is_empty(): good.append(i)

func any() -> Vector3: # a random place to stand
	for k in 20: var i: int = good.pick_random(); if not hang[i]: return pts[i]
	return pts[good[0]]

func nearest(p: Vector3, to_it := true, ground := false) -> int: # closest point that really connects with p
	var ids := good.duplicate(); ids.sort_custom(func(a, b): return pts[a].distance_squared_to(p) < pts[b].distance_squared_to(p))
	for i in mini(7, ids.size()):
		var n: int = ids[i]; if hang[n]: continue
		var l := link(p, pts[n]) if to_it else link(pts[n], p)
		if not l.is_empty() and (not ground or l.k == "slap"): return n
	return -1

## Legs from a to b: [{p, hang, k, h}]. Empty when there is no way.
func path(a: Vector3, at: int, b: Vector3, ground := false) -> Array:
	if at < 0 or not hang[at]:
		var d := link(a, b)
		if not d.is_empty() and (not ground or d.k == "slap"): return [{"p": b, "hang": false, "k": d.k, "h": d.h, "id": -1}]
	var s := at if at >= 0 else nearest(a, true, ground); var e := nearest(b, false, ground)
	if s < 0 or e < 0: return []
	var ids := (low if ground else air).get_id_path(s, e); if ids.is_empty(): return []
	var out := []
	if at < 0: var l := link(a, pts[s]); out.append({"p": pts[s], "hang": false, "k": l.get("k", "slap"), "h": l.get("h", 0.0), "id": s})
	for i in range(1, ids.size()):
		var q: Dictionary = links[Vector2i(ids[i - 1], ids[i])]; out.append({"p": pts[ids[i]], "hang": hang[ids[i]], "k": q.k, "h": q.h, "id": ids[i]})
	var z := link(pts[e], b); if not z.is_empty(): out.append({"p": b, "hang": false, "k": z.k, "h": z.h, "id": -1})
	return out
