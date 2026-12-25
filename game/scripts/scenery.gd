extends RefCounted

# Places copies of the pieces modelled in art/scenery.py. Each piece costs one draw call.
const PIECES := preload("res://assets/scenery/scenery.glb")
const PAINT := preload("res://shaders/scenery.gdshader")
const NOISE := preload("res://assets/scenery/noise.png")
const SURFACES := preload("res://assets/scenery/surfaces.png")
const RELIEF := preload("res://assets/scenery/surfaces_normal.png")
const FLAT := ["Grass", "Flower", "FarTree", "Pebble", "Slab0", "Slab1", "Slab2", "Slab3", "Reed", "Shrub", "Pagoda", "Rampart", "Pennant",
	"Pine", "Bamboo", "Bush", "Grove", "Crag", "Cottage"]

const PLANTS := ["Grass", "Flower", "Reed", "Bush"]

# Thinned as well, though less, or the hills would go bare.
const WOODS := ["FarTree", "Pine", "Bamboo", "Grove"]

const PLOT := 9.0
# Beyond the fences pieces stand further apart, so bigger batches keep the draw calls down.
const WILD_PLOT := 30.0

# The share of the plants that is drawn.
static var plants := 1.0

var meshes := {}
var placed := {}
var skin := paint(PAINT)

func _init() -> void:
	learn(PIECES)

func learn(pieces: PackedScene) -> void:
	var library := pieces.instantiate()
	for node: MeshInstance3D in library.find_children("*", "MeshInstance3D"):
		meshes[String(node.name)] = node.mesh
	library.free()

static func paint(shader: Shader) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = shader
	material.set_shader_parameter("noise", NOISE)
	material.set_shader_parameter("surfaces", SURFACES)
	material.set_shader_parameter("relief", RELIEF)
	return material

func put(piece: String, at: Vector3, yaw := 0.0, size := Vector3.ONE, tint := Color.WHITE) -> void:
	placed.get_or_add(piece, []).append([Transform3D(Basis.from_euler(Vector3(0, deg_to_rad(yaw), 0)) * Basis.from_scale(size), at), tint])

func build(parent: Node3D, span := PLOT) -> void:
	for piece: String in placed:
		# Neighbours share a batch, so whatever is out of view is never drawn.
		var plots := {}
		for item: Array in placed[piece]:
			plots.get_or_add(Vector2i((Vector2(item[0].origin.x, item[0].origin.z) / span).floor()), []).append(item)
		for plot: Vector2i in plots:
			var node := batch(meshes[piece], plots[plot], skin)
			if piece in FLAT or span == WILD_PLOT:
				node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			# Room for the wind.
			node.extra_cull_margin = 0.4
			parent.add_child(node)
			if piece in PLANTS or piece in WOODS:
				node.add_to_group("plants")
				node.set_meta("sparse", 0.5 if piece in WOODS else 1.0)
				thin(node)
	placed.clear()

# Plants are placed in random order, so leaving out the last ones thins them evenly.
static func thin(patch: MultiMeshInstance3D) -> void:
	patch.multimesh.visible_instance_count = ceili(patch.multimesh.instance_count * pow(plants, patch.get_meta("sparse")))

# Every item is [transform, colour] or [transform, colour, custom data].
static func batch(mesh: Mesh, items: Array, material: Material) -> MultiMeshInstance3D:
	var copies := MultiMesh.new()
	copies.transform_format = MultiMesh.TRANSFORM_3D
	copies.use_colors = true
	copies.use_custom_data = items[0].size() > 2
	copies.mesh = mesh
	copies.instance_count = items.size()
	for i in items.size():
		copies.set_instance_transform(i, items[i][0])
		copies.set_instance_color(i, items[i][1])
		if copies.use_custom_data:
			copies.set_instance_custom_data(i, items[i][2])
	var node := MultiMeshInstance3D.new()
	node.multimesh = copies
	node.material_override = material
	return node
