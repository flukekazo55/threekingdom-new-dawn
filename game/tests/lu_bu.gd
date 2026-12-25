extends "res://tests/boss.gd"

# Episode two: the road to Hulao Pass, Dong Zhuo's guards, and Lu Bu on horseback and on foot.
const LuBu = preload("res://scripts/lu_bu.gd")

func _initialize() -> void:
	Save.path = "user://test_lu_bu.json"
	_wipe()
	_run.call_deferred()

func _lu() -> LuBu:
	return battle.boss as LuBu

func _check_road() -> void:
	# A save from the end of episode one goes on by itself.
	_write(JSON.stringify({"schema_version": 1, "level": 4, "exp": 5, "coins": 175, "story": Main.DONE}))
	await _reopen()
	_check(game.story == Main.DONE and battle.level == 4, "The old ending is loaded: %s" % [_purse()])
	await _talk(1)
	_press(&"pause_game")
	_check(game.story == Main.DONE and game.world.area == World.VILLAGE, "Half a talk goes nowhere")
	await _talk(3)
	_check(game.story == Main.GUARDS and game.world.area == World.PASS and battle.foes.size() == 5, "The keeper's horse brings him to the pass")
	await _walk_through(1)
	_check(game.world.area == World.VILLAGE and battle.foes.is_empty(), "The south road leads home")
	await _talk(3)
	# Dying there costs nothing but the walk.
	battle.safe = 0
	battle.hp = 1
	battle.engaged = true
	battle.strike_hero(game.player.position + Vector3.FORWARD, 30, 1.0)
	await _frames(130)
	_check(game.world.area == World.VILLAGE and game.story == Main.GUARDS, "Back at the well, still at the guards")
	await _talk(3)
	await _slay()
	_check(game.story == Main.DUEL and battle.boss == null, "The guards are beaten, the gate is opening")
	await _frames(230)
	_check(_lu() != null and _lu().mounted, "Lu Bu rides out")
	await _reopen()
	_check(game.story == Main.DUEL, "The duel is remembered")
	await _talk(2)
	_check(game.world.area == World.PASS and battle.foes == [battle.boss], "Straight back to Lu Bu")
	game.player.position = Vector3(0, 0, 0)
	await _frames(3)
	_check(battle.parley and _lu().figure.face.speaking(), "He speaks first")
	_check(_lu().steed.clip == "Rear", "And Red Hare rears")
	_press(&"pause_game")
	await _frames(2)
	_check(battle.engaged and not battle.parley, "Esc starts the duel")
	battle.safe = 0
	battle.hp = 1
	battle.strike_hero(game.player.position + Vector3.FORWARD, 30, 1.0)
	await _frames(130)
	_check(game.world.area == World.VILLAGE and game.story == Main.DUEL, "Losing the duel is no loss")
	await _talk(2)
	game.player.position = Vector3(0, 0, 0)
	await _frames(3)
	_check(battle.engaged and not battle.parley, "He does not repeat himself")
	# One enormous blow: he must still leave the saddle first.
	var coins := battle.coins
	_lu().hurt(5000, Vector3.ZERO, true, 0.1)
	_check(_lu().hp == 1 and _lu().move == "Dismount", "The saddle saves him once")
	await _frames(90)
	_check(not _lu().mounted, "He is on foot")
	await _slay()
	_check(battle.cleared and game.story == Main.TRIUMPH, "Lu Bu is beaten")
	_check(battle.coins == coins + 200, "And pays once: %d" % (battle.coins - coins))
	await _frames(60)
	await _walk_through(1)
	coins = battle.coins
	await _talk(3)
	_check(game.story == Main.PEACE and battle.coins == coins + Main.TRIBUTE[1], "The allies pay")
	await _reopen()
	_check(game.story == Main.PEACE, "The end is saved")
	_check(game.packs[World.RIVER].here(), "The next chapter is within reach")
	# Once every story is told, the pass can be fought again, unpaid by the keeper.
	game._advance(Main.LEGEND)
	coins = battle.coins
	await _talk(2)
	_check(game.hud.routes.visible and paused and battle.coins == coins, "He may choose a road")
	game.hud.routes.get_child(0).pressed.emit()
	await _frames(2)
	_check(game.world.area == World.PASS and battle.foes.size() == 5 and not paused, "The pass can be fought again")
	await _slay()
	await _frames(230)
	_check(_lu() != null, "So can Lu Bu")

# Both bosses in one visit to the game, each with an entrance of his own.
func _check_greetings() -> void:
	battle.greeted.clear()
	for area: int in [World.CAMP, World.PASS]:
		game.story = Main.HUNT if area == World.CAMP else Main.DUEL
		game._travel(area)
		game.player.position = Vector3(0, 0, 0.5)
		await _frames(3)
		_check(battle.parley, "%s speaks" % battle.boss.title)
		_press(&"pause_game")
		await _frames(2)
	_check(battle.greeted.size() == 2, "Two entrances: %s" % [battle.greeted])

func _face(level := 4) -> void:
	battle.level = level
	battle.greeted = ["Zhang", "Lubu"] as Array[String]
	game.story = Main.DUEL
	game._travel(World.PASS)
	game.visual.reset_pose()
	battle.hp = battle.max_hp()
	battle.potions = battle.max_potions()
	battle.safe = 0
	battle.shove = Vector3.ZERO
	game.player.velocity = Vector3.ZERO
	game.player.position = Vector3(0, 0, 3)
	battle.boss.position = Vector3(0, 0.02, -3)
	battle.boss.rotation.y = 0
	battle.boss.state = Bandit.HUNT
	battle.boss.rest = 1000
	battle.engaged = true
	await _frames(2)

func _check_view() -> void:
	await _face()
	var chest := Vector3(0, 0.9, 3)
	_check(_lu().cover(Vector3(0, 2.6, -7), chest) == LuBu.VEIL, "On horseback he covers the hero")
	_check(_lu().cover(Vector3(0, 2.6, 9), chest) == 0.0, "Behind the hero he covers nothing")
	_check(_lu().cover(Vector3(6, 2.6, -5), chest) == 0.0, "Nor beside the line of sight")
	_check(_lu().cover(Vector3(0, 9, -5), chest) == 0.0, "Nor under it")
	_check(_lu().cover(Vector3(0.7, 1.6, -3), chest) == 1.0, "With the camera inside him he is gone")
	battle.boss.position = Vector3(0, 0.02, 1.8)
	_check(_lu().cover(Vector3(0, 2.6, 9), chest) == 0.0, "Nor right behind the hero")
	# The camera looks from the south, so there he stands in the way.
	game.rig.rotation.y = 0
	for i in 20:
		# He never stands still in the saddle.
		battle.boss.position = Vector3(0, 0.02, 5)
		await _frames(1)
	var seen := func() -> Array: return [_lu().figure.fabric.get_shader_parameter("veil"), _lu().steed.fabric.get_shader_parameter("veil")]
	_check(seen.call() == [LuBu.VEIL, LuBu.VEIL], "Rider and horse turn see-through: %s" % [seen.call()])
	battle.boss.position = Vector3(0, 0.02, -3)
	await _frames(30)
	_check(seen.call() == [0.0, 0.0], "And solid again: %s" % [seen.call()])
	_lu().mounted = false
	battle.boss.position = Vector3(0, 0.02, 5)
	_check(_lu().cover(Vector3(0, 2.6, 9), chest) == LuBu.VEIL, "On foot he covers the hero too")

func _check_moves() -> void:
	# Standing in the lane hurts once, a step aside does not.
	for aside: float in [0.0, 1.9]:
		await _face()
		_lu()._begin("Charge")
		await _frames(45)
		_check(_lu().lane.visible, "The lane is shown before the charge")
		game.player.position.x = aside
		var health := battle.hp
		var losses := 0
		var from := _lu().position
		for i in 100:
			await physics_frame
			losses += int(battle.hp < health)
			health = battle.hp
		_check(losses == (0 if aside else 1), "Charge with the hero %.1f m aside: %d hits" % [aside, losses])
		_check(_lu().position.distance_to(from) > 6.0, "He rides through: %.1f m" % _lu().position.distance_to(from))
	# The rampart stops him.
	await _face()
	battle.boss.position = Vector3(0, 0.02, -4)
	battle.boss.rotation.y = PI
	game.player.position = Vector3(0, 0, -7)
	_lu()._begin("Charge")
	await _frames(130)
	_check(_lu().state == Bandit.HUNT and _lu().position.z < -6.0 and _lu().position.z > -8.95, "The wall stops the charge at %s" % _lu().position)
	# On foot: he drops where the mark is, and leaving it is enough.
	await _face()
	_lu().hurt(5000, Vector3.ZERO, true, 0.1)
	await _frames(110)
	_check(not _lu().mounted and _lu().figure.transform.origin.length() < 0.05, "Feet on the ground")
	battle.hp = battle.max_hp()
	battle.safe = 0
	_lu()._begin("Leap")
	await _frames(25)
	_check(battle.seals.size() == 1, "The landing is marked")
	game.player.position += Vector3(3.5, 0, 0)
	var whole := battle.hp
	await _frames(60)
	_check(battle.hp == whole and battle.seals.is_empty(), "Out of the mark, out of harm")
	# Knocked out of one leap, the next is marked again.
	_lu().rest = 1000
	_lu()._begin("Leap")
	await _frames(25)
	_lu().hp = 500
	_lu().poise = 100
	_lu().hurt(1, Vector3.ZERO, true, 0.1)
	_check(_lu().state == Bandit.REEL, "His stance breaks in the air")
	await _frames(150)
	_check(battle.seals.is_empty(), "The old mark is gone")
	_lu()._begin("Leap")
	await _frames(25)
	_check(battle.seals.size() == 1, "The next leap is marked too")
	# Three stabs, all in front of him.
	for angle: float in [0.0, PI / 2]:
		await _frames(90)
		battle.hp = battle.max_hp()
		_lu().rest = 1000
		_lu().hold = 0
		_lu()._begin("Thrust")
		var losses := 0
		whole = battle.hp
		for i in 85:
			var way := _lu().basis.z.rotated(Vector3.UP, angle)
			game.player.position = _lu().position + way * 1.7
			battle.safe = 0
			await physics_frame
			losses += int(battle.hp < whole)
			whole = battle.hp
		_check(losses == (0 if angle else 3), "Thrust at %.1f rad: %d hits" % [angle, losses])

# A roll near the south gate must not end the duel.
func _check_gate() -> void:
	await _face()
	await _walk_through(1)
	_check(game.world.area == World.PASS and game.player.position.z < 8.5, "The gate is shut during the duel")
	battle.engaged = false
	battle.boss.position = Vector3(0, 0.02, -7)
	await _walk_through(1)
	_check(game.world.area == World.VILLAGE, "And open before it")

# The special move while the lane is on the ground: everything waits for the film.
func _check_film() -> void:
	await _face()
	_lu()._begin("Charge")
	await _frames(30)
	battle.energy = 60
	battle.safe = 0
	var clock: float = _lu().clock
	var health: int = _lu().hp
	_press(&"cinematic")
	_check(game.film != null and game.film.city.area == World.PASS, "The film plays at the pass")
	await _frames(40)
	_check(absf(_lu().clock - clock) < 0.05 and _lu().move == "Charge", "The charge waits")
	_press(&"pause_game")
	await _frames(3)
	_check(game.film == null and _lu().hp < health, "The special move lands: %d" % (health - _lu().hp))
	await _frames(240)
	_check(_lu().state in [Bandit.HUNT, Bandit.STRIKE] and not game.visual.down, "And the duel goes on")

func _check_music() -> void:
	game.story = Main.GUARDS
	game._travel(World.PASS)
	_check(_heard() == ["amb_camp", "music_hulao"], "The pass has its own march: %s" % [_heard()])
	battle.alert()
	_check(_heard() == ["music_battle", "amb_camp"], "The guards are fought to the battle music: %s" % [_heard()])
	battle._win()
	_check(_heard() == ["amb_camp", "music_hulao"], "Quiet before the gate opens")
	await _face()
	battle.engaged = false
	battle.alert()
	_check(_heard() == ["amb_camp", "music_lubu"], "Lu Bu rides to his own: %s" % [_heard()])
	battle._win()
	_check(_heard() == ["amb_camp", "music_hulao"], "And it ends with him")
	game._travel(World.VILLAGE)
	_check(_heard() == ["music_village", "amb_village"], "Home again")

func _check_guards() -> void:
	game.story = Main.GUARDS
	game._travel(World.PASS)
	battle.engaged = true
	var captain: Bandit = battle.foes.filter(func(foe: Bandit) -> bool: return foe.kind == "Captain")[0]
	captain.state = Bandit.HUNT
	battle._land(captain, Battle.CUTS[&"Attack"])
	_check(captain.state != Bandit.REEL, "A light cut does not move the captain")
	battle._land(captain, Battle.CUTS[&"Cleave"])
	_check(captain.state == Bandit.REEL, "A heavy one does")

# The five guards, from the gate, at the level the story brings.
func _siege(fighter: bool) -> void:
	battle.level = 4
	game.story = Main.GUARDS
	game._travel(World.VILLAGE)
	game._travel(World.PASS)
	game.visual.reset_pose()
	battle.energy = 30
	game.player.position = Vector3(0, 0, 0)
	battle.alert()
	var ticks := 0
	var lowest := battle.hp
	while game.world.area == World.PASS and not battle.cleared and not game.visual.down and ticks < 60 * 90:
		if fighter:
			_fight_on(ticks)
		await physics_frame
		ticks += 1
		lowest = mini(lowest, battle.hp)
	game.hud.stick = Vector2.ZERO
	print("Guards, level 4, %s: %s after %.1f s, lowest HP %d/%d, potions %d" % ["fighter" if fighter else "idle hero", "won" if battle.cleared else "lost", ticks / 60.0, lowest, battle.max_hp(), battle.potions])
	_check(battle.cleared == fighter, "Guards: skill wins, standing still loses")
	await _frames(130)

func _bout(fighter: bool, level: int) -> void:
	await _face(level)
	battle.boss.rest = 0.5
	battle.energy = 30
	var ticks := 0
	var down_at := 0
	var lowest := battle.hp
	var last := battle.hp
	var hits := {}
	while game.world.area == World.PASS and not battle.cleared and not game.visual.down and ticks < 60 * 150:
		if fighter:
			_spar(ticks)
		await physics_frame
		ticks += 1
		if battle.hp < last and is_instance_valid(battle.boss):
			hits[_lu().move] = hits.get(_lu().move, 0) + 1
		last = battle.hp
		if not down_at and is_instance_valid(battle.boss) and not _lu().mounted:
			down_at = ticks
		lowest = mini(lowest, battle.hp)
	game.hud.stick = Vector2.ZERO
	var left: int = battle.boss.hp if is_instance_valid(battle.boss) else 0
	print("Lu Bu, level %d, %s: %s after %.1f s (on foot from %.1f s), lowest HP %d/%d, potions %d, his HP %d, hit by %s" % [level, "fighter" if fighter else "idle hero", "won" if battle.cleared else "lost", ticks / 60.0, down_at / 60.0, lowest, battle.max_hp(), battle.potions, left, hits])
	_check(battle.cleared == fighter, "Level %d: skill wins, standing still loses" % level)
	if fighter:
		_check(ticks > 60 * 30 and ticks < 60 * 110, "A proper duel")
	await _frames(130)

# Steps out of the lane, rolls away from the halberd, and otherwise fights as against Zhang Jiao.
func _spar(ticks: int) -> void:
	if is_instance_valid(battle.boss) and battle.boss.alive():
		var here := game.player.position
		var gap := (here - _lu().position) * Vector3(1, 0, 1)
		var side := _lu().basis.x * signf(gap.dot(_lu().basis.x) + 0.01)
		if _lu().move == "Charge" and _lu().clock > 0.6 and gap.dot(_lu().basis.z) > -0.5 and absf(gap.dot(_lu().basis.x)) < 1.5:
			game.hud.stick = Vector2(side.x, side.z)
			if _lu().clock > 1.0:
				_press(&"dodge")
			return
	_fight_on(ticks)

func _run() -> void:
	seed(7)
	await _check_road()
	await _check_greetings()
	await _check_view()
	await _check_moves()
	await _check_gate()
	await _check_film()
	await _check_music()
	await _check_guards()
	await _siege(false)
	await _siege(true)
	await _bout(false, 4)
	await _bout(true, 4)
	await _bout(true, 7)
	battle.gear = {"blade": 3, "armor": 3, "flask": 3}
	await _bout(true, 5)
	_wipe()
	print("Lu Bu: %d checks, %d failures" % [count, failures])
	game.queue_free()
	await process_frame
	OS.delay_msec(120)
	await process_frame
	quit(1 if failures else 0)
