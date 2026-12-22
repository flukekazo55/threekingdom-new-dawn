"""Check all authored poses or render a named action to a fresh local directory."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).absolute().parents[1] / "skills"))
from manage import guard, isolate, ROOT

isolate()
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--render", metavar="ACTION")
parser.add_argument("--preset", choices=["preview", "review"], default="preview")
args = parser.parse_args()
cmd = ["blender", "-b", "--factory-startup", "--disable-autoexec",
       guard("art/guan_yu.blend"), "--python-exit-code", "1", "-P"]
if args.render:
    out = Path(tempfile.mkdtemp(prefix="frames-")).relative_to(ROOT)
    guard(".ai/config/render-presets.json")
    cmd += [guard("tools/blender/render.py"), "--", args.render, args.preset, out]
    print("Frames", out, flush=True)
else:
    cmd.append(guard("art/check_poses.py"))
subprocess.run(cmd, check=True)
