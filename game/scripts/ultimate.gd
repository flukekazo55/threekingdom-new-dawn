extends Node3D

signal finished
const Spirit = preload("res://scripts/dragon_spirit.gd")
const Hero = preload("res://scripts/guan_yu.gd")
const City = preload("res://scripts/world.gd")
const CENTER := Vector3(0, 0, 5.0)
const DURATION := 12.0
@onready var hero: Hero = $Hero
@onready var view: Camera3D = $Camera
@onready var city: City = $City
var dragon := Spirit.new()
var elapsed := 0.0
var curtain := ColorRect.new()
var done := false
var cue := 0

func _ready() -> void:
	city.load_area(false)
	# Clear the performing lane. The game world is never used as a stage.
	city.keeper.hide()
	for actor in city.street.people:
		if actor.start != actor.finish:
			actor.hide()
	hero.position = CENTER
	add_child(dragon)
	dragon.position = CENTER
	dragon.hide()
	var sky := Environment.new()
	sky.background_mode = Environment.BG_COLOR
	sky.background_color = Color("e89660")
	sky.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.ambient_light_color = Color("9cb6cd")
	sky.ambient_light_energy = 0.59
	sky.fog_enabled = true
	sky.fog_light_color = Color("ffb079")
	sky.fog_density = 0.018
	view.environment = sky
	view.make_current()
	var overlay := CanvasLayer.new()
	overlay.layer = 8
	add_child(overlay)
	overlay.add_child(curtain)
	curtain.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	curtain.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_camera(0)

func _shot(eye: Vector3, aim: Vector3, fov: float) -> void:
	view.position = CENTER + eye
	view.look_at(CENTER + aim)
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
	$Sun.light_energy = 0.66-0.34*charge
	view.environment.fog_density = 0.018 + 0.075*charge
	view.environment.fog_light_color = Color("ffb079").lerp(Color("0e4d60"),charge)
	view.environment.background_color = Color("e89660").lerp(Color("172743"),charge)
	curtain.color = Color(0.73,1,0.92,burst*0.58) if burst > 0.01 else Color(0.012,0.023,0.044,1.0-smoothstep(0,0.41,t)+smoothstep(11.24,11.98,t))

func _process(delta: float) -> void:
	var t := elapsed
	if t >= DURATION:
		finish()
		return
	# Slow the raised blade, release at 8.16 seconds, then settle.
	var speed := 1.0
	if t < 2.18:
		hero.position.z = CENTER.z - 1.6 + t * 1.6 / 2.18
		hero.animate(delta, delta*1.6/2.18, false, false)
	else:
		hero.position = CENTER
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
	set_process(false)
	finished.emit()
