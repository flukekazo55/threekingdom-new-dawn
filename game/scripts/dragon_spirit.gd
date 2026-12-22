extends Node3D

const Shapes = preload("res://scripts/primitives.gd")
const SILVER := Color("fff7dc")
const GOLD := Color("ffc65c")
const JADE := Color("079e83")
const MINT := Color("65ffe1")
const SEGMENTS := 82
var head := Node3D.new()
var scales := MultiMesh.new()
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

func _ready() -> void:
	add_child(head)
	var art := Shapes.new(10)
	art.ball(Vector3.ZERO, Vector3(0.46, 0.36, 0.52), JADE)
	art.ball(Vector3(0, 0.01, 0.24), Vector3(0.37, 0.17, 0.39), GOLD)
	art.ball(Vector3(0, -0.114, 0.22), Vector3(0.28, 0.078, 0.34), Color("511d24"))
	art.ball(Vector3(0, -0.161, 0.21), Vector3(0.312, 0.083, 0.361), GOLD)
	for s in [-1, 1]:
		art.ball(Vector3(0.135*s, 0.074, 0.182), Vector3(0.116, 0.095, 0.11), Color("092d39"))
		art.ball(Vector3(0.146*s, 0.078, 0.216), Vector3.ONE * 0.066, Color("ffdd65"))
		art.ball(Vector3(0.154*s, 0.129, 0.137), Vector3(0.233, 0.065, 0.129), GOLD, Vector3(0, s*28, s*24))
		art.tube(Vector3(0.138*s, 0.219, -0.117), Vector3(0.106, 0.477, 0.106), GOLD, Vector3(-52, 0, -19*s), Shapes.Shape.TIP)
		art.tube(Vector3(0.175*s, 0.289, -0.153), Vector3(0.049, 0.191, 0.049), GOLD, Vector3(10, 0, -12*s), Shapes.Shape.TIP)
		art.ball(Vector3(0.087*s, 0.056, 0.394), Vector3.ONE*0.05, Color("153733"))
		art.tube(Vector3(0.102*s, -0.086, 0.324), Vector3(0.05, 0.113, 0.05), SILVER, Vector3(180, 0, 0), Shapes.Shape.TIP)
		for i in 5:
			art.tube(Vector3(s*0.185, 0.119-0.062*i, -0.114), Vector3(0.103, 0.39, 0.135), MINT if i%2 else GOLD, Vector3(-55-15*i, 0, -26*s), Shapes.Shape.TIP)
		var prev := Vector3(s*0.1, -0.01, 0.37)
		for i in range(1, 16):
			var u := i/15.0
			var p := Vector3(s*(0.1+0.36*u), -0.01+0.074*sin(6*u), 0.37-0.74*u*u)
			var d := p-prev
			art.tube((p+prev)*0.5, Vector3(0.014,d.length()+0.01,0.014), GOLD, Basis(Quaternion(Vector3.UP,d.normalized())).get_euler()*180/PI)
			prev = p
	art.build(head, false)
	_batch(scales, SEGMENTS*3, false)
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


func _path(t: float) -> Vector3:
	var angle := (t-6.0)*3.2
	var launch := maxf(0.0,t-7.78)
	angle -= 3.2 * launch * smoothstep(0.0, 0.49, launch)
	var radius := 1.06 + 0.21*sin(3.0*t)
	var height := 0.75 + 0.38*sin(4*t) + smoothstep(5.6,7.3,t)*1.08
	height = lerpf(height, 1.52, smoothstep(7.54, 8.14, t))
	return Vector3(radius*sin(angle), height, radius*cos(angle)) + Vector3(-0.2, 0.14, 4.2)*launch*launch

func launch_stretch(t: float) -> float:
	# Cover the widening gaps between scale centres as the dragon accelerates.
	return maxf(0, t - 8.2) * 0.16

func display(t: float) -> void:
	visible = t > 5.35 and t < 9.56
	if not visible:
		return
	var reveal := smoothstep(5.35, 6.12, t) * (1.0 - smoothstep(8.43, 9.16, t))
	var position_now := _path(t)
	head.position = position_now
	head.basis = Basis.looking_at((_path(t+0.01)-position_now).normalized(), Vector3.UP, true).scaled(Vector3.ONE*maxf(0.001,reveal))
	for i in SEGMENTS:
		var u := i/float(SEGMENTS)
		var time := t-u*1.45
		var at := _path(time)
		var width := 0.322 * (1.0-u*u) * reveal
		var along := Basis.looking_at((_path(time+0.01)-at).normalized(),Vector3.UP,true)
		scales.set_instance_transform(3*i,Transform3D(along.scaled_local(Vector3(width,width,0.24+launch_stretch(time))),at))
		scales.set_instance_color(3*i, JADE if i%4 else Color("1ac4a0"))
		scales.set_instance_transform(3*i+1,Transform3D(along.scaled_local(Vector3(width*0.65,width*0.54,0.21)),at-along.y*width*0.284))
		scales.set_instance_color(3*i+1,GOLD)
		scales.set_instance_transform(3*i+2,Transform3D((along * Basis(Vector3.RIGHT,-0.6)).scaled_local(Vector3(width*0.19,width*0.71,width*0.26)),at+along.y*width*0.53))
		scales.set_instance_color(3*i+2,MINT)
	var pulse := clampf((t-8.12)/0.86,0,1)
	ring.visible = pulse > 0 and pulse < 1
	ring.position.y = 0.068
	ring.scale = Vector3(4.9*pulse, 2.6*(1-pulse), 4.9*pulse)
	for i in sparks.instance_count:
		var amount := fposmod(sin(i*14.421)*142.37+t*0.72,1)
		var angle := i*2.4+t*2.0
		var at := Vector3(cos(angle),0,sin(angle))*(0.6+amount+3*pulse)
		at.y = 2.73*amount
		var size := (0.016+0.018*sin(pulse*PI))*sin(amount*PI)*reveal
		sparks.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(size,size*3,size)),at))
		sparks.set_instance_color(i, GOLD if i%3 else MINT)
