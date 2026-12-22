"""Prepare local copies for Unreal Interchange and GLTFLoader. Preserve weapons and skin."""
import csv
import json
from pathlib import Path
import struct

root = Path(__file__).resolve().parents[1]
out = root / "Saved/Preview"
out.mkdir(parents=True, exist_ok=True)
roster = {
    "LiuBei": ("liu-bei", {"sword_L", "sword_R", "phoenix_cross"}),
    "GuanYu": ("guan-yu", {"pole", "wrist_L", "wrist_R", "dragon_head"}),
    "ZhangFei": ("zhang-fei", {"pole", "wrist_L", "wrist_R", "imugi_head"}),
}

with (root / "Content/Data/Heroes.csv").open() as source:
    rows = list(csv.DictReader(source))
    by_id = {row["Name"]: row for row in rows}
    if len(rows) != len(roster) or by_id.keys() != roster.keys():
        raise ValueError("Unknown, missing or duplicate hero ID in Heroes.csv")
    stats = [[float(by_id[key][field]) for field in ("MaxHp", "Cooldown", "Damage", "Stagger", "Range",
                                                             "SecondaryCooldown", "SpecialDamage", "UltimateDamage")]
             for key in roster]
    if not all(0 < value < float("inf") for row in stats for value in row):
        raise ValueError("Invalid hero stats")
    (out / "heroes.json").write_text(json.dumps(stats))

for name, bones in roster.values():
    path = root / f"Art/Heroes/char-{name}.glb"
    raw = path.read_bytes()
    magic, version, size, length, kind = struct.unpack_from("<4sIII4s", raw)
    if (magic, version, size, kind) != (b"glTF", 2, len(raw), b"JSON"):
        raise ValueError(f"Bad GLB header in {path}")
    model = json.loads(raw[20:20 + length])
    clips = {clip["name"] for clip in model["animations"]}
    joints = {model["nodes"][i]["name"] for i in model["skins"][0]["joints"]}
    if not {"Idle", "Run", "Attack"} <= clips or not bones <= joints:
        raise ValueError(f"Missing clips or grip joints in {path}")
    parts = model["meshes"][0]["primitives"]
    if len(model["meshes"]) != 1 or [p["material"] for p in parts] != [0, 1, 2]:
        raise ValueError(f"Review body, face and special effect layout in {path}")
    # These three exports use a dedicated third primitive for the old projectile.
    # Keep both the body (including handheld weapons) and the face unchanged.
    parts.pop()
    block = json.dumps(model, separators=(",", ":")).encode()
    block += b" " * (-len(block) % 4)
    binary = raw[20 + length:]
    header = struct.pack("<4sIII4s", magic, version, 20 + len(block) + len(binary), len(block), kind)
    (out / path.name).write_bytes(header + block + binary)
    print(name, len(joints), "joints,", sorted(clips), "body + face")
