extends Node

# Music, ambience and effects from art/score.py and art/effects.py. The browser plays whole files by itself, so slow
# frames never crackle, but it applies no bus effects: rooms and loudness are baked into the files.
const FOLDER := "res://assets/audio/"
# How many recordings each effect has.
const TAKES := {
	"swing1": 4, "swing2": 3, "foe_swing": 3, "roll": 2, "hit1": 5, "hit2": 4, "block": 5, "hurt": 4, "foe_hurt": 5, "foe_die": 3,
	"boss_hurt": 3, "roar": 2, "neigh": 2, "gallop": 2, "arrow": 3, "thunder": 3, "fire": 2, "heal": 1, "coin": 2, "forge": 1, "click": 1, "page": 2,
	"step_stone": 6, "step_grass": 6, "step_wood": 6,
}
const STINGS := ["win", "lose", "alert"]
const LOOPS := ["music_village", "music_field", "music_camp", "music_battle", "music_boss", "amb_village", "amb_field", "amb_camp"]
# These arrive with the pack of their chapter.
const FAR := {"hulao": ["music_hulao", "music_lubu"], "chibi": ["music_chibi", "music_liao", "amb_river"]}
# Room is left for a heavy cut, a shout and the music at once: nothing here catches a mix that is too loud.
const EFFECTS := 0.7
const MUSIC := 0.6
const AMBIENCE := 0.7
const FADE_IN := 0.9
const FADE_OUT := 1.3

var players: Dictionary[String, AudioStreamPlayer] = {}
var loops := LOOPS.duplicate()
var last: Dictionary[String, int] = {}
var struck: Dictionary[String, int] = {}
# The loading cover visits every area, and nothing should start for that.
var asleep := false
# What should be heard now. _process moves every loop towards it, so any change at any moment stays smooth.
var track := ""
var place := ""
# The player's own levels. The air of a place counts as an effect.
var music := 1.0
var effects := 1.0
# Seconds without music, while a sting has the stage.
var hush := 0.0
# The film brings its own score.
var film := false
var on := true:
	set(value):
		on = value
		_mute()
var away := false
var watcher: JavaScriptObject

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	for effect: String in TAKES:
		for take: int in TAKES[effect]:
			_add("%s_%d" % [effect, take + 1], 3)
	for sting: String in STINGS:
		_add(sting, 1)
	for loop: String in LOOPS:
		_loop(loop)
	if OS.has_feature("web"):
		# The browser stops the game in a hidden tab or a locked phone, but not its music.
		watcher = JavaScriptBridge.create_callback(func(_event: Array) -> void:
			away = JavaScriptBridge.eval("document.hidden", true)
			_mute())
		JavaScriptBridge.get_interface("document").addEventListener("visibilitychange", watcher)

func _loop(file: String, folder := FOLDER) -> void:
	var player := _add(file, 1, folder)
	player.stream.loop = true
	player.volume_linear = 0

func learn(chapter: String) -> void:
	for file: String in FAR[chapter]:
		if file in loops:
			continue
		_loop(file, "res://assets/%s/" % chapter)
		loops.append(file)

func _add(file: String, voices: int, folder := FOLDER) -> AudioStreamPlayer:
	var player := AudioStreamPlayer.new()
	player.stream = load(folder + file + ".ogg")
	player.max_polyphony = voices
	player.volume_linear = EFFECTS
	add_child(player)
	players[file] = player
	return player

func _mute() -> void:
	AudioServer.set_bus_mute(0, away or not on)

# Unpacking a minute of music stops the game for a moment, so all of it happens behind the loading cover.
func wake() -> void:
	if OS.has_feature("web"):
		for player: AudioStreamPlayer in players.values():
			if player.has_meta("ready"):
				continue
			player.set_meta("ready", true)
			AudioServer.register_stream_as_sample(player.stream)
			if player.stream.get_length() > 10:
				await get_tree().process_frame
	asleep = false

# Never the same recording twice in a row.
func play(effect: String, pitch := 1.0) -> void:
	# One cut through three men is one blow, not three times the loudness.
	if asleep or Time.get_ticks_msec() - struck.get(effect, -100) < 45:
		return
	struck[effect] = Time.get_ticks_msec()
	var file := effect
	if TAKES.has(effect):
		var count: int = TAKES[effect]
		var take := randi_range(1, count)
		if count > 1 and take == last.get(effect, 0):
			take = take % count + 1
		last[effect] = take
		file = "%s_%d" % [effect, take]
		pitch *= randf_range(0.95, 1.05)
		players[file].volume_linear = EFFECTS * effects
	else:
		players[file].volume_linear = EFFECTS * music
		hush = maxf(hush, players[file].stream.get_length() - 0.8)
	players[file].pitch_scale = pitch
	players[file].play()

func enter(area: String) -> void:
	if asleep:
		return
	track = area
	place = "amb_" + {"hulao": "camp", "chibi": "river"}.get(area, area)
	hush = 0
	for sting: String in STINGS:
		players[sting].stop()

func _process(delta: float) -> void:
	hush = maxf(0.0, hush - delta)
	for file: String in loops:
		var goal := 0.0
		if not film and file == place:
			goal = AMBIENCE * effects
		elif not film and hush == 0 and file == "music_" + track:
			goal = MUSIC * music * (0.5 if get_tree().paused else 1.0)
		var player := players[file]
		if goal > 0 and not player.playing:
			player.play()
		var pace := delta / (FADE_IN if goal > player.volume_linear else FADE_OUT)
		player.volume_linear = move_toward(player.volume_linear, goal, pace)
		if goal == 0 and player.volume_linear == 0 and player.playing:
			player.stop()
