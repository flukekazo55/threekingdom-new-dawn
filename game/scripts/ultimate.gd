extends Node3D

signal finished
const Spirit = preload("res://scripts/dragon_spirit.gd")
const Hero = preload("res://scripts/guan_yu.gd")
const City = preload("res://scripts/world.gd")
const DURATION := 12.0
const DUSK := {
	"zenith": [Color("5a6fa8"), Color("0b1a35")], "horizon": [Color("ffc48a"), Color("1d5a63")],
	"peaks": [Color("8a5a72"), Color("0d2c3c")], "cloud_lit": [Color("ffd9ae"), Color("3f8f8c")],
	"cloud_shade": [Color("c07a86"), Color("12304a")], "sun_glow": [Color("ffb060"), Color("1f7a68")],
}
@onready var hero: Hero = $Hero
@onready var view: Camera3D = $Camera
@onready var city: City = $City
var dragon := Spirit.new()
var elapsed := 0.0
var curtain := ColorRect.new()
var done := false
var cue := 0
# In battle only the dragon's release is played, out in the field.
var brief := false
var area := City.VILLAGE
var center := Vector3(0, 0, 5.0)
var ending := DURATION

func _ready() -> void:
	city.load_area(area)
	if brief:
		# Clear of the field gate and the war banner.
		center = Vector3(0.6, 0, 3.3)
		elapsed = 5.3
		ending = 9.7
		cue = 1
		$Score.play(elapsed)
		$Blade.play(elapsed)
	else:
		# Clear the performing lane. The game world is never used as a stage.
		city.keeper.hide()
		for actor in city.street.people:
			if actor.start != actor.finish:
				actor.hide()
	hero.position = center
	add_child(dragon)
	dragon.position = center
	dragon.hide()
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
	_camera(elapsed)

func _shot(eye: Vector3, aim: Vector3, fov: float) -> void:
	view.position = center + eye
	view.look_at(center + aim)
	view.fov = fov

func _camera(t: float) -> void:
	if t < 2.4:
		var u := smoothstep(0, 2.7, t)
		_shot(Vector3(-1.23, 2.15, 4.6).lerp(Vector3(-0.36, 0.87, 2.78),u), Vector3(0, 0.87, 0), 43-4*u)
	elif t < 3.0:
		_shot(Vector3((t-2.7)*0.4, 1.04, 1.41), Vector3(0, 1.02, 0), 30-6*(t-2.4))
	elif t < 5.45:
		var u := (t-3.0)/2.45
		_shot(Vector3(1.01-2.1*u, 0.69+0.45*u, 2.82+0.46*u), Vector3(0, 0.91, 0.1), 40)
	elif t < 6.64:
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
	view.environment.fog_light_color = Color("ffb079").lerp(Color("0e4d60"),charge)
	# The evening sky turns to jade night while the dragon gathers, and the lanterns take over.
	city.art.skin.set_shader_parameter("glow", 1.0 + 1.8 * charge)
	for paint: String in DUSK:
		city.sky.set_shader_parameter(paint, DUSK[paint][0].lerp(DUSK[paint][1], charge))
	curtain.color = Color(0.73,1,0.92,burst*0.58) if burst > 0.01 else Color(0.012,0.023,0.044,1.0-smoothstep(0,0.41,t)+smoothstep(ending-0.76,ending-0.02,t))

func _process(delta: float) -> void:
	var t := elapsed
	if t >= ending:
		finish()
		return
	# Slow the raised blade, release at 8.16 seconds, then settle.
	var speed := 1.0
	if t < 2.18:
		hero.position.z = center.z - 1.6 + t * 1.6 / 2.18
		hero.animate(delta, delta*1.6/2.18, false, false)
	else:
		hero.position = center
		if t >= 2.72 and cue == 0:
			cue += 1
			hero.perform(&"Combo")
		if t >= 5.5 and cue == 1:
			cue += 1
			hero.perform(&"Skill")
		if t >= 5.5 and t < 7.8:
			speed = 0.264
		elif t >= 7.8 and t < 8.36:
			speed = 0.75
		if t >= 9.62 and cue == 2:
			cue += 1
			hero.perform(&"Victory")
		hero.animate(delta*speed,0,false,false)
	dragon.display(t)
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
