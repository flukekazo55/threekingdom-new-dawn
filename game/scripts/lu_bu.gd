extends "res://scripts/boss.gd"

# Lu Bu. On Red Hare he circles, sweeps, and charges down a marked lane. At half health he leaps from the saddle and fights on foot.
const HORSE := "res://assets/hulao/redhare.glb"
const LANE := preload("res://shaders/lane.gdshader")
const FEATS := {
	"Charge": {"at": 1.0, "end": 3.0, "power": 2.0},
	"RideSweep": {"at": 0.72, "end": 1.5, "power": 1.6},
	"Dismount": {"at": 1.0, "end": 1.8, "power": 1.6},
	"Sweep": {"at": 0.78, "end": 1.6, "power": 1.7},
	"Thrust": {"at": 0.6, "end": 2.0, "power": 1.3},
	"Leap": {"at": 1.0, "end": 1.8, "power": 2.0},
}
# The three stabs of one Thrust, as in art/lu_bu.py.
const STABS := [0.6, 1.0, 1.4]
const LANE_LENGTH := 12.0
const LANE_WIDTH := 1.5
const CHARGE_SPEED := 10.5
const CANTER := 4.2
# Ground covered by one Run loop of the horse.
const GALLOP := 2.3
# How high the rider's own origin sits above the ground, and half the length of the horse.
const SEAT := 0.56
const HALF := 0.55
# From his own body to the muzzle of the horse, so a charge ends before the wall and not inside it.
const NOSE := 0.95

var mounted := true
var steed := Figure.new()
var lane := MeshInstance3D.new()
var paint := ShaderMaterial.new()
# Which way round he circles.
var way := 1.0
var ridden := 0.0
var course := 0.0
var spot := Vector3.ZERO
var saddle := -1

func _init() -> void:
	kind = "Lubu"
	bulk = 1.2
	notice = 8.5
	linger = 3.2
	title = "ลิโป้"
	ranks = ["ขุนศึกม้าเซ็กเธาว์", "เทพสงครามคลั่ง"]
	threat = "ใครกล้าขวางทวนกรีดฟ้าของลิโป้!"
	cry = "ลิโป้ เทพสงคราม!"
	taunt = "Ride"
	view = [Vector3(-1.9, 0.9, 5.0), Vector3(-0.6, 2.5, 3.35), 1.85]

func _ready() -> void:
	super()
	stats.speed = CANTER
	steed.cast = Pack.scene(HORSE)
	steed.person = "RedHare"
	steed.scale = Vector3.ONE * bulk
	add_child(steed)
	saddle = steed.bones.find_bone("saddle")
	var strip := PlaneMesh.new()
	strip.size = Vector2(LANE_WIDTH, LANE_LENGTH)
	strip.center_offset = Vector3(0, 0, LANE_LENGTH / 2)
	paint.shader = LANE
	lane.mesh = strip
	lane.material_override = paint
	lane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	lane.position.y = 0.03
	lane.hide()
	add_child(lane)
	figure.act("Ride", 0.0)
	_sit()

func mark_lane(fill: float) -> void:
	lane.show()
	paint.set_shader_parameter("fill", fill)

func trunk() -> PackedVector2Array:
	var foot := Vector2(position.x, position.z)
	var half := Vector2(basis.z.x, basis.z.z) * HALF * bulk if mounted else Vector2.ZERO
	return [foot - half, foot + half]

func crown() -> float:
	return super() + (SEAT * bulk if mounted else 0.0)

# Red Hare answers for both.
func greet(battle: Battle) -> void:
	battle.sound.play("neigh")
	battle.sound.play("roar", 1.1)
	battle.burst("dust", position + Vector3.UP * 0.2, Color("cdb48c"), 24, 3.0)
	steed.clip = ""
	steed.act("Rear", 0.1)

func _enter(next: int) -> void:
	super(next)
	lane.hide()
	spot = Vector3.ZERO

func _begin(next: String) -> void:
	ridden = 0.0
	super("Dismount" if next == "Roar" else next)
	if next == "Charge":
		steed.clip = ""
		steed.act("Rear", 0.12)

func _clip(next: String) -> String:
	return {"Charge": "Ride", "Dismount": "Leap"}.get(next, next)

# He never falls from the saddle: the last blow before the change leaves him one point.
func hurt(amount: int, push: Vector3, stagger: bool, pause: float) -> void:
	super(mini(amount, hp - 1) if mounted else amount, push, stagger and move != "Dismount", pause)
	if mounted and state == REEL and figure.clip == "Hit":
		figure.act("RideHit", 0.06)
		steed.clip = ""
		steed.act("Rear", 0.1)

func step(delta: float, battle: Battle) -> void:
	super(delta, battle)
	if mounted:
		steed.fabric.set_shader_parameter("flash", flash * flash * 0.45)

func fade(goal: float, delta: float) -> void:
	super(goal, delta)
	if mounted:
		steed.fabric.set_shader_parameter("veil", veil)

func _hunt(delta: float, battle: Battle, hero: Vector3, away: float) -> Vector3:
	return _canter(delta, battle, hero, away) if mounted else _stalk(delta, battle, hero, away)

# --- in the saddle ----------------------------------------------------------------------

func _canter(delta: float, battle: Battle, hero: Vector3, away: float) -> Vector3:
	move = ""
	if battle.visual.down:
		return Vector3.ZERO
	var ahead := Vector3(hero.x - position.x, 0, hero.z - position.z).normalized()
	if rest > 0:
		pressing = false
		var go := ahead.cross(Vector3.UP) * way + ahead * clampf((away - 4.6) * 0.6, -1.0, 1.0)
		# Off the walls, back towards the middle of the yard.
		go += Vector3(-position.x, 0, 1.0 - position.z) * 0.2 * smoothstep(4.5, 7.0, Vector2(position.x * 0.7, position.z).length())
		_turn(position + go, 4.5, delta)
		return basis.z
	# Two charges, then a pass with the halberd. Anyone who clings to the horse is swept away at once.
	if pressing or turns % 3 == 2 or away < 2.6:
		if not pressing:
			pressing = true
			clock = 0.0
		if away < stats.reach + 0.2 or clock > 4.0:
			_begin("RideSweep")
			return Vector3.ZERO
		_turn(hero, 4.5, delta)
		return basis.z
	_begin("Charge")
	return Vector3.ZERO

func _charge(delta: float, battle: Battle, hero: Vector3, away: float) -> void:
	var plan: Dictionary = FEATS.Charge
	if clock < plan.at:
		# The lane follows the hero, then holds still long enough to step out of it.
		if clock < plan.at - 0.35:
			_turn(hero, 6.0, delta)
		mark_lane(clock / plan.at)
		return
	if not struck:
		struck = true
		lane.hide()
		course = minf(away + 4.0, LANE_LENGTH)
		volley = 0
		figure.act("RideCharge", 0.1)
		steed.act("Run", 0.1)
		battle.sound.play("gallop")
		battle.burst("dust", position + Vector3.UP * 0.15, Color("cdb48c"), 16, 2.6)
	ridden += CHARGE_SPEED * delta
	knock = basis.z * CHARGE_SPEED
	if volley == 0 and _reach_of(hero) < 0.78:
		volley = 1
		battle.strike_hero(position - basis.z * 2.0, stats.atk, plan.power)
		var aside := basis.x * signf((hero - position).dot(basis.x) + 0.01)
		battle.shove = aside * 5.0
	if ridden >= course or test_move(global_transform, basis.z * NOSE):
		knock *= 0.25
		_finish()

# How far the hero is from the horse's back, from above.
func _reach_of(hero: Vector3) -> float:
	var line := trunk()
	var point := Vector2(hero.x, hero.z)
	return point.distance_to(Geometry2D.get_closest_point_to_segment(point, line[0], line[1])) / bulk

# --- on foot ------------------------------------------------------------------------------

func _stalk(delta: float, battle: Battle, hero: Vector3, away: float) -> Vector3:
	move = ""
	if battle.visual.down:
		return Vector3.ZERO
	var ahead := Vector3(hero.x - position.x, 0, hero.z - position.z).normalized()
	_turn(hero, 5.0, delta)
	if rest > 0:
		pressing = false
		return ahead if away > 3.4 else Vector3.ZERO
	if away > 3.8 or turns % 4 == 3:
		_begin("Leap")
	elif away > stats.reach * 0.9:
		return ahead
	elif facing(hero) < 0.4:
		_begin("Thrust" if turns % 2 else "Sweep")
	return Vector3.ZERO

# The mark lies where he will come down. The halberd lands a step ahead of his feet.
func _jump(delta: float, battle: Battle, hero: Vector3) -> void:
	if spot == Vector3.ZERO:
		_turn(hero, 8.0, delta)
		if clock >= 0.24:
			spot = hero + battle.player.velocity * Vector3(1, 0, 1) * 0.3
			spot = Vector3(clampf(spot.x, -11.0, 11.0), 0.02, clampf(spot.z, -7.6, 7.6))
			battle.seal(spot, (FEATS.Leap.at - clock) / FURY, [stats.atk, FEATS.Leap.power], "quake")
	elif clock < FEATS.Leap.at:
		_turn(spot, 9.0, delta)
		var left := (spot - basis.z * 1.1 - position) * Vector3(1, 0, 1)
		# Boss time runs faster than the clock of the physics.
		knock = (left / maxf(0.05, (FEATS.Leap.at - clock) / FURY)).limit_length(12.0)
	elif not struck:
		struck = true
		knock = Vector3.ZERO

func _dismount(battle: Battle) -> void:
	mounted = false
	stats.speed = KINDS[kind].speed
	rest = 0.0
	turns = 0
	battle.told.emit("ลิโป้กระโดดลงจากหลังม้า!", 2.0)
	battle.sound.play("neigh")
	battle.sound.play("roar")
	battle.shake = maxf(battle.shake, 1.4)
	var gap := (battle.player.position - position) * Vector3(1, 0, 1)
	if gap.length() < 3.0:
		battle.shove = gap.normalized() * 7.0
	battle.seal(position + basis.z * 1.1, FEATS.Dismount.at / FURY, [stats.atk, FEATS.Dismount.power], "quake")
	# Red Hare gallops off to the nearer cliff.
	var at := steed.global_transform
	remove_child(steed)
	battle.world.add_child(steed)
	steed.global_transform = at
	steed.fabric.set_shader_parameter("flash", 0.0)
	steed.fabric.set_shader_parameter("veil", 0.0)
	steed.animator.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
	steed.act("Run", 0.15)
	steed.animator.speed_scale = 1.7
	var side := signf(position.x + 0.01)
	var goal := Vector3(side * 13.2, position.y, clampf(position.z + 1.5, -6.0, 7.0))
	var flight := goal - steed.position
	var escape := steed.create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	escape.tween_property(steed, "quaternion", Quaternion(Vector3.UP, atan2(flight.x, flight.z)), 0.25)
	escape.parallel().tween_property(steed, "position", goal, flight.length() / 8.5).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_SINE)
	escape.tween_callback(func() -> void: battle.burst("dust", goal + Vector3.UP * 0.5, Color("cdb48c"), 22, 2.4))
	escape.tween_callback(steed.queue_free)

# --- blows -----------------------------------------------------------------------------------

func _strike(delta: float, battle: Battle, hero: Vector3, away: float) -> void:
	var plan: Dictionary = FEATS[move]
	match move:
		"Charge":
			_charge(delta, battle, hero, away)
			return
		"Dismount":
			if mounted:
				_dismount(battle)
			struck = clock >= plan.at
		"Leap":
			_jump(delta, battle, hero)
		"Thrust":
			if volley < STABS.size():
				if clock < STABS[volley] - 0.16:
					_turn(hero, 4.0, delta)
				elif clock >= STABS[volley]:
					volley += 1
					struck = volley == STABS.size()
					battle.sound.play("foe_swing", 1.1)
					knock = basis.z * 3.2
					if away < stats.reach + 0.5 and facing(hero) < 0.3:
						battle.strike_hero(position, stats.atk, plan.power)
		_:
			if clock < plan.at - 0.2:
				_turn(hero, 4.0, delta)
			if not struck and clock >= plan.at:
				struck = true
				battle.sound.play("foe_swing", 0.7)
				if away < stats.reach + 0.35 and facing(hero) < 1.75:
					battle.strike_hero(position, stats.atk, plan.power)
	if clock >= plan.end:
		_finish()

func _finish() -> void:
	turns += 1
	move = ""
	way = 1.0 if randf() < 0.5 else -1.0
	rest = (1.6 if mounted else 0.8) + randf() * 0.6
	_enter(HUNT)

# --- what is seen ------------------------------------------------------------------------------

func _show(go: Vector3, travel: float, delta: float) -> void:
	if not mounted:
		# Down from the height of the saddle while he leaps.
		figure.transform = Transform3D(Basis.from_scale(Vector3.ONE * bulk), Vector3.UP * SEAT * bulk * (1.0 - smoothstep(0.0, 0.9, clock)) if move == "Dismount" else Vector3.ZERO)
		super(go, travel, delta)
		return
	if state in [CAMP, HUNT]:
		figure.act("Ride", 0.2)
	figure.animator.advance(delta)
	if steed.clip == "Rear" and steed.animator.is_playing():
		steed.animator.advance(delta)
	elif travel / delta > 0.5:
		steed.act("Run", 0.15)
		steed.animator.advance(travel / (GALLOP * bulk) * steed.animator.current_animation_length)
	else:
		steed.act("Idle", 0.25)
		steed.animator.advance(delta)
	steed.blow(delta)
	_sit()

# He moves with the saddle.
func _sit() -> void:
	var bed := steed.global_transform.affine_inverse() * steed.bones.global_transform
	var swing := steed.bones.get_bone_global_pose(saddle) * steed.bones.get_bone_global_rest(saddle).affine_inverse()
	figure.transform = steed.transform * bed * swing * bed.affine_inverse() * Transform3D(Basis(), Vector3.UP * SEAT)
