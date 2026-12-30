class_name VoiceSystem extends Node
## Microphone -> loudness for the mouth, plus delayed playback out of a stolen arm.
var level := 0.0          ## smoothed 0..1, drives the mouth
var raw := 0.0
var active := false       ## true once real microphone samples arrive
var fake := 0.0           ## desktop / test override
var capture: AudioEffectCapture
var _mic: AudioStreamPlayer
var _out: AudioStreamPlayer3D
var _gen: AudioStreamGeneratorPlayback
var _delay := PackedVector2Array()
var _arm_time := 0.0
var on := true            ## the MY MIC switch on the desk

func set_enabled(v: bool) -> void:
	if v == on and (not v or capture != null): return
	on = v; raw = 0.0; _delay.clear()
	if not v:
		if _mic: _mic.stop()
		if capture: capture.clear_buffer()
		if is_instance_valid(_out): _out.queue_free()
		active = false
	elif _mic: _mic.play()
	elif is_inside_tree() and get_parent().ready_to_play: start()

func start() -> void:
	if DisplayServer.get_name() == "headless" or not on or _mic: return
	if OS.get_name() == "Android": OS.request_permission("android.permission.RECORD_AUDIO")
	var bus := AudioServer.bus_count
	AudioServer.add_bus(bus)
	AudioServer.set_bus_name(bus, "Mic")
	capture = AudioEffectCapture.new(); capture.buffer_length = 0.2
	AudioServer.add_bus_effect(bus, capture)
	AudioServer.set_bus_volume_db(bus, -80.0) # never play the raw microphone back
	_mic = AudioStreamPlayer.new()
	_mic.stream = AudioStreamMicrophone.new(); _mic.bus = "Mic"
	add_child(_mic); _mic.play()
	get_tree().on_request_permissions_result.connect(func(_p: String, ok: bool): if ok and on: _mic.stop(); _mic.play())

## Your voice comes out of the arm he just stole.
func speak_from(node: Node3D, seconds := 6.0) -> void:
	if capture == null or not on: return
	if is_instance_valid(_out): _out.queue_free()
	_out = AudioStreamPlayer3D.new()
	var g := AudioStreamGenerator.new(); g.mix_rate = AudioServer.get_mix_rate(); g.buffer_length = 0.3
	_out.stream = g; _out.unit_size = 3.0; _out.pitch_scale = 1.0; _out.volume_db = -3.0
	node.add_child(_out); _out.play()
	_gen = _out.get_stream_playback(); _arm_time = seconds; _delay.clear()

func _process(dt: float) -> void:
	raw = fake if on else 0.0
	if capture and on:
		var n := capture.get_frames_available()
		if n > 0:
			var f := capture.get_buffer(n)
			var s := 0.0
			for i in range(0, n, 8): s += absf(f[i].x)
			var avg := s / maxf(1.0, n / 8.0)
			if avg > 0.00001: active = true
			raw = maxf(raw, clampf((avg - 0.006) * 11.0, 0.0, 1.0))
			if _arm_time > 0.0 and is_instance_valid(_out):
				_delay.append_array(f)
				var lag := int(AudioServer.get_mix_rate() * 0.45) # delay stops headset feedback and sounds creepier
				var k: int = mini(_delay.size() - lag, _gen.get_frames_available())
				if k > 0:
					_gen.push_buffer(_delay.slice(0, k)); _delay = _delay.slice(k)
		elif _mic and not _mic.playing: _mic.play() # permission may be granted late
	if _arm_time > 0.0:
		_arm_time -= dt
		if _arm_time <= 0.0 and is_instance_valid(_out): _out.queue_free()
	level = move_toward(level, raw, dt * (14.0 if raw > level else 6.0))
