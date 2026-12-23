extends RefCounted

# The playable generals. A save keeps the number, so new ones go at the end.
enum {GUAN_YU, ZHANG_FEI}
const Dragon = preload("res://scripts/dragon_spirit.gd")
const Quake = preload("res://scripts/quake_spirit.gd")
const CAST: Array[Dictionary] = [
	{
		"name": "กวนอู", "weapon": "ง้าวมังกรเขียว", "style": "ฟันกว้าง คมหนัก",
		"color": Color("2f8a55"), "scene": preload("res://scenes/GuanYu.tscn"), "face": preload("res://assets/interface/guan_yu.png"),
		"ultimate": "มังกรเขียวทะยานฟ้า", "spirit": Dragon, "sound": preload("res://assets/audio/film.ogg"),
		"moves": {&"Attack": "ฟันกวาด", &"ReturnSlash": "ฟันย้อน", &"Cleave": "ผ่าลง", &"Combo": "คอมโบ 3 ฟัน", &"Skill": "ง้าวผ่าธาร"},
		"pads": {&"Attack": "ฟัน", &"Skill": "ผ่าธาร"}, "sharpen": "ลับคมง้าว",
	},
	{
		"name": "เตียวหุย", "weapon": "ทวนอสรพิษ", "style": "แทงไกล กวาดรอบตัว",
		"color": Color("b8402a"), "scene": preload("res://scenes/ZhangFei.tscn"), "face": preload("res://assets/interface/zhang_fei.png"),
		"ultimate": "คำรามสะพานฉางปั่น", "spirit": Quake, "sound": preload("res://assets/audio/film_spear.ogg"),
		"moves": {&"Attack": "แทงพุ่ง", &"ReturnSlash": "กวาดกลับ", &"Cleave": "ทุบลง", &"Combo": "คอมโบ 3 ทวน", &"Skill": "ทวนพายุหมุน"},
		"pads": {&"Attack": "แทง", &"Skill": "พายุหมุน"}, "sharpen": "ลับคมทวน",
	},
]
