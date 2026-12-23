extends Control

signal menu_requested(page: String)
signal motion_requested(clip: StringName)
signal interact_requested
signal camera_reset
signal setting_changed(key: String, value: Variant)
signal restart_requested
signal purchase_requested(kind: String)

const MapView = preload("res://scripts/map.gd")
const ActionButton = preload("res://scripts/action_button.gd")
const GuanYu = preload("res://scripts/guan_yu.gd")
const World = preload("res://scripts/world.gd")
const Battle = preload("res://scripts/battle.gd")
const THAI := preload("res://assets/fonts/NotoSansThai.ttf")
const INK := Color("2a3120e6")
const EDGE := Color("a3ad7c")
# The strip along the bottom: place, coins and experience.
const STRIP := 48.0
const GOLD := Color("f7ce79")
const PAPER := Color("fff4d4")
const MINT := Color("8ef4d2")
const NAME := "กวนอู"
const COMBAT := {
	&"Attack": "ฟันกวาด", &"ReturnSlash": "ฟันย้อน", &"Cleave": "ผ่าลง", &"Combo": "คอมโบ 3 ฟัน",
	&"Skill": "ง้าวผ่าธาร", &"Guard": "ตั้งรับ", &"Dodge": "หลบ", &"Movie": "ดูท่าไม้ตาย",
}
const EMOTIONS := {
	&"Salute": "คำนับ", &"Victory": "ดีใจ", &"Ready": "ฮึกเหิม", &"Hit": "เจ็บ", &"Defeat": "หมดแรง",
}
# Label, key and colour. Attack is the large centre, the others fan out from left to top.
const PADS := {
	&"Attack": ["ฟัน", "LMB", Color("f0604d")],
	&"Dodge": ["หลบ", "Space", Color("7fc8ff")],
	&"Guard": ["ตั้งรับ", "Q", Color("5b9df0")],
	&"Skill": ["ผ่าธาร", "RMB", Color("45dba4")],
	&"Movie": ["ไม้ตาย", "R", Color("ffc13d")],
}
const GOODS := {
	"blade": ["ลับคมง้าว", "โจมตี"], "armor": ["เสริมเกราะ", "ชีวิต"], "flask": ["ขยายถุงยา", "จำนวนยา"],
}
# Name, lowest, highest and step, all in percent.
const LEVELS := {"mouse": ["ความไวเมาส์", 20, 300, 20], "volume": ["ระดับเสียง", 0, 100, 10]}
const EMOTION_TINT := Color("e2795b")
const PAD_RADIUS := 76.0
const ACTION_RADIUS := 30.0

var small_map := MapView.new()
var big_map := MapView.new()
var stats := Label.new()
var quest := Button.new()
var log_box := Button.new()
var marker := Label.new()
var sign_post := Label.new()
var shop := VBoxContainer.new()
var goods: Dictionary[String, Button] = {}
var strength := 0
var shop_wait := 0.0
var prompt := Button.new()
var toolbar := HBoxContainer.new()
var moves := VBoxContainer.new()
var pads: Dictionary[StringName, ActionButton] = {}
var emotions: Dictionary[StringName, ActionButton] = {}
var tray := PanelContainer.new()
var toggle := ActionButton.new()
var flask := ActionButton.new()
var balloon := ActionButton.new()
var balloon_time := 0.0
var dialog := Button.new()
var shade := ColorRect.new()
var menu := VBoxContainer.new()
var heading := Label.new()
var details := Label.new()
var switches := GridContainer.new()
var toggles: Dictionary[String, CheckButton] = {}
var dials := GridContainer.new()
var levels: Dictionary[String, int] = {}
var readouts: Dictionary[String, Label] = {}
var save_note := ""
var boss_bar := Vector3(-1, 0, 0)
var hp := Vector2(145, 145)
var energy := Vector2(30, Battle.MAX_ENERGY)
var progress := Vector2(0, 30)
var coins := 0
var level := 1
var foe_layer := Control.new()
var foes: Array = []
var glow := TextureRect.new()
var banner := Label.new()
var banner_time := 0.0
var extras := HBoxContainer.new()
var pages := HBoxContainer.new()
var reset := Button.new()
var renew := Button.new()
var credits_button := Button.new()
var credits := RichTextLabel.new()
var area_name := ""
var objective := ""
var last_line := ""
var compact := false
var touch := false
var stick := Vector2.ZERO
var verb := ""
var quest_folded := false
var log_folded := false
var pad_center := Vector2.ZERO
var action_center := Vector2.ZERO
var strip := Rect2()
var spot := Vector2i.ZERO
# The keeper wears a big mark while the story waits for a talk.
var wanted := false

func _ready() -> void:
	theme = Theme.new()
	theme.default_font = THAI
	theme.default_font_size = 17
	for state: String in ["normal", "hover", "pressed", "focus"]:
		var panel := StyleBoxFlat.new()
		panel.bg_color = INK if state == "normal" else Color("4c5a34f2")
		panel.set_corner_radius_all(8)
		panel.set_border_width_all(1)
		panel.border_color = Color(EDGE, 0.8)
		panel.content_margin_left = 10
		panel.content_margin_right = 10
		theme.set_stylebox(state, "Button", panel)
		theme.set_color("font_" + state + "_color", "Button", PAPER)
	theme.set_color("font_color", "Button", PAPER)
	theme.set_color("font_color", "Label", PAPER)
	touch = DisplayServer.is_touchscreen_available()
	add_child(glow)
	var edge := GradientTexture2D.new()
	edge.gradient = Gradient.new()
	edge.gradient.offsets = PackedFloat32Array([0.55, 1.0])
	edge.gradient.colors = PackedColorArray([Color(0.8, 0.05, 0.02, 0), Color(0.8, 0.05, 0.02, 0.75)])
	edge.fill = GradientTexture2D.FILL_RADIAL
	edge.fill_from = Vector2(0.5, 0.5)
	edge.fill_to = Vector2(1.05, 1.05)
	glow.texture = edge
	glow.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	glow.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	glow.mouse_filter = MOUSE_FILTER_IGNORE
	glow.modulate.a = 0
	add_child(foe_layer)
	foe_layer.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	foe_layer.mouse_filter = MOUSE_FILTER_IGNORE
	foe_layer.draw.connect(_draw_foes)
	add_child(banner)
	banner.mouse_filter = MOUSE_FILTER_IGNORE
	banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var ribbon := StyleBoxFlat.new()
	ribbon.bg_color = Color("3a1210e0")
	ribbon.set_corner_radius_all(14)
	ribbon.set_border_width_all(2)
	ribbon.border_color = GOLD
	ribbon.content_margin_left = 24
	ribbon.content_margin_right = 24
	ribbon.content_margin_top = 4
	ribbon.content_margin_bottom = 6
	banner.add_theme_stylebox_override("normal", ribbon)
	banner.add_theme_color_override("font_color", GOLD)
	banner.hide()
	add_child(stats)
	stats.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(small_map)
	small_map.mouse_filter = MOUSE_FILTER_IGNORE
	_button(quest, self, "", _toggle_quest)
	quest.add_theme_color_override("font_color", GOLD)
	quest.alignment = HORIZONTAL_ALIGNMENT_LEFT
	_button(log_box, self, "", _toggle_log)
	log_box.alignment = HORIZONTAL_ALIGNMENT_LEFT
	for box: Button in [quest, log_box]:
		var glass: StyleBoxFlat = theme.get_stylebox("normal", "Button").duplicate()
		glass.bg_color = Color("23281ca8")
		glass.set_border_width_all(0)
		glass.border_width_top = 3
		glass.set_corner_radius_all(3)
		glass.content_margin_top = 5
		glass.content_margin_bottom = 5
		box.add_theme_stylebox_override("normal", glass)
	marker.text = "ผู้ดูแลคลัง"
	marker.draw.connect(_draw_mark)
	var plate := StyleBoxFlat.new()
	plate.bg_color = Color("1f2418c0")
	plate.set_corner_radius_all(9)
	plate.content_margin_left = 10
	plate.content_margin_right = 10
	sign_post.text = "ร้านค้า"
	for tag: Label in [marker, sign_post]:
		add_child(tag)
		tag.mouse_filter = MOUSE_FILTER_IGNORE
		tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		tag.add_theme_stylebox_override("normal", plate)
		tag.add_theme_color_override("font_color", GOLD)
	_button(prompt, self, "", interact_requested.emit)
	prompt.hide()
	add_child(toolbar)
	toolbar.add_theme_constant_override("separation", 6)
	for page: String in ["สถานะ", "แผนที่", "ฝึกง้าว", "ตั้งค่า"]:
		var icon := ActionButton.new()
		icon.setup(page, page, "", GOLD, false)
		icon.plain = true
		toolbar.add_child(icon)
		icon.pressed.connect(menu_requested.emit.bind(page))
	for clip: StringName in PADS:
		var pad := ActionButton.new()
		pad.setup(clip, PADS[clip][0], PADS[clip][1], PADS[clip][2], false)
		add_child(pad)
		pads[clip] = pad
		if clip == &"Guard":
			pad.button_down.connect(Input.action_press.bind("guard"))
			pad.button_up.connect(Input.action_release.bind("guard"))
		pad.pressed.connect(motion_requested.emit.bind(clip))
	toggle.setup(&"Emotions", "อารมณ์", "B", EMOTION_TINT, true)
	add_child(toggle)
	toggle.pressed.connect(toggle_emotions)
	flask.setup(&"Potion", "ยา", "G", Color("ff8d6b"), false)
	add_child(flask)
	flask.pressed.connect(motion_requested.emit.bind(&"Potion"))
	add_child(tray)
	tray.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	tray.hide()
	var faces := HBoxContainer.new()
	faces.add_theme_constant_override("separation", 4)
	tray.add_child(faces)
	for clip: StringName in EMOTIONS:
		var face := ActionButton.new()
		face.setup(clip, EMOTIONS[clip], str(emotions.size() + 1), EMOTION_TINT, true)
		faces.add_child(face)
		emotions[clip] = face
		face.pressed.connect(motion_requested.emit.bind(clip))
	balloon.setup(&"", "", "", EMOTION_TINT, true)
	balloon.mouse_filter = MOUSE_FILTER_IGNORE
	balloon.size = Vector2(52, 52)
	balloon.hide()
	add_child(balloon)
	_button(dialog, self, "", interact_requested.emit)
	dialog.hide()
	add_child(shade)
	shade.color = Color("08191f91")
	shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	shade.hide()
	var panel := PanelContainer.new()
	shade.add_child(panel)
	panel.add_theme_stylebox_override("panel", theme.get_stylebox("normal", "Button"))
	panel.add_child(menu)
	menu.add_theme_constant_override("separation", 6)
	panel.set_anchors_and_offsets_preset(PRESET_CENTER)
	panel.grow_horizontal = GROW_DIRECTION_BOTH
	panel.grow_vertical = GROW_DIRECTION_BOTH
	menu.add_child(heading)
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	heading.add_theme_color_override("font_color", GOLD)
	heading.add_theme_font_size_override("font_size", 22)
	menu.add_child(big_map)
	menu.add_child(details)
	details.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	menu.add_child(shop)
	for kind: String in GOODS:
		goods[kind] = Button.new()
		_button(goods[kind], shop, "", purchase_requested.emit.bind(kind))
		goods[kind].alignment = HORIZONTAL_ALIGNMENT_LEFT
	menu.add_child(moves)
	_move_group("ท่าต่อสู้", COMBAT, 4, GOLD)
	_move_group("ท่าแสดงอารมณ์", EMOTIONS, 5, Color("ffb49c"))
	menu.add_child(switches)
	for item: Array in [["เงาจากแสงแดด", "shadows"], ["เสียง", "sound"], ["กล้องสั่นตอนฟันโดน", "shake"]]:
		var switch := CheckButton.new()
		switches.add_child(switch)
		switch.text = item[0]
		switch.custom_minimum_size.y = 46
		switch.size_flags_horizontal = SIZE_EXPAND_FILL
		switch.focus_mode = FOCUS_NONE
		switch.button_pressed = true
		switch.toggled.connect(func(on: bool) -> void: setting_changed.emit(item[1], on))
		toggles[item[1]] = switch
	menu.add_child(dials)
	dials.add_theme_constant_override("h_separation", 24)
	for key: String in LEVELS:
		_dial(key)
	# The cursor is hidden in play, so Esc must lead to every page.
	menu.add_child(pages)
	for page: String in ["สถานะ", "แผนที่", "ฝึกง้าว", "ตั้งค่า"]:
		_button(Button.new(), pages, page, menu_requested.emit.bind(page))
	menu.add_child(extras)
	extras.alignment = BoxContainer.ALIGNMENT_CENTER
	_button(reset, extras, "คืนมุมกล้อง  ·  X", camera_reset.emit)
	_button(credits_button, extras, "เครดิต", show_menu.bind("เครดิต"))
	_button(renew, extras, "", _renew)
	menu.add_child(credits)
	credits.add_theme_font_override("normal_font", THAI)
	_button(Button.new(), menu, "กลับเข้าเกม", menu_requested.emit.bind(""))
	resized.connect(_layout)
	_layout()

func _dial(key: String) -> void:
	var row := HBoxContainer.new()
	row.size_flags_horizontal = SIZE_EXPAND_FILL
	dials.add_child(row)
	var title := Label.new()
	title.text = LEVELS[key][0]
	title.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(title)
	var readout := Label.new()
	readout.custom_minimum_size.x = 56
	readout.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	readouts[key] = readout
	for way: int in [-1, 1]:
		var button := Button.new()
		button.name = "Less" if way < 0 else "More"
		_button(button, row, "−" if way < 0 else "+", func() -> void: set_level(key, levels[key] + way * LEVELS[key][3]))
		if way < 0:
			row.add_child(readout)
	set_level(key, 100)

func set_level(key: String, value: int) -> void:
	levels[key] = clampi(value, LEVELS[key][1], LEVELS[key][2])
	readouts[key].text = "%d%%" % levels[key]
	setting_changed.emit(key, levels[key])

# Starting over erases the save, so it takes a second press.
func _renew() -> void:
	if renew.has_meta("sure"):
		restart_requested.emit()
		return
	renew.set_meta("sure", true)
	renew.text = "กดอีกครั้งเพื่อลบเซฟ"
	renew.add_theme_color_override("font_color", Color("ff9a7a"))
	details.text = "เลเวล เงิน และเนื้อเรื่องจะหายทั้งหมด"

func _button(item: Button, parent: Control, title: String, callback: Callable) -> void:
	parent.add_child(item)
	item.text = title
	item.focus_mode = FOCUS_NONE
	item.custom_minimum_size = Vector2(52, 46)
	item.pressed.connect(callback)

func _move_group(title: String, clips: Dictionary, columns: int, tint: Color) -> void:
	var label := Label.new()
	label.text = title
	label.add_theme_color_override("font_color", tint)
	moves.add_child(label)
	var grid := GridContainer.new()
	grid.columns = columns
	moves.add_child(grid)
	for clip: StringName in clips:
		var button := Button.new()
		button.name = clip
		_button(button, grid, clips[clip], motion_requested.emit.bind(clip))
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		if clips == EMOTIONS:
			var card: StyleBoxFlat = theme.get_stylebox("normal", "Button").duplicate()
			card.bg_color = ActionButton.CREAM
			card.border_color = EMOTION_TINT
			button.add_theme_stylebox_override("normal", card)
			button.add_theme_color_override("font_color", ActionButton.BROWN)

func toggle_emotions() -> void:
	tray.visible = not tray.visible
	_show_controls()

func _show_controls() -> void:
	var free := not dialog.visible
	if not free:
		tray.hide()
		balloon.hide()
	for pad: ActionButton in pads.values():
		pad.visible = free
	toggle.visible = free
	flask.visible = free
	toggle.lit = tray.visible
	toolbar.visible = free and not tray.visible
	log_box.visible = free and (touch or not tray.visible)

func _place(button: ActionButton, center: Vector2, side: float) -> void:
	button.size = Vector2.ONE * side
	button.position = center - button.size / 2
	if touch and button.key:
		button.key = ""
	button.queue_redraw()

func show_emotion(clip: StringName) -> void:
	balloon.id = clip
	balloon_time = 1.8
	balloon.queue_redraw()
	tray.hide()
	_show_controls()

func _process(delta: float) -> void:
	if shop_wait > 0:
		shop_wait -= delta
		if shop_wait <= 0:
			_let_buy(true)
	if not get_tree().paused:
		balloon_time = maxf(0, balloon_time - delta)
		banner_time = maxf(0, banner_time - delta)
		banner.modulate.a = minf(1.0, banner_time * 3.0)
		banner.visible = banner_time > 0

func tell(text: String, seconds: float) -> void:
	banner.text = text
	banner_time = seconds
	banner.add_theme_font_size_override("font_size", 18 if compact else 24)
	banner.reset_size()
	_seat_banner()
	banner.modulate.a = 1
	banner.show()

func _seat_banner() -> void:
	banner.position = Vector2((size.x - banner.size.x) / 2, 104 if compact else 88 if boss_bar.x >= 0 else 48)

func show_stats(battle: Battle) -> void:
	hp = Vector2(battle.hp, battle.max_hp())
	energy = Vector2(battle.energy, Battle.MAX_ENERGY)
	progress = Vector2(battle.exp_points, 30 * battle.level)
	coins = battle.coins
	level = battle.level
	strength = battle.atk()
	flask.caption = "ยา ×%d" % battle.potions
	flask.dim = battle.potions == 0
	flask.queue_redraw()
	stats.text = "Lv. %d   %s" % [level, NAME]
	queue_redraw()

# Every row says what is gained and what it costs. A dim row cannot be bought now.
func show_shop(battle: Battle, news: String) -> void:
	var now := {"blade": battle.atk(), "armor": battle.max_hp(), "flask": battle.max_potions()}
	for kind: String in goods:
		var cost := battle.price(kind)
		var row := "%s   %d/%d     %s %d" % [GOODS[kind][0], battle.gear[kind], Battle.PRICES.size(), GOODS[kind][1], now[kind]]
		row += " เพิ่มเป็น %d     %d เหรียญ" % [now[kind] + Battle.GEAR[kind], cost] if cost else "     ครบแล้ว"
		goods[kind].text = row if touch else "%d   %s" % [goods.keys().find(kind) + 1, row]
		goods[kind].modulate.a = 1.0 if cost and cost <= battle.coins else 0.55
	details.text = "มี %d เหรียญ\n%s" % [battle.coins, news]
	menu.get_parent().reset_size()

func _let_buy(on: bool) -> void:
	for row: Button in goods.values():
		row.mouse_filter = MOUSE_FILTER_STOP if on else MOUSE_FILTER_IGNORE

func show_battle(battle: Battle, camera: Camera3D) -> void:
	glow.modulate.a = maxf(battle.hurt_glow, 0.45 if hp.x > 0 and hp.x < hp.y * 0.25 else 0.0)
	pads[&"Skill"].dim = battle.fighting() and energy.x < Battle.SKILL_COST
	pads[&"Movie"].dim = battle.fighting() and energy.x < Battle.MAX_ENERGY
	var spots: Array[Vector2] = []
	var shown := foes.size()
	var health := Vector3(-1, 0, 0)
	if battle.boss and battle.engaged and is_instance_valid(battle.boss):
		health = Vector3(float(battle.boss.hp) / battle.boss.stats.hp, battle.boss.poise / battle.boss.POISE, float(battle.boss.enraged))
	if health != boss_bar:
		boss_bar = health
		_seat_banner()
		foe_layer.queue_redraw()
	foes.clear()
	for foe in battle.foes:
		if not foe.alive():
			continue
		spots.append(Vector2(foe.position.x, foe.position.z))
		if not battle.engaged:
			continue
		var head := foe.position + Vector3.UP * 1.36 * foe.bulk
		var at := camera.unproject_position(head)
		var hidden := camera.is_position_behind(head)
		# Behind the camera the projection is mirrored.
		if hidden:
			at = Vector2(size.x - at.x, size.y + 50)
		foes.append([at, float(foe.hp) / foe.stats.hp, foe.winding_up(), hidden, foe == battle.boss])
	if small_map.foes != spots:
		small_map.foes = spots
		big_map.foes = spots
		small_map.queue_redraw()
		big_map.queue_redraw()
	if shown or foes:
		foe_layer.queue_redraw()

func _draw_foes() -> void:
	var font := get_theme_default_font()
	if boss_bar.x >= 0:
		_draw_boss(font)
	var frame := Rect2(Vector2(26, 110), (size - Vector2(52, 136)).maxf(1))
	for foe: Array in foes:
		var at: Vector2 = foe[0]
		if foe[3] or not frame.has_point(at):
			# An attacker out of view is marked at the edge of the screen.
			if foe[2]:
				var edge := at.clamp(frame.position, frame.end)
				var way := (at - edge).normalized()
				var side := way.orthogonal()
				foe_layer.draw_colored_polygon(PackedVector2Array([edge + way * 16, edge - way * 6 + side * 13, edge - way * 6 - side * 13]), Color("ff5136"))
			continue
		if not foe[4]:
			var bar := Rect2(at - Vector2(25, 4), Vector2(50, 7))
			foe_layer.draw_rect(bar.grow(1.5), Color("1d1512d0"))
			foe_layer.draw_rect(Rect2(bar.position, Vector2(bar.size.x * float(foe[1]), bar.size.y)), Color("ff5a44"))
		if foe[2]:
			foe_layer.draw_string_outline(font, at + Vector2(-20, -10), "!", HORIZONTAL_ALIGNMENT_CENTER, 40, 34, 10, Color("3a0f08"))
			foe_layer.draw_string(font, at + Vector2(-20, -10), "!", HORIZONTAL_ALIGNMENT_CENTER, 40, 34, Color("ffb02e"))

# Health on top, and below it how close the boss is to losing his footing.
func _draw_boss(font: Font) -> void:
	var left := 232.0 if compact else 290.0
	var right := small_map.position.x - 14
	var wide := minf(right - left, 520)
	var bar := Rect2((left + right - wide) / 2, 36, wide, 15)
	var title := "เตียวก๊ก  ·  " + ("คลั่ง" if boss_bar.z > 0 else "ขุนพลฟ้า")
	foe_layer.draw_string_outline(font, bar.position + Vector2(0, -8), title, HORIZONTAL_ALIGNMENT_CENTER, wide, 17, 6, Color("3a0f08"))
	foe_layer.draw_string(font, bar.position + Vector2(0, -8), title, HORIZONTAL_ALIGNMENT_CENTER, wide, 17, Color("ff9a5a") if boss_bar.z > 0 else GOLD)
	foe_layer.draw_rect(bar.grow(3), Color("1f2418"))
	foe_layer.draw_rect(bar.grow(1.5), Color("1d1512"))
	foe_layer.draw_rect(Rect2(bar.position, Vector2(wide * boss_bar.x, bar.size.y)), Color("ff5a1f") if boss_bar.z > 0 else Color("f0483a"))
	foe_layer.draw_rect(Rect2(bar.position + Vector2(wide / 2 - 1, 0), Vector2(2, bar.size.y)), Color("1d1512"))
	var stance := Rect2(bar.position + Vector2(wide * 0.2, 21), Vector2(wide * 0.6, 5))
	foe_layer.draw_rect(stance.grow(1), Color("1d1512d0"))
	foe_layer.draw_rect(Rect2(stance.position, Vector2(stance.size.x * boss_bar.y, stance.size.y)), PAPER)

func track_hero(head: Vector2, action: StringName) -> void:
	if action in GuanYu.COMBO or action == &"Skill" or action == &"Guard" or action == &"Dodge":
		balloon_time = 0
	balloon.visible = balloon_time > 0 and not dialog.visible
	balloon.position = (head - Vector2(balloon.size.x / 2, balloon.size.y)).clamp(Vector2.ZERO, size - balloon.size)
	for clip in pads:
		pads[clip].lit = action == clip or (clip == &"Attack" and action in GuanYu.COMBO)

func _layout() -> void:
	var narrow := size.x < 980 or size.y < 550
	if compact != narrow:
		compact = narrow
		quest_folded = compact
		log_folded = compact
	theme.default_font_size = 15 if compact else 17
	switches.columns = 3 if compact else 1
	dials.columns = 2 if compact else 1
	stats.position = Vector2(34, 0)
	var side := 104.0 if compact else 146.0
	small_map.size = Vector2.ONE * side
	small_map.position = Vector2(size.x - side - 12, 10)
	big_map.custom_minimum_size = Vector2.ONE * clampf(size.y - 212, 112, 270)
	credits.custom_minimum_size = Vector2(minf(550, size.x - 68), minf(350, size.y - 130))
	pad_center = Vector2(98, size.y - 99)
	var zoom := 1.0 if compact else 1.2
	var thumb := size - Vector2(58, 58) * zoom
	var row: Array[ActionButton] = [pads[&"Attack"], pads[&"Skill"], pads[&"Guard"], pads[&"Dodge"], pads[&"Movie"], flask, toggle]
	for button in row:
		button.slot = not touch
	if touch:
		_place(pads[&"Attack"], thumb, 88 * zoom)
		for i in range(1, PADS.size()):
			_place(pads[PADS.keys()[i]], thumb + Vector2.LEFT.rotated((i - 1) * PI / 6) * 116 * zoom, 56 * zoom)
		_place(toggle, size - Vector2(200, 177) * zoom, 56 * zoom)
		_place(flask, size - Vector2(262, 177) * zoom, 56 * zoom)
		var from := pad_center.x + PAD_RADIUS + 10
		strip = Rect2(from, size.y - 27, size.x - 206 * zoom - from, 27)
	else:
		var wide := minf(size.x - 20, 960)
		strip = Rect2((size.x - wide) / 2, size.y - STRIP, wide, STRIP)
		var cell := 50.0 if compact else 58.0
		for i in row.size():
			_place(row[i], Vector2(strip.position.x + 26 + cell / 2 + i * (cell + 5), strip.position.y - cell / 2 - 5), cell)
	action_center = size - Vector2(244, 115) * zoom
	var left := pad_center.x + PAD_RADIUS if touch else 12.0
	var right := size.x - 206 * zoom
	var side_length := clampf((right - left) / EMOTIONS.size() - 5, 44, 62 * zoom)
	for face: ActionButton in emotions.values():
		face.custom_minimum_size = Vector2.ONE * side_length
		if touch:
			face.key = ""
	tray.reset_size()
	var middle := size.x / 2
	if touch:
		middle = clampf(middle, left + tray.size.x / 2, maxf(left, right - tray.size.x / 2))
	tray.position = Vector2(middle - tray.size.x / 2, strip.position.y - tray.size.y - 6)
	if not touch:
		# Above the slots, over the button that opened it.
		tray.position = Vector2(toggle.position.x + toggle.size.x - tray.size.x, toggle.position.y - tray.size.y - 8)
	var icon_size := 44.0 if touch or compact else 56.0
	for icon: ActionButton in toolbar.get_children():
		icon.custom_minimum_size = Vector2.ONE * icon_size
	toolbar.reset_size()
	toolbar.position = Vector2(strip.get_center().x - toolbar.size.x / 2 if touch else strip.end.x - toolbar.size.x - 24, strip.position.y - icon_size - 4)
	dialog.custom_minimum_size = Vector2(minf(538, size.x - 34), 58 if compact else 88)
	dialog.reset_size()
	dialog.position = Vector2((size.x - dialog.size.x) / 2, size.y - dialog.size.y - 9)
	prompt.position = Vector2(size.x * 0.5 - 39, size.y - 168)
	_refresh_text()
	queue_redraw()

func _toggle_quest() -> void:
	quest_folded = not quest_folded
	_refresh_text()

func show_objective() -> void:
	quest_folded = false
	_refresh_text()

func _toggle_log() -> void:
	log_folded = not log_folded
	_refresh_text()

func _refresh_text() -> void:
	quest.text = "ภารกิจ  +" if quest_folded else " !   " + objective + "   -" if compact else "ภารกิจ   -\n!  " + objective
	quest.reset_size()
	quest.position = Vector2(size.x - quest.size.x - 12, small_map.position.y + small_map.size.y + 6)
	log_box.text = "ข้อความ  +" if log_folded else "ข้อความ   -\n" + last_line
	log_box.add_theme_font_size_override("font_size", 14 if compact else 16)
	log_box.reset_size()
	log_box.position = Vector2(12, 101 if touch else strip.position.y - 72 - log_box.size.y)

func update_journal(area: String, task: String, line: String) -> void:
	area_name = area
	objective = task
	last_line = line
	_refresh_text()
	queue_redraw()

func sync(area: int, point: Vector3, yaw: float, camera: Camera3D, npc: Vector3, stall: Vector3, deal: String, goal: Vector3) -> void:
	small_map.sync(area, point, yaw, goal)
	big_map.sync(area, point, yaw, goal)
	var here := Vector2i(roundi(point.x * 10) + 140, roundi(point.z * 10) + 100)
	if here != spot:
		spot = here
		queue_redraw()
	var waiting := Vector2(goal.x - npc.x, goal.z - npc.z).length() < 0.1
	if wanted != waiting:
		wanted = waiting
		marker.queue_redraw()
	_pin(marker, npc, area == World.VILLAGE and point.distance_to(npc) < 11, camera)
	_pin(sign_post, stall + Vector3.UP * 1.95, stall != Vector3.INF and point.distance_to(stall) < 7, camera)
	if marker.visible and sign_post.visible and marker.get_rect().intersects(sign_post.get_rect()):
		sign_post.hide()
	if verb != deal:
		verb = deal
		prompt.text = "E   " + verb
		prompt.reset_size()
		queue_redraw()
	prompt.visible = not verb.is_empty() and not touch and not dialog.visible and not shade.visible

func _pin(tag: Label, at: Vector3, wanted: bool, camera: Camera3D) -> void:
	tag.visible = wanted and camera.is_position_in_frustum(at)
	if tag.visible:
		tag.position = camera.unproject_position(at) - Vector2(tag.size.x / 2, tag.size.y)
		tag.visible = tag.position.y > 0 and not tag.get_rect().intersects(quest.get_rect()) and not tag.get_rect().intersects(Rect2(0, 0, 237, 96))

func _draw_mark() -> void:
	if not wanted:
		return
	var at := Vector2(marker.size.x / 2, -24)
	marker.draw_circle(at, 19, Color("2f6fd0"), true, -1, true)
	marker.draw_circle(at, 16, Color("f7fbff"), true, -1, true)
	marker.draw_line(at + Vector2(0, -9), at + Vector2(0, 2), Color("2f6fd0"), 6, true)
	marker.draw_circle(at + Vector2(0, 8), 3.2, Color("2f6fd0"), true, -1, true)

func show_line(who: String, line: String, page: int, pages: int, last := "รับทราบ") -> void:
	dialog.visible = page >= 0
	_show_controls()
	quest.visible = page < 0
	if dialog.visible:
		prompt.hide()
		var advance := "ถัดไป" if page < pages - 1 else last
		dialog.text = ("%s   ·   %d / %d" % [who, page + 1, pages] if pages > 1 else who) + "\n" + line
		if not compact:
			dialog.text += "\n" + ("" if touch else "E   ") + advance
		_layout()
	queue_redraw()

func show_menu(page: String) -> void:
	shade.visible = not page.is_empty()
	heading.text = page
	big_map.visible = page == "แผนที่"
	moves.visible = page == "ฝึกง้าว"
	shop.visible = page == "ร้านค้า"
	# On small screens a row opens right under the finger that opened the shop.
	if shop.visible:
		_let_buy(false)
		shop_wait = 0.45
	switches.visible = page == "ตั้งค่า"
	dials.visible = switches.visible
	extras.visible = page == "ตั้งค่า"
	pages.visible = page == "หยุดเกม"
	renew.text = "เริ่มเรื่องใหม่"
	renew.remove_meta("sure")
	renew.add_theme_color_override("font_color", PAPER)
	credits.visible = page == "เครดิต"
	details.visible = not credits.visible and not (moves.visible and compact)
	match page:
		"ฝึกง้าว":
			details.text = "แตะชื่อท่าเพื่อลองเล่น" if touch else "คลิกซ้าย ฟัน   คลิกขวา ง้าวผ่าธาร   R ไม้ตาย   C คอมโบ\nQ ตั้งรับ   Space หลบ   G ยา   B อารมณ์"
		"เครดิต":
			credits.text = "Three Kingdoms Endless War\n\nGodot Engine\n" + Engine.get_license_text()
			credits.text += "\nNoto Sans Thai\n" + FileAccess.get_file_as_string("res://assets/fonts/OFL.txt")
			credits.scroll_to_line(0)
		"ร้านค้า":
			pass
		"แผนที่":
			details.text = area_name + "\nลูกศร  ตัวเรา   ·   ซุ้มขาว  ประตู   ·   ดาว  เป้าหมาย" + ("\nแถบส้ม  ร้านค้า" if small_map.area == World.VILLAGE else "")
		"สถานะ":
			var need := "%d / %d" % [progress.x, progress.y] if level < Battle.MAX_LEVEL else "สูงสุด"
			details.text = "%s   ·   Lv. %d\nชีวิต  %d / %d     พลัง  %d / %d\nโจมตี  %d     EXP  %s     เงิน  %d\n%s" % [NAME, level, hp.x, hp.y, energy.x, energy.y, strength, need, coins, objective]
		"ตั้งค่า":
			dials.get_child(0).get_child(0).text = "ความไวกล้อง" if touch else LEVELS["mouse"][0]
			details.text = ("ลากบนฉากเพื่อหมุนกล้อง\n" if touch else "ขยับเมาส์หมุนกล้อง  ·  เลื่อนล้อเพื่อซูม\n") + save_note
		_:
			details.text = "พักเกมชั่วคราว"
	menu.get_parent().reset_size()
	queue_redraw()

func enable_touch() -> void:
	if not touch:
		touch = true
		_layout()

func _draw_strip() -> void:
	var a := strip.position
	var b := strip.end
	draw_colored_polygon(PackedVector2Array([Vector2(a.x, b.y), a + Vector2(12, 0), Vector2(b.x - 12, a.y), b]), INK)
	draw_line(a + Vector2(12, 0), Vector2(b.x - 12, a.y), EDGE, 1.5, true)
	var small := strip.size.y < 40
	var height := 12 if small else 15
	var line := a.y + (13 if small else 19)
	var share := minf(progress.x / progress.y, 1) if level < Battle.MAX_LEVEL else 1.0
	_text(Vector2(a.x + 24, line), "X %d  Y %d" % [spot.x, spot.y] if small else "%s   พิกัด  X %d  Y %d" % [area_name, spot.x, spot.y], -1, height)
	# An ingot beside the purse.
	var purse := "%d" % coins
	var long := get_theme_default_font().get_string_size(purse, HORIZONTAL_ALIGNMENT_LEFT, -1, height).x
	var gold := Vector2(b.x - 24 - long, line)
	_text(gold, purse, -1, height, GOLD)
	draw_colored_polygon(PackedVector2Array([gold + Vector2(-27, -9), gold + Vector2(-21, -5), gold + Vector2(-13, -5), gold + Vector2(-7, -9), gold + Vector2(-10, 0), gold + Vector2(-24, 0)]), Color("e8a52a"))
	draw_circle(gold + Vector2(-17, -6), 4.5, GOLD, true, -1, true)
	# Experience in ten steps.
	var bar := Rect2(a.x + 52, b.y - (9 if small else 18), strip.size.x - (76 if small else 130), 4 if small else 8)
	_text(Vector2(a.x + 24, b.y - (4 if small else 9)), "EXP", -1, 11 if small else 13, Color("f2a23a"))
	draw_rect(bar.grow(1), Color("12150d"))
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * share, bar.size.y)), Color("f2a23a"))
	for i in range(1, 10):
		draw_rect(Rect2(bar.position + Vector2(bar.size.x * i / 10 - 1, 0), Vector2(2, bar.size.y)), Color("12150d"))
	if not small:
		_text(Vector2(bar.end.x + 8, b.y - 9), "%d%%" % floori(share * 100), -1, 13)

func motion_at(point: Vector2) -> StringName:
	if shade.visible:
		return &""
	for button: ActionButton in pads.values() + emotions.values() + [toggle, flask]:
		if button.is_visible_in_tree() and button._has_point(point - button.global_position):
			return button.id
	return &""

func talk_visible() -> bool:
	return touch and (not verb.is_empty() or dialog.visible) and not shade.visible

# A bar with a slanted right end, filled from the left.
func _slant(at: Vector2, wide: float, high: float, full: float, color: Color) -> void:
	var lean := high * 0.7
	var edge := func(w: float, grow: float) -> PackedVector2Array:
		return PackedVector2Array([at + Vector2(0, -grow), at + Vector2(w + grow, -grow), at + Vector2(maxf(0, w - lean) + grow, high + grow), at + Vector2(0, high + grow)])
	draw_colored_polygon(edge.call(wide, 2.5), Color("1f2418"))
	draw_colored_polygon(edge.call(wide, 0.0), Color("4a4a3c"))
	if full > 0:
		draw_colored_polygon(edge.call(lean + (wide - lean) * full, 0.0), color)
		draw_rect(Rect2(at + Vector2(0, 1), Vector2(maxf(0, (wide - lean) * full), high * 0.32)), Color(1, 1, 1, 0.2))

func _text(at: Vector2, words: String, wide: float, height: int, color := PAPER, side := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	var font := get_theme_default_font()
	draw_string_outline(font, at, words, side, wide, height, 4, Color("1f2418"))
	draw_string(font, at, words, side, wide, height, color)

func _draw() -> void:
	var font := get_theme_default_font()
	var w := 204.0 if compact else 262.0
	draw_colored_polygon(PackedVector2Array([Vector2.ZERO, Vector2(w + 14, 0), Vector2(w - 8, 27), Vector2(0, 27)]), INK)
	draw_circle(Vector2(12.5, 10.5), 5, Color("ff8174"), true, -1, true)
	draw_circle(Vector2(20.5, 10.5), 5, Color("ff8174"), true, -1, true)
	draw_colored_polygon(PackedVector2Array([Vector2(7.6, 12), Vector2(25.4, 12), Vector2(16.5, 21.5)]), Color("ff8174"))
	_slant(Vector2(0, 30), w, 21, hp.x / hp.y, Color("f0483a"))
	_slant(Vector2(0, 56), w - 26, 16, energy.x / energy.y, Color("3fa9f0"))
	_text(Vector2(0, 46), "%d / %d" % [hp.x, hp.y], w - 14, 15, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER)
	_text(Vector2(0, 69), "%d / %d" % [energy.x, energy.y], w - 38, 13, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER)
	if dialog.visible:
		return
	# The name of the place, in a dark capsule at the top.
	if boss_bar.x < 0:
		var tablet := StyleBoxFlat.new()
		tablet.bg_color = Color("14170fd8")
		tablet.set_corner_radius_all(13)
		tablet.set_border_width_all(1)
		tablet.border_color = Color(EDGE, 0.5)
		var long := 150.0 if compact else 230.0
		draw_style_box(tablet, Rect2((size.x - long) / 2, 9, long, 27))
		draw_string(font, Vector2((size.x - long) / 2, 28), area_name, HORIZONTAL_ALIGNMENT_CENTER, long, 16, PAPER)
	_draw_strip()
	if not touch or shade.visible:
		return
	if not dialog.visible:
		draw_circle(pad_center, PAD_RADIUS, Color("14363788"), true, -1, true)
		draw_circle(pad_center, PAD_RADIUS, PAPER, false, 1.6, true)
		for i in 4:
			var dir := Vector2.UP.rotated(i * PI / 2)
			var tip := pad_center + dir * 64
			draw_colored_polygon(PackedVector2Array([tip, tip - dir * 12 + dir.orthogonal() * 9, tip - dir * 12 - dir.orthogonal() * 9]), PAPER)
		draw_circle(pad_center + stick * 47, 25, Color("ffefc8bf"), true, -1, true)
	if not talk_visible():
		return
	draw_circle(action_center, ACTION_RADIUS, INK, true, -1, true)
	draw_circle(action_center, ACTION_RADIUS, GOLD, false, 2, true)
	draw_string(font, action_center + Vector2(-32, 6), "ต่อ" if dialog.visible else verb, HORIZONTAL_ALIGNMENT_CENTER, 64, 18, GOLD)
