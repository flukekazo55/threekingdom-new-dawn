"""Encode a numbered PNG sequence, or verify an existing local video by decoding it."""
import argparse
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).absolute().parents[1] / "skills"))
from manage import ffmpeg, guard, isolate, read, require


def decode(path, count=None):
    require(path.is_file(), "Expected a local video")
    result = subprocess.run([ffmpeg(), "-nostdin", "-v", "error", "-xerror", "-progress", "pipe:1",
                             "-protocol_whitelist", "file", "-i", path, "-map", "0:v:0",
                             "-fps_mode", "passthrough", "-enc_time_base", "demux", "-f", "null", "-"], check=True, text=True, stdout=subprocess.PIPE)
    stats = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
    frames = int(stats["frame"])
    require(frames > 0 and stats["progress"] == "end", "Incomplete video")
    require(count is None or frames == count, "Unexpected frame count")
    print("VERIFIED", path, frames, "frames", stats["out_time"])


def encode(folder, preset):
    require(folder.parent == Path(".ai/tmp"), "Choose a frame folder under .ai/tmp")
    frames = sorted(guard(p) for p in folder.glob("frame-*.png"))
    require(frames and all(p.name == f"frame-{i:04d}.png" for i,p in enumerate(frames,1)),
            "Expected consecutive PNGs from frame-0001.png")
    settings = read(".ai/config/render-presets.json")
    fmt = settings["encode"]
    video = guard(folder / "preview.mp4")
    subprocess.run([ffmpeg(), "-nostdin", "-v", "error", "-n", "-framerate", str(settings[preset]["fps"]),
                    "-start_number", "1", "-i", folder / "frame-%04d.png", "-frames:v", str(len(frames)),
                    "-an", "-c:v", fmt["codec"], "-crf", str(fmt["crf"]), "-pix_fmt", fmt["pixel_format"],
                    "-movflags", "+faststart", video], check=True)
    decode(video, len(frames))


isolate()
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("mode", choices=["check", "encode"])
parser.add_argument("path")
parser.add_argument("--preset", choices=["preview","review"], default="preview")
args = parser.parse_args()
path = guard(args.path)
if args.mode == "encode":
    encode(path, args.preset)
else:
    decode(path)
