extends Node3D

# Moves and poses of a playable general. Every one shares Guan Yu's skeleton, clip names and timing.

signal began(clip: StringName)
signal stepped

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
# A forced recoil locks out new moves this long.
const STAGGER := 0.3
const TRAIL_LIFETIME := 0.145
const Figure = preload("res://scripts/figure.gd")
const Face = preload("res://scripts/face.gd")
const PATTERN := preload("res://assets/townsfolk/townsfolk_TownPatterns.png")
const CLOAK_SHADER := preload("res://shaders/cloak.gdshader")
# Rest positions of the cloak hem: right corner, middle, left corner.
const HEM := [Vector3(-0.762, 0.24, -0.25), Vector3(-0.12, 0.22, -0.49), Vector3(0.522, 0.24, -0.25)]
const CLOTH_PULL := 60.0
const CLOTH_DRAG := 4.6

# Colour of the weapon's trail and of heavy hits.
@export var hue := Color(0.13, 1.0, 0.7)
# What his ultimate throws up under every foe: sparks of the dragon, or dust of the broken ground.
@export var blast := "spark"

@onready var animator: AnimationPlayer = $Model/AnimationPlayer
@onready var skeleton: Skeleton3D = $Model/General/Skeleton3D
@onready var edge := skeleton.find_bone("edge")
@onready var heel := skeleton.find_bone("heel")
@onready var pole := skeleton.find_bone("pole")
@onready var cape := skeleton.find_bone("cape")
@onready var cloak: MeshInstance3D = skeleton.get_node_or_null("Cloak")

var face: Face
# Set by the film: the shape of his mouth, and whether he stares without blinking.
var voice := Face.QUIET
var stare := false
var action: StringName = &""
var queued := 0
# Skill asked for during a cut, released at the next handoff.
var chained := false
var gait_phase := 0.0
var ready_time := 0.0
var stagger := 0.0
var hold := 0.0
var down := false
var trail := ImmediateMesh.new()
# Shared, because a freed material takes its shader along: the first swing after a change of hero would freeze to compile it.
static var trail_paint := StandardMaterial3D.new()
var samples: Array[Vector3] = []
var ages: Array[float] = []
var cloth: Array[ShaderMaterial] = []
var drape: Figure.Drape
var hem: Array[Vector3] = []
var hem_speed: Array[Vector3] = []
var pull: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]
var wind_phase := 0.0
var wind := 0.0

func _ready() -> void:
	animator.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for clip: StringName in LOOPS:
		animator.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	face = Face.new(skeleton, "GuanYu" if cloak else "ZhaoYun" if skeleton.has_node("ZhaoYun") else "ZhangFei")
	animator.mixer_applied.connect(face.show)
	animator.play(&"Idle")
	animator.advance(0.0)
	trail_paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	trail_paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	trail_paint.vertex_color_use_as_albedo = true
	trail_paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	$BladeTrail.mesh = trail
	if not cloak:
		_dress()
		return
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

# Without a cloak he is painted like the townsfolk, whose shader moves hems, hair and tassels.
func _dress() -> void:
	var fabric := ShaderMaterial.new()
	fabric.shader = Figure.CLOTH
	fabric.set_shader_parameter("pattern", PATTERN)
	for mesh: MeshInstance3D in skeleton.find_children("*", "MeshInstance3D"):
		mesh.material_override = fabric
		mesh.extra_cull_margin = 0.5
	drape = Figure.Drape.new(skeleton, fabric)

func reset_pose() -> void:
	gait_phase = 0.0
	queued = 0
	chained = false
	ready_time = 0
	stagger = 0
	hold = 0
	down = false
	action = &""
	ages.clear()
	samples.clear()
	trail.clear_surfaces()
	animator.play(&"Idle", 0.1)

# Recoil from a blow, whatever the hero was doing.
func flinch() -> void:
	_force(&"Hit")
	stagger = STAGGER

# The caller must revive the hero with reset_pose before the clip stands up again.
func collapse() -> void:
	_force(&"Defeat")
	down = true

func _force(clip: StringName) -> void:
	queued = 0
	chained = false
	action = clip
	animator.play(clip, 0.06)
	animator.seek(0.0, true)

# Pole and blade tip on the ground plane while the edge is cutting, otherwise empty.
func blade() -> Array[Vector3]:
	if not SWINGS.has(action) or not animator.is_playing():
		return []
	var window: Vector2 = SWINGS[action]
	var t := animator.current_animation_position / animator.current_animation_length
	if t < window.x or t > window.y:
		return []
	return [skeleton.global_transform * skeleton.get_bone_global_pose(pole).origin,
			skeleton.global_transform * skeleton.get_bone_global_pose(edge).origin]

func winding_up() -> bool:
	return SWINGS.has(action) and animator.current_animation_position < SWINGS[action].x * animator.current_animation_length

func perform(clip: StringName) -> void:
	if down or stagger > 0:
		return
	# A dodge gets out of any swing or guard.
	if clip == &"Dodge" and (SWINGS.has(action) or action == &"Guard"):
		action = &""
		queued = 0
		chained = false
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
	if clip == &"Skill" and action in COMBO:
		queued = 0
		chained = true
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
	began.emit(clip)

# The roll in art/motions.py turns over at this same pace, about 2.1 m in all.
func dodge_velocity() -> Vector3:
	if action != &"Dodge":
		return Vector3.ZERO
	var progress := animator.current_animation_position / animator.current_animation_length
	return basis.z * 5.0 * sin(PI * progress)

func animate(delta: float, distance: float, running: bool, guarding: bool) -> void:
	stagger = maxf(0.0, stagger - delta)
	# The blade bites for a few frames on contact.
	hold = maxf(0.0, hold - delta)
	if hold == 0.0:
		_pose(delta, distance, running, guarding)
	_blow_cloak(minf(delta, 1.0 / 30.0))
	face.live(delta, action if action != &"" else animator.current_animation, voice, stare)
	face.show()

# Three damped weights trail behind the hem in world space, so running, turning
# and every swing drag the cloth. The shader adds the travelling ripples.
func _blow_cloak(delta: float) -> void:
	if delta <= 0:
		return
	if not cloak:
		drape.blow(delta, action == &"Dodge")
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
		# In a roll the cloth stays wrapped, or it would dip into the ground.
		var offset := (body.basis.inverse() * (hem[i] - target)).limit_length(0.05 if action == &"Dodge" else 0.36)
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
	if action == &"" and guarding:
		perform(&"Guard")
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
			# Heels land at 0.39 and 0.89 of the walk cycle.
			var before := floori(gait_phase * 2.0 + 0.22)
			var after := gait_phase + distance / cycle
			if floori(after * 2.0 + 0.22) > before:
				stepped.emit()
			gait_phase = fposmod(after, 1.0)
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
	if chained and animator.current_animation_position >= HANDOFF.get(action, animator.current_animation_length - 0.2):
		chained = false
		action = &""
		perform(&"Skill")
		return
	if queued > 0 and animator.current_animation_position >= HANDOFF[action]:
		queued -= 1
		var late := animator.current_animation_position - float(HANDOFF[action])
		action = COMBO[COMBO.find(action) + 1]
		animator.play(action, 0.09 if late > 0.04 else 0.025)
		animator.advance(0.0)
		began.emit(action)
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
	# Tapered ribbon with a separate thin, hot cutting edge.
	for rim in [false, true]:
		trail.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, trail_paint)
		for i in ages.size():
			var fade := clampf(1.0 - ages[i] / TRAIL_LIFETIME, 0.0, 1.0)
			var base := samples[i * 2]
			var tip := samples[i * 2 + 1]
			var inner := Color(hue * 0.5, fade * 0.08)
			var outer := Color(hue, fade * 0.82)
			if rim:
				inner = Color(1.0, 0.71, 0.18, fade * 0.8)
				outer = Color(1.0, 1.0, 0.86, fade)
			trail.surface_set_color(inner)
			trail.surface_add_vertex(tip.lerp(base, fade * (0.075 if rim else 1.0)))
			trail.surface_set_color(outer)
			trail.surface_add_vertex(tip.lerp(base, 0.0 if rim else fade * 0.075))
		trail.surface_end()
