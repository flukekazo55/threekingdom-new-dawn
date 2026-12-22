extends RefCounted

# One automatic save slot. A damaged file is set aside, and a file from a newer game is never touched.
const VERSION := 1
const MAX_NUMBER := 9999999
enum {NONE, LOADED, RESTORED, BROKEN, NEWER}

# Tests point this somewhere else, so a real save is never at risk.
static var path := "user://save.json"
var frozen := false
var status := NONE

func read() -> Dictionary:
	var main := _parse(path)
	var spare := _parse(path + ".bak")
	if main.get("newer", false) or (main.is_empty() and spare.get("newer", false)):
		frozen = true
		status = NEWER
		return {}
	if not main.is_empty():
		status = LOADED
		return main
	var damaged := FileAccess.file_exists(path)
	if damaged:
		DirAccess.copy_absolute(path, path + ".broken")
	if not spare.is_empty():
		status = RESTORED if damaged else LOADED
		return spare
	status = BROKEN if damaged else NONE
	return {}

# The old file stays complete until the new one is, and survives as the backup.
func write(data: Dictionary) -> bool:
	if frozen:
		return false
	data["schema_version"] = VERSION
	var file := FileAccess.open(path + ".new", FileAccess.WRITE)
	if not file:
		return false
	var stored := file.store_string(JSON.stringify(data, "\t"))
	file.close()
	if not stored or _parse(path + ".new").is_empty():
		return false
	# A damaged file must not replace a good backup.
	if not _parse(path).is_empty() and DirAccess.rename_absolute(path, path + ".bak") != OK:
		return false
	return DirAccess.rename_absolute(path + ".new", path) == OK

func _parse(file: String) -> Dictionary:
	if not FileAccess.file_exists(file):
		return {}
	var reader := JSON.new()
	if reader.parse(FileAccess.get_file_as_string(file)) != OK or not reader.data is Dictionary:
		return {}
	var data: Dictionary = reader.data
	var version: Variant = data.get("schema_version")
	if not version is float or version < 1:
		return {}
	return {"newer": true} if version > VERSION else data

static func whole(data: Dictionary, key: String, low: int, high: int) -> int:
	var value: Variant = data.get(key)
	return clampi(int(value), low, high) if value is float and is_finite(value) else low
