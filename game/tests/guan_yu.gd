extends SceneTree

const Main = preload("res://scripts/main.gd")
const Save = preload("res://scripts/save.gd")
const Hero = preload("res://scripts/guan_yu.gd")
const Heroes = preload("res://scripts/heroes.gd")
const SCENE := preload("res://scenes/Main.tscn")

var game: Main
var hero: Hero
var count := 0
var failures := 0

func _initialize() -> void:
	# Never the player's own save.
	Save.path = "user://test_guan_yu.json"
	for end: String in ["", ".bak", ".new", ".broken"]:
		DirAccess.remove_absolute(Save.path + end)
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

func _check_dragon(dragon: Node3D) -> void:
	var bones: Skeleton3D = dragon.skeleton
	var worst := 0.0
	for t: float in [6.95, 7.4, 7.9, 8.4]:
		dragon.display(t)
		for i in range(1, 41):
			var a := bones.get_bone_pose(bones.find_bone("spine_%02d" % (i-1))).origin
			var b := bones.get_bone_pose(bones.find_bone("spine_%02d" % i)).origin
			worst = maxf(worst, absf(a.distance_to(b) - 0.12))
	_check(dragon.visible and worst < 0.012, "Dragon body stays whole along the flight path")
	for leg: String in dragon.LEGS:
		_check(bones.find_bone(leg) >= 0, "Dragon has " + leg)

# The weapon by name, its tip and its butt, both measured along the pole from between the hands.
func _check_skin(weapon: String, point: Vector3, butt: float, moves: int) -> void:
	var skeleton := hero.skeleton
	var pole := skeleton.find_bone("pole")
	var left := skeleton.find_bone("hand.L")
	var right := skeleton.find_bone("hand.R")
	var cape := skeleton.find_bone("cape")
	_check(hero.edge >= 0 and hero.heel >= 0, "Trail sockets")
	_check(cape >= 0 and skeleton.get_bone_parent(cape) == skeleton.find_bone("spine"), "Cloak attached at the shoulders")
	var feet := [skeleton.find_bone("foot.L"), skeleton.find_bone("foot.R")]
	_check(skeleton.get_bone_parent(left) == pole and skeleton.get_bone_parent(right) == pole, "Both grips follow the pole")
	_check(skeleton.has_node(weapon), weapon + " uses the player skeleton")
	hero.reset_pose()
	var right_grip := skeleton.get_bone_global_pose(pole).affine_inverse() * skeleton.get_bone_global_pose(right).origin
	var clips := hero.animator.get_animation_list()
	_check(clips.size() == moves, "%d motions in the Web asset" % moves)
	var worst_grip := 0.0
	var worst_edge := 0.0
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
			# Zhang Fei lets go with his right hand to shout.
			if weapon == "SerpentSpear" and clip == "Roar":
				b = pivot * right_grip
			worst_grip = maxf(worst_grip, absf(a.distance_to(b) - 0.404))
			worst_grip = maxf(worst_grip, ((a + b) / 2.0).distance_to(pivot.origin))
			var tip := skeleton.get_bone_global_pose(hero.edge).origin
			var expected_tip := pivot * point
			worst_edge = maxf(worst_edge, tip.distance_to(expected_tip))
			var spike := pivot.origin + (b - a).normalized() * butt
			lowest = minf(lowest, minf(spike.y, tip.y))
			for foot: int in feet:
				# Boots leave the ground sole up in the roll.
				lowest = minf(lowest, skeleton.get_bone_global_pose(foot).origin.y - (0.0 if clip == "Dodge" else 0.063))
			if i == 0:
				first = tip
			spread = maxf(spread, first.distance_to(tip))
		_check(duration > 0.3 and spread > 0.015, "Moving blade in " + clip)
	hero.animator.play("Dodge", 0.0)
	var over := 0
	var bones := [skeleton.find_bone("head"), skeleton.find_bone("pelvis")]
	for i in 20:
		hero.animator.seek(i / 30.0, true)
		if skeleton.get_bone_global_pose(bones[0]).origin.y < skeleton.get_bone_global_pose(bones[1]).origin.y - 0.1:
			over += 1
	_check(over >= 5, "The dodge rolls head over heels: %d frames" % over)
	_check(worst_grip < 0.003, "Wrist alignment across all clips")
	_check(worst_edge < 0.003, "Trail follows the new crescent tip")
	_check(lowest >= -0.003, "Boots and ends of the pole stay above ground")
	print("Rig sample: grip error ", worst_grip, " m, lowest point ", lowest, " m")
	hero.reset_pose()

func _menu_move(clip: StringName) -> Button:
	return game.hud.moves.find_child(clip, true, false)

func _tap(button: Button) -> void:
	var at := button.get_global_rect().get_center()
	_touch(7, at, true)
	_touch(7, at, false)

func _check_controls() -> void:
	var hud := game.hud
	for clip: StringName in hud.EMOTIONS:
		hero.reset_pose()
		_tap(hud.toggle)
		_check(hud.tray.visible and not hud.toolbar.visible, "Emotion tray opens")
		await process_frame
		_tap(hud.emotions[clip])
		_check(hero.action == clip or (clip == &"Ready" and hero.ready_time > 0), "Emotion " + clip)
		await _frames(2)
		_check(hud.balloon.visible and hud.balloon.id == clip and not hud.tray.visible, "Balloon " + clip)
	_tap(hud.pads[&"Attack"])
	await _frames(2)
	_check(hero.action == &"Attack" and not hud.balloon.visible, "Attack interrupts an emotion")
	hero.reset_pose()
	var guard := hud.pads[&"Guard"].get_global_rect().get_center()
	_touch(4, guard, true)
	await _frames(85)
	_check(hero.action == &"Guard" and hud.pads[&"Guard"].lit, "Guard holds under the finger")
	_touch(4, guard, false)
	await _frames(44)
	_check(hero.action == &"" and not Input.is_action_pressed("guard"), "Guard releases with the finger")
	_tap(hud.pads[&"Movie"])
	_check(game.film != null, "Ultimate button plays the film")
	_press(&"pause_game")
	await _frames(2)

# Everybody else's clothes: they stir at rest, trail a runner, lag in a turn and stay close in a roll.
func _check_drape() -> void:
	var person: Node3D = game.world.keeper
	var drape: RefCounted = preload("res://scripts/drape.gd").new(person.bones, person.fabric)
	var home := person.transform
	var phase: float = drape.phase
	for i in 60:
		drape.blow(1.0 / 60.0)
	var still: Vector3 = person.fabric.get_shader_parameter("drift")
	_check(drape.phase != phase and still.length() > 0.005 and still.length() < 0.25, "Clothes stir in the breeze at rest")
	for i in 60:
		person.translate_object_local(Vector3(0, 0, 0.09))
		drape.blow(1.0 / 60.0)
	_check(person.fabric.get_shader_parameter("drift").z < -0.2, "Clothes trail behind a runner")
	drape.blow(1.0 / 60.0, true)
	_check(person.fabric.get_shader_parameter("drift").length() < 0.1 and person.fabric.get_shader_parameter("twist") == 0.0, "Clothes stay close in a roll")
	person.transform = home
	for i in 90:
		drape.blow(1.0 / 60.0)
	for i in 8:
		person.rotate_y(0.15)
		drape.blow(1.0 / 60.0)
	_check(absf(person.fabric.get_shader_parameter("twist")) > 0.3, "Clothes lag behind a turn")
	person.transform = home

func _check_cloak() -> void:
	var fabric := hero.cloth[0]
	_check(hero.cloth.size() == 2 and hero.cloak.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV2] != null, "Cloak carries its flow map")
	var before := hero.wind_phase
	await _frames(20)
	_check(hero.wind_phase != before and fabric.get_shader_parameter("phase") == hero.wind_phase, "Breeze blows while idle")
	_press(&"guard")
	Input.action_press("guard")
	await _frames(60)
	before = hero.wind_phase
	await _frames(10)
	_check(hero.action == &"Guard" and hero.wind_phase != before, "Cloak keeps moving in a held guard")
	Input.action_release("guard")
	await _frames(60)
	Input.action_press("sprint")
	Input.action_press("move_up")
	var jump := 0.0
	var last := hero.pull.duplicate()
	var stream := 0.0
	for i in 150:
		if i == 45:
			var bone := hero.skeleton.get_bone_global_pose(hero.cape).basis
			stream = -(bone.inverse() * hero.pull[1]).z
			Input.action_release("move_up")
			Input.action_release("sprint")
			_press(&"combo")
		await physics_frame
		for k in 3:
			if i > 45:
				jump = maxf(jump, hero.pull[k].distance_to(last[k]))
			_check(hero.pull[k].is_finite() and hero.pull[k].length() < 0.6, "Cloak stays attached")
		last = hero.pull.duplicate()
	_check(stream > 0.2, "Cloak streams behind a run: %.2f" % stream)
	_check(jump < 0.2, "Cloak never snaps between combo cuts: %.2f" % jump)
	print("Cloak: stream %.2f m, largest step %.3f m" % [stream, jump])
	game.player.position = Vector3(0, 0, 5.5)
	hero.rotation.y = 0
	await _frames(60)

func _check_layout(touch: bool) -> void:
	var hud := game.hud
	var old := root.size
	hud.touch = touch
	hud._layout()
	for screen: Vector2i in [Vector2i(667, 375), Vector2i(844, 390), Vector2i(960, 540), Vector2i(1024, 768), Vector2i(1280, 720)]:
		root.size = screen
		await _frames(3)
		hud.show_objective()
		for open: bool in [false, true]:
			if hud.tray.visible != open:
				hud.toggle_emotions()
			await _frames(2)
			var boxes: Dictionary[String, Rect2] = {"quest": hud.quest.get_global_rect()}
			if hud.log_box.visible:
				boxes["log"] = hud.log_box.get_global_rect()
			if touch:
				boxes["talk"] = Rect2(hud.action_center - Vector2.ONE * 30, Vector2.ONE * 60)
				boxes["stick"] = Rect2(hud.pad_center - Vector2.ONE * 76, Vector2.ONE * 152)
			for button: Button in hud.pads.values() + hud.emotions.values() + [hud.toggle, hud.flask] + hud.toolbar.get_children():
				if button.is_visible_in_tree():
					boxes[button.text if button.text else button.caption] = button.get_global_rect()
			var names := boxes.keys()
			for i in names.size():
				var a := boxes[names[i]]
				_check(Rect2(Vector2.ZERO, screen).encloses(a) and minf(a.size.x, a.size.y) >= 44, "%s fits %s %s" % [names[i], screen, a])
				for j in range(i + 1, names.size()):
					var b := boxes[names[j]]
					# Round pads may share empty corners.
					var hit := a.intersects(b)
					if hit and is_equal_approx(a.size.x, a.size.y) and is_equal_approx(b.size.x, b.size.y):
						hit = a.get_center().distance_to(b.get_center()) < (a.size.x + b.size.x) / 2 - 0.5
					_check(not hit, "%s overlaps %s at %s" % [names[i], names[j], screen])
	hud.toggle_emotions()
	for screen: Vector2i in [Vector2i(667, 375), Vector2i(844, 340), Vector2i(1280, 720)]:
		root.size = screen
		await _frames(3)
		for page: String in ["ตั้งค่า", "สถานะ", "แผนที่", "ฝึกท่า", "เลือกขุนพล", "ร้านค้า"]:
			hud.show_shop(game.battle, "ทดสอบ")
			game.open_menu(page)
			await _frames(2)
			await process_frame
			var panel: Rect2 = hud.menu.get_parent().get_global_rect()
			_check(Rect2(Vector2.ZERO, screen).encloses(panel), "%s menu fits %s: %s" % [page, screen, panel])
		game.open_menu("")
	root.size = old
	await _frames(3)

func _run() -> void:
	game = SCENE.instantiate()
	root.add_child(game)
	await _frames(4)
	hero = game.visual
	_check_skin("GreenDragon", Vector3(1.156, 0.216, 0.0), 0.677, 15)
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
		_menu_move(clip).pressed.emit()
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
	var swing: Button = game.hud.pads[&"Attack"]
	var strike := swing.get_global_rect().get_center()
	_touch(2, stick, true)
	_touch(5, strike, true)
	_check(hero.action == &"Attack" and game.move_finger == 2, "Second finger attacks while moving")
	_touch(5, strike, false)
	_check(game.move_finger == 2 and hero.queued == 0, "Lifting the attack finger does not repeat")
	_touch(2, stick, false)
	_check(game.move_finger == -1 and game.hud.stick == Vector2.ZERO, "Stick releases during the swing")
	await _frames(60)
	await _check_controls()
	var was := game.hud.touch
	await _check_layout(false)
	await _check_layout(true)
	game.hud.touch = was
	game.hud._layout()
	var start := game.player.position
	var crowd := game.world.street.people
	_check(crowd.size() == 7, "Three vendors and four pedestrians")
	var initial := crowd[3].position
	await _frames(130)
	_check(crowd[3].position.distance_to(initial) > 0.3, "Pedestrian follows the lane")
	await _check_residents()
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
	_menu_move(&"Movie").pressed.emit()
	await _frames(430)
	_check(game.film != null and game.film.get_node("Hero").action == &"Skill", "Ultimate in progress")
	_check_dragon(game.film.spirit)
	await _frames(320)
	_check(not paused and game.film == null and game.camera.current and game.world.visible, "Natural completion")
	_press(&"swing")
	_check(hero.action == &"Attack", "Input after cutscene")
	await _frames(120)
	await _check_faces()
	_check_drape()
	await _check_cloak()
	await _check_zhang_fei()
	await _check_zhao_yun()
	print("Guan Yu: %d checks, %d failures" % [count,failures])
	game.queue_free()
	await process_frame
	# With --fixed-fps the audio mixer runs on wall time while the scene can
	# advance several seconds before the next buffer drains.
	OS.delay_msec(120)
	await process_frame
	quit(1 if failures else 0)

func _check_zhang_fei() -> void:
	var hud := game.hud
	var old := hero
	game.open_menu("สถานะ")
	_check(hud.swap.visible, "The status page leads to the generals")
	hud.swap.pressed.emit()
	_check(paused and hud.cast.visible and hud.cast.get_child_count() == 3 and hud.cast.get_child(0).chosen, "Three generals to choose from")
	game.world.area = game.World.FIELD
	hud.cast.get_child(1).pressed.emit()
	_check(game.visual == old and hud.who == Heroes.GUAN_YU, "No change of general away from the village")
	game.world.area = game.World.VILLAGE
	hud.cast.get_child(1).pressed.emit()
	await _frames(2)
	hero = game.visual
	_check(not paused and hero != old and not is_instance_valid(old) and game.battle.visual == hero, "Zhang Fei steps in")
	_check(game.player.find_children("*", "Skeleton3D", true, false).size() == 1, "Only one general stands there")
	_check(hud.stats.text.contains("เตียวหุย") and _menu_move(&"Skill").text == "ทวนพายุหมุน" and hud.goods["blade"].caption == "ลับคมทวน", "Names follow the general")
	_check_skin("SerpentSpear", Vector3(1.5, 0.1, 0.0), 0.8, 16)
	var stirred := hero.drape.phase
	_press(&"combo")
	var played: Array[StringName] = []
	var trail := false
	for i in 170:
		if hero.action != &"" and not hero.action in played:
			played.append(hero.action)
		trail = trail or hero.trail.get_surface_count() > 0
		await physics_frame
	_check(played == Hero.COMBO and hero.action == &"" and trail, "Thrust, sweep and slam in one combo")
	_check(hero.drape.phase != stirred, "Hair and hems stir")
	# The whirl reaches every side of him.
	_press(&"skill")
	var sides := {}
	for i in 100:
		var blade := hero.blade()
		if blade:
			var way := blade[1] - blade[0]
			sides[posmod(roundi(atan2(way.x, way.z) / (PI / 4)), 8)] = true
		await physics_frame
	_check(sides.size() == 8 and hero.action == &"", "The whirl covers all eight sides: %d" % sides.size())
	game.story = game.REPORT
	game.player.position = Vector3(game.World.KEEPER) + Vector3(1.2, 0, 0.9)
	for i in 3:
		game.interact()
	_check(game.last_line.contains("ท่านเตียวหุย"), "The keeper knows his name: " + game.last_line)
	game._end_dialog()
	_press(&"cinematic")
	await _frames(385)
	var film := game.film
	_check(film != null and film.who == Heroes.ZHANG_FEI and film.hero.action == &"Roar" and film.hero.position.y > 0.05, "He leaps for the stamp")
	await _frames(110)
	_check(film.hero.action == &"Roar" and is_zero_approx(film.hero.position.y) and film.spirit.visible, "He shouts with both feet on the ground")
	var tallest := func(t: float) -> float: return range(40).map(func(i: int) -> float: return film.spirit.grown(i, t)).max()
	_check(tallest.call(6.4) == 0.0 and tallest.call(8.0) < 0.3 and tallest.call(8.8) > 0.95, "The shout, not the stamp, throws up the rocks")
	_check(tallest.call(9.7) == 0.0, "The rocks sink again")
	await _frames(110)
	_check(film.hero.action == &"Victory" and not film.spirit.visible, "He ends in triumph on whole ground")
	await _frames(150)
	_check(game.film == null and not paused, "His film ends by itself")
	# A machine at 14 frames a second still sees every move.
	game._play_movie()
	game.film.set_process(false)
	var seen := {}
	while game.film and not game.film.done:
		game.film._process(0.07)
		seen[game.film.hero.action if game.film else &""] = true
	_check(seen.has(&"Skill") and seen.has(&"Attack") and seen.has(&"Roar") and seen.has(&"Victory"), "No move is lost on a slow machine: %s" % [seen.keys()])
	await _frames(3)
	_check(Save.new().read().get("hero") == 1.0, "The choice is saved")
	game._cast(Heroes.GUAN_YU)
	game._load(Save.new().read())
	_check(hud.who == Heroes.ZHANG_FEI and game.visual.skeleton.has_node("SerpentSpear"), "A save brings him back")
	game._load({"level": 2.0})
	_check(hud.who == Heroes.GUAN_YU and game.visual.skeleton.has_node("GreenDragon"), "An older save plays Guan Yu")
	game._load({"hero": 99.0})
	_check(hud.who == Heroes.ZHAO_YUN, "An unknown general falls back to one that exists")

func _check_zhao_yun() -> void:
	var hud := game.hud
	game._cast(Heroes.GUAN_YU)
	game._cast(Heroes.ZHAO_YUN)
	await _frames(2)
	hero = game.visual
	_check(game.player.find_children("*", "Skeleton3D", true, false).size() == 1 and hero.skeleton.has_node("ZhaoYun"), "Zhao Yun steps in")
	_check(hud.stats.text.contains("จูล่ง") and _menu_move(&"Skill").text == "ทวนร้อยบุปผา" and hud.pads[&"Skill"].caption == "แทงรัว", "Names follow him too")
	_check(hud.Icons.OWN.size() == Heroes.CAST.size() and hud.Icons.who == Heroes.ZHAO_YUN, "Every general has his icons")
	_check_skin("DragonSpear", Vector3(1.44, 0.0, 0.0), 0.86, 16)
	_press(&"combo")
	var played: Array[StringName] = []
	for i in 170:
		if hero.action != &"" and not hero.action in played:
			played.append(hero.action)
		await physics_frame
	_check(played == Hero.COMBO and hero.action == &"", "Two thrusts, a spin and a dive in one combo")
	# The flurry fans out in front of him and comes back between the thrusts.
	_press(&"skill")
	var angles: Array[float] = []
	var ahead: Array[float] = []
	for i in 100:
		var blade := hero.blade()
		if blade:
			var way: Vector3 = hero.global_basis.inverse() * (blade[1] - blade[0])
			angles.append(rad_to_deg(atan2(way.x, way.z)))
			ahead.append((hero.global_transform.affine_inverse() * blade[1]).z)
		await physics_frame
	var thrusts := range(1, ahead.size() - 1).filter(func(i: int) -> bool: return ahead[i] > 1.2 and ahead[i] >= ahead[i - 1] and ahead[i] > ahead[i + 1]).size()
	_check(angles.max() - angles.min() > 40 and thrusts >= 3 and hero.action == &"", "The flurry covers %d degrees in %d thrusts" % [angles.max() - angles.min(), thrusts])
	# Seven passes that meet end to end, all inside the clear lane, and home again before the blow.
	var Lance := Heroes.Lance
	var far := Vector2.ZERO
	var leap := 0.0
	var last := Vector3.ZERO
	for i in 1000:
		var at := Lance.path(6.0 + i * 0.003).origin
		leap = maxf(leap, at.distance_to(last))
		far = far.max(Vector2(absf(at.x), absf(at.z)))
		last = at
	_check(leap < 0.2 and far.x < 2.0 and far.y < 3.0 and far.y > 2.5, "His path has no jumps and stays on the road: %s" % far)
	_check(Lance.path(8.14) == Transform3D.IDENTITY and Lance.path(6.5) == Transform3D.IDENTITY and Lance.HOME < 8.0, "He starts and ends where he stood")
	for step: float in [1.0 / 60.0, 0.07]:
		game._open_film(game.World.FIELD, true, Heroes.ZHAO_YUN)
		var film := game.film
		film.set_process(false)
		var out := 0.0
		var seen := {}
		var still := true
		while not film.done and film.elapsed < 9.65:
			film._process(step)
			out = maxf(out, film.hero.position.distance_to(film.center))
			seen[film.hero.action] = true
			still = still and (film.elapsed < 8.25 or film.hero.position == film.center and film.hero.rotation == Vector3.ZERO)
		_check(out > 1.5 and still and seen.has(&"Charge"), "He charges and comes home at %d frames a second" % roundi(1.0 / step))
		film.spirit.display(9.69)
		_check(not film.spirit.visible, "The light is gone before the fight goes on")
		game._close_film()
		await _frames(2)

# Height of the opening, as the skin sees it.
func _gap(face: Hero.Face) -> float:
	return face.bones.get_bone_pose_scale(face.ids["mouth"]).y

func _check_faces() -> void:
	var Face := Hero.Face
	# Lips meet on the M of "ma", then open on its vowel.
	var beats := Face.read("มา")
	_check(beats[1].y == 0.0 and beats[2].y > 0.7 and beats[-1].y == 0.0, "The mouth follows the letters: %s" % [beats])
	_check(Face.read("โม")[1].y == 0.0 and is_equal_approx(Face.read("มังกร", 1.2)[-1].x, 1.2), "Leading vowels and a given length")
	_check(Face.read("").size() == 2 and Face.shape_at(Face.read(""), 9.0) == Face.REST, "An empty line leaves the mouth at rest")
	var keeper := game.world.keeper.face
	var home := game.player.position
	game.player.position = game.World.KEEPER + Vector3(1.2, 0, 0.9)
	game.interact()
	var least := INF
	var most := 0.0
	var ticks := 0
	while keeper.speaking() and ticks < 400:
		await _frames(1)
		ticks += 1
		least = minf(least, _gap(keeper))
		most = maxf(most, _gap(keeper))
	_check(ticks > 60 and ticks < 400 and least < 0.15 and most > 1.0, "His mouth works for the whole line: %d ticks, %.2f to %.2f" % [ticks, least, most])
	await _frames(40)
	_check(_gap(keeper) < 0.1, "It rests when the line is over")
	game._end_dialog()
	game.player.position = home
	# He blinks, and not like a clock.
	var blinks: Array[int] = []
	var shut := false
	for i in 1500:
		keeper.live(1.0 / 60.0, "Idle")
		if keeper.blink < 0.3 and not shut:
			blinks.append(i)
		shut = keeper.blink < 0.3
	var gaps := range(1, blinks.size()).map(func(i: int) -> int: return blinks[i] - blinks[i - 1])
	_check(gaps.size() > 3 and gaps.max() - gaps.min() > 20, "Irregular blinks: %s" % [gaps])
	# Holding one pose must not add up on the face.
	hero.reset_pose()
	Input.action_press("guard")
	_press(&"guard")
	await _frames(60)
	var jaw := hero.skeleton.get_bone_pose_position(hero.face.ids["jaw"])
	await _frames(200)
	_check(hero.action == &"Guard" and hero.skeleton.get_bone_pose_position(hero.face.ids["jaw"]).distance_to(jaw) < 0.001, "A long guard leaves the face in place")
	Input.action_release("guard")
	await _frames(60)
	# All of them call out the move, in the whole film and in the short one of a fight.
	for who in Heroes.CAST.size():
		for brief: bool in [false, true]:
			game._open_film(game.World.FIELD if brief else game.World.VILLAGE, brief, who)
			var film := game.film
			film.set_process(false)
			var call: Vector2 = film.CALL[who]
			var heard := [INF, 0.0]
			var lids := INF
			var named := false
			while film.elapsed < call.y + 0.8 and not film.done:
				film._process(1.0 / 60.0)
				if film.elapsed > call.x + 0.05 and film.elapsed < call.y - 0.05:
					heard = [minf(heard[0], _gap(film.hero.face)), maxf(heard[1], _gap(film.hero.face))]
					lids = minf(lids, film.hero.skeleton.get_bone_pose_scale(film.hero.face.ids["eye.L"]).y)
					named = named or film.title.visible and film.title.text == Heroes.CAST[who].ultimate
			_check(named and heard[0] < 0.5 and heard[1] > 1.0, "%s says the name: %s" % [Heroes.CAST[who].name, heard])
			_check(lids > 0.6 and not film.title.visible, "Eyes open while he calls, then the name leaves: %.2f" % lids)
			game._close_film()
			await _frames(2)

func _check_residents() -> void:
	var world := game.world
	var crowd := world.street.people
	var names := {world.keeper.person: true}
	for actor in crowd:
		names[actor.person] = true
	_check(names.size() == 8, "Every resident is a different character")
	for actor: Node3D in [world.keeper] + crowd:
		_check(actor.find_children("*", "MeshInstance3D", true, false).size() == 1, "%s carries only its own mesh" % actor.person)
	# A planted foot stays where it landed.
	var guard := crowd[3]
	var bones: Skeleton3D = guard.find_children("*", "Skeleton3D", true, false)[0]
	var feet := [bones.find_bone("foot.L"), bones.find_bone("foot.R")]
	_check(feet.min() >= 0, "Resident feet are rigged")
	while guard.clip != "Walk" or guard.position.distance_to(guard.finish) < 2.0 or guard.position.distance_to(guard.start) < 0.6:
		await _frames(1)
	await _frames(20)
	var slide := 0.0
	var stance := 0
	var stride := [INF, -INF]
	var last: Array[Vector3] = [Vector3.INF, Vector3.INF]
	for tick in 60:
		await process_frame
		for i in 2:
			var local := bones.get_bone_global_pose(feet[i]).origin
			var at := bones.global_transform * local
			stride = [minf(stride[0], local.z), maxf(stride[1], local.z)]
			if at.y < 0.073 and last[i].y < 0.073:
				slide += Vector2(at.x - last[i].x, at.z - last[i].z).length()
				stance += 1
			last[i] = at
	print("Resident stride %.3f m, stance slide %.4f m over %d samples" % [stride[1] - stride[0], slide, stance])
	_check(stride[1] - stride[0] > 0.25, "Residents take real steps")
	_check(stance > 20 and slide / stance < 0.004, "Planted feet do not skate")
	# The keeper answers the player, then returns to the ledger.
	var home := game.player.position
	game.player.position = world.KEEPER + Vector3(1.2, 0, 0.9)
	game.interact()
	await _frames(60)
	_check(world.keeper.clip == "Talk", "Keeper talks during dialogue")
	_check(not game.player.visible and game.stage.current and game.hud.tail > 0 and game.hud.tail < game.hud.size.x, "The camera comes to his face and the balloon points at him")
	_check(world.keeper.basis.z.angle_to(Vector3(1.2, 0, 0.9)) < 0.1, "Keeper faces the player")
	game._end_dialog()
	await _frames(60)
	_check(game.player.visible and game.camera.current and not world.keeper.face.speaking(), "The view and his mouth come to rest")
	_check(world.keeper.clip == "Idle" and absf(world.keeper.rotation.y - world.KEEPER_YAW) < 0.05, "Keeper returns to the ledger")
	game.player.position = home
	game.open_menu("หยุดเกม")
	await _frames(2)
	var breeze := guard.drape.phase
	var pose := bones.get_bone_global_pose(feet[0])
	await _frames(20)
	_check(guard.drape.phase == breeze and bones.get_bone_global_pose(feet[0]) == pose, "Residents and their cloth freeze in the menu")
	game.open_menu("")
	await _frames(2)
