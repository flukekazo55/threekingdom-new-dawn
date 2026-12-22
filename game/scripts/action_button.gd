extends Button

# Combat is a dark round medal, an emotion is a cream face card.
const INK := Color("132f34f0")
const CREAM := Color("fff1cf")
const BROWN := Color("56342c")

var id: StringName
var caption := ""
var key := ""
var tint := Color.WHITE
var emotion := false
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
	if emotion:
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
	else:
		draw_circle(middle, r, tint.darkened(0.45) if hot else INK, true, -1, true)
		draw_circle(middle, r - 2, Color.WHITE if lit else tint, false, 3, true)
	var text := clampi(int(r * 0.38), 12, 18)
	var icon := middle - Vector2(0, r * 0.2) if caption else middle
	if emotion:
		_face(icon, r * (0.5 if caption else 0.68))
	else:
		_weapon(icon, r * 0.52)
	if caption:
		var line := Vector2(0, middle.y + r * (0.8 if emotion else 0.68))
		if not emotion:
			draw_string_outline(font, line, caption, HORIZONTAL_ALIGNMENT_CENTER, size.x, text, 5, INK)
		draw_string(font, line, caption, HORIZONTAL_ALIGNMENT_CENTER, size.x, text, BROWN if emotion else CREAM)
	if key:
		var wide := font.get_string_size(key, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 10
		var cap := StyleBoxFlat.new()
		cap.bg_color = CREAM
		cap.set_corner_radius_all(5)
		cap.set_border_width_all(1)
		cap.border_color = BROWN
		var at := Vector2(-wide / 2 + r * 0.2, -3)
		draw_style_box(cap, Rect2(at, Vector2(wide, 18)))
		draw_string(font, at + Vector2(0, 13), key, HORIZONTAL_ALIGNMENT_CENTER, wide, 12, BROWN)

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
		&"Movie":
			var star: Array[Vector2] = []
			for i in 16:
				star.append(Vector2.UP.rotated(i * PI / 8) * (1.05 if i % 2 == 0 else 0.58))
			_shape(at, r, star, tint)
			draw_circle(at, r * 0.36, pale, true, -1, true)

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
