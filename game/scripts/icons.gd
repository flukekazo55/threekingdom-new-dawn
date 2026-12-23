extends RefCounted

# One sheet of rendered 3D icons from art/icons.py, in the order they are packed there.
const SHEET := preload("res://assets/interface/icons.png")
const CELL := 192
const COLUMNS := 6
const ORDER: Array[StringName] = [
	&"Attack", &"Skill", &"Guard", &"Dodge", &"Movie", &"Potion",
	&"Blade", &"Armor", &"Pouch", &"Gold", &"สถานะ", &"แผนที่",
	&"ฝึกง้าว", &"ตั้งค่า", &"Heart", &"Emotions", &"Salute", &"Victory",
	&"Ready", &"Hit", &"Defeat",
]

static func paint(on: CanvasItem, id: StringName, middle: Vector2, side: float) -> void:
	var cell := ORDER.find(id)
	if cell >= 0:
		on.draw_texture_rect_region(SHEET, Rect2(middle - Vector2.ONE * side / 2, Vector2.ONE * side), Rect2(cell % COLUMNS * CELL, cell / COLUMNS * CELL, CELL, CELL))
