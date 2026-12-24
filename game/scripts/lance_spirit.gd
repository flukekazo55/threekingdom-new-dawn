extends Node3D

# Zhao Yun's charge, seven times through the army: every pass leaves a line of light and his shape on it. The lines
# cross into a star, and at 8.16, when he already stands still, the star breaks into spears. All of it follows from the time alone.

const START := 6.52
const LEG := 0.19
const PASSES := 7
const HOME := START + PASSES * LEG
const BURST := 8.16
# The road is longer than it is wide.
const REACH := Vector2(1.95, 2.9)
const SHARDS := 63
const PETALS := 70
const RINGS := 3
const BLUE := Color(0.3, 0.6, 1.0)
# Kept between films. A freed material takes its shader along, and the next film would freeze to compile it.
static var line: ShaderMaterial
static var light: ShaderMaterial
static var shape: ShaderMaterial
static var ring: ShaderMaterial
var streaks: MultiMesh
var phantoms: MultiMesh
var shards: MultiMesh
var petals: MultiMesh
var rings: MultiMesh

func _ready() -> void:
	if not line:
		line = ShaderMaterial.new()
		line.shader = preload("res://shaders/streak.gdshader")
		light = ShaderMaterial.new()
		light.shader = preload("res://shaders/phantom.gdshader")
		shape = ShaderMaterial.new()
		shape.shader = preload("res://shaders/afterimage.gdshader")
		ring = ShaderMaterial.new()
		ring.shader = preload("res://shaders/gust.gdshader")
	var pieces := preload("res://assets/spirits/lances.glb").instantiate()
	streaks = _batch(QuadMesh.new(), PASSES, line)
	phantoms = _batch(pieces.get_node("Phantom").mesh, PASSES, shape)
	shards = _batch(pieces.get_node("Lance").mesh, SHARDS, light)
	petals = _batch(pieces.get_node("Petal").mesh, PETALS, light)
	rings = _batch(QuadMesh.new(), RINGS, ring)
	pieces.free()

func _batch(mesh: Mesh, count: int, paint: Material) -> MultiMesh:
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	batch.use_custom_data = true
	batch.mesh = mesh
	batch.instance_count = count
	var view := MultiMeshInstance3D.new()
	view.multimesh = batch
	view.material_override = paint
	view.custom_aabb = AABB(Vector3(-9, -2, -9), Vector3(18, 9, 18))
	view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(view)
	return batch

# Where pass i begins: out of the middle first, then from point to point of a seven-pointed star.
static func corner(i: int) -> Vector3:
	if i <= 0:
		return Vector3.ZERO
	var turn := (i - 1) * 3.0 * TAU / 7.0
	return Vector3(sin(turn) * REACH.x, 0, cos(turn) * REACH.y)

# Where he is at a moment of the film, and which way he faces.
static func path(t: float) -> Transform3D:
	if t <= START or t >= HOME + 0.14:
		return Transform3D.IDENTITY
	if t >= HOME:
		var back := corner(PASSES)
		var u := smoothstep(0.0, 1.0, (t - HOME) / 0.14)
		return Transform3D(Basis(Vector3.UP, atan2(-back.x, -back.z) * (1.0 - u)), back * (1.0 - u))
	var i := int((t - START) / LEG)
	var from := corner(i)
	var to := corner(i + 1)
	var way := to - from
	return Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), from.lerp(to, smoothstep(0.0, 1.0, (t - START) / LEG - i)))

func _seed(i: int, k: float) -> float:
	return fposmod(sin(i * 14.421 + k * 7.13) * 142.37, 1.0)

func display(t: float) -> void:
	visible = t > START and t < 9.68
	if not visible:
		return
	var blast := t - BURST
	var gone := 1.0 - smoothstep(9.2, 9.65, t)
	for i in PASSES:
		var from := corner(i)
		var way := corner(i + 1) - from
		var since := t - START - i * LEG
		var come := smoothstep(0.0, 1.0, since / LEG)
		# Fresh lines burn, old ones only glow until the star breaks open.
		var glow := lerpf(1.0, 0.42 + 0.06 * sin(t * 9.0 + i), smoothstep(LEG, LEG + 0.3, since))
		var wide := lerpf(0.34, 0.13, smoothstep(LEG, LEG + 0.3, since))
		if blast > 0:
			glow = 0.8 * (1.0 - smoothstep(0.05, 0.5, blast))
			wide = 0.13 + 0.16 * (1.0 - exp(-blast * 14.0))
		streaks.set_instance_transform(i, Transform3D(Basis(way, Vector3.UP, way.cross(Vector3.UP).normalized()), from + Vector3.UP * 0.3))
		streaks.set_instance_custom_data(i, Color(come, wide, glow if since > 0 else 0.0))
		# His shape stays behind on the line for a moment.
		var share := lerpf(0.35, 0.68, _seed(i, 1))
		var shown := (1.0 - smoothstep(LEG * 2.2, LEG * 4.0, since)) * (1.0 - smoothstep(HOME - 0.05, HOME + 0.08, t)) if come > share else 0.0
		phantoms.set_instance_transform(i, Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)).scaled(Vector3.ONE * (1.0 if shown > 0 else 0.001)), from + way * share))
		phantoms.set_instance_color(i, Color(1, 1, 1, shown))
	for i in SHARDS:
		var from := corner(i % PASSES)
		var foot := from.lerp(corner(i % PASSES + 1), (i / PASSES + 0.2 + 0.6 * _seed(i, 2)) / (SHARDS / PASSES))
		var out := Vector3(foot.x, 0, foot.z).normalized()
		var age := blast - 0.035 * foot.length() - 0.05 * _seed(i, 3)
		# None between him and the viewer.
		var clear := foot.length() > 1.0 and (foot.z < 0.3 or absf(foot.x) > 0.75)
		var tall := lerpf(1.0, 2.3, _seed(i, 4)) * (1.0 - exp(-maxf(age, 0.0) * 16.0))
		var lean := Basis(out.cross(Vector3.UP).normalized() if out != Vector3.ZERO else Vector3.RIGHT, -lerpf(0.1, 0.45, _seed(i, 5)))
		var rise := 3.4 * maxf(0.0, age - 0.28) * maxf(0.0, age - 0.28)
		shards.set_instance_transform(i, Transform3D(lean.scaled_local(Vector3(1.5, 1, 1.5) * maxf(tall, 0.001)), foot + lean.y * rise))
		shards.set_instance_color(i, Color(BLUE.lightened(0.25), 0.55 * (1.0 - smoothstep(0.45, 1.15, age)) if age > 0 and clear else 0.0))
	for i in PETALS:
		# Plum petals whirl up and sink again.
		var age := blast - 0.1 * _seed(i, 1)
		var fly := 1.0 - exp(-maxf(age, 0.0) * 2.6)
		var turn := i * 2.4 + fly * 1.6
		var at := Vector3(sin(turn) * 0.8, 0, cos(turn)) * lerpf(0.5, 3.4, _seed(i, 2)) * (0.3 + 0.7 * fly)
		at.y = 0.25 + lerpf(0.7, 2.7, _seed(i, 3)) * fly - 0.32 * maxf(age, 0.0) * maxf(age, 0.0)
		var spin := Basis.from_euler(Vector3(i + t * 3.1, i * 2.0 + t * 2.3, t * 1.7))
		petals.set_instance_transform(i, Transform3D(spin.scaled(Vector3.ONE * (lerpf(0.07, 0.15, _seed(i, 4)) if age > 0 else 0.001)), at))
		petals.set_instance_color(i, Color(0.85, 0.93, 1.0, 1.4 * gone if age > 0 else 0.0))
	for i in RINGS:
		var age := (blast - i * 0.09) / 0.6
		var alive := age > 0 and age < 1
		rings.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * (0.4 + 7.0 * pow(age, 0.7) if alive else 0.001)), Vector3(0, 0.7, 0)))
		rings.set_instance_color(i, Color(0.75, 0.9, 1.0, 0.7 * (1.0 - age) if alive else 0.0))
		rings.set_instance_custom_data(i, Color(1, i * 0.17, 0, 0))
