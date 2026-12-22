"""Run the local preview with one stable browser origin for the campaign save."""
import functools
import http.server
from pathlib import Path
import webbrowser

root = Path(__file__).resolve().parents[1] / "Saved/Preview"
if not all((root / name).is_file() for name in ("game.wasm", "index.html", "heroes.json")):
    raise SystemExit("Build the preview first. See README.md.")

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
try:
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 4173), handler)
except OSError as exc:
    raise SystemExit(f"Cannot start the preview on port 4173. Close the other server and retry. {exc}")
with server:
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"{url}   Stop with Ctrl+C", flush=True)
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
