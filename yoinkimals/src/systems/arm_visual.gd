class_name ArmVisual extends Node3D
## Upper arm + forearm + hand, posed with two-bone IK. Used by players, the monster's stolen arms and loose arms.
var seg := 0.3         ## length of the upper arm and of the forearm
var giant := false     ## his arms, worn by you when you play as him
var arm: Arm
var side := 0          ## 0 left, 1 right (decides which way the thumb points)
var mat: ShaderMaterial
var upper: MeshInstance3D
var fore: MeshInstance3D
var hand: MeshInstance3D
var curl := Vector3.ZERO
var size := 0.8         ## thickness and hand size. 0.62 on players so hands never fill your view, bigger on HIM
var shoulder_w := Vector3.ZERO
var wrist_w := Vector3.ZERO

func setup(a: Arm, s: int, him := false) -> ArmVisual:
	arm = a; side = s; giant = him
	if him: seg = 0.95
	mat = Assets.material("character")
	upper = Assets.part(self, "monster_upper" if him else "arm_upper", mat)
	fore = Assets.part(self, "monster_fore" if him else "arm_fore", mat)
	hand = Assets.part(self, "hand_open_r", mat)
	for m in [upper, fore, hand]: m.top_level = true
	refresh()
	return self

func refresh() -> void:
	if giant: hand.mesh = Assets.mesh("monster_hand_" + ("r" if side == 1 else "l")); return
	mat.set_shader_parameter("tint", Vector3(arm.tint.r, arm.tint.g, arm.tint.b))
	hand.mesh = Assets.mesh(("hand_rot_" if arm.rotten else "hand_open_") + ("r" if side == 1 else "l"))
	mat.set_shader_parameter("side", 1.0 if side == 1 else -1.0)

## 0 straight .. 1 closed for (outer finger, inner finger, thumb)
func set_curl(c: Vector3) -> void:
	if not giant and c != curl: curl = c; mat.set_shader_parameter("curl", c)

static func aim(from: Vector3, to: Vector3, up: Vector3) -> Basis:
	var d := to - from
	if d.length_squared() < 1e-8: return Basis()
	d = d.normalized()
	if absf(d.dot(up)) > 0.98: up = Vector3.FORWARD if absf(d.z) < 0.9 else Vector3.RIGHT
	return Basis.looking_at(d, up)

func pose(shoulder: Vector3, h: Transform3D, pole: Vector3) -> void:
	var wrist := h.origin
	shoulder_w = shoulder; wrist_w = wrist
	var d := maxf(shoulder.distance_to(wrist), 0.05)
	var k := maxf(1.0, d / (seg * 1.97)) # stretch like rubber past full length
	var a := seg * k; var b := a
	var dir := (wrist - shoulder) / d
	var x := clampf((a * a - b * b + d * d) / (2.0 * d), -a, a)
	var hgt := sqrt(maxf(0.0, a * a - x * x))
	var p := (pole - dir * pole.dot(dir))
	p = p.normalized() if p.length() > 0.01 else Vector3.UP
	var elbow := shoulder + dir * x + p * hgt
	upper.global_transform = Transform3D(aim(shoulder, elbow, -p) * Basis.from_scale(Vector3(size, size, k)), shoulder)
	fore.global_transform = Transform3D(aim(elbow, wrist, -p) * Basis.from_scale(Vector3(size, size, k)), elbow)
	hand.global_transform = Transform3D(h.basis.orthonormalized() * Basis.from_scale(Vector3.ONE * size), wrist)

func light(game: Node) -> void: mat.set_shader_parameter("probe", game.factory.probe(wrist_w))
