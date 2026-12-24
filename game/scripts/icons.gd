extends RefCounted

# One sheet of rendered 3D icons from art/icons.py, in the order they are packed there.
const SHEET := preload("res://assets/interface/icons.png")
const CELL := 192
const COLUMNS := 6
const ORDER: Array[StringName] = [
	&"Attack", &"Skill", &"Guard", &"Dodge", &"Movie", &"Potion",
	&"Blade", &"Armor", &"Pouch", &"Gold", &"สถานะ", &"แผนที่",
	&"ฝึกท่า", &"ตั้งค่า", &"Heart", &"Emotions", &"Salute", &"Victory",
	&"Ready", &"Hit", &"Defeat",
]

# The general who is playing. The pictures that show a face or a weapon differ.
static var who := 0
const OWN: Array[Texture2D] = [null, preload("res://assets/interface/icons_zhang_fei.png"), preload("res://assets/interface/icons_zhao_yun.png")]
const SPEAR_ORDER: Array[StringName] = [
	&"Attack", &"Skill", &"Movie", &"Blade", &"สถานะ",
	&"Salute", &"Victory", &"Ready", &"Hit", &"Defeat",
]
const SPEAR_COLUMNS := 5

static func paint(on: CanvasItem, id: StringName, middle: Vector2, side: float) -> void:
	var sheet := SHEET
	var cell := ORDER.find(id)
	var columns := COLUMNS
	if OWN[who] and id in SPEAR_ORDER:
		sheet = OWN[who]
		cell = SPEAR_ORDER.find(id)
		columns = SPEAR_COLUMNS
	if cell >= 0:
		on.draw_texture_rect_region(sheet, Rect2(middle - Vector2.ONE * side / 2, Vector2.ONE * side), Rect2(cell % columns * CELL, cell / columns * CELL, CELL, CELL))
