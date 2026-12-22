extends Node3D

const Shapes = preload("res://scripts/primitives.gd")
const Figure = preload("res://scripts/figure.gd")
const KEEPER := Vector3(-1.44, 0, 1.69)
const WELL := Vector3(-2.98, 0, 1.0)
const CART := Vector3(0.87, 0.52, -0.93)
const GATE_Z := 9.0
const WOOD := Color("884329")
const DARK := Color("58342a")
const RED := Color("b83623")
const GOLD := Color("fac359")
const CREAM := Color("ffe4ae")
const BLUE := Color("344c9d")

var field := false
var keeper: Figure
var rotor: Node3D
var flag: Node3D
var art := Shapes.new(10)
var rng := RandomNumberGenerator.new()
var elapsed := 0.0

func load_area(to_field: bool) -> void:
	for node in get_children():
		node.free()
	field = to_field
	keeper = null
	rotor = null
	rng.seed = 127 if field else 43
	art.box(Vector3(0, -0.24, 0), Vector3(64, 0.44, 64), Color("93c95d"))
	_solid(Vector3(0, -0.25, 0), Vector3(28, 0.5, 20), false)
	for side: int in [-1, 1]:
		_solid(Vector3(side * 14.1, 1, 0), Vector3(0.2, 2, 20), false)
		_solid(Vector3(0, 1, side * 10.1), Vector3(28, 2, 0.2), false)
		_fence(Vector3(14 * side, 0, 0), 20, true)
		_fence(Vector3(7.92 * side, 0, gate_z()), 12.16, false)
	_fence(Vector3(0, 0, -gate_z() * 1.1), 28, false)
	_landscape()
	_road()
	_gate()
	if field:
		_field()
	else:
		_village()
	art.build(self)

func gate_z() -> float:
	return GATE_Z if field else -GATE_Z

func at_gate(point: Vector3) -> bool:
	return absf(point.x) < 1.65 and absf(point.z - gate_z()) < 0.51

func _solid(at: Vector3, size: Vector3, blocks_camera := true) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = 3 if blocks_camera else 1
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	collision.shape = shape
	body.add_child(collision)
	body.position = at
	add_child(body)

func _pivot(at: Vector3) -> Node3D:
	var node := Node3D.new()
	node.position = at
	add_child(node)
	return node

func _landscape() -> void:
	var horizon := Shapes.new(14)
	for i in 32:
		var angle := i * TAU / 32
		var outward := Vector3(sin(angle), 0, cos(angle))
		var height := rng.randf_range(5, 12)
		horizon.ball(outward * 36 - Vector3.UP * 1.3, Vector3(15, height * 1.6, 18), Color("77ada2"))
		horizon.ball(outward * 23 - Vector3.UP, Vector3(10, height * 0.72, 11), Color("6caa66"))
		if i % 3 == 0:
			for j in 5:
				var cloud := outward * 45 + Vector3((j - 2) * 2, 9 + 2 * cos(i) + sin(j), 0)
				horizon.ball(cloud, Vector3(6, 3 + 2 * sin(j), 5), Color("fffdf3"))
		if i % 2 == 0 and i != 16:
			_tree(outward * 17, 1.15, false)
	horizon.build(self, false)
	for i in 105:
		var x := rng.randf_range(2.45, 13.5) * (-1 if i % 2 else 1)
		var pos := Vector3(x, 0, rng.randf_range(-9, 9))
		for j in 3:
			art.ball(pos + Vector3(0.08 * j, 0.074, 0), Vector3(0.088, 0.32, 0.08), Color("639c43"), Vector3(0, 0, 35 - j * 35))
		if i % 4 == 0:
			art.ball(pos + Vector3(0.08, 0.216, 0), Vector3(0.132, 0.106, 0.132), GOLD if i % 8 else Color("fffddd"))

func _road() -> void:
	for row in 42:
		var z := row * 0.53 - 10.86
		var bend := 0.49 * sin((z - 2) * 0.54)
		art.box(Vector3(bend, -0.031, z), Vector3(4.48 + 0.21 * sin(row), 0.041, 0.59), Color("caa164"))
		if not field:
			for column in 5:
				var x := bend + (column - 2) * 0.77 + (row % 2 - 0.5) * 0.32
				var shade := rng.randf_range(0.0, 0.16)
				art.box(Vector3(x, -0.022, z), Vector3(0.748, 0.044, 0.512), Color("e5cca4").darkened(shade), Vector3(0, rng.randf_range(-1, 1), 0))
		else:
			for side: int in [-1, 1]:
				art.box(Vector3(bend + side * 0.67, -0.011, z), Vector3(0.09, 0.012, 0.58), Color("ae814e"))
		for side: int in [-1, 1]:
			art.ball(Vector3(bend + side * rng.randf_range(2, 2.45), 0, z), Vector3(0.22, 0.104, 0.145), Color("d9c9a4"))

func _tree(at: Vector3, scale_factor: float, solid := true) -> void:
	var s := scale_factor
	art.tube(at + Vector3.UP * s, Vector3(0.49, 2.4, 0.49) * s, WOOD, Vector3.ZERO, Shapes.Shape.FLARE)
	for side: int in [-1, 1]:
		art.tube(at + Vector3(side * 0.34, 1.82, 0) * s, Vector3(0.24, 1.2, 0.24) * s, WOOD, Vector3(0, 0, side * -35))
		art.ball(at + Vector3(side * 0.74, 2.46, 0.15) * s, Vector3(2.1, 1.73, 2.06) * s, Color("5caa52") if side == 1 else Color("79bd4c"))
	art.ball(at + Vector3(0, 3.21, -0.21) * s, Vector3(2.68, 2.12, 2.54) * s, Color("92cd52"))
	art.ball(at + Vector3(-0.24, 3.43, 0.47) * s, Vector3(1.88, 1.48, 1.63) * s, Color("a9d94c"))
	if solid:
		_solid(at + Vector3.UP * s, Vector3(0.41, 2.15, 0.41) * s)

func _fence(at: Vector3, length: float, along_z: bool) -> void:
	var axis := Vector3.BACK if along_z else Vector3.RIGHT
	var n := ceili(length / 1.55)
	for i in n + 1:
		var post := at + axis * length * (float(i) / n - 0.5)
		art.box(post + Vector3.UP * 0.51, Vector3(0.149, 1.02, 0.149), WOOD)
		art.box(post + Vector3.UP, Vector3(0.18, 0.08, 0.18), Color("d3964c"))
	var rail := Vector3(0.09, 0.127, 0.09) + axis * length
	for y: float in [0.36, 0.77]:
		art.box(at + Vector3.UP * y, rail, Color("ad6534"))
	_solid(at + Vector3.UP * 0.5, rail + Vector3(0.061, 0.87, 0.061))

func _lantern(at: Vector3) -> void:
	art.tube(at, Vector3(0.23, 0.72, 0.23), GOLD)
	art.ball(at, Vector3(0.49, 0.617, 0.49), Color("eb4524"))
	art.tube(at - Vector3.UP * 0.46, Vector3(0.062, 0.26, 0.062), RED)
	for y: float in [-0.22, 0.22]:
		art.tube(at + Vector3.UP * y, Vector3(0.358, 0.032, 0.358), GOLD)

func _roof(at: Vector3, width: float, depth: float) -> void:
	for side: int in [-1, 1]:
		var rot := Vector3(22 * side, 0, 0)
		var part := at + Vector3(0, -0.095 * depth, side * depth * 0.25)
		art.box(part, Vector3(width, 0.17, depth * 0.55), Color("b4492a"), rot)
		for i in int(width / 0.28) + 1:
			art.tube(part + Vector3(i * 0.28 - width / 2, 0.09, 0), Vector3(0.111, depth * 0.56, 0.111), Color("df6836"), rot + Vector3(90, 0, 0))
		art.box(at + Vector3(0, -depth * 0.2 - 0.077, side * depth * 0.49), Vector3(width + 0.17, 0.138, 0.135), DARK)
		art.box(at + Vector3(side * (width * 0.5 + 0.157), 0.104, 0), Vector3(0.72, 0.214, 0.215), RED, Vector3(0, 0, side * 24))
	art.box(at, Vector3(width, 0.24, 0.264), RED)

func _gate() -> void:
	var base := Vector3(0, 0, gate_z())
	for side: int in [-1, 1]:
		var post := base + Vector3(1.85 * side, 1.55, 0)
		art.box(post, Vector3(0.36, 3.1, 0.39), RED)
		_solid(post, Vector3(0.36, 3.1, 0.39))
		art.box(post - Vector3.UP * 1.32, Vector3(0.52, 0.47, 0.52), Color("a59377"))
		_lantern(post + Vector3(0, 0.74, 0.41))
	art.box(base + Vector3.UP * 2.95, Vector3(4.94, 0.42, 0.481), WOOD)
	art.box(base + Vector3.UP * 2.85, Vector3(1.64, 0.54, 0.53), GOLD)
	art.box(base + Vector3.UP * 2.85, Vector3(1.53, 0.44, 0.56), Color("225450"))
	for n in 3:
		art.box(base + Vector3((n - 1) * 0.39, 2.85, 0), Vector3(0.166, 0.166, 0.58), GOLD, Vector3(0, 0, 45))
	_roof(base + Vector3.UP * 3.62, 5.3, 1.89)

func _house(at: Vector3, tea := false) -> void:
	art.box(at + Vector3.UP * 1.28, Vector3(5, 2.56, 3.8), CREAM)
	_solid(at + Vector3.UP * 1.6, Vector3(5.08, 3.2, 3.85))
	art.box(at + Vector3(0, 0.14, 0.147), Vector3(5.56, 0.28, 4.14), Color("a78261"))
	art.box(at + Vector3(0, 1.12, 1.91), Vector3(1.18, 1.98, 0.1), DARK)
	for side: int in [-1, 1]:
		art.box(at + Vector3(1.58 * side, 1.44, 1.917), Vector3(1.21, 1.15, 0.09), WOOD)
		for i in 4:
			for j in 3:
				art.box(at + Vector3(1.58 * side + (i - 1.5) * 0.264, 1.44 + (j - 1) * 0.32, 1.982), Vector3(0.191, 0.255, 0.061), Color("ffce72"))
		for j in 4:
			art.box(at + Vector3(side * 2.5, 1.38, j * 1.26 - 1.89), Vector3(0.15, 2.8, 0.177), WOOD)
		_lantern(at + Vector3(2.33 * side, 1.99, 2.33))
	art.box(at + Vector3.UP * 2.64, Vector3(5.46, 0.61, 4.01), WOOD)
	_roof(at + Vector3.UP * 3.75, 6.21, 5.25)
	if tea:
		for i in 5:
			art.box(at + Vector3((i - 2) * 0.49, 1.953, 2.061), Vector3(0.47, 0.654, 0.049), Color("186664"))
			art.box(at + Vector3((i - 2) * 0.49, 1.953, 2.093), Vector3(0.18, 0.18, 0.028), GOLD, Vector3(0, 0, 45))
		art.box(at + Vector3(2.77, 0.82, 1.02), Vector3(0.71, 0.11, 0.12), DARK)
		_banner(at + Vector3(3.05, 0.78, 1.02), Color("16826d"))

func _banner(at: Vector3, color: Color) -> void:
	art.tube(at + Vector3.UP * 1.44, Vector3(0.075, 2.88, 0.075), WOOD)
	art.ball(at + Vector3.UP * 2.906, Vector3.ONE * 0.14, GOLD)
	flag = _pivot(at + Vector3.UP * 2.68)
	var cloth := Shapes.new(10)
	cloth.box(Vector3(0.394, 0, 0), Vector3(0.99, 0.069, 0.07), DARK)
	cloth.box(Vector3(0.411, -0.648, 0), Vector3(0.676, 1.269, 0.038), color)
	cloth.box(Vector3(0.411, -1.177, 0), Vector3(0.692, 0.066, 0.059), GOLD)
	cloth.box(Vector3(0.411, -0.557, 0), Vector3(0.364, 0.364, 0.046), CREAM, Vector3(0, 0, 45))
	cloth.box(Vector3(0.411, -0.557, 0), Vector3(0.196, 0.196, 0.065), color, Vector3(0, 0, 45))
	cloth.build(flag)
	_solid(at + Vector3.UP, Vector3(0.14, 2, 0.14))

func _village() -> void:
	_house(Vector3(-6.34, 0, -2.28), true)
	_house(Vector3(-9.18, 0, 5.68))
	_house(Vector3(9.44, 0, -5.65))
	_fence(Vector3(2.89, 0, 0.32), 6.67, true)
	art.ball(Vector3(7.4, -0.11, 1), Vector3(8.77, 2.03, 7.05), Color("8fc443"))
	_solid(Vector3(7.39, 0.5, 1.0), Vector3(8.5, 1, 6.83), false)
	for i in 26:
		var bush := Vector3(3.23, 0.23, rng.randf_range(-2.56, 3.32))
		art.ball(bush, Vector3(0.79, 0.86, 0.83), Color("539249") if i % 2 else Color("69b447"))
		art.ball(bush + Vector3(-0.23, 0.309, 0), Vector3.ONE * 0.12, GOLD if i % 2 else CREAM)
	_tree(Vector3(4.67, 0.54, -0.79), 1.12)
	_tree(Vector3(7.33, 0.89, 1.9), 1.27)
	_tree(Vector3(-4.82, 0, 6.2), 0.94)
	_tree(Vector3(-4.28, 0, -6.51), 0.87)
	_tree(Vector3(10.72, 0, 6.12), 1.43)
	_well()
	var base := Vector3(3.49, 0, -6.82)
	art.tube(base + Vector3.UP * 1.58, Vector3(1.63, 3.16, 1.63), CREAM, Vector3.ZERO, Shapes.Shape.FLARE)
	art.tube(base + Vector3.UP * 3.5, Vector3(1.89, 1.2, 1.89), RED, Vector3.ZERO, Shapes.Shape.TIP)
	_solid(base + Vector3.UP * 1.6, Vector3(1.44, 3.2, 1.44))
	rotor = _pivot(base + Vector3(0, 2.92, 0.861))
	var blades := Shapes.new(10)
	for i in 4:
		var axis := Vector3.UP.rotated(Vector3.BACK, i * PI / 2)
		blades.box(axis * 0.93, Vector3(0.081, 1.92, 0.085), WOOD, Vector3(0, 0, i * 90))
		blades.box(axis * 1.3, Vector3(0.403, 1.12, 0.062), Color("fff6cb"), Vector3(0, 0, i * 90))
	blades.ball(Vector3.ZERO, Vector3.ONE * 0.32, RED)
	blades.build(rotor)
	keeper = Figure.new()
	keeper.keeper = true
	keeper.position = KEEPER
	keeper.rotation.y = 0.43
	add_child(keeper)
	_solid(KEEPER + Vector3.UP * 0.69, Vector3(0.49, 1.38, 0.49), false)

func _well() -> void:
	_solid(WELL + Vector3.UP * 1.09, Vector3(1.67, 2.18, 1.67))
	for row in 3:
		for i in 12:
			var angle := (i + 0.5 * (row % 2)) * TAU / 12
			var at := WELL + Vector3(sin(angle) * 0.781, row * 0.24 + 0.12, cos(angle) * 0.781)
			art.box(at, Vector3(0.397, 0.226, 0.271), Color("b49573") if row < 2 else Color("f0d09c"), Vector3(0, rad_to_deg(angle), 0))
	art.tube(WELL + Vector3.UP * 0.507, Vector3(1.43, 0.049, 1.43), Color("2186a2"))
	for side: int in [-1, 1]:
		art.box(WELL + Vector3(side * 0.78, 1.24, 0), Vector3(0.128, 1.66, 0.145), WOOD)
	art.tube(WELL + Vector3.UP * 1.59, Vector3(0.13, 2.1, 0.13), DARK, Vector3(0, 0, 90))
	art.tube(WELL + Vector3.UP * 1.276, Vector3(0.04, 0.624, 0.04), WOOD)
	art.tube(WELL + Vector3.UP * 0.958, Vector3(0.337, 0.36, 0.337), WOOD)
	_roof(WELL + Vector3.UP * 2.348, 2.21, 1.53)

func _field() -> void:
	_banner(Vector3(2.35, 0, -1.9), BLUE)
	_tree(Vector3(-5.37, 0, -3.68), 1.34)
	_tree(Vector3(6.9, 0, 2.7), 1.37)
	for i in 260:
		var at := Vector3(rng.randf_range(3.13, 13.83) * (1 if i % 2 else -1), 0, rng.randf_range(-9, 9))
		var h := rng.randf_range(0.55, 1.43)
		art.tube(at + Vector3.UP * h / 2, Vector3(0.027, h, 0.027), Color("a59342"))
		art.ball(at + Vector3.UP * h, Vector3(0.108, 0.428, 0.098), CREAM, Vector3(0, 0, -13))
	var cart := CART
	_solid(cart, Vector3(1.9, 1.05, 1.47))
	for i in 6:
		art.box(cart + Vector3(0, 0.16 * (i - 3), 0.15 * (i - 3)), Vector3(1.85, 0.221, 0.086), WOOD if i % 2 else DARK, Vector3(42, 0, 0))
	for side: int in [-1, 1]:
		var hub := cart + Vector3(side * 0.83, 0.159, 0.34)
		art.box(hub + Vector3(0, -0.33, 0.63), Vector3(0.101, 0.116, 1.91), WOOD, Vector3(13, 0, 0))
		for i in 12:
			var angle := i * TAU / 12
			art.box(hub + Vector3(0, cos(angle), sin(angle)) * 0.56, Vector3(0.126, 0.092, 0.311), DARK, Vector3(30 * i, 0, 0))
			if i < 6:
				art.box(hub, Vector3(0.079, 1.079, 0.051), WOOD, Vector3(30 * i, 0, 0))
		art.ball(hub, Vector3.ONE * 0.218, GOLD)
	for i in 3:
		art.ball(Vector3(-0.32 - 0.48 * i, 0.183, -0.631 + i * 0.24), Vector3(0.557, 0.424, 0.56), Color("deb16e"))

func _process(delta: float) -> void:
	elapsed += delta
	if rotor:
		rotor.rotation.z = elapsed * 0.6
		keeper.animate(delta, 0)
	if flag:
		flag.rotation.y = sin(elapsed * 2.7) * 0.17
		flag.rotation.x = 0.09 * cos(elapsed * 3.2)
