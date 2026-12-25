extends Node3D

const ULTIMATE := preload("res://scenes/Ultimate.tscn")
const World = preload("res://scripts/world.gd")
const GuanYu = preload("res://scripts/guan_yu.gd")
const Heroes = preload("res://scripts/heroes.gd")
const Interface = preload("res://scripts/hud.gd")
const Battle = preload("res://scripts/battle.gd")
const Save = preload("res://scripts/save.gd")
const Scenery = preload("res://scripts/scenery.gd")
const Pack = preload("res://scripts/pack.gd")
const SPEED := 4.0
const RUN_SPEED := 6.0
# Radians per pixel, for a finger and for a mouse that turns the view without a button.
const DRAG_TURN := Vector2(0.006, 0.004)
const MOUSE_TURN := Vector2(0.0028, 0.002)
const MOVES := {
	"combo": &"Combo", "swing": &"Attack", "skill": &"Skill", "guard": &"Guard",
	"dodge": &"Dodge", "salute": &"Salute", "victory": &"Victory",
	"cheer_ready": &"Ready", "act_hurt": &"Hit", "act_tired": &"Defeat",
}
# The story so far. Every stage is saved the moment it begins.
enum {TALK, CART, BANDITS, HUNT, REPORT, DONE, GUARDS, DUEL, TRIUMPH, PEACE, FLEET, BLAZE, HOMECOMING, LEGEND}
# Where the last page of the keeper's talk sends the hero. Once everything is told, he may choose.
const ROUTE := {DONE: World.PASS, GUARDS: World.PASS, DUEL: World.PASS, PEACE: World.RIVER, FLEET: World.RIVER, BLAZE: World.RIVER}
const LINES := {
	TALK: ["เสบียงยังมาไม่ถึงหมู่บ้านเลย", "ช่วยไปดูรอยล้อเกวียนที่ทุ่งต้นอ้อทางเหนือทีนะ"],
	CART: ["เกวียนน่าจะผ่านทุ่งต้นอ้อ  ออกประตูเหนือไปได้เลย"],
	BANDITS: ["โจรโพกผ้าเหลืองปล้นเสบียงรึ  ฝากท่านจัดการด้วย"],
	HUNT: ["รอยเท้าโจรขึ้นเหนือไปถึงค่ายของเตียวก๊ก", "เห็นวงแสงบนพื้นเมื่อไรให้รีบออก  ฟ้าจะผ่าตรงนั้น"],
	REPORT: ["เตียวก๊กพ่ายแล้วจริงหรือ!", "เสบียงกลับมาครบ  เด็กๆ ได้กินอิ่มกันแล้ว", "รับสินน้ำใจจากชาวเมืองชิงหลิวไว้เถิด  ท่าน%s"],
	DONE: ["มีข่าวร้าย  ตั๋งโต๊ะยึดเมืองหลวงแล้ว", "กองทัพพันธมิตรติดอยู่หน้าด่านเฮาโลก๋วน  ไม่มีใครผ่านไปได้", "ข้าเตรียมม้าเร็วไว้ให้แล้ว  ท่าน%sจะออกเดินทางเลยไหม"],
	GUARDS: ["ทหารตั๋งโต๊ะยังเฝ้าหน้าด่านอยู่", "พลหอกแทงไกลแต่แทงตรง  ก้าวหลบข้างแล้วค่อยสวน", "ส่วนนายกองเกราะหนัก  ต้องฟันแรงเท่านั้นจึงจะเซ"],
	DUEL: ["ลิโป้เฝ้าด่านอยู่บนหลังม้าเซ็กเธาว์", "เห็นเส้นแดงบนพื้นเมื่อไรให้หลบออกข้าง  ม้าจะพุ่งมาตามเส้นนั้น"],
	TRIUMPH: ["ท่านเอาชนะลิโป้ได้หรือ!  ทั้งแผ่นดินเล่าลือกันแล้ว", "กองทัพพันธมิตรผ่านด่านไปได้ก็เพราะท่าน", "นี่คือรางวัลจากเหล่าขุนศึก  รับไว้เถิด  ท่าน%s"],
	PEACE: ["ศึกใหญ่มาถึงแล้ว  โจโฉยกทัพเรือลงแม่น้ำแยงซี", "ขงเบ้งกับจิวยี่จะใช้ไฟเผากองเรือที่ผาแดงคืนนี้", "แต่ต้องมีคนบุกขึ้นเรือธงก่อน  ท่าน%sจะไปไหม"],
	FLEET: ["เรือของโจโฉล่ามโซ่ติดกันไว้ทุกลำ", "พื้นไม้มีควันเมื่อไรให้รีบออก  ไฟจะลุกและลามตามลม", "ล่อศัตรูเข้ากองไฟได้  พวกมันก็ร้อนเป็นเหมือนกัน"],
	BLAZE: ["เตียวเลี้ยวเฝ้าเรือธงอยู่  คันธนูของเขายิงไฟได้แม่นนัก", "อยู่ไกลเขาจะยิง  เข้าใกล้เขาจะถอย  ต้อนให้จนมุมให้ได้"],
	HOMECOMING: ["แสงไฟที่ผาแดงเห็นมาถึงชิงหลิวเลย!", "โจโฉถอยกลับเหนือไปแล้ว  แผ่นดินใต้รอดเพราะท่าน", "ซุนกวนกับเล่าปี่ฝากของขวัญมาให้  รับไว้เถิด  ท่าน%s"],
	LEGEND: ["ชาวเมืองเล่าเรื่องของท่านทุกคืนเลย", "อยากกลับไปประลองที่ไหน  ข้าเตรียมทั้งม้าทั้งเรือไว้แล้ว"],
}
const THREAT_TIME := 3.6
const REWARD := [100, 100]
const TRIBUTE := [200, 200]
const BOUNTY := [400, 400]
# From the last soldier's fall until the gate of the pass opens.
const MUSTER := 3.4
# Sun angle, colour and strength, then the air of each area: how thick the haze gets and where it starts.
const DAY := {"sun": Vector3(-38, 58, 0), "light": Color(1, 0.9, 0.72), "power": 1.25, "top": Color(0.36, 0.56, 0.86), "low": Color(0.95, 0.91, 0.84),
	"ground": Color(0.78, 0.74, 0.62), "ambient": 0.74, "fog": Color(0.72, 0.86, 0.93), "haze": 0.62, "clear": 8.0}
const DUSK := {"sun": Vector3(-23, 64, 0), "light": Color(1, 0.74, 0.52), "power": 1.2, "top": Color(0.42, 0.36, 0.62), "low": Color(0.98, 0.76, 0.66),
	"ground": Color(0.56, 0.44, 0.46), "ambient": 0.8, "fog": Color(0.86, 0.5, 0.4), "haze": 0.7, "clear": 2.0}
const DUSK_SKY := {"zenith": Color("4a4f8c"), "horizon": Color("ffb27a"), "peaks": Color("7a4a62"), "cloud_lit": Color("ffcf9a"),
	"cloud_shade": Color("a8637a"), "sun_glow": Color("ffa04a")}
# Before sunrise at the pass: cold air, so the torches carry the warmth.
const DAWN := {"sun": Vector3(-30, 48, 0), "light": Color(0.86, 0.88, 1.0), "power": 1.05, "top": Color(0.3, 0.38, 0.58), "low": Color(0.78, 0.74, 0.8),
	"ground": Color(0.44, 0.44, 0.5), "ambient": 0.82, "fog": Color(0.58, 0.62, 0.74), "haze": 0.72, "clear": 4.0}
const DAWN_SKY := {"zenith": Color("34466f"), "horizon": Color("e3b7a4"), "peaks": Color("4c5876"), "cloud_lit": Color("dfc3bf"),
	"cloud_shade": Color("6f7896"), "sun_glow": Color("ffc9a0")}
# Red Cliffs at midnight: a cold moon behind, fire everywhere else.
const NIGHT := {"sun": Vector3(-40, 52, 0), "light": Color(0.66, 0.76, 1.0), "power": 0.95, "top": Color(0.2, 0.28, 0.52), "low": Color(0.72, 0.46, 0.42),
	"ground": Color(0.42, 0.32, 0.4), "ambient": 0.86, "fog": Color(0.34, 0.13, 0.11), "haze": 0.66, "clear": 14.0}
const NIGHT_SKY := {"zenith": Color("0f1a3c"), "horizon": Color("a8523c"), "peaks": Color("241f3a"), "cloud_lit": Color("5b5f8c"),
	"cloud_shade": Color("7a3b3c"), "sun_glow": Color("9fb6ff")}

@onready var world: World = $World
@onready var player: CharacterBody3D = $Player
@onready var visual: GuanYu = $Player/Visual
@onready var rig: Node3D = $CameraRig
@onready var pitch: Node3D = $CameraRig/Pitch
@onready var arm: SpringArm3D = $CameraRig/Pitch/SpringArm3D
@onready var camera: Camera3D = $CameraRig/Pitch/SpringArm3D/Camera3D
@onready var hud: Interface = $Overlay/HUD
@onready var battle: Battle = $Battle

var film: Node3D
var page := -1
var speaker := ""
var script_lines: Array = []
var story := TALK
var save := Save.new()
var packs: Dictionary[int, Pack] = {World.PASS: Pack.new("hulao"), World.RIVER: Pack.new("chibi")}
# Chapters that have been drawn once behind the cover.
var toured: Array[int] = []
var loading := true
# The boss's entrance is watched through a second camera.
var stage := Camera3D.new()
var threat := 0.0
var muster := 0.0
var warned := false
var closeness := 0.0
var steady := false
var last_line := ""
var move_finger := -1
var camera_finger := -1
var guard_finger := -1
# The cursor is hidden and turns the view. Tab sets it loose for the buttons on screen.
var captured := false
var loose := false
var talk_time := -1000
# Set once a mouse or keyboard has been used, so closing a menu takes the cursor again.
var steering := false
var back_time := -1000
var back_lost := false
var zoom := 3.8
# 0 is the full picture. Every step up is lighter to draw.
const SHARPNESS := [1.0, 0.8, 0.5]
const COARSENESS := [1.0, 2.0, 8.0]
const PLANTS := [1.0, 0.7, 0.35]
const SUN_REACH := [32.0, 32.0, 10.0]
var quality := 0
# The page saw no graphics card behind the browser (see html/head_include in export_presets.cfg).
var weak := false
var frame_at := 0
var window := Vector2.ZERO
var trial := 0.0
var slow := 0
var settled := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	world.process_mode = Node.PROCESS_MODE_PAUSABLE
	arm.add_excluded_object(player.get_rid())
	hud.interact_requested.connect(interact)
	hud.menu_requested.connect(open_menu)
	hud.motion_requested.connect(_practice)
	hud.camera_reset.connect(reset_camera)
	hud.setting_changed.connect(_on_setting)
	hud.restart_requested.connect(restart)
	hud.purchase_requested.connect(_buy)
	hud.hero_requested.connect(_choose)
	hud.road_requested.connect(_ride)
	add_child(stage)
	for pack: Pack in packs.values():
		add_child(pack)
	stage.fov = 40
	battle.setup(world, player, visual)
	battle.met.connect(_on_met)
	battle.told.connect(hud.tell)
	battle.changed.connect(func() -> void: hud.show_stats(battle))
	battle.won.connect(_on_won)
	var data := save.read()
	if DisplayServer.get_name() != "headless":
		if OS.has_feature("web"):
			# Sharp on phones, with everything on screen the same size as before.
			get_window().content_scale_factor = DisplayServer.screen_get_scale()
		var settings: Variant = data.get("settings")
		$Sun.shadow_enabled = not (settings is Dictionary and settings.get("shadows") is bool and not settings.shadows)
		weak = OS.has_feature("web") and JavaScriptBridge.eval("window.noGraphicsCard ? 1 : 0", true) == 1
		var picture: Variant = settings.get("picture") if settings is Dictionary else null
		hud.set_level("picture", int(picture) if picture is float else 0)
		var cover := await _cover()
		await _rehearse(cover, [[World.VILLAGE, ""], [World.CAMP, "boss"], [World.FIELD, "bandits"]])
		_uncover(cover)
	_load(data)
	_travel(World.VILLAGE)
	player.position = Vector3(0, 0, 5.5)
	_follow()
	_journal()
	# Asked once, of new players and of saves from before there was a choice.
	if not data.has("hero") and DisplayServer.get_name() != "headless":
		open_menu("เลือกขุนพล")

# --- smooth play --------------------------------------------------------------------

# Hides the screen and holds the game still. Returns the words on it.
func _cover() -> Label:
	var cover := CanvasLayer.new()
	cover.layer = 50
	var sheet := ColorRect.new()
	sheet.color = Color("17363a")
	sheet.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var words := Label.new()
	words.text = "กำลังเตรียมฉาก"
	words.add_theme_font_override("font", hud.THAI)
	words.add_theme_font_size_override("font_size", 24)
	words.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(cover)
	cover.add_child(sheet)
	sheet.add_child(words)
	AudioServer.set_bus_mute(0, true)
	battle.sound.asleep = true
	get_tree().paused = true
	set_process_input(false)
	set_process_unhandled_input(false)
	set_physics_process(false)
	set_process(false)
	await _frames(2)
	return words

func _uncover(words: Label) -> void:
	battle.sound.asleep = false
	battle.sound._mute()
	set_process_input(true)
	set_process_unhandled_input(true)
	set_physics_process(true)
	set_process(true)
	get_tree().paused = false
	words.get_parent().get_parent().queue_free()

# Browsers compile a shader the first time it is drawn and freeze meanwhile. Draw everything once behind a cover.
func _rehearse(words: Label, stops: Array) -> void:
	var steps := 0
	# Firefox prepares shaders far more slowly: 13 s in all on a fast computer, where the others need 4.
	var firefox: bool = OS.has_feature("web") and JavaScriptBridge.eval("/firefox/i.test(navigator.userAgent) ? 1 : 0", true) == 1
	var patience := "Firefox อาจใช้เวลาถึงครึ่งนาที เกมไม่ได้ค้าง\nเปิดด้วย Chrome, Edge หรือ Safari จะเร็วกว่า" if firefox else "ครั้งแรกใช้เวลานานกว่าปกติเล็กน้อย"
	player.position = Vector3(0, 0, 3.4)
	for stop: Array in stops:
		steps += 1
		words.text = "กำลังเตรียมฉาก%s\n%s" % ["  %d / %d" % [steps, stops.size()] if stops.size() > 1 else "", patience]
		await _frames(2)
		world.load_area(stop[0])
		_mood(stop[0])
		battle.enter_area(stop[1])
		_follow()
		# Firelight needs its own shaders, so these are drawn once more beside a flame.
		for lit: bool in [false, true] if stop[0] not in [World.VILLAGE, World.FIELD] else [false]:
			if lit:
				var lamp := OmniLight3D.new()
				lamp.omni_range = 14
				lamp.position = Vector3(0, 1.5, 2)
				world.add_child(lamp)
			battle.rehearse(Vector3(0, 0.6, 0.6))
			await _swing_once(visual)
		for who: int in {World.FIELD: [Heroes.ZHANG_FEI, Heroes.ZHAO_YUN], World.PASS: [Heroes.GUAN_YU, Heroes.ZHANG_FEI, Heroes.ZHAO_YUN], World.RIVER: [Heroes.GUAN_YU, Heroes.ZHANG_FEI, Heroes.ZHAO_YUN]}.get(stop[0], [Heroes.GUAN_YU]):
			_open_film(stop[0], stop[0] != World.VILLAGE, who)
			for moment: float in [5.6, 7.4, 7.7, 8.2]:
				film.elapsed = moment
				await _frames(2)
			# The trail of the blade has a shader of its own in the film, and another one out of reach of any lamp.
			film.set_process(false)
			for lit: bool in [true, false]:
				if not lit:
					for lamp in film.find_children("*", "OmniLight3D", true, false):
						lamp.hide()
				film.hero.reset_pose()
				await _swing_once(film.hero)
			_close_film()
	visual.reset_pose()
	camera.make_current()
	battle.shake = 0
	await battle.sound.wake()

# Downloads a chapter if it is not here yet and draws it once. False if it would not come.
func _open_road(area: int) -> bool:
	if area in toured or DisplayServer.get_name() == "headless":
		return true
	_clear_input()
	var words := await _cover()
	var pack := packs[area]
	pack.fetch()
	while pack.busy:
		words.text = "กำลังเดินทางไป%s  %s" % [World.NAMES[area], pack.progress()]
		await _frames(1)
	if pack.here():
		await _rehearse(words, [[area, "guards" if area == World.PASS else "fleet"]])
		toured.append(area)
	_uncover(words)
	return area in toured

func _swing_once(hero: GuanYu) -> void:
	hero.perform(&"Attack")
	for i in 14:
		hero.animate(0.03, 0.0, false, false)
		if i % 5 == 4:
			await _frames(1)
	await _frames(1)

func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame

# Watches the pace in two-second windows and trades sharpness for smoothness on slower machines.
func _process(_delta: float) -> void:
	_watch_mouse()
	# Real time: Godot's own clock runs slow once a frame takes longer than 0.13 s.
	var now := Time.get_ticks_usec()
	var gap := (now - frame_at) / 1e6
	frame_at = now
	if get_tree().paused or film or DisplayServer.get_name() == "headless":
		window = Vector2.ZERO
		return
	_pace(gap)

func _pace(gap: float) -> void:
	if settled or hud.levels["picture"] != 0:
		return
	# Capped, so one hitch or a hidden tab does not look like a slow machine.
	window += Vector2(minf(gap, 0.5), 1)
	if window.x < 2.0:
		return
	var pace := window.x / window.y
	window = Vector2.ZERO
	if pace > 1.0 / 25.0 and quality < 2:
		_set_quality(2)
		return
	slow = slow + 1 if pace > 1.0 / 45.0 else 0
	if slow < 2:
		return
	slow = 0
	if quality == 0:
		trial = pace
	if quality < 2:
		_set_quality(quality + 1)
		return
	settled = true
	# Held at 30 a second whatever is drawn: the browser is saving power, so give most of the picture back.
	if absf(pace - 1.0 / 30.0) < 0.0015 and absf(trial - pace) < 0.0015:
		_set_quality(1)

func _set_quality(step: int) -> void:
	quality = step
	var view := get_viewport()
	view.msaa_3d = Viewport.MSAA_2X if step == 0 else Viewport.MSAA_DISABLED
	# Drawn by the processor alone, only the number of pixels matters.
	view.scaling_3d_scale = 0.35 if weak and step == 2 else SHARPNESS[step]
	view.mesh_lod_threshold = COARSENESS[step]
	Scenery.plants = PLANTS[step]
	for patch in get_tree().get_nodes_in_group("plants"):
		Scenery.thin(patch)
	RenderingServer.directional_shadow_atlas_set_size(2048 if step == 0 else 1024, true)
	$Daylight.environment.glow_enabled = step < 2
	# Shorter, not off: a sun without shadows needs new shaders and would freeze the game.
	$Sun.directional_shadow_max_distance = SUN_REACH[step]

func _choose_picture(choice: int) -> void:
	window = Vector2.ZERO
	trial = 0.0
	slow = 0
	settled = false
	_set_quality(3 - choice if choice else 2 if weak else 0)

# --- progress ---------------------------------------------------------------------

func _load(data: Dictionary) -> void:
	battle.level = Save.whole(data, "level", 1, Battle.MAX_LEVEL)
	battle.exp_points = Save.whole(data, "exp", 0, Save.MAX_NUMBER)
	if battle.level < Battle.MAX_LEVEL:
		battle.exp_points = mini(battle.exp_points, 30 * battle.level - 1)
	battle.coins = Save.whole(data, "coins", 0, Save.MAX_NUMBER)
	for kind: String in battle.gear:
		battle.gear[kind] = Save.whole(data, kind, 0, Battle.PRICES.size())
	story = Save.whole(data, "story", TALK, LEGEND)
	_cast(Save.whole(data, "hero", 0, Heroes.CAST.size() - 1))
	var settings: Variant = data.get("settings")
	if settings is Dictionary:
		for key: String in hud.toggles:
			if settings.get(key) is bool:
				hud.toggles[key].button_pressed = settings[key]
		for key: String in hud.LEVELS:
			if settings.has(key):
				hud.set_level(key, Save.whole(settings, key, hud.LEVELS[key][1], hud.LEVELS[key][2]) if settings[key] is float else hud.LEVELS[key][4])
	loading = false
	match save.status:
		Save.LOADED:
			last_line = "ยินดีต้อนรับกลับ  โหลดความคืบหน้าแล้ว"
		Save.RESTORED:
			hud.tell("ไฟล์เซฟเสีย  กู้คืนจากไฟล์สำรองแล้ว", 6.0)
		Save.BROKEN:
			hud.tell("เปิดไฟล์เซฟไม่ได้  เริ่มใหม่และเก็บไฟล์เดิมไว้ให้", 6.0)
		Save.NEWER:
			hud.tell("เซฟนี้มาจากเกมรุ่นใหม่กว่า\nรอบนี้จะไม่บันทึก เพื่อรักษาไฟล์เดิม", 6.0)
	hud.save_note = "บันทึกอัตโนมัติ"
	if save.frozen:
		hud.save_note = "รอบนี้ไม่บันทึก"
	elif not OS.is_userfs_persistent():
		hud.save_note = "เบราว์เซอร์นี้เก็บเซฟไม่ได้"
		hud.tell("เบราว์เซอร์นี้เก็บเซฟไม่ได้  ปิดหน้าแล้วความคืบหน้าจะหาย\nลองเลิกใช้โหมดส่วนตัว", 6.0)

func _save() -> void:
	if loading or save.frozen:
		return
	var settings := {}
	settings.merge(hud.levels)
	for key: String in hud.toggles:
		settings[key] = hud.toggles[key].button_pressed
	var data := {"level": battle.level, "exp": battle.exp_points, "coins": battle.coins, "story": story, "hero": hud.who, "settings": settings}
	data.merge(battle.gear)
	if save.write(data):
		return
	hud.save_note = "บันทึกไม่สำเร็จ"
	hud.tell("บันทึกความคืบหน้าไม่สำเร็จ  พื้นที่เก็บข้อมูลอาจเต็ม", 4.0)

# Another general steps in where the last one stood.
func _cast(who: int) -> void:
	if who == hud.who:
		return
	var next: GuanYu = Heroes.CAST[who].scene.instantiate()
	next.rotation = visual.rotation
	player.remove_child(visual)
	visual.queue_free()
	visual = next
	player.add_child(visual)
	battle.wear(visual)
	hud.set_hero(who)

func _choose(who: int) -> void:
	if who != hud.who and (world.area != World.VILLAGE or visual.down):
		hud.details.text = "เปลี่ยนขุนพลได้ในเมืองชิงหลิวเท่านั้น"
		return
	_cast(who)
	_save()
	open_menu("")

# Asked for twice in the settings menu.
func restart() -> void:
	battle.level = 1
	battle.exp_points = 0
	battle.coins = 0
	for kind: String in battle.gear:
		battle.gear[kind] = 0
	battle.energy = 30
	battle.greeted.clear()
	story = TALK
	open_menu("")
	_wake(Vector3(0, 0, 5.5), "")
	_save()

func _advance(next: int) -> void:
	story = next
	_save()
	_journal()
	hud.show_objective()

func _travel(area: int) -> void:
	world.barred = story < HUNT
	warned = false
	muster = 0
	# Once beaten, the bandits stay away until the whole story is told.
	var who := ""
	if area == World.FIELD and (story < HUNT or (story >= DONE and world.area == World.VILLAGE)):
		who = "bandits"
	elif area == World.CAMP and (story == HUNT or story >= DONE):
		who = "boss"
	elif area == World.PASS and story != TRIUMPH:
		who = "lubu" if story == DUEL else "guards"
	elif area == World.RIVER and story != HOMECOMING:
		who = "liao" if story == BLAZE else "fleet"
	world.load_area(area)
	_mood(area)
	battle.enter_area(who)

func _mood(area: int) -> void:
	var air: Dictionary = {World.CAMP: DUSK, World.PASS: DAWN, World.RIVER: NIGHT}.get(area, DAY)
	$Sun.rotation_degrees = air.sun
	$Sun.light_color = air.light
	$Sun.light_energy = air.power
	var env: Environment = $Daylight.environment
	var dome: ProceduralSkyMaterial = env.sky.sky_material
	dome.sky_top_color = air.top
	dome.sky_horizon_color = air.low
	dome.ground_horizon_color = air.ground
	env.ambient_light_energy = air.ambient
	env.fog_light_color = air.fog
	env.fog_density = air.haze
	env.fog_depth_begin = air.clear
	if air != DAY:
		var paints := DUSK_SKY if air == DUSK else DAWN_SKY if air == DAWN else NIGHT_SKY
		for paint: String in paints:
			world.sky.set_shader_parameter(paint, paints[paint])
		world.sky.set_shader_parameter("sun", $Sun.basis.z)
		world.art.skin.set_shader_parameter("glow", 1.8)

func _on_won() -> void:
	if battle.group == "boss":
		last_line = "เตียวก๊กพ่ายแล้ว  ค่ายโพกผ้าเหลืองแตก"
		world.unbar()
		_advance(REPORT if story == HUNT else story)
		return
	if battle.group == "guards":
		last_line = "ทหารเฝ้าด่านแตกพ่าย  ประตูด่านกำลังเปิด!"
		muster = MUSTER
		_advance(DUEL if story == GUARDS else story)
		return
	if battle.group == "lubu":
		last_line = "ลิโป้ถอยทัพ  ด่านเฮาโลก๋วนแตกแล้ว"
		_advance(TRIUMPH if story == DUEL else story)
		return
	if battle.group == "fleet":
		last_line = "ทหารเรือแตกพ่าย  มีคนออกมาจากหอเรือ!"
		muster = MUSTER
		_advance(BLAZE if story == FLEET else story)
		return
	if battle.group == "liao":
		last_line = "เตียวเลี้ยวถอยทัพ  กองเรือโจโฉลุกเป็นทะเลเพลิง"
		_advance(HOMECOMING if story == BLAZE else story)
		return
	last_line = "โจรแตกพ่าย  รอยล้อเกวียนมุ่งขึ้นเหนือ" + ("\nได้เงินแล้ว แวะร้านค้าในเมืองก่อนก็ได้" if battle.can_shop() else "")
	if story in [CART, BANDITS]:
		world.unbar()
		_advance(HUNT)
	else:
		_advance(story)

func _on_setting(key: String, value: Variant) -> void:
	match key:
		"shadows":
			$Sun.shadow_enabled = value
		"sound":
			battle.sound.on = value
		"volume":
			AudioServer.set_bus_volume_linear(0, value / 100.0)
			if not loading:
				# Touching the volume means wanting to hear it.
				hud.toggles["sound"].button_pressed = true
				battle.sound.play("hit1")
		"music":
			battle.sound.music = value / 100.0
			if not loading:
				hud.toggles["sound"].button_pressed = true
		"effects":
			battle.sound.effects = value / 100.0
			if not loading:
				hud.toggles["sound"].button_pressed = true
				battle.sound.play("hit1")
		"shake":
			steady = not value
		"picture":
			_choose_picture(value)
	_save()

# Wake up beside the well with nothing gained and nothing lost.
func _revive() -> void:
	var advice := "แวะร้านค้าเสริมกำลังก่อนกลับไปสู้" if battle.can_shop() else "พักให้หายแล้วค่อยกลับไปสู้"
	_wake(Vector3(-1.6, 0, 3.0), "ฟื้นแล้วที่ข้างบ่อน้ำ " + advice)

func _wake(at: Vector3, news: String) -> void:
	_clear_input()
	_travel(World.VILLAGE)
	visual.reset_pose()
	visual.rotation.y = 0
	player.position = at
	reset_camera()
	last_line = news
	_journal()

func _journal() -> void:
	# Fetched quietly as soon as the road is open, so the ride seldom has to wait.
	if story in ROUTE and DisplayServer.get_name() != "headless":
		packs[ROUTE[story]].fetch()
	var home := world.area == World.VILLAGE
	var task := ""
	match story:
		TALK:
			task = "คุยกับผู้ดูแลคลังข้างบ่อน้ำ" if home else "กลับไปคุยกับผู้ดูแลคลัง"
		CART:
			task = "ออกประตูเหนือไปทุ่งต้นอ้อ" if home else "ดูเกวียนข้างธงคราม"
		BANDITS:
			task = "กลับไปไล่โจรที่ทุ่ง" if home else "ไล่โจรโพกผ้าเหลืองหลังเกวียน"
		HUNT:
			task = "ปราบเตียวก๊กที่แท่นบูชา" if world.area == World.CAMP else "ขึ้นเหนือไปค่ายโพกผ้าเหลือง"
		REPORT:
			task = "แจ้งข่าวดีกับผู้ดูแลคลัง" if home else "กลับไปหาผู้ดูแลคลัง"
		DONE:
			task = "ผู้ดูแลคลังมีข่าวจากเมืองหลวง" if home else "กลับไปหาผู้ดูแลคลัง"
		GUARDS:
			task = "ฝ่าทหารเฝ้าด่านเฮาโลก๋วน" if world.area == World.PASS else "ขอม้าเร็วจากผู้ดูแลคลัง"
		DUEL:
			task = "เอาชนะลิโป้หน้าด่าน" if world.area == World.PASS else "ขอม้าเร็วกลับไปสู้ลิโป้"
		TRIUMPH:
			task = "แจ้งข่าวชัยชนะกับผู้ดูแลคลัง" if home else "กลับเมืองชิงหลิวทางประตูใต้"
		PEACE:
			task = "ผู้ดูแลคลังมีข่าวจากแม่น้ำแยงซี" if home else "กลับไปหาผู้ดูแลคลัง"
		FLEET:
			task = "ปราบทหารเรือบนเรือธงโจโฉ" if world.area == World.RIVER else "ขอเรือเร็วจากผู้ดูแลคลัง"
		BLAZE:
			task = "เอาชนะเตียวเลี้ยวกลางกองไฟ" if world.area == World.RIVER else "ขอเรือเร็วกลับไปสู้เตียวเลี้ยว"
		HOMECOMING:
			task = "แจ้งข่าวชัยชนะกับผู้ดูแลคลัง" if home else "กลับเมืองชิงหลิวทางสะพานเรือ"
		LEGEND:
			task = "จบตอนที่ 3 แล้ว  ·  ท้าสู้อีกครั้งได้ทุกสนาม"
	var hint := "ลากเพื่อหมุนกล้อง" if hud.touch else "WASD เดิน · Shift วิ่ง · Space หลบ · Q ตั้งรับ\nคลิกซ้าย ฟัน · คลิกขวา ฟันแรง · Tab ใช้เมาส์กดปุ่ม"
	hud.update_journal(World.NAMES[world.area], task, hint if last_line.is_empty() else last_line)

# Where the present task is, for the map.
func goal() -> Vector3:
	var north := Vector3(0, 0, -World.GATE_Z)
	match world.area:
		World.VILLAGE:
			return World.KEEPER if story == TALK or story >= REPORT else north
		World.FIELD:
			if story == TALK or story >= REPORT:
				return -north
			return World.CART if story == CART else Vector3(0, 0, -5.2) if story == BANDITS else north
	return World.BOSS if muster > 0 or (battle.group and not battle.cleared) else -north

func nearby() -> bool:
	return world.keeper != null and player.position.distance_to(World.KEEPER) <= 2.0

# What E does here: talk or buy. Anywhere else it drinks a potion. All three stalls sell the same goods.
func offer() -> String:
	var stall := world.stall_near(player.position)
	if stall != Vector3.INF:
		var gap := player.position.distance_to(stall)
		if gap <= 2.1 and not (nearby() and player.position.distance_to(World.KEEPER) < gap):
			return "ซื้อ"
	return "คุย" if nearby() else ""

func _buy(kind: String) -> void:
	var cost := battle.price(kind)
	if battle.buy(kind):
		_save()
		hud.show_shop(battle, "ขอบคุณที่อุดหนุน")
	else:
		hud.show_shop(battle, "เงินไม่พอ  ขาดอีก %d เหรียญ" % (cost - battle.coins) if cost else "เสริมครบทุกขั้นแล้ว")

func interact() -> void:
	if get_tree().paused:
		return
	if page == -1:
		var deal := offer()
		if deal == "ซื้อ":
			hud.show_shop(battle, "สู้โจรและบอสเพื่อหาเงินเพิ่ม")
			open_menu("ร้านค้า")
			return
		if deal.is_empty():
			_practice(&"Potion")
			return
		_clear_input()
		visual.reset_pose()
		visual.perform(&"Salute")
		world.guest = player.position
		world.keeper.talking = true
		speaker = "ผู้ดูแลคลัง"
		script_lines = LINES[story]
	elif page == script_lines.size() - 1:
		_finish_dialog()
		return
	page += 1
	last_line = script_lines[page].replace("%s", Heroes.CAST[hud.who].name)
	hud.show_line(speaker, last_line, page, script_lines.size(), "ออกเดินทาง" if story in ROUTE else "เลือกสนาม" if story == LEGEND else "รับทราบ")
	world.keeper.face.say(last_line)
	_film_talk()
	stage.make_current()
	# From close by he would stand in front of the lens.
	player.hide()
	battle.sound.play("page")

# The last page was read. Leaving early with Esc settles nothing.
func _finish_dialog() -> void:
	var told := world.keeper != null
	_end_dialog()
	if not told:
		return
	if story == TALK:
		_advance(CART)
	elif story == REPORT:
		var news := battle.gain(REWARD[0], REWARD[1])
		battle.sound.play("win")
		hud.tell("จบเรื่อง  โจรโพกผ้าเหลือง\n" + news, 6.0)
		_advance(DONE)
	elif story == TRIUMPH:
		var news := battle.gain(TRIBUTE[0], TRIBUTE[1])
		battle.sound.play("win")
		hud.tell("จบตอนที่ 2  ศึกด่านเฮาโลก๋วน\n" + news, 6.0)
		_advance(PEACE)
	elif story == HOMECOMING:
		var news := battle.gain(BOUNTY[0], BOUNTY[1])
		battle.sound.play("win")
		hud.tell("จบตอนที่ 3  ศึกผาแดง\n" + news, 6.0)
		_advance(LEGEND)
	elif story == LEGEND:
		open_menu("ออกเดินทาง")
	elif story in ROUTE:
		_ride(ROUTE[story])

func _ride(area: int) -> void:
	open_menu("")
	if not await _open_road(area):
		hud.tell("โหลดสนามไม่สำเร็จ  ตรวจอินเทอร์เน็ตแล้วคุยอีกครั้ง", 5.0)
		return
	if story in [DONE, PEACE]:
		_advance(GUARDS if story == DONE else FLEET)
	_travel(area)
	player.position = Vector3(0, 0, 7.1)
	visual.rotation.y = PI
	reset_camera()
	last_line = ""
	_journal()

func _end_dialog() -> void:
	visual.reset_pose()
	player.show()
	page = -1
	hud.show_line("", "", -1, 0)
	if world.keeper:
		world.keeper.talking = false
		world.keeper.face.hush()
		camera.make_current()
	if battle.parley:
		last_line = ""
		camera.make_current()
		battle.boss.idle = "Idle"
		battle.parley = false
		battle.alert()
	_journal()

# The boss looks up, speaks, and the fight begins.
func _on_met() -> void:
	_clear_input()
	visual.reset_pose()
	var to := battle.boss.position - player.position
	visual.rotation.y = atan2(to.x, to.z)
	threat = 0
	speaker = battle.boss.title
	script_lines = [battle.boss.threat]
	page = 0
	last_line = battle.boss.threat
	hud.show_line(speaker, last_line, 0, 1, "เริ่มสู้")
	battle.boss.idle = battle.boss.taunt
	battle.boss.figure.face.say(last_line)
	player.hide()
	battle.boss.greet(battle)
	_film_boss()
	stage.make_current()

func _film_boss() -> void:
	var u := smoothstep(0.0, THREAT_TIME * 0.5, threat)
	var foot := battle.boss.position
	var view := battle.boss.view
	stage.position = foot + (view[0] as Vector3).lerp(view[1], u)
	stage.look_at(foot + Vector3.UP * float(view[2]))

# Over the hero's shoulder, on the side where the keeper's brush does not hide his mouth.
func _film_talk() -> void:
	var toward := (world.guest - World.KEEPER) * Vector3(1, 0, 1)
	toward = toward.normalized() if toward.length() > 0.1 else Vector3.BACK
	stage.position = World.KEEPER + toward * 1.3 + Vector3.UP.cross(toward) * 0.42 + Vector3.UP * 1.0
	stage.look_at(World.KEEPER + Vector3.UP * 0.82)

func open_menu(title: String) -> void:
	battle.sound.play("click")
	_clear_input()
	get_tree().paused = not title.is_empty()
	hud.show_menu(title)
	if steering and title.is_empty():
		_capture()

# Browsers grant this only during a click or key press. A refusal is harmless: the next press asks again.
func _capture() -> void:
	steering = true
	if not loose and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _watch_mouse() -> void:
	var now := Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
	var wanted := not loose and (film != null or not get_tree().paused)
	if now and not wanted:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif captured and not now and wanted:
		# Esc in a browser takes the mouse back and may never reach the game as a key.
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		_back(true)
	captured = now

# Esc leaves whatever is open. One press can arrive twice: as a key and as a lost mouse.
func _back(lost := false) -> void:
	if lost != back_lost and Time.get_ticks_msec() - back_time < 200:
		return
	back_lost = lost
	back_time = Time.get_ticks_msec()
	if film:
		film.finish()
	elif page >= 0:
		_end_dialog()
	else:
		open_menu("" if get_tree().paused else "หยุดเกม")

func _practice(clip: StringName) -> void:
	if page >= 0 or visual.down:
		return
	if clip == &"Potion":
		if not get_tree().paused:
			battle.drink()
		return
	if get_tree().paused:
		open_menu("")
		visual.reset_pose()
	if clip == &"Skill" and battle.fighting() and battle.energy < battle.SKILL_COST:
		hud.tell("พลังไม่พอ  ฟันโดนศัตรูเพื่อเพิ่มพลัง", 1.4)
		return
	if clip == &"Movie":
		_play_movie()
	else:
		var way := _heading()
		if clip == &"Dodge" and way != Vector3.ZERO:
			visual.rotation.y = atan2(way.x, way.z)
		visual.perform(clip)
		if hud.EMOTIONS.has(clip) and (visual.action == clip or (clip == &"Ready" and visual.action == &"")):
			hud.show_emotion(clip)

func _play_movie() -> void:
	if film or page >= 0 or get_tree().paused or visual.down:
		return
	var strike := battle.fighting()
	# A press meant for the last bandit should not start the full film.
	if battle.cleared and hud.banner_time > 0:
		return
	if strike:
		if battle.energy < battle.MAX_ENERGY:
			hud.tell("ไม้ตายใช้พลังเต็มหลอด  ฟันโดนศัตรูเพื่อเพิ่มพลัง", 1.6)
			return
		battle.energy = 0
		hud.show_stats(battle)
	_clear_input()
	get_tree().paused = true
	hud.hide()
	_open_film(world.area if strike else World.VILLAGE, strike, hud.who)
	film.connect("finished", _end_movie, CONNECT_ONE_SHOT)

func _open_film(area: int, brief: bool, who := Heroes.GUAN_YU) -> void:
	battle.sound.film = true
	film = ULTIMATE.instantiate()
	film.brief = brief
	film.area = area
	film.who = who
	film.steady = steady
	film.process_mode = Node.PROCESS_MODE_ALWAYS
	world.hide()
	player.hide()
	$Sun.hide()
	film.get_node("Score").volume_linear *= battle.sound.music
	film.get_node("Blade").volume_linear *= battle.sound.effects
	add_child(film)
	if quality == 2:
		film.view.environment.glow_enabled = false
		film.get_node("Sun").directional_shadow_max_distance = SUN_REACH[quality]

func _close_film() -> void:
	battle.sound.film = false
	film.hide()
	film.queue_free()
	film = null
	camera.make_current()
	world.show()
	player.show()
	$Sun.show()

func _end_movie() -> void:
	if not film:
		return
	var strike: bool = film.brief
	_close_film()
	hud.show()
	_clear_input()
	get_tree().paused = false
	if strike:
		battle.dragon()

func reset_camera() -> void:
	rig.rotation.y = 0
	pitch.rotation.x = deg_to_rad(-7)
	zoom = 3.8

func _rotate_camera(offset: Vector2) -> void:
	offset *= hud.levels["mouse"] / 100.0
	rig.rotation.y -= offset.x
	pitch.rotation.x = clampf(pitch.rotation.x - offset.y, deg_to_rad(-48), deg_to_rad(5))

func _clear_input() -> void:
	move_finger = -1
	camera_finger = -1
	guard_finger = -1
	hud.stick = Vector2.ZERO
	hud.queue_redraw()
	player.velocity = Vector3.ZERO
	for action: String in ["move_up", "move_down", "move_left", "move_right", "guard", "sprint", "stroll"]:
		Input.action_release(action)

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and is_node_ready():
		_clear_input()

func _input(event: InputEvent) -> void:
	if film:
		return
	if event.is_action_pressed("cinematic"):
		_play_movie()
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("training") and page < 0:
		open_menu("" if get_tree().paused else "ฝึกท่า")
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("pause_game"):
		_back()
		get_viewport().set_input_as_handled()
		return
	if get_tree().paused:
		if hud.shop.is_visible_in_tree() and event is InputEventKey and event.pressed and not event.echo:
			var pick: int = event.physical_keycode - KEY_1
			if pick >= 0 and pick < battle.gear.size():
				_buy(battle.gear.keys()[pick])
			elif event.is_action("interact"):
				open_menu("")
			get_viewport().set_input_as_handled()
		return
	# A touch already fires on contact. Ignore the matching synthetic mouse click.
	if event is InputEventMouseButton and event.device == InputEvent.DEVICE_ID_EMULATION:
		if hud.motion_at(event.position) != &"" or _on_speech(event.position) or Time.get_ticks_msec() - talk_time < 60:
			get_viewport().set_input_as_handled()
			return
	# While hidden, the cursor must not press whatever button it was left on.
	if event is InputEventMouse and event.device != InputEvent.DEVICE_ID_EMULATION and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_mouse(event)
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("free_mouse"):
		loose = not loose
		if not loose:
			_capture()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.echo:
		_capture()
	if event.is_action_pressed("emotions") and page < 0:
		hud.toggle_emotions()
		get_viewport().set_input_as_handled()
		return
	if page < 0:
		for key: String in MOVES:
			if event.is_action_pressed(key):
				_practice(MOVES[key])
				get_viewport().set_input_as_handled()
				return
	if event.is_action_pressed("interact"):
		interact()
		get_viewport().set_input_as_handled()
	elif event is InputEventScreenTouch:
		hud.enable_touch()
		if _touch(event):
			get_viewport().set_input_as_handled()
	elif event is InputEventScreenDrag and event.index == move_finger:
		_stick(event.position)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("reset_camera"):
		reset_camera()

func _on_speech(at: Vector2) -> bool:
	return hud.dialog.visible and hud.dialog.get_global_rect().has_point(at)

func _touch(event: InputEventScreenTouch) -> bool:
	if not event.pressed or event.canceled:
		if event.index == move_finger:
			move_finger = -1
			hud.stick = Vector2.ZERO
			hud.queue_redraw()
			return true
		if event.index == guard_finger:
			guard_finger = -1
			Input.action_release("guard")
			return true
		if event.index == camera_finger:
			camera_finger = -1
		return false
	if _on_speech(event.position):
		talk_time = Time.get_ticks_msec()
		interact()
		return true
	if hud.talk_visible() and event.position.distance_to(hud.action_center) <= hud.ACTION_RADIUS:
		interact()
		return true
	var clip := hud.motion_at(event.position)
	if clip == hud.toggle.id:
		hud.toggle_emotions()
		return true
	if clip != &"":
		if clip == &"Guard":
			guard_finger = event.index
			Input.action_press("guard")
		_practice(clip)
		return true
	if page == -1 and move_finger < 0 and event.position.distance_to(hud.pad_center) <= hud.PAD_RADIUS:
		move_finger = event.index
		_stick(event.position)
		return true
	return false

func _stick(at: Vector2) -> void:
	hud.stick = ((at - hud.pad_center) / 61.0).limit_length()
	if hud.stick.length() < 0.17:
		hud.stick = Vector2.ZERO
	hud.queue_redraw()

func _unhandled_input(event: InputEvent) -> void:
	if get_tree().paused or page >= 0:
		return
	if event is InputEventMouse:
		if event.device != InputEvent.DEVICE_ID_EMULATION:
			_mouse(event)
	elif event is InputEventScreenTouch and event.pressed and camera_finger == -1:
		camera_finger = event.index
	elif event is InputEventScreenDrag and event.index == camera_finger:
		_rotate_camera(event.relative * DRAG_TURN)

func _mouse(event: InputEventMouse) -> void:
	if event is InputEventMouseMotion:
		if page < 0 and not loose:
			_rotate_camera(event.relative * MOUSE_TURN)
		return
	if not event.pressed:
		return
	match event.button_index:
		MOUSE_BUTTON_WHEEL_UP:
			zoom = maxf(3.2, zoom - 0.4)
		MOUSE_BUTTON_WHEEL_DOWN:
			zoom = minf(7, zoom + 0.4)
		MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT:
			# The click that takes the view back is not a blow.
			var returning := loose
			loose = false
			_capture()
			if returning:
				return
			if page < 0:
				_practice(&"Attack" if event.button_index == MOUSE_BUTTON_LEFT else &"Skill")
			elif event.button_index == MOUSE_BUTTON_LEFT and not battle.parley:
				interact()

# Where the player is steering, relative to the camera.
func _heading() -> Vector3:
	var steer := (Input.get_vector("move_left", "move_right", "move_up", "move_down") + hud.stick).limit_length()
	return rig.basis * Vector3(steer.x, 0, steer.y)

func _physics_process(delta: float) -> void:
	if get_tree().paused:
		return
	var direction := Vector3.ZERO
	if page < 0 and visual.action == &"":
		direction = _heading()
	var running := Input.is_action_pressed("sprint") or hud.stick.length() >= 0.97
	var pace := RUN_SPEED if running else SPEED
	if Input.is_action_pressed("stroll"):
		pace = 1.1
		running = false
	player.velocity = direction * pace + visual.dodge_velocity() + battle.lunge() + battle.shove
	player.velocity.y = -1.0
	if direction.length_squared() > 0:
		visual.rotation.y = atan2(direction.x, direction.z)
	var before := player.position
	player.move_and_slide()
	var travel := player.position - before
	visual.animate(delta, Vector2(travel.x, travel.z).length(), running, page < 0 and Input.is_action_pressed("guard"))
	battle.step(delta)
	if battle.fallen > 1.7:
		battle.fallen = 0
		_revive()
	elif world.at_gate(player.position) and battle.boss and battle.engaged:
		# Rolling away from a blow must not end the duel by accident. Losing costs nothing, so nobody is trapped.
		player.position.z = signf(player.position.z) * (World.GATE_Z - 0.52)
		if not warned:
			warned = true
			hud.tell("ศึกยังไม่จบ  ออกจากสนามไม่ได้", 2.0)
	elif world.at_gate(player.position) and not visual.down:
		var side := world.at_gate(player.position)
		_travel(World.ROADS[world.area][side])
		last_line = ""
		visual.reset_pose()
		player.position = Vector3(0, 0, -7.1 * side)
		_journal()
	elif world.area == World.FIELD and story == CART and player.position.distance_to(World.CART) < 2.4:
		last_line = "พบเกวียนเสบียง  โจรโพกผ้าเหลืองยังอยู่ด้านหลัง"
		_advance(BANDITS)
	elif world.bar and not warned and player.position.distance_to(world.bar.position) < 2.6:
		warned = true
		hud.tell("ทางขึ้นเหนือถูกขวางไว้  ต้องไล่โจรให้หมดก่อน", 2.4)
	if muster > 0 and not visual.down:
		muster -= delta
		if muster <= 0:
			battle.enter_area("lubu" if world.area == World.PASS else "liao")
	if battle.parley:
		threat += delta
		_film_boss()
		if threat >= THREAT_TIME:
			_end_dialog()
	# Step back and look down a little while blades are out.
	closeness = move_toward(closeness, 1.0 if battle.engaged else 0.0, delta * 1.4)
	_follow()
	if battle.boss:
		var fighting := battle.engaged and not battle.parley and battle.boss.alive()
		battle.boss.fade(battle.boss.cover(camera.global_position, player.position + Vector3.UP * 0.9) if fighting else 0.0, delta)

func _follow() -> void:
	rig.position = player.position + Vector3.UP * 0.95
	var near := smoothstep(0.0, 1.0, closeness)
	arm.spring_length = lerpf(zoom, maxf(zoom, 5.8), near)
	arm.rotation.x = -0.3 * near
	var jolt := 0.0 if steady else battle.shake * 0.035
	camera.h_offset = jolt * sin(battle.shake * 41.0)
	camera.v_offset = jolt * cos(battle.shake * 53.0)
	hud.sync(world.area, player.position, rig.rotation.y, stage if page >= 0 else camera, World.KEEPER + Vector3.UP * 1.56, world.stall_near(player.position), offer(), goal())
	hud.show_battle(battle, camera)
	hud.track_hero(camera.unproject_position(player.position + Vector3.UP * 1.62), visual.action)
