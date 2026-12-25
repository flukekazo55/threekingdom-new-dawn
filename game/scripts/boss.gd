extends "res://scripts/bandit.gd"

# Zhang Jiao. Big blows announce themselves: a raised staff, a flight of talismans, or a seal on the ground.
# at is the moment a move takes effect and end is when it is over, both in seconds.
const MOVES := {
	"Sweep": {"at": 0.74, "end": 1.4, "power": 1.5},
	"Cast": {"at": 0.62, "end": 1.2, "power": 1.1},
	"Storm": {"at": 0.45, "end": 2.2, "power": 1.8},
	"Roar": {"at": 0.75, "end": 1.7, "power": 0.0},
}
const SEAL_DELAY := 1.0
const SEAL_GAP := 0.42
const FURY := 1.22
# Hits needed to break the stance. A heavy cut counts double.
const POISE := 9.0
const DAZE := 1.5
# Enough of him stays to read his next move.
const VEIL := 0.62

# What the entrance and the health bar say, what he does meanwhile, and the path of the camera: from, to, height looked at.
var title := "เตียวก๊ก"
var ranks := ["ขุนพลฟ้า", "คลั่ง"]
var threat := "ฟ้าครามสิ้นแล้ว  ฟ้าเหลืองจักรุ่งเรือง!"
var cry := "เตียวก๊ก ขุนพลฟ้า!"
var taunt := "Storm"
var view := [Vector3(-1.1, 0.9, 3.4), Vector3(-0.3, 1.25, 1.65), 1.12]

var move := ""
var turns := 0
var seals := 0
var poise := 0.0
var enraged := false
var veil := 0.0

func _init() -> void:
	kind = "Zhang"
	bulk = 1.35
	notice = 6.4

# How much of him to leave out: some while he covers the hero's chest, all of him while the camera is inside him.
func cover(eye: Vector3, chest: Vector3) -> float:
	# A little wider once he is see-through, so he does not flicker at the edge.
	var girth := (0.5 if veil > 0.0 else 0.4) * bulk
	var aim := chest.move_toward(eye, 0.45)
	var ends := trunk()
	var most := 0.0
	for spot: Vector2 in [ends[0], (ends[0] + ends[1]) / 2, ends[1]]:
		var foot := Vector3(spot.x, position.y, spot.y)
		var head := foot + Vector3.UP * crown()
		if Geometry3D.get_closest_point_to_segment(eye, foot, head).distance_to(eye) < girth * 2.2:
			return 1.0
		var near := Geometry3D.get_closest_points_between_segments(eye, aim, foot, head)
		if near[0].distance_to(near[1]) < girth:
			most = VEIL
	return most

func fade(goal: float, delta: float) -> void:
	veil = move_toward(veil, goal, delta * 3.5)
	figure.fabric.set_shader_parameter("veil", veil)

# Thunder answers him.
func greet(battle: Battle) -> void:
	battle.sound.play("roar")
	for i in 4:
		battle.seal(position + Vector3(2.1 * (1 if i % 2 else -1), 0, 1.0 - 2.0 * (i / 2)), 0.9 + 0.35 * i, [])

func _begin(next: String) -> void:
	_enter(STRIKE)
	move = next
	seals = 0
	figure.clip = ""
	figure.act(_clip(next), 0.12)

# The clip that shows a move, where it goes by another name.
func _clip(next: String) -> String:
	return next

func hurt(amount: int, _push: Vector3, stagger: bool, pause: float) -> void:
	hp = maxi(0, hp - amount)
	hold = pause * 0.6
	flash = 1.0
	if hp == 0:
		_enter(DEAD)
		figure.act("Fall", 0.08)
	elif not enraged and hp * 2 <= int(stats.hp):
		enraged = true
		poise = 0.0
		_begin("Roar")
	elif stagger and state != REEL and move != "Roar":
		poise += 2.0 if pause > 0.06 else 1.0
		if poise >= POISE:
			poise = 0.0
			_enter(REEL)
			figure.clip = ""
			figure.act("Hit", 0.06)

func step(delta: float, battle: Battle) -> void:
	super.step(delta * (FURY if enraged and state in [HUNT, STRIKE] else 1.0), battle)

func _daze() -> float:
	return DAZE

func _hunt(delta: float, battle: Battle, hero: Vector3, away: float) -> Vector3:
	move = ""
	if battle.visual.down:
		return Vector3.ZERO
	var ahead := Vector3(hero.x - position.x, 0, hero.z - position.z).normalized()
	_turn(hero, 4.5, delta)
	if rest > 0:
		pressing = false
		return ahead if away > 4.6 else Vector3.ZERO
	# Every third move calls the lightning. Otherwise a sweep up close, talismans from afar.
	if turns % 3 == 2:
		_begin("Storm")
	elif pressing or away < 3.6:
		pressing = true
		if away > stats.reach * 0.86 and clock < 4.0:
			return ahead
		if away > stats.reach * 1.2:
			_begin("Cast")
		elif facing(hero) < 0.4:
			_begin("Sweep")
	elif facing(hero) < 0.3:
		_begin("Cast")
	return Vector3.ZERO

func _strike(delta: float, battle: Battle, hero: Vector3, away: float) -> void:
	var plan: Dictionary = MOVES[move]
	if clock < plan.at - 0.2:
		_turn(hero, 4.0, delta)
	if move == "Storm":
		var count := 5 if enraged else 3
		if seals < count and clock >= plan.at + seals * SEAL_GAP:
			# Seals follow the hero, so standing still is the only real mistake.
			battle.seal(hero, SEAL_DELAY, [stats.atk, plan.power])
			if enraged and seals % 2 == 1:
				battle.seal(hero + battle.player.velocity * Vector3(1, 0, 1) * 0.5 + Vector3(0.01, 0, 0), SEAL_DELAY, [stats.atk, plan.power])
			seals += 1
			struck = true
	elif not struck and clock >= plan.at:
		struck = true
		match move:
			"Sweep":
				battle.sound.play("foe_swing", 0.7)
				if away < stats.reach + 0.45 and facing(hero) < 1.15:
					battle.strike_hero(position, stats.atk, plan.power)
			"Cast":
				battle.sound.play("fire")
				var count := 5 if enraged else 3
				for i in count:
					battle.cast_talisman(self, (i - (count - 1) / 2.0) * 0.3, plan.power)
			"Roar":
				battle.rally(self)
	if clock >= plan.end:
		turns += 1
		move = ""
		rest = (0.75 if enraged else 1.25) + randf() * 0.5
		_enter(HUNT)
