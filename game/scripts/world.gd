extends Node3D

const Scenery = preload("res://scripts/scenery.gd")
const Figure = preload("res://scripts/figure.gd")
const Street = preload("res://scripts/street.gd")
const GROUND := preload("res://shaders/ground.gdshader")
const SKY := preload("res://shaders/sky.gdshader")
const CONTACT := preload("res://shaders/contact.gdshader")
const DRIFT := preload("res://shaders/drift.gdshader")
const WATER := preload("res://shaders/water.gdshader")
const KEEPER := Vector3(-1.44, 0, 1.69)
const KEEPER_YAW := 0.43
const WELL := Vector3(-2.98, 0, 1.0)
const CART := Vector3(0.87, 0.52, -0.93)
const GATE_Z := 9.0
const PEACHES := [Vector3(-4.82, 0, 6.2), Vector3(-4.28, 0, -6.51)]

var field := false
var keeper: Figure
var guest := Vector3.ZERO
var street: Street
var sky: ShaderMaterial
var art := Scenery.new()
var rng := RandomNumberGenerator.new()
var shades: Array = []
var drifts: Array = []

func load_area(to_field: bool) -> void:
	for node in get_children():
		node.free()
	field = to_field
	keeper = null
	street = null
	rng.seed = 127 if field else 43
	_solid(Vector3(0, -0.25, 0), Vector3(28, 0.5, 20), false)
	for side: int in [-1, 1]:
		_solid(Vector3(side * 14.1, 1, 0), Vector3(0.2, 2, 20), false)
		_solid(Vector3(0, 1, side * 10.1), Vector3(28, 2, 0.2), false)
		_fence(Vector3(14 * side, 0, 0), 20, true)
		_fence(Vector3(7.92 * side, 0, gate_z()), 12.16, false)
	_fence(Vector3(0, 0, -gate_z() * 1.1), 28, false)
	_backdrop()
	_road()
	_gate()
	if field:
		_field()
	else:
		_village()
	_meadow()
	art.build(self)
	_finish()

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

# --- land ---------------------------------------------------------------------

func bend(z: float) -> float:
	return 0.49 * sin((z - 2) * 0.54)

# The walkable floor stays level. Only the garden mound and the land outside the fences rise.
func height(x: float, z: float) -> float:
	var mound := 0.0
	if not field:
		var r := Vector2((x - 7.4) / 4.25, (z - 1.0) / 3.4).length_squared()
		mound = 0.95 * pow(maxf(0.0, 1.0 - r), 1.5)
	var beyond := maxf(absf(x) - 14.8, absf(z) - 12.0)
	var hills := smoothstep(0.0, 26.0, beyond) * smoothstep(3.0, 15.0, absf(x))
	return mound + hills * (4.6 + 2.6 * sin(x * 0.13 + 1.0) * cos(z * 0.11) + 1.3 * sin(z * 0.23 + x * 0.09))

func _backdrop() -> void:
	var lines := PackedFloat32Array()
	for i in range(-30, 31):
		lines.append(i * 0.53)
	for i in range(1, 17):
		var far := 15.9 + i * 1.1 + i * i * 0.18
		lines.append(far)
		lines.insert(0, -far)
	var land := SurfaceTool.new()
	land.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := lines.size()
	for z in lines:
		for x in lines:
			var slope := Vector3(height(x - 0.2, z) - height(x + 0.2, z), 0.4, height(x, z - 0.2) - height(x, z + 0.2)).normalized()
			land.set_normal(slope)
			land.set_tangent(Plane(1, 0, 0, 1))
			land.set_uv(Vector2(x, z))
			land.set_color(Color(0.72 + 0.28 * slope.y * slope.y, 0, 0))
			land.add_vertex(Vector3(x, height(x, z) - 0.024, z))
	for j in n - 1:
		for i in n - 1:
			for corner: int in [0, 1, n, 1, n + 1, n]:
				land.add_index(j * n + i + corner)
	var soil := Scenery.paint(GROUND)
	soil.set_shader_parameter("paved", not field)
	var ground := MeshInstance3D.new()
	ground.mesh = land.commit()
	ground.material_override = soil
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ground)

	sky = Scenery.paint(SKY)
	var dome := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 92
	sphere.height = 184
	dome.mesh = sphere
	dome.material_override = sky
	dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(dome)

	for i in 90:
		var angle := i * 2.39996
		var far := rng.randf_range(19.0, 44.0)
		var at := Vector3(sin(angle) * far, 0, cos(angle) * far * 0.9)
		if absf(at.x) < 7.0 or (absf(at.x) < 17.0 and absf(at.z) < 14.5):
			continue
		at.y = height(at.x, at.z)
		var warmth := rng.randf_range(0.8, 1.08)
		art.put("FarTree", at, angle * 57, Vector3.ONE * rng.randf_range(1.0, 1.9), Color(warmth, rng.randf_range(0.88, 1.0), warmth * 0.9))

func _road() -> void:
	for row in 42:
		var z := row * 0.53 - 10.86
		if not field:
			for column in 5:
				var x := bend(z) + (column - 2) * 0.77 + (row % 2 - 0.5) * 0.32
				var shade := rng.randf_range(0.82, 1.02)
				art.put("Slab%d" % rng.randi_range(0, 3), Vector3(x, -0.002 - rng.randf() * 0.006, z), rng.randf_range(-1.5, 1.5) + 180 * (row % 2), Vector3.ONE, Color(shade, shade * rng.randf_range(0.96, 1.0), shade * rng.randf_range(0.88, 1.0)))
		for side: int in [-1, 1]:
			if rng.randf() < 0.7:
				var s := rng.randf_range(0.5, 1.25)
				art.put("Pebble", Vector3(bend(z) + side * rng.randf_range(2.1, 2.5), 0.01, z), rng.randf() * 360, Vector3(s, s * 0.8, s))

# Grass keeps off the road and out of the buildings.
func _meadow() -> void:
	for i in 2600:
		var at := Vector3(rng.randf_range(-17, 17), 0, rng.randf_range(-12, 12))
		if absf(at.x - bend(at.z)) < 2.2 or _covered(at):
			continue
		at.y = height(at.x, at.z) - 0.02
		var s := rng.randf_range(0.7, 1.35)
		var dry := rng.randf_range(0.8, 1.05)
		art.put("Grass" if i % 17 else "Flower", at, rng.randf() * 360, Vector3(s, s * rng.randf_range(0.8, 1.25), s), Color(dry, 0.92, 0.85) if i % 17 else Color.WHITE)

func _covered(at: Vector3) -> bool:
	for item: Array in shades:
		var box: Transform3D = item[0]
		var local := box.affine_inverse() * Vector3(at.x, box.origin.y, at.z)
		if absf(local.x) < 0.45 and absf(local.z) < 0.45:
			return true
	return false

# Soft contact shade around a footprint.
func _shade(at: Vector3, size: Vector2, strength := 0.5, yaw := 0.0) -> void:
	var soft := 1.0 - strength
	var basis := Basis(Vector3.UP, deg_to_rad(yaw)) * Basis.from_scale(Vector3(size.x + 1.1, 1, size.y + 1.1))
	shades.append([Transform3D(basis, Vector3(at.x, 0.006, at.z)), Color(soft, soft * 0.98, soft * 1.08)])

func _finish() -> void:
	var quad := PlaneMesh.new()
	quad.size = Vector2.ONE
	var paint := ShaderMaterial.new()
	paint.shader = CONTACT
	var under := Scenery.batch(quad, shades, paint)
	under.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(under)
	shades.clear()
	if not drifts.is_empty():
		var card := QuadMesh.new()
		card.size = Vector2.ONE
		var air := Scenery.batch(card, drifts, Scenery.paint(DRIFT))
		air.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		air.extra_cull_margin = 4.0
		add_child(air)
		drifts.clear()

# --- pieces -------------------------------------------------------------------

func _tree(piece: String, at: Vector3, size: float) -> void:
	at.y = height(at.x, at.z)
	art.put(piece, at, rng.randf() * 360, Vector3.ONE * size)
	_solid(at + Vector3.UP * size, Vector3(0.41, 2.15, 0.41) * size)
	if at.y < 0.01:
		_shade(at, Vector2.ONE * 0.5 * size, 0.4)

func _fence(at: Vector3, length: float, along_z: bool) -> void:
	var axis := Vector3.BACK if along_z else Vector3.RIGHT
	var n := roundi(length / 1.55)
	for i in n:
		art.put("Fence", at + axis * length * ((i + 0.5) / n - 0.5), -90 if along_z else 0, Vector3(length / n / 1.55, 1, 1))
	art.put("Post", at + axis * length * 0.5)
	_solid(at + Vector3.UP * 0.5, Vector3(0.151, 0.997, 0.151) + axis * length)

func _gate() -> void:
	var base := Vector3(0, 0, gate_z())
	art.put("Gate", base)
	for side: int in [-1, 1]:
		var post := base + Vector3(1.85 * side, 1.55, 0)
		_solid(post, Vector3(0.36, 3.1, 0.39))
		_shade(post, Vector2(0.6, 0.85))
		for face: int in [-1, 1]:
			art.put("Lantern", base + Vector3(2.28 * side, 2.99, 0.24 * face), 0, Vector3.ONE * 0.95)

func _house(at: Vector3, tea := false) -> void:
	art.put("TeaHouse" if tea else "House", at)
	_solid(at + Vector3.UP * 1.6, Vector3(5.08, 3.2, 3.85))
	_shade(at + Vector3(0, 0, 0.1), Vector2(5.5, 4.1), 0.55)
	for x: float in [-2.33, 2.33]:
		art.put("Lantern", at + Vector3(x, 2.72, 2.4), 0, Vector3.ONE * 1.1)
	for x: float in [-1.15, 1.15]:
		_prop("Pot", at + Vector3(x, 0, 2.42), 0.9, 0.42)
	if tea:
		art.put("Noren", at + Vector3(0, 2.05, 2.06))

func _prop(piece: String, at: Vector3, size := 1.0, width := 0.45) -> void:
	art.put(piece, at, rng.randf() * 360, Vector3.ONE * size)
	_solid(at + Vector3.UP * 0.35, Vector3(width, 0.7, width), false)
	_shade(at, Vector2.ONE * width * 0.8, 0.42)

func _banner(piece: String, at: Vector3, yaw := 0.0) -> void:
	art.put(piece, at, yaw)
	_solid(at + Vector3.UP, Vector3(0.14, 2, 0.14))
	_shade(at, Vector2.ONE * 0.1, 0.4)

func _village() -> void:
	_house(Vector3(-6.34, 0, -2.28), true)
	_house(Vector3(-9.18, 0, 5.68))
	_house(Vector3(9.44, 0, -5.65))
	_banner("BannerTeal", Vector3(-3.3, 0, -1.9))
	_banner("BannerBlue", Vector3(2.72, 0, 7.3))
	_fence(Vector3(2.89, 0, 0.32), 6.67, true)
	_solid(Vector3(7.39, 0.5, 1.0), Vector3(8.5, 1, 6.83), false)
	for i in 14:
		var z := -2.4 + i * 0.44
		art.put("Shrub", Vector3(3.42 + rng.randf() * 0.12, height(3.42, z) - 0.03, z), rng.randf() * 360, Vector3.ONE * rng.randf_range(0.8, 1.05))
	_tree("Camphor", Vector3(4.67, 0, -0.79), 1.12)
	_tree("Willow", Vector3(7.33, 0, 1.9), 1.27)
	_tree("Peach", PEACHES[0], 1.1)
	_tree("Peach", PEACHES[1], 1.05)
	_tree("Camphor", Vector3(10.72, 0, 6.12), 1.43)
	for i in 5:
		var rock := Vector3(5.6 + i * 1.13, 0, 2.6 + sin(i * 2.4) * 1.2)
		art.put("Boulder", rock + Vector3.UP * (height(rock.x, rock.z) + 0.03), i * 77, Vector3.ONE * (0.7 + 0.25 * (i % 3)))
	_well()
	street = Street.new()
	add_child(street)
	street.furnish(art)
	for stall: Vector3 in Street.STALLS:
		_solid(stall + Vector3.UP * 0.89, Vector3(2.22, 1.78, 1.04))
		_solid(stall + Vector3(0, 0.8, Street.STAND.z), Vector3(0.95, 1.6, 0.56), false)
		_shade(stall + Vector3(0, 0, -0.2), Vector2(2.1, 1.5))
	for side in [-1, 1]:
		for z in [-1.35, -7.96]:
			_solid(Vector3(2.59 * side, 1.5, z), Vector3(0.11, 3, 0.11), false)
	_solid(Vector3(3.83, 2.4, -7.18), Vector3(2.48, 4.8, 2.48))
	_shade(Vector3(3.83, 0, -7.18), Vector2(2.5, 2.5), 0.55)
	for item: Array in [["Crate", -5.15, 3.45, 0.55], ["Barrel", -5.15, 4.15, 0.45], ["Sacks", 5.55, 5.0, 0.7], ["Crate", 5.5, 4.2, 0.55],
			["Jar", 4.95, -4.1, 0.45], ["Jar", 5.02, -3.5, 0.45], ["Barrel", -9.35, 0.25, 0.45], ["Jar", -8.8, 0.3, 0.45], ["Hay", -12.6, 3.1, 0.9],
			["StoneLamp", -2.75, -4.4, 0.4], ["StoneLamp", 2.7, 8.4, 0.4]]:
		_prop(item[0], Vector3(item[1], 0, item[2]), 1.0, item[3])
	# Steam from the bun baskets and petals from both peach trees.
	for i in 6:
		drifts.append([Transform3D(Basis(), Street.STALLS[0] + Vector3(-0.66, 1.05, 0.12)), Color.WHITE, Color(i / 6.0, 0.36, 0, 0.17)])
	for tree: Vector3 in PEACHES:
		for i in 34:
			var from := tree + Vector3(rng.randf_range(-1.2, 1.0), rng.randf_range(2.6, 3.0), rng.randf_range(-1.1, 1.1))
			drifts.append([Transform3D(Basis(), from), Color.WHITE, Color(rng.randf(), rng.randf_range(0.11, 0.17), 1, 0.055)])
	keeper = Figure.new()
	keeper.position = KEEPER
	keeper.rotation.y = KEEPER_YAW
	add_child(keeper)
	_solid(KEEPER + Vector3.UP * 0.69, Vector3(0.49, 1.38, 0.49), false)

func _well() -> void:
	_solid(WELL + Vector3.UP * 1.09, Vector3(1.67, 2.18, 1.67))
	_shade(WELL, Vector2(1.5, 1.5))
	art.put("Well", WELL)
	art.put("Bucket", WELL + Vector3.UP * 1.5)
	var pool := MeshInstance3D.new()
	var disc := CylinderMesh.new()
	disc.top_radius = 0.62
	disc.bottom_radius = 0.62
	disc.height = 0.02
	pool.mesh = disc
	pool.material_override = Scenery.paint(WATER)
	pool.position = WELL + Vector3.UP * 0.52
	add_child(pool)

func _field() -> void:
	_banner("BannerBlue", Vector3(2.35, 0, -1.9))
	_banner("BannerBlue", Vector3(-2.9, 0, 5.6))
	_tree("Willow", Vector3(-5.37, 0, -3.68), 1.34)
	_tree("Camphor", Vector3(6.9, 0, 2.7), 1.37)
	_tree("Willow", Vector3(9.6, 0, -6.2), 1.2)
	for i in 430:
		var at := Vector3(rng.randf_range(3.0, 16.5) * (1 if i % 2 else -1), 0, rng.randf_range(-11.5, 11.5))
		if _covered(at):
			continue
		var s := rng.randf_range(0.72, 1.15) * smoothstep(1.6, 5.0, absf(at.x))
		var ripe := rng.randf_range(0.85, 1.05)
		art.put("Reed", at, rng.randf() * 360, Vector3.ONE * s, Color(ripe, ripe * 0.98, ripe * 0.92))
	for i in 7:
		var rock := Vector3((3.2 + i * 0.9) * (1 if i % 2 else -1), 0.04, -7.0 + i * 2.1)
		art.put("Boulder", rock, i * 77, Vector3.ONE * (0.7 + 0.3 * (i % 3)))
	_solid(CART, Vector3(1.9, 1.05, 1.47))
	_shade(CART, Vector2(1.7, 1.9), 0.5)
	art.put("Cart", CART)

func _process(delta: float) -> void:
	if keeper:
		var toward := guest - KEEPER
		var yaw := atan2(toward.x, toward.z) if keeper.talking else KEEPER_YAW
		keeper.rotation.y = lerp_angle(keeper.rotation.y, yaw, 1.0 - exp(-7.0 * delta))
		keeper.animate(delta, 0)
