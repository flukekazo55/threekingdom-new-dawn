extends Node3D

# Small ambient actors share a single static market and have no quest triggers.
const Shapes = preload("res://scripts/primitives.gd")
const RED := Color("ad3323")
const GOLD := Color("f7bc58")
const TILE := Color("294657")
const WOOD := Color("6f3728")
const JADE := Color("17675f")
const SILK := Color("ffe7b1")
const STALLS := [Vector3(-3.57, 0, 3.72), Vector3(3.93, 0, 5.02), Vector3(3.4, 0, -4.42)]
var art := Shapes.new(8)
var lanterns: Array[Node3D] = []
var people: Array[Pedestrian] = []
var steam: Array[Node3D] = []
var clock := 0.0

class Pedestrian extends Node3D:
	var start: Vector3
	var finish: Vector3
	var phase: float
	var gait := 0.0
	var torso := Node3D.new()
	var legs: Array[Node3D] = []
	var sleeves: Array[Node3D] = []

	func advance(seconds: float, delta: float) -> void:
		var t := seconds + phase
		var distance := start.distance_to(finish)
		var walk := 0.0
		if distance > 0.0:
			var duration := distance / 0.84
			var half := duration + 1.6
			var n := fposmod(t, half * 2.0)
			var across := fposmod(n, half)
			var progress := minf(across / duration, 1.0)
			if across < duration:
				gait += delta * 8.7
				walk = sin(gait) * minf(1.0, (duration - across) * 5.0)
			position = start.lerp(finish, progress if n < half else 1.0 - progress)
			var turn := smoothstep(duration + 0.85, half, across)
			rotation.y = atan2(finish.x - start.x, finish.z - start.z) + PI * (turn + (0 if n < half else 1))
		torso.position.y = absf(walk) * 0.025 + 0.009 * sin(3.0 * t)
		torso.rotation.y = walk * 0.09 + (0.16 * sin(t * 1.6) if distance == 0 else 0.0)
		for i in 2:
			var swing := walk if i == 0 else -walk
			legs[i].rotation.x = swing * 0.64
			sleeves[i].rotation.x = -0.13 - swing * 0.45
		if distance == 0:
			sleeves[1].rotation.x = -0.35 - pow(maxf(0, sin(t * 1.7)), 3) * 1.28

func _pivot(at: Vector3) -> Node3D:
	var node := Node3D.new()
	node.position = at
	add_child(node)
	return node

func _citizen(a: Vector3, b: Vector3, robe: Color, hat: bool, facing := 0.0) -> void:
	var actor := Pedestrian.new()
	actor.start = a
	actor.finish = b
	actor.position = a
	actor.phase = people.size() * 2.11
	actor.rotation.y = facing
	actor.scale = Vector3.ONE * (0.88 + 0.06 * (people.size() % 3))
	people.append(actor)
	add_child(actor)
	actor.add_child(actor.torso)
	var parts := Shapes.new(8)
	var skin := Color("ecab80")
	var hair := Color("302233")
	parts.tube(Vector3.UP * 0.46, Vector3(0.43, 0.41, 0.35), robe, Vector3.ZERO, Shapes.Shape.FLARE)
	parts.tube(Vector3.UP * 0.42, Vector3(0.403, 0.06, 0.33), WOOD)
	parts.box(Vector3(0.012, 0.555, 0.156), Vector3(0.045, 0.25, 0.036), SILK, Vector3(0, 0, -34))
	parts.ball(Vector3(0, 0.82, 0.03), Vector3(0.478, 0.45, 0.435), skin)
	parts.ball(Vector3(0, 0.896, -0.036), Vector3(0.515, 0.446, 0.482), hair)
	for s in [-1, 1]:
		parts.ball(Vector3(0.084 * s, 0.819, 0.232), Vector3(0.033, 0.063, 0.028), hair)
	if hat:
		parts.tube(Vector3.UP * 1.112, Vector3(0.71, 0.278, 0.71), Color("e0a449"), Vector3.ZERO, Shapes.Shape.TIP)
		parts.tube(Vector3.UP * 0.976, Vector3(0.712, 0.028, 0.712), WOOD)
	else:
		parts.ball(Vector3(0, 1.105, -0.096), Vector3.ONE * 0.221, hair)
		parts.tube(Vector3(0, 1.09, -0.096), Vector3(0.25, 0.043, 0.25), GOLD)
	parts.build(actor.torso)
	for s in [-1, 1]:
		var leg := Node3D.new()
		actor.add_child(leg)
		actor.legs.append(leg)
		leg.position = Vector3(s * 0.09, 0.31, 0)
		parts.tube(Vector3.DOWN * 0.132, Vector3(0.135, 0.247, 0.14), TILE)
		parts.ball(Vector3(0, -0.249, 0.03), Vector3(0.15, 0.124, 0.232), hair)
		parts.build(leg)
		var arm := Node3D.new()
		actor.torso.add_child(arm)
		actor.sleeves.append(arm)
		arm.position = Vector3(s * 0.175, 0.585, 0)
		parts.tube(Vector3.DOWN * 0.118, Vector3(0.16, 0.255, 0.165), robe)
		parts.ball(Vector3.DOWN * 0.26, Vector3.ONE * 0.124, skin)
		parts.build(arm)
	actor.advance(0.0, 0.0)

func _tower(at: Vector3, floors: int) -> void:
	for level in floors:
		var width := 3.65 - 0.44 * level
		var base := at + Vector3.UP * (level * 1.48)
		art.box(base + Vector3.UP * 0.66, Vector3(width - 1.2, 1.32, width - 1.2), RED)
		for side in 4:
			var normal := Vector3.BACK.rotated(Vector3.UP, side * PI / 2)
			var axis := normal.cross(Vector3.UP)
			var wall := base + normal * (width * 0.5 - 0.586)
			for i in range(-2, 3):
				var window := wall + axis * (i * (width - 1.24) * 0.18) + Vector3.UP * 0.85
				art.box(window, Vector3(0.19, 0.57, 0.19), Color("ffba59"))
			art.box(base + Vector3.UP * 1.35 + normal * width * 0.31, Vector3(width, 0.16, width * 0.49), TILE, Vector3(23, side * 90, 0))
			art.box(base + Vector3.UP * 1.015 + normal * width * 0.51, Vector3(width, 0.074, 0.1), GOLD, Vector3(0, side * 90, 0))
			var tip := base + (normal + axis) * width * 0.51 + Vector3.UP * 1.18
			art.box(tip, Vector3(0.81, 0.127, 0.19), TILE, Vector3(0, side * 90 + 45, -32))
			art.ball(tip + Vector3.UP * 0.22, Vector3.ONE * 0.145, GOLD)
	art.tube(at + Vector3.UP * (floors * 1.48 + 0.46), Vector3(0.55, 1.73, 0.55), GOLD, Vector3.ZERO, Shapes.Shape.TIP)

func _market(at: Vector3, cloth: Color, kind: int) -> void:
	art.box(at + Vector3.UP * 0.36, Vector3(2.15, 0.72, 0.92), WOOD)
	art.box(at + Vector3.UP * 0.74, Vector3(2.29, 0.09, 1.0), Color("c98a4b"))
	for s in [-1, 1]:
		art.tube(at + Vector3(s * 1.005, 0.94, -0.27), Vector3(0.091, 1.88, 0.091), RED)
	for i in range(-4, 5):
		var x := 0.26 * i
		var paint := cloth if i % 2 == 0 else cloth.lightened(0.15)
		art.box(at + Vector3(x, 1.78, 0), Vector3(0.26, 0.062, 1.68), paint, Vector3(13, 0, 0))
		art.box(at + Vector3(x, 1.503, 0.808), Vector3(0.255, 0.194, 0.05), paint)
		art.box(at + Vector3(x, 1.416, 0.813), Vector3(0.255, 0.031, 0.057), GOLD)
	for tray in range(-1, 2):
		var center := at + Vector3(0.58 * tray, 0.83, 0.12)
		art.tube(center, Vector3(0.534, 0.10, 0.534), Color("b5783d"))
		for i in 7:
			var angle := TAU * i / 6.0
			var pos := Vector3(0, 0.168, 0) if i == 6 else Vector3(cos(angle) * 0.156, 0.083, sin(angle) * 0.156)
			var fruit: Color = [SILK, Color("ff9c23"), Color("de4126"), Color("a9c747")][(kind + tray + 1) % 4]
			art.ball(center + pos, Vector3.ONE * 0.153, fruit)
	_citizen(at + Vector3.FORWARD * 0.65, at + Vector3.FORWARD * 0.65, cloth, kind == 1)
	if kind == 0:
		var mist := Shapes.new(7)
		for i in 4:
			var puff := _pivot(at + Vector3(-0.58, 1.04, 0.13))
			mist.ball(Vector3.ZERO, Vector3.ONE * 0.11, Color("fff5d9"))
			mist.build(puff, false)
			steam.append(puff)

func _festoon(z: float) -> void:
	for s in [-1, 1]:
		art.tube(Vector3(s * 2.59, 1.88, z), Vector3(0.092, 3.76, 0.092), WOOD)
		art.ball(Vector3(s * 2.59, 3.78, z), Vector3.ONE * 0.16, GOLD)
	var paper := Shapes.new(8)
	for i in range(-5, 6):
		var at := Vector3(i * 0.47, 3.198 + i * i * 0.016, z)
		art.box(at, Vector3(0.509, 0.026, 0.026), WOOD, Vector3(0, 0, i * 3.8))
		if i % 2 == 0:
			continue
		var pivot := _pivot(at)
		lanterns.append(pivot)
		paper.tube(Vector3.DOWN * 0.25, Vector3(0.122, 0.383, 0.122), GOLD)
		paper.ball(Vector3.DOWN * 0.25, Vector3(0.317, 0.35, 0.317), Color("ef4428"))
		paper.tube(Vector3.DOWN * 0.49, Vector3(0.038, 0.17, 0.038), RED)
		paper.build(pivot, false)

func _ready() -> void:
	for s in [-1, 1]:
		art.box(Vector3(s * 9.0, 1.06, -10.84), Vector3(13.6, 2.12, 1.01), Color("bda182"))
		art.box(Vector3(s * 9.0, 2.24, -10.84), Vector3(13.6, 0.24, 1.31), TILE)
		for i in 15:
			art.box(Vector3(s * (2.64 + i * 0.91), 2.51, -10.84), Vector3(0.52, 0.38, 1.1), Color("cdac85"))
		_tower(Vector3(s * 7.45, 1.82, -10.84), 3)
	_tower(Vector3(3.83, 0, -7.18), 3)
	_tower(Vector3(-3.89, 0, -15.8), 5)
	_market(STALLS[0], RED, 0)
	_market(STALLS[1], JADE, 1)
	_market(STALLS[2], Color("bb5429"), 2)
	_festoon(-1.35)
	_festoon(-7.96)
	art.build(self)
	_citizen(Vector3(1.79, 0, -5.6), Vector3(1.79, 0, 4.4), Color("418ca2"), true)
	_citizen(Vector3(-1.87, 0, -6.79), Vector3(-1.87, 0, -0.2), Color("af516f"), false)
	_citizen(Vector3(-5.88, 0, 2.45), Vector3(-5.88, 0, 0.92), Color("956337"), true)
	_citizen(Vector3(6.31, 0, 6.32), Vector3(1.68, 0, 6.32), Color("785293"), false)

func _process(delta: float) -> void:
	clock += delta
	for actor in people:
		actor.advance(clock, delta)
	for i in lanterns.size():
		lanterns[i].rotation.z = sin(2.35 * clock + i * 0.61) * 0.15
	for i in steam.size():
		var u := fposmod(clock * 0.9 + i * 0.25, 1.0)
		steam[i].position = STALLS[0] + Vector3(-0.58 + 0.16 * u * u, 1.06 + 0.38 * u, 0.13)
		steam[i].scale = Vector3.ONE * (0.01 + sin(u * PI) * 0.79)
