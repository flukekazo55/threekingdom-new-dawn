extends Control

signal menu_requested(page: String)
signal motion_requested(clip: StringName)
signal interact_requested
signal camera_reset
signal setting_changed(key: String, value: Variant)
signal restart_requested
signal purchase_requested(kind: String)
signal hero_requested(who: int)
signal road_requested(area: int)

const MapView = preload("res://scripts/map.gd")
const ActionButton = preload("res://scripts/action_button.gd")
const ShopCard = preload("res://scripts/shop_card.gd")
const HeroCard = preload("res://scripts/hero_card.gd")
const Heroes = preload("res://scripts/heroes.gd")
const Icons = preload("res://scripts/icons.gd")
const Hero = preload("res://scripts/guan_yu.gd")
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
# Names left empty differ from one general to the next, see heroes.gd.
const COMBAT := {
	&"Attack": "", &"ReturnSlash": "", &"Cleave": "", &"Combo": "", &"Skill": "", &"Guard": "ตั้งรับ", &"Dodge": "หลบ", &"Movie": "ดูท่าไม้ตาย",
}
const EMOTIONS := {
	&"Salute": "คำนับ", &"Victory": "ดีใจ", &"Ready": "ฮึกเหิม", &"Hit": "เจ็บ", &"Defeat": "หมดแรง",
}
# Label, key and colour. Attack is the large centre, the others fan out from left to top.
const PADS := {
	&"Attack": ["", "LMB", Color("f0604d")],
	&"Dodge": ["หลบ", "Space", Color("7fc8ff")],
	&"Guard": ["ตั้งรับ", "Q", Color("5b9df0")],
	&"Skill": ["", "RMB", Color("45dba4")],
	&"Movie": ["ไม้ตาย", "R", Color("ffc13d")],
}
const GOODS := {
	"blade": ["", "โจมตี", &"Blade", Color("f0604d")],
	"armor": ["เสริมเกราะ", "ชีวิต", &"Armor", Color("5b9df0")],
	"flask": ["ขยายถุงยา", "พกยา", &"Pouch", Color("ff8d6b")],
}
# Menus and speech are dark ink on white paper.
const SHEET := Color("fffdf7")
const WRITING := Color("3a2a20")
const FAINT := Color("80695a")
const RED := Color("b93a2b")
const RIM := Color("d9b26a")
# Name, lowest, highest and step, all in percent.
# Title, lowest, highest, step and what a new game starts with.
const LEVELS := {"mouse": ["ความไวเมาส์", 20, 300, 20, 100], "volume": ["ระดับเสียงรวม", 0, 100, 10, 100],
	"music": ["ระดับเสียงเพลง", 0, 100, 10, 100], "effects": ["ระดับเอฟเฟกต์", 0, 100, 10, 100],
	"picture": ["คุณภาพภาพ", 0, 3, 1, 0]}
const PICTURES := ["อัตโนมัติ", "ต่ำ", "กลาง", "สูง"]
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
var shop := HBoxContainer.new()
var who := Heroes.GUAN_YU
var cast := HBoxContainer.new()
var swap := Button.new()
var routes := HBoxContainer.new()
var goods: Dictionary[String, ShopCard] = {}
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
# Where the keeper stands across the screen, even when his name is above the picture.
var tail := -1.0
var dialog := Button.new()
# Who speaks, the words, the page, how many pages and what the next press does.
var speech: Array = []
var bold := FontVariation.new()
var light := Theme.new()
var sheet := StyleBoxFlat.new()
var purse := Label.new()
var facts := GridContainer.new()
var back := Button.new()
var snug := false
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
var boss_name := ""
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
	# The icon sheet is drawn far smaller than it is.
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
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
	for page: String in ["สถานะ", "แผนที่", "ฝึกท่า", "ตั้งค่า"]:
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
	flask.setup(&"Potion", "ยา", "E", Color("ff8d6b"), false)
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
	for state: String in ["normal", "hover", "pressed", "focus"]:
		dialog.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	dialog.draw.connect(_draw_speech)
	dialog.hide()
	_make_light()
	add_child(shade)
	shade.color = Color("08191f91")
	shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	shade.hide()
	var panel := PanelContainer.new()
	shade.add_child(panel)
	panel.theme = light
	panel.add_theme_stylebox_override("panel", sheet)
	panel.add_child(menu)
	panel.set_anchors_and_offsets_preset(PRESET_CENTER)
	panel.grow_horizontal = GROW_DIRECTION_BOTH
	panel.grow_vertical = GROW_DIRECTION_BOTH
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 14)
	menu.add_child(top)
	top.add_child(heading)
	heading.size_flags_horizontal = SIZE_EXPAND_FILL
	heading.add_theme_color_override("font_color", RED)
	heading.add_theme_font_override("font", bold)
	top.add_child(purse)
	var pouch := StyleBoxFlat.new()
	pouch.bg_color = Color("fbe9bd")
	pouch.set_corner_radius_all(12)
	pouch.content_margin_left = 40
	pouch.content_margin_right = 16
	pouch.content_margin_top = 4
	pouch.content_margin_bottom = 4
	purse.add_theme_stylebox_override("normal", pouch)
	purse.add_theme_font_override("font", bold)
	purse.size_flags_vertical = SIZE_SHRINK_CENTER
	purse.draw.connect(func() -> void: Icons.paint(purse, &"Gold", Vector2(23, purse.size.y / 2), 28))
	var close := Button.new()
	_button(close, top, "", menu_requested.emit.bind(""))
	close.custom_minimum_size = Vector2(46, 46)
	close.tooltip_text = "ปิด"
	close.draw.connect(func() -> void:
		for way: float in [-1.0, 1.0]:
			close.draw_line(close.size / 2 + Vector2(-8, -8 * way), close.size / 2 + Vector2(8, 8 * way), WRITING, 3, true))
	var rule := ColorRect.new()
	rule.color = Color(RIM, 0.6)
	rule.custom_minimum_size.y = 2
	menu.add_child(rule)
	menu.add_child(big_map)
	big_map.size_flags_horizontal = SIZE_SHRINK_CENTER
	menu.add_child(details)
	details.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	details.add_theme_color_override("font_color", FAINT)
	menu.add_child(facts)
	_button(swap, menu, "เปลี่ยนขุนพล", menu_requested.emit.bind("เลือกขุนพล"))
	menu.add_child(cast)
	cast.alignment = BoxContainer.ALIGNMENT_CENTER
	for i in Heroes.CAST.size():
		var card := HeroCard.new()
		card.setup(&"", "", "", Color.WHITE, false)
		card.who = Heroes.CAST[i]
		card.bold = bold
		card.pressed.connect(hero_requested.emit.bind(i))
		cast.add_child(card)
	menu.add_child(routes)
	routes.alignment = BoxContainer.ALIGNMENT_CENTER
	routes.add_theme_constant_override("separation", 14)
	for area: int in [World.PASS, World.RIVER]:
		var road := Button.new()
		_button(road, routes, World.NAMES[area], road_requested.emit.bind(area))
		road.custom_minimum_size = Vector2(210, 74)
	menu.add_child(shop)
	shop.alignment = BoxContainer.ALIGNMENT_CENTER
	for kind: String in GOODS:
		var card := ShopCard.new()
		card.setup(GOODS[kind][2], GOODS[kind][0], str(goods.size() + 1), GOODS[kind][3], false)
		card.bold = bold
		card.pressed.connect(purchase_requested.emit.bind(kind))
		shop.add_child(card)
		goods[kind] = card
	menu.add_child(moves)
	_move_group("ท่าต่อสู้", COMBAT, 4, RED)
	_move_group("ท่าแสดงอารมณ์", EMOTIONS, 5, RED)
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
	for key: String in LEVELS:
		_dial(key)
	# The cursor is hidden in play, so Esc must lead to every page.
	menu.add_child(pages)
	for page: String in ["สถานะ", "แผนที่", "ฝึกท่า", "ตั้งค่า"]:
		var leaf := Button.new()
		_button(leaf, pages, page, menu_requested.emit.bind(page))
		leaf.custom_minimum_size.x = 96
	menu.add_child(extras)
	extras.alignment = BoxContainer.ALIGNMENT_CENTER
	_button(reset, extras, "คืนมุมกล้อง  ·  X", camera_reset.emit)
	_button(credits_button, extras, "เครดิต", show_menu.bind("เครดิต"))
	_button(renew, extras, "", _renew)
	menu.add_child(credits)
	credits.add_theme_font_override("normal_font", THAI)
	credits.add_theme_color_override("default_color", WRITING)
	_button(back, menu, "กลับเข้าเกม", menu_requested.emit.bind(""))
	for state: String in ["normal", "hover", "pressed"]:
		back.add_theme_stylebox_override(state, _box(RED if state == "normal" else RED.lightened(0.12), RED))
		back.add_theme_color_override("font_color" if state == "normal" else "font_" + state + "_color", Color.WHITE)
	back.add_theme_font_override("font", bold)
	set_hero(who)
	resized.connect(_layout)
	_layout()

func _box(fill: Color, rim: Color) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = fill
	box.set_corner_radius_all(10)
	box.set_border_width_all(1)
	box.border_color = rim
	box.content_margin_left = 16
	box.content_margin_right = 16
	box.content_margin_top = 6
	box.content_margin_bottom = 6
	return box

func _make_light() -> void:
	bold.base_font = THAI
	bold.variation_embolden = 0.7
	light.default_font = THAI
	light.set_color("font_color", "Label", WRITING)
	for state: String in ["normal", "hover", "pressed", "focus"]:
		var tint := Color.WHITE if state == "normal" else Color("fff0cc")
		light.set_stylebox(state, "Button", _box(tint, Color("d8c6a4") if state == "normal" else RIM))
		light.set_stylebox(state, "CheckButton", _box(Color("f8f0e0"), Color("f8f0e0")))
		for kind: String in ["Button", "CheckButton"]:
			light.set_color("font_color" if state == "normal" else "font_" + state + "_color", kind, WRITING)
	light.set_stylebox("hover_pressed", "CheckButton", _box(Color("f8f0e0"), RIM))
	light.set_color("font_hover_pressed_color", "CheckButton", WRITING)
	for on: bool in [true, false]:
		var art := Image.new()
		art.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" width="46" height="26"><rect width="46" height="26" rx="13" fill="%s"/><circle cx="%d" cy="13" r="10" fill="#fff"/></svg>' % ["#2c8a55" if on else "#b8aa96", 33 if on else 13])
		light.set_icon("checked" if on else "unchecked", "CheckButton", ImageTexture.create_from_image(art))
	sheet.bg_color = SHEET
	sheet.set_corner_radius_all(18)
	sheet.set_border_width_all(3)
	sheet.border_color = RIM
	sheet.shadow_color = Color(0, 0, 0, 0.35)
	sheet.shadow_size = 14

# Room around and between things, smaller where the screen is.
func _space_menu() -> void:
	snug = compact or size.y < 772
	light.default_font_size = 15 if snug else 18
	heading.add_theme_font_size_override("font_size", 22 if snug else 28)
	purse.add_theme_font_size_override("font_size", 17 if snug else 21)
	sheet.set_content_margin_all(14 if snug else 26)
	var gap := 8 if snug else 14
	for box: BoxContainer in [menu, shop, cast, pages, extras]:
		box.add_theme_constant_override("separation", gap)
	moves.add_theme_constant_override("separation", 5 if snug else 10)
	for grid: GridContainer in [switches, dials, facts, moves.get_child(1), moves.get_child(3)]:
		grid.add_theme_constant_override("h_separation", 24 if grid == dials or grid == facts else gap)
		grid.add_theme_constant_override("v_separation", 6 if snug else 10)
	switches.columns = 3 if snug else 1
	dials.columns = 2 if snug else 1
	# Small screens have no height for another row, so the buttons fill the empty place beside the last dial.
	var home: Control = dials if snug else menu
	if extras.get_parent() != home:
		extras.reparent(home, false)
		if home == menu:
			menu.move_child(extras, credits.get_index())
	facts.columns = 4 if snug else 2
	for card: ShopCard in goods.values():
		card.custom_minimum_size = Vector2(178, 190) if snug else Vector2(216, 292)
	for card: HeroCard in cast.get_children():
		card.custom_minimum_size = Vector2(200, 208) if snug else Vector2(290, 430)
	menu.get_parent().reset_size()

# Everything named after the general or his weapon.
func set_hero(chosen: int) -> void:
	who = chosen
	var hero := Heroes.CAST[who]
	Icons.who = who
	for i in cast.get_child_count():
		cast.get_child(i).chosen = i == who
	for clip: StringName in hero.moves:
		(moves.find_child(clip, true, false) as Button).text = hero.moves[clip]
	for clip: StringName in hero.pads:
		pads[clip].caption = hero.pads[clip]
	goods["blade"].caption = hero.sharpen
	stats.text = "Lv. %d   %s" % [level, hero.name]
	for item: CanvasItem in pads.values() + emotions.values() + toolbar.get_children() + goods.values() + cast.get_children() + [self]:
		item.queue_redraw()

func _fact(title: String, value: String) -> void:
	for words: String in [title, value]:
		var label := Label.new()
		label.text = words
		facts.add_child(label)
		label.custom_minimum_size.x = 110
		if words == title:
			label.add_theme_color_override("font_color", FAINT)
		else:
			label.add_theme_font_override("font", bold)
			label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT

func _dial(key: String) -> void:
	var row := HBoxContainer.new()
	row.size_flags_horizontal = SIZE_EXPAND_FILL
	dials.add_child(row)
	var title := Label.new()
	title.text = LEVELS[key][0]
	title.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(title)
	var readout := Label.new()
	readout.custom_minimum_size.x = 76
	readout.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	readouts[key] = readout
	for way: int in [-1, 1]:
		var button := Button.new()
		button.name = "Less" if way < 0 else "More"
		_button(button, row, "−" if way < 0 else "+", func() -> void: set_level(key, levels[key] + way * LEVELS[key][3]))
		button.add_theme_font_size_override("font_size", 24)
		button.add_theme_font_override("font", bold)
		if way < 0:
			row.add_child(readout)
	set_level(key, LEVELS[key][4])

func set_level(key: String, value: int) -> void:
	levels[key] = clampi(value, LEVELS[key][1], LEVELS[key][2])
	readouts[key].text = PICTURES[levels[key]] if key == "picture" else "%d%%" % levels[key]
	setting_changed.emit(key, levels[key])

# Starting over erases the save, so it takes a second press.
func _renew() -> void:
	if renew.has_meta("sure"):
		restart_requested.emit()
		return
	renew.set_meta("sure", true)
	renew.text = "ยืนยันลบเซฟ"
	renew.add_theme_color_override("font_color", RED)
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
	stats.text = "Lv. %d   %s" % [level, Heroes.CAST[who].name]
	queue_redraw()

# Every card says what is gained and what it costs. A grey one cannot be bought now.
func show_shop(battle: Battle, news: String) -> void:
	var now := {"blade": battle.atk(), "armor": battle.max_hp(), "flask": battle.max_potions()}
	for kind: String in goods:
		var cost := battle.price(kind)
		var card := goods[kind]
		card.effect = "%s %d" % [GOODS[kind][1], now[kind]]
		card.gain = "+%d" % Battle.GEAR[kind] if cost else ""
		card.owned = battle.gear[kind]
		card.steps = Battle.PRICES.size()
		card.cost = cost
		card.short = maxi(0, cost - battle.coins)
		if touch:
			card.key = ""
		card.queue_redraw()
	purse.text = str(battle.coins)
	details.text = news
	menu.get_parent().reset_size()

func _let_buy(on: bool) -> void:
	for row: ShopCard in goods.values():
		row.mouse_filter = MOUSE_FILTER_STOP if on else MOUSE_FILTER_IGNORE

func show_battle(battle: Battle, camera: Camera3D) -> void:
	glow.modulate.a = maxf(battle.hurt_glow, 0.45 if hp.x > 0 and hp.x < hp.y * 0.25 else 0.0)
	pads[&"Skill"].dim = battle.fighting() and energy.x < Battle.SKILL_COST
	pads[&"Movie"].dim = battle.fighting() and energy.x < Battle.MAX_ENERGY
	var spots: Array[Vector2] = []
	var shown := foes.size()
	var health := Vector3(-1, 0, 0)
	if battle.boss and battle.engaged and is_instance_valid(battle.boss):
		boss_name = battle.boss.title + "  ·  " + battle.boss.ranks[int(battle.boss.enraged)]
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
		var head := foe.position + Vector3.UP * foe.crown()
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
	var title := boss_name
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
	if action in Hero.COMBO or action == &"Skill" or action == &"Guard" or action == &"Dodge":
		balloon_time = 0
	balloon.visible = balloon_time > 0 and not dialog.visible
	balloon.position = (head - Vector2(balloon.size.x / 2, balloon.size.y)).clamp(Vector2.ZERO, size - balloon.size)
	for clip in pads:
		pads[clip].lit = action == clip or (clip == &"Attack" and action in Hero.COMBO)

func _layout() -> void:
	var narrow := size.x < 980 or size.y < 550
	if compact != narrow:
		compact = narrow
		quest_folded = compact
		log_folded = compact
	theme.default_font_size = 15 if compact else 17
	_space_menu()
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
	# The upper 34 pixels hold the name plate and the tail.
	dialog.custom_minimum_size = Vector2(minf(860, size.x - 34), 138 if compact else 190)
	dialog.reset_size()
	dialog.position = Vector2((size.x - dialog.size.x) / 2, size.y - dialog.size.y - (10 if compact else 26))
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
	tail = camera.unproject_position(npc).x if area == World.VILLAGE else -1.0
	_pin(sign_post, stall + Vector3.UP * 1.95, stall != Vector3.INF and point.distance_to(stall) < 7, camera)
	if marker.visible and sign_post.visible and marker.get_rect().intersects(sign_post.get_rect()):
		sign_post.hide()
	if dialog.visible:
		dialog.queue_redraw()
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
		speech = [who, line, page, pages, "ถัดไป" if page < pages - 1 else last]
		dialog.queue_redraw()
		_layout()
	queue_redraw()

# A white speech balloon: the name on a red plate, large words, and a tail towards the speaker.
func _draw_speech() -> void:
	var paper := Rect2(0, 34, dialog.size.x, dialog.size.y - 34)
	dialog.draw_style_box(sheet, paper)
	var pad := 22.0 if compact else 36.0
	var height := 17 if compact else 21
	var wide := bold.get_string_size(speech[0], HORIZONTAL_ALIGNMENT_LEFT, -1, height).x + 36
	var plate := Rect2(pad - 6, 16, wide, 34 if compact else 40)
	if tail >= 0.0:
		var x := clampf(tail - dialog.position.x, 40, paper.size.x - 40)
		if x < plate.end.x + 18:
			plate.position.x = x + 22
		dialog.draw_colored_polygon(PackedVector2Array([Vector2(x - 16, 37), Vector2(x, 8), Vector2(x + 16, 37)]), SHEET)
		dialog.draw_polyline(PackedVector2Array([Vector2(x - 16, 35.5), Vector2(x, 8), Vector2(x + 16, 35.5)]), RIM, 3, true)
	dialog.draw_style_box(_box(RED, RIM), plate)
	dialog.draw_string(bold, Vector2(plate.position.x, plate.get_center().y + height * 0.34), speech[0], HORIZONTAL_ALIGNMENT_CENTER, wide, height, Color.WHITE)
	dialog.draw_string(bold, Vector2(pad, 80 if compact else 108), speech[1], HORIZONTAL_ALIGNMENT_LEFT, paper.size.x - pad * 2, 20 if compact else 26, WRITING)
	var foot := dialog.size.y - (14 if compact else 22)
	if speech[3] > 1:
		for i in speech[3]:
			dialog.draw_circle(Vector2(pad + 6 + i * 18, foot - 8), 5, RED if i == speech[2] else Color("ddd0ba"), true, -1, true)
	var hint: String = ("แตะ  ·  " if touch else "E   ") + speech[4]
	var text := 15 if compact else 18
	var long := bold.get_string_size(hint, HORIZONTAL_ALIGNMENT_LEFT, -1, text).x + 32
	var go := Rect2(paper.size.x - pad - long, foot - (26 if compact else 32), long, 30 if compact else 38)
	dialog.draw_style_box(_box(Color("fbe9bd"), RIM), go)
	dialog.draw_string(bold, Vector2(go.position.x, go.get_center().y + text * 0.34), hint, HORIZONTAL_ALIGNMENT_CENTER, long, text, WRITING)

func show_menu(page: String) -> void:
	shade.visible = not page.is_empty()
	heading.text = page
	big_map.visible = page == "แผนที่"
	purse.visible = page == "ร้านค้า"
	facts.visible = page == "สถานะ"
	swap.visible = facts.visible
	cast.visible = page == "เลือกขุนพล"
	routes.visible = page == "ออกเดินทาง"
	back.visible = not snug or page == "หยุดเกม"
	moves.visible = page == "ฝึกท่า"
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
	renew.remove_theme_color_override("font_color")
	credits.visible = page == "เครดิต"
	details.visible = not credits.visible and not (moves.visible and snug)
	match page:
		"ฝึกท่า":
			details.text = "แตะชื่อท่าเพื่อลองเล่น" if touch else "คลิกซ้าย %s   คลิกขวา %s   R ไม้ตาย   C คอมโบ\nQ ตั้งรับ   Space หลบ   E ยา   B อารมณ์" % [Heroes.CAST[who].pads[&"Attack"], Heroes.CAST[who].moves[&"Skill"]]
		"เครดิต":
			if not credits.text:
				credits.text = _credits()
			credits.scroll_to_line(0)
		"ร้านค้า":
			pass
		"เลือกขุนพล":
			details.text = "เลเวล เงิน และของที่ซื้อใช้ร่วมกันทุกคน"
		"ออกเดินทาง":
			details.text = "เลือกสนามที่อยากกลับไปประลอง"
		"แผนที่":
			details.text = area_name + "\nลูกศร  ตัวเรา   ·   ซุ้มขาว  ประตู   ·   ดาว  เป้าหมาย" + ("\nแถบส้ม  ร้านค้า" if small_map.area == World.VILLAGE else "")
		"สถานะ":
			var need := "%d / %d" % [progress.x, progress.y] if level < Battle.MAX_LEVEL else "สูงสุด"
			details.text = "ภารกิจ  " + objective
			for old in facts.get_children():
				facts.remove_child(old)
				old.queue_free()
			_fact("ชื่อ", Heroes.CAST[who].name)
			_fact("เลเวล", str(level))
			_fact("ชีวิต", "%d / %d" % [hp.x, hp.y])
			_fact("พลัง", "%d / %d" % [energy.x, energy.y])
			_fact("โจมตี", str(strength))
			_fact("เงิน", str(coins))
			_fact("EXP", need)
		"ตั้งค่า":
			dials.get_child(0).get_child(0).text = "ความไวกล้อง" if touch else LEVELS["mouse"][0]
			reset.text = "คืนมุมกล้อง" if touch else "คืนมุมกล้อง  ·  X"
			details.text = save_note
		_:
			details.text = "พักเกมชั่วคราว"
	menu.get_parent().reset_size()
	queue_redraw()

# The people behind the sounds, then the notices that the font, Godot and everything built into it ask for.
func _credits() -> String:
	var lines := PackedStringArray([FileAccess.get_file_as_string("res://assets/credits.txt"), "Noto Sans Thai", FileAccess.get_file_as_string("res://assets/fonts/OFL.txt"), "Godot Engine", Engine.get_license_text()])
	for part: Dictionary in Engine.get_copyright_info():
		for piece: Dictionary in part.parts:
			lines.append("%s  ·  %s\n© %s\n" % [part.name, piece.license, "\n© ".join(piece.copyright)])
	var licenses := Engine.get_license_info()
	for title: String in licenses:
		lines.append("%s\n%s\n" % [title, licenses[title]])
	return "\n".join(lines)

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
	var money := "%d" % coins
	var long := get_theme_default_font().get_string_size(money, HORIZONTAL_ALIGNMENT_LEFT, -1, height).x
	var gold := Vector2(b.x - 24 - long, line)
	_text(gold, money, -1, height, GOLD)
	Icons.paint(self, &"Gold", gold + Vector2(-17, -5), 18 if small else 24)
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
	return touch and not verb.is_empty() and not dialog.visible and not shade.visible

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
	Icons.paint(self, &"Heart", Vector2(17, 14), 24)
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
	draw_string(font, action_center + Vector2(-32, 6), verb, HORIZONTAL_ALIGNMENT_CENTER, 64, 18, GOLD)
