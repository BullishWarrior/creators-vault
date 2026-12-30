class_name Tuning
## Every number worth tweaking lives here.
# Movement
const GRAVITY := 9.8
const HAND_RADIUS := 0.045
const MAX_REACH := 1.05            ## metres from shoulder, longer than a real arm so stretching feels toy-like
const SLIP := 0.04                 ## share of a push lost to sliding along the surface
const UNSTICK := 1.0               ## hand lets go when the real hand is this far from the stuck hand
const PUSH_BOOST := 1.2            ## launch speed / measured push speed
const LIFT := 0.3                  ## every push off the floor also throws you up this share of its speed, so one slap flies
const MEMORY := 8                  ## ticks of speed remembered through a hand touch: slaps add to your speed, never reset it
const MIN_LAUNCH := 0.45
const MAX_LAUNCH := 7.0
const FLOOR_FRICTION := 1.7
const ONE_ARM_BOOST := 0.8
const ONE_ARM_MAX := 4.2
const ONE_ARM_GRIP_TIME := 1.6     ## seconds a single arm can hang before it slips
const WALK_SPEED := 2.2            ## left stick: a bit slower than he chases, so swinging still matters
const WALK_NO_ARMS := 0.5          ## walking with no arms: this much of that
const HOP_SPEED := Vector2(1.5, 2.3) ## armless hop: forward, up
const HOP_COOLDOWN := 0.75
const ROTTEN_BOOST := 1.18         ## per rotten arm
# Arms
const HAND_SIZE := 0.62            ## player hand and arm thickness
const GRAB_RADIUS := 0.26
const YOINK_PULL := 0.38           ## metres of stretch before an arm pops off the monster
const SELF_PULL := 0.42
const SNAP_RADIUS := 0.33
const ROT_TIME := 40.0             ## a worn arm turns rotten after this long on the monster
const TURNED_TIME := 25.0          ## seconds to pull a rotten arm off before you are his for good
# Monster
const SAFE_Z := 8.95               ## past this line (the doorway) he cannot see, hear or grab you
const SIGHT := 11.0
const FOV_DOT := 0.35
const SMELL := 1.7
const BASE_REACH := 1.75
const REACH_PER_ARM := 0.16
const PATROL_SPEED := 1.15
const INVESTIGATE_SPEED := 1.8
const CHASE_SPEED := 2.4
const SPEED_PER_ARM := 0.07
const WINDUP := 0.6
const ESCAPE_TIME := 3.0
const STUN_YOINK := 2.4
const STUN_LAST := 5.0
const NOTICE_TIME := 1.1            ## he roars at you before he starts running
const SLEEP_TIME := 5.0            ## seconds of play before he wakes by himself
const MAX_ARMS := 6
const COLORS := {"red": Color(0.9, 0.1, 0.07), "blue": Color(0.07, 0.24, 0.95), "green": Color(0.06, 0.5, 0.12), "yellow": Color(1.0, 0.6, 0.04), "purple": Color(0.36, 0.1, 0.75), "orange": Color(0.92, 0.27, 0.04), "pink": Color(1.0, 0.24, 0.5), "cyan": Color(0.05, 0.65, 0.8), "white": Color(0.85, 0.83, 0.78), "black": Color(0.04, 0.04, 0.05)}
const ROTTEN := Color(0.15, 0.145, 0.125)

# Rounds
const HUNT_TIME := 120.0
const FIGHT_TIME := 90.0
const DROP_TIME := 90.0
const HIM_TIME := 120.0
const LAST_CHANCE := [8.0, 6.0, 4.0]  ## seconds to touch an arm after losing your last one: first time, second, third and later
const SNIFF_EVERY := 30.0
const ARM_LIFE := 10.0             ## a loose arm on the pit floor pops after this
const PEACE := 5.0                 ## no bot touches you this early in an arm fight
const ATTACK_GAP := 4.0            ## seconds between two bots trying to rob you
const WALL_DELAY := 7.0
const WALL_SPEED := 0.35
const DROP_Y := 1.15               ## eyes below this in the shredder = you fell
const HIM_SCALE := 1.7             ## how much bigger you are when you play as him
# Bots
const BOT_EYE := 0.73
const BOT_SPEED := 2.7
const BOT_REACH := 1.45
# Desk
const HAND_STEP := 0.05
const GENTLE_LAUNCH := 0.7
const HIM_SPEEDS := [0.75, 1.0, 1.2]

## Three lever digits 0-9 (red, green, blue), like "940". Old saves hold a color name instead.
const NAME_TO_CODE := {"orange": "940", "red": "921", "blue": "149", "green": "162", "yellow": "970", "purple": "528", "pink": "946", "cyan": "188", "white": "998", "black": "001"}
static func is_code(s: String) -> bool: return s.length() == 3 and s.is_valid_int() and s[0] != "-" and s[0] != "+"
static func to_code(v) -> String:
	var s := str(v); return s if is_code(s) else NAME_TO_CODE.get(s, "940")
static func color_of(s: String) -> Color: return COLORS[s] if COLORS.has(s) else code_color(s)
## Codes too close to rotten grey are pushed away from it, so your own arm never looks rotten.
static func code_color(s: String) -> Color:
	s = to_code(s); var v := Vector3(int(s[0]), int(s[1]), int(s[2])) * (0.75 / 9.0) + Vector3.ONE * 0.2
	var rc := ROTTEN.linear_to_srgb(); var r := Vector3(rc.r, rc.g, rc.b)
	if v.distance_to(r) < 0.13: v = r + ((v - r).normalized() if v.distance_to(r) > 0.001 else Vector3.RIGHT) * 0.13
	return Color(v.x, v.y, v.z).srgb_to_linear()
static func nudged(s: String) -> bool:
	var v := Vector3(int(s[0]), int(s[1]), int(s[2])) * (0.75 / 9.0) + Vector3.ONE * 0.2; var rc := ROTTEN.linear_to_srgb()
	return v.distance_to(Vector3(rc.r, rc.g, rc.b)) < 0.13
