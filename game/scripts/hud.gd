extends Control

signal menu_requested(page: String)
signal motion_requested(clip: StringName)
signal interact_requested
signal camera_reset
signal shadows_changed(enabled: bool)

const MapView = preload("res://scripts/map.gd")
const THAI := preload("res://assets/fonts/NotoSansThai.ttf")
const INK := Color("132f34eb")
const GOLD := Color("f7ce79")
const PAPER := Color("fff4d4")
const MINT := Color("8ef4d2")
const NAME := "กวนอู"
const HP := 145
const TRAINING := {
	&"Attack": "ฟันกวาด", &"ReturnSlash": "ฟันย้อน", &"Cleave": "ผ่าลง",
	&"Skill": "ง้าวผ่าธาร", &"Guard": "ตั้งรับ", &"Dodge": "หลบ",
	&"Ready": "เตรียมรบ", &"Hit": "ถูกโจมตี", &"Defeat": "ล้มแล้วลุก",
	&"Salute": "คำนับ", &"Victory": "ชนะศึก", &"Idle": "พักง้าว",
	&"Combo": "คอมโบ 3 ฟัน", &"Movie": "ดูท่าไม้ตาย",
}
const ENERGY := 60
const TOUCH_ACTIONS := [&"Attack", &"Skill"]
const PAD_RADIUS := 76.0
const ACTION_RADIUS := 35.0

var small_map := MapView.new()
var big_map := MapView.new()
var stats := Label.new()
var quest := Button.new()
var log_box := Button.new()
var marker := Label.new()
var prompt := Button.new()
var toolbar := HBoxContainer.new()
var moves := GridContainer.new()
var touch_moves := HBoxContainer.new()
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
	add_child(touch_moves)
	for clip: StringName in TOUCH_ACTIONS:
		_button(Button.new(), touch_moves, TRAINING[clip], motion_requested.emit.bind(clip))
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
	moves.columns = 4
	for clip: StringName in TRAINING:
		var button := Button.new()
		_button(button, moves, TRAINING[clip], motion_requested.emit.bind(clip))
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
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
	action_center = Vector2(size.x - 65, size.y - 73)
	toolbar.reset_size()
	toolbar.position = Vector2((size.x - toolbar.size.x) / 2, size.y - 56)
	touch_moves.visible = touch and not dialog.visible
	touch_moves.reset_size()
	touch_moves.position = Vector2(size.x - touch_moves.size.x - 113, size.y - 97)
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
	toolbar.visible = page < 0
	touch_moves.visible = touch and page < 0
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
	details.visible = not credits.visible
	match page:
		"ฝึกง้าว":
			details.text = "แตะชื่อท่าเพื่อลองใช้ง้าวมังกรเขียว" if touch else "J ฟัน   C คอมโบ   K ง้าวผ่าธาร   U คัตซีน   L ตั้งรับ   Space หลบ"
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
	if touch_moves.visible and not shade.visible:
		for i in TOUCH_ACTIONS.size():
			var button: Button = touch_moves.get_child(i)
			if button.get_global_rect().has_point(point):
				return TOUCH_ACTIONS[i]
	return &""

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
	draw_circle(action_center, ACTION_RADIUS, INK, true, -1, true)
	draw_circle(action_center, ACTION_RADIUS, GOLD, false, 2, true)
	var caption := "คุย" if nearby else "เป้าหมาย"
	draw_string(font, action_center + Vector2(-32, 6), "ต่อ" if dialog.visible else caption, HORIZONTAL_ALIGNMENT_CENTER, 64, 18 if nearby else 14, GOLD if nearby else PAPER)
