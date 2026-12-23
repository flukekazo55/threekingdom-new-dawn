extends Node3D

# What Zhang Fei's shout does: his spear splits the ground, stones hang in the air while he draws breath,
# and at 8.16 the shout throws spikes of rock out of the ground. Every piece follows from the time alone.

const STAMP := 6.57
const SHOUT := 8.16
const MOUTH := Vector3(-0.05, 1.0, 0.45)
static var dust := Color("e2bd86").srgb_to_linear()
const SPIKES := 40
const STONES := 34
const PUFFS := 64
const RINGS := 6
# Kept between films. A freed material takes its shader along, and the next film would freeze to compile it.
static var rock: StandardMaterial3D
static var split: ShaderMaterial
static var gust: ShaderMaterial
var spikes: Array[MultiMesh] = []
var stones: MultiMesh
var clouds: MultiMesh
# Foot, height, lean and the moment each spike breaks out.
var teeth: Array[Dictionary] = []

func _ready() -> void:
	if not rock:
		rock = StandardMaterial3D.new()
		rock.vertex_color_use_as_albedo = true
		rock.roughness = 0.9
		split = ShaderMaterial.new()
		split.shader = preload("res://shaders/crack.gdshader")
		gust = ShaderMaterial.new()
		gust.shader = preload("res://shaders/gust.gdshader")
	var pieces := preload("res://assets/spirits/quake.glb").instantiate()
	for title: String in ["Spike", "Slab"]:
		spikes.append(_batch(pieces.get_node(title).mesh, SPIKES / 2, rock))
	stones = _batch(pieces.get_node("Rock").mesh, STONES, rock)
	var crack := MeshInstance3D.new()
	crack.mesh = pieces.get_node("Crack").mesh
	crack.material_override = split
	crack.position.y = 0.02
	# The road is longer than it is wide.
	crack.scale.x = 0.8
	add_child(crack)
	pieces.free()
	clouds = _batch(QuadMesh.new(), PUFFS + RINGS, gust, true)
	var rng := RandomNumberGenerator.new()
	rng.seed = 208
	for i in SPIKES:
		var row := 0 if i < 10 else (1 if i < 23 else 2)
		var share: float = [i / 9.0, (i - 10) / 12.0, (i - 23) / 16.0][row]
		# The way to the camera stays open.
		var angle := lerpf(0.95 - 0.12 * row, TAU - 0.95 + 0.12 * row, share) + rng.randf_range(-0.08, 0.08)
		var far: float = [1.45, 2.3, 3.2][row] + rng.randf_range(-0.15, 0.15)
		teeth.append({
			"foot": Vector3(sin(angle) * far * 0.7, -0.02, cos(angle) * far), "angle": angle, "far": far,
			"height": [0.75, 1.15, 1.55][row] * rng.randf_range(0.75, 1.2), "lean": rng.randf_range(0.3, 0.55), "spin": rng.randf_range(-0.5, 0.5),
			"at": SHOUT + 0.02 + (far - 1.3) * 0.1 + rng.randf_range(0.0, 0.03),
		})

func _batch(mesh: Mesh, count: int, paint: Material, soft := false) -> MultiMesh:
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = soft
	batch.use_custom_data = soft
	batch.mesh = mesh
	batch.instance_count = count
	var view := MultiMeshInstance3D.new()
	view.multimesh = batch
	view.material_override = paint
	view.custom_aabb = AABB(Vector3(-9, -2, -9), Vector3(18, 9, 18))
	if soft:
		view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(view)
	return batch

func _seed(i: int, k: float) -> float:
	return fposmod(sin(i * 14.421 + k * 7.13) * 142.37, 1.0)

# How far spike i stands out of the ground, 1 being its full height.
func grown(i: int, t: float) -> float:
	var up: float = t - teeth[i].at
	# Out in a tenth of a second, a little too far, then settled.
	var rise := 0.0 if up < 0 else 1.0 - exp(-up * 26.0) * cos(up * 21.0)
	if i < 10 and t > STAMP:
		# The paving next to him lifts at the stamp already.
		rise = maxf(rise, 0.2 * (1.0 - exp((STAMP - t) * 18.0) * cos((t - STAMP) * 20.0)))
	return rise * (1.0 - smoothstep(9.2, 9.65, t))

func display(t: float) -> void:
	visible = t > 5.4 and t < 9.72
	if not visible:
		return
	var since := t - STAMP
	var blast := t - SHOUT
	var gone := smoothstep(9.2, 9.65, t)
	split.set_shader_parameter("reach", 0.0 if since < 0 else 1.5 * (1.0 - exp(-since * 7.0)) + 0.25 * since + 6.0 * maxf(0.0, blast))
	split.set_shader_parameter("heat", (0.8 + 0.2 * sin(t * 9.0)) * (1.0 - gone))
	for i in SPIKES:
		var tooth := teeth[i]
		var rise := grown(i, t)
		var tall: float = tooth.height
		var stand := Basis(Vector3.UP, tooth.angle) * Basis(Vector3.RIGHT, tooth.lean) * Basis(Vector3.UP, tooth.spin)
		stand = stand.scaled_local(Vector3(tall * 0.9, tall, tall * 0.9) * maxf(rise, 0.001))
		spikes[i % 2].set_instance_transform(i / 2, Transform3D(stand, tooth.foot + Vector3.DOWN * 0.25 * (1.0 - minf(rise, 1.0))))
	for i in STONES:
		var angle := lerpf(0.6, TAU - 0.6, _seed(i, 1))
		var out := Vector3(sin(angle) * 0.8, 0, cos(angle))
		var size := lerpf(0.07, 0.25, pow(_seed(i, 2), 2.0))
		var lift := smoothstep(0.0, 1.1, since - 0.35 * _seed(i, 3))
		var at := out * lerpf(1.0, 2.7, _seed(i, 4))
		at.y = -0.2 + lift * lerpf(0.5, 1.9, _seed(i, 5)) + 0.05 * lift * sin(t * 3.0 + i)
		if since > 0 and lift < 1.0:
			at.y += 0.5 * sin(PI * minf(1.0, since * 2.0)) * _seed(i, 6)
		if blast > 0:
			at += out * 7.0 * (1.0 - exp(-blast * 1.6)) + Vector3.UP * (2.4 * blast - 6.5 * blast * blast)
		var tumble := Basis.from_euler(Vector3(i + since * 0.9, i * 2.0 + since * 0.6, blast * 7.0 if blast > 0 else 0.0))
		stones.set_instance_transform(i, Transform3D(tumble.scaled_local(Vector3.ONE * (size if since > 0 and at.y > -0.3 else 0.001)), at))
	for i in PUFFS:
		_puff(i, t, since, blast)
	for i in RINGS:
		# The voice itself: rings burst from his mouth one after another.
		var age := (blast + 0.02 - i * 0.085) / 0.5
		var alive := age > 0 and age < 1
		var wide := 0.3 + 5.0 * pow(maxf(age, 0.0), 0.75)
		clouds.set_instance_transform(PUFFS + i, Transform3D(Basis.from_scale(Vector3.ONE * (wide if alive else 0.001)), MOUTH + Vector3(0, 0, 0.5 * age)))
		clouds.set_instance_color(PUFFS + i, Color(1, 0.95, 0.8, 0.75 * (1.0 - age) if alive else 0.0))
		clouds.set_instance_custom_data(PUFFS + i, Color(1, i * 0.17, 0, 0))

func _puff(i: int, t: float, since: float, blast: float) -> void:
	var angle := i * 2.4
	var out := Vector3(sin(angle) * 0.85, 0, cos(angle))
	var at := Vector3.ZERO
	var size := 0.001
	var veil := 0.0
	if blast > 0:
		# A wall of dust rolls away from him.
		var age := clampf(blast / lerpf(0.8, 1.35, _seed(i, 1)), 0.0, 1.0)
		at = out * (0.7 + 4.2 * (1.0 - pow(1.0 - age, 2.5)) * lerpf(0.7, 1.1, _seed(i, 2))) + Vector3.UP * (0.15 + 0.5 * age * _seed(i, 3))
		size = 0.5 + 1.3 * age
		veil = 0.55 * (1.0 - age) * minf(1.0, blast * 12.0)
	elif since > 0 and i % 2 == 0:
		var age := clampf(since / 0.75, 0.0, 1.0)
		at = out * (0.3 + 1.7 * (1.0 - pow(1.0 - age, 3.0))) + Vector3(0.2, 0.1 + 0.25 * age * _seed(i, 3), 0.1)
		size = 0.35 + 0.7 * age
		veil = 0.6 * (1.0 - age)
	elif t > 7.0:
		# He draws the dust in with his breath.
		var age := fposmod(t * 1.5 + _seed(i, 4), 1.0)
		var from := out * 2.6 + Vector3.UP * lerpf(0.1, 2.2, _seed(i, 5))
		at = from.lerp(MOUTH, age * age).rotated(Vector3.UP, 0.8 * (1.0 - age))
		size = lerpf(0.34, 0.06, age)
		veil = 0.65 * sin(PI * age) * smoothstep(7.0, 7.3, t) * (1.0 - smoothstep(7.95, 8.1, t))
	clouds.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * size), at))
	clouds.set_instance_color(i, Color(dust, veil))
	clouds.set_instance_custom_data(i, Color(0, _seed(i, 7), 0, 0))
