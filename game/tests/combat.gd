extends SceneTree

const Main = preload("res://scripts/main.gd")
const Save = preload("res://scripts/save.gd")
const Battle = preload("res://scripts/battle.gd")
const Bandit = preload("res://scripts/bandit.gd")
const SCENE := preload("res://scenes/Main.tscn")

var game: Main
var battle: Battle
var count := 0
var failures := 0

func _initialize() -> void:
	# Never the player's own save.
	Save.path = "user://test_combat.json"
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

# A fresh field with only the wanted bandits, none of which attack by themselves.
func _arena(kinds: Array, spots: Array) -> void:
	game.story = Main.BANDITS
	game._travel(Main.World.FIELD)
	game.visual.reset_pose()
	game.visual.rotation.y = PI
	game.player.position = Vector3(0, 0, 5)
	battle.hp = battle.max_hp()
	for foe: Bandit in battle.foes.duplicate():
		var i := kinds.find(foe.kind)
		if i < 0:
			battle.foes.erase(foe)
			foe.free()
			continue
		foe.position = game.player.position + spots[i]
		foe.rest = 1000
		foe.hp = 100000
		foe.state = Bandit.HUNT
		kinds[i] = ""
	battle.engaged = true
	await _frames(2)

func _loss(foe: Bandit) -> int:
	return 100000 - foe.hp

func _check_blade() -> void:
	await _arena(["Soldier"], [Vector3(0, 0, -1.3)])
	var foe := battle.foes[0]
	var energy := battle.energy
	_press(&"combo")
	await _frames(150)
	# 26 + 26 + floor(32 * 1.4) - 6
	_check(_loss(foe) == 26 + 26 + 38, "Each cut of a combo lands exactly once: %d" % _loss(foe))
	_check(battle.energy == energy + 15, "Every hit charges energy")
	await _arena(["Soldier"], [Vector3(0, 0, -1.3)])
	foe = battle.foes[0]
	battle.energy = 60
	_press(&"skill")
	await _frames(110)
	_check(_loss(foe) == 45 and battle.energy == 45, "Skill deals 160%% and costs 20: %d, %d" % [_loss(foe), battle.energy])
	battle.energy = 10
	_press(&"skill")
	_check(game.visual.action == &"", "Skill needs energy")
	await _arena(["Soldier", "Archer"], [Vector3(0, 0, -1.2), Vector3(0, 0, 1.6)])
	_press(&"swing")
	await _frames(50)
	for other in battle.foes:
		_check((_loss(other) > 0) == (other.kind == "Soldier"), "A cut only reaches the front: " + other.kind)
	await _arena(["Soldier"], [Vector3(0, 0, -4)])
	battle.foes[0].state = Bandit.CAMP
	battle.foes[0].hold = 10
	_press(&"swing")
	await _frames(50)
	_check(_loss(battle.foes[0]) == 0, "No hits out of reach")
	# Soft aim turns the hero towards a bandit at the side.
	await _arena(["Soldier"], [Vector3(1.4, 0, 0)])
	_press(&"swing")
	await _frames(50)
	_check(_loss(battle.foes[0]) == 26, "A swing turns to the nearest bandit")

func _check_shield() -> void:
	await _arena(["Shield"], [Vector3(0, 0, -1.3)])
	var foe := battle.foes[0]
	await _frames(20)
	_press(&"swing")
	await _frames(50)
	_check(_loss(foe) == 11 and foe.state == Bandit.HUNT, "Shield halves a light cut: %d" % _loss(foe))
	battle.energy = 60
	var before := _loss(foe)
	_press(&"swing")
	await _frames(6)
	_press(&"skill")
	await _frames(90)
	_check(_loss(foe) == before + 11 + 41, "A heavy cut opens the shield: %d, gap %.2f" % [_loss(foe) - before, foe.position.distance_to(game.player.position)])
	foe.state = Bandit.HUNT
	foe.rotation.y = PI
	_check(not foe.covers(game.player.position), "The shield does not cover the back")

func _check_defence() -> void:
	await _arena(["Soldier"], [Vector3(0, 0, -1.3)])
	var full := battle.hp
	battle.strike_hero(battle.foes[0].position, 18, 1.5)
	_check(full - battle.hp == 15 and game.visual.action == &"Hit", "A blow hurts and staggers")
	battle.strike_hero(battle.foes[0].position, 18, 1.5)
	_check(full - battle.hp == 15, "Brief safety after a blow")
	_press(&"swing")
	_check(game.visual.action == &"Hit", "Recoil locks out the swing")
	await _frames(60)
	_check(game.visual.action == &"", "Control returns before the safety ends")
	await _frames(20)
	full = battle.hp
	_press(&"guard")
	Input.action_press("guard")
	await _frames(20)
	battle.strike_hero(battle.foes[0].position, 18, 1.5)
	_check(full - battle.hp == 7 and game.visual.action == &"Guard", "Guard halves the blow and holds")
	_press(&"dodge")
	_check(game.visual.action == &"Dodge", "A dodge leaves the guard")
	Input.action_release("guard")
	await _frames(20)
	full = battle.hp
	battle.strike_hero(battle.foes[0].position, 18, 1.5)
	_check(full == battle.hp, "Dodging avoids the blow")
	await _frames(60)
	_press(&"swing")
	await _frames(6)
	_press(&"dodge")
	_check(game.visual.action == &"Dodge", "A dodge cancels a swing")
	await _frames(60)
	# A real bandit attack and a real arrow, against a hero who stands still.
	for kind: String in ["Soldier", "Shield", "Archer"]:
		await _arena([kind], [Vector3(0, 0, -5 if kind == "Archer" else -1.3)])
		full = battle.hp
		battle.foes[0].rest = 0
		await _frames(110)
		_check(battle.hp < full, kind + " lands a blow")
		print(kind, " deals ", full - battle.hp)
	# The same arrow stops at the cart.
	await _arena(["Archer"], [Vector3(0, 0, -5)])
	game.player.position = Vector3(0.87, 0, 1.2)
	battle.foes[0].position = Vector3(0.87, 0, -3.5)
	_check(not battle.clear_shot(battle.foes[0]), "Archers do not shoot through the cart")

func _check_dragon() -> void:
	for skip: bool in [true, false]:
		await _arena(["Soldier", "Archer"], [Vector3(0, 0, -2), Vector3(1, 0, -3)])
		battle.energy = 59
		_press(&"cinematic")
		_check(game.film == null, "The dragon needs full energy")
		battle.energy = 60
		_press(&"cinematic")
		_check(game.film != null and battle.energy == 0, "The dragon spends the energy")
		var clocks := battle.foes.map(func(foe: Bandit) -> float: return foe.clock)
		await _frames(30)
		_check(clocks == battle.foes.map(func(foe: Bandit) -> float: return foe.clock), "The fight waits for the film")
		if skip:
			_press(&"pause_game")
		else:
			await _frames(250)
		await _frames(3)
		_check(game.film == null and not paused, "The film ends")
		for foe in battle.foes:
			_check(_loss(foe) == 96 - foe.stats.def, "The dragon strikes once: %d" % _loss(foe))

func _check_rewards() -> void:
	await _arena(["Soldier", "Archer", "Shield"], [Vector3(0, 0, -2), Vector3(1, 0, -2), Vector3(-1, 0, -2)])
	battle.level = 1
	battle.exp_points = 0
	battle.coins = 0
	# Winning before finding the cart also settles the cart.
	game.story = Main.CART
	for foe in battle.foes:
		foe.hp = 1
	battle.dragon()
	await _frames(3)
	_check(battle.coins == 15 and battle.level == 2 and battle.exp_points == 0, "One reward for the whole group")
	_check(battle.hp == battle.max_hp() and battle.max_hp() == 155 and battle.atk() == 34, "Level two is stronger and healed")
	_press(&"cinematic")
	_check(game.film == null, "A late press does not start the full film")
	await _frames(200)
	_check(battle.coins == 15 and battle.foes.is_empty(), "No second reward, the fallen are gone")
	_check(game.story == Main.HUNT and game.hud.objective.contains("ค่าย") and not game.world.bar, "Victory opens the road north")
	game.player.position = Vector3(0, 0, 8.7)
	await _frames(3)
	_check(game.world.area == Main.World.VILLAGE and battle.foes.is_empty(), "Back to the village")
	_check(game.last_line.is_empty(), "Old news is cleared on the road")

func _check_defeat() -> void:
	await _arena(["Soldier"], [Vector3(0, 0, -1.3)])
	var purse := [battle.coins, battle.exp_points, battle.level]
	battle.hp = 1
	battle.strike_hero(battle.foes[0].position, 18, 1.5)
	_check(battle.hp == 0 and game.visual.down, "The hero falls")
	for action: StringName in [&"swing", &"dodge", &"cinematic", &"salute"]:
		_press(action)
	_check(game.visual.action == &"Defeat" and game.film == null, "No moves while down")
	await _frames(110)
	_check(game.world.area == Main.World.VILLAGE and not game.visual.down and battle.hp == battle.max_hp(), "Wakes up healed in the village")
	_check(game.player.position.distance_to(game.world.WELL) < 2.6, "Beside the well")
	_check(purse == [battle.coins, battle.exp_points, battle.level], "Defeat pays nothing and costs nothing")
	_press(&"swing")
	_check(game.visual.action == &"Attack", "Control returns")
	await _frames(60)

func _check_escape() -> void:
	game.story = Main.BANDITS
	game._travel(Main.World.FIELD)
	game.player.position = Vector3(0, 0, 7.1)
	await _frames(90)
	_check(battle.foes.size() == 4 and not battle.engaged, "Four bandits keep to their camp")
	game.player.position = Vector3(0, 0, -1.9)
	await _frames(40)
	_check(battle.engaged, "Bandits notice an intruder")
	game.open_menu("หยุดเกม")
	var spots := battle.foes.map(func(foe: Bandit) -> Vector3: return foe.position)
	await _frames(20)
	_check(spots == battle.foes.map(func(foe: Bandit) -> Vector3: return foe.position), "Menu freezes the bandits")
	game.open_menu("")
	await _frames(40)
	game.player.position = Vector3(0, 0, 8.7)
	await _frames(5)
	_check(game.world.area == Main.World.VILLAGE and battle.foes.is_empty() and not battle.engaged, "Leaving mid-fight is safe")
	await _frames(60)

# Plays a whole fight. masher swings at whatever is near; otherwise the hero stands still.
func _fight(masher: bool) -> void:
	battle.level = 1
	battle.exp_points = 0
	battle.energy = 30
	game.story = Main.BANDITS
	game._travel(Main.World.FIELD)
	battle.hp = battle.max_hp()
	game.visual.reset_pose()
	game.player.position = Vector3(-1.6, 0, -1.5)
	var purse := battle.coins
	var ticks := 0
	var busiest := 0
	var lowest := battle.hp
	while game.world.area == Main.World.FIELD and not battle.cleared and ticks < 60 * 90:
		if masher:
			var near: Bandit
			for foe in battle.foes:
				if foe.alive() and (not near or foe.position.distance_to(game.player.position) < near.position.distance_to(game.player.position)):
					near = foe
			if near and game.visual.action == &"":
				var to := near.position - game.player.position
				game.hud.stick = Vector2(to.x, to.z).normalized() * 0.9
				if to.length() < 1.7:
					_press(&"swing")
			elif near and ticks % 12 == 0:
				_press(&"swing")
		lowest = mini(lowest, battle.hp)
		busiest = maxi(busiest, battle.foes.filter(func(foe: Bandit) -> bool: return foe.state == Bandit.STRIKE).size())
		await physics_frame
		ticks += 1
	game.hud.stick = Vector2.ZERO
	print("%s: %s after %.1f s, lowest HP %d/%d, energy %d, at most %d attackers" % ["Masher" if masher else "Idle hero", "won" if battle.cleared else "lost", ticks / 60.0, lowest, 145, battle.energy, busiest])
	_check(battle.cleared == masher, "Swinging wins, standing still loses")
	_check(battle.coins == purse + (15 if masher else 0), "Reward only for the win")
	_check(busiest <= 3, "Attackers take turns")
	await _frames(130)

func _run() -> void:
	seed(7)
	game = SCENE.instantiate()
	root.add_child(game)
	await _frames(4)
	battle = game.battle
	# The same fights with another general: add -- zhang or -- zhao to the command.
	for name: String in OS.get_cmdline_user_args():
		game._cast(["guan", "zhang", "zhao"].find(name))
	_check(Battle.damage(32, 1.6, 6) == 45 and Battle.damage(32, 1.6, 6, 0.5) == 22 and Battle.damage(1, 1, 99) == 1, "Damage formula of the P2 brief")
	await _check_blade()
	await _check_shield()
	await _check_defence()
	await _check_dragon()
	await _check_rewards()
	await _check_defeat()
	await _check_escape()
	await _fight(false)
	await _fight(true)
	print("Combat: %d checks, %d failures" % [count, failures])
	game.queue_free()
	await process_frame
	OS.delay_msec(120)
	await process_frame
	quit(1 if failures else 0)
