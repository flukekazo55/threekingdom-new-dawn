extends Node3D

# One skinned character. Residents and bandits share the skeleton and cloth shader.
const TOWN := preload("res://assets/townsfolk/townsfolk.glb")
const Face := preload("res://scripts/face.gd")
const CLOTH := preload("res://shaders/townsfolk.gdshader")
const Drape := preload("res://scripts/drape.gd")
# Ground covered by one Walk loop, as authored in art/motions.py.
const STRIDE := 0.8
const LOOPS := ["Idle", "Walk", "Talk", "Run", "Block", "Ride", "RideCharge", "Stance", "Prowl"]

var cast := TOWN
var person := "Keeper"
var talking := false
var animator: AnimationPlayer
var body: MeshInstance3D
var fabric := ShaderMaterial.new()
var clip := ""
var drape: Drape
var bones: Skeleton3D
var face: Face

func _ready() -> void:
	var model := cast.instantiate()
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D"):
		if mesh.name == person:
			body = mesh
		else:
			mesh.free()
	add_child(model)
	fabric.shader = CLOTH
	fabric.set_shader_parameter("pattern", (body.mesh.surface_get_material(0) as BaseMaterial3D).albedo_texture)
	body.material_override = fabric
	body.extra_cull_margin = 0.5
	animator = model.get_node("AnimationPlayer")
	animator.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for title in animator.get_animation_list():
		if title.get_slice("_", 1) in LOOPS:
			animator.get_animation(title).loop_mode = Animation.LOOP_LINEAR
	bones = model.find_children("*", "Skeleton3D")[0]
	drape = Drape.new(bones, fabric)
	# A horse keeps a straight face.
	if bones.find_bone("jaw") >= 0:
		face = Face.new(bones, person)
		animator.mixer_applied.connect(face.show)
	animate(0.0, 0.0)

func act(next: String, blend := 0.2) -> void:
	if next != clip:
		clip = next
		animator.play(person + "_" + clip, blend)

func blow(delta: float) -> void:
	drape.blow(delta)
	if face:
		face.live(delta, clip)

func animate(delta: float, distance: float) -> void:
	blow(delta)
	act("Walk" if distance > 0.0001 else "Talk" if talking else "Idle")
	# Steps follow the ground covered, so planted feet do not slide.
	animator.advance(distance / (STRIDE * scale.x) * animator.current_animation_length if clip == "Walk" else delta)
