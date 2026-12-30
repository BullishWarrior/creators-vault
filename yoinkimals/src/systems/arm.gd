class_name Arm extends RefCounted
## What an arm *is*, wherever it currently lives (player, monster, floor, hand).
var color_name := "orange"
var tint := Color.WHITE
var rotten := false
var worn := 0.0 ## seconds spent on the monster
func _init(c := "orange", r := false) -> void:
	color_name = c; rotten = r
	tint = Tuning.ROTTEN if r else Tuning.COLORS[c]
func rot() -> void:
	rotten = true; tint = Tuning.ROTTEN
var worth := 0          ## coins at the Toy Bank; only arms he stole are worth anything
