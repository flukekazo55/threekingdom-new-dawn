"""Project-only skill manager. Uses the standard library except for YAML checks."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).absolute().parents[2]
LOCK = Path(".ai/manifests/skills-lock.json")
OWNED = Path(".ai/logs/owned.json")
AGENTS = Path(".agents/skills")
CLAUDE = Path(".claude/skills")
VENV = Path(".ai/venv/bin/python3")
SOURCES = {"blender-skills": "EL4CTEO", "threejs-skills": "cesartevisual"}
NAME = re.compile("[a-z0-9]+(?:-[a-z0-9]+)*")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def guard(path, leaf=False):
    """Reject links before descending. Only Claude link entries may be leaves."""
    p = Path(path)
    require(not p.is_absolute() and ".." not in p.parts, f"unsafe path {p}")
    here = ROOT
    for part in (p.parent if leaf else p).parts:
        here /= part
        require(not here.is_symlink(), f"refusing link {here}")
    return p


def read(path):
    return json.loads(guard(path).read_text(encoding="utf-8"))


def put(path, data):
    p = guard(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(data, bytes):
        data = (json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()
    if p.exists() and p.read_bytes() == data:
        return
    with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as f:
        f.write(data)
    os.replace(f.name, p)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def run(*cmd, **kw):
    return subprocess.check_output(cmd, text=True, **kw).strip()


def isolate():
    require(not Path(__file__).is_symlink(), "run the project script directly")
    root = run("git", "rev-parse", "--show-toplevel")
    require(Path(root) == ROOT == ROOT.resolve() and ROOT.name == "threekingdom-new-dawn",
            "run inside the Three Kingdom New Dawn repository")
    os.chdir(ROOT)
    require('config/name="Three Kingdoms Endless War"' in guard("game/project.godot").read_text()
            and guard("PROMPT-new.md").is_file(), "wrong project")
    for key in list(os.environ):
        if key.startswith(("GIT_", "PIP_", "PYTHONPATH", "PYTHONHOME", "BLENDER_USER_")):
            del os.environ[key]
    for area in (".ai", ".agents/skills", "tools/skills"):
        guard(area)
        for base, dirs, names in os.walk(area):
            for entry in dirs + names:
                path = Path(base) / entry
                require(not path.is_symlink(), f"refusing link {path}")
    for key, sub in dict(HOME="tmp/home", TMPDIR="tmp", TMP="tmp", TEMP="tmp",
                         XDG_CACHE_HOME="cache", XDG_DATA_HOME="tmp/data", XDG_CONFIG_HOME="tmp/config",
                         PIP_CACHE_DIR="cache/pip", BLENDER_USER_RESOURCES="tmp/blender",
                         BLENDER_USER_CONFIG="tmp/blender/config", BLENDER_USER_SCRIPTS="tmp/blender/scripts",
                         BLENDER_USER_DATAFILES="tmp/blender/datafiles", CODEX_HOME="tmp/codex",
                         CLAUDE_CONFIG_DIR="tmp/claude", UV_CACHE_DIR="cache/uv").items():
        path = guard(Path(".ai") / sub)
        path.mkdir(parents=True, exist_ok=True)
        os.environ[key] = str(ROOT / path)
    os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0",
                      PIP_CONFIG_FILE=os.devnull, PIP_DISABLE_PIP_VERSION_CHECK="1",
                      PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1")
    tempfile.tempdir = os.environ["TMPDIR"]
    for p in [LOCK, OWNED, AGENTS, CLAUDE, VENV, ".ai/tools/bin", ".ai/vendor", "tools/skills/custom"]:
        guard(p)


def files(folder):
    for base, dirs, names in os.walk(guard(folder)):
        for name in sorted(dirs + names):
            p = guard(Path(base) / name)
            if name in names:
                require(p.is_file(), f"unexpected file type {p}")
                yield p


def dependencies():
    config = read(".ai/config/dependencies.json")
    if not VENV.exists():
        require(not Path(".ai/venv").exists(), "incomplete venv, preserve it and inspect first")
        interpreter = sys.executable
        # Apple framework Python requires a link to an external executable.
        if sys.platform == "darwin" and ("Xcode" in interpreter or "CommandLineTools" in interpreter or interpreter == "/usr/bin/python3"):
            candidates = sorted((REAL_HOME / ".local/share/uv/python").glob("cpython-*-macos-*-none/bin/python3.*"))
            matches = [p for p in candidates if re.fullmatch(r"python3\.\d+", p.name) and not p.is_symlink()
                       and not p.parents[1].is_symlink()]
            require(matches, "use an existing standalone Python with --copies support")
            interpreter = str(matches[-1])
        subprocess.run([interpreter, "-m", "venv", "--copies", ".ai/venv"], check=True)
    list(files(".ai/venv"))
    require(run(VENV, "-I", "-c", "import sys; print(sys.prefix)") == str(ROOT / ".ai/venv"), "invalid venv")
    installed = {a["name"]: a["version"] for a in json.loads(run(VENV, "-m", "pip", "list", "--format=json"))}
    pins = config["packages"]
    if any(installed.get(k) != v for k, v in pins.items()):
        arm = sys.platform == "darwin" and platform.machine() == "arm64" and run(VENV, "-c",
            "import sys;print(sys.version_info[:2])") == "(3, 14)"
        req = []
        for name, version in pins.items():
            line = f"{name}=={version}"
            if arm:
                line += " --hash=sha256:" + config["macos_arm64_cp314_sha256"][name]
            req.append(line)
        with tempfile.NamedTemporaryFile(mode="w") as spec:
            spec.write("\n".join(req) + "\n")
            spec.flush()
            subprocess.run([VENV, "-m", "pip", "install", "--require-virtualenv", "--only-binary=:all:",
                            "--no-deps", "-r", spec.name], check=True)
    for sub in ["tools/bin", "logs", "vendor", "manifests"]:
        guard(".ai/" + sub).mkdir(parents=True, exist_ok=True)


def upstream(key, pin, update):
    url = f"https://github.com/{SOURCES[key]}/{key}.git"
    base = guard(Path(".ai/vendor") / key)
    git = ["git", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false"]
    if not base.exists():
        subprocess.run(git + ["clone", "--depth=1", "--no-checkout", url, base], check=True)
        new = True
    else:
        new = False
    git += ["-C", base]
    require(guard(base / ".git").is_dir(), f"not a standalone checkout {base}")
    list(files(base))
    require(run(*git, "remote", "get-url", "origin") == url, f"wrong origin {base}")
    if not new:
        require(not run(*git, "status", "--porcelain", "--ignored"), f"dirty vendor {base}")
    head = run(*git, "rev-parse", "HEAD")
    target = head if not pin or update else pin["commit"]
    require(re.fullmatch("[0-9a-f]{40}", target), "invalid upstream revision")
    if update or target != head:
        run(*git, "fetch", "--depth=1", "--no-tags", url, "HEAD" if update else target)
        target = run(*git, "rev-parse", "FETCH_HEAD")
    require(re.fullmatch("[0-9a-f]{40}", target), "invalid upstream revision")
    tree = run(*git, "ls-tree", "-r", target)
    require(all(row.startswith(("100644 ", "100755 ")) for row in tree.splitlines()), "vendor link or submodule")
    if new or target != head:
        run(*git, "checkout", "--detach", target)
    require(run(*git, "rev-parse", "HEAD") == target, "wrong checkout")
    return base, {"origin": url, "commit": target}


def sources(lock, update):
    desired, revisions = {}, {}
    for key in SOURCES:
        base, revisions[key] = upstream(key, lock.get("sources", {}).get(key), update)
        for f in files(base / "skills"):
            rel = f.relative_to(base / "skills")
            require(NAME.fullmatch(rel.parts[0]) and rel.parts[0].startswith(key.split("-")[0] + "-"),
                    f"unexpected skill path {rel}")
            desired[AGENTS / rel] = f.read_bytes()
        desired[AGENTS / (key + ".LICENSE")] = guard(base / "LICENSE").read_bytes()
    for p in files("tools/skills/custom"):
        if p.suffix == ".md":
            require(p.stem.startswith("tk-") and NAME.fullmatch(p.stem), str(p))
            desired[AGENTS / p.stem / "SKILL.md"] = p.read_bytes()
    names = sorted(p.parent.name for p in desired if p.name == "SKILL.md")
    require(len([n for n in names if n.startswith("tk-")]) == 35, "incomplete custom set")
    return desired, {"sources": revisions, "skills": names,
                     "files": {str(p): digest(b) for p,b in desired.items()}}


def owned_files():
    data = read(OWNED) if OWNED.exists() else {}
    for key in data:
        p = guard(key, leaf=True)
        require(p.parts[:2] in (AGENTS.parts, CLAUDE.parts) and len(p.parts) >= 3, "unsafe manifest")
    return data


def current(p):
    guard(p, leaf=True)
    if p.is_symlink():
        return "link:" + os.readlink(p)
    if p.is_file():
        return digest(p.read_bytes())
    return "folder" if p.exists() else None


def install(update):
    dependencies()
    previous = read(LOCK) if LOCK.exists() else {}
    desired, lock = sources(previous, update)
    if previous and not update:
        require(previous == lock, "pinned files changed, review sources before update")
    owned = owned_files()
    for p, b in desired.items():
        old = current(p)
        previous_hash = previous.get("files", {}).get(str(p))
        require(old in (None, digest(b)) or old == owned.get(str(p)) == previous_hash,
                f"protected file {p}")
        if old is None and p.parent != AGENTS and p.parent.exists():
            require(any(k.startswith(str(p.parent) + "/") for k in owned)
                    or str(p) in previous.get("files", {}), f"pre-existing folder {p.parent}")
    for p, b in desired.items():
        if current(p) != digest(b):
            put(p, b)
            owned[str(p)] = digest(b)
    if update:
        for name in set(previous.get("skills", [])) - set(lock["skills"]):
            p = CLAUDE / name
            if owned.get(str(p)) == "link:" + link_for(name) == current(p):
                p.unlink()
                del owned[str(p)]
        for k in previous.get("files", {}).keys() - lock["files"].keys():
            p = guard(k)
            if p.parts[:2] == AGENTS.parts and k in owned and current(p) == owned[k] == previous["files"][k]:
                p.unlink()
                del owned[k]
    put(OWNED, owned)
    put(LOCK, lock)
    sync(lock)


def link_for(name):
    require(NAME.fullmatch(name), "invalid skill name")
    return "../../.agents/skills/" + name


def sync(lock):
    owned = owned_files()
    CLAUDE.mkdir(parents=True, exist_ok=True)
    for name in lock["skills"]:
        dest = CLAUDE / name
        target = link_for(name)
        require(guard(AGENTS / name / "SKILL.md").is_file(), f"missing {name}")
        if dest.is_symlink():
            require(os.readlink(dest) == target, f"protected link {dest}")
            continue
        if not dest.exists():
            try:
                dest.symlink_to(target, target_is_directory=True)
            except (OSError, NotImplementedError):
                dest.mkdir()
                owned[str(dest)] = "copy-directory"
                put(OWNED, owned)
            else:
                owned[str(dest)] = "link:" + target
                put(OWNED, owned)
                continue
        else:
            require(dest.is_dir() and owned.get(str(dest)) == "copy-directory",
                    f"protected directory {dest}")
        for p in files(AGENTS / name):
            q = dest / p.relative_to(AGENTS / name)
            if current(q) == current(p):
                continue
            require(current(q) in (None, owned.get(str(q))), f"protected copy {q}")
            put(q, p.read_bytes())
            owned[str(q)] = current(q)
        put(OWNED, owned)


def uninstall(dry):
    owned = owned_files()
    lock = read(LOCK)
    removed = skipped = 0
    for key, value in list(owned.items()):
        p = Path(key)
        if value == "copy-directory":
            continue
        if p.parts[:2] == AGENTS.parts:
            allowed = lock["files"].get(key) == value
        elif len(p.parts) == 3:
            allowed = p.name in lock["skills"] and value == "link:" + link_for(p.name)
        else:
            allowed = lock["files"].get(str(AGENTS / p.relative_to(CLAUDE))) == value
        if not allowed or current(p) != value:
            print("SKIPPED", key)
            skipped += 1
            continue
        print("DRY-RUN" if dry else "REMOVED", key)
        removed += 1
        if not dry:
            p.unlink()
            del owned[key]
    if not dry:
        put(OWNED, owned)
    print("matched", removed, "protected", skipped)


def route(query, lock):
    cfg = read(".ai/config/skills.json")
    query = query.casefold()
    exact = [n for n in lock["skills"] if re.search(r"(?<![a-z0-9-])"+re.escape(n)+r"(?![a-z0-9-])", query)]
    if exact:
        return exact
    choices = []
    for pattern, names in cfg["groups"]:
        if re.search(pattern, query):
            choices.extend(names.split())
    if "tk-cinematic-director" in choices:
        cinematic = next(names.split() for _, names in cfg["groups"] if "tk-cinematic-director" in names)
        choices = cinematic + choices
    if ("tk-natural-movement" in choices or "tk-combat-animation" in choices or
            "tk-cinematic-director" in choices or "tk-ultimate-animation" in choices):
        if not re.search("ปั้น|โมเดล|model|สัดส่วน|เกราะ|ชุด|shape", query):
            choices = [n for n in choices if n not in {"tk-art-director", "tk-character-modeling",
                       "tk-material-texturing", "tk-weapon-modeling"}]
        if "tk-visual-qa" in choices:
            choices = [n for n in choices if n != "tk-visual-qa"] + ["tk-visual-qa"]
    if "threejs-scene" in choices:
        choices = ["threejs-scene", "threejs-web"] + [n for pattern,n in cfg["threejs_specialists"].items()
                                                      if re.search(pattern, query)]
    if "tk-character-modeling" in choices and re.search("สัดส่วน|ขยับ|จุดหมุน|rig|proportion|แขน|ขา", query):
        choices.append("tk-skeleton-rigging")
    return list(dict.fromkeys(choices))


def validate(lock):
    require(VENV.exists(), "run restore to create .ai/venv")
    require(len(lock["skills"]) == len(set(lock["skills"])), "duplicate skills")
    for key, source in lock["sources"].items():
        base = guard(Path(".ai/vendor") / key)
        if base.exists():
            require(run("git", "-C", base, "rev-parse", "HEAD") == source["commit"] and
                    run("git", "-C", base, "remote", "get-url", "origin") == source["origin"],
                    f"vendor revision or origin mismatch {key}")
    for key, expected in lock["files"].items():
        require(key.startswith(".agents/skills/") and current(guard(key)) == expected, f"drift {key}")
    paths = []
    for n in lock["skills"]:
        target = link_for(n)
        p = AGENTS / n
        paths.append(str(guard(p / "SKILL.md")))
        mirror = CLAUDE / n
        if mirror.is_symlink():
            require(os.readlink(mirror) == target and mirror.resolve() == ROOT / p, f"bad link {n}")
        else:
            for f in files(p):
                require(current(mirror / f.relative_to(p)) == current(f), f"bad copy {n}")
        if n.startswith("tk-"):
            require(current(guard(f"tools/skills/custom/{n}.md")) == current(p/"SKILL.md"), f"source drift {n}")
    subprocess.run([VENV, "-I", "-B", "-c", """
from pathlib import Path
import sys, yaml
for path in map(Path, sys.argv[1:]):
    prefix, header, body = path.read_text().split('---', 2)
    meta = yaml.safe_load(header)
    if prefix or meta['name'] != path.parent.name or not 0 < len(meta['description'].strip()) <= 1024 or not body.strip():
        raise ValueError(path)
""", *paths], check=True)
    for parent, dirs, names in os.walk(CLAUDE):
        for name in dirs + names:
            path = Path(parent) / name
            if path.is_symlink():
                require(path.parent == CLAUDE and name in lock["skills"]
                        and os.readlink(path) == link_for(name), f"unexpected link {path}")
    cfg = read(".ai/config/skills.json")
    selected = {cfg["orchestrator"], *cfg["threejs_specialists"].values()}
    for pattern, names in cfg["groups"]:
        re.compile(pattern)
        selected.update(names.split())
    require(selected <= set(lock["skills"]), "unknown routed skill")
    require(all(n in selected for n in lock["skills"] if n.startswith("tk-")), "unrouted custom skill")
    print("VERIFIED", len(paths), "skills,", len(lock["files"]), "files, mirrors, routing and local paths")


def ffmpeg():
    system = shutil.which("ffmpeg")
    if system:
        return system
    candidates = list(guard(".ai/venv/lib").glob("python*/site-packages/imageio_ffmpeg/binaries/ffmpeg-*"))
    require(len(candidates) == 1, "missing FFmpeg, run restore")
    return str(ROOT / guard(candidates[0]))


def doctor():
    print("Project", ROOT)
    for cmd, flag in [("git","--version"),("blender","--version"),(ffmpeg(),"-version"),
                      (VENV,"--version"), ("codex","--version"), ("claude","--version"), ("node","--version")]:
        if shutil.which(str(cmd)):
            print(run(cmd, flag).splitlines()[0])
        else:
            print("BLOCKED",cmd)
    print(run(VENV, "-m", "pip", "check"))
    print(run(VENV, "-m", "pip", "freeze"))


REAL_HOME = Path.home()
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices="install restore update sync list doctor validate uninstall route".split())
    parser.add_argument("query", nargs="?")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        isolate()
        cmd = args.command
        require(not args.dry_run or cmd == "uninstall", "dry-run only applies to uninstall")
        if cmd == "uninstall":
            uninstall(args.dry_run)
        elif cmd == "doctor":
            doctor()
        else:
            if cmd in ("install", "restore", "update"):
                install(cmd == "update")
            lock = read(LOCK)
            if cmd == "list":
                print(*lock["skills"], sep="\n")
            elif cmd == "route":
                require(args.query, "include a quoted task")
                print(*route(args.query, lock), sep="\n")
            else:
                if cmd == "sync":
                    sync(lock)
                validate(lock)
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"BLOCKED {error}")
