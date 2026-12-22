extends Node3D

# One-shot actions always give control back to locomotion. The trail only reads the pose.
const LOOPS := [&"Idle", &"Stroll", &"Walk", &"Run", &"Ready"]
const EMOTIONS := [&"Salute", &"Victory", &"Hit", &"Defeat"]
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
const CLOAK_SHADER := preload("res://shaders/cloak.gdshader")
# Rest positions of the cloak hem: right corner, middle, left corner.
const HEM := [Vector3(-0.762, 0.24, -0.25), Vector3(-0.12, 0.22, -0.49), Vector3(0.522, 0.24, -0.25)]
const CLOTH_PULL := 60.0
const CLOTH_DRAG := 4.6

@onready var animator: AnimationPlayer = $Model/AnimationPlayer
@onready var skeleton: Skeleton3D = $Model/General/Skeleton3D
@onready var edge := skeleton.find_bone("edge")
@onready var heel := skeleton.find_bone("heel")
@onready var cape := skeleton.find_bone("cape")
@onready var cloak: MeshInstance3D = skeleton.get_node("Cloak")

var action: StringName = &""
var queued := 0
var gait_phase := 0.0
var ready_time := 0.0
var trail := ImmediateMesh.new()
var trail_paint := StandardMaterial3D.new()
var samples: Array[Vector3] = []
var ages: Array[float] = []
var cloth: Array[ShaderMaterial] = []
var hem: Array[Vector3] = []
var hem_speed: Array[Vector3] = []
var pull: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]
var wind_phase := 0.0
var wind := 0.0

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
	cloak.extra_cull_margin = 0.6
	for i in cloak.mesh.get_surface_count():
		var paint: BaseMaterial3D = cloak.mesh.surface_get_material(i)
		var fabric := ShaderMaterial.new()
		fabric.shader = CLOAK_SHADER
		fabric.set_shader_parameter("skin", paint.albedo_texture)
		fabric.set_shader_parameter("roughness", paint.roughness)
		fabric.set_shader_parameter("metallic", paint.metallic)
		cloak.set_surface_override_material(i, fabric)
		cloth.append(fabric)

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
	# Fighting always wins over an emotion.
	if action in EMOTIONS and clip not in EMOTIONS and clip not in LOOPS:
		action = &""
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
	_pose(delta, distance, running, guarding)
	_blow_cloak(minf(delta, 1.0 / 30.0))

# Three damped weights trail behind the hem in world space, so running, turning
# and every swing drag the cloth. The shader adds the travelling ripples.
func _blow_cloak(delta: float) -> void:
	if delta <= 0:
		return
	var bone := skeleton.get_bone_global_pose(cape) * skeleton.get_bone_global_rest(cape).affine_inverse()
	var body := skeleton.global_transform * bone
	if hem.is_empty() or hem[1].distance_to(body * HEM[1]) > 1.5:
		hem.assign(HEM.map(func(point: Vector3) -> Vector3: return body * point))
		hem_speed.assign([Vector3.ZERO, Vector3.ZERO, Vector3.ZERO])
	var breeze := Vector3(3.0 + 3.0 * sin(wind_phase * 0.4), 0, 2.0 * sin(wind_phase * 0.2))
	var rush := 0.0
	for i in HEM.size():
		var target: Vector3 = body * HEM[i]
		hem_speed[i] += ((target - hem[i]) * CLOTH_PULL - hem_speed[i] * CLOTH_DRAG + breeze) * delta
		hem[i] += hem_speed[i] * delta
		var offset := (body.basis.inverse() * (hem[i] - target)).limit_length(0.36)
		# Cloth may fly back or sideways, but not through the legs.
		offset.z = minf(offset.z, 0.05)
		offset.y = clampf(offset.y, -0.03, 0.3)
		hem[i] = target + body.basis * offset
		rush += hem_speed[i].length() / HEM.size()
		# Fixed length: a panel that swings out also rises.
		offset.y += Vector2(offset.x, offset.z).length_squared() / 1.1
		pull[i] = bone.basis * offset
	wind = lerpf(wind, minf(rush, 6.0), 1.0 - exp(-6.0 * delta))
	wind_phase = fposmod(wind_phase + delta * (3.4 + 1.5 * wind), TAU * 10.0)
	for fabric in cloth:
		fabric.set_shader_parameter("phase", wind_phase)
		fabric.set_shader_parameter("gust", 1.0 + 0.13 * wind)
		fabric.set_shader_parameter("pull_right", pull[0])
		fabric.set_shader_parameter("pull_middle", pull[1])
		fabric.set_shader_parameter("pull_left", pull[2])

func _pose(delta: float, distance: float, running: bool, guarding: bool) -> void:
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
