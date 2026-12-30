class_name Settings extends RefCounted
## What the lobby desk changes. Everything lives in one ConfigFile that is loaded once and saved whole,
## so old keys (coins, shift, best) are never wiped.
const DEF := {"walk": 1, "turn": 2, "hands": 3, "jumps": 1, "volume": 10, "spooky": 1, "mic": 1, "him": 1, "buzz": 1}
const TOP := {"walk": 1, "turn": 4, "hands": 6, "jumps": 1, "volume": 10, "spooky": 1, "mic": 1, "him": 2, "buzz": 1}
const TURNS := [0.0, PI / 6, PI / 4, PI / 2, 0.0]   ## 4 = smooth
var v := DEF.duplicate()
var cfg := ConfigFile.new()
var path := "user://progress.cfg"
var locked := false          ## tests must not touch the real save

func load_all() -> void:
	cfg = ConfigFile.new(); cfg.load(path)
	for k in DEF:
		var q = cfg.get_value("desk", k, DEF[k]); v[k] = q if q is int and q >= 0 and q <= TOP[k] else DEF[k]
func save() -> void:
	for k in v: cfg.set_value("desk", k, v[k])
	if not locked: cfg.save(path)
func reset() -> void: v = DEF.duplicate()

func apply(g: GameManager) -> void:
	g.rig.walk_on = v.walk == 1; g.rig.turn_mode = v.turn; g.rig.buzz = v.buzz == 1
	AudioServer.set_bus_mute(0, v.volume == 0); AudioServer.set_bus_volume_db(0, linear_to_db(maxf(v.volume, 1) / 10.0))
	g.audio.set_spooky(v.spooky == 1); g.voice.set_enabled(v.mic == 1)
