extends SceneTree

# Zhang Jiao, the story from the first talk to the reward, and the save file.
const Main = preload("res://scripts/main.gd")
const Save = preload("res://scripts/save.gd")
const Battle = preload("res://scripts/battle.gd")
const Bandit = preload("res://scripts/bandit.gd")
const World = preload("res://scripts/world.gd")
const SCENE := preload("res://scenes/Main.tscn")

var game: Main
var battle: Battle
var count := 0
var failures := 0

func _initialize() -> void:
	# Never the player's own save.
	Save.path = "user://test_boss.json"
	_wipe()
	_run.call_deferred()

func _wipe() -> void:
	for end: String in ["", ".bak", ".new", ".broken"]:
		DirAccess.remove_absolute(Save.path + end)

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

# Close the game and open it again.
func _reopen() -> void:
	if game:
		game.queue_free()
		await process_frame
	paused = false
	game = SCENE.instantiate()
	root.add_child(game)
	battle = game.battle
	await _frames(3)
	# The same fights with another general: add -- zhang or -- zhao to the command.
	for name: String in OS.get_cmdline_user_args():
		game._cast(["guan", "zhang", "zhao"].find(name))

func _write(text: String, end := "") -> void:
	var file := FileAccess.open(Save.path + end, FileAccess.WRITE)
	file.store_string(text)
	file.close()

func _purse() -> Array:
	return [battle.level, battle.exp_points, battle.coins, game.story]

# How many grass, flower and reed clumps are drawn, against how many are planted.
func _plants() -> float:
	var drawn := 0
	var planted := 0
	for patch: MultiMeshInstance3D in get_nodes_in_group("plants"):
		drawn += patch.multimesh.visible_instance_count
		planted += patch.multimesh.instance_count
	return float(drawn) / planted

func _paces(gap: float, seconds: float) -> void:
	for i in ceili(seconds / gap):
		game._pace(gap)

func _check_picture(dial: Node) -> void:
	_check(game.quality == 0 and is_equal_approx(_plants(), 1.0), "An old save starts with the full picture")
	_paces(1.0 / 60, 5)
	game._pace(30.0)
	_paces(1.0 / 60, 5)
	_check(game.quality == 0, "A hidden tab does not cost any picture")
	_paces(1.0 / 40, 4.2)
	_check(game.quality == 1, "Slightly slow trades a little")
	_paces(1.0 / 40, 4.2)
	_paces(1.0 / 40, 4.2)
	_check(game.quality == 2 and game.settled, "Still slow trades the rest and stops there")
	game._choose_picture(0)
	_paces(1.0, 4)
	_check(game.quality == 2 and root.scaling_3d_scale < 0.6 and _plants() < 0.4, "One frame a second drops to the lightest picture within 4 s")
	game.world.load_area(World.FIELD)
	_check(_plants() < 0.4, "The next area is thinned too")
	game.world.load_area(World.VILLAGE)
	await process_frame
	game._choose_picture(0)
	_paces(1.0 / 30, 4.1)
	_paces(1.0 / 30, 4.1)
	_paces(1.0 / 30, 4.1)
	_check(game.quality == 1 and game.settled, "A browser held at 30 a second keeps most of the picture")
	for i in 5:
		dial.get_node("More").pressed.emit()
	_check(game.hud.levels["picture"] == 3 and game.hud.readouts["picture"].text == "สูง" and game.quality == 0, "High by hand")
	_paces(1.0, 9)
	_check(game.quality == 0, "A choice by hand is never overruled")
	dial.get_node("Less").pressed.emit()
	dial.get_node("Less").pressed.emit()
	_check(game.quality == 2 and game.hud.toggles["shadows"].button_pressed == game.get_node("Sun").shadow_enabled, "Low by hand leaves the shadow switch alone")
	await _reopen()
	_check(game.hud.levels["picture"] == 1 and game.quality == 2, "The choice is kept")
	game.hud.set_level("picture", 0)
	_check(game.quality == 0 and is_equal_approx(_plants(), 1.0), "Automatic starts from the full picture again")

func _check_files() -> void:
	_wipe()
	await _reopen()
	_check(game.save.status == Save.NONE and _purse() == [1, 0, 0, Main.TALK], "No file starts a new story")
	_write('{"schema_version": 1, "level": 4, "exp": 50, "coins": 77, "story": 3, "settings": {"shadows": false, "sound": true, "shake": false, "mouse": 160, "volume": 40, "music": 30, "effects": 50}}')
	await _reopen()
	_check(_purse() == [4, 50, 77, Main.HUNT], "Progress loads: %s" % [_purse()])
	_check(battle.hp == battle.max_hp() and battle.max_hp() == 175, "Full health at the saved level")
	_check(not game.get_node("Sun").shadow_enabled and game.steady and not game.hud.toggles["shadows"].button_pressed, "Settings load and take effect")
	_check(game.hud.levels == {"mouse": 160, "volume": 40, "music": 30, "effects": 50, "picture": 0} and is_equal_approx(AudioServer.get_bus_volume_linear(0), 0.4), "Mouse speed and volume load")
	var dials: Node = game.hud.dials
	dials.get_child(0).get_node("More").pressed.emit()
	game.hud.toggles["sound"].button_pressed = false
	for i in 7:
		dials.get_child(1).get_node("Less").pressed.emit()
	_check(game.hud.levels == {"mouse": 180, "volume": 0, "music": 30, "effects": 50, "picture": 0} and AudioServer.get_bus_volume_linear(0) < 0.001, "The buttons step and stop at the end")
	_check(not AudioServer.is_bus_mute(0) and game.hud.toggles["sound"].button_pressed, "Changing the volume turns sound back on")
	dials.get_child(1).get_node("More").pressed.emit()
	var kept: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Save.path)).settings
	_check(kept.mouse == 180 and kept.volume == 10, "Both are saved at once")
	var sound := battle.sound
	_check(is_equal_approx(sound.music, 0.3), "The music level loads")
	game.hud.toggles["sound"].button_pressed = false
	for i in 4:
		dials.get_child(2).get_node("Less").pressed.emit()
	sound.play("hit2")
	_check(_heard() == ["amb_village"] and is_equal_approx(sound.players["hit2_%d" % sound.last["hit2"]].volume_linear, sound.EFFECTS * 0.5), "No music, but the effects stay at their own level")
	_check(sound.on and is_equal_approx(AudioServer.get_bus_volume_linear(0), 0.1), "Sound is on again and the total is untouched")
	dials.get_child(2).get_node("More").pressed.emit()
	_heard()
	_check(is_equal_approx(sound.players["music_village"].volume_linear, sound.MUSIC * 0.1), "The music returns at 10%")
	game._open_film(World.VILLAGE, true)
	_check(game.film.get_node("Score").volume_linear < 0.08 and game.film.get_node("Blade").volume_linear > 0.25, "The film's score and blade follow one each")
	game._close_film()
	for i in 6:
		dials.get_child(3).get_node("Less").pressed.emit()
	# The same sound twice within 45 real milliseconds counts as one, and a fast machine gets here sooner.
	sound.struck.clear()
	sound.play("hit2")
	_check(_heard() == ["music_village"] and sound.players["hit2_%d" % sound.last["hit2"]].volume_linear == 0, "Music alone, without effects or birdsong")
	kept = JSON.parse_string(FileAccess.get_file_as_string(Save.path)).settings
	_check(kept.music == 10 and kept.effects == 0, "Each is saved")
	await _check_picture(dials.get_child(4))
	var turn := InputEventMouseMotion.new()
	turn.relative = Vector2(100, 0)
	game.reset_camera()
	game._mouse(turn)
	_check(is_equal_approx(game.rig.rotation.y, -100 * game.MOUSE_TURN.x * 1.8), "Mouse speed scales the turn")
	game.reset_camera()
	game.hud.set_level("mouse", 100)
	game.hud.set_level("volume", 100)
	game.hud.set_level("music", 100)
	game.hud.set_level("effects", 100)
	game.hud.toggles["shadows"].button_pressed = true
	await _reopen()
	_check(game.get_node("Sun").shadow_enabled and _purse() == [4, 50, 77, Main.HUNT], "A changed setting is saved with the progress")
	_write('{"schema_version": 1, "level": 900, "exp": -5, "coins": "many", "story": 1e99, "settings": [1]}')
	await _reopen()
	_check(battle.level == 10 and battle.exp_points == 0 and battle.coins == 0 and game.story >= Main.TALK and game.story <= Main.LEGEND, "Odd values are brought into range: %s" % [_purse()])
	# A torn file falls back to the backup and is kept.
	_wipe()
	_write('{"schema_version": 1, "level": 3, "exp": 1, "coins": 9, "story": 2}', ".bak")
	_write('{"schema_version": 1, "lev')
	await _reopen()
	_check(game.save.status == Save.RESTORED and _purse() == [3, 1, 9, Main.BANDITS], "The backup steps in")
	_check(FileAccess.get_file_as_string(Save.path + ".broken").ends_with('"lev'), "The damaged file is kept")
	game._save()
	_check(game.save._parse(Save.path + ".bak").get("coins") == 9.0, "A damaged file never replaces the backup")
	_wipe()
	_write("not a save")
	await _reopen()
	_check(game.save.status == Save.BROKEN and _purse() == [1, 0, 0, Main.TALK] and game.hud.banner.visible, "Without a backup the player is told")
	_wipe()
	var future := '{"schema_version": 2, "level": 8, "gems": 5}'
	_write(future)
	await _reopen()
	game._advance(Main.CART)
	_check(game.save.status == Save.NEWER and FileAccess.get_file_as_string(Save.path) == future, "A newer save stays untouched")
	_check(not FileAccess.file_exists(Save.path + ".bak"), "Nothing is written beside it either")
	_wipe()

func _talk(pages: int) -> void:
	game.player.position = World.KEEPER + Vector3(0.9, 0, 0.9)
	await _frames(2)
	for i in pages + 1:
		_press(&"interact")
	await _frames(1)

func _walk_through(side: int) -> void:
	game.player.position = Vector3(0, 0, 8.7 * side)
	await _frames(3)

func _slay() -> void:
	for foe in battle.foes:
		foe.hp = 1
	battle.dragon()
	await _frames(3)

func _check_story() -> void:
	_wipe()
	await _reopen()
	await _talk(2)
	await _reopen()
	_check(game.story == Main.CART, "The request is remembered")
	await _walk_through(-1)
	_check(game.world.area == World.FIELD and game.world.bar != null, "The road north is barred")
	battle.engaged = true
	for foe in battle.foes:
		foe.hold = 1000
	game.player.position = Vector3(0, 0, -7.4)
	Input.action_press("move_up")
	await _frames(40)
	Input.action_release("move_up")
	_check(game.world.area == World.FIELD and game.hud.banner.text.contains("ถูกขวาง"), "The barrier holds and says why")
	game.player.position = World.CART + Vector3(0, 0, 1.8)
	await _frames(2)
	_check(game.story == Main.BANDITS, "The cart is found")
	await _reopen()
	_check(game.story == Main.BANDITS and game.world.area == World.VILLAGE, "Always resumes in the village")
	await _walk_through(-1)
	await _slay()
	await _reopen()
	_check(_purse() == [2, 0, 15, Main.HUNT], "The first fight is paid once: %s" % [_purse()])
	await _walk_through(-1)
	_check(battle.foes.is_empty() and game.world.bar == null, "The field stays clear and open")
	await _walk_through(-1)
	_check(game.world.area == World.CAMP and battle.boss != null and game.player.position.z > 6, "The boss waits in the camp")
	await _walk_through(1)
	_check(game.world.area == World.FIELD and battle.foes.is_empty() and game.player.position.z < -6, "And back again")
	await _walk_through(-1)
	# The entrance: controls wait, Esc skips it without opening the menu.
	game.player.position = Vector3(0, 0, 2.4)
	await _frames(3)
	_check(battle.parley and game.page == 0 and game.stage.current and not battle.engaged, "The boss makes his entrance")
	_check(battle.boss.figure.face.speaking() and not game.player.visible, "His mouth speaks the threat")
	_press(&"swing")
	_check(game.visual.action == &"", "No swinging during the entrance")
	_press(&"pause_game")
	await _frames(2)
	_check(battle.engaged and not paused and game.camera.current and game.page == -1, "Esc starts the fight")
	_check(game.player.visible, "The hero is back in the picture")
	battle.rally(battle.boss)
	_check(battle.living() == 3, "Two soldiers answer the call")
	battle.boss.enraged = true
	battle.boss.hp = 1
	battle.seal(game.player.position, 0.5, [26, 1.8])
	battle.dragon()
	await _frames(3)
	_check(battle.cleared and battle.living() == 0 and battle.seals.is_empty(), "The camp falls with its leader")
	await _reopen()
	_check(_purse() == [3, 40, 75, Main.REPORT], "The boss is paid once: %s" % [_purse()])
	await _walk_through(-1)
	await _walk_through(-1)
	_check(game.world.area == World.CAMP and battle.boss == null and battle.foes.is_empty(), "A beaten boss is gone")
	await _walk_through(1)
	await _walk_through(1)
	# Leaving the talk early pays nothing.
	await _talk(1)
	_press(&"pause_game")
	_check(game.story == Main.REPORT and battle.coins == 75, "No reward for half a talk")
	await _talk(3)
	_check(game.story == Main.DONE and battle.coins == 175, "The keeper pays")
	var purse := _purse()
	await _reopen()
	_check(_purse() == purse, "The ending is saved")
	await _talk(1)
	_press(&"pause_game")
	_check(_purse() == purse and game.world.area == World.VILLAGE, "And paid only once")
	await _walk_through(-1)
	_check(battle.foes.size() == 4, "The bandits can be fought again")
	await _walk_through(-1)
	_check(battle.boss != null, "So can the boss")
	# Two presses erase everything.
	game.open_menu("ตั้งค่า")
	game.hud.renew.pressed.emit()
	_check(_purse() == purse, "One press is not enough")
	game.open_menu("")
	game.open_menu("ตั้งค่า")
	game.hud.renew.pressed.emit()
	_check(_purse() == purse, "The question is asked anew every time")
	game.hud.renew.pressed.emit()
	_check(_purse() == [1, 0, 0, Main.TALK] and not paused and game.world.area == World.VILLAGE, "The second press starts over")
	await _reopen()
	_check(_purse() == [1, 0, 0, Main.TALK], "The new story is saved")

func _tap(code: Key) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = true
	root.push_input(event)
	event = event.duplicate()
	event.pressed = false
	root.push_input(event)

func _steps() -> Array:
	return battle.gear.values()

func _check_shop() -> void:
	_wipe()
	_write('{"schema_version": 1, "level": 1, "exp": 0, "coins": 80, "story": 3}')
	await _reopen()
	_check(_steps() == [0, 0, 0] and battle.coins == 80, "A save from before the shop still loads")
	# Walk up to every stall from the road.
	for i in 3:
		var stall: Vector3 = World.Street.STALLS[i]
		var goal: Vector3 = stall + (Vector3(-0.6, 0, 1.2) if i == 1 else Vector3(0, 0, 1.2) if i == 0 else Vector3(-1.5, 0, 0.1))
		game.visual.reset_pose()
		game.player.position = Vector3(game.world.bend(goal.z + 0.6), 0, goal.z + 0.6)
		for n in 90:
			var way: Vector3 = goal - game.player.position
			way.y = 0
			game.hud.stick = Vector2(way.x, way.z).normalized() * 0.6 if way.length() > 0.15 else Vector2.ZERO
			await physics_frame
			if game.offer() == "ซื้อ":
				break
		game.hud.stick = Vector2.ZERO
		await _frames(2)
		_check(game.offer() == "ซื้อ" and game.hud.prompt.visible and game.hud.prompt.text.contains("ซื้อ"), "Stall %d can be reached: %s" % [i, game.player.position])
		_tap(KEY_E)
		_check(paused and game.hud.shop.is_visible_in_tree(), "Stall %d opens the shop" % i)
		_check(battle.sound.can_process() and game.hud.goods["blade"].mouse_filter == Control.MOUSE_FILTER_IGNORE, "It rings while paused, and the tap that opened it buys nothing")
		await _frames(40)
		_check(game.hud.goods["blade"].mouse_filter == Control.MOUSE_FILTER_STOP, "The rows open a moment later")
		_tap(KEY_E)
		_check(not paused and not game.hud.shade.visible, "E closes it again")
	# Buying: paid once, felt at once, saved at once.
	_tap(KEY_E)
	_tap(KEY_1)
	_check(battle.coins == 65 and battle.atk() == 35 and _steps() == [1, 0, 0], "The first edge costs 15")
	_check(game.visual.action == &"", "Number keys do not play emotions here")
	game.hud.goods["blade"].pressed.emit()
	_check(battle.coins == 5 and battle.atk() == 38, "The second costs 60")
	game.hud.goods["armor"].pressed.emit()
	_check(battle.coins == 5 and _steps() == [2, 0, 0] and game.hud.details.text.contains("ขาดอีก 10"), "Too poor: nothing changes, and it says why")
	await _reopen()
	_check(battle.coins == 5 and _steps() == [2, 0, 0] and battle.atk() == 38, "The purchase is saved")
	battle.coins = 1000
	for kind: String in battle.gear:
		for i in 5:
			game._buy(kind)
	_check(_steps() == [3, 3, 3] and battle.coins == 1000 - 120 - 195 - 195, "Three steps each and no more: %d" % battle.coins)
	_check(battle.hp == 190 and battle.max_hp() == 190 and battle.potions == 6, "Health and potions rise with the purchase")
	await _reopen()
	_check(battle.hp == 190 and battle.potions == 6, "And after opening the game again")
	battle.potions = 0
	await _walk_through(-1)
	game.player.position = World.Street.STALLS[0] + Vector3(0, 0, 1.2)
	await _frames(2)
	_check(game.offer() == "" and not game.hud.sign_post.visible, "No shop out in the field")
	await _walk_through(1)
	_check(battle.potions == 6, "The larger pouch is refilled in the village")
	# Between the keeper and a stall the nearer one answers.
	game.player.position = World.KEEPER + Vector3(-0.6, 0, 0.7)
	_check(game.offer() == "คุย", "Beside the keeper E talks")
	game.restart()
	_check(_steps() == [0, 0, 0] and battle.max_hp() == 145 and battle.hp == 145 and battle.potions == 3, "Starting over empties the bag")
	_write('{"schema_version": 1, "level": 1, "coins": 1, "story": 1, "blade": 99, "armor": -4, "flask": "x"}')
	await _reopen()
	_check(_steps() == [3, 0, 0], "Odd steps are brought into range: %s" % [_steps()])
	_wipe()
	await _reopen()

# The boss at arm's length, doing nothing by himself.
func _ring(level := 2) -> void:
	game.story = Main.HUNT
	battle.level = level
	battle.exp_points = 0
	battle.greeted = ["Zhang"] as Array[String]
	game._travel(World.CAMP)
	game.visual.reset_pose()
	battle.hp = battle.max_hp()
	battle.potions = battle.max_potions()
	game.player.position = Vector3(0, 0, 1)
	game.visual.rotation.y = PI
	battle.boss.position = Vector3(0, 0.02, -0.9)
	battle.boss.rest = 1000
	battle.boss.state = Bandit.HUNT
	battle.engaged = true
	await _frames(2)

func _check_boss() -> void:
	await _ring()
	var boss := battle.boss
	var full: int = boss.hp
	_press(&"swing")
	await _frames(50)
	_check(full - boss.hp == 26 and boss.state != Bandit.REEL, "A cut lands without a flinch: %d" % (full - boss.hp))
	for i in 8:
		battle._land(boss, Battle.CUTS[&"Attack"])
	_check(boss.state == Bandit.REEL and boss.poise == 0, "Enough cuts break his stance")
	boss.hp = int(boss.stats.hp / 2) + 1
	battle._land(boss, Battle.CUTS[&"Cleave"])
	_check(boss.enraged and boss.move == "Roar", "Half health enrages him")
	await _frames(60)
	_check(battle.foes.size() == 3 and battle.foes[1].stats.hp == 90, "Helpers match the hero's level")
	# Lightning: a menu freezes it, leaving the ring avoids it, standing in it hurts.
	await _ring()
	battle.seal(game.player.position, 0.5, [26, 1.8])
	await _frames(10)
	var left: float = battle.seals[0].left
	game.open_menu("หยุดเกม")
	await _frames(40)
	_check(battle.seals[0].left == left, "The menu freezes the seal")
	game.open_menu("")
	battle.energy = 60
	_press(&"cinematic")
	_check(game.film != null and game.film.city.area == World.CAMP, "The dragon comes to the camp")
	await _frames(20)
	_check(battle.seals[0].left == left, "The film freezes the seal")
	_press(&"pause_game")
	battle.safe = 0
	var health := battle.hp
	await _frames(40)
	_check(health - battle.hp == 34 and battle.seals.is_empty(), "Lightning strikes once: %d" % (health - battle.hp))
	battle.safe = 0
	health = battle.hp
	battle.seal(game.player.position + Vector3(1.4, 0, 0), 0.2, [26, 1.8])
	await _frames(40)
	_check(battle.hp == health and battle.bolts.is_empty(), "Outside the ring is safe")
	for i in 3:
		battle.cast_talisman(boss if is_instance_valid(boss) else battle.boss, (i - 1) * 0.3, 1.1)
	await _frames(60)
	_check(health - battle.hp == 18, "One talisman of a fan hits: %d" % (health - battle.hp))
	# Potions.
	battle.sip = 0
	battle.hp = 40
	_press(&"interact")
	_check(battle.hp == 40 + 54 and battle.potions == 2, "A potion restores 35%%: %d" % battle.hp)
	_press(&"interact")
	_check(battle.potions == 2, "A double press drinks once")
	battle.sip = 0
	battle.hp = battle.max_hp()
	_press(&"interact")
	_check(battle.potions == 2, "Full health keeps the potion")
	# Falling while helpers arrive.
	battle.boss.enraged = true
	battle.boss._begin("Roar")
	battle.safe = 0
	battle.hp = 1
	battle.strike_hero(battle.boss.position, 26, 1.5)
	_press(&"interact")
	_check(game.visual.down and battle.potions == 2, "No potion after falling")
	await _frames(120)
	_check(game.world.area == World.VILLAGE and battle.boss == null and battle.potions == 3 and game.story == Main.HUNT, "Back at the well with fresh potions")
	game._travel(World.CAMP)
	game.player.position = Vector3(0, 0, 2.4)
	await _frames(3)
	_check(battle.engaged and not battle.parley, "The entrance is not repeated")

# Which loops are audible once the fades are over.
func _heard() -> Array:
	for i in 120:
		battle.sound._process(0.05)
	return battle.sound.loops.filter(func(file: String) -> bool: return battle.sound.players[file].volume_linear > 0)

func _check_sound() -> void:
	var sound := battle.sound
	game.story = Main.HUNT
	game._travel(World.VILLAGE)
	_check(_heard() == ["music_village", "amb_village"], "The village has its own music: %s" % [_heard()])
	game._travel(World.CAMP)
	battle.greeted = ["Zhang"] as Array[String]
	_check(_heard() == ["music_camp", "amb_camp"], "So has the camp")
	battle.alert()
	_check(sound.hush > 1.0 and _heard() == ["music_boss", "amb_camp"], "The horns, then the music of the boss")
	sound.film = true
	_check(_heard().is_empty(), "The film plays alone")
	sound.film = false
	sound.play("lose")
	sound.track = ""
	_check(_heard() == ["amb_camp"], "Defeat is quiet")
	game._travel(World.VILLAGE)
	_check(sound.hush == 0 and _heard() == ["music_village", "amb_village"], "Waking up at home brings the music back")
	# Bandits in the field: their own fight music, and the field again once they are beaten.
	game.story = Main.BANDITS
	game._travel(World.FIELD)
	_check(_heard() == ["music_field", "amb_field"], "And the field")
	battle.alert()
	_check(_heard() == ["music_battle", "amb_field"], "Bandits are fought to the battle music")
	battle._win()
	_check(sound.hush > 1.0 and _heard() == ["music_field", "amb_field"], "After the fanfare the field is calm again")
	game.story = Main.HUNT
	game._travel(World.VILLAGE)
	var takes := {}
	for i in 12:
		sound.struck.clear()
		sound.play("hit1")
		var take: int = sound.last["hit1"]
		_check(take != takes.get(i - 1, 0), "No blow sounds like the one before it")
		takes[i] = take
	sound.on = false
	sound.away = true
	sound._mute()
	sound.away = false
	sound._mute()
	_check(AudioServer.is_bus_mute(0), "Coming back to the tab does not undo the sound switch")
	sound.on = true
	_check(not AudioServer.is_bus_mute(0), "Sound on again")

# Opening with the dragon from the gate must not start the fight behind the dialogue.
func _check_ambush() -> void:
	game.story = Main.HUNT
	battle.greeted.clear()
	game._travel(World.CAMP)
	game.visual.reset_pose()
	game.player.position = Vector3(0, 0, 7)
	battle.energy = 60
	var health := battle.hp
	_press(&"cinematic")
	await _frames(5)
	_press(&"pause_game")
	await _frames(3)
	_check(battle.parley and battle.boss.hp < battle.boss.stats.hp, "The dragon wounds him, then he speaks")
	await _frames(180)
	_check(battle.parley and battle.boss.state == Bandit.CAMP and battle.hp == health and battle.arrows.is_empty(), "He keeps still while speaking")
	await _frames(60)
	_check(battle.engaged and battle.boss.state != Bandit.CAMP and game.page == -1, "Then the fight begins")

# With his back to the south fence the hero must stay in view.
func _check_camera() -> void:
	for area: int in [World.VILLAGE, World.FIELD, World.CAMP, World.PASS, World.RIVER]:
		game._travel(area)
		game.reset_camera()
		game.player.position = Vector3(4.5, 0, 8.6)
		await _frames(20)
		_check(game.arm.get_hit_length() > 2.5, "Room for the camera at the fence of area %d: %.2f" % [area, game.arm.get_hit_length()])

# A whole fight at the lowest level possible. The fighter steps out of seals, dodges blows and drinks.
func _duel(fighter: bool, level: int) -> void:
	await _ring(level)
	game.player.position = Vector3(0, 0, 3)
	battle.boss.position = World.BOSS
	battle.boss.rest = 0.5
	battle.energy = 30
	var ticks := 0
	var rested := 0
	var lowest := battle.hp
	while game.world.area == World.CAMP and not battle.cleared and not game.visual.down and ticks < 60 * 150:
		if fighter:
			_fight_on(ticks)
		rested += int(battle.boss.state == Bandit.REEL) if is_instance_valid(battle.boss) else 0
		await physics_frame
		ticks += 1
		lowest = mini(lowest, battle.hp)
	game.hud.stick = Vector2.ZERO
	print("Boss, level %d, %s: %s after %.1f s, lowest HP %d/%d, potions %d, dazed %.1f s" % [level, "fighter" if fighter else "idle hero", "won" if battle.cleared else "lost", ticks / 60.0, lowest, battle.max_hp(), battle.potions, rested / 60.0])
	_check(battle.cleared == fighter, "Level %d: skill wins, standing still loses" % level)
	if fighter:
		_check(ticks > 60 * 30 and ticks < 60 * 100, "A proper boss fight, neither a snack nor a siege")
	await _frames(130)

func _fight_on(ticks: int) -> void:
	var here := game.player.position
	var way := Vector3.ZERO
	for item in battle.seals:
		var gap: Vector3 = here - item.node.position
		gap.y = 0
		if gap.length() < 1.5 and item.left < 0.75:
			way += gap.normalized() if gap.length() > 0.05 else Vector3.RIGHT
	if battle.hp < battle.max_hp() * 0.4:
		_press(&"interact")
	if way != Vector3.ZERO:
		# Out of the ring, dodging at the last moment.
		game.hud.stick = Vector2(way.x, way.z).normalized()
		if ticks % 20 == 0:
			_press(&"dodge")
		return
	var near: Bandit
	for foe in battle.foes:
		if foe.alive() and (not near or foe.position.distance_to(here) < near.position.distance_to(here)):
			near = foe
	if not near:
		return
	var to := near.position - here
	if near.winding_up() and near.clock > 0.5 and near.clock < 0.62 and to.length() < 2.6:
		game.hud.stick = Vector2(-to.z, to.x).normalized()
		_press(&"dodge")
		return
	game.hud.stick = Vector2(to.x, to.z).normalized() * 0.9
	if to.length() < 1.75 * near.bulk and ticks % 10 == 0:
		_press(&"skill" if battle.energy >= 60 else &"swing")

func _run() -> void:
	seed(11)
	await _check_files()
	await _check_story()
	await _check_shop()
	await _check_boss()
	await _check_ambush()
	_check_sound()
	await _check_camera()
	await _duel(false, 2)
	await _duel(true, 2)
	await _duel(true, 6)
	# Everything bought helps, but does not play the game for you.
	battle.gear = {"blade": 3, "armor": 3, "flask": 3}
	await _duel(false, 4)
	await _duel(true, 4)
	_wipe()
	print("Boss and save: %d checks, %d failures" % [count, failures])
	game.queue_free()
	await process_frame
	OS.delay_msec(120)
	await process_frame
	quit(1 if failures else 0)
