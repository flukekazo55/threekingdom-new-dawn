extends Node

# Short effects from art/effects.py. One player per file, a few overlapping voices each.
const FOLDER := "res://assets/audio/"
const FILES := ["swing1", "swing2", "hit1", "hit2", "block", "hurt", "arrow", "step_stone", "step_grass", "alert", "win", "lose",
	"thunder", "roar", "fire", "heal"]
var players: Dictionary[String, AudioStreamPlayer] = {}

func _ready() -> void:
	for file: String in FILES:
		var player := AudioStreamPlayer.new()
		player.stream = load(FOLDER + file + ".wav")
		player.max_polyphony = 3
		add_child(player)
		players[file] = player

func play(file: String, pitch := 1.0) -> void:
	players[file].pitch_scale = pitch * randf_range(0.94, 1.06)
	players[file].play()
