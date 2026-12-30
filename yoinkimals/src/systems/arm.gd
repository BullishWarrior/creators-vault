class_name Arm extends RefCounted
## What an arm *is*, wherever it currently lives (player, monster, bot, floor, hand).
var color_name := "orange"
var tint := Color.WHITE
var rotten := false
var worn := 0.0 ## seconds spent on the monster
var own := false ## one of the two you were sewn with: follows the color levers
func _init(c := "orange", r := false, mine := false) -> void:
	color_name = c; rotten = r; own = mine
	tint = Tuning.ROTTEN if r else Tuning.color_of(c)
func rot() -> void:
	rotten = true; tint = Tuning.ROTTEN
