extends RefCounted

# Gives the cloth of one painted figure its weight: it trails behind when he moves, lags when he turns and rides on the breeze.
# townsfolk.gdshader does the rest, for hems, cloaks, sashes, hair and tassels alike. Guan Yu's cloak has its own version in guan_yu.gd.
const PULL := 60.0
const DRAG := 5.0
const FAR := 0.42
const TWIST := 0.9

var bones: Skeleton3D
var fabric: ShaderMaterial
var spine := -1
var at := Vector3.INF
var speed := Vector3.ZERO
var yaw := 0.0
var spin := 0.0
var wind := 0.0
var phase := 0.0

func _init(skeleton: Skeleton3D, paint: ShaderMaterial) -> void:
	bones = skeleton
	fabric = paint
	spine = maxi(0, bones.find_bone("spine"))
	# Neighbours do not wave in step.
	phase = fmod(bones.get_instance_id() * 0.37, TAU)

# wrapped keeps the cloth close, as in a roll.
func blow(delta: float, wrapped := false) -> void:
	delta = minf(delta, 1.0 / 30.0)
	if delta <= 0.0:
		return
	var body := bones.global_transform * bones.get_bone_global_pose(spine)
	var goal := body.origin
	var facing := atan2(body.basis.z.x, body.basis.z.z)
	if at.distance_to(goal) > 1.5:
		at = goal
		yaw = facing
		speed = Vector3.ZERO
		spin = 0.0
	var breeze := Vector3(4.0 + 7.0 * sin(phase * 0.4), 0, 5.0 * sin(phase * 0.27))
	speed += ((goal - at) * PULL - speed * DRAG + breeze) * delta
	at += speed * delta
	var lag := (at - goal).limit_length(0.06 if wrapped else FAR)
	at = goal + lag
	spin += (angle_difference(yaw, facing) * PULL - spin * DRAG * 1.4) * delta
	yaw += spin * delta
	var turn := clampf(angle_difference(facing, yaw), -TWIST, TWIST)
	yaw = facing + turn
	wind = lerpf(wind, minf(speed.length() + absf(spin) * 0.3, 6.0), 1.0 - exp(-6.0 * delta))
	phase = fposmod(phase + delta * (3.6 + 1.4 * wind), TAU * 10.0)
	var drift := bones.global_basis.inverse() * lag
	# What swings out also rises, and cloth never sinks into the ground.
	drift.y = clampf(drift.y, -0.02, 0.25) + Vector2(drift.x, drift.z).length_squared() * 0.8
	fabric.set_shader_parameter("phase", phase)
	fabric.set_shader_parameter("gust", 0.4 if wrapped else 1.0 + 0.12 * wind)
	fabric.set_shader_parameter("drift", drift)
	fabric.set_shader_parameter("twist", 0.0 if wrapped else turn)
	fabric.set_shader_parameter("centre", (bones.get_bone_global_pose(spine)).origin)
