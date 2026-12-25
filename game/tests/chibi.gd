extends "res://tests/boss.gd"

# Episode three: the burning deck at Red Cliffs, Cao Cao's sailors, and Zhang Liao with bow and saber.
const Liao = preload("res://scripts/liao.gd")
const Blaze = preload("res://scripts/blaze.gd")

var again := false

func _initialize() -> void:
	Save.path = "user://test_chibi.json"
	_wipe()
	_run.call_deferred()

func _liao() -> Liao:
	return battle.boss as Liao

func _check_road() -> void:
	# A save from the end of episode two goes on by itself.
	_write(JSON.stringify({"schema_version": 1, "level": 7, "exp": 5, "coins": 75, "story": Main.PEACE}))
	await _reopen()
	_check(game.story == Main.PEACE and battle.level == 7, "The old ending is loaded")
	_check(game.goal() == World.KEEPER, "The star points at the keeper")
	await _talk(3)
	_check(game.story == Main.FLEET and game.world.area == World.RIVER and battle.foes.size() == 5, "A fast boat brings him to the river")
	await _walk_through(1)
	_check(game.world.area == World.VILLAGE and battle.foes.is_empty() and battle.blaze == null, "The gangway leads home")
	await _talk(3)
	battle.engaged = true
	battle.blaze.light(Vector3(5, 0, 3), 0)
	battle.blaze.patches[Blaze.patch(Vector3(5, 0, 3))].age = Blaze.WARN + 1.0
	var old := battle.blaze
	await _slay()
	_check(game.story == Main.BLAZE and battle.boss == null, "The sailors are beaten")
	await _frames(230)
	_check(_liao() != null and not _liao().armed, "Zhang Liao comes with his bow")
	_check(not is_instance_valid(old) and battle.blaze.live() == 0, "The first fire is gone with its flames")
	await _reopen()
	await _talk(2)
	_check(game.story == Main.BLAZE and battle.foes == [battle.boss], "The duel is remembered")
	game.player.position = Vector3(0, 0, 0)
	await _frames(3)
	_check(battle.parley and _liao().figure.face.speaking(), "He speaks first")
	var health := battle.hp
	await _frames(70)
	_check(battle.arrows.size() == 1, "And sends an arrow past")
	await _frames(100)
	_check(battle.parley and battle.hp == health and battle.blaze.live() == 0, "Which does no harm")
	_press(&"pause_game")
	await _frames(2)
	_check(battle.engaged and not battle.parley, "Esc starts the duel")
	battle.safe = 0
	battle.hp = 1
	battle.strike_hero(game.player.position + Vector3.FORWARD, 30, 1.0)
	await _frames(130)
	_check(game.world.area == World.VILLAGE and game.story == Main.BLAZE, "Losing the duel is no loss")
	await _talk(2)
	game.player.position = Vector3(0, 0, 0)
	await _frames(3)
	var coins := battle.coins
	await _slay()
	_check(battle.cleared and game.story == Main.HOMECOMING and battle.coins == coins + Battle.REWARDS.liao[1], "Zhang Liao is beaten and pays once")
	await _frames(60)
	await _walk_through(1)
	coins = battle.coins
	await _talk(3)
	_check(game.story == Main.LEGEND and battle.coins == coins + Main.BOUNTY[1], "Two kings pay")
	await _reopen()
	_check(game.story == Main.LEGEND, "The end is saved")
	coins = battle.coins
	for road: int in 2:
		await _talk(2)
		_check(game.hud.routes.visible, "Both roads stay open")
		game.hud.routes.get_child(road).pressed.emit()
		await _frames(2)
		_check(game.world.area == [World.PASS, World.RIVER][road] and battle.foes.size() == 5, "Road %d" % road)
		await _walk_through(1)
	_check(battle.coins == coins, "Unpaid by the keeper")
	await _talk(2)
	_press(&"pause_game")
	await _frames(2)
	_check(not paused and game.world.area == World.VILLAGE, "He may also stay")

func _deck(level := 7) -> void:
	battle.level = level
	battle.greeted = ["Zhang", "Lubu", "Liao"] as Array[String]
	game.story = Main.BLAZE
	game._travel(World.RIVER)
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
	battle.blaze.wait = 1000
	await _frames(2)

func _check_fire() -> void:
	await _deck()
	_liao().position = Vector3(11, 0.02, -7)
	var here := Blaze.middle(Vector2i(0, 2))
	game.player.position = here
	_check(battle.blaze.light(here, 0) and not battle.blaze.light(here, 0), "One patch burns once")
	await _frames(int(Blaze.WARN * 60) - 6)
	_check(battle.hp == battle.max_hp(), "Smoke is only a warning")
	await _frames(20)
	var singed := battle.hp
	_check(singed < battle.max_hp() and battle.safe == 0.0 and game.visual.action == &"", "Fire hurts without a stagger or a shield")
	_check(battle.strike_hero(here + Vector3.FORWARD, 30, 1.0) and battle.hp < singed, "A blow in the fire still lands")
	battle.hp = battle.max_hp()
	game.player.position = here + Vector3(2.0, 0, 0)
	await _frames(60)
	_check(battle.hp == battle.max_hp(), "One step aside is enough")
	await _frames(int(Blaze.BURN * 60))
	game.player.position = here
	await _frames(40)
	_check(battle.hp == battle.max_hp() and battle.blaze.live() == 0 and not battle.blaze.light(here, 3), "Charred planks are safe for a while")
	# However much is lit, most of the deck stays free.
	battle.blaze.patches.clear()
	game.player.position = Vector3(12.5, 0, 8.5)
	var most := 0
	for i in 60 * 20:
		if i % 20 == 0:
			battle.blaze.light(Vector3(randf_range(-12, 12), 0, randf_range(-7, 7)), 4)
		await physics_frame
		battle.hp = battle.max_hp()
		most = maxi(most, battle.blaze.live())
	_check(most > 8 and most <= Blaze.MOST, "At most %d patches burn" % most)
	# It spreads along the wind.
	battle.blaze.patches.clear()
	battle.blaze.light(Vector3(-8.5, 0, 0), 2)
	await _frames(int((Blaze.WARN + Blaze.SPREAD) * 60) + 10)
	_check(battle.blaze.patches.size() >= 2 and battle.blaze.patches.keys().all(func(spot: Vector2i) -> bool: return spot.x >= -5), "Downwind: %s" % [battle.blaze.patches.keys()])
	# Foes burn as well.
	battle.blaze.patches.clear()
	battle.boss.position = here
	battle.blaze.light(here, 0)
	battle.blaze.patches[Vector2i(0, 2)].age = Blaze.WARN
	var health: int = _liao().hp
	for i in 40:
		battle.boss.position = here
		await physics_frame
	_check(_liao().hp < health, "Zhang Liao is singed: %d" % (health - _liao().hp))
	# Death by fire is a death like any other.
	game.player.position = Blaze.middle(Vector2i(4, 2))
	battle.blaze.light(game.player.position, 0)
	battle.blaze.patches[Vector2i(4, 2)].age = Blaze.WARN
	battle.hp = 1
	await _frames(40)
	_check(game.visual.down, "Fire can kill")
	await _frames(130)
	_check(game.world.area == World.VILLAGE, "And he wakes up beside the well")
	# Victory puts it out.
	await _deck()
	battle.blaze.light(Vector3(5, 0, 0), 3)
	await _frames(150)
	await _slay()
	await _frames(50)
	_check(battle.cleared and battle.blaze.live() == 0, "The fire dies with the fight")

func _check_moves() -> void:
	# Three arrows; standing still is hit once and stands in smoke, a step aside is not.
	for aside: float in [0.0, 1.6]:
		await _deck()
		_liao()._begin("Shoot")
		await _frames(50)
		game.player.position.x = aside
		await _frames(70)
		_check((battle.hp < battle.max_hp()) == (aside == 0.0), "Arrows with the hero %.1f m aside" % aside)
		_check(battle.blaze.patches.size() == 3 and battle.arrows.is_empty(), "Each lights the deck: %d" % battle.blaze.patches.size())
	# Marks, then arrows from the sky.
	await _deck()
	_liao()._begin("Rain")
	await _frames(70)
	_check(battle.seals.size() == 4 and battle.seals.all(func(item: Dictionary) -> bool: return item.node.get_child_count() == 1), "Four marks")
	game.player.position = Vector3(11, 0, 7)
	await _frames(100)
	_check(battle.hp == battle.max_hp() and battle.seals.is_empty() and battle.blaze.patches.size() >= 3, "They miss him and light the deck")
	# He hops away from a hero who comes too near.
	await _deck()
	_liao().rest = 0
	game.player.position = _liao().position + Vector3(0, 0, 1.6)
	await _frames(40)
	_check(_liao().position.distance_to(game.player.position) > 2.4, "He makes room: %.1f m" % _liao().position.distance_to(game.player.position))
	# Half health: the saber.
	await _deck()
	_liao().hurt(_liao().hp / 2 + 5, Vector3.ZERO, true, 0.1)
	_check(_liao().move == "Roar" and not _liao().armed, "Half his health is gone")
	await _frames(100)
	_check(_liao().armed and battle.foes == [battle.boss] and battle.blaze.live() == 4, "He draws alone, and the rail burns: %d" % battle.blaze.live())
	await _frames(40)
	_liao().rest = 1000
	await _frames(20)
	_check(_liao().figure.clip in ["Stance", "Prowl"], "And keeps the saber out: %s" % _liao().figure.clip)
	for aside: float in [0.0, 1.8]:
		_liao().rest = 1000
		_liao().position = Vector3(0, 0.02, -3)
		_liao().rotation.y = 0
		game.player.position = Vector3(0, 0, 1.2)
		battle.hp = battle.max_hp()
		battle.safe = 0
		battle.blaze.patches.clear()
		_liao()._begin("Dash")
		await _frames(30)
		_check(_liao().lane.visible, "The lane is shown before the dash")
		game.player.position.x = aside
		await _frames(50)
		_check((battle.hp < battle.max_hp()) == (aside == 0.0), "Dash with the hero %.1f m aside: %d" % [aside, battle.max_hp() - battle.hp])
		_check(_liao().position.z > 1.8 and _liao().position.z < 6.5, "He comes through: %.1f" % _liao().position.z)
		_check(battle.blaze.patches.size() >= 2, "The deck smokes behind him")
		await _frames(60)
	for angle: float in [0.0, PI]:
		_liao().rest = 1000
		_liao()._begin("Slash")
		battle.blaze.patches.clear()
		battle.hp = battle.max_hp()
		var losses := 0
		var whole := battle.hp
		for i in 112:
			game.player.position = _liao().position + _liao().basis.z.rotated(Vector3.UP, angle) * 1.6
			battle.safe = 0
			await physics_frame
			losses += int(battle.hp < whole)
			whole = battle.hp
		_check(losses == (0 if angle else 3), "Slash at %.1f rad: %d hits" % [angle, losses])
	_liao().rest = 1000
	_liao().position = Vector3.ZERO
	battle.blaze.patches.clear()
	_liao()._begin("Brand")
	await _frames(70)
	_check(battle.blaze.patches.size() >= 5, "A ring of fire: %d" % battle.blaze.patches.size())
	# The rail stops a dash.
	await _deck()
	_liao().armed = true
	_liao().position = Vector3(0, 0.02, 5)
	game.player.position = Vector3(0, 0, 9)
	_liao()._begin("Dash")
	await _frames(100)
	_check(absf(_liao().position.z) < 10.0, "He stays on board: %s" % _liao().position)

func _check_sailors() -> void:
	game.story = Main.FLEET
	game._travel(World.RIVER)
	battle.engaged = true
	battle.blaze.wait = 1000
	for foe in battle.foes:
		foe.hold = 1000
	var pick := func(kind: String) -> Bandit: return battle.foes.filter(func(foe: Bandit) -> bool: return foe.kind == kind)[0]
	# The marine cuts twice.
	var marine: Bandit = pick.call("Marine")
	marine.hold = 0
	marine.position = Vector3(0, 0.02, 0)
	marine.rotation.y = 0
	marine._enter(Bandit.STRIKE)
	marine.figure.act("Attack")
	var losses := 0
	var whole := battle.hp
	for i in 80:
		game.player.position = marine.position + marine.basis.z
		battle.safe = 0
		await physics_frame
		losses += int(battle.hp < whole)
		whole = battle.hp
	_check(losses == 2, "Two sabers, two cuts: %d" % losses)
	marine.position = Vector3(-11, 0.02, -7)
	marine.hold = 1000
	# The mate pulls him close, unless he is on his guard.
	var mate: Bandit = pick.call("Mate")
	for guarded: bool in [false, true]:
		game.visual.reset_pose()
		battle.shove = Vector3.ZERO
		mate.hold = 0
		mate.position = Vector3(0, 0.02, 0)
		mate.rotation.y = 0
		mate._enter(Bandit.STRIKE)
		mate.figure.act("Attack")
		game.player.position = Vector3(0, 0, 2.0)
		battle.hp = battle.max_hp()
		battle.safe = 0
		if guarded:
			Input.action_press("guard")
		await _frames(74)
		Input.action_release("guard")
		_check(battle.hp < battle.max_hp() and (game.player.position.z < 1.75) == not guarded, "The anchor, guard %s: %.2f m" % [guarded, game.player.position.z])
		mate.hold = 1000
	mate.state = Bandit.HUNT
	battle._land(mate, Battle.CUTS[&"Attack"])
	_check(mate.state != Bandit.REEL, "A light cut does not move the mate")
	mate.position = Vector3(11, 0.02, -7)
	# The fire archer.
	var archer: Bandit = pick.call("Firebow")
	archer.hold = 0
	archer.position = Vector3(0, 0.02, -4)
	archer.rotation.y = 0
	battle.blaze.patches.clear()
	game.player.position = Vector3(0, 0, 2)
	archer._enter(Bandit.STRIKE)
	archer.figure.act("Attack")
	await _frames(66)
	game.player.position = Vector3(3, 0, 2)
	await _frames(50)
	_check(battle.blaze.patches.has(Blaze.patch(Vector3(0, 0, 2))), "The arrow lights the spot he stood on: %s" % [battle.blaze.patches.keys()])

# The special move with the deck on fire: everything waits for the film.
func _check_film() -> void:
	await _deck()
	battle.blaze.light(Vector3(5, 0, 0), 0)
	await _frames(20)
	battle.energy = 60
	var age: float = battle.blaze.patches[Blaze.patch(Vector3(5, 0, 0))].age
	_press(&"cinematic")
	_check(game.film != null and game.film.city.area == World.RIVER, "The film plays on the deck")
	await _frames(40)
	_check(absf(battle.blaze.patches[Blaze.patch(Vector3(5, 0, 0))].age - age) < 0.05, "The fire waits")
	_press(&"pause_game")
	await _frames(3)
	_check(game.film == null and _liao().hp < _liao().stats.hp, "The special move lands")

func _check_music() -> void:
	game.story = Main.FLEET
	game._travel(World.RIVER)
	_check(_heard() == ["music_chibi", "amb_river"], "The river has its own music: %s" % [_heard()])
	battle.alert()
	_check(_heard() == ["music_battle", "amb_river"], "The sailors are fought to the battle music")
	await _deck()
	battle.engaged = false
	battle.alert()
	_check(_heard() == ["music_liao", "amb_river"], "Zhang Liao has his own: %s" % [_heard()])
	game._travel(World.PASS)
	_check(_heard() == ["amb_camp", "music_hulao"], "Both chapters are known: %s" % [_heard()])
	game._travel(World.VILLAGE)

func _boarding(fighter: bool, level: int) -> void:
	battle.level = level
	game.story = Main.FLEET
	game._travel(World.VILLAGE)
	game._travel(World.RIVER)
	game.visual.reset_pose()
	battle.energy = 30
	game.player.position = Vector3(0, 0, 0)
	battle.alert()
	await _bout(fighter, level, "Sailors", 8, 90)

func _duel_with(fighter: bool, level: int) -> void:
	await _deck(level)
	battle.boss.rest = 0.5
	battle.blaze.wait = 4
	battle.energy = 30
	await _bout(fighter, level, "Zhang Liao", 30, 150)

func _bout(fighter: bool, level: int, who: String, least: int, longest: int) -> void:
	var ticks := 0
	var lowest := battle.hp
	var last := battle.hp
	var hits := {}
	var burning := 0
	var armed_at := 0
	while game.world.area == World.RIVER and not battle.cleared and not game.visual.down and ticks < 60 * 150:
		if fighter:
			_wary(ticks)
		var safe := battle.safe
		await physics_frame
		ticks += 1
		burning += battle.blaze.live()
		if battle.hp < last:
			var cause := "fire" if battle.safe <= safe else str(_liao().move) if is_instance_valid(battle.boss) else "sailors"
			hits[cause] = hits.get(cause, 0) + 1
		if not armed_at and is_instance_valid(battle.boss) and _liao().armed:
			armed_at = ticks
		last = battle.hp
		lowest = mini(lowest, battle.hp)
	game.hud.stick = Vector2.ZERO
	# Luck decides some bouts, and this fighter may push against a drum until time runs out. A fair fight is won within two tries.
	if fighter and not battle.cleared and not again:
		print("%s, level %d: lost once after %.1f s" % [who, level, ticks / 60.0])
		again = true
		await _frames(130)
		await call(&"_boarding" if who == "Sailors" else &"_duel_with", true, level)
		again = false
		return
	print("%s, level %d, %s: %s after %.1f s (saber from %.1f s), lowest HP %d/%d, potions %d, %.1f patches burning, hit by %s" % [who, level, "fighter" if fighter else "idle hero",
		"won" if battle.cleared else "lost", ticks / 60.0, armed_at / 60.0, lowest, battle.max_hp(), battle.potions, burning / float(ticks), hits])
	if fighter and not battle.cleared:
		print("  hero %s, still standing: %s, fire %s" % [game.player.position, battle.foes.map(func(foe: Bandit) -> Array: return [foe.kind, foe.hp, foe.state, foe.position]), battle.blaze.patches.keys()])
	_check(battle.cleared == fighter, "%s, level %d: skill wins, standing still loses" % [who, level])
	if fighter:
		_check(ticks > 60 * least and ticks < 60 * longest, "A proper fight")
	await _frames(130)

# Leaves smoke and fire at once, and steps out of the lane; otherwise fights as ever.
func _wary(ticks: int) -> void:
	var here := game.player.position
	var out := battle.blaze.shy(here, 1.25)
	if out != Vector3.ZERO:
		var way := (out + Vector3(-here.x, 0, -here.z) * 0.02).normalized()
		game.hud.stick = Vector2(way.x, way.z)
		if battle.blaze.burning(here):
			_press(&"dodge")
		return
	if is_instance_valid(battle.boss) and _liao().move == "Dash" and _liao().clock > 0.35:
		var gap := (here - _liao().position) * Vector3(1, 0, 1)
		if absf(gap.dot(_liao().basis.x)) < 1.4 and gap.dot(_liao().basis.z) > 0:
			var side := _liao().basis.x * signf(gap.dot(_liao().basis.x) + 0.01)
			game.hud.stick = Vector2(side.x, side.z)
			if _liao().clock > 0.7:
				_press(&"dodge")
			return
	# Arrows fly at the spot he stood on: step across their path at the last moment.
	if is_instance_valid(battle.boss) and _liao().move == "Shoot" and _liao().clock > 0.72 and not _liao().struck:
		_press(&"dodge")
		var to := _liao().position - here
		game.hud.stick = Vector2(-to.z, to.x).normalized()
		return
	_fight_on(ticks)

func _run() -> void:
	seed(7)
	await _check_road()
	await _check_fire()
	await _check_moves()
	await _check_sailors()
	await _check_film()
	await _check_music()
	await _boarding(false, 7)
	await _boarding(true, 7)
	await _duel_with(false, 7)
	await _duel_with(true, 7)
	await _duel_with(true, 10)
	battle.gear = {"blade": 3, "armor": 3, "flask": 3}
	await _boarding(true, 7)
	await _duel_with(true, 7)
	_wipe()
	print("Red Cliffs: %d checks, %d failures" % [count, failures])
	game.queue_free()
	await process_frame
	OS.delay_msec(120)
	await process_frame
	quit(1 if failures else 0)
