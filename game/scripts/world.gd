extends Node3D

const Scenery = preload("res://scripts/scenery.gd")
const Figure = preload("res://scripts/figure.gd")
const Street = preload("res://scripts/street.gd")
const Pack = preload("res://scripts/pack.gd")
const GROUND := preload("res://shaders/ground.gdshader")
const SKY := preload("res://shaders/sky.gdshader")
const CONTACT := preload("res://shaders/contact.gdshader")
const DRIFT := preload("res://shaders/drift.gdshader")
const WATER := preload("res://shaders/water.gdshader")
const RIVER_WATER := preload("res://shaders/river.gdshader")
const FLAME := preload("res://shaders/flame.gdshader")
const KEEPER := Vector3(-1.44, 0, 1.69)
const KEEPER_YAW := 0.43
const WELL := Vector3(-2.98, 0, 1.0)
const CART := Vector3(0.87, 0.52, -0.93)
const GATE_Z := 9.0
enum {VILLAGE, FIELD, CAMP, PASS, RIVER}
const NAMES := ["เมืองชิงหลิว", "ทุ่งต้นอ้อ", "ค่ายโพกผ้าเหลือง", "ด่านเฮาโลก๋วน", "ผาแดง"]
# Where each gate leads. The key is the side of the area it stands on. The keeper sends the hero to the pass and to the river.
const ROADS := [{-1: FIELD}, {1: VILLAGE, -1: CAMP}, {1: FIELD}, {1: VILLAGE}, {1: VILLAGE}]
const BOSS := Vector3(0, 0.02, -3.4)
# Lu Bu waits before the gate of the pass, Zhang Liao before the castle of the flagship.
const RIDER := Vector3(0, 0.02, -6.2)
const FIRES := [Vector3(-5.4, 0, -4.6), Vector3(5.4, 0, -4.6), Vector3(-6.6, 0, 3.6), Vector3(6.6, 0, 3.6)]
const TORCHES := [Vector3(-2.9, 0, -8.6), Vector3(2.9, 0, -8.6), Vector3(-9.6, 0, -5.4), Vector3(9.6, 0, -5.4), Vector3(-10.4, 0, 2.6), Vector3(10.4, 0, 2.6)]
const BRAZIERS := [Vector3(-5.2, 0, -9.0), Vector3(5.2, 0, -9.0), Vector3(-13.0, 0, 0.0), Vector3(13.0, 0, 0.0), Vector3(-6.4, 0, 9.2), Vector3(6.4, 0, 9.2)]
# How far the river lies below the deck, as in art/ships.py.
const TIDE := -1.7
const PEACHES := [Vector3(-4.82, 0, 6.2), Vector3(-4.28, 0, -6.51)]

# Sights outside the fences: piece, x, z, yaw, size.
const LANDMARKS := [
	[["Cottage", 8.5, -30, -28, 1.2], ["Cottage", 13.5, -35, 14, 1.1], ["Cottage", -7.5, -38, 24, 1.2],
		["Cottage", 29, 3, -78, 1.2], ["Cottage", 33, -5, -60, 1.15], ["Cottage", -29, 9, 82, 1.2], ["Cottage", 11, 30, 200, 1.2], ["Cottage", 4, 35, 172, 1.1],
		["Crag", -30, -52, 20, 1.3], ["Crag", -21, -60, 130, 1.0], ["Crag", 34, -56, 70, 1.4], ["Crag", 56, -14, 10, 1.4], ["Crag", 52, 24, 200, 1.1],
		["Crag", -54, -16, 90, 1.4], ["Crag", -57, 14, 160, 1.1], ["Crag", -22, 56, 30, 1.4], ["Crag", 14, 62, 250, 1.2]],
	[["CampGate", -3.7, -31, 0, 1.2], ["Palisade", -8.6, -31, 0, 1.3], ["Palisade", -10.6, -31, 180, 1.3], ["Palisade", 1.2, -31, 180, 1.3], ["Palisade", 3.2, -31, 0, 1.3],
		["Tent", -9.5, -36, 30, 1.2], ["Tent", 2.5, -36, -30, 1.2], ["BannerYellow", -7.4, -29.5, 0, 1.6], ["BannerYellow", 0, -29.5, 0, 1.6],
		["Rampart", 9.4, 31, 180, 1.4], ["Rampart", 14.1, 31, 180, 1.4], ["Rampart", -1.4, 31, 180, 1.4], ["Rampart", -6.1, 31, 180, 1.4],
		["Cottage", -2, 38, 160, 1.3], ["Cottage", 14, 39, 200, 1.3], ["Cottage", 30, 7, -80, 1.2], ["Cottage", -31, -4, 80, 1.2],
		["Crag", 30, -54, 20, 1.4], ["Crag", -36, -50, 130, 1.2], ["Crag", 56, 4, 70, 1.4], ["Crag", -56, -20, 90, 1.3], ["Crag", -52, 22, 10, 1.1], ["Crag", 34, 54, 40, 1.3]],
	[["Tent", 24, -8, -60, 1.2], ["Tent", 27, 1, -90, 1.2], ["Tent", -24, 5, 100, 1.2], ["Tent", -27, -5, 80, 1.2], ["Tent", -9, -20, 30, 1.2], ["Tent", 8, -21, -20, 1.2],
		["BannerYellow", 22, -4, -90, 1.7], ["BannerYellow", -22, 1, 90, 1.7], ["BannerYellow", -4.5, -19, 0, 1.7], ["BannerYellow", 4, -19, 0, 1.7],
		["Cottage", 9, 36, 200, 1.2],
		["Crag", -12, -46, 20, 1.5], ["Crag", 2, -54, 70, 1.8], ["Crag", 17, -47, 130, 1.4], ["Crag", 50, -22, 10, 1.4], ["Crag", 54, 16, 70, 1.6],
		["Crag", -50, -18, 90, 1.5], ["Crag", -55, 12, 200, 1.7], ["Crag", -26, 54, 30, 1.4], ["Crag", 38, 50, 10, 1.3]],
	[["Crag", -13, -31, 20, 1.5], ["Crag", 15, -33, 130, 1.6], ["Crag", 0, -52, 70, 2.2], ["Crag", -30, -40, 200, 1.9], ["Crag", 34, -42, 10, 1.9],
		["Crag", -27, -12, 90, 1.5], ["Crag", -29, 8, 160, 1.7], ["Crag", 27, -8, 70, 1.6], ["Crag", 30, 12, 250, 1.6], ["Crag", 56, -14, 10, 1.6], ["Crag", -55, -10, 40, 1.7],
		["Crag", -21, 30, 30, 1.4], ["Crag", 23, 33, 250, 1.5], ["Crag", -40, 44, 10, 1.6], ["Crag", 46, 40, 70, 1.5]],
]

var area := VILLAGE
# The road north of the field stays barred until the bandits are gone.
var barred := false
var bar: Node3D
var keeper: Figure
var guest := Vector3.ZERO
var street: Street
var sky: ShaderMaterial
var art := Scenery.new()
var rng := RandomNumberGenerator.new()
var copse := FastNoiseLite.new()
# The drawn land: grid lines along both axes and the height at every crossing.
var lines := PackedFloat32Array()
var heights := PackedFloat32Array()
var shades: Array = []
var drifts: Array = []
var flames: Array = []

func load_area(place: int) -> void:
	for node in get_children():
		node.free()
	area = place
	if area == PASS and not art.meshes.has("PassGate"):
		art.learn(Pack.scene("res://assets/hulao/pass.glb"))
	if area == RIVER and not art.meshes.has("Deck"):
		art.learn(Pack.scene("res://assets/chibi/ships.glb"))
	bar = null
	keeper = null
	street = null
	rng.seed = [43, 127, 311, 509, 907][area]
	copse.seed = rng.seed
	copse.frequency = 0.045
	_solid(Vector3(0, -0.25, 0), Vector3(28, 0.5, 20), false)
	for side: int in [-1, 1]:
		_solid(Vector3(side * 14.1, 1, 0), Vector3(0.2, 2, 20), false)
		_solid(Vector3(0, 1, side * 10.1), Vector3(28, 2, 0.2), false)
	if area == RIVER:
		_heaven()
		_river()
		_deck()
		_finish()
		return
	for side: int in [-1, 1]:
		_fence(Vector3(14 * side, 0, 0), 20, true)
		if ROADS[area].has(side):
			for half: int in [-1, 1]:
				_fence(Vector3(7.92 * half, 0, side * GATE_Z), 12.16, false)
		else:
			_fence(Vector3(0, 0, side * GATE_Z * 1.1), 28, false)
	_backdrop()
	_wilds()
	art.build(self, Scenery.WILD_PLOT)
	_road()
	for side: int in ROADS[area]:
		_gate(side * GATE_Z, ROADS[area][side] == CAMP or area == CAMP)
	match area:
		VILLAGE:
			_village()
		FIELD:
			_field()
		CAMP:
			_camp()
		PASS:
			_pass()
	_meadow()
	art.build(self)
	_finish()

# The side of the gate being walked through, or 0.
func at_gate(point: Vector3) -> int:
	var side := int(signf(point.z))
	return side if ROADS[area].has(side) and absf(point.x) < 1.65 and absf(point.z - side * GATE_Z) < 0.51 else 0

# The closest market stall, or INF outside the village.
func stall_near(point: Vector3) -> Vector3:
	var best := Vector3.INF
	if street:
		for stall: Vector3 in Street.STALLS:
			if best == Vector3.INF or point.distance_to(stall) < point.distance_to(best):
				best = stall
	return best

func unbar() -> void:
	if bar:
		bar.queue_free()
		bar = null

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
	return 0.49 * sin((z - 2) * 0.54) + stray(z)

# Far outside the gates the road and its valley turn away behind a hill. The ground shader repeats this.
func stray(z: float) -> float:
	return 15.0 * signf(z) * smoothstep(17.0, 58.0, absf(z))

# The walkable floor stays level. Only the garden mound and the land outside the fences rise.
func height(x: float, z: float) -> float:
	var mound := 0.0
	if area == VILLAGE:
		var r := Vector2((x - 7.4) / 4.25, (z - 1.0) / 3.4).length_squared()
		mound = 0.95 * pow(maxf(0.0, 1.0 - r), 1.5)
	var beyond := maxf(absf(x) - 14.8, absf(z) - 12.0)
	var hills := smoothstep(0.0, 26.0, beyond) * smoothstep(3.0, 15.0, absf(x - stray(z)))
	if area == PASS:
		hills *= 1.6
	return mound + hills * (4.6 + 2.6 * sin(x * 0.13 + 1.0) * cos(z * 0.11) + 1.3 * sin(z * 0.23 + x * 0.09) + 4.0 * smoothstep(20.0, 52.0, beyond))

# Height of the land as drawn. Far out its triangles are metres wide and cut the corners off height().
func surface(x: float, z: float) -> float:
	var n := lines.size()
	var i := clampi(lines.bsearch(x) - 1, 0, n - 2)
	var j := clampi(lines.bsearch(z) - 1, 0, n - 2)
	var u := (x - lines[i]) / (lines[i + 1] - lines[i])
	var v := (z - lines[j]) / (lines[j + 1] - lines[j])
	var at := j * n + i
	if u + v <= 1.0:
		return heights[at] + u * (heights[at + 1] - heights[at]) + v * (heights[at + n] - heights[at])
	return heights[at + n + 1] + (1.0 - u) * (heights[at + n] - heights[at + n + 1]) + (1.0 - v) * (heights[at + 1] - heights[at + n + 1])

# How wooded the land outside is, from 0 to 1. The camera swings a few metres past the fences, so trees start further out.
func woods(x: float, z: float) -> float:
	var open := smoothstep(4.0, 8.0, absf(x - bend(z))) if ROADS[area].has(int(signf(z))) else 1.0
	return open * smoothstep(0.0, 5.0, maxf(absf(x) - 21.5, absf(z) - 17.5)) * (0.36 + 0.64 * smoothstep(-0.28, 0.04, copse.get_noise_2d(x, z)))

func _backdrop() -> void:
	lines.clear()
	heights.clear()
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
			land.set_color(Color(0.72 + 0.28 * slope.y * slope.y, woods(x, z), 0))
			heights.append(height(x, z) - 0.024)
			land.add_vertex(Vector3(x, heights[-1], z))
	for j in n - 1:
		for i in n - 1:
			for corner: int in [0, 1, n, 1, n + 1, n]:
				land.add_index(j * n + i + corner)
	var soil := Scenery.paint(GROUND)
	soil.set_shader_parameter("paved", area == VILLAGE)
	soil.set_shader_parameter("trampled", 1.0 if area in [CAMP, PASS] else 0.0)
	soil.set_shader_parameter("barren", 1.0 if area == PASS else 0.0)
	soil.set_shader_parameter("roads", Vector2(1 if ROADS[area].has(-1) else 0, 1 if ROADS[area].has(1) else 0))
	var ground := MeshInstance3D.new()
	ground.mesh = land.commit()
	ground.material_override = soil
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ground)
	_heaven()

func _heaven() -> void:
	sky = Scenery.paint(SKY)
	var dome := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 92
	sphere.height = 184
	dome.mesh = sphere
	dome.material_override = sky
	dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(dome)

# Everything past the fences is only looked at: no colliders, no shadows, and its own dice.
func _wilds() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = rng.seed
	var place := func(piece: String, x: float, z: float, size: float, yaw := 0.0, tint := Color.WHITE) -> void:
		var foot := surface(x, z)
		# Broad pieces rest on the lowest ground they cover, so none of them hangs over a slope.
		if piece in ["Grove", "Crag", "Rampart"]:
			for side: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
				var reach: float = size * (4.4 if piece == "Grove" else 2.6)
				foot = minf(foot, surface(x + side.x * reach, z + side.y * reach))
		art.put(piece, Vector3(x, foot - 0.03 * size, z), yaw, Vector3.ONE * size, tint)
	var taken: Array[Vector2] = []
	for item: Array in LANDMARKS[area]:
		place.call(item[0], item[1], item[2], item[4], item[3])
		taken.append(Vector2(item[1], item[2]))
	var free := func(x: float, z: float, room: float) -> bool:
		for spot in taken:
			if spot.distance_to(Vector2(x, z)) < room:
				return false
		return true
	var kinds: Array = [["FarTree", "FarTree", "Bamboo"], ["FarTree", "FarTree", "Pine"], ["Pine", "Pine", "FarTree"], ["Pine", "Pine", "Pine"]][area]
	# Woods: single trees with undergrowth nearby, whole stands of them on the far slopes.
	for i in 420:
		var x := dice.randf_range(-38, 38)
		var z := dice.randf_range(-35, 35)
		if dice.randf() > woods(x, z) or not free.call(x, z, 3.4):
			continue
		var warmth := dice.randf_range(0.84, 1.06)
		var tint := Color(warmth, dice.randf_range(0.9, 1.0), warmth * 0.92)
		# Each kind keeps to its own part of the wood.
		var kind: String = kinds[int(clampf(copse.get_noise_2d(z * 1.7 + 90, x * 1.7) * 2.6 + 1.5 + dice.randf_range(-0.5, 0.5), 0, 2.99))]
		place.call(kind, x, z, dice.randf_range(0.85, 1.75) if kind != "Bamboo" else dice.randf_range(0.9, 1.3), dice.randf() * 360, tint)
		taken.append(Vector2(x, z))
		for j in dice.randi_range(0, 2):
			var turn := dice.randf() * TAU
			place.call("Bush", x + sin(turn) * 1.5, z + cos(turn) * 1.5, dice.randf_range(0.7, 1.5), dice.randf() * 360, tint)
	for i in 420:
		var x := dice.randf_range(-74, 74)
		var z := dice.randf_range(-74, 74)
		if maxf(absf(x), absf(z) + 3) < 38 or Vector2(x, z).length() > 82 or dice.randf() > woods(x, z) + 0.15 or absf(x - bend(z)) < 9 or not free.call(x, z, 6.5):
			continue
		var warmth := dice.randf_range(0.84, 1.04)
		place.call("Grove", x, z, dice.randf_range(0.9, 1.6), dice.randf() * 360, Color(warmth, dice.randf_range(0.9, 1.0), warmth * 0.95))
		taken.append(Vector2(x, z))
	# A loose edge of low growth between the fence and the trees. Grass thins out with distance.
	for i in 7600:
		var x := dice.randf_range(-40, 40)
		var z := dice.randf_range(-36, 36)
		var beyond := maxf(absf(x) - 17.0, absf(z) - 12.0)
		var chance := dice.randf()
		if beyond < 0 or chance > pow(maxf(0.0, 1.0 - beyond / 28.0), 2.0) or absf(x - bend(z)) < 2.6:
			continue
		var dry := dice.randf_range(0.8, 1.05)
		if i % 40 == 0:
			place.call("Bush", x, z, dice.randf_range(0.45, 0.8), dice.randf() * 360)
		elif i % 97 == 0:
			place.call("Boulder", x, z, dice.randf_range(0.6, 1.6), dice.randf() * 360)
		elif i % 13 == 0:
			place.call("Flower", x, z, dice.randf_range(0.9, 1.5), dice.randf() * 360)
		else:
			place.call("Grass", x, z, dice.randf_range(1.0, 1.9), dice.randf() * 360, Color(dry, 0.92, 0.85))

func _road() -> void:
	for row in 42:
		var z := row * 0.53 - 10.86
		if area == VILLAGE:
			for column in 5:
				var x := bend(z) + (column - 2) * 0.77 + (row % 2 - 0.5) * 0.32
				var shade := rng.randf_range(0.82, 1.02)
				art.put("Slab%d" % rng.randi_range(0, 3), Vector3(x, -0.002 - rng.randf() * 0.006, z), rng.randf_range(-1.5, 1.5) + 180 * (row % 2), Vector3.ONE, Color(shade, shade * rng.randf_range(0.96, 1.0), shade * rng.randf_range(0.88, 1.0)))
		for side: int in [-1, 1]:
			if rng.randf() < 0.7 and area not in [CAMP, PASS]:
				var s := rng.randf_range(0.5, 1.25)
				art.put("Pebble", Vector3(bend(z) + side * rng.randf_range(2.1, 2.5), 0.01, z), rng.randf() * 360, Vector3(s, s * 0.8, s))

# Grass keeps off the road and out of the buildings.
func _meadow() -> void:
	for i in 2600:
		var at := Vector3(rng.randf_range(-17, 17), 0, rng.randf_range(-12, 12))
		if absf(at.x - bend(at.z)) < 2.2 or _covered(at):
			continue
		if area in [CAMP, PASS] and Vector2(at.x * 0.72, at.z).length() < 6.4:
			continue
		at.y = height(at.x, at.z) - 0.02
		var s := rng.randf_range(0.7, 1.35)
		var dry := rng.randf_range(0.8, 1.05)
		var straw := Color(1.2, 0.86, 0.6) if area == PASS else Color(dry, 0.92, 0.85)
		art.put("Grass" if i % 17 else "Flower", at, rng.randf() * 360, Vector3(s, s * rng.randf_range(0.8, 1.25), s), straw if i % 17 else Color.WHITE)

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
	if not flames.is_empty():
		var tongue := QuadMesh.new()
		tongue.size = Vector2.ONE
		tongue.center_offset = Vector3(0, 0.5, 0)
		var fire := Scenery.batch(tongue, flames, Scenery.paint(FLAME))
		fire.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fire.extra_cull_margin = 1.0
		add_child(fire)
		flames.clear()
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
	if area == PASS and along_z:
		for i in 5:
			var size := rng.randf_range(0.92, 1.12)
			art.put("Cliff", Vector3(at.x * 1.16, 0, (i - 2) * 6.6), -90 * signf(at.x), Vector3(1, size * rng.randf_range(0.95, 1.25), size))
		_solid(at + Vector3.UP * 3, Vector3(0.3, 6, 24))
		return
	if area == PASS and at.z < 0:
		art.put("PassGate", at + Vector3(0, 0, -1.5))
		for side: int in [-1, 1]:
			for i in 3:
				art.put("PassWall", at + Vector3(side * (7.8 + 4 * i), 0, -1.5), 180 if side > 0 else 0)
				art.put("Pennant", at + Vector3(side * (7.8 + 4 * i), 4.8, -0.6), 0, Vector3.ONE * 1.35)
		_solid(at + Vector3(0, 3, -0.2), Vector3(length, 6, 0.4))
		_shade(at + Vector3(0, 0, -0.9), Vector2(length, 2.2), 0.5)
		return
	# The camera looks north, so the side behind it keeps a low fence it can see over.
	if area == CAMP and (along_z or at.z < 0):
		for i in n:
			art.put("Palisade", at + axis * length * ((i + 0.5) / n - 0.5), (-90 if along_z else 0) + 180 * (i % 2), Vector3(length / n / 1.55, rng.randf_range(0.94, 1.06), 1))
		_solid(at + Vector3.UP * 1.1, Vector3(0.3, 2.2, 0.3) + axis * length)
		return
	for i in n:
		art.put("Fence", at + axis * length * ((i + 0.5) / n - 0.5), -90 if along_z else 0, Vector3(length / n / 1.55, 1, 1))
	art.put("Post", at + axis * length * 0.5)
	_solid(at + Vector3.UP * 0.5, Vector3(0.151, 0.997, 0.151) + axis * length, false)

func _gate(z: float, rough: bool) -> void:
	var base := Vector3(0, 0, z)
	if rough:
		art.put("CampGate", base)
		for side: int in [-1, 1]:
			_solid(base + Vector3(1.9 * side, 1.7, 0), Vector3(0.4, 3.4, 0.4))
			_shade(base + Vector3(1.9 * side, 0, 0), Vector2(0.5, 0.5))
		if barred and area == FIELD:
			bar = StaticBody3D.new()
			bar.position = base + Vector3(0, 0, 0.6)
			add_child(bar)
			var spikes := MeshInstance3D.new()
			spikes.mesh = art.meshes["Barricade"]
			spikes.material_override = art.skin
			bar.add_child(spikes)
			var block := CollisionShape3D.new()
			block.shape = BoxShape3D.new()
			block.shape.size = Vector3(3.5, 2.4, 0.6)
			block.position.y = 1.2
			bar.add_child(block)
		return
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
	# Keeps the camera on this side of the city wall.
	for side: int in [-1, 1]:
		_solid(Vector3(9.05 * side, 1.4, -10.84), Vector3(13.6, 2.8, 1.2))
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
	# The stolen supplies, piled up beside the road north.
	for item: Array in [["Crate", 2.9, -8.1, 0.55], ["Crate", 3.5, -8.35, 0.55], ["Sacks", 4.4, -8.1, 0.7], ["Barrel", -2.75, -8.2, 0.45], ["Jar", -3.3, -8.0, 0.45]]:
		_prop(item[0], Vector3(item[1], 0, item[2]), 1.0, item[3])

# An open fighting ring with everything solid kept to its edge.
func _camp() -> void:
	art.put("Altar", Vector3(0, 0, -7.1))
	_solid(Vector3(0, 0.6, -7.3), Vector3(4.4, 1.2, 2.2), false)
	_shade(Vector3(0, 0, -7.1), Vector2(4.6, 2.6), 0.55)
	for item: Array in [[-10.2, -5.6, 38], [10.2, -5.6, -38], [-11.0, 0.6, 82], [11.0, 0.6, -82], [-9.6, 6.4, 128], [9.6, 6.4, -128]]:
		var at := Vector3(item[0], 0, item[1])
		art.put("Tent", at, item[2])
		_solid(at + Vector3.UP, Vector3(2.7, 2, 2.7))
		_shade(at, Vector2(2.7, 2.7), 0.5, item[2])
	for x: float in [-3.3, 3.3]:
		_banner("BannerYellow", Vector3(x, 0, -6.0))
		# Out of the lane where the dragon film is shot.
		_banner("BannerYellow", Vector3(x * 1.8, 0, 8.0))
		_banner("BannerYellow", Vector3(x * 2.45, 0, -1.9))
	for at: Vector3 in FIRES:
		art.put("Brazier", at)
		_solid(at + Vector3.UP * 0.5, Vector3(0.55, 1, 0.55), false)
		_shade(at, Vector2.ONE * 0.4, 0.5)
		_fire(at + Vector3.UP * 0.86, Vector3(0.95, 1.25, 1))
	# Only the pair by the altar casts real light; the rest glow by shader.
	for at: Vector3 in [FIRES[0], FIRES[1]]:
		_lamp(at + Vector3.UP * 1.5)
	for item: Array in [["Drum", -4.6, -6.9, 0.8], ["Drum", 4.6, -6.9, 0.8], ["Crate", -8.2, -7.6, 0.55], ["Barrel", 8.1, -7.4, 0.45], ["Sacks", 8.8, 3.2, 0.7],
			["Crate", -8.4, 3.4, 0.55], ["Hay", 12.3, 3.8, 0.9], ["Hay", -12.4, -2.7, 0.9], ["Jar", 7.6, -7.9, 0.45]]:
		_prop(item[0], Vector3(item[1], 0, item[2]), 1.0, item[3])

# The yard before Hulao Pass, open in the middle like the camp.
func _pass() -> void:
	for x: float in [-1, 1]:
		_banner("BannerDong", Vector3(x * 4.6, 0, -8.5))
		_banner("BannerDong", Vector3(x * 7.4, 0, -8.2))
		_banner("BannerDong", Vector3(x * 11.7, 0, -1.6))
		_banner("BannerDong", Vector3(x * 11.4, 0, 5.8))
		_solid(Vector3(x * 3.7, 2, -9.0), Vector3(3.6, 4, 1.6))
	for at: Vector3 in TORCHES:
		art.put("Torch", at, rng.randf() * 360)
		_solid(at + Vector3.UP * 0.8, Vector3(0.4, 1.6, 0.4), false)
		_shade(at, Vector2.ONE * 0.3, 0.45)
		_fire(at + Vector3.UP * 1.88, Vector3(0.62, 0.95, 1))
	_lamp(TORCHES[0] + Vector3.UP * 2.1)
	_lamp(TORCHES[1] + Vector3.UP * 2.1)
	for item: Array in [["Drum", -6.0, -8.5, 0.8], ["Drum", 6.0, -8.5, 0.8], ["Crate", -11.4, -7.6, 0.55], ["Crate", -10.7, -8.0, 0.55], ["Barrel", 11.2, -7.8, 0.45],
			["Sacks", 12.0, 2.8, 0.7], ["Barrel", -12.0, 1.4, 0.45], ["Hay", 12.2, -5.0, 0.9], ["Hay", -11.9, 6.9, 0.9], ["Jar", 10.4, -8.1, 0.45]]:
		_prop(item[0], Vector3(item[1], 0, item[2]), 1.0, item[3])
	for i in 9:
		var rock := Vector3((9.4 + (i * 1.7) - floorf(i * 1.7 / 3.4) * 3.4) * (1 if i % 2 else -1), 0.03, -6.5 + i * 1.75)
		art.put("Boulder", rock, i * 77, Vector3.ONE * (0.8 + 0.35 * (i % 3)))

# --- Red Cliffs ---------------------------------------------------------------

# Everything around the flagship is only looked at: water, the chained fleet, burning ships and the red cliffs.
func _river() -> void:
	var sheet := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2.ONE * 184
	sheet.mesh = plane
	sheet.material_override = Scenery.paint(RIVER_WATER)
	sheet.position.y = TIDE
	sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(sheet)
	# x, z, yaw, size, and whether it burns already.
	for ship: Array in [[-21.0, -9.0, 5, 1.0, false], [21.0, -10.0, -4, 1.0, false], [-21.6, 11.0, -3, 1.0, false], [21.4, 10.0, 6, 1.0, true],
			[-15.0, -33.0, 62, 1.0, true], [14.0, -36.0, -66, 1.05, false], [-41.0, -16.0, 24, 1.1, true], [42.0, -20.0, -30, 1.1, true],
			[-39.0, 22.0, 160, 1.0, false], [40.0, 26.0, 200, 1.0, true], [2.0, 44.0, 95, 1.1, true], [-26.0, 46.0, 120, 1.0, false], [0.0, -58.0, 90, 1.2, true]]:
		var at := Vector3(ship[0], TIDE, ship[1])
		art.put("Warship", at, ship[2], Vector3.ONE * float(ship[3]), Color(0.7, 0.62, 0.62) if ship[4] else Color.WHITE)
		if ship[4]:
			var along := Vector3.BACK.rotated(Vector3.UP, deg_to_rad(ship[2]))
			for i in 7:
				_fire(at + along * (i * 2.3 - 7.0) + Vector3(rng.randf_range(-0.8, 0.8), 2.0 + 0.9 * (i % 3), 0), Vector3(3.2, 4.6, 1) * rng.randf_range(0.7, 1.15))
	for rock: Array in [[-52, -44, 20, 4.2], [-34, -66, 130, 4.6], [-10, -78, 70, 4.4], [24, -74, 10, 4.8], [50, -52, 200, 4.4], [70, -26, 90, 4.2], [-72, -14, 40, 4.4],
			[-70, 24, 250, 3.8], [72, 14, 160, 4.0], [60, 48, 30, 3.8], [-52, 56, 110, 3.8], [24, 76, 70, 3.6], [-14, 78, 200, 3.4]]:
		art.put("Crag", Vector3(rock[0], TIDE - 1.2, rock[1]), rock[2], Vector3.ONE * float(rock[3]) * Vector3(1, 1.25, 1), Color(1.0, 0.33, 0.2))
	art.build(self, Scenery.WILD_PLOT)

func _deck() -> void:
	for i in 8:
		for j in 6:
			art.put("Deck", Vector3(-14 + 4 * i, 0, -10 + 4 * j), 180 * ((i + j) % 2))
	for i in 7:
		art.put("Bulwark", Vector3(-12 + 4 * i, 0, -10.3))
		if i != 3:
			art.put("Bulwark", Vector3(-12 + 4 * i, 0, 10.3), 180)
	for j in 5:
		for side: int in [-1, 1]:
			art.put("Bulwark", Vector3(14.3 * side, 0, -8 + 4 * j), -90 * side)
	# The rails beside the gangway.
	for side: int in [-1, 1]:
		_solid(Vector3(8.0 * side, 0.5, 10.0), Vector3(12.4, 1, 0.3), false)
		art.put("Chain", Vector3(16.6 * side, 0.2, -4.0))
		art.put("Chain", Vector3(16.6 * side, 0.2, 5.0))
		art.put("Mast", Vector3(10.6 * side, 0, -8.0))
		_solid(Vector3(10.6 * side, 2, -8.0), Vector3(0.6, 4, 0.6))
		_shade(Vector3(10.6 * side, 0, -8.0), Vector2.ONE * 0.6, 0.5)
		_banner("BannerCao", Vector3(3.0 * side, 0, -9.2))
		_banner("BannerCao", Vector3(13.3 * side, 0, 5.6))
	art.put("Castle", Vector3(0, 0, -10.4))
	_solid(Vector3(0, 2, -10.5), Vector3(11.8, 4, 0.8))
	_shade(Vector3(0, 0, -10.2), Vector2(12, 0.6), 0.5)
	art.put("Gangway", Vector3(0, 0, 12.6))
	art.put("Skiff", Vector3(0.4, TIDE, 18.2), 180)
	for at: Vector3 in BRAZIERS:
		art.put("Brazier", at)
		_solid(at + Vector3.UP * 0.5, Vector3(0.55, 1, 0.55), false)
		_shade(at, Vector2.ONE * 0.4, 0.5)
		_fire(at + Vector3.UP * 0.86, Vector3(0.95, 1.25, 1))
	for at: Vector3 in [BRAZIERS[0], BRAZIERS[1]]:
		_lamp(at + Vector3.UP * 1.5)
	for item: Array in [["Drum", -7.4, -9.1, 0.8], ["Drum", 7.4, -9.1, 0.8], ["Crate", -13.0, -6.4, 0.55], ["Crate", -13.1, -5.7, 0.55], ["Barrel", 13.1, -6.2, 0.45],
			["Barrel", 13.0, -5.5, 0.45], ["Sacks", 13.0, 8.6, 0.7], ["Crate", -13.0, 8.8, 0.55], ["Jar", -12.4, 9.2, 0.45], ["Barrel", 9.6, 9.3, 0.45]]:
		_prop(item[0], Vector3(item[1], 0, item[2]), 1.0, item[3])
	art.build(self)

# A flame and its smoke. size is the width and height of the flame.
func _fire(at: Vector3, size: Vector3) -> void:
	flames.append([Transform3D(Basis.from_scale(size), at), Color.WHITE, Color(rng.randf(), 0, 0, 0)])
	for i in 3:
		drifts.append([Transform3D(Basis(), at + Vector3.UP * 0.84), Color.WHITE, Color(i / 3.0 + rng.randf() * 0.2, 0.22, 0, 0.2)])

func _lamp(at: Vector3) -> void:
	var lamp := OmniLight3D.new()
	lamp.light_color = Color("ff9440")
	lamp.light_energy = 2.2
	lamp.omni_range = 6.5
	lamp.position = at
	add_child(lamp)

func _process(delta: float) -> void:
	if keeper:
		var toward := guest - KEEPER
		var yaw := atan2(toward.x, toward.z) if keeper.talking else KEEPER_YAW
		keeper.rotation.y = lerp_angle(keeper.rotation.y, yaw, 1.0 - exp(-7.0 * delta))
		keeper.animate(delta, 0)
