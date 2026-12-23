extends Button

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
	var icon := middle - Vector2(0, r * 0.2) if caption else middle
	if plain:
		_page(icon, r * 0.62)
	elif emotion:
		_face(icon, r * (0.5 if caption else 0.68))
	else:
		_weapon(icon, r * 0.52)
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

func _line(at: Vector2, r: float, points: Array[Vector2], color: Color, width: float) -> void:
	var line := PackedVector2Array()
	for point in points:
		line.append(at + point * r)
	draw_polyline(line, color, width, true)

func _shape(at: Vector2, r: float, points: Array[Vector2], color: Color) -> void:
	var shape := PackedVector2Array()
	for point in points:
		shape.append(at + point * r)
	draw_colored_polygon(shape, color)

func _weapon(at: Vector2, r: float) -> void:
	var pale := tint.lightened(0.55)
	var thick := maxf(2, r * 0.15)
	match id:
		&"Attack":
			_line(at, r, [Vector2(-0.95, 0.9), Vector2(0.15, -0.2)], Color("d5a049"), thick * 1.3)
			_shape(at, r, [Vector2(0.1, -0.08), Vector2(0.58, 0.02), Vector2(0.93, -0.32), Vector2(1.08, -0.78), Vector2(1.0, -1.2), Vector2(0.75, -0.82), Vector2(0.5, -0.58), Vector2(0.28, -0.72), Vector2(0.02, -0.3)], pale)
			_line(at, r, [Vector2(0.58, 0.02), Vector2(0.93, -0.32), Vector2(1.08, -0.78), Vector2(1.0, -1.2)], tint, thick)
			_line(at, r, [Vector2(-0.12, -0.26), Vector2(0.22, 0.08)], tint, thick * 1.3)
		&"Skill":
			for i in 3:
				draw_arc(at + Vector2(-0.55, 0.45) * r, r * (0.55 + i * 0.42), -1.35 + i * 0.08, 0.22 - i * 0.08, 18, pale if i == 2 else tint, thick * (0.8 + i * 0.3), true)
		&"Guard":
			_shape(at, r, [Vector2(0, -1), Vector2(0.82, -0.68), Vector2(0.74, 0.25), Vector2(0, 0.95), Vector2(-0.74, 0.25), Vector2(-0.82, -0.68)], tint)
			_shape(at, r, [Vector2(0, -0.68), Vector2(0.5, -0.47), Vector2(0.45, 0.13), Vector2(0, 0.57)], pale)
		&"Dodge":
			for x: float in [-0.75, -0.1, 0.55]:
				_line(at, r, [Vector2(x - 0.25, -0.62), Vector2(x + 0.32, 0), Vector2(x - 0.25, 0.62)], pale if x > 0 else tint, thick * 1.2)
		&"Potion":
			_shape(at, r, [Vector2(-0.3, -0.42), Vector2(0.3, -0.42), Vector2(0.72, 0.2), Vector2(0.62, 0.72), Vector2(0.3, 0.95), Vector2(-0.3, 0.95), Vector2(-0.62, 0.72), Vector2(-0.72, 0.2)], pale)
			_shape(at, r, [Vector2(-0.6, 0.25), Vector2(0.6, 0.25), Vector2(0.52, 0.65), Vector2(0.26, 0.82), Vector2(-0.26, 0.82), Vector2(-0.52, 0.65)], tint)
			_shape(at, r, [Vector2(-0.24, -0.95), Vector2(0.24, -0.95), Vector2(0.24, -0.42), Vector2(-0.24, -0.42)], Color("d5a049"))
		&"Movie":
			var star: Array[Vector2] = []
			for i in 16:
				star.append(Vector2.UP.rotated(i * PI / 8) * (1.05 if i % 2 == 0 else 0.58))
			_shape(at, r, star, tint)
			draw_circle(at, r * 0.36, pale, true, -1, true)

func _page(at: Vector2, r: float) -> void:
	var line := maxf(1.5, r * 0.1)
	match id:
		&"สถานะ":
			draw_circle(at + Vector2(0, 0.12) * r, r * 0.8, Color("20282e"), true, -1, true)
			draw_circle(at + Vector2(0, 0.08) * r, r * 0.68, Color("f3b98d"), true, -1, true)
			_shape(at, r, [Vector2(-0.86, -0.12), Vector2(-0.7, -0.75), Vector2(-0.2, -1.05), Vector2(0.4, -1.0), Vector2(0.78, -0.65), Vector2(0.86, -0.12), Vector2(0, -0.32)], Color("3f9f63"))
			_line(at, r, [Vector2(-0.84, -0.14), Vector2(0, -0.34), Vector2(0.84, -0.14)], Color("f2c14e"), line * 2)
			_shape(at, r, [Vector2(-0.6, 0.38), Vector2(0, 0.26), Vector2(0.6, 0.38), Vector2(0.3, 0.98), Vector2(0, 1.12), Vector2(-0.3, 0.98)], Color("20282e"))
			for x: float in [-0.28, 0.28]:
				draw_circle(at + Vector2(x, 0.06) * r, r * 0.1, Color("20282e"), true, -1, true)
		&"แผนที่":
			_shape(at, r, [Vector2(-0.95, -0.6), Vector2(-0.32, -0.85), Vector2(0.32, -0.6), Vector2(0.95, -0.85), Vector2(0.95, 0.6), Vector2(0.32, 0.85), Vector2(-0.32, 0.6), Vector2(-0.95, 0.85)], Color("f4dfae"))
			_shape(at, r, [Vector2(-0.32, -0.85), Vector2(0.32, -0.6), Vector2(0.32, 0.85), Vector2(-0.32, 0.6)], Color("d9bd82"))
			_line(at, r, [Vector2(-0.7, 0.4), Vector2(-0.3, 0.05), Vector2(0.1, 0.25), Vector2(0.55, -0.3)], Color("4f8d54"), line * 1.6)
			for tilt: float in [-1.0, 1.0]:
				_line(at, r, [Vector2(0.37, -0.52 * tilt - 0.3), Vector2(0.73, 0.52 * tilt * 0.4 - 0.3)], Color("d8402f"), line * 1.7)
		&"ฝึกง้าว":
			for side: float in [-1.0, 1.0]:
				_line(at, r, [Vector2(-0.8 * side, 0.9), Vector2(0.35 * side, -0.3)], Color("9a5a2c"), line * 2)
				_shape(at, r, [Vector2(0.22 * side, -0.24), Vector2(0.46 * side, -0.08), Vector2(0.9 * side, -0.5), Vector2(0.95 * side, -1.0), Vector2(0.5 * side, -0.72)], Color("e3edf1"))
				_line(at, r, [Vector2(0.14 * side, -0.34), Vector2(0.5 * side, 0.02)], Color("f2c14e"), line * 1.8)
		&"ตั้งค่า":
			for i in 8:
				var way := Vector2.UP.rotated(i * PI / 4)
				draw_line(at, at + way * r, Color("8f9ca6"), r * 0.36)
			draw_circle(at, r * 0.74, Color("aebac2"), true, -1, true)
			draw_circle(at, r * 0.56, Color("d9e1e6"), true, -1, true)
			draw_circle(at, r * 0.28, Color("3b444a"), true, -1, true)

func _face(at: Vector2, r: float) -> void:
	var pen := maxf(1.6, r * 0.12)
	draw_circle(at, r, Color("ffc44f"), true, -1, true)
	draw_circle(at, r, BROWN, false, pen * 0.7, true)
	match id:
		&"Salute":
			for x: float in [-0.4, 0.4]:
				draw_arc(at + Vector2(x, -0.22) * r, r * 0.2, 0.2, PI - 0.2, 8, BROWN, pen, true)
			draw_arc(at + Vector2(0, 0.15) * r, r * 0.32, 0.3, PI - 0.3, 10, BROWN, pen, true)
		&"Victory", &"Emotions":
			for x: float in [-0.4, 0.4]:
				draw_arc(at + Vector2(x, -0.05) * r, r * 0.21, PI + 0.2, TAU - 0.2, 8, BROWN, pen, true)
			var grin: Array[Vector2] = []
			for i in 11:
				grin.append(Vector2(0, 0.15) + Vector2.from_angle(i * PI / 10) * 0.52)
			_shape(at, r, grin, Color("a92f35"))
		&"Ready":
			for side: float in [-1.0, 1.0]:
				_line(at, r, [Vector2(side * 0.68, -0.48), Vector2(side * 0.16, -0.2)], BROWN, pen * 1.3)
				draw_circle(at + Vector2(side * 0.36, -0.02) * r, r * 0.12, BROWN, true, -1, true)
			_line(at, r, [Vector2(-0.34, 0.45), Vector2(0.34, 0.45)], BROWN, pen)
		&"Hit":
			for side: float in [-1.0, 1.0]:
				_line(at, r, [Vector2(side * 0.62, -0.42), Vector2(side * 0.22, -0.18), Vector2(side * 0.62, 0.06)], BROWN, pen)
			draw_arc(at + Vector2(0, 0.66) * r, r * 0.32, PI + 0.3, TAU - 0.3, 10, BROWN, pen, true)
			draw_circle(at + Vector2(0.72, 0.32) * r, r * 0.17, Color("3fa9e0"), true, -1, true)
		&"Defeat":
			for x: float in [-0.4, 0.4]:
				_line(at, r, [Vector2(x - 0.18, -0.38), Vector2(x + 0.18, -0.02)], BROWN, pen)
				_line(at, r, [Vector2(x + 0.18, -0.38), Vector2(x - 0.18, -0.02)], BROWN, pen)
			draw_circle(at + Vector2(0, 0.46) * r, r * 0.18, BROWN, true, -1, true)
