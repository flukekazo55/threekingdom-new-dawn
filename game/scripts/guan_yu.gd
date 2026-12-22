extends Node3D

# One-shot actions always give control back to locomotion. The trail only reads the pose.
const LOOPS := [&"Idle", &"Stroll", &"Walk", &"Run", &"Ready"]
const COMBO := [&"Attack", &"ReturnSlash", &"Cleave"]
# Metres per complete step cycle, paired with art/motions.py.
const STRIDES := {&"Stroll": 0.8, &"Walk": 1.84, &"Run": 2.4}
const HANDOFF := {&"Attack": 14.0 / 30.0, &"ReturnSlash": 15.0 / 30.0}
const SWINGS := {
	&"Attack": Vector2(0.23, 0.63),
	&"ReturnSlash": Vector2(0.16, 0.62),
	&"Cleave": Vector2(0.36, 0.62),
	&"Skill": Vector2(0.39, 0.78),
}
const TRAIL_LIFETIME := 0.145

@onready var animator: AnimationPlayer = $Model/AnimationPlayer
@onready var skeleton: Skeleton3D = $Model/General/Skeleton3D
@onready var edge := skeleton.find_bone("edge")
@onready var heel := skeleton.find_bone("heel")

var action: StringName = &""
var queued := 0
var gait_phase := 0.0
var ready_time := 0.0
var trail := ImmediateMesh.new()
var trail_paint := StandardMaterial3D.new()
var samples: Array[Vector3] = []
var ages: Array[float] = []

func _ready() -> void:
	animator.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for clip: StringName in LOOPS:
		animator.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	animator.play(&"Idle")
	animator.advance(0.0)
	trail_paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	trail_paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	trail_paint.vertex_color_use_as_albedo = true
	trail_paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	$BladeTrail.mesh = trail

func reset_pose() -> void:
	gait_phase = 0.0
	queued = 0
	ready_time = 0
	action = &""
	ages.clear()
	samples.clear()
	trail.clear_surfaces()
	animator.play(&"Idle", 0.1)

func perform(clip: StringName) -> void:
	if clip == &"Combo" and action == &"":
		perform(COMBO[0])
		queued = COMBO.size() - 1
		return
	if clip == &"Attack" and action in COMBO:
		queued = mini(queued + 1, COMBO.size() - 1 - COMBO.find(action))
		return
	if action != &"" or not animator.has_animation(clip):
		return
	if clip == &"Ready":
		ready_time = 3.0
		return
	if clip in LOOPS:
		return
	action = clip
	animator.play(clip, 0.085)
	animator.advance(0.0)

func dodge_velocity() -> Vector3:
	if action != &"Dodge":
		return Vector3.ZERO
	var progress := animator.current_animation_position / animator.current_animation_length
	return basis.z * 3.8 * sin(PI * progress)

func animate(delta: float, distance: float, running: bool, guarding: bool) -> void:
	ready_time = maxf(0.0, ready_time - delta)
	if action == &"":
		var clip: StringName = &"Ready" if ready_time > 0 else &"Idle"
		if distance > 0.0005:
			clip = &"Run" if running else &"Walk"
			if not running and distance < delta * 1.65:
				clip = &"Stroll"
			var cycle: float = STRIDES[clip]
			if animator.current_animation != clip:
				animator.play(clip, 0.09)
				animator.seek(gait_phase * animator.current_animation_length, true)
			gait_phase = fposmod(gait_phase + distance / cycle, 1.0)
			animator.advance(distance / cycle * animator.current_animation_length)
			_draw_trail(delta)
			return
		gait_phase = 0.0
		if animator.current_animation != clip:
			animator.play(clip, 0.12)
	elif action == &"Guard" and guarding and animator.current_animation_position > 0.41:
		_draw_trail(delta)
		return
	animator.advance(delta)
	_draw_trail(delta)
	if queued > 0 and animator.current_animation_position >= HANDOFF[action]:
		queued -= 1
		var late := animator.current_animation_position - float(HANDOFF[action])
		action = COMBO[COMBO.find(action) + 1]
		animator.play(action, 0.09 if late > 0.04 else 0.025)
		animator.advance(0.0)
		return
	if action == &"" or animator.is_playing():
		return
	var finished := action
	action = &""
	if finished not in [&"Victory", &"Salute", &"Defeat"]:
		ready_time = 1.7

func _draw_trail(delta: float) -> void:
	if ages.is_empty() and not SWINGS.has(action):
		return
	trail.clear_surfaces()
	for i in ages.size():
		ages[i] += delta
	while not ages.is_empty() and ages[0] >= TRAIL_LIFETIME:
		ages.pop_front()
		samples.pop_front()
		samples.pop_front()
	if SWINGS.has(action) and animator.is_playing():
		var window: Vector2 = SWINGS[action]
		var t := animator.current_animation_position / animator.current_animation_length
		if t >= window.x and t <= window.y:
			var local := global_transform.affine_inverse() * skeleton.global_transform
			samples.append(local * skeleton.get_bone_global_pose(heel).origin)
			samples.append(local * skeleton.get_bone_global_pose(edge).origin)
			ages.append(0.0)
	if ages.size() < 2:
		return
	# Tapered jade ribbon with a separate thin, hot cutting edge.
	for rim in [false, true]:
		trail.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, trail_paint)
		for i in ages.size():
			var fade := clampf(1.0 - ages[i] / TRAIL_LIFETIME, 0.0, 1.0)
			var base := samples[i * 2]
			var tip := samples[i * 2 + 1]
			var inner := Color(0.02, 0.53, 0.32, fade * 0.08)
			var outer := Color(0.13, 1.0, 0.7, fade * 0.82)
			if rim:
				inner = Color(1.0, 0.71, 0.18, fade * 0.8)
				outer = Color(1.0, 1.0, 0.86, fade)
			trail.surface_set_color(inner)
			trail.surface_add_vertex(tip.lerp(base, fade * (0.075 if rim else 1.0)))
			trail.surface_set_color(outer)
			trail.surface_add_vertex(tip.lerp(base, 0.0 if rim else fade * 0.075))
		trail.surface_end()
