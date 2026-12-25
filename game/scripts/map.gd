extends Control

const World = preload("res://scripts/world.gd")
const GOLD := Color("ffda85")
const INK := Color("112f34")
var area := World.VILLAGE
var goal := Vector2.ZERO
var marker := Vector2.ZERO
var yaw := 0.0
var foes: Array[Vector2] = []

func sync(place: int, point: Vector3, angle: float, target: Vector3) -> void:
	var next := Vector2(point.x, point.z)
	var star := Vector2(target.x, target.z)
	if area != place or next != marker or yaw != angle or goal != star:
		area = place
		goal = star
		marker = next
		yaw = angle
		queue_redraw()

func _draw() -> void:
	var radius := minf(size.x, size.y) / 2
	var center := size * 0.5
	var unit := (radius - 6) / 17.5
	draw_circle(center, radius, INK, true, -1, true)
	draw_circle(center, radius - 3, GOLD, false, 1.6, true)
	draw_circle(center, radius - 6, [Color("61855b"), Color("9b8647"), Color("7d5a4a"), Color("6f6a66"), Color("7a5236")][area], true, -1, true)
	draw_line(center - Vector2.UP * unit * 10, center + Vector2.UP * unit * 10, Color("e6c797"), 4 * unit)
	if area == World.VILLAGE:
		for home: Vector2 in [Vector2(-6.34, -2.28), Vector2(-9.18, 5.68), Vector2(9.44, -5.65)]:
			draw_rect(Rect2(center + (home - Vector2(2.5, 1.9)) * unit, Vector2(5, 3.8) * unit), Color("ab4936"))
		for stall: Vector3 in World.Street.STALLS:
			var stall_center := center + Vector2(stall.x, stall.z) * unit
			draw_rect(Rect2(stall_center - Vector2(1.1, 0.5) * unit, Vector2(2.2, 1) * unit), Color("ffab48"))
		var npc := center + Vector2(World.KEEPER.x, World.KEEPER.z) * unit
		draw_circle(npc, 5, INK)
		draw_circle(npc, 3.6, GOLD)
	elif area == World.FIELD:
		draw_circle(center + Vector2(World.CART.x, World.CART.z) * unit, 4.6, Color("483679"))
	else:
		for fire: Vector3 in {World.CAMP: World.FIRES, World.PASS: World.TORCHES, World.RIVER: World.BRAZIERS}[area]:
			draw_circle(center + Vector2(fire.x, fire.z) * unit, 2.6, Color("ffb04a"))
	for way: int in World.ROADS[area]:
		var gate := center + Vector2.DOWN * World.GATE_Z * way * unit
		draw_line(gate - Vector2.RIGHT * 2.1 * unit, gate + Vector2.RIGHT * 2.1 * unit, Color("fff4ce"), 5)
		for side: int in [-1, 1]:
			var post := gate + Vector2.RIGHT * 1.45 * side * unit
			draw_line(post, post + Vector2.DOWN * 6, Color("fff4ce"), 2)
	var star := PackedVector2Array()
	for i in 10:
		star.append(center + goal * unit + Vector2.UP.rotated(i * PI / 5) * (8.5 if i % 2 == 0 else 3.8))
	draw_colored_polygon(star, GOLD)
	star.append(star[0])
	draw_polyline(star, INK, 1.4, true)
	for foe in foes:
		draw_circle(center + foe * unit, 4.2, INK)
		draw_circle(center + foe * unit, 3.2, Color("ff5a44"))
	var player := center + marker * unit
	var arrow := PackedVector2Array()
	for v: Vector2 in [Vector2(0, -10), Vector2(7, 7), Vector2(0, 4), Vector2(-7, 7)]:
		arrow.append(player + v.rotated(-yaw))
	draw_colored_polygon(arrow, Color("8bfff7"))
	arrow.append(arrow[0])
	draw_polyline(arrow, INK, 1.5, true)
	draw_string(get_theme_default_font(), Vector2(center.x - 5, 19), "N", HORIZONTAL_ALIGNMENT_CENTER, 10, 13, GOLD)
