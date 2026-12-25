"""Package the existing single-threaded Godot Web export for Pages Direct Upload."""
import gzip
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

BUILD = Path(__file__).resolve().parents[1] / "build"
WEB = BUILD / "web"
ARCHIVE = BUILD / "ThreeKingdoms-Cloudflare-Pages.zip"
LIMIT = 25 * 1024 * 1024
STATIC = (
    "index.html", "index.pck", "hulao.pck", "chibi.pck", "index.png", "index.icon.png",
    "index.apple-touch-icon.png", "index.audio.worklet.js",
    "index.audio.position.worklet.js",
)

# Only change Godot's preloader in the upload copy. Keep the original size for
# progress reporting and give instantiateStreaming a real WebAssembly response.
FETCH = "return fetch(file).then(function (response) {"
PAGES_FETCH = """const wasm = file === 'index.wasm';
        return fetch(wasm ? 'index.wasm.bin' : file).then(function (response) {
            if (wasm && response.ok) {
                if (typeof DecompressionStream === 'undefined') {
                    throw new Error('กรุณาอัปเดตเบราว์เซอร์เพื่อโหลดเกม (ต้องรองรับ DecompressionStream)');
                }
                const stream = response.body.pipeThrough(new DecompressionStream('gzip'));
                response = new Response(stream, { headers: { 'Content-Type': 'application/wasm' } });
            }"""


def package():
    files = {name: (WEB / name).read_bytes() for name in STATIC}
    loader = (WEB / "index.js").read_text(encoding="utf-8")
    if loader.count(FETCH) != 1 or b'"executable":"index"' not in files["index.html"]:
        raise SystemExit("รูปแบบตัวโหลด Godot เปลี่ยนไป กรุณาตรวจ Web preset และ loadFetch")
    files["index.js"] = loader.replace(FETCH, PAGES_FETCH).encode()
    files["index.wasm.bin"] = gzip.compress((WEB / "index.wasm").read_bytes(), mtime=0)
    files["404.html"] = '<meta charset="utf-8"><a href="/">กลับเข้าเกม</a>'.encode()
    for name, data in files.items():
        if not 0 < len(data) <= LIMIT:
            raise SystemExit(f"{name} ต้องมีข้อมูลและขนาดไม่เกิน 25 MiB")
    with ZipFile(ARCHIVE, "w") as archive:
        for name, data in files.items():
            method = ZIP_STORED if name.endswith(".bin") else ZIP_DEFLATED
            archive.writestr(ZipInfo(name), data, compress_type=method)
    print(f"{ARCHIVE} ({ARCHIVE.stat().st_size:,} bytes)")


if __name__ == "__main__":
    try:
        package()
    except FileNotFoundError as error:
        raise SystemExit(f"ไม่พบ {error.filename} ให้รัน python3 play.py --build ก่อน") from error
