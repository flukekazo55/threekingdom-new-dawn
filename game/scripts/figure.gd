extends Node3D

const Shapes = preload("res://scripts/primitives.gd")
const HAIR := Color("192e52")
const LIGHT_HAIR := Color("304e76")
const SKIN := Color("faba8c")
const GOLD := Color("ffce60")
const IVORY := Color("fff1c9")
const JADE := Color("139989")
const LEATHER := Color("88422c")

var keeper := false
var torso := Node3D.new()
var eyes := Node3D.new()
var arms: Array[Node3D] = []
var boots: Array[Node3D] = []
var time := 0.0
var stride := 0.0

func _ready() -> void:
	var art := Shapes.new()
	art.ball(Vector3(0, 0.014, 0), Vector3(0.66, 0.014, 0.41), Color("846e51"))
	art.build(self, false)
	add_child(torso)
	torso.add_child(eyes)
	var cloth := Color("b94932") if keeper else JADE
	art.tube(Vector3(0, 0.426, 0), Vector3(0.46, 0.37, 0.376), cloth, Vector3.ZERO, Shapes.Shape.FLARE)
	art.tube(Vector3(0, 0.248, 0), Vector3(0.465, 0.04, 0.38), IVORY)
	art.tube(Vector3(0, 0.411, 0), Vector3(0.419, 0.064, 0.345), LEATHER)
	art.box(Vector3(0, 0.41, 0.177), Vector3(0.076, 0.06, 0.016), GOLD)
	for side in [-1, 1]:
		art.box(Vector3(0.061 * side, 0.545, 0.154), Vector3(0.05, 0.19, 0.043), IVORY, Vector3(0, 0, -42 * side))
		for n in 3:
			art.ball(Vector3((0.032 + 0.046 * n) * side, 0.31 + 0.014 * (n % 2), 0.183 - 0.013 * n), Vector3(0.064, 0.018, 0.015), Color("80e1c0"), Vector3(0, 0, (18 - n * 19) * side))
		_limb(side, cloth)
	if not keeper:
		art.box(Vector3(0.015, 0.459, 0.197), Vector3(0.039, 0.5, 0.029), LEATHER, Vector3(0, 0, 45))
		art.box(Vector3(0.017, 0.459, -0.179), Vector3(0.045, 0.5, 0.025), LEATHER, Vector3(0, 0, 45))
		art.box(Vector3(0.215, 0.302, 0.153), Vector3(0.205, 0.18, 0.108), LEATHER, Vector3(0, 12, -6))
		art.box(Vector3(0.229, 0.343, 0.203), Vector3(0.212, 0.086, 0.026), Color("c4773e"), Vector3(0, 12, -6))
		art.ball(Vector3(0.238, 0.317, 0.223), Vector3.ONE * 0.039, GOLD)
	_head(art)
	art.build(torso)

func _limb(side: int, cloth: Color) -> void:
	var sleeve := Node3D.new()
	sleeve.position = Vector3(0.2 * side, 0.54, 0)
	torso.add_child(sleeve)
	arms.append(sleeve)
	var art := Shapes.new()
	art.ball(Vector3(0.04 * side, -0.062, 0), Vector3(0.16, 0.236, 0.18), cloth, Vector3(0, 0, 30 * side))
	art.tube(Vector3(0.085 * side, -0.145, 0.014), Vector3(0.16, 0.049, 0.167), GOLD, Vector3(0, 0, 22 * side))
	art.ball(Vector3(0.1 * side, -0.201, 0.032), Vector3(0.122, 0.135, 0.13), SKIN)
	art.build(sleeve)
	var leg := Node3D.new()
	leg.position = Vector3(side * 0.102, 0.247, 0)
	add_child(leg)
	boots.append(leg)
	art.tube(Vector3(0, -0.072, 0), Vector3(0.145, 0.16, 0.143), HAIR)
	art.tube(Vector3(0, -0.121, 0), Vector3(0.153, 0.032, 0.153), Color("bf6a37"))
	art.ball(Vector3(0, -0.178, 0.032), Vector3(0.174, 0.134, 0.23), Color("542e2a"))
	art.ball(Vector3(0, -0.214, 0.035), Vector3(0.177, 0.056, 0.233), Color("dfa661"))
	art.build(leg)

func _head(art: Shapes) -> void:
	var hair := Color("412e36") if keeper else HAIR
	var gaze := Shapes.new()
	art.ball(Vector3(0, 0.927, -0.078), Vector3(0.84, 0.764, 0.736), hair)
	art.ball(Vector3(0, 0.868, 0.06), Vector3(0.755, 0.626, 0.634), SKIN)
	for side in [-1, 1]:
		art.ball(Vector3(0.36 * side, 0.829, 0.04), Vector3(0.115, 0.145, 0.112), SKIN)
		art.ball(Vector3(0.343 * side, 0.984, 0.126), Vector3(0.115, 0.315, 0.22), hair, Vector3(0, 0, 10 * side))
		art.ball(Vector3(0.217 * side, 0.779, 0.303), Vector3(0.101, 0.042, 0.021), Color("f58f75"), Vector3(0, 34 * side, 0))
		art.ball(Vector3(0.141 * side, 0.979, 0.332), Vector3(0.119, 0.023, 0.031), hair, Vector3(0, 24 * side, 9 * side))
		var eye := Vector3(side * 0.146, 0, 0.354)
		gaze.ball(eye, Vector3(0.091, 0.131, 0.048), Color("21213a"))
		gaze.ball(eye + Vector3(0, -0.025, 0.019), Vector3(0.066, 0.055, 0.016), Color("976045"))
		gaze.ball(eye + Vector3(-0.016, 0.026, 0.025), Vector3.ONE * 0.032, Color.WHITE)
		gaze.ball(eye + Vector3(0.015, -0.029, 0.026), Vector3.ONE * 0.013, IVORY)
		art.ball(Vector3(0.019 * side, 0.747, 0.355), Vector3(0.055, 0.016, 0.015), Color("9a463e"), Vector3(0, 0, 16 * side))
	eyes.position.y = 0.874
	gaze.build(eyes)
	if keeper:
		art.tube(Vector3(0, 1.205, -0.024), Vector3(0.85, 0.316, 0.786), hair, Vector3.ZERO, Shapes.Shape.FLARE)
		art.tube(Vector3(0, 1.074, -0.017), Vector3(0.867, 0.067, 0.795), GOLD)
		art.box(Vector3(0, 1.152, 0.364), Vector3(0.106, 0.102, 0.043), JADE, Vector3(0, 0, 45))
		art.ball(Vector3(0, 0.622, 0.24), Vector3(0.242, 0.239, 0.16), hair)
	else:
		art.ball(Vector3(0, 1.118, -0.019), Vector3(0.846, 0.411, 0.751), HAIR)
		for i in 5:
			art.ball(Vector3((i - 2) * 0.131, 1.108 + 0.025 * (i % 2), 0.311 - absf(i - 2) * 0.041), Vector3(0.186, 0.265, 0.136), HAIR, Vector3(0, 0, -26))
		art.tube(Vector3(0, 1.146, -0.013), Vector3(0.875, 0.083, 0.824), GOLD, Vector3(0, 0, 4))
		art.ball(Vector3(0.13, 1.14, -0.42), Vector3(0.14, 0.114, 0.092), GOLD)
		for side: int in [-1, 1]:
			art.ball(Vector3(0.13 + side * 0.081, 1.04, -0.423), Vector3(0.061, 0.294, 0.046), GOLD, Vector3(0, 0, 33 * side))
		art.ball(Vector3(-0.265, 1.254, -0.068), Vector3(0.35, 0.329, 0.344), HAIR)
		art.ball(Vector3(-0.302, 1.329, 0.057), Vector3(0.163, 0.031, 0.045), LIGHT_HAIR, Vector3(0, 0, -18))
		art.ball(Vector3(-0.38, 1.202, 0.218), Vector3.ONE * 0.107, Color("fe8551"))
		for n in 2:
			art.ball(Vector3(-0.453, 1.105 + n * 0.116, 0.143), Vector3(0.247, 0.065, 0.05), GOLD, Vector3(0, 0, 42 - 55 * n))

func animate(delta: float, distance: float) -> void:
	time += delta
	stride = stride + distance * 5.3 if distance > 0.0001 else 0.0
	torso.position.y = 0.009 * sin(time * 3.4) + absf(sin(stride)) * 0.023
	eyes.scale.y = 0.09 if fmod(time, 3.4) > 3.25 else 1.0
	for i in 2:
		var swing := sin(stride) * (1 if i == 0 else -1)
		arms[i].rotation.x = swing * 0.68 + 0.035 * cos(time * 3)
		boots[i].rotation.x = -swing * 0.74
