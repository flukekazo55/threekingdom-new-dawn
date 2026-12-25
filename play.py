"""Build the Godot Web preset if needed and serve only the local Web export."""
import argparse
import errno
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import subprocess
import webbrowser

ROOT = Path(__file__).resolve().parent
GAME = ROOT / "game"
WEB = ROOT / "build" / "web"
CHAPTERS = ("hulao", "chibi")


def build():
    godot = os.environ.get("GODOT") or shutil.which("godot4") or shutil.which("godot")
    if not godot:
        for app in [ROOT / "Saved/Godot/Godot.app", Path("/Applications/Godot.app")]:
            executable = app / "Contents/MacOS/Godot"
            if executable.is_file():
                godot = str(executable)
                break
    if not godot:
        raise SystemExit("ต้องใช้ Godot 4 Standard และ Web Templates เพื่อสร้างเกมครั้งแรก ดู README.md")
    WEB.mkdir(parents=True, exist_ok=True)
    command = [godot, "--headless", "--path", str(GAME)]
    subprocess.run([*command, "--import"], check=True)
    subprocess.run([*command, "--export-release", "Web", str(WEB / "index.html")], check=True)
    # These chapters are downloaded by the game itself, when somebody travels there.
    for chapter in CHAPTERS:
        subprocess.run([*command, "--script", str(ROOT / "tools/pack.gd"), "--", chapter, str(WEB / f"{chapter}.pck")], check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", action="store_true", help="export and exit")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if args.build or not all((WEB / name).is_file() for name in ["index.html", "index.js", "index.wasm", "index.pck", *(f"{chapter}.pck" for chapter in CHAPTERS)]):
        build()
    if args.build:
        return
    handler = partial(SimpleHTTPRequestHandler, directory=str(WEB))
    try:
        server = ThreadingHTTPServer(("127.0.0.1", 8000), handler)
    except OSError as error:
        if error.errno != errno.EADDRINUSE:
            raise SystemExit(f"เปิดเกมในเครื่องไม่ได้ ({error})") from error
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    with server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(f"{url}   กด Ctrl+C เพื่อปิด", flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
