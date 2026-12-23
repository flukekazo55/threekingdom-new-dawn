extends Button

const Icons = preload("res://scripts/icons.gd")
# Combat is a dark round medal under a thumb and a square slot beside a keyboard. An emotion is a cream face card.
const INK := Color("2a3120ea")
const EDGE := Color("a3ad7c")
const CREAM := Color("fff1cf")
const BROWN := Color("56342c")

var id: StringName
var caption := ""
var key := ""
var tint := Color.WHITE
var emotion := false
var slot := false
# A menu icon stands free, without a frame.
var plain := false
# Not enough energy yet.
var dim := false:
	set(value):
		if dim != value:
			dim = value
			self_modulate = Color(0.6, 0.62, 0.66, 0.75) if dim else Color.WHITE
var lit := false:
	set(value):
		if lit != value:
			lit = value
			queue_redraw()

func setup(clip: StringName, title: String, shortcut: String, color: Color, face: bool) -> void:
	id = clip
	caption = title
	key = shortcut
	tint = color
	emotion = face
	flat = true
	focus_mode = FOCUS_NONE
	action_mode = ACTION_MODE_BUTTON_PRESS
	for state: String in ["normal", "hover", "pressed", "focus"]:
		add_theme_stylebox_override(state, StyleBoxEmpty.new())

func _has_point(point: Vector2) -> bool:
	if emotion or slot or plain:
		return Rect2(Vector2.ZERO, size).has_point(point)
	return point.distance_to(size / 2) <= size.x / 2

func _draw() -> void:
	var font := get_theme_default_font()
	var r := size.x / 2
	var middle := size / 2
	var hot := lit or is_hovered()
	if emotion:
		var card := StyleBoxFlat.new()
		card.bg_color = Color("ffd98a") if hot else CREAM
		card.set_corner_radius_all(int(r * 0.55))
		card.set_border_width_all(3 if lit else 2)
		card.border_color = tint
		draw_style_box(card, Rect2(Vector2.ZERO, size))
	elif plain:
		if hot:
			draw_circle(middle - Vector2(0, r * 0.15), r * 0.9, Color("ffe9a055"), true, -1, true)
	elif slot:
		var frame := StyleBoxFlat.new()
		frame.bg_color = tint.darkened(0.45) if hot else INK
		frame.set_corner_radius_all(9)
		frame.set_border_width_all(2)
		frame.border_color = Color.WHITE if lit else EDGE
		draw_style_box(frame, Rect2(Vector2.ZERO, size))
	else:
		draw_circle(middle, r, tint.darkened(0.45) if hot else INK, true, -1, true)
		draw_circle(middle, r - 2, Color.WHITE if lit else tint, false, 3, true)
	var text := 14 if plain else clampi(int(r * 0.38), 12, 18)
	var icon := middle - Vector2(0, r * 0.22) if caption else middle
	Icons.paint(self, id, icon, size.x * (0.86 if plain else 0.72 if caption else 0.9))
	if caption:
		# A menu caption may reach a little past its icon.
		var over := 5.0 if plain else 0.0
		var line := Vector2(-over, middle.y + r * (0.8 if emotion else 0.85 if plain else 0.68))
		if not emotion:
			draw_string_outline(font, line, caption, HORIZONTAL_ALIGNMENT_CENTER, size.x + over * 2, text, 5, Color(INK, 1))
		draw_string(font, line, caption, HORIZONTAL_ALIGNMENT_CENTER, size.x + over * 2, text, BROWN if emotion else CREAM)
	if key in ["LMB", "RMB"]:
		_mouse(Vector2(-3, -5) if slot else Vector2(r * 0.2 - 8, -5), key == "LMB")
	elif key:
		var wide := font.get_string_size(key, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 10
		var cap := StyleBoxFlat.new()
		cap.bg_color = CREAM
		cap.set_corner_radius_all(5)
		cap.set_border_width_all(1)
		cap.border_color = BROWN
		var at := Vector2(-3, -5) if slot else Vector2(-wide / 2 + r * 0.2, -3)
		draw_style_box(cap, Rect2(at, Vector2(wide, 18)))
		draw_string(font, at + Vector2(0, 13), key, HORIZONTAL_ALIGNMENT_CENTER, wide, 12, BROWN)

# A little mouse with the button to press in red.
func _mouse(at: Vector2, left: bool) -> void:
	var body := StyleBoxFlat.new()
	body.bg_color = CREAM
	body.set_corner_radius_all(8)
	body.set_border_width_all(1)
	body.border_color = BROWN
	draw_style_box(body, Rect2(at, Vector2(17, 23)))
	var press := StyleBoxFlat.new()
	press.bg_color = Color("e0402f")
	press.corner_radius_top_left = 7 if left else 0
	press.corner_radius_top_right = 0 if left else 7
	draw_style_box(press, Rect2(at + Vector2(1 if left else 9, 1), Vector2(7, 9)))
	draw_line(at + Vector2(8.5, 1), at + Vector2(8.5, 10), BROWN, 1)
	draw_line(at + Vector2(1, 10.5), at + Vector2(16, 10.5), BROWN, 1)
