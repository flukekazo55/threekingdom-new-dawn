extends "res://scripts/action_button.gd"

# One general to play as: portrait, name, weapon and fighting style. The whole card is the button.
const DARK := Color("3a2a20")
const FAINT := Color("80695a")

var who := {}
var chosen := false
var bold: Font

func _has_point(point: Vector2) -> bool:
	return Rect2(Vector2.ZERO, size).has_point(point)

func _draw() -> void:
	var font := get_theme_default_font()
	var small := size.y < 260
	var body := StyleBoxFlat.new()
	body.bg_color = Color("fff6df") if is_hovered() or chosen else Color.WHITE
	body.set_corner_radius_all(14)
	body.set_border_width_all(4 if chosen else 2)
	body.border_color = who.color if chosen else Color("e0a93a") if is_hovered() else Color("e2d3b8")
	draw_style_box(body, Rect2(Vector2.ZERO, size))
	var foot := 92.0 if small else 138.0
	var frame := Rect2(8, 8, size.x - 16, size.y - foot - 8)
	var back := StyleBoxFlat.new()
	back.bg_color = Color(who.color, 0.24)
	back.set_corner_radius_all(9)
	draw_style_box(back, frame)
	var side := minf(frame.size.x, frame.size.y)
	draw_texture_rect(who.face, Rect2(frame.get_center() - Vector2.ONE * side / 2, Vector2.ONE * side), false)
	var line := size.y - foot + (17 if small else 26)
	draw_string(bold, Vector2(0, line), who.name, HORIZONTAL_ALIGNMENT_CENTER, size.x, 19 if small else 25, who.color.darkened(0.15))
	for words: String in [who.weapon, who.style]:
		line += 17 if small else 24
		draw_string(font, Vector2(0, line), words, HORIZONTAL_ALIGNMENT_CENTER, size.x, 13 if small else 16, DARK if words == who.weapon else FAINT)
	var pill := StyleBoxFlat.new()
	pill.bg_color = who.color if not chosen else Color("ded2c0")
	pill.set_corner_radius_all(9)
	var tall := 26.0 if small else 38.0
	var box := Rect2(10, size.y - tall - 9, size.x - 20, tall)
	draw_style_box(pill, box)
	draw_string(bold, Vector2(box.position.x, box.get_center().y + (5 if small else 6)), "กำลังเล่นอยู่" if chosen else "เลือก" + who.name, HORIZONTAL_ALIGNMENT_CENTER, box.size.x, 14 if small else 18, DARK if chosen else Color.WHITE)
