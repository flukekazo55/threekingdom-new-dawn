extends HTTPRequest

# One chapter. Everything that is only seen in it lives in assets/<chapter> and is downloaded apart from the game (tools/pack.gd makes
# the file), because Cloudflare Pages takes no file above 25 MiB. Run from the project folder, it is all there already.
# A chapter may use the game's own assets and its own, never those of another chapter: that one may not be here.
# shortcut: packs have fixed names. A page left open across a new release can fetch the newer file; add a version when that bites.
# Give up after this many seconds without a single new byte.
const PATIENCE := 20.0

static var kept := {}
var chapter := ""
var busy := false
var got := 0
var quiet := 0.0

func _init(which: String) -> void:
	chapter = which

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	# The browser has already unpacked what the server squeezed. Unpacking it twice fails.
	accept_gzip = false
	request_completed.connect(_arrived)

func here() -> bool:
	return ResourceLoader.exists("res://assets/%s/%s.glb" % [chapter, chapter])

# Kept for good, so nobody is read from the pack in the middle of a fight.
static func scene(path: String) -> PackedScene:
	if not kept.has(path):
		kept[path] = load(path)
	return kept[path]

func fetch() -> void:
	if busy or here():
		return
	got = 0
	quiet = 0.0
	busy = request(JavaScriptBridge.eval("new URL('%s.pck', location.href).href" % chapter, true)) == OK

# Browsers often keep the full size to themselves.
func progress() -> String:
	return "%d%%" % mini(100, 100 * got / get_body_size()) if get_body_size() > 0 else "%.1f MB" % (got / 1e6)

func _process(delta: float) -> void:
	if not busy:
		return
	quiet += delta
	if get_downloaded_bytes() != got:
		got = get_downloaded_bytes()
		quiet = 0.0
	if quiet > PATIENCE:
		cancel_request()
		busy = false

func _arrived(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	busy = false
	if result != RESULT_SUCCESS or code != 200:
		return
	# In the browser this folder is memory. user:// would be copied into the storage that holds the save.
	var path := OS.get_temp_dir().path_join(chapter + ".pck")
	var file := FileAccess.open(path, FileAccess.WRITE)
	if not file:
		return
	file.store_buffer(body)
	file.close()
	ProjectSettings.load_resource_pack(path, false)
