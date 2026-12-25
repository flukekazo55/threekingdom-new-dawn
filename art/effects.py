"""Every sound effect and ambience: several real recordings layered per file, several files per sound.

.ai/venv/bin/python art/effects.py [name ...]
Sources and licences (all CC0) are listed in ASSETS.md. The packs are fetched once into .ai/cache/sound/packs.
"""
import subprocess
import sys
from urllib.parse import urljoin

import numpy as np

from sound_kit import CACHE, OUT, RATE, band, fade, fetch, find, level, limit, load, pan, random, save, speed, wet

PACKS = CACHE / "packs"
SITE = "https://opengameart.org/sites/default/files/"
ARCHIVES = {
    "sword": "sword_-_starninjas_1.zip", "clash": "sword_clash_-_starninjas_0.zip", "medieval1": "medieval_sfx_weapon_on_weapon_1_of_2.7z",
    "medieval2": "medieval_sfx_weapon_on_weapon_2_of_2.7z", "rpg": "rpg_sound_pack.zip", "fanto": "Fantozzi-footsteps.7z",
    "steps": "%5Bkdd%5DDifferentSteps_0.zip", "hits": "independent_nu_ljudbank-hits_and_punches.7z", "impact": "qubodupImpact.7z",
    "monster": "monster_sfx_pack.zip", "creature": "80-CC0-creature-SFX_0.zip", "yell": "yelling%20sounds.zip",
    "metalwood": "100-CC0-wood-metal-SFX.zip", "sfx": "100-CC0-SFX_0.zip", "water": "water-splash-slime-sfx.zip",
    "horse": "archive_2.zip",
}
LOOSE = {"monster_roar.wav": "monster_roar.wav", "fire.wav": "fire-1.wav", "rain.ogg": "Dark_Rainy_Night%28ambience%29.ogg",
         "forest.mp3": "Forest_Ambience.mp3", "birdswind.ogg": "Birds%20and%20Wind%20-%20Ambient_1.ogg",
         "neigh1.mp3": "https://cdn.freesound.org/previews/826/826753_3339822-hq.mp3", "neigh2.mp3": "https://cdn.freesound.org/previews/521/521246_8923841-hq.mp3"}


def pack(name: str, file: str) -> np.ndarray:
    folder = PACKS / name
    if not folder.exists():
        archive = fetch(SITE + ARCHIVES[name], PACKS / ("_" + ARCHIVES[name]))
        folder.mkdir(parents=True)
        subprocess.run(["bsdtar", "-xf", str(archive), "-C", str(folder)], check=True)
    return load(str(next(p for p in sorted(folder.rglob(file)) if "__MACOSX" not in str(p))))


def loose(name: str) -> np.ndarray:
    return load(str(fetch(urljoin(SITE, LOOSE[name]), PACKS / name)))


def even(x: np.ndarray) -> np.ndarray:
    return x / level(x, 0.03).max()


def struck(x: np.ndarray, length: float = 1.0, lead: float = 0.002) -> np.ndarray:
    """From the very moment of the strongest blow."""
    e = level(x, 0.003)
    top = int(e.argmax())
    back = e[max(0, top - RATE // 12):top + 1]
    start = max(0, top - len(back) + int(np.argmax(back > e[top] * 0.3)) - int(lead * RATE))
    return even(fade(x[start:start + int(length * RATE)], 0.001, length * 0.5))


def blows(name: str, file: str, count: int, length: float) -> list[np.ndarray]:
    """The separate blows inside one long take."""
    x = pack(name, file)
    e, found = level(x, 0.01).copy(), []
    while len(found) < count:
        top = int(e.argmax())
        found.append(struck(x[max(0, top - RATE // 10):top + int(length * RATE)], length))
        e[max(0, top - int(0.6 * RATE)):top + int(0.6 * RATE)] = 0
    return found


def stack(*layers: tuple) -> np.ndarray:
    """(sound, gain, seconds late, side) on top of each other."""
    layers = [(*layer, 0, 0)[:4] for layer in layers]
    out = np.zeros((max(len(x) + int(late * RATE) for x, _, late, _ in layers), 2))
    for x, gain, late, side in layers:
        start = int(late * RATE)
        out[start:start + len(x)] += pan(x, side) * gain
    return out


def whoosh(peak: float, length: float, centre: float, width: float = 0.075) -> np.ndarray:
    """Air cut by a heavy blade: each band is loudest when the edge is fastest, highs only then."""
    t = np.arange(int(length * RATE)) / RATE
    out = np.zeros((len(t), 2))
    for k, ratio in enumerate((0.35, 0.6, 1, 1.7, 2.9, 4.6)):
        spread = width * (1.7 - 0.22 * k)
        shape = np.exp(-0.5 * ((t - peak) / np.where(t < peak, spread, spread * 1.35)) ** 2)
        air = band(random.standard_normal((len(t), 2)), centre * ratio * 0.75, centre * ratio * 1.35)
        out += even(air) * shape[:, None] * (0.75, 1, 0.9, 0.55, 0.3, 0.16)[k]
    # the edge crosses in front of the hero
    side = np.clip((t - peak) / (length * 0.5), -1, 1) * 0.5
    return even(out) * np.stack([np.sqrt(1 - side), np.sqrt(1 + side)], 1)


def at_peak(x: np.ndarray, peak: float) -> np.ndarray:
    """x moved so its loudest moment falls at peak."""
    top = int(level(x, 0.02).argmax())
    lead = int(peak * RATE) - top
    x = even(x)
    return np.concatenate([np.zeros((lead, 2)), x]) if lead > 0 else fade(x[-lead:], 0.02)


def drum(n: int = 0) -> np.ndarray:
    names = find("vsco", r"ethnic/giant/mallet/.*_ff?_")
    return struck(load(names[n % len(names)]), 0.5)


def finish(x: np.ndarray, target: float, room: float = 0.12, seconds: float = 0.7, tail: float = 0.25) -> np.ndarray:
    """Room, then the loudest 50 ms at the wanted level (dB), then nothing above the ceiling."""
    x = band(wet(x, room, seconds) if room else x, 35)
    x = x * 10 ** (target / 20) / level(x, 0.05).max()
    x = limit(np.tanh(x), 0.89)
    loud = level(x, 0.02)
    end = len(x) - int(np.argmax(loud[::-1] > 10 ** (-58 / 20)))
    return fade(x[:end], 0.0005, min(tail, end / RATE / 2))




def swing1():  # the blade is fastest 0.38 s into a cut, 0.55 s into a heavy one
    for n, name in enumerate((3, 4, 7, 10)):
        yield finish(stack((whoosh(0.36, 0.7, 640 + 60 * n, 0.065), 1), (at_peak(band(speed(pack("sword", f"sword.{name}.ogg"), 0.72), 0, 9000), 0.37), 0.3)), -19)


def swing2():
    for n, name in enumerate((1, 2, 9)):
        yield finish(stack((whoosh(0.52, 1.0, 400 + 40 * n, 0.09), 1), (whoosh(0.54, 0.9, 1100, 0.05), 0.35),
                           (at_peak(band(speed(pack("sword", f"sword.{name}.ogg"), 0.58), 0, 8000), 0.53), 0.4)), -15.5, 0.2, 1.0)


def foe_swing():
    for n in range(3):
        yield finish(stack((whoosh(0.07, 0.32, 820 + 90 * n, 0.04), 1), (at_peak(speed(pack("sword", f"sword.{(3, 4, 6)[n]}.ogg"), 0.85), 0.07), 0.2)), -21)


def roll():
    for n in range(2):
        cloth = pack("rpg", ("cloth-heavy.wav", "cloth.wav")[n])
        yield finish(stack((whoosh(0.12, 0.45, 420, 0.07), 0.6), (struck(cloth, 0.4), 0.8, 0.03), (struck(pack("rpg", "armor-light.wav"), 0.4), 0.35, 0.16),
                           (struck(pack("fanto", f"Fantozzi-SandL{n + 1}.flac"), 0.4), 0.7, 0.24), (drum(n) * 0.5, 0.5, 0.25)), -18.5)


def hit1():
    edge = blows("medieval2", "Spear Sabre Blade on Hilt.wav", 5, 0.25)
    for n, thud in enumerate((13, 14, 17, 23, 28)):
        yield finish(stack((struck(pack("hits", f"hit{thud}.mp3.flac"), 0.45), 1), (struck(pack("impact", f"qubodupImpactMeat0{n % 2 + 1}.flac"), 0.3), 0.7),
                           (band(edge[n], 1500), 0.3), (struck(pack("sfx", f"slam_0{(4, 5, 6)[n % 3]}.ogg"), 0.3), 0.35), (speed(drum(n), 1.25), 0.5)), -10.5)


def hit2():
    edge = blows("medieval1", "Axe Spear Blade on Blade.wav", 4, 0.6)
    for n, thud in enumerate((21, 22, 33, 35)):
        yield finish(stack((struck(pack("hits", f"hit{thud}.mp3.flac"), 0.55), 1), (struck(pack("impact", "qubodupImpactMeat01.flac"), 0.4), 0.6),
                           (edge[n], 0.4), (speed(drum(n), 0.8), 0.9), (struck(pack("sfx", f"slam_0{(2, 3, 7, 1)[n]}.ogg"), 0.5), 0.55),
                           (struck(pack("water", f"slime_0{n + 1}.ogg"), 0.3), 0.22, 0.03)), -7.5, 0.22, 1.1)


def block():
    takes = blows("medieval1", "Axe Norse Sword Blade on Blade.wav", 3, 0.9) + blows("medieval2", "Spear Spear Blade on Blade.wav", 2, 0.9)
    for n, ring in enumerate(takes):
        yield finish(stack((ring, 1), (struck(pack("clash", f"sword_clash.{(1, 4, 8, 9, 10)[n]}.ogg"), 0.6), 0.25),
                           (struck(pack("metalwood", f"wood_slam_0{n % 4 + 1}.ogg"), 0.3), 0.5), (speed(drum(n), 1.4), 0.4)), -12, 0.22, 1.2)


def voices(files: list[str], rate: float, target: float, room: float = 0.15):
    for name in files:
        x = pack("yell", name + ".wav")
        e = level(x, 0.02)
        start = max(0, int(np.argmax(e > e.max() * 0.12)) - 300)
        end = len(e) - int(np.argmax(e[::-1] > e.max() * 0.06))
        yield finish(speed(fade(even(band(x[start:end], 90)), 0.004, 0.08), rate), target, room, 0.9)


def hurt():
    for n, voice in enumerate(voices(["1yell2", "1yell4", "1yell13", "1yell14"], 0.88, 0, 0)):
        yield finish(stack((struck(pack("hits", f"hit{(26, 29, 30, 34)[n]}.mp3.flac"), 0.4), 0.8), (struck(pack("rpg", f"chainmail{n % 2 + 1}.wav"), 0.4), 0.3), (even(voice), 0.75, 0.04)), -12.5)


def foe_hurt():
    yield from voices(["3grunt3", "3grunt4", "3grunt5", "3yell3", "3yell4"], 0.97, -17)


def foe_die():
    yield from voices(["3yell12", "2yell10", "1yell16"], 0.94, -15, 0.25)


def boss_hurt():
    yield from voices(["yell12", "yell7", "yell13"], 0.78, -14, 0.25)


def roar():
    for n, name in enumerate(("yell10", "yell2")):
        voice = next(voices([name], 0.72, 0, 0))
        beast = even(speed(loose("monster_roar.wav")[:int(2.6 * RATE)], 1.05))
        yield finish(stack((even(voice), 1), (even(speed(voice, 0.75)), 0.45), (fade(beast, 0.05, 0.8), 0.5), (drum(n), 0.5)), -9.5, 0.45, 2.2, 0.8)


def neigh():
    """A warhorse: the real call, a little lower, with its own chest under it."""
    for name, start, end in (("neigh1.mp3", 0.1, 1.95), ("neigh2.mp3", 0.4, 1.55)):
        call = even(fade(band(loose(name)[int(start * RATE):int(end * RATE)], 180), 0.01, 0.2))
        yield finish(stack((speed(call, 0.92), 1), (speed(call, 0.6), 0.3)), -12, 0.35, 1.8, 0.6)


def gallop():
    # Only ground.mp3 of this pack is used: it is CC0, some of the others are not.
    stride = even(pack("horse", "ground.mp3"))
    for n in range(2):
        beats = [(speed(stride, 0.9 + 0.05 * ((k + n) % 3)), 0.75 + 0.25 * (k == 1), 0.37 * k, 0.15 * (-1) ** k) for k in range(4)]
        yield finish(stack(*beats, *((band(drum(k), 0, 160), 0.5, 0.37 * k) for k in range(4))), -13, 0.12, 0.7, 0.4)


def dragon():
    beast = even(loose("monster_roar.wav")[:int(5 * RATE)])
    yield finish(stack((speed(beast, 0.82), 1), (speed(beast, 1.35), 0.4, 0.05, 0.3), (even(speed(pack("creature", "roar_03.ogg"), 0.5)), 0.4, 0.1, -0.3)), -9, 0.5, 2.6, 1.0)


def arrow():
    for n in range(3):
        string = struck(load(find("vcsl", r"Dan Tranh/Normal/(B1|C#2|D#2)_ff")[n]), 0.12)
        yield finish(stack((band(string, 0, 2500), 0.6), (struck(pack("metalwood", f"wood_hit_0{(5, 7, 8)[n]}.ogg"), 0.12), 0.5),
                           (whoosh(0.09, 0.4, 2100 + 250 * n, 0.045), 0.6)), -18)


def thunder():
    rain = loose("rain.ogg")
    e = level(rain, 0.05)
    for n in range(3):
        top = int(e.argmax())
        e[max(0, top - 9 * RATE):top + 9 * RATE] = 0
        clap = rain[max(0, top - int(0.05 * RATE)):top + int(2.8 * RATE)]
        yield finish(stack((even(fade(clap, 0.004, 1.8)), 1), (struck(pack("sfx", "shot_01.ogg"), 0.5), 0.5), (even(speed(pack("sfx", "explosion.ogg"), 0.6)), 0.5),
                           (speed(drum(n), 0.6), 0.8)), -11, 0.35, 2.4, 1.0)


def fire():
    for n in range(2):
        flame = fade(loose("fire.wav")[int(0.6 * RATE) + n * RATE // 2:int(1.9 * RATE) + n * RATE // 2], 0.03, 0.7)
        yield finish(stack((whoosh(0.1, 0.9, 520, 0.09), 1), (even(speed(flame, 1.3)), 0.7), (even(pack("rpg", "magic1.wav")), 0.35), (struck(pack("sfx", f"paper_0{n + 1}.ogg"), 0.4), 0.3)), -13.5, 0.3, 1.4)


def heal():
    chime = load(find("vcsl", r"Gliss_Up_Med_mf")[0])
    yield finish(stack((struck(pack("rpg", "bottle.wav"), 0.35), 0.5), (even(pack("rpg", "bubble2.wav")), 0.4, 0.12), (even(fade(chime[:int(1.5 * RATE)], 0.01, 0.8)), 0.8, 0.22),
                       (even(fade(load(find("vsco", r"NepaleseBells/fx_med")[0])[:int(2 * RATE)], 0.002, 1.4)), 0.3, 0.3)), -16.5, 0.4, 2.0, 0.6)


def coin():
    for name in ("coin", "coin2"):
        yield finish(stack((even(pack("rpg", name + ".wav")), 1), (struck(pack("metalwood", "wood_hammer_01.ogg"), 0.2), 0.4)), -19)


def forge():
    anvil = struck(load(find("vcsl", r"Anvil/Anvil_Hit1_v3")[0]), 1.0)
    yield finish(stack((anvil, 1), (even(pack("rpg", "sword-unsheathe5.wav")), 0.5, 0.22), (even(pack("rpg", "coin2.wav")), 0.4, 0.1)), -15, 0.3, 1.4)


def click():
    yield finish(struck(load(find("vcsl", r"Woodblock/wood_click_mp")[0]), 0.12), -27, 0.05)


def page():
    for n in (1, 2):
        yield finish(even(pack("sfx", f"paper_0{n}.ogg")), -29, 0.05)


def step_stone():
    for n in range(6):
        foot = pack("fanto", f"Fantozzi-Stone{'LR'[n % 2]}{n // 2 + 1}.flac")
        yield finish(stack((struck(foot, 0.28), 1), (speed(drum(n), 1.7)[:RATE // 6], 0.35), (struck(pack("rpg", "armor-light.wav"), 0.25), 0.14, 0.03)), -28, 0.1)


def step_grass():
    for n in range(6):
        foot = pack("fanto", f"Fantozzi-Sand{'LR'[n % 2]}{n // 2 + 1}.flac")
        yield finish(stack((band(struck(foot, 0.3), 0, 6500), 1), (struck(pack("steps", f"leaves0{n % 2 + 1}.ogg"), 0.35), 0.5, 0.02),
                           (speed(drum(n), 1.7)[:RATE // 6], 0.3), (struck(pack("rpg", "armor-light.wav"), 0.25), 0.12, 0.03)), -28, 0.03)


def step_wood():
    # Boots on a ship's deck: a hollow knock under the heel.
    for n in range(6):
        foot = pack("steps", f"wood0{n % 3 + 1}.ogg")
        knock = band(struck(pack("metalwood", f"wood_hit_0{n + 1}.ogg"), 0.16), 0, 1400)
        yield finish(stack((speed(struck(foot, 0.3), 0.96 + 0.03 * (n % 3)), 1), (knock, 0.3), (speed(drum(n), 1.5)[:RATE // 6], 0.4),
                           (struck(pack("rpg", "armor-light.wav"), 0.25), 0.12, 0.03)), -28, 0.08)


def looped(x: np.ndarray, seconds: float, lap: float = 3) -> np.ndarray:
    """The end crosses into what came before the start."""
    size, lap = int(seconds * RATE), int(lap * RATE)
    x = x[:size + lap]
    ramp = np.sqrt(np.linspace(0, 1, lap))[:, None]
    out = x[lap:].copy()
    out[-lap:] = out[-lap:] * ramp[::-1] + x[:lap] * ramp
    return out


def wind(seconds: float, low: float, high: float) -> np.ndarray:
    t = np.arange(int(seconds * RATE)) / RATE
    gust = 0.55 + 0.25 * np.sin(2 * np.pi * t / 11.3) + 0.2 * np.sin(2 * np.pi * t / 4.7 + 1)
    return even(band(random.standard_normal((len(t), 2)), low, high)) * gust[:, None]


def bed(x: np.ndarray, target: float) -> np.ndarray:
    return limit(x * 10 ** (target / 20) / np.sqrt((x * x).mean()), 0.7)


def amb_village():
    x = loose("birdswind.ogg")
    yield bed(looped(band(x[20 * RATE:], 120), 20), -35)


def amb_field():
    x = loose("forest.mp3")
    yield bed(looped(even(band(x[5 * RATE:29 * RATE], 200)) * 0.6 + wind(24, 180, 900) * 0.35, 20), -35)


def amb_camp():
    flame = loose("fire.wav")
    x = wind(27, 90, 420) * 0.45
    for start in np.arange(0, 25, 1.6):
        piece = even(fade(speed(flame, random.uniform(0.85, 1.1)), 0.8, 0.8))[:len(x) - int(start * RATE)]
        x[int(start * RATE):int(start * RATE) + len(piece)] += piece * 0.35
    for start in np.sort(random.uniform(0.2, 26, 60)):
        crack = struck(pack("metalwood", f"wood_cracking_0{random.integers(1, 5)}.ogg"), 0.12) * random.uniform(0.1, 0.5)
        x[int(start * RATE):int(start * RATE) + len(crack)] += pan(crack, random.uniform(-0.8, 0.8))[:len(x) - int(start * RATE)]
    yield bed(looped(x, 20), -34)


def amb_river():
    """Water against the hull, planks at work, and the fires of the fleet across the river."""
    size = 27 * RATE
    x = wind(27, 80, 360) * 0.4
    for n, gain in ((1, 0.55), (3, 0.4)):
        wave = pack("water", f"loop_water_0{n}.ogg")
        wave = even(band(np.tile(wave, (size // len(wave) + 1, 1))[:size], 90, 3200))
        t = np.arange(size) / RATE
        x += wave * gain * (0.6 + 0.4 * np.sin(2 * np.pi * t / (5.2 + n)))[:, None]
    flame = loose("fire.wav")
    for start in np.arange(0, 25, 1.7):
        piece = even(fade(speed(flame, random.uniform(0.75, 0.95)), 0.8, 0.8))[:size - int(start * RATE)]
        x[int(start * RATE):int(start * RATE) + len(piece)] += band(piece, 0, 2600) * 0.22
    for start in np.sort(random.uniform(0.4, 25.5, 9)):
        creak = even(band(speed(pack("metalwood", f"wood_misc_0{random.integers(1, 6)}.ogg"), random.uniform(0.45, 0.65)), 60, 1800))
        creak = fade(creak[:int(0.9 * RATE)], 0.05, 0.3)[:size - int(start * RATE)]
        x[int(start * RATE):int(start * RATE) + len(creak)] += pan(creak, random.uniform(-0.8, 0.8)) * 0.16
    yield bed(looped(x, 20), -34)


NAMES = [swing1, swing2, foe_swing, roll, hit1, hit2, block, hurt, foe_hurt, foe_die, boss_hurt, roar, neigh, gallop, arrow, thunder, fire, heal, coin, forge,
         click, page, step_stone, step_grass, step_wood, amb_village, amb_field, amb_camp, amb_river]
if __name__ == "__main__":
    for make in NAMES:
        if len(sys.argv) > 1 and make.__name__ not in sys.argv[1:]:
            continue
        for n, x in enumerate(make(), 1):
            assert np.isfinite(x).all() and np.abs(x).max() <= 0.9, make.__name__
            name = make.__name__ if make.__name__.startswith("amb_") else f"{make.__name__}_{n}"
            save(x, ("../chibi/" if name == "amb_river" else "") + name + ".ogg", 1 if name.startswith("amb_") else 5)
            e = level(x, 0.02)
            print(f"{name:14} {len(x) / RATE:5.2f} s  peak {np.abs(x).max():.2f} at {np.abs(x).max(1).argmax() / RATE:.2f}  loudest {20 * np.log10(level(x, 0.05).max()):.0f} dB  starts {np.argmax(e > e.max() * 0.2) / RATE:.3f}")
