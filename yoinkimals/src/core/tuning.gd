class_name Tuning
## Every number worth tweaking lives here.
# Movement
const GRAVITY := 9.8
const HAND_RADIUS := 0.055
const MAX_REACH := 1.05            ## metres from shoulder, longer than a real arm so stretching feels toy-like
const SLIP := 0.04                 ## share of a push lost to sliding along the surface
const UNSTICK := 1.0               ## hand lets go when the real hand is this far from the stuck hand
const PUSH_BOOST := 1.15           ## launch speed / measured push speed
const MIN_LAUNCH := 0.45
const MAX_LAUNCH := 6.5
const FLOOR_FRICTION := 3.2
const ONE_ARM_BOOST := 0.8
const ONE_ARM_MAX := 4.2
const ONE_ARM_GRIP_TIME := 1.6     ## seconds a single arm can hang before it slips
const HOP_SPEED := Vector2(1.5, 2.3) ## armless hop: forward, up
const HOP_COOLDOWN := 0.75
const ROTTEN_BOOST := 1.18         ## per rotten arm
# Arms
const GRAB_RADIUS := 0.26
const YOINK_PULL := 0.38           ## metres of stretch before an arm pops off the monster
const SELF_PULL := 0.42
const SNAP_RADIUS := 0.33
const ROT_TIME := 40.0             ## a worn arm turns rotten after this long on the monster
const TURNED_TIME := 25.0          ## seconds to pull a rotten arm off before you are his for good
# Monster
const SIGHT := 11.0
const FOV_DOT := 0.35
const SMELL := 1.7
const BASE_REACH := 1.75
const REACH_PER_ARM := 0.16
const PATROL_SPEED := 1.15
const INVESTIGATE_SPEED := 1.8
const CHASE_SPEED := 2.25
const SPEED_PER_ARM := 0.07
const WINDUP := 0.6
const ESCAPE_TIME := 3.0
const STUN_YOINK := 2.4
const STUN_LAST := 5.0
const START_ARMS := 3
const MAX_ARMS := 6
const ROUND_TIME := 300.0
const COLORS := {"red": Color(0.9, 0.1, 0.07), "blue": Color(0.07, 0.24, 0.95), "green": Color(0.06, 0.5, 0.12), "yellow": Color(1.0, 0.6, 0.04), "purple": Color(0.36, 0.1, 0.75), "orange": Color(0.92, 0.27, 0.04), "pink": Color(1.0, 0.24, 0.5), "cyan": Color(0.05, 0.65, 0.8), "white": Color(0.85, 0.83, 0.78), "black": Color(0.04, 0.04, 0.05)}
const ROTTEN := Color(0.15, 0.145, 0.125)
