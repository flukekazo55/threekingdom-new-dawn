extends "res://scripts/action_button.gd"

# One thing for sale: picture, what it gives, how many steps are owned and the price. The whole card is the button.
const DARK := Color("3a2a20")
const FAINT := Color("80695a")
const GREEN := Color("2c8a55")

var effect := ""
var gain := ""
var owned := 0
var steps := 3
var cost := 0
var short := 0
var bold: Font

func _has_point(point: Vector2) -> bool:
	return Rect2(Vector2.ZERO, size).has_point(point)

func _draw() -> void:
	var font := get_theme_default_font()
	var small := size.y < 220
	var ready := cost > 0 and short == 0
	var body := StyleBoxFlat.new()
	body.bg_color = Color("fff6df") if is_hovered() and ready else Color.WHITE if ready else Color("f4ecdf")
	body.set_corner_radius_all(14)
	body.set_border_width_all(2)
	body.border_color = Color("e0a93a") if is_hovered() and ready else Color("e2d3b8")
	draw_style_box(body, Rect2(Vector2.ZERO, size))
	var r := size.y * 0.19
	var medal := Vector2(size.x / 2, r + (10 if small else 16))
	draw_circle(medal, r, Color("3b4430"), true, -1, true)
	draw_circle(medal, r, tint, false, 3, true)
	Icons.paint(self, id, medal, r * 2.05)
	var line := medal.y + r + (21 if small else 30)
	draw_string(bold, Vector2(0, line), caption, HORIZONTAL_ALIGNMENT_CENTER, size.x, 16 if small else 20, DARK)
	# The value now, and in green what one more step adds.
	line += 21 if small else 29
	var height := 14 if small else 17
	var now := font.get_string_size(effect, HORIZONTAL_ALIGNMENT_LEFT, -1, height).x
	var more := bold.get_string_size(gain, HORIZONTAL_ALIGNMENT_LEFT, -1, height).x
	var from := (size.x - now - (more + 8 if gain else 0.0)) / 2
	draw_string(font, Vector2(from, line), effect, HORIZONTAL_ALIGNMENT_LEFT, -1, height, FAINT)
	draw_string(bold, Vector2(from + now + 8, line), gain, HORIZONTAL_ALIGNMENT_LEFT, -1, height, GREEN)
	line += 14 if small else 20
	for i in steps:
		var bead := Rect2(size.x / 2 + (i - steps / 2.0) * 26 + 2, line, 22, 6)
		draw_rect(bead, tint if i < owned else Color("ddd0ba"))
	var pill := StyleBoxFlat.new()
	pill.bg_color = GREEN if ready else Color("f0cf7c") if cost == 0 else Color("ded2c0")
	pill.set_corner_radius_all(10)
	var tall := 30.0 if small else 42.0
	var gap := 8.0 if small else 12.0
	var box := Rect2(gap, size.y - tall - gap, size.x - gap * 2, tall)
	draw_style_box(pill, box)
	var word := "ครบแล้ว" if cost == 0 else "ซื้อ  %d" % cost if ready else "%d  ขาดอีก %d" % [cost, short]
	var text := 15 if small else 18
	var wide := bold.get_string_size(word, HORIZONTAL_ALIGNMENT_LEFT, -1, text).x
	var coin := 26.0 if cost else 0.0
	var start := box.get_center().x - (wide + coin) / 2
	if cost:
		Icons.paint(self, &"Gold", Vector2(start + 9, box.get_center().y), text * 1.6)
	draw_string(bold, Vector2(start + coin, box.get_center().y + text * 0.34), word, HORIZONTAL_ALIGNMENT_LEFT, -1, text, Color.WHITE if ready else DARK if cost == 0 else Color("a23425"))
	if key:
		draw_circle(Vector2(20, 20), 12, DARK, true, -1, true)
		draw_string(bold, Vector2(8, 25), key, HORIZONTAL_ALIGNMENT_CENTER, 24, 14, Color.WHITE)
