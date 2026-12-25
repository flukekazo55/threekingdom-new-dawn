extends SceneTree

# Packs assets/CHAPTER for the download in game/scripts/pack.gd: every import note with the files it points to, and nothing else.
# godot --headless --path game --script ../tools/pack.gd -- CHAPTER OUTPUT

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := "res://assets/%s/" % args[0]
	var packer := PCKPacker.new()
	var failed := packer.pck_start(args[1]) != OK
	var count := 0
	for note in DirAccess.get_files_at(folder):
		if not note.ends_with(".import"):
			continue
		var config := ConfigFile.new()
		failed = config.load(folder + note) != OK or packer.add_file(folder + note, folder + note) != OK or failed
		for made: String in config.get_value("deps", "dest_files", []):
			failed = packer.add_file(made, made) != OK or failed
			count += 1
	failed = packer.flush() != OK or count == 0 or failed
	print("%s: %d files packed" % [args[0], count])
	quit(1 if failed else 0)
