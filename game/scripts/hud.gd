extends Control

signal menu_requested(page: String)
signal motion_requested(clip: StringName)
signal interact_requested
signal camera_reset
signal shadows_changed(enabled: bool)

const MapView = preload("res://scripts/map.gd")
const ActionButton = preload("res://scripts/action_button.gd")
const GuanYu = preload("res://scripts/guan_yu.gd")
const THAI := preload("res://assets/fonts/NotoSansThai.ttf")
const INK := Color("132f34eb")
const GOLD := Color("f7ce79")
const PAPER := Color("fff4d4")
const MINT := Color("8ef4d2")
const NAME := "กวนอู"
const HP := 145
const COMBAT := {
	&"Attack": "ฟันกวาด", &"ReturnSlash": "ฟันย้อน", &"Cleave": "ผ่าลง", &"Combo": "คอมโบ 3 ฟัน",
	&"Skill": "ง้าวผ่าธาร", &"Guard": "ตั้งรับ", &"Dodge": "หลบ", &"Movie": "ดูท่าไม้ตาย",
}
const EMOTIONS := {
	&"Salute": "คำนับ", &"Victory": "ดีใจ", &"Ready": "ฮึกเหิม", &"Hit": "เจ็บ", &"Defeat": "หมดแรง",
}
# Label, key and colour. Attack is the large centre, the others fan out from left to top.
const PADS := {
	&"Attack": ["ฟัน", "J", Color("f0604d")],
	&"Dodge": ["หลบ", "Space", Color("7fc8ff")],
	&"Guard": ["ตั้งรับ", "L", Color("5b9df0")],
	&"Skill": ["ผ่าธาร", "K", Color("45dba4")],
	&"Movie": ["ไม้ตาย", "U", Color("ffc13d")],
}
const EMOTION_TINT := Color("e2795b")
const ENERGY := 60
const PAD_RADIUS := 76.0
const ACTION_RADIUS := 30.0

var small_map := MapView.new()
var big_map := MapView.new()
var stats := Label.new()
var quest := Button.new()
var log_box := Button.new()
var marker := Label.new()
var prompt := Button.new()
var toolbar := HBoxContainer.new()
var moves := VBoxContainer.new()
var pads: Dictionary[StringName, ActionButton] = {}
var emotions: Dictionary[StringName, ActionButton] = {}
var tray := PanelContainer.new()
var toggle := ActionButton.new()
var balloon := ActionButton.new()
var balloon_time := 0.0
var dialog := Button.new()
var shade := ColorRect.new()
var menu := VBoxContainer.new()
var heading := Label.new()
var details := Label.new()
var shadow_button := CheckButton.new()
var reset := Button.new()
var credits_button := Button.new()
var credits := RichTextLabel.new()
var area_name := ""
var objective := ""
var last_line := ""
var compact := false
var touch := false
var stick := Vector2.ZERO
var nearby := false
var quest_folded := false
var log_folded := false
var pad_center := Vector2.ZERO
var action_center := Vector2.ZERO

func _ready() -> void:
	theme = Theme.new()
	theme.default_font = THAI
	theme.default_font_size = 17
	for state: String in ["normal", "hover", "pressed", "focus"]:
		var panel := StyleBoxFlat.new()
		panel.bg_color = INK if state == "normal" else Color("245051f2")
		panel.set_corner_radius_all(12)
		panel.set_border_width_all(1)
		panel.border_color = Color("deb976cc")
		panel.content_margin_left = 10
		panel.content_margin_right = 10
		theme.set_stylebox(state, "Button", panel)
		theme.set_color("font_" + state + "_color", "Button", PAPER)
	theme.set_color("font_color", "Button", PAPER)
	theme.set_color("font_color", "Label", PAPER)
	touch = DisplayServer.is_touchscreen_available()
	add_child(stats)
	stats.text = NAME + "   Lv. 1"
	stats.add_theme_color_override("font_color", GOLD)
	stats.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(small_map)
	small_map.mouse_filter = MOUSE_FILTER_IGNORE
	_button(quest, self, "", _toggle_quest)
	quest.add_theme_color_override("font_color", GOLD)
	_button(log_box, self, "", _toggle_log)
	log_box.alignment = HORIZONTAL_ALIGNMENT_LEFT
	add_child(marker)
	marker.mouse_filter = MOUSE_FILTER_IGNORE
	marker.text = "!\nผู้ดูแลคลัง"
	marker.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	marker.add_theme_constant_override("line_spacing", -6)
	marker.add_theme_constant_override("outline_size", 6)
	marker.add_theme_color_override("font_outline_color", Color("482c24"))
	marker.add_theme_color_override("font_color", GOLD)
	_button(prompt, self, "E   คุย", interact_requested.emit)
	prompt.hide()
	add_child(toolbar)
	toolbar.add_theme_constant_override("separation", 6)
	for page: String in ["สถานะ", "แผนที่", "ฝึกง้าว", "ตั้งค่า"]:
		_button(Button.new(), toolbar, page, menu_requested.emit.bind(page))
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
	menu.add_child(moves)
	_move_group("ท่าต่อสู้", COMBAT, 4, GOLD)
	_move_group("ท่าแสดงอารมณ์", EMOTIONS, 5, Color("ffb49c"))
	menu.add_child(shadow_button)
	shadow_button.text = "เงาจากแสงแดด"
	shadow_button.custom_minimum_size.y = 46
	shadow_button.button_pressed = true
	shadow_button.toggled.connect(shadows_changed.emit)
	_button(reset, menu, "คืนมุมกล้อง  ·  R", camera_reset.emit)
	_button(credits_button, menu, "เครดิต", show_menu.bind("เครดิต"))
	menu.add_child(credits)
	credits.add_theme_font_override("normal_font", THAI)
	_button(Button.new(), menu, "กลับเข้าเกม", menu_requested.emit.bind(""))
	resized.connect(_layout)
	_layout()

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
	toggle.lit = tray.visible
	toolbar.visible = free and not tray.visible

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
	if not get_tree().paused:
		balloon_time = maxf(0, balloon_time - delta)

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
	stats.position = Vector2(28, 13)
	var side := 104.0 if compact else 146.0
	small_map.size = Vector2.ONE * side
	small_map.position = Vector2(size.x - side - 12, 10)
	big_map.custom_minimum_size = Vector2.ONE * clampf(size.y - 212, 112, 270)
	credits.custom_minimum_size = Vector2(minf(550, size.x - 68), minf(350, size.y - 130))
	pad_center = Vector2(98, size.y - 99)
	var zoom := 1.0 if compact else 1.2
	var thumb := size - Vector2(58, 58) * zoom
	_place(pads[&"Attack"], thumb, 88 * zoom)
	for i in range(1, PADS.size()):
		_place(pads[PADS.keys()[i]], thumb + Vector2.LEFT.rotated((i - 1) * PI / 6) * 116 * zoom, 56 * zoom)
	_place(toggle, size - Vector2(200, 177) * zoom, 56 * zoom)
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
	tray.position = Vector2(middle - tray.size.x / 2, size.y - tray.size.y - 8)
	toolbar.reset_size()
	toolbar.position = Vector2((size.x - toolbar.size.x) / 2, size.y - 56)
	dialog.custom_minimum_size = Vector2(minf(538, size.x - 34), 58 if compact else 88)
	dialog.reset_size()
	dialog.position = Vector2((size.x - dialog.size.x) / 2, size.y - dialog.size.y - 9)
	prompt.position = Vector2(size.x * 0.5 - 39, size.y - 110)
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
	quest.text = "ภารกิจ  +" if quest_folded else " !   " + objective + "   -"
	quest.reset_size()
	quest.position = Vector2(size.x - quest.size.x - 12, small_map.position.y + small_map.size.y + 6)
	log_box.text = area_name if log_folded else area_name + "\n" + last_line
	log_box.add_theme_font_size_override("font_size", 14 if compact else 16)
	log_box.reset_size()
	log_box.position = Vector2(12, 101 if touch else size.y - log_box.size.y - 12)

func update_journal(area: String, task: String, line: String) -> void:
	area_name = area
	objective = task
	last_line = line
	_refresh_text()

func sync(field: bool, point: Vector3, yaw: float, camera: Camera3D, npc: Vector3, close: bool) -> void:
	small_map.sync(field, point, yaw)
	big_map.sync(field, point, yaw)
	marker.visible = not field and point.distance_to(npc) < 11 and camera.is_position_in_frustum(npc)
	if marker.visible:
		marker.position = camera.unproject_position(npc) - Vector2(marker.size.x / 2, marker.size.y)
		marker.visible = marker.position.y > 0 and not marker.get_rect().intersects(quest.get_rect()) and not marker.get_rect().intersects(Rect2(0, 0, 237, 96))
	prompt.visible = close and not touch and not dialog.visible and not shade.visible
	if nearby != close:
		nearby = close
		queue_redraw()

func show_line(line: String, page: int) -> void:
	dialog.visible = page >= 0
	_show_controls()
	quest.visible = page < 0
	log_box.visible = page < 0
	if dialog.visible:
		prompt.hide()
		var advance := "ถัดไป" if page == 0 else "รับทราบ"
		dialog.text = "ผู้ดูแลคลัง   ·   %d / 2\n%s" % [page + 1, line]
		if not compact:
			dialog.text += "\n" + ("" if touch else "E   ") + advance
		_layout()
	queue_redraw()

func show_menu(page: String) -> void:
	shade.visible = not page.is_empty()
	heading.text = page
	big_map.visible = page == "แผนที่"
	moves.visible = page == "ฝึกง้าว"
	shadow_button.visible = page == "ตั้งค่า"
	reset.visible = page == "ตั้งค่า"
	credits_button.visible = reset.visible
	credits.visible = page == "เครดิต"
	details.visible = not credits.visible and not (moves.visible and compact)
	match page:
		"ฝึกง้าว":
			details.text = "แตะชื่อท่าเพื่อลองเล่น" if touch else "J ฟัน   C คอมโบ   K ง้าวผ่าธาร   U ไม้ตาย   L ตั้งรับ   Space หลบ   B อารมณ์"
		"เครดิต":
			credits.text = "Three Kingdoms Endless War\n\nGodot Engine\n" + Engine.get_license_text()
			credits.text += "\nNoto Sans Thai\n" + FileAccess.get_file_as_string("res://assets/fonts/OFL.txt")
			credits.scroll_to_line(0)
		"แผนที่":
			details.text = area_name + "\nลูกศร  ตัวเรา   ·   ซุ้มขาว  ประตู\n" + ("จุดคราม  เกวียน" if small_map.field else "จุดทอง  ผู้ดูแลคลัง")
		"สถานะ":
			details.text = "%s   ·   Lv. 1\nชีวิต  %d / %d     พลัง  %d / %d\n%s" % [NAME, HP, HP, ENERGY, ENERGY, objective]
		"ตั้งค่า":
			details.text = "ลากหมุนกล้อง  ·  เลื่อนล้อเพื่อซูม"
		_:
			details.text = "พักเกมชั่วคราว"
	menu.get_parent().reset_size()
	queue_redraw()

func enable_touch() -> void:
	if not touch:
		touch = true
		_layout()

func motion_at(point: Vector2) -> StringName:
	if shade.visible:
		return &""
	for button: ActionButton in pads.values() + emotions.values() + [toggle]:
		if button.is_visible_in_tree() and button._has_point(point - button.global_position):
			return button.id
	return &""

func talk_visible() -> bool:
	return touch and nearby and not shade.visible

func _draw() -> void:
	var font := get_theme_default_font()
	var w := 193.0 if compact else 224.0
	var plate := StyleBoxFlat.new()
	plate.bg_color = INK
	plate.set_corner_radius_all(15)
	plate.set_border_width_all(1)
	plate.border_color = GOLD
	draw_style_box(plate, Rect2(12, 10, w, 84))
	for i in 2:
		var y := 50.0 + i * 24
		var bar := Rect2(49, y - 8, w - 48, 17)
		plate.set_corner_radius_all(7)
		plate.set_border_width_all(0)
		plate.bg_color = Color("bb3d43") if i == 0 else Color("216ba0")
		draw_style_box(plate, bar)
		var amount := HP if i == 0 else ENERGY
		draw_string(font, Vector2(49, y + 5), "%d / %d" % [amount, amount], HORIZONTAL_ALIGNMENT_CENTER, bar.size.x, 13, Color.WHITE)
	draw_circle(Vector2(27, 48), 5.2, Color("ff8174"))
	draw_circle(Vector2(35, 48), 5.2, Color("ff8174"))
	draw_colored_polygon(PackedVector2Array([Vector2(22, 49), Vector2(40, 49), Vector2(31, 59)]), Color("ff8174"))
	draw_circle(Vector2(31, 76), 6.4, Color("76dbff"))
	draw_colored_polygon(PackedVector2Array([Vector2(25, 74), Vector2(37, 74), Vector2(31, 64)]), Color("76dbff"))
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
	draw_string(font, action_center + Vector2(-32, 6), "ต่อ" if dialog.visible else "คุย", HORIZONTAL_ALIGNMENT_CENTER, 64, 18, GOLD)
