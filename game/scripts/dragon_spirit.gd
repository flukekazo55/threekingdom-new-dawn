extends Node3D

const Model = preload("res://assets/spirits/jade_dragon.glb")
const GOLD := Color("ffc65c")
const MINT := Color("65ffe1")
const LEGS := {"leg_FL": 0.0, "leg_BR": 0.6, "leg_FR": PI, "leg_BL": PI + 0.6}
# Kept between films. A freed material takes its shader along, and the next film would freeze to compile it.
static var paints: Array[Material] = []
var skeleton: Skeleton3D
# Distance of every bone behind the nose in the straight rest pose.
var offsets := PackedFloat32Array()
var order: Array = []
var sparks := MultiMesh.new()
var ring := MeshInstance3D.new()

func _batch(batch: MultiMesh, count: int, luminous: bool) -> void:
	var sphere := SphereMesh.new()
	sphere.radial_segments = 9
	sphere.rings = 4
	var view := MultiMeshInstance3D.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	batch.mesh = sphere
	batch.instance_count = count
	view.multimesh = batch
	view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	if luminous:
		paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	view.material_override = paint
	add_child(view)
	if paints.is_empty():
		paints.append(paint)

func _ready() -> void:
	var model := Model.instantiate()
	add_child(model)
	skeleton = model.find_children("*", "Skeleton3D")[0]
	for bone in skeleton.get_bone_count():
		offsets.append(maxf(0.0, -skeleton.get_bone_rest(bone).origin.z))
	order = range(offsets.size())
	order.sort_custom(func(a: int, b: int) -> bool: return offsets[a] < offsets[b])
	var body: MeshInstance3D = skeleton.find_children("*", "MeshInstance3D")[0]
	# Bones move far from the rest bounds during the flight.
	body.custom_aabb = AABB(Vector3(-20, -5, -20), Vector3(40, 15, 40))
	var skin: StandardMaterial3D = body.mesh.surface_get_material(0).duplicate()
	skin.vertex_color_use_as_albedo = true
	skin.cull_mode = BaseMaterial3D.CULL_DISABLED
	skin.roughness = 0.42
	skin.metallic = 0.0
	skin.rim_enabled = true
	skin.rim = 0.35
	skin.rim_tint = 0.4
	body.material_override = skin
	_batch(sparks, 150, true)
	var torus := TorusMesh.new()
	torus.inner_radius = 0.96
	torus.outer_radius = 1.0
	ring.mesh = torus
	var rim := StandardMaterial3D.new()
	rim.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	rim.albedo_color = MINT
	ring.material_override = rim
	add_child(ring)
	if paints.size() == 1:
		paints.append_array([skin, rim])


func _path(t: float) -> Vector3:
	var angle := (t-6.0)*3.2
	var launch := maxf(0.0,t-7.78)
	angle -= 3.2 * launch * smoothstep(0.0, 0.49, launch)
	var radius := 1.2 + 0.15*sin(3.0*t)
	var height := 0.75 + 0.38*sin(4*t) + smoothstep(5.6,7.3,t)*1.08
	height = lerpf(height, 1.52, smoothstep(7.54, 8.14, t))
	return Vector3(radius*sin(angle), height, radius*cos(angle)) + Vector3(-0.2, 0.14, 4.2)*launch*launch

func _hinge(at: Vector3, angle: float) -> Transform3D:
	var turn := Basis(Vector3.RIGHT, angle)
	return Transform3D(turn, at - turn*at)

func _frame(t: float) -> Transform3D:
	var at := _path(t)
	return Transform3D(Basis.looking_at((_path(t+0.01)-at).normalized(), Vector3.UP, true), at)

func _spine(t: float, size: float) -> Array[Transform3D]:
	# Walk back along the flight path by distance so the body never stretches.
	var frames: Array[Transform3D] = []
	frames.resize(offsets.size())
	var time := t
	var travelled := 0.0
	var at := _path(time)
	for bone: int in order:
		var distance := offsets[bone]*size
		while travelled < distance:
			var before := _path(time-0.004)
			var gap := at.distance_to(before)
			var part := minf(1.0, (distance-travelled)/maxf(gap, 0.00001))
			time -= 0.004*part
			at = _path(time)
			travelled += gap*part
		frames[bone] = _frame(time)
	return frames

func display(t: float) -> void:
	# He is called by name first.
	visible = t > 6.2 and t < 9.56
	if not visible:
		return
	var reveal := smoothstep(6.2, 6.9, t) * (1.0 - smoothstep(8.6, 9.3, t))
	var size := maxf(0.001, reveal)
	var frames := _spine(t, size)
	var roar := 0.1 + 0.05*sin(t*5.0) + 0.42*smoothstep(7.5, 7.8, t)
	var face := frames[skeleton.find_bone("head")]
	var camera := get_viewport().get_camera_3d()
	if camera:
		# Glance towards the viewer without breaking the neck.
		var gaze := (to_local(camera.global_position) - face.origin).normalized()
		var turn := minf(face.basis.z.angle_to(gaze), 0.6)
		var axis := face.basis.z.cross(gaze)
		if axis.length() > 0.01:
			face.basis = Basis(axis.normalized(), turn) * face.basis
	for bone in offsets.size():
		var title := skeleton.get_bone_name(bone)
		var rest := skeleton.get_bone_rest(bone)
		var frame := frames[bone]
		var pivot := Vector3(0, 0, -offsets[bone])
		var bend := Transform3D.IDENTITY
		if title == "head" or title == "jaw":
			frame = face
			pivot = Vector3.ZERO
		if title == "jaw":
			bend = _hinge(rest.origin, roar)
		elif LEGS.has(title):
			bend = _hinge(rest.origin, 0.25 + 0.42*sin(t*7.0 + LEGS[title]))
		frame.basis = frame.basis.scaled(Vector3.ONE*size)
		skeleton.set_bone_pose(bone, frame * Transform3D(Basis.IDENTITY, -pivot) * bend * rest)
	var pulse := clampf((t-8.12)/0.86,0,1)
	ring.visible = pulse > 0 and pulse < 1
	ring.position.y = 0.068
	ring.scale = Vector3(4.9*pulse, 2.6*(1-pulse), 4.9*pulse)
	for i in sparks.instance_count:
		var amount := fposmod(sin(i*14.421)*142.37+t*0.72,1)
		var angle := i*2.4+t*2.0
		var at := Vector3(cos(angle),0,sin(angle))*(0.6+amount+3*pulse)
		at.y = 2.73*amount
		var mote := (0.016+0.018*sin(pulse*PI))*sin(amount*PI)*reveal
		sparks.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(mote,mote*3,mote)),at))
		sparks.set_instance_color(i, GOLD if i%3 else MINT)
