extends Node3D

# Fire that walks across the deck at Red Cliffs. A patch smokes first, burns for a while, passes the fire on downwind and is then
# charred: it cannot catch again for some time, so there is always somewhere to stand. battle.gd steps it, so menus and films freeze it.
const Scenery = preload("res://scripts/scenery.gd")
const FLAME := preload("res://shaders/flame.gdshader")
const EMBER := preload("res://shaders/ember.gdshader")
const SIDE := 1.7
const RADIUS := 0.82
const WARN := 1.5
const BURN := 4.5
const CHAR := 9.0
# When a burning patch passes the fire on, counted from its own first flame.
const SPREAD := 1.7
const MOST := 14
const TONGUES := 5
# The deck in patches: columns and rows either side of the middle.
const EDGE := Vector2i(7, 4)
# Sparks from the burning fleet set light to the deck this often.
const DRIFT := 6.5

# Patch -> age in seconds, how many more times it may spread, a seed, and whether it has done so.
var patches: Dictionary[Vector2i, Dictionary] = {}
var marks: MultiMeshInstance3D
var tongues: MultiMeshInstance3D
var wait := 3.0

signal caught(at: Vector3)

func _ready() -> void:
	var plate := PlaneMesh.new()
	plate.size = Vector2.ONE * 2.0
	marks = _pool(plate, MOST * 3, EMBER)
	# The planks lie under the flames, whichever is nearer to the camera.
	marks.material_override.render_priority = -1
	var card := QuadMesh.new()
	card.size = Vector2.ONE
	card.center_offset.y = 0.5
	tongues = _pool(card, MOST * TONGUES, FLAME)
	_draw_all()

func _pool(mesh: Mesh, count: int, shader: Shader) -> MultiMeshInstance3D:
	var items := []
	for i in count:
		items.append([Transform3D(), Color.WHITE, Color()])
	var node := Scenery.batch(mesh, items, Scenery.paint(shader))
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-15, 0, -11), Vector3(30, 3, 22))
	add_child(node)
	return node

static func patch(at: Vector3) -> Vector2i:
	return Vector2i(roundi(at.x / SIDE), roundi(at.z / SIDE))

static func middle(spot: Vector2i) -> Vector3:
	return Vector3(spot.x * SIDE, 0, spot.y * SIDE)

func live() -> int:
	return patches.values().reduce(func(n: int, item: Dictionary) -> int: return n + int(item.age < WARN + BURN), 0)

# Sets light to the patch under a point. False if it is burning, charred, off the deck, or enough burns already.
func light(at: Vector3, fuel: int) -> bool:
	var spot := patch(at)
	if patches.has(spot) or absi(spot.x) > EDGE.x or absi(spot.y) > EDGE.y or live() >= MOST or patches.size() >= MOST * 3:
		return false
	patches[spot] = {"age": 0.0, "fuel": fuel, "seed": randf(), "passed": false}
	return true

func burning(at: Vector3) -> bool:
	for spot in patches:
		var age: float = patches[spot].age
		if age >= WARN and age < WARN + BURN and Vector2(at.x - spot.x * SIDE, at.z - spot.y * SIDE).length() < RADIUS:
			return true
	return false

# The way out of any patch that burns or is about to, for those who can see it.
func shy(at: Vector3, room: float) -> Vector3:
	var push := Vector3.ZERO
	for spot in patches:
		if patches[spot].age < WARN + BURN:
			var gap := (at - middle(spot)) * Vector3(1, 0, 1)
			var near := room - gap.length()
			if near > 0:
				push += (gap.normalized() if gap.length() > 0.05 else Vector3.RIGHT) * near
	return push

func step(delta: float, engaged: bool) -> void:
	for spot: Vector2i in patches.keys():
		var item := patches[spot]
		var before: float = item.age
		item.age += delta
		if before < WARN and item.age >= WARN:
			caught.emit(middle(spot))
		if not item.passed and item.age >= WARN + SPREAD:
			item.passed = true
			if engaged and item.fuel > 0:
				# Along the wind: east, and every other time south-east.
				light(middle(spot + Vector2i(1, 1 if randf() < 0.45 else 0)), item.fuel - 1)
				if randf() < 0.35:
					light(middle(spot + Vector2i(0, 1)), item.fuel - 1)
		if item.age > WARN + BURN + CHAR:
			patches.erase(spot)
	if engaged:
		wait -= delta
		if wait <= 0:
			wait = DRIFT * randf_range(0.8, 1.3)
			light(middle(Vector2i(randi_range(-EDGE.x, EDGE.x - 2), randi_range(-EDGE.y, EDGE.y))), 2)
	else:
		# Nothing new catches, and what burns dies down.
		for spot: Vector2i in patches.keys():
			if patches[spot].age < WARN:
				patches.erase(spot)
			else:
				patches[spot].age = maxf(patches[spot].age, WARN + BURN - 0.6)
	_draw_all()

func _draw_all() -> void:
	var flames := 0
	var plates := 0
	for spot in patches:
		var item := patches[spot]
		var age: float = item.age
		var at := middle(spot)
		var up := smoothstep(WARN, WARN + 0.35, age) * (1.0 - smoothstep(WARN + BURN - 0.6, WARN + BURN, age))
		marks.multimesh.set_instance_transform(plates, Transform3D(Basis.from_scale(Vector3(RADIUS, 1, RADIUS)), at + Vector3.UP * (0.02 + 0.0004 * plates)))
		marks.multimesh.set_instance_custom_data(plates, Color(age / WARN if age < WARN else 0.0, up,
			smoothstep(WARN, WARN + 1.0, age) * (1.0 - smoothstep(WARN + BURN + CHAR - 2.5, WARN + BURN + CHAR, age)), item.seed))
		plates += 1
		if up <= 0.0:
			continue
		for i in TONGUES:
			var turn: float = TAU * (i / float(TONGUES) + item.seed)
			var out := 0.0 if i == 0 else RADIUS * 0.55
			var size: float = up * (1.0 if i == 0 else 0.72) * (0.9 + 0.2 * sin(age * 3.0 + i * 2.0))
			tongues.multimesh.set_instance_transform(flames, Transform3D(Basis.from_scale(Vector3(0.95 * size, 1.25 * size, 1)), at + Vector3(sin(turn) * out, 0, cos(turn) * out)))
			tongues.multimesh.set_instance_custom_data(flames, Color(fposmod(item.seed + i * 0.23, 1.0), 0, 0, 0))
			flames += 1
	marks.multimesh.visible_instance_count = plates
	tongues.multimesh.visible_instance_count = flames
