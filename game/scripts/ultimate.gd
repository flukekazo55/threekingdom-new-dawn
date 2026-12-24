extends Node3D

signal finished
const Heroes = preload("res://scripts/heroes.gd")
const Hero = preload("res://scripts/guan_yu.gd")
const City = preload("res://scripts/world.gd")
const DURATION := 12.0
const STAMP := Heroes.Quake.STAMP
const DUSK := {
	"zenith": Color("5a6fa8"), "horizon": Color("ffc48a"), "peaks": Color("8a5a72"),
	"cloud_lit": Color("ffd9ae"), "cloud_shade": Color("c07a86"), "sun_glow": Color("ffb060"),
}
# When each general starts which move.
const ACTS: Array[Array] = [
	[[2.72, &"Combo"], [5.5, &"Skill"], [9.62, &"Victory"]],
	# A whirl, a thrust at the viewer, then the shout of Changban bridge: he leaps, stamps at 6.57 and lets go at 8.13.
	[[2.72, &"Skill"], [4.4, &"Attack"], [5.4, &"Roar"], [9.75, &"Victory"]],
	# Three strokes, then the charge: he calls, sinks and flies off at 6.52, and stands again at 8.
	[[2.72, &"Combo"], [5.4, &"Charge"], [9.75, &"Victory"]],
]
# When each of them says the name of the move, inside the part that battles show too.
const CALL: Array[Vector2] = [Vector2(5.45, 6.3), Vector2(7.0, 7.8), Vector2(5.45, 6.3)]
# What the sky turns into while each general's power gathers, then its light, its haze and the flash of the blow.
const NIGHT: Array[Dictionary] = [
	{"zenith": Color("0b1a35"), "horizon": Color("1d5a63"), "peaks": Color("0d2c3c"), "cloud_lit": Color("3f8f8c"), "cloud_shade": Color("12304a"),
		"sun_glow": Color("1f7a68"), "light": Color(0.12, 1, 0.7), "haze": Color("0e4d60"), "flash": Color(0.73, 1, 0.92)},
	{"zenith": Color("4b3a44"), "horizon": Color("e0a45c"), "peaks": Color("6e4a3c"), "cloud_lit": Color("d9a86c"), "cloud_shade": Color("5a4240"),
		"sun_glow": Color("ffc070"), "light": Color(1, 0.62, 0.25), "haze": Color("a87a4e"), "flash": Color(1, 0.95, 0.82)},
	{"zenith": Color("0c1638"), "horizon": Color("4d6fb4"), "peaks": Color("1c2c56"), "cloud_lit": Color("93b2ea"), "cloud_shade": Color("243364"),
		"sun_glow": Color("a9c9ff"), "light": Color(0.5, 0.74, 1), "haze": Color("37508c"), "flash": Color(0.88, 0.95, 1)},
]
var who := Heroes.GUAN_YU
var words: Array[Vector3] = []
var title := Label.new()
var hero: Hero
@onready var view: Camera3D = $Camera
@onready var city: City = $City
var spirit: Node3D
var elapsed := 0.0
var curtain := ColorRect.new()
var done := false
var cue := 0
# In battle only the release is played, out in the field.
var brief := false
# The player switched camera shake off.
var steady := false
var area := City.VILLAGE
var center := Vector3(0, 0, 5.0)
var ending := DURATION

func _ready() -> void:
	hero = Heroes.CAST[who].scene.instantiate()
	hero.name = "Hero"
	add_child(hero)
	spirit = Heroes.CAST[who].spirit.new()
	$Blade.stream = Heroes.CAST[who].sound
	$Blade.play()
	$Jade.light_color = NIGHT[who].light
	city.load_area(area)
	if brief:
		# Clear of the field gate and the war banner.
		center = Vector3(0.6, 0, 3.3)
		elapsed = 5.3
		ending = 9.7
		while ACTS[who][cue][0] < elapsed:
			cue += 1
		$Score.play(elapsed)
		$Blade.play(elapsed)
	else:
		# Clear the performing lane. The game world is never used as a stage.
		city.keeper.hide()
		for actor in city.street.people:
			if actor.start != actor.finish:
				actor.hide()
	hero.position = center
	add_child(spirit)
	spirit.position = center
	spirit.hide()
	var sky := Environment.new()
	sky.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.ambient_light_color = Color("9cb6cd")
	sky.ambient_light_energy = 0.62
	sky.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	sky.tonemap_white = 3.5
	sky.glow_enabled = true
	sky.glow_intensity = 0.55
	sky.glow_bloom = 0.04
	sky.adjustment_enabled = true
	sky.adjustment_saturation = 1.1
	sky.fog_enabled = true
	sky.fog_light_color = Color("ffb079")
	view.environment = sky
	city.sky.set_shader_parameter("sun", $Sun.basis.z)
	view.make_current()
	var overlay := CanvasLayer.new()
	overlay.layer = 8
	add_child(overlay)
	overlay.add_child(curtain)
	curtain.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	curtain.mouse_filter = Control.MOUSE_FILTER_IGNORE
	words = Hero.Face.read(Heroes.CAST[who].ultimate, CALL[who].y - CALL[who].x)
	title.text = Heroes.CAST[who].ultimate
	title.add_theme_font_override("font", preload("res://assets/fonts/NotoSansThai.ttf"))
	title.add_theme_font_size_override("font_size", 54)
	title.add_theme_color_override("font_color", Color("fff3d0"))
	title.add_theme_color_override("font_outline_color", Color(NIGHT[who].haze.darkened(0.55), 0.95))
	title.add_theme_constant_override("outline_size", 16)
	title.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	title.offset_bottom = -36
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	overlay.add_child(title)
	_speak(elapsed)
	_camera(elapsed)

# He calls out the move. The name stays a moment longer than his mouth moves.
func _speak(t: float) -> void:
	var call := CALL[who]
	title.visible = t > call.x and t < call.y + 0.55
	title.modulate.a = smoothstep(call.x, call.x + 0.12, t) - smoothstep(call.y + 0.3, call.y + 0.55, t)
	hero.voice = Hero.Face.QUIET
	hero.stare = t > call.x - 0.15 and t < 9.4
	if t > call.x and t < call.y:
		hero.voice = Hero.Face.shape_at(words, t - call.x)
	elif who == Heroes.ZHANG_FEI and t >= call.y and t < 9.35:
		# Rounded lips draw the breath, then the shout tears them open until it dies away.
		var roar := smoothstep(8.07, 8.16, t) * (1.0 - smoothstep(9.05, 9.35, t))
		hero.voice = Vector2(lerpf(0.3 * smoothstep(call.y, call.y + 0.15, t), 1.4 + 0.05 * sin(t * 47.0), roar), lerpf(0.55, 1.08, roar))
	elif who == Heroes.ZHAO_YUN and t > Heroes.Lance.HOME:
		# Back on his feet he only smiles.
		hero.voice = Vector2(0, 1.12)

func _shot(eye: Vector3, aim: Vector3, fov: float) -> void:
	view.position = center + eye
	view.look_at(center + aim)
	view.fov = fov

func _shout_camera(t: float) -> void:
	view.h_offset = 0.0
	view.v_offset = 0.0
	if t < 2.15:
		# Boots first, from the ground.
		var u := smoothstep(0, 2.15, t)
		_shot(Vector3(-0.95, 0.16, 2.5).lerp(Vector3(-0.6, 0.3, 2.35), u), Vector3(0, 0.45 + 0.35 * u, 0), 44)
	elif t < 2.72:
		_shot(Vector3(-0.32 + (t - 2.15) * 0.25, 1.12, 1.35), Vector3(0, 1.05, 0), 27)
	elif t < 4.32:
		# The whirl from above.
		var u := (t - 2.72) / 1.6
		_shot(Vector3(2.6 - 1.6 * u, 3.3 - 0.7 * u, 3.0), Vector3(0, 0.6, 0), 42)
	elif t < 5.4:
		# The thrust comes at the lens.
		_shot(Vector3(-0.45, 0.62, 3.5 - 0.25 * (t - 4.32)), Vector3(0.1, 0.85, 0), 40)
	elif t < STAMP:
		var u := (t - 5.4) / (STAMP - 5.4)
		_shot(Vector3(-1.5 + 0.3 * u, 0.14, 2.9), Vector3(0, 0.75 + 0.75 * sin(PI * smoothstep(0.35, 1.0, u)), 0), 50)
	elif t < 6.95:
		_shot(Vector3(-0.75, 0.24, 3.0 - 0.3 * (t - STAMP)), Vector3(0.05, 0.62, 0), 42)
	elif t < 8.12:
		var u := smoothstep(6.95, 8.12, t)
		_shot(Vector3(-0.8, 0.92, 2.1).lerp(Vector3(-0.35, 0.98, 1.55), u), Vector3(0, 0.98, 0), 38)
	elif t < 8.8:
		# Blown back by the voice.
		var u := 1.0 - exp(-(t - 8.12) * 7.0)
		_shot(Vector3(-0.35, 0.98, 1.55).lerp(Vector3(-0.7, 0.7, 4.1), u * smoothstep(8.12, 8.5, t)), Vector3(0, 1.0, 0), 38 + 12 * u * smoothstep(8.12, 8.5, t))
	elif t < 9.7:
		var u := (t - 8.8) / 0.9
		_shot(Vector3(-1.9 + 0.5 * u, 3.3 + 0.2 * u, 3.7), Vector3(0, 0.3, 0), 56)
	else:
		var u := smoothstep(9.7, 12.0, t)
		_shot(Vector3(-1.5 + 0.5 * u, 0.4, 2.9 - 0.3 * u), Vector3(0, 0.88, 0), 40)
	if not steady:
		var jolt := 0.06 * exp(-(t - STAMP) * 6.0) if t >= STAMP else 0.0
		jolt += 0.006 * smoothstep(7.3, 8.1, t) * (1.0 - smoothstep(9.0, 9.6, t)) + (0.07 * exp(-(t - 8.13) * 3.0) if t >= 8.13 else 0.0)
		view.h_offset = jolt * sin(t * 71.0)
		view.v_offset = jolt * sin(t * 93.0 + 1.0)

func _charge_camera(t: float) -> void:
	view.h_offset = 0.0
	view.v_offset = 0.0
	if t < 2.15:
		# Beside him at first, the scarf flying, then round to the front.
		var u := smoothstep(0, 2.15, t)
		_shot(Vector3(2.7, 0.45, -0.6).lerp(Vector3(1.0, 0.9, 2.6), u), Vector3(0, 0.75, -1.5 * (1.0 - u)), 42)
	elif t < 2.72:
		_shot(Vector3(-0.4 + (t - 2.15) * 0.25, 1.04, 1.4), Vector3(0, 0.99, 0), 27)
	elif t < 5.3:
		var u := (t - 2.72) / 2.58
		_shot(Vector3(-1.2 + 2.2 * u, 0.6 + 0.4 * u, 3.5), Vector3(0, 0.86, 0.2), 42)
	elif t < 6.4:
		var u := smoothstep(5.3, 6.4, t)
		_shot(Vector3(-0.5 + 0.25 * u, 1.0, 1.75 - 0.25 * u), Vector3(0.02, 0.96, 0), 33)
	elif t < 6.6:
		_shot(Vector3(-0.9, 0.35, 2.7), Vector3(0, 0.62, 0), 44)
	elif t < 7.9:
		# From above, so the star can be read, but under the roof of the field gate.
		var u := (t - 6.6) / 1.3
		_shot(Vector3(-2.4 + 1.5 * u, 2.9 - 0.2 * u, 3.9), Vector3(0, 0.25, 0), 60)
	elif t < 8.15:
		_shot(Vector3(-0.55, 0.6, 2.6 - 0.3 * (t - 7.9)), Vector3(0.05, 0.78, 0), 38)
	elif t < 9.7:
		var u := 1.0 - exp(-(t - 8.15) * 4.0)
		_shot(Vector3(-0.55, 0.6, 2.52).lerp(Vector3(-1.2, 1.6 + 0.35 * (t - 8.15), 4.9), u), Vector3(0.05, 0.78 + 0.25 * u, 0), 38 + 10 * u)
	else:
		var u := smoothstep(9.7, 12.0, t)
		_shot(Vector3(1.3 - 0.6 * u, 0.5, 3.0 - 0.3 * u), Vector3(0, 0.88, 0), 40)
	if not steady:
		var since := t - Heroes.Lance.START
		var jolt := 0.025 * exp(-fposmod(since, Heroes.Lance.LEG) * 20.0) if since > 0 and t < Heroes.Lance.HOME else 0.0
		jolt += 0.07 * exp(-(t - 8.16) * 5.0) if t >= 8.16 else 0.0
		view.h_offset = jolt * sin(t * 71.0)
		view.v_offset = jolt * sin(t * 93.0 + 1.0)

func _camera(t: float) -> void:
	if who == Heroes.ZHANG_FEI:
		_shout_camera(t)
	elif who == Heroes.ZHAO_YUN:
		_charge_camera(t)
	elif t < 2.4:
		var u := smoothstep(0, 2.7, t)
		_shot(Vector3(-1.23, 2.15, 4.6).lerp(Vector3(-0.36, 0.87, 2.78),u), Vector3(0, 0.87, 0), 43-4*u)
	elif t < 3.0:
		_shot(Vector3((t-2.7)*0.4, 1.04, 1.41), Vector3(0, 1.02, 0), 30-6*(t-2.4))
	elif t < 5.3:
		var u := (t-3.0)/2.45
		_shot(Vector3(1.01-2.1*u, 0.69+0.45*u, 2.82+0.46*u), Vector3(0, 0.91, 0.1), 40)
	elif t < 6.4:
		# Guan Yu opens his eyes and names the move.
		var u := smoothstep(5.3, 6.4, t)
		_shot(Vector3(-0.42 + 0.3 * u, 0.98, 1.6 - 0.25 * u), Vector3(0, 0.89, 0), 33)
	elif t < 6.94:
		var u := (t-5.45)/1.19
		_shot(Vector3(-1.81+0.48*u, 1.66+0.39*u, 3.36), Vector3(0, 0.83, 0), 38+5*u)
	elif t < 8.13:
		var u := (t-6.64)/1.49
		_shot(Vector3(-1.53+1.77*u, 0.58, 3.95), Vector3(0, 1.24, 0), 43-3*u)
	elif t < 9.54:
		var u := (t-8.13)/1.41
		_shot(Vector3(-3.08, 1.62+u*0.42, 3.81+1.3*u), Vector3(0, 1.18, 1.2+u), 47+3*u)
	else:
		var u := smoothstep(9.54,12.3,t)
		_shot(Vector3(-0.89+u, 0.59+u*0.25, 3.44-0.58*u), Vector3(0,0.87,0), 39)
	var charge := smoothstep(5.12, 6.33, t) * (1.0-smoothstep(8.31,9.75,t))
	var burst := exp(-absf(t-8.16)*23)
	$Jade.light_energy = charge*1.44 + 4.0*burst
	$Sun.light_energy = 1.5-1.05*charge
	view.environment.ambient_light_energy = 0.62-0.22*charge
	view.environment.fog_density = 0.006 + 0.03*charge
	view.environment.fog_light_color = Color("ffb079").lerp(NIGHT[who].haze, charge)
	# The evening sky darkens while the spirit gathers, and the lanterns take over.
	city.art.skin.set_shader_parameter("glow", 1.0 + 1.8 * charge)
	for paint: String in DUSK:
		city.sky.set_shader_parameter(paint, DUSK[paint].lerp(NIGHT[who][paint], charge))
	curtain.color = Color(NIGHT[who].flash, burst*0.58) if burst > 0.01 else Color(0.012,0.023,0.044,1.0-smoothstep(0,0.41,t)+smoothstep(ending-0.76,ending-0.02,t))

func _process(delta: float) -> void:
	var t := elapsed
	_speak(t)
	if t >= ending:
		finish()
		return
	# Guan Yu slows the raised blade, releases at 8.16 seconds, then settles.
	var speed := 1.0
	if t < 2.18:
		hero.position.z = center.z - 1.6 + t * 1.6 / 2.18
		hero.animate(delta, delta*1.6/2.18, false, false)
	else:
		hero.position = center
		if cue < ACTS[who].size() and t >= ACTS[who][cue][0]:
			hero.perform(ACTS[who][cue][1])
			# Slow machines overshoot the last move, which must end before the triumph can start.
			if ACTS[who][cue][1] != &"Victory" or hero.action == &"Victory":
				cue += 1
		if who == Heroes.ZHANG_FEI:
			var leap := clampf((t - 5.85) / (STAMP - 5.85), 0.0, 1.0)
			hero.position.y = center.y + 0.85 * sin(PI * pow(leap, 1.25))
		elif who == Heroes.ZHAO_YUN:
			var where := Heroes.Lance.path(t)
			hero.position = center + where.origin
			hero.basis = where.basis
		elif t >= 5.5 and t < 7.8:
			speed = 0.264
		elif t >= 7.8 and t < 8.36:
			speed = 0.75
		hero.animate(delta*speed,0,false,false)
	spirit.display(t)
	_camera(t)
	if OS.has_feature("movie"):
		# Keep capturing when the desktop window is occluded.
		RenderingServer.force_draw(false)
	elapsed += delta

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("pause_game") or event.is_action_pressed("ui_accept") or (event is InputEventScreenTouch and event.pressed):
		get_viewport().set_input_as_handled()
		finish()

func finish() -> void:
	if done:
		return
	done = true
	$Score.stop()
	$Blade.stop()
	set_process(false)
	finished.emit()
