extends Node3D

# Hit detection, rewards and defeat for the field encounter. main.gd steps this after moving the hero.
const Bandit = preload("res://scripts/bandit.gd")
const Boss = preload("res://scripts/boss.gd")
const LuBu = preload("res://scripts/lu_bu.gd")
const Blaze = preload("res://scripts/blaze.gd")
const Liao = preload("res://scripts/liao.gd")
const GuanYu = preload("res://scripts/guan_yu.gd")
const World = preload("res://scripts/world.gd")
const Sound = preload("res://scripts/sound.gd")
const THAI := preload("res://assets/fonts/NotoSansThai.ttf")
const OMEN := preload("res://shaders/omen.gdshader")
const BOLT := preload("res://shaders/bolt.gdshader")
const STAR := preload("res://shaders/star.gdshader")
const FLAME := preload("res://shaders/flame.gdshader")
const DEF := 12
const SCORES := {World.VILLAGE: "village", World.FIELD: "field", World.CAMP: "camp", World.PASS: "hulao", World.RIVER: "chibi"}
const MAX_ENERGY := 60
const SKILL_COST := 20
const ENERGY_PER_HIT := 5
# EXP and coins for each group.
const REWARDS := {"bandits": [30, 15], "boss": [100, 60], "guards": [90, 60], "lubu": [250, 200], "fleet": [160, 120], "liao": [400, 300]}
const POTIONS := 3
# What each step of the shop adds, and what the steps cost. The first fight pays for exactly one.
const GEAR := {"blade": 3, "armor": 15, "flask": 1}
const PRICES := [15, 60, 120]
const POTION := 0.35
const MAX_LEVEL := 10
const DRAGON_POWER := 3.0
# Damage factor, knock-back in m/s, bite in seconds. A heavy cut opens a raised shield.
const CUTS := {
	&"Attack": [1.0, 2.6, 0.05, false], &"ReturnSlash": [1.0, 2.6, 0.05, false],
	&"Cleave": [1.4, 5.0, 0.09, true], &"Skill": [1.6, 5.5, 0.1, true],
}
const CAMP := [["Shield", 0.0, -4.7], ["Soldier", -1.75, -5.3], ["Soldier", 1.75, -5.5], ["Archer", 0.3, -7.3]]
const GUARDS := [["Captain", 0.0, -5.0], ["Pike", -2.2, -4.6], ["Pike", 2.2, -4.6], ["Crossbow", -3.6, -6.6], ["Crossbow", 3.6, -6.6]]
const FLEET := [["Mate", 0.0, -5.0], ["Marine", -2.4, -4.4], ["Marine", 2.4, -4.4], ["Firebow", -4.4, -6.4], ["Firebow", 4.4, -6.4]]
const CRIES := {"bandits": "โจรโพกผ้าเหลืองบุก!", "guards": "ทหารตั๋งโต๊ะเข้าโจมตี!", "fleet": "ทหารเรือโจโฉบุก!  ระวังพื้นเรือติดไฟ"}
const GUARD_FACTOR := 0.5
const BLADE_REACH := 0.22
const BODY := 0.3
const ARROW_SPEED := 9.5
const TALISMAN_SPEED := 6.2
const SEAL_RADIUS := 1.15
# Fire bites this often, and takes this share of the hero's health or of his attack from a foe.
const SCORCH := 0.55
const SINGE := 0.045
const ROAST := 0.4

var world: World
var player: CharacterBody3D
var visual: GuanYu
var sound := Sound.new()
var foes: Array[Bandit] = []
var arrows: Array[Node3D] = []
var level := 1
var exp_points := 0
var coins := 0
var hp := 145
var energy := 30
var engaged := false
var cleared := false
var safe := 0.0
var shake := 0.0
var hurt_glow := 0.0
var fallen := 0.0
var cut: Array[Bandit] = []
var aim: Bandit
var arrow_mesh: Mesh
var talisman_mesh: Mesh
# Who stands in this area: "bandits", "guards", "fleet", "boss", "lubu", "liao" or nobody.
var group := ""
var boss: Boss
# Each boss speaks once per visit to the game, before the first fight.
var greeted: Array[String] = []
var parley := false
var potions := POTIONS
var gear := {"blade": 0, "armor": 0, "flask": 0}
var sip := 0.0
var shove := Vector3.ZERO
# Seals on the ground and the bolts that answer them. Stepped here, so menus and films freeze them.
var seals: Array[Dictionary] = []
var bolts: Array[Dictionary] = []
# The burning deck of Red Cliffs, or nothing.
var blaze: Blaze
var heat := 0.0
var grit: Dictionary[String, StandardMaterial3D] = {}

signal told(text: String, seconds: float)
signal won
signal met
signal changed

func _ready() -> void:
	add_child(sound)
	var library := Bandit.CAST.instantiate()
	arrow_mesh = (library.find_child("Arrow") as MeshInstance3D).mesh
	talisman_mesh = (library.find_child("Talisman") as MeshInstance3D).mesh
	library.free()
	grit["spark"] = _grit(BaseMaterial3D.BLEND_MODE_ADD, 0.25)
	grit["dust"] = _grit(BaseMaterial3D.BLEND_MODE_MIX, 0.0)

func setup(where: World, body: CharacterBody3D, hero: GuanYu) -> void:
	world = where
	player = body
	wear(hero)

func wear(hero: GuanYu) -> void:
	visual = hero
	visual.began.connect(_began)
	visual.stepped.connect(func() -> void: sound.play({World.VILLAGE: "step_stone", World.RIVER: "step_wood"}.get(world.area, "step_grass")))

# --- rules ----------------------------------------------------------------------

static func damage(atk: int, power: float, def: int, factor := 1.0) -> int:
	return maxi(1, floori(maxi(1, floori(atk * power) - def) * factor))

func max_hp() -> int:
	return 145 + 10 * (level - 1) + gear.armor * GEAR.armor

func atk() -> int:
	return 32 + 2 * (level - 1) + gear.blade * GEAR.blade

func max_potions() -> int:
	return POTIONS + gear.flask * GEAR.flask

# The next step of one kind, or 0 when there is none left.
func price(kind: String) -> int:
	return PRICES[gear[kind]] if gear[kind] < PRICES.size() else 0

func can_shop() -> bool:
	return gear.keys().any(func(kind: String) -> bool: return price(kind) > 0 and price(kind) <= coins)

func buy(kind: String) -> bool:
	var cost := price(kind)
	if cost == 0 or cost > coins:
		return false
	coins -= cost
	gear[kind] += 1
	if kind == "armor":
		hp += GEAR.armor
	elif kind == "flask":
		potions += GEAR.flask
	sound.play("coin" if kind == "flask" else "forge")
	changed.emit()
	return true

func living() -> int:
	return foes.reduce(func(n: int, foe: Bandit) -> int: return n + int(foe.alive()), 0)

func fighting() -> bool:
	return living() > 0

func enter_area(who := "") -> void:
	# load_area has already freed everything that lived in the old area.
	foes.clear()
	arrows.clear()
	cut.clear()
	aim = null
	engaged = false
	cleared = false
	parley = false
	seals.clear()
	bolts.clear()
	boss = null
	shove = Vector3.ZERO
	safe = 0
	group = who
	heat = 0
	# The second enemy of an area arrives without loading it again.
	if is_instance_valid(blaze):
		blaze.queue_free()
	blaze = null
	if world.area == World.RIVER:
		blaze = Blaze.new()
		blaze.caught.connect(func(at: Vector3) -> void:
			sound.play("fire", 0.8)
			burst("spark", at + Vector3.UP * 0.2, Color("ff9a3c"), 10, 3.0))
		world.add_child(blaze)
	if world.area in [World.PASS, World.RIVER]:
		sound.learn(SCORES[world.area])
	sound.enter(SCORES[world.area])
	if world.area == World.VILLAGE:
		hp = max_hp()
		potions = max_potions()
		changed.emit()
	if group in CRIES:
		for post: Array in {"bandits": CAMP, "guards": GUARDS, "fleet": FLEET}[group]:
			_post(post[0], Vector3(post[1], 0.02, post[2]))
	elif group == "boss":
		boss = Boss.new()
		_place(boss, World.BOSS)
	elif group == "lubu":
		boss = LuBu.new()
		_place(boss, World.RIDER)
	elif group == "liao":
		boss = Liao.new()
		_place(boss, World.RIDER)

func _post(kind: String, at: Vector3) -> Bandit:
	var foe := Bandit.new()
	foe.kind = kind
	_place(foe, at)
	return foe

func _place(foe: Bandit, at: Vector3) -> void:
	foe.level = level
	foe.position = at
	foes.append(foe)
	world.add_child(foe)

func alert() -> void:
	if engaged or parley or cleared:
		return
	if boss and boss.kind not in greeted:
		greeted.append(boss.kind)
		parley = true
		# An early blow may have roused him. He speaks first.
		boss._enter(Bandit.CAMP)
		met.emit()
		return
	engaged = true
	sound.play("alert")
	sound.track = group if group in ["lubu", "liao"] else "boss" if boss else "battle"
	told.emit(boss.cry if boss else CRIES[group], 1.6)
	for foe in foes:
		foe.provoke()

func _busy(shooting: bool, limit: int) -> bool:
	var count := 0
	for foe in foes:
		if foe.shoots() == shooting and (foe.pressing or foe.state == Bandit.STRIKE):
			count += 1
	return count >= limit

# Two blades and one bow may threaten at a time.
func may_press() -> bool:
	return not _busy(false, 2)

func may_shoot() -> bool:
	return not _busy(true, 1)

# Bandits keep apart from each other and from the hero.
func elbow_room(foe: Bandit) -> Vector3:
	var push := Vector3.ZERO
	for other in foes:
		if other != foe and other.alive():
			push += _apart(foe.position - other.position, 0.425 * (foe.bulk + other.bulk))
	if blaze:
		push += blaze.shy(foe.position, 1.15) * 3.2
	var line := foe.trunk()
	var hero := Vector2(player.position.x, player.position.z)
	var gap := Geometry2D.get_closest_point_to_segment(hero, line[0], line[1]) - hero
	return push + _apart(Vector3(gap.x, 0, gap.y), 0.72 * foe.bulk) * 1.5

func _apart(gap: Vector3, room: float) -> Vector3:
	gap.y = 0
	var d := gap.length()
	return Vector3.ZERO if d >= room else (gap / d if d > 0.01 else Vector3.RIGHT) * (room - d) * 7.0

# --- the hero strikes ---------------------------------------------------------------

func _began(clip: StringName) -> void:
	cut.clear()
	aim = null
	if not GuanYu.SWINGS.has(clip):
		if clip == &"Dodge":
			sound.play("roll")
			burst("dust", player.position + Vector3.UP * 0.1, Color("c8b492"), 8, 1.6)
		return
	sound.play("swing2" if CUTS[clip][3] else "swing1", 0.72 if clip == &"Skill" else 1.0)
	if clip == &"Skill" and fighting():
		energy = maxi(0, energy - SKILL_COST)
		changed.emit()
	# Turn to the nearest bandit, preferring the way the hero already faces.
	var best := 3.4
	for foe in foes:
		if not foe.alive():
			continue
		var to := foe.position - player.position
		var score := to.length() + absf(angle_difference(visual.rotation.y, atan2(to.x, to.z))) * 0.55
		if to.length() < 3.0 and score < best:
			best = score
			aim = foe

# Steps in while the blade is still rising.
func lunge() -> Vector3:
	if not aim or not aim.alive() or not visual.winding_up() or visual.hold > 0:
		return Vector3.ZERO
	var to := aim.position - player.position
	to.y = 0
	return to.normalized() * 3.4 if to.length() > 1.15 * aim.bulk else Vector3.ZERO

func _swing(delta: float) -> void:
	if not GuanYu.SWINGS.has(visual.action):
		return
	if aim and aim.alive() and visual.winding_up():
		var to := aim.position - player.position
		visual.rotation.y = lerp_angle(visual.rotation.y, atan2(to.x, to.z), 1.0 - exp(-16.0 * delta))
	var blade := visual.blade()
	if blade.is_empty():
		return
	var from := Vector2(blade[0].x, blade[0].z)
	var tip := Vector2(blade[1].x, blade[1].z)
	tip += (tip - from).normalized() * BLADE_REACH
	for foe in foes:
		if not foe.alive() or foe in cut:
			continue
		var line := foe.trunk()
		var touch := Geometry2D.get_closest_points_between_segments(from, tip, line[0], line[1])
		if touch[0].distance_to(touch[1]) < BODY * foe.bulk + 0.08:
			cut.append(foe)
			_land(foe, CUTS[visual.action])

func _land(foe: Bandit, blow: Array) -> void:
	var blocked: bool = foe.covers(player.position) and not blow[3]
	var push := (foe.position - player.position) * Vector3(1, 0, 1)
	push = push.normalized() * float(blow[1]) * (0.5 if blocked else 1.0)
	_wound(foe, float(blow[0]), blocked, push, float(blow[2]))
	visual.hold = blow[2]
	shake = maxf(shake, 0.9 if blow[3] else 0.4)
	energy = mini(MAX_ENERGY, energy + ENERGY_PER_HIT)
	changed.emit()

func _wound(foe: Bandit, power: float, blocked: bool, push: Vector3, pause: float) -> void:
	var amount := damage(atk(), power, foe.stats.def, GUARD_FACTOR if blocked else 1.0)
	foe.provoke()
	foe.hurt(amount, push, not blocked, pause)
	alert()
	var at := foe.position + (Vector3.UP * 0.75 - push.normalized() * 0.22) * foe.bulk
	var top := foe.position + Vector3.UP * (foe.crown() - 1.36)
	if blocked:
		sound.play("block")
		burst("spark", at, Color("ffe9a0"), 10, 3.2)
		number(top, str(amount), Color("b9d4e6"), 0.8)
	else:
		sound.play("hit2" if power > 1.2 else "hit1")
		sound.play("boss_hurt" if foe == boss else "foe_hurt" if foe.alive() else "foe_die")
		burst("spark", at, Color("ffd27a") if power < 1.2 else visual.hue.lightened(0.4), 18 if power > 1.2 else 12, 4.6)
		number(top, str(amount), Color("ffd84f") if power > 1.2 else Color.WHITE, 1.2 if power > 1.2 else 1.0)

# The spirit of the weapon falls on every enemy once.
func dragon() -> void:
	visual.reset_pose()
	safe = 1.0
	shake = 2.0
	for foe in foes:
		if foe.alive():
			var push := (foe.position - player.position) * Vector3(1, 0, 1)
			_wound(foe, DRAGON_POWER, false, push.normalized() * 6.0, 0.12)
			if visual.blast == "dust":
				burst("dust", foe.position + Vector3.UP * 0.2, Color("d9b27c"), 26, 5.0)
				burst("spark", foe.position + Vector3.UP * 0.3, visual.hue, 10, 4.0)
			else:
				burst("spark", foe.position + Vector3.UP * 0.5, visual.hue.lightened(0.25), 30, 6.0)
	sound.play("hit2", 0.8)

# --- the bandits strike ---------------------------------------------------------------

# True if the blow went home: not dodged, not caught on the guard.
func strike_hero(from: Vector3, power: int, factor: float) -> bool:
	if visual.down or safe > 0:
		return false
	if visual.action == &"Dodge":
		number(player.position, "หลบ", Color("9fdcff"), 0.8)
		safe = 0.25
		return false
	var push := ((player.position - from) * Vector3(1, 0, 1)).normalized()
	var at := player.position + Vector3.UP * 0.75 - push * 0.3
	var guarded := visual.action == &"Guard"
	var amount := damage(power, factor, DEF, GUARD_FACTOR if guarded else 1.0)
	hp = maxi(0, hp - amount)
	safe = 0.3 if guarded else 0.95
	number(player.position, str(amount), Color("a9cdf0") if guarded else Color("ff6a55"), 0.85 if guarded else 1.1)
	changed.emit()
	if guarded:
		sound.play("block", 1.15)
		burst("spark", at, Color("bfe0ff"), 10, 3.0)
		shake = maxf(shake, 0.4)
	else:
		sound.play("hurt")
		burst("spark", at, Color("ff9a6a"), 10, 3.0)
		hurt_glow = 1.0
		shake = maxf(shake, 1.0)
		# A committed swing is not interrupted.
		if not GuanYu.SWINGS.has(visual.action):
			visual.flinch()
	_check_fall()
	return not guarded

func _check_fall() -> void:
	if hp == 0:
		visual.collapse()
		fallen = 0
		sound.play("lose")
		sound.track = ""
		told.emit("พ่ายแพ้", 3.0)

# Fire takes a little at a time from anyone who stands in it. It never throws the hero off balance and never shields him from a blow.
func _burn(delta: float) -> void:
	blaze.step(delta, engaged and not cleared and not visual.down)
	heat -= delta
	if heat > 0:
		return
	heat = SCORCH
	if not visual.down and visual.action != &"Dodge" and blaze.burning(player.position):
		hp = maxi(0, hp - ceili(max_hp() * SINGE))
		hurt_glow = maxf(hurt_glow, 0.7)
		sound.play("fire", 1.2)
		number(player.position, str(ceili(max_hp() * SINGE)), Color("ff9a3c"), 0.9)
		changed.emit()
		_check_fall()
	for foe in foes:
		if foe.alive() and foe.state != Bandit.CAMP and blaze.burning(foe.position):
			foe.hurt(roundi(atk() * ROAST), foe.knock, false, 0.0)
			number(foe.position + Vector3.UP * (foe.crown() - 1.36), str(roundi(atk() * ROAST)), Color("ff9a3c"), 0.8)
			if not foe.alive():
				sound.play("foe_die")

func _chest(foe: Bandit) -> Vector3:
	return foe.position + foe.basis * Vector3(-0.09, 0.76, 0.3)

func clear_shot(foe: Bandit) -> bool:
	return _wall(_chest(foe), player.position + Vector3.UP * 0.76).is_empty()

func _wall(from: Vector3, to: Vector3) -> Dictionary:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, 1))

func loose(foe: Bandit) -> void:
	sound.play("arrow")
	var arrow := MeshInstance3D.new()
	arrow.mesh = arrow_mesh
	arrow.material_override = foe.figure.fabric
	_launch(arrow, _chest(foe), foe.rotation.y, ARROW_SPEED, 1.3, [foe.stats.atk, foe.stats.power])

# A burning arrow comes down on the spot it was aimed at and sets light to the deck there.
func loose_fire(foe: Bandit, at: Vector3, blow: Array, fuel: int) -> void:
	sound.play("arrow", 0.9)
	var arrow := _fire_arrow(foe)
	var from := _chest(foe) + Vector3.UP * 0.12
	var flat := (at - from) * Vector3(1, 0, 1)
	_launch(arrow, from, atan2(flat.x, flat.z), ARROW_SPEED, maxf(flat.length(), 1.0) / ARROW_SPEED, blow)
	arrow.rotation.x = atan2(from.y - 0.1, maxf(flat.length(), 1.0))
	arrow.set_meta("fuel", fuel)

func _fire_arrow(foe: Bandit) -> MeshInstance3D:
	var arrow := MeshInstance3D.new()
	arrow.mesh = arrow_mesh
	arrow.material_override = foe.figure.fabric
	arrow.add_child(_torch(Vector3(0.42, 0.5, 1), Vector3(0, -0.08, 0.42)))
	return arrow

func _torch(size: Vector3, at: Vector3) -> MeshInstance3D:
	var fire := MeshInstance3D.new()
	var card := QuadMesh.new()
	card.size = Vector2.ONE
	card.center_offset.y = 0.5
	fire.mesh = card
	fire.scale = size
	fire.position = at
	fire.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var paint := World.Scenery.paint(FLAME)
	paint.set_shader_parameter("phase", randf())
	fire.material_override = paint
	return fire

func cast_talisman(from: Bandit, spread: float, power: float) -> void:
	var paper := MeshInstance3D.new()
	paper.mesh = talisman_mesh
	paper.material_override = from.figure.fabric
	paper.add_child(_torch(Vector3(0.62, 0.72, 1), Vector3(0, -0.2, 0)))
	var yaw := from.rotation.y + spread
	_launch(paper, from.position + Vector3(sin(yaw) * 0.6, 0.8, cos(yaw) * 0.6), yaw, TALISMAN_SPEED, 1.9, [from.stats.atk, power])

func _launch(arrow: Node3D, at: Vector3, yaw: float, speed: float, life: float, blow: Array) -> void:
	arrow.position = at
	arrow.rotation.y = yaw
	arrow.set_meta("speed", speed)
	arrow.set_meta("life", life)
	arrow.set_meta("atk", blow)
	world.add_child(arrow)
	arrows.append(arrow)

# A blow into the ground: it hurts within radius of the spot, not only where the weapon passes.
func slam(at: Vector3, radius: float, blow: Array) -> void:
	sound.play("foe_swing", 0.7)
	sound.play("hit2", 0.6)
	shake = maxf(shake, 0.9)
	burst("dust", at + Vector3.UP * 0.12, Color("cdb48c"), 18, 3.6 * radius)
	if Vector2(at.x - player.position.x, at.z - player.position.z).length() < radius:
		strike_hero(at, blow[0], blow[1])

# --- lightning ------------------------------------------------------------------------

# A seal marks the ground, then lightning strikes it. An empty blow is only for show.
# With "quake" the ground is struck by a blow instead, and with "fire" by a burning arrow from the sky.
func seal(at: Vector3, delay: float, blow: Array, kind := "", archer: Bandit = null) -> void:
	var paint := ShaderMaterial.new()
	paint.shader = OMEN
	var ring := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2.ONE * SEAL_RADIUS * 2.0
	ring.mesh = plane
	ring.material_override = paint
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Seals never lie exactly in one plane, so overlapping ones do not flicker.
	ring.position = Vector3(at.x, 0.03 + 0.004 * (seals.size() % 8), at.z)
	world.add_child(ring)
	seals.append({"node": ring, "paint": paint, "left": delay, "delay": delay, "blow": blow, "kind": kind})
	if archer:
		# Hangs from the mark, so it is gone when the mark is.
		var arrow := _fire_arrow(archer)
		arrow.rotation.x = PI / 2
		arrow.position.y = 40
		ring.add_child(arrow)

func _storm(delta: float) -> void:
	for item: Dictionary in seals.duplicate():
		item.left -= delta
		item.paint.set_shader_parameter("fill", clampf(1.0 - item.left / item.delay, 0.0, 1.0))
		if item.kind == "fire" and item.node.get_child_count() > 0:
			item.node.get_child(0).position.y = 0.4 + maxf(0.0, item.left) * 24.0
		if item.left > 0:
			continue
		var at: Vector3 = item.node.position
		seals.erase(item)
		item.node.queue_free()
		if item.kind == "quake":
			slam(at, SEAL_RADIUS, item.blow)
			continue
		if item.kind == "fire":
			sound.play("fire")
			burst("spark", at + Vector3.UP * 0.2, Color("ff9a3c"), 14, 4.0)
			if Vector2(at.x - player.position.x, at.z - player.position.z).length() < SEAL_RADIUS:
				strike_hero(at, item.blow[0], item.blow[1])
			if blaze:
				blaze.light(at, 1)
			continue
		_flash(at)
		if item.blow and Vector2(at.x - player.position.x, at.z - player.position.z).length() < SEAL_RADIUS:
			strike_hero(at, item.blow[0], item.blow[1])
	for item: Dictionary in bolts.duplicate():
		item.age += delta / 0.34
		item.paint.set_shader_parameter("age", item.age)
		if item.age >= 1.0:
			bolts.erase(item)
			item.node.queue_free()

func _flash(at: Vector3) -> void:
	sound.play("thunder", randf_range(0.9, 1.1))
	shake = maxf(shake, 0.9)
	burst("spark", at + Vector3.UP * 0.15, Color("ffd76a"), 20, 5.0)
	burst("dust", at + Vector3.UP * 0.1, Color("a08a78"), 6, 1.6)
	var paint := World.Scenery.paint(BOLT)
	paint.set_shader_parameter("seed", randf())
	var node := MeshInstance3D.new()
	var card := QuadMesh.new()
	card.size = Vector2(2.6, 7.0)
	card.center_offset.y = 3.5
	node.mesh = card
	node.material_override = paint
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position = at
	world.add_child(node)
	bolts.append({"node": node, "paint": paint, "age": 0.0})

# At half health the boss calls for help and throws the hero back.
func rally(from: Bandit) -> void:
	sound.play("roar")
	shake = maxf(shake, 1.6)
	told.emit("เตียวก๊กคลั่ง! เรียกทหารมาช่วย", 2.0)
	var gap := (player.position - from.position) * Vector3(1, 0, 1)
	if gap.length() < 3.4:
		shove = gap.normalized() * 7.0
	for side: int in [-1, 1]:
		var at := from.position + from.basis * Vector3(1.9 * side, 0, 0.4)
		at = Vector3(clampf(at.x, -8.0, 8.0), 0.02, clampf(at.z, -5.2, 7.0))
		burst("dust", at + Vector3.UP * 0.4, Color("ffcf6a"), 16, 2.2)
		_post("Soldier", at).provoke()

func drink() -> void:
	if visual.down or sip > 0:
		return
	if potions == 0:
		told.emit("ยาหมดแล้ว  กลับหมู่บ้านเพื่อเติมยา", 1.4)
		return
	if hp == max_hp():
		told.emit("ชีวิตยังเต็มอยู่", 1.0)
		return
	var gain := mini(roundi(max_hp() * POTION), max_hp() - hp)
	potions -= 1
	hp += gain
	sip = 0.8
	sound.play("heal")
	number(player.position, "+%d" % gain, Color("7dff9a"), 1.1)
	burst("spark", player.position + Vector3.UP * 0.7, Color("6dff9c"), 16, 2.6)
	changed.emit()

func _fly(delta: float) -> void:
	for arrow: Node3D in arrows.duplicate():
		var next := arrow.position + arrow.basis.z * float(arrow.get_meta("speed")) * delta
		var life: float = arrow.get_meta("life") - delta
		arrow.set_meta("life", life)
		var gap := Vector2(next.x - player.position.x, next.z - player.position.z).length()
		var hit := gap < BODY + 0.06 and not visual.down
		if hit and visual.action != &"Dodge":
			var blow: Array = arrow.get_meta("atk")
			strike_hero(arrow.position, blow[0], blow[1])
		elif hit:
			hit = false
		var wall := _wall(arrow.position, next + arrow.basis.z * 0.4)
		if wall:
			burst("dust", wall.position, Color("d8c08a"), 5, 1.2)
		arrow.position = next
		if hit or wall or life <= 0:
			if arrow.has_meta("fuel") and blaze:
				blaze.light(next, arrow.get_meta("fuel"))
			arrows.erase(arrow)
			arrow.queue_free()

# --- each physics tick -------------------------------------------------------------------

func step(delta: float) -> void:
	safe = maxf(0.0, safe - delta)
	sip = maxf(0.0, sip - delta)
	shove *= exp(-6.0 * delta)
	shake = maxf(0.0, shake - delta * 4.5)
	hurt_glow = maxf(0.0, hurt_glow - delta * 1.8)
	if visual.down:
		fallen += delta
	_swing(delta)
	for foe: Bandit in foes.duplicate():
		foe.step(delta, self)
		if not foe.alive() and foe.clock > foe.linger:
			burst("dust", foe.position + Vector3.UP * 0.2, Color("dcc794"), 14, 1.6)
			foes.erase(foe)
			foe.queue_free()
	_fly(delta)
	_storm(delta)
	if blaze:
		_burn(delta)
	if engaged and not cleared and not visual.down and (not boss.alive() if boss else living() == 0):
		_win()

func _win() -> void:
	cleared = true
	engaged = false
	# Without their leader the rest give up.
	for foe in foes:
		if foe.alive():
			foe.hurt(foe.hp, Vector3.ZERO, false, 0.0)
	for item in seals:
		item.node.queue_free()
	seals.clear()
	for arrow in arrows:
		arrow.queue_free()
	arrows.clear()
	hp = max_hp()
	sound.play("win")
	sound.track = SCORES[world.area]
	told.emit("ชนะ!   " + gain(REWARDS[group][0], REWARDS[group][1]), 4.0)
	won.emit()

# Adds EXP and coins, and returns the news for the banner.
func gain(more_exp: int, more_coins: int) -> String:
	exp_points += more_exp
	coins += more_coins
	var before := level
	while level < MAX_LEVEL and exp_points >= 30 * level:
		exp_points -= 30 * level
		level += 1
	if level > before:
		hp = max_hp()
	changed.emit()
	var text := "EXP +%d   เงิน +%d" % [more_exp, more_coins]
	return text + ("\nเลเวล %d   ชีวิตและพลังโจมตีเพิ่มขึ้น" % level if level > before else "")

# --- feedback --------------------------------------------------------------------------------

# One of everything that can flash up in a fight, for the first drawing behind the loading cover.
func rehearse(at: Vector3) -> void:
	burst("spark", at, Color.WHITE, 4, 1.0)
	burst("dust", at, Color.WHITE, 4, 1.0)
	number(at, "0", Color.WHITE, 1.0)
	seal(at, 0.5, [])
	_flash(at)
	if blaze:
		blaze.light(at, 0)
		blaze.light(at + Vector3.RIGHT * 2.0, 0)
		blaze.patches[Blaze.patch(at)].age = Blaze.WARN + 1.0
		blaze._draw_all()
		var archer := Liao.new()
		_place(archer, at + Vector3(1.6, 0, -2.0))
		archer.mark_lane(0.5)
		loose_fire(archer, at, [], 0)
		seal(at, 0.5, [0, 0.0], "fire", archer)
	if world.area == World.PASS:
		var rider := LuBu.new()
		_place(rider, at + Vector3(1.6, 0, -2.0))
		rider.mark_lane(0.5)
	if foes:
		cast_talisman(foes[0], 0.0, 0.0)
		loose(foes[0])

func number(at: Vector3, text: String, color: Color, size: float) -> void:
	var label := Label3D.new()
	label.text = text
	label.font = THAI
	label.font_size = 72
	label.outline_size = 22
	label.pixel_size = 0.0031 * size
	label.modulate = color
	label.outline_modulate = Color("1d1512")
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.no_depth_test = true
	label.render_priority = 4
	label.outline_render_priority = 3
	label.position = at + Vector3(randf_range(-0.25, 0.25), randf_range(1.3, 1.5), 0)
	world.add_child(label)
	var rise := label.create_tween()
	label.scale = Vector3.ONE * 1.6
	rise.tween_property(label, "scale", Vector3.ONE, 0.12)
	rise.parallel().tween_property(label, "position:y", label.position.y + 0.5, 0.7).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	rise.tween_property(label, "modulate:a", 0.0, 0.2)
	rise.parallel().tween_property(label, "outline_modulate:a", 0.0, 0.2)
	rise.tween_callback(label.queue_free)

func _grit(blend: BaseMaterial3D.BlendMode, core: float) -> StandardMaterial3D:
	var glow := GradientTexture2D.new()
	glow.gradient = Gradient.new()
	glow.gradient.offsets = PackedFloat32Array([core, 1.0])
	glow.gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0)])
	glow.fill = GradientTexture2D.FILL_RADIAL
	glow.fill_from = Vector2(0.5, 0.5)
	glow.fill_to = Vector2(1.0, 0.5)
	glow.width = 32
	glow.height = 32
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.blend_mode = blend
	paint.vertex_color_use_as_albedo = true
	paint.albedo_texture = glow
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	paint.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	return paint

func burst(kind: String, at: Vector3, color: Color, amount: int, speed: float) -> void:
	var cloud := CPUParticles3D.new()
	var card := QuadMesh.new()
	card.size = Vector2.ONE * (0.1 if kind == "spark" else 0.5)
	card.material = grit[kind]
	cloud.mesh = card
	cloud.amount = amount
	cloud.lifetime = 0.35 if kind == "spark" else 0.7
	cloud.one_shot = true
	cloud.explosiveness = 1.0
	cloud.spread = 180.0
	cloud.direction = Vector3.UP
	cloud.initial_velocity_min = speed * 0.4
	cloud.initial_velocity_max = speed
	cloud.damping_min = speed
	cloud.damping_max = speed * 1.6
	cloud.gravity = Vector3(0, -5.0 if kind == "spark" else 0.6, 0)
	cloud.scale_amount_min = 0.5
	cloud.scale_amount_max = 1.3
	cloud.color = color
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 1.0 if kind == "spark" else 0.6))
	fade.set_color(1, Color(1, 1, 1, 0))
	cloud.color_ramp = fade
	cloud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Placed before it joins the tree, or the first particles start at the origin.
	cloud.position = at
	world.add_child(cloud)
	cloud.emitting = true
	cloud.finished.connect(cloud.queue_free)
	if kind != "spark":
		return
	# One bright flash marks the exact point of contact.
	var star := MeshInstance3D.new()
	var plate := QuadMesh.new()
	plate.size = Vector2.ONE * 0.8
	var paint := ShaderMaterial.new()
	paint.shader = STAR
	paint.set_shader_parameter("tint", color)
	plate.material = paint
	star.mesh = plate
	star.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	star.position = at
	world.add_child(star)
	var pop := star.create_tween()
	pop.tween_property(star, "scale", Vector3.ONE * 1.5, 0.05)
	pop.tween_property(paint, "shader_parameter/tint:a", 0.0, 0.1)
	pop.tween_callback(star.queue_free)
