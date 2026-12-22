extends RefCounted

# Each static group shares one draw call per shape, including the road and reeds.
enum Shape { BOX, BALL, TUBE, FLARE, TIP }

var groups: Dictionary = {}
var segments: int

func _init(detail := 16) -> void:
	segments = detail

func box(at: Vector3, size: Vector3, color: Color, angles := Vector3.ZERO) -> void:
	_add(Shape.BOX, at, size, color, angles)

func ball(at: Vector3, size: Vector3, color: Color, angles := Vector3.ZERO) -> void:
	_add(Shape.BALL, at, size, color, angles)

func tube(at: Vector3, size: Vector3, color: Color, angles := Vector3.ZERO, shape := Shape.TUBE) -> void:
	_add(shape, at, size, color, angles)

func _add(kind: Shape, at: Vector3, size: Vector3, color: Color, angles: Vector3) -> void:
	if not groups.has(kind):
		groups[kind] = []
	var basis := Basis.from_euler(angles * PI / 180.0) * Basis.from_scale(size)
	groups[kind].append([Transform3D(basis, at), color])

func _mesh(kind: Shape) -> PrimitiveMesh:
	if kind == Shape.BOX:
		return BoxMesh.new()
	if kind == Shape.BALL:
		var sphere := SphereMesh.new()
		sphere.radial_segments = segments
		sphere.rings = segments / 2
		return sphere
	var cylinder := CylinderMesh.new()
	cylinder.height = 1.0
	cylinder.radial_segments = segments
	cylinder.rings = 1
	cylinder.top_radius = 0.0 if kind == Shape.TIP else (0.35 if kind == Shape.FLARE else 0.5)
	return cylinder

func build(parent: Node3D, shadows := true) -> void:
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.roughness = 1.0
	paint.metallic_specular = 0.0
	for kind: int in groups:
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.use_colors = true
		batch.mesh = _mesh(kind)
		batch.instance_count = groups[kind].size()
		for i in batch.instance_count:
			batch.set_instance_transform(i, groups[kind][i][0])
			batch.set_instance_color(i, groups[kind][i][1])
		var instances := MultiMeshInstance3D.new()
		instances.multimesh = batch
		instances.material_override = paint
		if not shadows:
			instances.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(instances)
	groups.clear()
