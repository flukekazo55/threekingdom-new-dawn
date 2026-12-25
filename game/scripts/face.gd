extends RefCounted

# A living face on any of the skeletons: blinks, glances, brows, and a mouth that follows the words.
# It writes whole poses after the clip has been played, so nothing adds up while a clip stands still.

# Mouth shapes: how far it opens, then how wide.
const REST := Vector2(0.0, 1.0)
const CLOSED := Vector2(0.0, 0.96)
const HALF := Vector2(0.38, 0.95)
const OPEN := Vector2(1.0, 1.02)
const WIDE := Vector2(0.55, 1.16)
const ROUND := Vector2(0.72, 0.62)
const SHAPES := {"มบปพผภฟฝ": CLOSED, "าะัำไใแๅ": OPEN, "ิีึืเ": WIDE, "ุูโอวๆ": ROUND}
# Tone marks and the like have no sound of their own.
const SILENT := "่้๊๋์็ฺํ"
const LEADING := "เแโไใ"
const SPEED := 0.085
# No voice from outside.
const QUIET := Vector2(-1, 1)
# How each clip looks: eyes, brows, mouth and how wide. Anything else is calm.
const MOODS := {
	"Attack": [1.0, -0.6, 0.75, 1.05], "ReturnSlash": [1.0, -0.6, 0.6, 1.05], "Cleave": [1.1, -0.8, 1.0, 1.0], "Skill": [1.1, -0.8, 1.1, 1.05],
	"Hit": [0.12, -0.9, 0.7, 1.15], "Defeat": [0.0, 0.3, 0.45, 0.9], "Fall": [0.0, 0.3, 0.5, 0.9], "Guard": [0.7, -0.8, 0.0, 1.05],
	"Victory": [0.3, 0.8, 0.9, 1.15], "Salute": [0.06, 0.2, 0.0, 1.0], "Roar": [1.15, -0.9, 1.35, 1.0], "Charge": [1.0, -0.7, 0.45, 1.1], "Ready": [0.85, -0.5, 0.0, 1.0],
	"Block": [0.8, -0.7, 0.0, 1.05], "Storm": [1.1, -0.8, 0.9, 1.0], "Cast": [1.0, -0.6, 0.7, 0.8], "Sweep": [1.0, -0.8, 0.9, 1.05], "Dodge": [0.7, -0.4, 0.25, 0.8],
	"Thrust": [1.0, -0.8, 0.8, 1.05], "Leap": [1.1, -0.9, 1.1, 1.0], "RideSweep": [1.0, -0.8, 0.9, 1.05], "RideCharge": [1.0, -0.9, 0.7, 1.1], "RideHit": [0.12, -0.9, 0.7, 1.15],
}

var bones: Skeleton3D
var ids: Dictionary[String, int] = {}
# Some grin at rest, and Guan Yu keeps his eyes shut.
var grin := 0.0
var lidded := false
# How tall his mouth can open, and how much a small mouth widens with it.
var gape := 1.0
var stretch := 0.0
var words: Array[Vector3] = []
var spoken := 0.0
var clock := 0.0
var next_blink := 1.5
var blink := 1.0
var next_look := 2.0
var look := Vector2.ZERO
var gaze := Vector2.ZERO
# Eyes, brows, mouth, width: what is shown now, eased towards what is wanted.
var shown := Vector4(1, 0, 0, 1)
var rng := RandomNumberGenerator.new()

func _init(skeleton: Skeleton3D, who: String) -> void:
	bones = skeleton
	for title: String in ["jaw", "lip", "mouth", "eye.L", "eye.R", "pupil.L", "pupil.R", "brow.L", "brow.R"]:
		ids[title] = bones.find_bone(title)
	lidded = who == "GuanYu"
	grin = 0.55 if who == "ZhangFei" else 0.85 if who in ["Buns", "Child", "Zhang"] else 0.0
	gape = 1.9 if who == "ZhangFei" else 1.5 if lidded else 1.75
	stretch = 0.0 if who == "ZhangFei" else 0.35
	rng.seed = hash(who)
	clock = rng.randf() * 3.0
	next_blink = clock + rng.randf_range(0.5, 3.5)
	next_look = clock + rng.randf_range(0.5, 3.0)

# What the mouth does for a line of Thai: a list of moment, opening and width, ending at rest.
static func read(line: String, length := 0.0) -> Array[Vector3]:
	var beats: Array[Vector3] = [Vector3(0, REST.x, REST.y)]
	var at := 0.05
	var i := 0
	var letters := line
	while i < letters.length() - 1:
		# These vowels are written before the consonant they follow.
		if LEADING.contains(letters[i]):
			letters = letters.left(i) + letters[i + 1] + letters[i] + letters.substr(i + 2)
			i += 1
		i += 1
	for k in letters.length():
		var letter := letters[k]
		if SILENT.contains(letter):
			continue
		if letter in [" ", "\n", "!", "?"]:
			at += SPEED * 1.6
			beats.append(Vector3(at, REST.x, REST.y))
			continue
		var shape := HALF
		for group: String in SHAPES:
			if group.contains(letter):
				shape = SHAPES[group]
		at += SPEED * (1.35 if shape in [OPEN, WIDE, ROUND] else 0.8)
		# No two syllables are quite as loud.
		beats.append(Vector3(at, shape.x * (0.8 + 0.2 * sin(k * 2.4)), shape.y))
	beats.append(Vector3(at + 0.14, REST.x, REST.y))
	if length > 0.0:
		for b in beats.size():
			beats[b].x *= length / beats[-1].x if b < beats.size() - 1 else 1.0
		beats[-1].x = length
	return beats

static func shape_at(beats: Array[Vector3], t: float) -> Vector2:
	for i in range(1, beats.size()):
		if t < beats[i].x:
			var u := smoothstep(beats[i - 1].x, beats[i].x, t)
			return Vector2(lerpf(beats[i - 1].y, beats[i].y, u), lerpf(beats[i - 1].z, beats[i].z, u))
	return REST

func say(line: String) -> void:
	words = read(line)
	spoken = 0.0

func hush() -> void:
	words = []

func speaking() -> bool:
	return not words.is_empty() and spoken < words[-1].x

# clip is what the body does. voice, when given, is a mouth shape that beats everything else.
func live(delta: float, clip: String, voice := QUIET, stare := false) -> void:
	clock += delta
	spoken += delta
	var mood: Array = MOODS.get(clip, [1.0, 0.0, 0.0, 1.0])
	var calm := not MOODS.has(clip)
	var wish := Vector4(mood[0], mood[1], mood[2], mood[3])
	if calm:
		wish.z = grin
		wish.y = 0.25 * sin(clock * 0.7) * absf(sin(clock * 0.31))
		if lidded and not speaking():
			# He looks out from under his lids for a moment now and then.
			wish.x = 0.62 * smoothstep(0.55, 0.62, sin(clock * 0.9))
	elif clip == "Victory":
		wish.z *= 0.65 + 0.35 * sin(clock * 15.0)
	elif clip == "Roar":
		wish.z *= 0.94 + 0.06 * sin(clock * 47.0)
	if voice.x >= 0.0 or speaking():
		var shape := voice if voice.x >= 0.0 else shape_at(words, spoken)
		wish.z = shape.x
		wish.w = shape.y
		# Brows rise with the stressed syllables.
		wish.y += 0.5 * shape.x if calm else 0.0
	if stare:
		wish.x = 1.1
	var quick := 1.0 - exp(-delta * 16.0)
	shown.x = lerpf(shown.x, wish.x, quick)
	shown.y = lerpf(shown.y, wish.y, 1.0 - exp(-delta * 9.0))
	# Speech is already smooth. Easing it as well would swallow the closed lips.
	var soft := 1.0 - exp(-delta * (45.0 if voice.x >= 0.0 or speaking() else 14.0))
	# A voice timed by a film is taken as it is, even while the body moves in slow motion.
	shown.z = wish.z if voice.x >= 0.0 else lerpf(shown.z, wish.z, soft)
	shown.w = wish.w if voice.x >= 0.0 else lerpf(shown.w, wish.w, soft)
	_wink(stare)
	_glance(delta, calm and not stare)

# Shut in 0.06 s, open again in 0.13 s, sometimes twice.
func _wink(stare: bool) -> void:
	var since := clock - next_blink
	blink = 1.0
	if since < 0.0:
		return
	if stare:
		next_blink = clock + 0.8
		return
	blink = 1.0 - smoothstep(0.0, 0.06, since) + smoothstep(0.08, 0.21, since)
	if since > 0.21:
		next_blink = clock + (0.12 if rng.randf() < 0.16 else rng.randf_range(1.6, 5.2))

func _glance(delta: float, free: bool) -> void:
	if not free:
		look = Vector2.ZERO
	elif clock > next_look:
		look = Vector2.ZERO if look != Vector2.ZERO and rng.randf() < 0.6 else Vector2(rng.randf_range(-1, 1), rng.randf_range(-0.5, 0.5))
		next_look = clock + rng.randf_range(0.7, 3.2)
	# Eyes jump, they do not drift.
	gaze = gaze.lerp(look, 1.0 - exp(-delta * 28.0))

# Called whenever a clip has been played, which moves the same bones.
func show() -> void:
	var eyes := clampf(shown.x * blink, 0.0, 1.15)
	var open := clampf(shown.z, 0.0, 1.4)
	for side: String in ["L", "R"]:
		var mirror := 1.0 if side == "L" else -1.0
		_put("eye." + side, Vector3(0, 0, -0.012 * (1.0 - minf(eyes, 1.0)) if lidded else 0.0), Vector3(1, maxf(eyes, 0.03 if lidded else 0.07), 1))
		_put("pupil." + side, Vector3(gaze.x * 0.007, gaze.y * 0.004, 0), Vector3.ONE)
		var id := ids["brow." + side]
		var frown := minf(shown.y, 0.0)
		bones.set_bone_pose(id, bones.get_bone_rest(id) * Transform3D(Basis(Vector3.BACK, mirror * -0.14 * frown), Vector3(mirror * 0.004 * frown, 0.012 * shown.y, 0)))
	_put("lip", Vector3.ZERO, Vector3(shown.w * (1.0 + stretch * minf(open, 1.0)), 1, 1))
	# Shut lips are pressed a little forward, out of the curve of the chin.
	_put("mouth", Vector3(0, 0, 0.003 * (1.0 - minf(open, 1.0))), Vector3(1, maxf(0.04, open * gape), 1))
	_put("jaw", Vector3(0, -0.022 * maxf(0.0, (open - grin) * gape), 0), Vector3.ONE)

func _put(title: String, shift: Vector3, size: Vector3) -> void:
	bones.set_bone_pose(ids[title], bones.get_bone_rest(ids[title]) * Transform3D(Basis.from_scale(size), shift))
