extends Node3D

# Small ambient actors share a single static market and have no quest triggers.
const STALLS := [Vector3(-3.57, 0, 3.72), Vector3(3.93, 0, 5.02), Vector3(3.4, 0, -3.92)]
const STAND := Vector3(0, 0.3, -0.8)
const TOWERS := [Vector3(-7.45, 2.1, -10.84), Vector3(7.45, 2.1, -10.84), Vector3(3.83, 0, -7.18)]
var people: Array[Pedestrian] = []
var clock := 0.0

class Pedestrian extends "res://scripts/figure.gd":
	var start: Vector3
	var finish: Vector3
	var phase: float

	func advance(seconds: float, delta: float) -> void:
		var distance := start.distance_to(finish)
		if distance == 0.0:
			animate(delta, 0.0)
			return
		var duration := distance / 0.84
		var half := duration + 1.6
		var n := fposmod(seconds + phase, half * 2.0)
		var across := fposmod(n, half)
		var progress := minf(across / duration, 1.0)
		var before := transform
		position = start.lerp(finish, progress if n < half else 1.0 - progress)
		var turn := smoothstep(duration + 0.85, half, across)
		rotation.y = atan2(finish.x - start.x, finish.z - start.z) + PI * (turn + (0 if n < half else 1))
		# Turning on the spot takes a few small steps.
		var pivot := before.basis.z.angle_to(basis.z) * 0.1
		animate(delta, before.origin.distance_to(position) + pivot if delta > 0.0 else 0.0)

func _citizen(a: Vector3, b: Vector3, person: String, size: float) -> void:
	var actor := Pedestrian.new()
	actor.person = person
	actor.start = a
	actor.finish = b
	actor.position = a
	actor.phase = people.size() * 2.11
	actor.breeze = actor.phase
	actor.scale = Vector3.ONE * size
	people.append(actor)
	add_child(actor)
	actor.advance(0.0, 0.0)
	actor.animator.advance(actor.phase)

func furnish(art: RefCounted) -> void:
	for side: int in [-1, 1]:
		for bay in 4:
			art.put("Rampart", Vector3(side * (3.95 + 3.4 * bay), 0, -10.84))
			art.put("Pennant", Vector3(side * (2.75 + 3.4 * bay), 2.1, -10.7), 0, Vector3.ONE * 1.15)
	for tower: Vector3 in TOWERS:
		art.put("Watchtower", tower)
	art.put("Pagoda", Vector3(-3.89, 0, -15.8))
	for i in 3:
		var at: Vector3 = STALLS[i]
		art.put(["StallBuns", "StallFruit", "StallRemedies"][i], at)
		# Hung on the far corner, clear of the seller's face.
		art.put("Lantern", at + Vector3(signf(at.x) * 1.13, 1.53, 0.8), 0, Vector3.ONE * 0.52)
	for z: float in [-1.35, -7.96]:
		art.put("Festoon", Vector3(0, 0, z))
		for i in range(-2, 3):
			var x := i * 0.94
			art.put("Lantern", Vector3(x, 3.19 + 0.0725 * x * x, z), 0, Vector3.ONE * 0.82)

func _ready() -> void:
	for i in 3:
		var at: Vector3 = STALLS[i] + STAND
		_citizen(at, at, ["Buns", "Fruit", "Elder"][i], [0.98, 0.95, 0.94][i])
	_citizen(Vector3(1.5, 0, -4.3), Vector3(1.5, 0, 4.4), "Guard", 1.0)
	_citizen(Vector3(-1.87, 0, -6.79), Vector3(-1.87, 0, -0.2), "Lady", 0.95)
	_citizen(Vector3(-5.88, 0, 2.45), Vector3(-5.88, 0, 0.92), "Farmer", 0.98)
	_citizen(Vector3(6.31, 0, 6.32), Vector3(1.68, 0, 6.32), "Child", 0.78)

func _process(delta: float) -> void:
	clock += delta
	for actor in people:
		actor.advance(clock, delta)
