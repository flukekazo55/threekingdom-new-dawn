extends SceneTree

const Main = preload("res://scripts/main.gd")
const Hero = preload("res://scripts/guan_yu.gd")
const SCENE := preload("res://scenes/Main.tscn")

var game: Main
var hero: Hero
var count := 0
var failures := 0

func _initialize() -> void:
	_run.call_deferred()

func _check(ok: bool, message: String) -> void:
	count += 1
	if not ok:
		failures += 1
		push_error(message)

func _frames(n: int) -> void:
	for i in n:
		await physics_frame

func _press(action: StringName) -> void:
	var event := InputEventAction.new()
	event.action = action
	event.pressed = true
	root.push_input(event)
	event.pressed = false
	root.push_input(event)

func _touch(index: int, point: Vector2, pressed: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = index
	event.position = point
	event.pressed = pressed
	root.push_input(event)

func _check_skin() -> void:
	var skeleton := hero.skeleton
	var pole := skeleton.find_bone("pole")
	var left := skeleton.find_bone("hand.L")
	var right := skeleton.find_bone("hand.R")
	var tassel := skeleton.find_bone("tassel")
	var feet := [skeleton.find_bone("foot.L"), skeleton.find_bone("foot.R")]
	_check(skeleton.get_bone_parent(left) == pole and skeleton.get_bone_parent(right) == pole, "Both grips follow the pole")
	_check(skeleton.get_node("GreenDragon").get_parent() == skeleton, "Guandao uses the player skeleton")
	_check(tassel >= 0 and skeleton.get_bone_parent(tassel) == pole, "Tassel is attached to the guandao")
	var clips := hero.animator.get_animation_list()
	_check(clips.size() == 15, "Fifteen motions in the Web asset")
	var worst_grip := 0.0
	var lowest_tassel := INF
	var worst_anchor := 0.0
	var lowest := INF
	for clip in clips:
		hero.animator.play(clip, 0.0)
		var duration := hero.animator.get_animation(clip).length
		var first := Vector3.ZERO
		var spread := 0.0
		for i in ceili(duration * 30):
			hero.animator.seek(i / 30.0, true)
			var pivot := skeleton.get_bone_global_pose(pole)
			var a := skeleton.get_bone_global_pose(left).origin
			var b := skeleton.get_bone_global_pose(right).origin
			worst_grip = maxf(worst_grip, absf(a.distance_to(b) - 0.404))
			worst_grip = maxf(worst_grip, ((a + b) / 2.0).distance_to(pivot.origin))
			var tip := skeleton.get_bone_global_pose(hero.edge).origin
			var knot := skeleton.get_bone_global_pose(tassel).origin
			var collar := pivot.origin + (a - b).normalized() * 0.358
			worst_anchor = maxf(worst_anchor, absf(knot.distance_to(collar) - 0.135))
			lowest_tassel = minf(lowest_tassel, knot.y - 0.171)
			var spike := pivot.origin + (b - a).normalized() * 0.677
			lowest = minf(lowest, minf(spike.y, tip.y))
			for foot: int in feet:
				lowest = minf(lowest, skeleton.get_bone_global_pose(foot).origin.y - 0.063)
			if i == 0:
				first = tip
			spread = maxf(spread, first.distance_to(tip))
		_check(duration > 0.3 and spread > 0.015, "Moving blade in " + clip)
	_check(worst_grip < 0.003, "Wrist alignment across all clips")
	_check(worst_anchor < 0.003, "Tassel knot stays at the dragon's jaw")
	_check(lowest_tassel >= 0.0, "Tassel clears the floor when the pole is lowered")
	_check(lowest >= -0.003, "Boots and ends of the pole stay above ground")
	print("Rig sample: grip error ", worst_grip, " m, lowest point ", lowest, " m")
	hero.reset_pose()

func _run() -> void:
	game = SCENE.instantiate()
	root.add_child(game)
	await _frames(4)
	hero = game.visual
	_check_skin()
	await _frames(12)
	_check(hero.animator.current_animation == "Idle", "Starts idle")
	Input.action_press("move_up")
	await _frames(10)
	_check(hero.animator.current_animation == "Walk", "Walk")
	Input.action_press("stroll")
	await _frames(25)
	_check(hero.animator.current_animation == "Stroll", "Slow planted steps")
	Input.action_release("stroll")
	Input.action_press("sprint")
	await _frames(7)
	_check(hero.animator.current_animation == "Run", "Sprint")
	Input.action_release("sprint")
	Input.action_release("move_up")
	await _frames(3)
	for i in 4:
		_press(&"swing")
	var played: Array[StringName] = []
	var had_trail := false
	for i in 180:
		if hero.action != &"" and not hero.action in played:
			played.append(hero.action)
		if hero.trail.get_surface_count() > 0:
			had_trail = true
		await physics_frame
	_check(played == Hero.COMBO, "Three attacks in order, capped queue")
	_check(had_trail and hero.trail.get_surface_count() == 0, "Trail appears and fades")
	_check(hero.animator.current_animation == "Ready", "Ready after combo")
	_press(&"combo")
	await _frames(32)
	_check(hero.action == &"ReturnSlash", "Skip recovery to countercut")
	await _frames(32)
	_check(hero.action == &"Cleave" and hero.queued == 0, "Cleave queued once")
	await _frames(68)
	_check(hero.action == &"" and hero.trail.get_surface_count() == 0, "Combo gives control back")
	_press(&"skill")
	await _frames(42)
	_check(hero.action == &"Skill" and hero.trail.get_surface_count() > 0, "Skill swings the actual blade")
	game.open_menu("สถานะ")
	var time := hero.animator.current_animation_position
	await _frames(6)
	_check(hero.animator.current_animation_position == time, "Menu freezes the pose")
	game.open_menu("")
	await _frames(64)
	_press(&"guard")
	Input.action_press("guard")
	await _frames(85)
	_check(hero.action == &"Guard", "Hold guard")
	Input.action_release("guard")
	await _frames(44)
	_check(hero.action == &"", "Release guard")
	game.player.position = Vector3(0, 0, 8.85)
	hero.rotation.y = 0
	_press(&"dodge")
	await _frames(50)
	_check(game.player.position.z > 9.3 and game.player.position.z < 9.73, "Dodge respects fence")
	for clip: StringName in [&"Hit", &"Defeat", &"Victory", &"Salute"]:
		_press(&"training")
		_check(paused and game.hud.moves.visible, "Practice menu")
		var slot := game.hud.TRAINING.keys().find(clip)
		game.hud.moves.get_child(slot).pressed.emit()
		_check(not paused and hero.action == clip, "Practice " + clip)
		await _frames(168)
		_check(hero.action == &"", "Control returns after " + clip)
	game.player.position = Vector3(0, 0, 2)
	game.interact()
	_press(&"skill")
	_check(hero.action == &"Salute" and game.page == 0, "Dialogue blocks combat input")
	_press(&"pause_game")
	_check(hero.action == &"" and game.page < 0, "Cancel dialogue cleanly")
	game.hud.enable_touch()
	await process_frame
	var stick := game.hud.pad_center + Vector2.UP * 54
	var swing: Button = game.hud.touch_moves.get_child(0)
	var strike := swing.get_global_rect().get_center()
	_touch(2, stick, true)
	_touch(5, strike, true)
	_check(hero.action == &"Attack" and game.move_finger == 2, "Second finger attacks while moving")
	_touch(5, strike, false)
	_check(game.move_finger == 2 and hero.queued == 0, "Lifting the attack finger does not repeat")
	_touch(2, stick, false)
	_check(game.move_finger == -1 and game.hud.stick == Vector2.ZERO, "Stick releases during the swing")
	var start := game.player.position
	var crowd := game.world.street.people
	_check(crowd.size() == 7, "Three vendors and four pedestrians")
	var initial := crowd[3].position
	await _frames(130)
	_check(crowd[3].position.distance_to(initial) > 0.3, "Pedestrian follows the lane")
	_press(&"cinematic")
	await _frames(15)
	_check(paused and game.film != null and not game.hud.visible, "Cinematic takes over")
	_check(game.film.get_node("Score").playing, "Score starts with film")
	var parked := crowd[3].position
	await _frames(20)
	_check(crowd[3].position == parked, "Street freezes during the movie")
	_press(&"pause_game")
	await _frames(2)
	_check(not paused and game.film == null and game.camera.current and game.hud.visible, "Skip restores play")
	_check(start.distance_to(game.player.position) < 0.01, "Skip preserves player position")
	_press(&"training")
	game.hud.moves.get_child(game.hud.TRAINING.keys().find(&"Movie")).pressed.emit()
	await _frames(430)
	_check(game.film != null and game.film.get_node("Hero").action == &"Skill", "Ultimate in progress")
	await _frames(320)
	_check(not paused and game.film == null and game.camera.current and game.world.visible, "Natural completion")
	_press(&"swing")
	_check(hero.action == &"Attack", "Input after cutscene")
	print("Guan Yu: %d checks, %d failures" % [count,failures])
	game.queue_free()
	await process_frame
	# With --fixed-fps the audio mixer runs on wall time while the scene can
	# advance several seconds before the next buffer drains.
	OS.delay_msec(120)
	await process_frame
	quit(1 if failures else 0)
