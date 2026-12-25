extends SceneTree

const Main = preload("res://scripts/main.gd")
const Save = preload("res://scripts/save.gd")
const World = preload("res://scripts/world.gd")
const SCENE := preload("res://scenes/Main.tscn")

var game: Main
var failures := 0
var count := 0

func _initialize() -> void:
	# Never the player's own save.
	Save.path = "user://test_exploration.json"
	for end: String in ["", ".bak", ".new", ".broken"]:
		DirAccess.remove_absolute(Save.path + end)
	_run.call_deferred()

func _check(ok: bool, description: String) -> void:
	count += 1
	if not ok:
		failures += 1
		push_error(description)

func _frames(ticks: int) -> void:
	for tick in ticks:
		await physics_frame

func _walk(action: String, ticks: int) -> void:
	Input.action_press(action)
	await _frames(ticks)
	Input.action_release(action)
	await _frames(2)

func _key(code: Key) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.keycode = code
	event.pressed = true
	root.push_input(event)
	event.pressed = false
	root.push_input(event)

func _click(button: MouseButton) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = button
	event.position = Vector2(640, 300)
	event.pressed = true
	root.push_input(event)
	event.pressed = false
	root.push_input(event)

# The mouse turns the view by itself, its buttons strike, and R and Q took over from U and L.
func _check_mouse() -> void:
	var hero := game.visual
	var move := InputEventMouseMotion.new()
	move.position = Vector2(640, 300)
	move.relative = Vector2(100, 40)
	root.push_input(move)
	_check(game.rig.rotation.y < -0.2 and game.pitch.rotation.x < deg_to_rad(-7), "Moving the mouse turns the view")
	game.reset_camera()
	move.device = InputEvent.DEVICE_ID_EMULATION
	root.push_input(move)
	_check(is_zero_approx(game.rig.rotation.y), "A finger's imitation mouse does not")
	move.device = 0
	for pair: Array in [[MOUSE_BUTTON_LEFT, &"Attack"], [MOUSE_BUTTON_RIGHT, &"Skill"]]:
		hero.reset_pose()
		_click(pair[0])
		_check(hero.action == pair[1], "Mouse button gives %s" % pair[1])
	hero.reset_pose()
	_key(KEY_TAB)
	root.push_input(move)
	_check(game.loose and is_zero_approx(game.rig.rotation.y), "Tab sets the cursor loose")
	_click(MOUSE_BUTTON_LEFT)
	_check(not game.loose and hero.action == &"", "The first click only takes the view back")
	for pair: Array in [[KEY_Q, "guard"], [KEY_R, "cinematic"]]:
		var event := InputEventKey.new()
		event.physical_keycode = pair[0]
		_check(event.is_action(pair[1]), "Key for " + pair[1])
	_key(KEY_R)
	_check(game.film != null, "R plays the special")
	game._back(true)
	await _frames(2)
	_check(game.film == null and not paused, "Losing the mouse skips the film")
	OS.delay_msec(210)
	_key(KEY_ESCAPE)
	_check(paused and game.hud.pages.is_visible_in_tree(), "Esc leads to every page")
	game._back(true)
	_check(paused, "One Esc counts once")
	OS.delay_msec(210)
	_key(KEY_ESCAPE)
	hero.reset_pose()

func _finger(index: int, at: Vector2, pressed: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = index
	event.position = at
	event.pressed = pressed
	root.push_input(event)

# Raised ground must stay out of reach, and hanging pieces must hold still where they are fixed.
func _check_scenery() -> void:
	var level := true
	for x in range(-13, 14):
		for z in range(-9, 10):
			if game.world.area != World.VILLAGE or Vector2((x - 7.4) / 4.25, (z - 1.0) / 3.4).length() > 1.0:
				level = level and is_zero_approx(game.world.height(x, z))
	_check(level, "Walkable ground is level")
	var clear := true
	for x in range(-20, 21, 2):
		for z in range(-16, 17, 2):
			clear = clear and is_zero_approx(game.world.woods(x, z))
	var land: World = game.world
	var gap := 0.0
	for i in range(0, land.lines.size(), 7):
		for j in range(0, land.lines.size(), 7):
			gap = maxf(gap, absf(land.surface(land.lines[i], land.lines[j]) - land.height(land.lines[i], land.lines[j]) + 0.024))
	_check(gap < 0.001, "Outdoor pieces stand on the land as drawn")
	_check(clear, "No trees where the camera swings past the fences")
	for side: int in World.ROADS[game.world.area]:
		var smooth := true
		for z in range(10, 60, 2):
			smooth = smooth and absf(game.world.height(game.world.bend(side * z), side * z)) < 0.05 and is_zero_approx(game.world.woods(game.world.bend(side * z), side * z))
		_check(smooth, "The road beyond the gate stays level and clear")
	_check(game.world.height(3.2, 1.0) < 0.01 and game.world.height(3.3, -1.8) < 0.01, "The mound starts behind its fence")
	var pieces := game.world.art.meshes
	for piece: String in ["Lantern", "BannerTeal", "BannerBlue", "Noren", "StallBuns", "Camphor", "Willow", "Reed", "Grass", "BannerYellow", "CampGate"]:
		var arrays: Array = pieces[piece].surface_get_arrays(0)
		var free := 0.0
		for wind: Vector2 in arrays[Mesh.ARRAY_TEX_UV2]:
			free = maxf(free, fposmod(wind.y, 1.0) if wind.y >= 0.99 else 0.0)
		_check(free > 0.3, "%s moves in the wind" % piece)
	for piece: String in ["BannerTeal", "Reed", "Camphor"]:
		var arrays: Array = pieces[piece].surface_get_arrays(0)
		for i in arrays[Mesh.ARRAY_VERTEX].size():
			if arrays[Mesh.ARRAY_VERTEX][i].y < 0.02:
				if fposmod(arrays[Mesh.ARRAY_TEX_UV2][i].y + 0.004, 1.0) > 0.03:
					_check(false, "%s stays rooted" % piece)
					break

func _run() -> void:
	game = SCENE.instantiate()
	root.add_child(game)
	await _frames(4)
	var player := game.player
	var hud := game.hud
	var start := player.position
	_check(start.distance_to(Vector3(0, 0, 5.5)) < 0.002, "Spawn")
	_check(game.visual.rotation.y == 0 and game.camera.current, "Face the camera")
	_key(KEY_E)
	_check(game.page == -1, "No interaction out of range")
	Input.action_press("move_up")
	await _walk("move_right", 12)
	Input.action_release("move_up")
	_check(player.position.distance_to(start) < 1.03, "No diagonal speed bonus")
	game.rig.rotation.y = PI / 2
	var before := player.position
	await _walk("move_up", 10)
	_check(player.position.x < before.x - 0.5 and absf(player.position.z - before.z) < 0.01, "Camera relative W")
	_key(KEY_X)
	_check(is_zero_approx(game.rig.rotation.y), "Reset camera")
	await _check_mouse()
	for pair: Array in [["move_up", Vector3.FORWARD], ["move_left", Vector3.LEFT], ["move_down", Vector3.BACK], ["move_right", Vector3.RIGHT]]:
		game.visual.reset_pose()
		player.position = Vector3(0, 0.01, 4.6)
		await _frames(2)
		var from := player.position
		Input.action_press(pair[0])
		_key(KEY_SPACE)
		Input.action_release(pair[0])
		await _frames(45)
		var gone := (player.position - from) * Vector3(1, 0, 1)
		_check(gone.length() > 1.7 and gone.length() < 2.5 and gone.normalized().dot(pair[1]) > 0.98, "Roll follows %s: %s" % [pair[0], gone])
	game.visual.reset_pose()
	player.position = start
	await _walk("move_up", 54)
	var before_talk := player.position
	_check(game.nearby() and hud.prompt.visible, "Walk into 2 m range")
	var flasks := game.battle.potions
	game.battle.hp = 50
	_key(KEY_E)
	_check(game.page == 0 and hud.dialog.visible, "One press, one page")
	_check(game.battle.potions == flasks and game.battle.hp == 50, "E beside the keeper talks and drinks nothing")
	game._end_dialog()
	player.position = Vector3(0, 0, 5.5)
	_key(KEY_E)
	_check(game.page == -1 and game.battle.potions == flasks - 1 and game.battle.hp > 50, "E elsewhere drinks a potion")
	game.battle.potions = flasks
	game.battle.hp = game.battle.max_hp()
	player.position = before_talk
	_key(KEY_E)
	before = player.position
	await _walk("move_down", 6)
	_check(player.position.distance_to(before) < 0.005, "Pause walking while reading")
	_key(KEY_ESCAPE)
	_check(game.page == -1 and game.story == Main.TALK, "Cancel dialogue")
	_key(KEY_E)
	_key(KEY_E)
	_check(game.page == 1 and game.story == Main.TALK, "Second line")
	_key(KEY_E)
	_check(game.page == -1 and game.story == Main.CART, "Accept request")
	var pad := hud.pad_center + Vector2.UP * 61
	_finger(1, pad, true)
	_check(game.move_finger == 1 and hud.stick.y == -1, "Stick held")
	_finger(2, hud.action_center, true)
	_check(game.page == 0, "Second finger talks")
	_finger(2, hud.action_center, false)
	_finger(1, pad, false)
	_key(KEY_ESCAPE)
	_finger(3, pad, true)
	game.notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	_check(game.move_finger == -1 and hud.stick == Vector2.ZERO, "Clear touch on focus loss")
	_key(KEY_ESCAPE)
	_check(paused and hud.shade.visible, "Pause")
	_key(KEY_ESCAPE)
	_check(not paused and not hud.shade.visible, "Resume")
	# The number and sparks of the potion must be gone before counting.
	await _frames(120)
	var population := game.world.get_child_count()
	_check_scenery()
	for i in 3:
		player.position = Vector3(0, 0.01, -8.2)
		await _walk("move_up", 10)
		_check(game.world.area == World.FIELD and player.position.z < 7.2 and player.position.z > 6, "Leave village")
		await _frames(8)
		_check(game.world.area == World.FIELD, "No automatic re-entry")
		if i == 0:
			_check_scenery()
			await _walk("move_up", 94)
			_check(game.story == Main.BANDITS and hud.objective.contains("โจร"), "Find the supply cart")
			await _walk("move_down", 94)
		await _walk("move_down", 34)
		_check(not game.world.area == World.FIELD and player.position.z > -7.2, "Return to village")
		_check(game.world.get_child_count() == population and game.player == player and game.hud == hud, "Reuse player and HUD")
	_check(game.story == Main.BANDITS and hud.objective.contains("โจร"), "Keep discovery across trips")
	player.position = Vector3(-6.3, 0.01, 0.66)
	await _walk("move_up", 25)
	_check(player.position.z > -0.11, "Tea house collision")
	player.position = Vector3(-2.98, 0.01, 2.71)
	await _walk("move_up", 21)
	_check(player.position.z > 2.09, "Well collision")
	player.position = Vector3(1.98, 0.01, 0.0)
	await _walk("move_right", 22)
	_check(player.position.x < 2.57, "Fence collision")
	player.position = Vector3(0, 0.01, 8.16)
	await _walk("move_down", 40)
	_check(player.position.z < 9.72, "World boundary")
	game.open_menu("ตั้งค่า")
	hud.credits_button.pressed.emit()
	_check(hud.credits.visible and ["SIL OPEN FONT LICENSE", "Juhani Junkala", "FreeType", "Mozilla Public License"].all(func(part: String) -> bool: return hud.credits.text.contains(part)), "Bundled credits")
	game.open_menu("")
	print("P1: %d checks, %d failures" % [count, failures])
	game.queue_free()
	await process_frame
	OS.delay_msec(120)
	await process_frame
	quit(1 if failures else 0)
