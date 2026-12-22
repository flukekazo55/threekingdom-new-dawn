"""Test offline routing and ownership protection in a disposable, in-repo fixture."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
from manage import AGENTS, CLAUDE, LOCK, OWNED, ROOT, isolate, read, route

isolate()
lock = read(LOCK)
for request, expected in [
    ("ปรับโมเดลกวนอูให้แขนยาวขึ้น", "art-director character-modeling skeleton-rigging material-texturing visual-qa"),
    ("ทำท่าเดินให้เป็นธรรมชาติ", "natural-movement skeleton-rigging joint-deformation ik-fk-controller locomotion secondary-motion"),
    ("แก้คอมโบฟันง้าว", "combat-animation weapon-animation game-feel combat-vfx"),
    ("ออกแบบเมืองโบราณ", "world-building level-design ancient-chinese-city terrain-nature living-world cinematic-lighting"),
    ("ทำวิดีโอคัตซีน", "cinematic-director action-choreography ultimate-animation cinematic-lighting animation-video-production visual-qa"),
]:
    actual = set(route(request, lock))
    assert {"tk-" + n for n in expected.split()} <= actual and len(actual) < 12, (request, actual)
assert route("แก้ท่าเดินกวนอู", lock)[0] == "tk-natural-movement"
assert "blender-camera-framing" in route("cinematic video", lock)
assert "blender-rendering" in route("cinematic video", lock)
assert route("Three.js animation", lock) == ["threejs-scene", "threejs-web", "threejs-animation"]
assert route("แก้เอกสารทั่วไป", lock) == []
assert route("ใช้ $tk-weapon-animation เพื่อปรับง้าว", lock) == ["tk-weapon-animation"]
print("VERIFIED routing")

with tempfile.TemporaryDirectory(prefix="manager-") as work:
    fixture = Path(work) / ROOT.name
    fixture.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=fixture, check=True)

    def command(*args, fail=False):
        result = subprocess.run([sys.executable, "-B", "tools/skills/manage.py", *args],
                                cwd=fixture, text=True, capture_output=True)
        assert bool(result.returncode) == fail, result.stderr
        return result

    for path in [LOCK, OWNED, Path("game/project.godot"), Path("PROMPT-new.md"), Path("tools/skills/manage.py")]:
        (fixture / path).parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(path, fixture / path)
    for path in lock["files"]:
        (fixture / path).parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(path, fixture / path)
    (fixture / CLAUDE).mkdir(parents=True)
    for name in lock["skills"]:
        (fixture / CLAUDE / name).symlink_to("../../.agents/skills/" + name)
    custom = fixture / CLAUDE / "tk-art-director"
    custom.unlink()
    custom.mkdir()
    (custom / "local.md").write_text("keep")
    assert "protected directory" in command("sync", fail=True).stderr
    edited = fixture / AGENTS / "tk-natural-movement/SKILL.md"
    edited.write_text("user edits")
    unrelated = edited.parent / "notes.md"
    unrelated.write_text("notes")
    normal = fixture / AGENTS / "tk-character-modeling/SKILL.md"
    command("uninstall", "--dry-run")
    assert normal.exists()
    command("uninstall")
    assert not normal.exists() and not (fixture / CLAUDE / "tk-character-modeling").is_symlink()
    assert edited.read_text() == "user edits" and unrelated.read_text() == "notes"
    assert (custom / "local.md").read_text() == "keep"
    (fixture / ".ai/venv").symlink_to("../..")
    assert "refusing link" in command("list", fail=True).stderr
    print("VERIFIED dry run, uninstall, user edits, custom directories and escaping link refusal")
