class_name AudioManager extends Node
## Pooled 3D one-shots plus looping ambience.
var pool: Array[AudioStreamPlayer3D] = []
var next := 0
var streams := {}
var _creep := 14.0
var spooky := true
var _amb: AudioStreamPlayer

func _ready() -> void:
	for i in 24:
		var p := AudioStreamPlayer3D.new()
		p.max_distance = 30.0; p.unit_size = 4.0
		p.attenuation_filter_cutoff_hz = 9000.0
		add_child(p); pool.append(p)

func stream(n: String, loop := false) -> AudioStream:
	var k := n + str(loop)
	if not streams.has(k):
		var s: AudioStreamOggVorbis = load("res://assets/audio/%s.ogg" % n).duplicate()
		s.loop = loop
		streams[k] = s
	return streams[k]

func play(n: String, at: Vector3, db := 0.0, pitch := 1.0) -> void:
	var p: AudioStreamPlayer3D = null # never cut off a sound that is still playing: stealing one can, very rarely, crash the engine's sound thread
	for i in pool.size():
		next = (next + 1) % pool.size()
		if not pool[next].playing: p = pool[next]; break
	if p == null: return
	p.stream = stream(n); p.global_position = at
	p.volume_db = db; p.pitch_scale = pitch * randf_range(0.95, 1.05)
	p.play()

func loop3d(n: String, parent: Node3D, at: Vector3, db := 0.0, dist := 12.0) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.stream = stream(n, true); p.volume_db = db; p.max_distance = dist; p.unit_size = 2.5
	parent.add_child(p); p.position = at; p.play()
	return p

func ambience() -> void:
	var p := AudioStreamPlayer.new()
	p.stream = stream("ambience", true); p.volume_db = -15.0
	add_child(p); _amb = p; if spooky: p.play()

func set_spooky(v: bool) -> void:
	spooky = v
	if _amb and v != _amb.playing:
		if v: _amb.play()
		else: _amb.stop()

func _process(dt: float) -> void: # distant bangs and a broken music box, so silence never feels safe
	if not spooky: return
	_creep -= dt
	if _creep < 0.0:
		_creep = randf_range(16.0, 34.0)
		var at := Vector3(randf_range(-12, 12), 4.5, randf_range(-8, 8))
		if randf() < 0.7: play("bang", at, -10.0, randf_range(0.8, 1.0))
		else: play("musicbox", Vector3(10.5, 1.0, -6.5), -9.0, 0.9)
