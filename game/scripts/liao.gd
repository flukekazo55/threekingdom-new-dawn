extends "res://scripts/boss.gd"

# Zhang Liao. He keeps his distance and sets the deck alight with his bow. At half health he slings it, draws his saber and comes closer.
const LANE := preload("res://shaders/lane.gdshader")
const FEATS := {
	"Shoot": {"at": 0.9, "end": 1.6, "power": 1.2},
	"Rain": {"at": 1.0, "end": 1.8, "power": 1.4},
	"Roar": {"at": 1.3, "end": 2.2, "power": 0.0},
	"Slash": {"at": 0.56, "end": 2.0, "power": 1.2},
	"Dash": {"at": 0.75, "end": 1.6, "power": 1.8},
	"Brand": {"at": 0.95, "end": 1.7, "power": 1.9},
}
# The three cuts of one Slash, as in art/liao.py.
const CUTS := [0.56, 1.0, 1.5]
const LANE_LENGTH := 8.0
const LANE_WIDTH := 1.2
const DASH_SPEED := 17.0
# Nearer than this he hops away before he shoots, but not twice in a row and not with a wall behind him.
const CLOSE := 2.6
const HOP := 8.5
const BLAST := 2.0

var armed := false
var hopped := false
var greeting := -1.0
var lane := MeshInstance3D.new()
var paint := ShaderMaterial.new()
var run := 0.0
var scorched := 0.0

func _init() -> void:
	kind = "Liao"
	bulk = 1.2
	notice = 8.5
	linger = 3.2
	title = "เตียวเลี้ยว"
	ranks = ["มือธนูไฟแห่งวุยก๊ก", "ดาบกลางเพลิง"]
	threat = "ธงโจโฉยังไม่ล้ม  ตราบที่เตียวเลี้ยวยังยืน!"
	cry = "เตียวเลี้ยว  ขุนพลวุยก๊ก!"
	taunt = "Shoot"
	view = [Vector3(-1.9, 0.9, 4.2), Vector3(-1.1, 1.5, 2.3), 1.2]

func _ready() -> void:
	super()
	var strip := PlaneMesh.new()
	strip.size = Vector2(LANE_WIDTH, LANE_LENGTH)
	strip.center_offset = Vector3(0, 0, LANE_LENGTH / 2)
	paint.shader = LANE
	lane.mesh = strip
	lane.material_override = paint
	lane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	lane.position.y = 0.045
	lane.hide()
	add_child(lane)

func mark_lane(fill: float) -> void:
	lane.show()
	paint.set_shader_parameter("fill", fill)

# He answers with an arrow past the hero's ear.
func greet(battle: Battle) -> void:
	battle.sound.play("roar", 1.15)
	greeting = 0.0

func _enter(next: int) -> void:
	super(next)
	lane.hide()

func hurt(amount: int, push: Vector3, stagger: bool, pause: float) -> void:
	super(amount, push, stagger, pause)
	if state == REEL and armed and figure.clip == "Hit":
		figure.act("Reel", 0.06)

func step(delta: float, battle: Battle) -> void:
	if greeting >= 0.0 and state == CAMP:
		var before := greeting
		greeting += delta
		if before < FEATS.Shoot.at and greeting >= FEATS.Shoot.at:
			battle.loose_fire(self, position + basis.z.rotated(Vector3.UP, 0.42) * 9.0, [0, 0.0], 0)
	super(delta, battle)

func _hunt(delta: float, battle: Battle, hero: Vector3, away: float) -> Vector3:
	return _stalk(delta, battle, hero, away) if armed else _range(delta, battle, hero, away)

# --- the bow ------------------------------------------------------------------------------

func _range(delta: float, battle: Battle, hero: Vector3, away: float) -> Vector3:
	move = ""
	if battle.visual.down:
		return Vector3.ZERO
	var ahead := Vector3(hero.x - position.x, 0, hero.z - position.z).normalized()
	_turn(hero, 6.0, delta)
	if rest > 0:
		if away > 7.0:
			return ahead
		if away < 3.6 and rest > 1.0 and not is_on_wall():
			# Backwards and round, so he is not cornered at once. Then he stops, and can be reached.
			var go := (-ahead + ahead.cross(Vector3.UP) * (0.8 if turns % 2 else -0.8) - position * Vector3(0.05, 0, 0.08)).normalized()
			_turn(position + go, 9.0, delta)
			return go * 0.6
		return Vector3.ZERO
	if facing(hero) > 0.35:
		return Vector3.ZERO
	if turns % 3 == 2:
		_begin("Rain")
	else:
		_begin("Shoot")
		hopped = away < CLOSE and not hopped
		if hopped:
			knock = -ahead * HOP
			battle.burst("dust", position + Vector3.UP * 0.1, Color("c8b492"), 8, 1.8)
	return Vector3.ZERO

# They fly where he aims, and he holds his aim for a moment: time to step aside.
func _volley(battle: Battle, away: float) -> void:
	var far := clampf(away, 2.0, 9.0)
	for i in 3:
		var way := basis.z.rotated(Vector3.UP, (i - 1) * 0.45)
		battle.loose_fire(self, position + way * far, [stats.atk, FEATS.Shoot.power], 1 if i == 1 else 0)

func _shower(battle: Battle, hero: Vector3) -> void:
	battle.sound.play("arrow", 0.8)
	var lead := battle.player.velocity * Vector3(1, 0, 1)
	var turn := randf() * TAU
	for i in 4:
		var spot := hero + lead * 0.45 if i == 0 else hero + Vector3(sin(turn + i * TAU / 3), 0, cos(turn + i * TAU / 3)) * 2.4
		spot = Vector3(clampf(spot.x, -12.0, 12.0), 0, clampf(spot.z, -7.6, 7.8))
		battle.seal(spot, 1.0 + 0.16 * i, [stats.atk, FEATS.Rain.power], "fire", self)

# --- the saber ------------------------------------------------------------------------------

func _unsheathe(battle: Battle) -> void:
	armed = true
	idle = "Stance"
	turns = 0
	battle.sound.play("roar")
	battle.shake = maxf(battle.shake, 1.4)
	battle.told.emit("เตียวเลี้ยวทิ้งธนู  ชักดาบออกจากฝัก!", 2.0)
	var gap := (battle.player.position - position) * Vector3(1, 0, 1)
	if gap.length() < 3.0:
		battle.shove = gap.normalized() * 7.0
	# The rails catch fire on the side the wind comes from.
	for z: float in [-6.0, -2.5, 1.0, 4.5]:
		battle.blaze.light(Vector3(-10.2, 0, z), 2)

func _stalk(delta: float, battle: Battle, hero: Vector3, away: float) -> Vector3:
	move = ""
	if battle.visual.down:
		return Vector3.ZERO
	var ahead := Vector3(hero.x - position.x, 0, hero.z - position.z).normalized()
	_turn(hero, 5.5, delta)
	if rest > 0:
		return ahead if away > 3.6 else Vector3.ZERO
	if turns % 4 == 3 and away < 3.4:
		_begin("Brand")
	elif away > 3.6 and facing(hero) < 0.5:
		_begin("Dash")
	elif away > stats.reach * 0.9:
		return ahead
	elif facing(hero) < 0.4:
		_begin("Dash" if turns % 3 == 1 else "Slash")
	return Vector3.ZERO

func _dash(delta: float, battle: Battle, hero: Vector3) -> void:
	var plan: Dictionary = FEATS.Dash
	if clock < plan.at:
		# The lane follows the hero, then holds still long enough to step out of it.
		if clock < plan.at - 0.35:
			_turn(hero, 7.0, delta)
		mark_lane(clock / plan.at)
		return
	if not struck:
		struck = true
		lane.hide()
		run = 0.0
		scorched = 0.0
		volley = 0
		battle.sound.play("foe_swing", 0.8)
	if run >= LANE_LENGTH - 1.0 or test_move(global_transform, basis.z * 0.5):
		run = LANE_LENGTH
		knock *= 0.6
		return
	run += DASH_SPEED * delta
	knock = basis.z * DASH_SPEED
	# The planks he runs over begin to smoke.
	if run - scorched > 1.7:
		scorched = run
		battle.blaze.light(position, 0)
	var gap := (hero - position) * Vector3(1, 0, 1)
	if volley == 0 and gap.length() < 1.15:
		volley = 1
		battle.strike_hero(position - basis.z, stats.atk, plan.power)

# --- blows -----------------------------------------------------------------------------------

func _strike(delta: float, battle: Battle, hero: Vector3, away: float) -> void:
	var plan: Dictionary = FEATS[move]
	match move:
		"Dash":
			_dash(delta, battle, hero)
		"Slash":
			if volley < CUTS.size():
				if clock < CUTS[volley] - 0.16:
					_turn(hero, 4.0, delta)
				elif clock >= CUTS[volley]:
					volley += 1
					struck = volley == CUTS.size()
					battle.sound.play("foe_swing", 0.75 if struck else 1.05)
					knock = basis.z * (4.6 if struck else 3.0)
					if away < stats.reach + 0.45 and facing(hero) < (0.6 if struck else 1.3):
						battle.strike_hero(position, stats.atk, plan.power * (1.25 if struck else 1.0))
		_:
			if clock < plan.at - (0.12 if armed else 0.2):
				_turn(hero, 6.0 if not armed else 2.0, delta)
			if not struck and clock >= plan.at:
				struck = true
				match move:
					"Shoot":
						_volley(battle, away)
					"Rain":
						_shower(battle, hero)
					"Roar":
						_unsheathe(battle)
					"Brand":
						battle.slam(position + basis.z * 0.5, BLAST, [stats.atk, plan.power])
						for i in 6:
							battle.blaze.light(position + basis.z.rotated(Vector3.UP, i * TAU / 6) * 2.6, 0)
	if clock >= plan.end:
		turns += 1
		move = ""
		# He is slower with the bow, so there is time to reach him.
		rest = (0.75 if armed else 1.5) + randf() * 0.5
		_enter(HUNT)

func _show(go: Vector3, travel: float, delta: float) -> void:
	if not armed or state not in [CAMP, HUNT]:
		super(go, travel, delta)
	elif go != Vector3.ZERO:
		figure.act("Prowl", 0.12)
		figure.animator.advance(travel / (STRIDE * bulk) * figure.animator.current_animation_length)
	else:
		figure.act("Stance", 0.16)
		figure.animator.advance(delta)
