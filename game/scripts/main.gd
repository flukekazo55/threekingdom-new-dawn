extends Node3D

const ULTIMATE := preload("res://scenes/Ultimate.tscn")
const World = preload("res://scripts/world.gd")
const GuanYu = preload("res://scripts/guan_yu.gd")
const Interface = preload("res://scripts/hud.gd")
const SPEED := 4.0
const RUN_SPEED := 6.0
const MOVES := {
	"combo": &"Combo", "swing": &"Attack", "skill": &"Skill", "guard": &"Guard",
	"dodge": &"Dodge", "salute": &"Salute", "victory": &"Victory",
	"cheer_ready": &"Ready", "act_hurt": &"Hit", "act_tired": &"Defeat",
}
const LINES := [
	"เสบียงยังมาไม่ถึงหมู่บ้านเลย",
	"ช่วยไปดูรอยล้อเกวียนที่ทุ่งต้นอ้อทางเหนือทีนะ"
]

@onready var world: World = $World
@onready var player: CharacterBody3D = $Player
@onready var visual: GuanYu = $Player/Visual
@onready var rig: Node3D = $CameraRig
@onready var pitch: Node3D = $CameraRig/Pitch
@onready var arm: SpringArm3D = $CameraRig/Pitch/SpringArm3D
@onready var camera: Camera3D = $CameraRig/Pitch/SpringArm3D/Camera3D
@onready var hud: Interface = $Overlay/HUD

var film: Node3D
var page := -1
var accepted := false
var saw_cart := false
var last_line := ""
var move_finger := -1
var camera_finger := -1
var guard_finger := -1
var rotating := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	world.process_mode = Node.PROCESS_MODE_PAUSABLE
	arm.add_excluded_object(player.get_rid())
	hud.interact_requested.connect(interact)
	hud.menu_requested.connect(open_menu)
	hud.motion_requested.connect(_practice)
	hud.camera_reset.connect(reset_camera)
	hud.shadows_changed.connect(func(enabled: bool) -> void: $Sun.shadow_enabled = enabled)
	world.load_area(false)
	player.position = Vector3(0, 0, 5.5)
	_follow()
	_journal()

func _journal() -> void:
	var area := "ทุ่งต้นอ้อ" if world.field else "เมืองชิงหลิว"
	var task := "คุยกับผู้ดูแลคลังข้างบ่อน้ำ"
	if accepted:
		task = "ออกประตูเหนือไปทุ่งต้นอ้อ"
	if world.field:
		task = "ดูเกวียนข้างธงคราม" if accepted else "กลับไปคุยกับผู้ดูแลคลัง"
		if saw_cart:
			task = "กลับหมู่บ้านทางประตูใต้"
	elif accepted and saw_cart:
		task = "พบเกวียนแล้ว  ·  สำรวจหมู่บ้าน"
	var hint := "ลากเพื่อหมุนกล้อง" if hud.touch else "WASD เดิน · Shift วิ่ง · C คอมโบ · B อารมณ์"
	hud.update_journal(area, task, hint if last_line.is_empty() else last_line)

func nearby() -> bool:
	return not world.field and player.position.distance_to(World.KEEPER) <= 2.0

func interact() -> void:
	if get_tree().paused:
		return
	if not nearby():
		hud.show_objective()
		return
	if page == LINES.size() - 1:
		accepted = true
		_end_dialog()
		return
	_clear_input()
	if page == -1:
		visual.reset_pose()
		visual.perform(&"Salute")
		world.guest = player.position
		world.keeper.talking = true
	page += 1
	last_line = LINES[page]
	hud.show_line(last_line, page)

func _end_dialog() -> void:
	visual.reset_pose()
	world.keeper.talking = false
	page = -1
	hud.show_line("", -1)
	_journal()

func open_menu(title: String) -> void:
	_clear_input()
	get_tree().paused = not title.is_empty()
	hud.show_menu(title)

func _practice(clip: StringName) -> void:
	if page >= 0:
		return
	if get_tree().paused:
		open_menu("")
		visual.reset_pose()
	if clip == &"Movie":
		_play_movie()
	else:
		visual.perform(clip)
		if hud.EMOTIONS.has(clip) and (visual.action == clip or (clip == &"Ready" and visual.action == &"")):
			hud.show_emotion(clip)

func _play_movie() -> void:
	if film or page >= 0 or get_tree().paused:
		return
	_clear_input()
	film = ULTIMATE.instantiate()
	film.process_mode = Node.PROCESS_MODE_ALWAYS
	film.connect("finished", _end_movie, CONNECT_ONE_SHOT)
	get_tree().paused = true
	world.hide()
	player.hide()
	hud.hide()
	$Sun.hide()
	add_child(film)

func _end_movie() -> void:
	if not film:
		return
	film.hide()
	film.queue_free()
	film = null
	camera.make_current()
	world.show()
	player.show()
	hud.show()
	$Sun.show()
	_clear_input()
	get_tree().paused = false

func reset_camera() -> void:
	rig.rotation.y = 0
	pitch.rotation.x = deg_to_rad(-7)
	arm.spring_length = 3.8

func _rotate_camera(offset: Vector2) -> void:
	rig.rotation.y -= offset.x * 0.006
	pitch.rotation.x = clampf(pitch.rotation.x - offset.y * 0.004, deg_to_rad(-48), deg_to_rad(5))

func _clear_input() -> void:
	move_finger = -1
	camera_finger = -1
	guard_finger = -1
	rotating = false
	hud.stick = Vector2.ZERO
	hud.queue_redraw()
	player.velocity = Vector3.ZERO
	for action: String in ["move_up", "move_down", "move_left", "move_right", "guard", "sprint", "stroll"]:
		Input.action_release(action)

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and is_node_ready():
		_clear_input()

func _input(event: InputEvent) -> void:
	if film:
		return
	if event.is_action_pressed("cinematic"):
		_play_movie()
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("training") and page < 0:
		open_menu("" if get_tree().paused else "ฝึกง้าว")
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("pause_game"):
		if page >= 0:
			_end_dialog()
		else:
			open_menu("" if get_tree().paused else "หยุดเกม")
		get_viewport().set_input_as_handled()
		return
	if get_tree().paused:
		return
	# A touch already fires on contact. Ignore the matching synthetic mouse click.
	if event is InputEventMouseButton and event.device == InputEvent.DEVICE_ID_EMULATION:
		if hud.motion_at(event.position) != &"":
			get_viewport().set_input_as_handled()
			return
	if event.is_action_pressed("emotions") and page < 0:
		hud.toggle_emotions()
		get_viewport().set_input_as_handled()
		return
	if page < 0:
		for key: String in MOVES:
			if event.is_action_pressed(key):
				_practice(MOVES[key])
				get_viewport().set_input_as_handled()
				return
	if event.is_action_pressed("interact"):
		interact()
		get_viewport().set_input_as_handled()
	elif event is InputEventScreenTouch:
		hud.enable_touch()
		if _touch(event):
			get_viewport().set_input_as_handled()
	elif event is InputEventScreenDrag and event.index == move_finger:
		_stick(event.position)
		get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT and not event.pressed:
		rotating = false
	elif event.is_action_pressed("reset_camera"):
		reset_camera()

func _touch(event: InputEventScreenTouch) -> bool:
	if not event.pressed or event.canceled:
		if event.index == move_finger:
			move_finger = -1
			hud.stick = Vector2.ZERO
			hud.queue_redraw()
			return true
		if event.index == guard_finger:
			guard_finger = -1
			Input.action_release("guard")
			return true
		if event.index == camera_finger:
			camera_finger = -1
		return false
	if hud.talk_visible() and event.position.distance_to(hud.action_center) <= hud.ACTION_RADIUS:
		interact()
		return true
	var clip := hud.motion_at(event.position)
	if clip == hud.toggle.id:
		hud.toggle_emotions()
		return true
	if clip != &"":
		if clip == &"Guard":
			guard_finger = event.index
			Input.action_press("guard")
		_practice(clip)
		return true
	if page == -1 and move_finger < 0 and event.position.distance_to(hud.pad_center) <= hud.PAD_RADIUS:
		move_finger = event.index
		_stick(event.position)
		return true
	return false

func _stick(at: Vector2) -> void:
	hud.stick = ((at - hud.pad_center) / 61.0).limit_length()
	if hud.stick.length() < 0.17:
		hud.stick = Vector2.ZERO
	hud.queue_redraw()

func _unhandled_input(event: InputEvent) -> void:
	if get_tree().paused or page >= 0:
		return
	if event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_LEFT:
				if event.device != InputEvent.DEVICE_ID_EMULATION:
					visual.perform(&"Attack")
			MOUSE_BUTTON_RIGHT:
				rotating = true
			MOUSE_BUTTON_WHEEL_UP:
				arm.spring_length = maxf(3.2, arm.spring_length - 0.4)
			MOUSE_BUTTON_WHEEL_DOWN:
				arm.spring_length = minf(7, arm.spring_length + 0.4)
	elif event is InputEventMouseMotion and rotating:
		_rotate_camera(event.relative)
	elif event is InputEventScreenTouch and event.pressed and camera_finger == -1:
		camera_finger = event.index
	elif event is InputEventScreenDrag and event.index == camera_finger:
		_rotate_camera(event.relative)

func _physics_process(delta: float) -> void:
	if get_tree().paused:
		return
	var input_dir := Vector2.ZERO
	if page < 0 and visual.action == &"":
		input_dir = (Input.get_vector("move_left", "move_right", "move_up", "move_down") + hud.stick).limit_length()
	var running := Input.is_action_pressed("sprint") or hud.stick.length() >= 0.97
	var direction := rig.basis * Vector3(input_dir.x, 0, input_dir.y)
	var pace := RUN_SPEED if running else SPEED
	if Input.is_action_pressed("stroll"):
		pace = 1.1
		running = false
	player.velocity = direction * pace + visual.dodge_velocity()
	player.velocity.y = -1.0
	if direction.length_squared() > 0:
		visual.rotation.y = atan2(direction.x, direction.z)
	var before := player.position
	player.move_and_slide()
	var travel := player.position - before
	visual.animate(delta, Vector2(travel.x, travel.z).length(), running, Input.is_action_pressed("guard"))
	if world.at_gate(player.position):
		world.load_area(not world.field)
		visual.reset_pose()
		player.position = Vector3(0, 0, 7.1 if world.field else -7.1)
		_journal()
	elif world.field and accepted and not saw_cart and player.position.distance_to(World.CART) < 2.4:
		saw_cart = true
		last_line = "พบเกวียนเสบียงล้มอยู่ข้างธงคราม"
		_journal()
		hud.show_objective()
	_follow()

func _follow() -> void:
	rig.position = player.position + Vector3.UP * 0.95
	hud.sync(world.field, player.position, rig.rotation.y, camera, World.KEEPER + Vector3.UP * 1.56, nearby())
	hud.track_hero(camera.unproject_position(player.position + Vector3.UP * 1.62), visual.action)
