extends CharacterBody3D

# One enemy on foot: a Yellow Turban bandit, a soldier of the pass or a sailor of the fleet. battle.gd steps every bandit after the hero has moved.
const Figure = preload("res://scripts/figure.gd")
const Battle = preload("res://scripts/battle.gd")
const Pack = preload("res://scripts/pack.gd")
const CAST := preload("res://assets/bandits/bandits.glb")
const HULAO := "res://assets/hulao/hulao.glb"
const CHIBI := "res://assets/chibi/chibi.glb"
# HP, ATK and DEF come from the P2 table in PROMPT-new.md. contact is the moment a blow lands, in seconds.
# Optional: shots are the moments a shooter lets fly, arc how far to the side a blow still lands, slam the reach of a blow into the ground,
# firm means that only a heavy cut staggers, cuts are the moments of several blows in one attack, drag pulls whoever is hit towards him,
# fuel makes the arrows set light to the deck and says how far that fire spreads.
const KINDS := {
	"Soldier": {"hp": 80, "atk": 18, "def": 6, "power": 1.5, "speed": 2.6, "reach": 1.25, "contact": 0.71, "rest": 1.3},
	"Archer": {"hp": 65, "atk": 21, "def": 4, "power": 1.2, "speed": 2.5, "reach": 8.0, "contact": 0.8, "rest": 1.9, "shots": [0.8]},
	"Shield": {"hp": 105, "atk": 17, "def": 10, "power": 1.7, "speed": 1.9, "reach": 1.25, "contact": 0.83, "rest": 1.8},
	"Pike": {"cast": HULAO, "hp": 95, "atk": 20, "def": 7, "power": 1.6, "speed": 2.5, "reach": 2.1, "contact": 0.85, "rest": 1.5, "arc": 0.24},
	"Crossbow": {"cast": HULAO, "hp": 75, "atk": 19, "def": 5, "power": 1.1, "speed": 2.4, "reach": 8.5, "contact": 0.8, "rest": 2.4, "shots": [0.8, 1.1, 1.4]},
	"Captain": {"cast": HULAO, "hp": 230, "atk": 24, "def": 9, "power": 1.9, "speed": 1.9, "reach": 1.5, "contact": 1.1, "rest": 1.7, "slam": 1.3, "firm": true, "bulk": 1.15},
	"Marine": {"cast": CHIBI, "hp": 90, "atk": 17, "def": 6, "power": 1.1, "speed": 3.1, "reach": 1.35, "contact": 0.6, "rest": 1.2, "cuts": [0.6, 0.97]},
	"Firebow": {"cast": CHIBI, "hp": 70, "atk": 17, "def": 5, "power": 1.2, "speed": 2.5, "reach": 9.0, "contact": 1.05, "rest": 2.2, "shots": [1.05], "fuel": 1},
	"Mate": {"cast": CHIBI, "hp": 230, "atk": 23, "def": 9, "power": 1.7, "speed": 2.0, "reach": 1.9, "contact": 1.12, "rest": 1.7, "arc": 1.9, "drag": 7.5, "firm": true, "bulk": 1.15},
	"Liao": {"cast": "res://assets/chibi/liao.glb", "hp": 880, "atk": 22, "def": 10, "power": 1.5, "speed": 3.0, "reach": 2.0, "contact": 0.56, "rest": 1.0},
	"Lubu": {"cast": "res://assets/hulao/lubu.glb", "hp": 900, "atk": 24, "def": 9, "power": 1.5, "speed": 2.8, "reach": 2.2, "contact": 0.76, "rest": 1.0},
	"Zhang": {"hp": 780, "atk": 26, "def": 8, "power": 1.5, "speed": 2.4, "reach": 1.9, "contact": 0.74, "rest": 1.2},
}
# Growth per level of the hero, a little behind the hero's own.
const TOUGHER := 0.12
const FIERCER := 0.07
# Ground covered by one Run loop, the Walk gait in art/motions.py.
const STRIDE := 1.84
const NOTICE := 4.6
const WAIT_RING := 2.5
enum {CAMP, HUNT, STRIKE, REEL, DEAD}

var kind := "Soldier"
var level := 1
# Body size compared with an ordinary bandit.
var bulk := 1.0
# What to do while waiting.
var idle := "Idle"
var notice := NOTICE
var stats: Dictionary
var figure := Figure.new()
var state := CAMP
var hp := 0
var clock := 0.0
var rest := 0.0
var hold := 0.0
var flash := 0.0
# Has a turn to press forward and attack.
var pressing := false
var knock := Vector3.ZERO
var struck := false
var volley := 0
# How long he lies there before he is gone, in seconds.
var linger := 1.7

func _ready() -> void:
	stats = KINDS[kind].duplicate()
	stats.hp = roundi(stats.hp * (1.0 + TOUGHER * (level - 1)))
	stats.atk = roundi(stats.atk * (1.0 + FIERCER * (level - 1)))
	hp = stats.hp
	bulk = stats.get("bulk", bulk)
	collision_layer = 8
	collision_mask = 1
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.27 * bulk
	capsule.height = 1.3 * bulk
	shape.shape = capsule
	shape.position.y = 0.66 * bulk
	add_child(shape)
	figure.cast = Pack.scene(stats.cast) if stats.has("cast") else CAST
	figure.person = kind
	figure.scale = Vector3.ONE * bulk
	add_child(figure)

func shoots() -> bool:
	return stats.has("shots")

func alive() -> bool:
	return state != DEAD

# Where a blade can touch him, seen from above: a point on foot, a line on horseback.
func trunk() -> PackedVector2Array:
	var foot := Vector2(position.x, position.z)
	return [foot, foot]

# The top of his head.
func crown() -> float:
	return 1.36 * bulk

func winding_up() -> bool:
	return state == STRIKE and not struck

func facing(point: Vector3) -> float:
	return absf(angle_difference(rotation.y, atan2(point.x - position.x, point.z - position.z)))

# The shield covers the front whenever the bandit is not swinging or reeling.
func covers(from: Vector3) -> bool:
	return kind == "Shield" and state == HUNT and facing(from) < 1.2

func _enter(next: int) -> void:
	state = next
	clock = 0.0
	struck = false
	volley = 0
	if next != HUNT:
		pressing = false

func provoke() -> void:
	if state == CAMP:
		_enter(HUNT)
		rest = 0.5 + randf() * 0.7

func hurt(amount: int, push: Vector3, stagger: bool, pause: float) -> void:
	hp = maxi(0, hp - amount)
	hold = pause
	flash = 1.0
	knock = push
	if hp == 0:
		_enter(DEAD)
		figure.act("Fall", 0.05)
	elif stagger and not (stats.has("firm") and pause < 0.06):
		_enter(REEL)
		figure.clip = ""
		figure.act("Hit", 0.04)
		figure.animator.seek(0.0, true)
		rest = maxf(rest, 0.45)

func step(delta: float, battle: Battle) -> void:
	flash = maxf(0.0, flash - delta * 7.0)
	figure.fabric.set_shader_parameter("flash", flash * flash * 0.45)
	hold = maxf(0.0, hold - delta)
	if hold > 0:
		return
	figure.blow(delta)
	clock += delta
	rest = maxf(0.0, rest - delta)
	var hero := battle.player.position
	var away := Vector2(hero.x - position.x, hero.z - position.z).length()
	var go := Vector3.ZERO
	match state:
		CAMP:
			if away < notice:
				battle.alert()
		HUNT:
			go = _hunt(delta, battle, hero, away)
		STRIKE:
			_strike(delta, battle, hero, away)
		REEL:
			if clock > _daze():
				_enter(HUNT)
	knock *= exp(-7.0 * delta)
	velocity = go * stats.speed + knock + (battle.elbow_room(self) if alive() else Vector3.ZERO)
	velocity.y = -1.0
	var before := position
	move_and_slide()
	var travel := Vector2(position.x - before.x, position.z - before.z).length()
	# Walk around the cart instead of leaning on it.
	if go != Vector3.ZERO and is_on_wall():
		knock += get_wall_normal().cross(Vector3.UP) * signf(get_wall_normal().cross(Vector3.UP).dot(go) + 0.01) * 6.0 * delta
	_show(go, travel, delta)

func _show(go: Vector3, travel: float, delta: float) -> void:
	if state in [CAMP, HUNT]:
		if go != Vector3.ZERO:
			figure.act("Run", 0.12)
			figure.animator.advance(travel / (STRIDE * bulk) * figure.animator.current_animation_length)
			return
		figure.act("Block" if kind == "Shield" and state == HUNT else idle, 0.16)
	figure.animator.advance(delta)

func _daze() -> float:
	return 0.42

func _turn(toward: Vector3, speed: float, delta: float) -> void:
	var yaw := atan2(toward.x - position.x, toward.z - position.z)
	rotation.y += clampf(angle_difference(rotation.y, yaw), -speed * delta, speed * delta)

func _hunt(delta: float, battle: Battle, hero: Vector3, away: float) -> Vector3:
	var ahead := Vector3(hero.x - position.x, 0, hero.z - position.z).normalized()
	if battle.visual.down:
		return Vector3.ZERO
	if shoots():
		# Backs off from the blade, but holds its ground once cornered.
		if away < 2.8 and rest > 0.25 and not is_on_wall():
			_turn(position - ahead, 9.0, delta)
			return -ahead
		_turn(hero, 7.0, delta)
		if away > stats.reach or not battle.clear_shot(self):
			return ahead
	else:
		_turn(hero, 6.0, delta)
		pressing = pressing and clock < 5.0
		if rest == 0.0 and not pressing and battle.may_press():
			pressing = true
			clock = 0.0
		if away > (stats.reach * 0.86 if pressing else WAIT_RING):
			return ahead
		if not pressing:
			return Vector3.ZERO
	if rest == 0.0 and facing(hero) < 0.35 and (not shoots() or battle.may_shoot()):
		_enter(STRIKE)
		figure.act("Attack", 0.1)
	return Vector3.ZERO

func _strike(delta: float, battle: Battle, hero: Vector3, away: float) -> void:
	# Aim is fixed shortly before the blow, so a late dodge works.
	if clock < stats.contact - 0.22:
		_turn(hero, 5.0, delta)
	if shoots():
		if volley < stats.shots.size() and clock >= stats.shots[volley]:
			if stats.has("fuel"):
				battle.loose_fire(self, hero, [stats.atk, stats.power], stats.fuel)
			else:
				battle.loose(self)
			volley += 1
			struck = volley == stats.shots.size()
		elif volley > 0 and not struck:
			# Between bolts the aim drags after a runner.
			_turn(hero, 1.4, delta)
	elif stats.has("cuts"):
		if not struck and clock >= stats.cuts[volley]:
			volley += 1
			struck = volley == stats.cuts.size()
			knock = basis.z * 2.6
			_hit(battle, hero, away)
		elif volley > 0 and not struck:
			_turn(hero, 3.0, delta)
	elif not struck and clock >= stats.contact:
		struck = true
		if stats.has("slam"):
			battle.slam(position + basis.z * stats.reach * 0.8, stats.slam, [stats.atk, stats.power])
		else:
			_hit(battle, hero, away)
	if clock >= figure.animator.get_animation(kind + "_Attack").length:
		rest = stats.rest + randf() * 0.8
		_enter(HUNT)

func _hit(battle: Battle, hero: Vector3, away: float) -> void:
	battle.sound.play("foe_swing")
	if away < stats.reach + 0.3 and facing(hero) < stats.get("arc", 0.9) and battle.strike_hero(position, stats.atk, stats.power) and stats.has("drag"):
		battle.shove = (position - hero).normalized() * Vector3(1, 0, 1) * stats.drag
