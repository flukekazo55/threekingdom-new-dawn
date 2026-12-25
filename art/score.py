"""All music, written here for this game and played by recorded instruments (see sound_kit.py).

.ai/venv/bin/python art/score.py [village field camp hulao battle boss lubu chibi liao dragon film film_spear film_lance win lose alert]
The home key is G# minor / B major because that is how the recorded zither was tuned.
"""
import sys

import numpy as np

import effects
from sound_kit import (CACHE, RATE, Track, Voice, band, fade, fetch, find, level, limit, load, loudness, random, save, speed, attack)

ZITHER = Voice("vcsl", r"Dan Tranh/Normal/.*_(mf|f|ff)_", loud="_ff?_", soft="_mf_", tuned=False)
FLUTE = Voice("vsco", r"^Woodwinds/Flute/susvib/")
VIOLINS = Voice("vsco", r"^Strings/Violin Section/susVib/", "_v2", "_v1")
VIOLAS = Voice("vsco", r"^Strings/Viola Section/susvib/", "_v2", "_v1")
CELLOS = Voice("vsco", r"^Strings/Cello Section/susvib/", "_v3", "_v1")
BASSES = Voice("vsco", r"^Strings/Solo Contrabass/SusVib/", "_v3", "_v1")
SHORT = {"violins": Voice("vsco", r"^Strings/Violin Section/Spic/", "_v2", "_v1"),
         "violas": Voice("vsco", r"^Strings/Viola Section/spic/", "_v2", "_v1"),
         "cellos": Voice("vsco", r"^Strings/Cello Section/spic/", "_v2", "_v1")}
SHIVER = {"violins": Voice("vsco", r"^Strings/Violin Section/Trem/"), "violas": Voice("vsco", r"^Strings/Viola Section/trem/"),
          "cellos": Voice("vsco", r"^Strings/Cello Section/trem/")}
HORNS = Voice("vsco", r"^Brass/F Horn/sus/", "_v[34]", "_v[12]")
BONES = Voice("vsco", r"^Brass/Tenor Trombone/sus/", "_v3", "_v[12]")
STABS = Voice("vsco", r"^Brass/Tenor Trombone/stac/", "_v[34]", "_v[12]")
TUBA = Voice("vsco", r"^Brass/Tuba/sus/", "_v[234]", "_v1")

GIANT = "VSCO 1 Percussion/drums/other/ethnic/giant/"
DRUMS = {
    "war": find("vsco", GIANT + r"mallet/.*_(ff|f)_"), "warsoft": find("vsco", GIANT + r"mallet/.*_(mf|pp)_"),
    "stick": find("vsco", GIANT + r"sticks/.*_(f|fff|mf)_"), "tick": find("vsco", GIANT + r"sticks/.*_(mp|p|pp)_"),
    "hand": find("vsco", GIANT + r"hand/.*_(f|mp)_"), "handsoft": find("vsco", GIANT + r"hand/.*_(p|pp)_"),
    "rim": find("vsco", GIANT + r"EthnicLargeStick_rimshot"), "bass": find("vcsl", r"Bass Drum 2/bassdrum_hit_ff?\.wav"),
    "tom": find("vcsl", r"Tom 1/Mallet/TomH_HitM_v[34]"), "wood": find("vcsl", r"Woodblock/wood_click_(f|mp)"),
    "gong": find("vsco", r"varMetal/Gong/gong_hit_(f|ff)\.wav"), "gongsoft": find("vsco", r"varMetal/Gong/gong_hit_(p|mp)\.wav"),
    "gonghuge": find("vsco", r"varMetal/Gong/gong_hit_fff\.wav"), "clash": find("vsco", r"clash/crash_hit_f?ff_loose\.wav"),
    "swell": find("vsco", r"susp_hit_softmall_roll2_cresc"), "swellwood": find("vsco", r"susp_hit_woodmall_roll_cresc"),
    "roll": find("vcsl", r"Bass Drum 2/bassdrum_cresc_med"), "glissup": find("vcsl", r"Gliss_Up_(Med|Slw)_ff"),
    "glissdown": find("vcsl", r"Gliss_Dwn_(Med|Slw)_ff"), "bell": find("vsco", r"NepaleseBells/fx_long"),
}
SIDE = {"war": -0.1, "warsoft": -0.1, "stick": 0.35, "tick": 0.4, "hand": -0.35, "handsoft": -0.35, "rim": 0.5, "tom": -0.5, "wood": 0.6,
        "gong": 0.25, "gongsoft": 0.25, "glissup": -0.3, "glissdown": -0.3, "bell": 0.4}
turn: dict[str, int] = {}


def note(name: str) -> int:
    """'G#3' (middle C is C4) to MIDI."""
    return ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"].index(name[:-1]) + 12 * (int(name[-1]) + 1)


def tune(line: str) -> list[tuple[float, float, int]]:
    """'G#4:3 -:1 B4:2' to (start, beats, midi); '-' rests."""
    result, at = [], 0.0
    for word in line.split():
        name, _, beats = word.partition(":")
        beats = float(beats or 1)
        if name != "-":
            result.append((at, beats, note(name)))
        at += beats
    return result


class Piece(Track):
    def __init__(self, tempo: float, beats: float):
        self.beat = 60 / tempo
        super().__init__(beats * self.beat)

    def play(self, voice: Voice, at: float, beats: float, midi: float, gain: float, side: float = 0, force: float = 0.7,
             room: float = 0.35, sustain: bool = True, loose: float = 0.007) -> None:
        when = at * self.beat + random.normal(0, loose)
        x = voice.play(midi, beats * self.beat, min(1, force * random.uniform(0.94, 1.06)), sustain)
        self.add(x, when, gain, side, room)

    def line(self, voice: Voice, at: float, text: str, gain: float, side: float = 0, force: float = 0.7, shift: int = 0,
             room: float = 0.35, sustain: bool = True, ring: float = 0) -> None:
        for start, beats, midi in tune(text):
            self.play(voice, at + start, max(beats, ring) if not sustain else beats + 0.08, midi + shift, gain, side, force, room, sustain)

    def hit(self, kind: str, at: float, gain: float = 1, room: float = 0.35, rate: float = 1, cut: float = 0) -> None:
        turn[kind] = turn.get(kind, -1) + 1
        x = load(DRUMS[kind][turn[kind] % len(DRUMS[kind])])
        x = x / (level(x, 0.02).max() * 3)
        x = speed(x[max(0, attack(x) - 60):], rate * random.uniform(0.985, 1.015))
        if cut:
            x = fade(x[:int(cut * RATE)], 0.001, cut * 0.6)
        self.add(x, at * self.beat + random.normal(0, 0.004), gain * random.uniform(0.92, 1.06), SIDE.get(kind, 0), room)

    def rise(self, kind: str, at: float, gain: float, room: float = 0.35) -> None:
        """A swell whose loudest moment lands on the beat."""
        x = load(DRUMS[kind][0])
        x = x / (level(x, 0.05).max() * 3)
        self.add(x, at * self.beat - level(x, 0.05).argmax() / RATE, gain, SIDE.get(kind, 0), room)

    def gliss(self, kind: str, at: float, gain: float) -> None:
        """The sweep ends on the beat."""
        turn[kind] = turn.get(kind, -1) + 1
        x = load(DRUMS[kind][turn[kind] % len(DRUMS[kind])])
        x = x / (level(x, 0.05).max() * 4)
        e = level(x, 0.05)
        end = len(e) - int(np.argmax(e[::-1] > e.max() * 0.45))
        self.add(x, at * self.beat - min(end / RATE, 1.6), gain, SIDE[kind], 0.4)

    def bar(self, at: float, pattern: str, kind: str, gain: float, step: float = 0.25, room: float = 0.3) -> None:
        """'9..5' is a drum pattern: a digit is how hard, a dot is silence."""
        for i, mark in enumerate(pattern.replace(" ", "")):
            if mark != ".":
                self.hit(kind, at + i * step, gain * (int(mark) / 9) ** 1.4, room)


CHORDS = {"G#m": ["G#2", "D#3", "B3", "D#4", "G#4"], "E": ["E2", "B2", "G#3", "E4", "G#4"], "B": ["B2", "F#3", "B3", "D#4", "F#4"],
          "F#": ["F#2", "C#3", "A#3", "C#4", "F#4"], "C#m": ["C#3", "G#3", "C#4", "E4", "G#4"], "D#m": ["D#3", "A#3", "D#4", "F#4", "A#4"],
          "F#s": ["F#2", "C#3", "B3", "C#4", "F#4"], "G#5": ["G#2", "D#3", "G#3", "D#4", "G#4"],
          "A": ["A2", "E3", "C#4", "E4", "A4"]}


def pads(p: Piece, at: float, beats: float, chord: str, gain: float, force: float = 0.4, top: bool = True) -> None:
    low, fifth, third, high, crown = [note(n) for n in CHORDS[chord]]
    p.play(BASSES, at, beats, low if low < 45 else low - 12, gain * 1.0, 0.35, force)
    p.play(CELLOS, at, beats, low, gain * 0.9, 0.3, force)
    p.play(CELLOS, at, beats, fifth, gain * 0.7, 0.3, force)
    p.play(VIOLAS, at, beats, third, gain * 0.8, 0.1, force)
    if top:
        p.play(VIOLINS, at, beats, high, gain * 0.7, -0.35, force)
        p.play(VIOLINS, at, beats, crown, gain * 0.55, -0.35, force)


# The hero's theme: slow and wide, only the five notes of the zither.
THEME = ["G#4:3 F#4:.5 G#4:.5 B4:2 G#4:1 F#4:1", "D#4:3 F#4:1 G#4:4", "C#5:3 B4:.5 C#5:.5 D#5:2 B4:1 G#4:1", "F#4:2 G#4:1 B4:1 G#4:4"]
THEME_CHORDS = ["G#m", "E", "B", "G#m", "C#m", "B", "F#", "G#m"]


def village() -> np.ndarray:
    p = Piece(76, 64)
    chords = ["B", "G#m", "E", "F#s", "B", "D#m", "E", "F#s"] * 2
    first = ["F#5:1.5 D#5:.5 C#5:.5 D#5:1.5", "B4:3 -:1", "C#5:1 D#5:1 F#5:1 G#5:1", "F#5:3 -:1",
             "G#5:1.5 F#5:.5 D#5:1 F#5:1", "D#5:1.5 C#5:.5 B4:2", "C#5:1 B4:1 G#4:1 B4:1", "C#5:3 -:1"]
    second = ["F#5:1.5 D#5:.5 C#5:.5 D#5:1.5", "B4:2 D#5:1 F#5:1", "G#5:2 B5:1 G#5:1", "F#5:3 -:1",
              "D#5:1.5 F#5:.5 D#5:1 C#5:1", "B4:1.5 C#5:.5 D#5:2", "C#5:1 B4:1 G#4:1 F#4:1", "B4:3 -:1"]
    for i, chord in enumerate(chords):
        at = i * 4
        pads(p, at, 4, chord, 0.95 if i < 8 else 1.1, 0.35, i % 8 > 3 or i > 7)
        tones = [note(n) for n in CHORDS[chord][:4]]
        steps = [tones[0], tones[1], tones[2], tones[3], tones[2], tones[1], tones[3], tones[2]]
        if chord == "D#m":
            steps = [note(n) for n in ("D#3", "F#3", "B3", "D#4", "B3", "F#3", "D#4", "B3")]
        for k, midi in enumerate(steps):
            p.play(ZITHER, at + k / 2, 2.4, midi, 0.42 if k % 4 else 0.55, -0.3, 0.45, 0.35, False, 0.011)
        melody = (first + second)[i]
        p.line(ZITHER, at, melody, 1.0, 0.15, 0.62, 0, 0.4, False, 3)
        if i % 8 > 1:  # the flute joins once the zither has said it, and leaves space
            p.line(FLUTE, at, melody, 0.36 if i < 8 else 0.45, -0.1, 0.55, 0, 0.6)
    for i in (0, 4, 8, 12):
        p.hit("bell", i * 4, 0.16, 0.6, cut=4)
    for i in (3, 11):
        p.gliss("glissup", i * 4 + 4, 0.14)
    for i in range(8, 16):
        p.bar(i * 4, "5.....3.4.....2.", "handsoft", 0.35)
    return p.mix(True, -20)


def field() -> np.ndarray:
    p = Piece(96, 80)
    chords = ["G#m", "E", "B", "F#"] * 2 + THEME_CHORDS + ["E", "F#", "G#m", "F#s"]
    zither = ["G#4:.5 B4:.5 D#5:2 C#5:.5 B4:.5", "G#4:3 -:1", "F#4:.5 G#4:.5 B4:2 C#5:1", "C#5:.5 B4:.5 F#4:2 -:1",
              "G#4:.5 B4:.5 D#5:1.5 F#5:.5 D#5:1", "G#5:2 F#5:1 D#5:1", "F#5:.5 D#5:.5 B4:2 D#5:1", "C#5:3 -:1"]
    for i, chord in enumerate(chords):
        at, big = i * 4, 8 <= i < 16
        low, fifth, third, high, _ = [note(n) for n in CHORDS[chord]]
        pads(p, at, 4, chord, 0.8 if big else 0.75, 0.5 if big else 0.4, big or i > 15)
        for k, midi in enumerate([low, fifth, low + 12, fifth, low, fifth, low + 12, fifth]):
            p.play(SHORT["cellos"], at + k / 2, 1.2, midi, 0.85 if k in (0, 3, 6) else 0.6, 0.3, 0.55, 0.3, False)
        if i > 3:
            for k in (1, 3, 5, 7):
                p.play(SHORT["violas"], at + k / 2, 1, third, 0.36, 0.05, 0.5, 0.3, False)
        p.bar(at, "9.....6.7..5..4.", "hand", 0.7 if big else 0.65)
        p.bar(at, "..3...3...3...35", "tick", 0.7)
        if big:
            p.bar(at, "9.........7.....", "war", 0.5)
        if i < 8:
            p.line(ZITHER, at, zither[i], 1.05, -0.15, 0.7, 0, 0.35, False, 3)
        elif i > 15:
            p.line(ZITHER, at, ["B4:.5 G#4:.5 E5:0 G#4:3", "C#5:.5 A#4:0 F#4:3.5", "D#5:.5 B4:.5 G#4:3", "F#4:.5 G#4:.5 B4:1 C#5:2"][i - 16],
                   0.8, -0.15, 0.6, 0, 0.45, False, 3)
    for i, part in enumerate(THEME):
        p.line(HORNS, 32 + i * 8, part, 0.52, -0.25, 0.7, -12, 0.55)
        p.line(FLUTE, 32 + i * 8, part, 0.4, 0.2, 0.55, 12 if i < 2 else 0, 0.6)
        p.line(ZITHER, 32 + i * 8, part, 0.55, -0.15, 0.7, 0, 0.4, False, 3)
    p.rise("swell", 32, 0.2)
    p.hit("gongsoft", 32, 0.26, 0.5)
    p.gliss("glissup", 32, 0.3)
    p.gliss("glissdown", 68, 0.24)
    return p.mix(True, -19)


def camp() -> np.ndarray:
    p = Piece(60, 48)
    for i in range(6):
        at = i * 8
        p.play(BASSES, at, 8, note("G#1"), 1.0, 0.3, 0.6)
        p.play(CELLOS, at, 8, note("G#2"), 0.7, 0.35, 0.45)
        p.play(CELLOS, at + 0.5, 7.5, note(["D#3", "D#3", "E3", "D#3", "E3", "D3"][i]), 0.6, 0.3, 0.45)
        p.play(SHIVER["violas"], at + 3, 5, note(["B3", "A3", "B3", "C4", "B3", "A3"][i]), 0.6, -0.1, 0.5, 0.6)
        if i % 2:
            p.play(SHIVER["violins"], at + 1, 7, note(["", "G#5", "", "A5", "", "G#5"][i]), 0.42, -0.4, 0.4, 0.7)
            p.play(BONES, at + 4, 3.6, note(["", "G#2", "", "A2", "", "G#2"][i]), 0.5, 0.35, 0.5, 0.6)
            p.play(TUBA, at + 4, 3.6, note(["", "G#1", "", "A1", "", "G#1"][i]), 0.5, 0.4, 0.5, 0.6)
        for beat, power in ((0, 0.9), (0.5, 0.5), (4, 0.7), (4.5, 0.42)):
            p.hit("war", at + beat, power, 0.6)
        p.bar(at + 6, "2.3.4.56", "handsoft", 0.7)
    for at, text in ((2, "D#4:.5 G#4:3"), (10, "A4:.5 G#4:.5 D#4:3"), (18, "B4:.5 G#4:.5 E4:3"), (26, "G#3:.5 A3:.5 D#4:3"),
                     (34, "D#5:.5 B4:.5 G#4:3"), (42, "A4:.5 G#4:3")):
        p.line(ZITHER, at, text, 0.7, -0.35, 0.75, 0, 0.7, False, 5)
    p.hit("gongsoft", 0, 0.32, 0.6)
    p.hit("gongsoft", 24, 0.3, 0.6)
    p.rise("swell", 24, 0.2)
    p.rise("swell", 40, 0.22)
    p.rise("roll", 47.9, 0.3)
    return p.mix(True, -20)


# The army behind the gate: the half step above home (A over G#) is Dong Zhuo's, and nobody else's in the game.
IRON = ["G#3:1.5 G#3:.5 D#4:2", "E4:1 D#4:1 A3:2", "G#3:1.5 G#3:.5 B3:1 D#4:1", "A3:1 F#3:1 G#3:2"]


def hulao() -> np.ndarray:
    """A slow march heard from outside the wall."""
    p = Piece(76, 64)
    chords = ["G#m", "G#m", "A", "G#m", "G#m", "E", "A", "G#m"] * 2
    for i, chord in enumerate(chords):
        at, near = i * 4, i >= 8
        low, fifth, third, high, _ = [note(n) for n in CHORDS[chord]]
        # boots: left, right, left, right
        p.bar(at, "9...4...7...4.3.", "war", 0.95 if near else 0.75, room=0.6)
        p.bar(at, "..2...2...2.3.22", "tick", 0.8)
        for k in range(8):
            p.play(SHORT["cellos"], at + k / 2, 1, low if k % 4 else low - 12 if low > 44 else low, 0.7 if k % 2 == 0 else 0.42, 0.3, 0.55, 0.4, False)
        p.play(BASSES, at, 4, low - 12 if low > 44 else low, 0.85, 0.35, 0.5, 0.4)
        p.play(SHIVER["violas"], at, 4, third, 0.34 if near else 0.26, 0, 0.45, 0.6)
        if near:
            p.play(CELLOS, at, 4, fifth, 0.6, 0.3, 0.55)
            p.play(SHIVER["violins"], at, 4, high + 12, 0.26, -0.4, 0.4, 0.7)
            p.bar(at, "9.......7.......", "bass", 0.5, room=0.5)
    for i, part in enumerate(IRON):
        p.line(BONES, i * 4 + 16, part, 0.42, 0.35, 0.6, -12, 0.75)
        p.line(BONES, i * 4 + 48, part, 0.7, 0.35, 0.8, -12, 0.55)
        p.line(TUBA, i * 4 + 48, part, 0.5, 0.4, 0.7, -24, 0.55)
        p.line(HORNS, i * 4 + 48, part, 0.6, -0.25, 0.75, 0, 0.6)
    # one traveller and a zither, in front of all that
    for at, text in ((1, "D#5:.5 B4:.5 G#4:3"), (9, "A4:.5 G#4:.5 E4:3"), (33, "G#4:.5 B4:.5 D#5:1.5 B4:.5 G#4:2"), (41, "C#5:.5 A4:.5 G#4:3")):
        p.line(ZITHER, at, text, 0.95, -0.3, 0.7, 0, 0.6, False, 4)
    for at in (0, 32):
        p.hit("gongsoft", at, 0.34, 0.6)
    p.rise("swell", 32, 0.26)
    p.rise("roll", 48, 0.35)
    p.rise("swell", 64, 0.2)
    return p.mix(True, -20)


# Lu Bu: a call that leaps a whole octave at once and then bites.
WARLORD = ["G#3:1.5 D#4:.5 G#4:2", "A4:1 G#4:.5 F#4:.5 D#4:2", "E4:1.5 F#4:.5 G#4:1 B4:1", "A4:3 G#4:1",
           "C#5:1.5 B4:.5 A4:1 G#4:1", "B4:1.5 A4:.5 G#4:2", "F#4:1 E4:1 D#4:1 F#4:1", "G#4:4"]
WARLORD_CHORDS = ["G#m", "A", "E", "A", "C#m", "E", "D#m", "G#m"]


def lubu() -> np.ndarray:
    """The duel: Red Hare gallops through all of it (long, short, short)."""
    p = Piece(160, 128)
    chords = ["G#5", "G#5", "A", "G#5"] + WARLORD_CHORDS + ["G#5", "A"] * 2 + WARLORD_CHORDS + ["E", "F#", "C#m", "D#m", "E", "F#", "A", "G#5"]
    for i, chord in enumerate(chords):
        at, still, big = i * 4, 12 <= i < 16, i >= 16
        low, fifth, third, high, crown = [note(n) for n in CHORDS[chord]]
        for beat in range(4):
            for k, (late, hard) in enumerate(((0, 1), (0.5, 0.62), (0.75, 0.74))):
                p.play(SHORT["cellos"], at + beat + late, 0.7, low + (12 if beat % 2 and k == 2 else 0), 0.95 * hard, 0.3, 0.85, 0.22, False, 0.004)
                if i > 3 and not still:
                    p.play(SHORT["violas"], at + beat + late, 0.6, (third, fifth, high)[(beat + k) % 3], 0.5 * hard, 0.05, 0.75, 0.25, False, 0.004)
                if big:
                    p.play(SHORT["violins"], at + beat + late, 0.6, (crown, high, high + 12)[(beat + k) % 3], 0.5 * hard, -0.4, 0.8, 0.25, False, 0.004)
        # hooves on the drum, a hammer on one and three
        p.bar(at, "9.57" * 4 if not still else "9.57....9.57....", "war", 1.15, room=0.35)
        p.bar(at, "9.......8.......", "bass", 1.3, room=0.3)
        p.bar(at, ["....8.......8...", "....8.......8.67"][i % 2], "stick", 1.35)
        if i % 4 == 3:
            p.bar(at + 2, "57687989", "tom", 1.15)
        p.play(BASSES, at, 4, low if low < 45 else low - 12, 0.8, 0.35, 0.8, 0.25)
        if i > 3 and not still:
            for spot in (0, 2.5) if i % 2 else (0,):
                p.play(STABS, at + spot, 0.9, low if low > 41 else low + 12, 0.55, 0.35, 0.85, 0.35, False)
        if big:
            pads(p, at, 4, chord, 0.55, 0.75, False)
    for start in (16, 64):
        for i, part in enumerate(WARLORD):
            at, full = start + i * 4, start == 64
            p.line(BONES, at, part, 1.0, 0.3, 0.9, -12, 0.4)
            p.line(HORNS, at, part, 0.85, -0.25, 0.9, 0, 0.45)
            if full:
                p.line(VIOLINS, at, part, 0.75, -0.4, 0.85, 12, 0.45)
                p.line(TUBA, at, part, 0.45, 0.4, 0.8, -24, 0.4)
    # the last climb, step by step, back to the gallop alone
    for i, part in enumerate(("E4:2 G#4:2", "F#4:2 A#4:2", "G#4:2 C#5:2", "A#4:2 D#5:2", "B4:2 E5:2", "C#5:2 F#5:2", "E5:1 D#5:1 C#5:1 A4:1", "G#4:4")):
        p.line(HORNS, 96 + i * 4, part, 0.85, -0.25, 0.9, 0, 0.45)
        p.line(VIOLINS, 96 + i * 4, part, 0.75, -0.4, 0.85, 12, 0.45)
        p.line(BONES, 96 + i * 4, part, 0.7, 0.3, 0.85, -12, 0.4)
    # steel on steel while the brass breathes
    for at, text in ((48, "G#5:.25 F#5:.25 D#5:.25 C#5:.25 B4:.25 C#5:.25 D#5:.5 G#4:2"), (52, "A4:.25 C#5:.25 E5:.25 C#5:.25 A4:.5 G#4:2.5"),
                     (56, "G#4:.25 B4:.25 D#5:.25 F#5:.25 G#5:.25 F#5:.25 D#5:.25 B4:.25 G#5:2"), (60, "C#5:.25 E5:.25 F#5:.25 G#5:.25 B5:.5 G#5:.5 D#5:2"),
                     (8, "E5:.25 C#5:.25 A4:.25 C#5:.25 E5:.5 D#5:2.5")):
        p.line(ZITHER, at, text, 1.0, -0.2, 0.95, 0, 0.35, False, 1.5)
    for at in (0, 16, 64, 96):
        p.hit("gong", at, 0.6, 0.4)
        p.hit("clash", at, 0.5, 0.4)
    for at in (32, 48, 80, 112, 124):
        p.hit("clash", at, 0.34, 0.4)
    for at in (16, 64, 96, 128):
        p.rise("swellwood", at, 0.42)
    p.gliss("glissup", 64, 0.4)
    return p.mix(True, -17)


def chibi() -> np.ndarray:
    """The river at midnight: oars in the drums, water in the cellos, fire in the violins."""
    p = Piece(88, 64)
    chords = ["G#m", "E", "C#m", "D#m", "G#m", "E", "F#", "G#5"] * 2
    for i, chord in enumerate(chords):
        at, near = i * 4, i >= 8
        low, fifth, third, high, crown = [note(n) for n in CHORDS[chord]]
        # a long pull and the lift of the blades
        p.bar(at, "9.....4.7...3.5.", "war", 0.95 if near else 0.75, room=0.55)
        p.bar(at, "....5.......5.35", "tick", 0.8)
        if near:
            p.bar(at, "9.......7..5....", "bass", 0.6, room=0.5)
            p.bar(at, "..6...6...6...67", "stick", 0.7)
        for k, midi in enumerate([low, fifth, third, fifth, high, fifth, third, fifth] * 2):
            p.play(SHORT["cellos"], at + k / 4, 0.6, midi if midi < 64 else midi - 12, 0.62 if k % 4 == 0 else 0.4, 0.3, 0.5, 0.4, False)
        pads(p, at, 4, chord, 0.72 if near else 0.6, 0.55 if near else 0.4, False)
        p.play(SHIVER["violins"], at, 4, crown + (12 if i % 4 == 3 else 0), 0.3 if near else 0.2, -0.4, 0.45, 0.7)
        if near:
            p.play(SHIVER["violas"], at, 4, third, 0.3, 0.1, 0.5, 0.6)
    for i, part in enumerate(THEME):
        p.line(FLUTE, i * 8 + 1, part, 0.42 if i < 2 else 0.3, 0.25, 0.55, 0, 0.75)
        p.line(HORNS, i * 8 + 32, part, 0.62, -0.25, 0.75, -12, 0.6)
        p.line(BONES, i * 8 + 32, part, 0.45, 0.35, 0.7, -12, 0.6)
    for at, text in ((6, "B4:.25 D#5:.25 F#5:.25 G#5:2"), (14, "F#5:.25 D#5:.25 C#5:.25 A#4:2"), (22, "G#4:.25 B4:.25 C#5:.25 E5:2"), (30, "D#5:.5 G#4:1.5"),
                     (38, "G#5:.25 F#5:.25 D#5:.25 B4:2"), (54, "C#5:.25 D#5:.25 F#5:.25 A#5:2")):
        p.line(ZITHER, at, text, 0.9, -0.3, 0.75, 0, 0.55, False, 3)
    p.hit("gongsoft", 0, 0.36, 0.6)
    p.hit("gong", 32, 0.4, 0.5)
    p.rise("swell", 32, 0.3)
    p.rise("swellwood", 64, 0.22)
    p.rise("roll", 64, 0.3)
    return p.mix(True, -20)


# Zhang Liao: one note held like a drawn string, struck again and again, and then it flies.
ARCHER = ["D#4:.5 D#4:.5 D#4:1 G#4:2", "F#4:.5 F#4:.5 F#4:1 B4:2", "C#5:1.5 B4:.5 G#4:1 F#4:1", "D#4:1 F#4:1 G#4:2",
          "G#4:.5 G#4:.5 G#4:1 C#5:2", "B4:.5 B4:.5 B4:1 D#5:2", "E5:1.5 D#5:.5 C#5:1 B4:1", "A#4:1 F#4:1 G#4:2"]
ARCHER_CHORDS = ["G#m", "B", "C#m", "G#m", "C#m", "B", "E", "F#"]


def liao() -> np.ndarray:
    """The duel on the burning deck, in fast sixes: short strings like arrows, brass that answers."""
    p = Piece(144, 128)
    chords = ["G#5", "G#5", "E", "F#"] + ARCHER_CHORDS + ["C#m", "G#m", "E", "D#m"] + ARCHER_CHORDS + ["E", "F#", "G#m", "B", "E", "F#", "C#m", "D#m"]
    for i, chord in enumerate(chords):
        at, still, big = i * 4, 12 <= i < 16, i >= 16
        low, fifth, third, high, crown = [note(n) for n in CHORDS[chord]]
        for k in range(12):
            hard = 1 if k % 3 == 0 else 0.6
            p.play(SHORT["cellos"], at + k / 3, 0.5, low + (12 if k % 6 == 5 else 0), 0.9 * hard, 0.3, 0.85, 0.22, False, 0.004)
            if i > 3 and not still:
                p.play(SHORT["violas"], at + k / 3, 0.5, (third, fifth, high)[k % 3], 0.5 * hard, 0.05, 0.75, 0.25, False, 0.004)
            if big or i == 3:
                p.play(SHORT["violins"], at + k / 3, 0.5, (high, crown, high + 12)[k % 3], 0.5 * hard, -0.4, 0.8, 0.25, False, 0.004)
        third_step = 1 / 3
        p.bar(at, "9.5 7.. 9.5 757" if not still else "9.. ..5 7.. ...", "war", 1.15, third_step, 0.35)
        p.bar(at, "9.. ... 8.. ...", "bass", 1.3, third_step, 0.3)
        p.bar(at, ["... 8.. ... 8..", "... 8.. ... 8.7"][i % 2], "stick", 1.3, third_step)
        if i % 4 == 3:
            p.bar(at + 2, "567 899", "tom", 1.15, third_step)
        p.play(BASSES, at, 4, low if low < 45 else low - 12, 0.8, 0.35, 0.8, 0.25)
        if i > 3 and not still:
            p.play(STABS, at, 0.8, low if low > 41 else low + 12, 0.5, 0.35, 0.85, 0.35, False)
        if big:
            pads(p, at, 4, chord, 0.52, 0.75, False)
    for start in (16, 64):
        for i, part in enumerate(ARCHER):
            at, full = start + i * 4, start == 64
            p.line(HORNS, at, part, 1.0, -0.25, 0.9, 0, 0.45)
            p.line(BONES, at, part, 0.75, 0.3, 0.85, -12, 0.4)
            if full:
                p.line(VIOLINS, at, part, 0.75, -0.4, 0.85, 12, 0.45)
                p.line(TUBA, at, part, 0.45, 0.4, 0.8, -24, 0.4)
    # the string is drawn while everything else holds its breath
    for at, text in ((48, "C#5:1 E5:1 G#5:2"), (52, "D#5:1 B4:1 G#4:2"), (56, "E5:1 G#5:1 B5:2"), (60, "A#5:.5 G#5:.5 F#5:.5 D#5:.5 A#4:2")):
        p.line(ZITHER, at, text, 1.0, -0.2, 0.95, 0, 0.4, False, 2)
        p.line(FLUTE, at, text, 0.42, 0.25, 0.7, 0, 0.5)
    for i, part in enumerate(("G#4:2 B4:2", "A#4:2 C#5:2", "B4:2 D#5:2", "D#5:1 F#5:1 D#5:2", "E5:2 G#5:2", "F#5:2 A#5:2", "G#5:1 E5:1 C#5:2", "D#5:1 A#4:1 F#4:1 A#4:1")):
        p.line(VIOLINS, 96 + i * 4, part, 0.85, -0.4, 0.9, 0, 0.45)
        p.line(HORNS, 96 + i * 4, part, 0.85, -0.25, 0.9, -12, 0.45)
        p.line(BONES, 96 + i * 4, part, 0.6, 0.3, 0.85, -24, 0.4)
    for at in (0, 16, 64, 96):
        p.hit("gong", at, 0.55, 0.4)
        p.hit("clash", at, 0.5, 0.4)
    for at in (32, 48, 80, 112):
        p.hit("clash", at, 0.34, 0.4)
    for at in (16, 64, 96, 128):
        p.rise("swellwood", at, 0.42)
    p.gliss("glissup", 64, 0.4)
    p.gliss("glissdown", 48, 0.3)
    return p.mix(True, -17)


def battle() -> np.ndarray:
    p = Piece(138, 112)
    chords = ["G#m", "G#m", "E", "F#"] * 2 + THEME_CHORDS + ["G#5"] * 4 + THEME_CHORDS
    pattern = [0, 0, 12, 0, 7, 0, 12, 10]
    for i, chord in enumerate(chords):
        at, calm, big = i * 4, 16 <= i < 20, i >= 20
        low, fifth, third, high, crown = [note(n) for n in CHORDS[chord]]
        for k, step in enumerate(pattern):
            p.play(SHORT["cellos"], at + k / 2, 0.9, low + step, 0.95 if k in (0, 3, 6) else 0.68, 0.3, 0.85, 0.22, False, 0.004)
            if i > 3 and not calm:
                p.play(SHORT["violas"], at + k / 2, 0.8, [third, fifth, third, high, third, fifth, high, third][k], 0.52, 0.05, 0.75, 0.25,
                       False, 0.004)
        if big:
            for k in range(16):
                p.play(SHORT["violins"], at + k / 4, 0.6, [high, crown, high + 12, crown][k % 4], 0.34 if k % 4 else 0.5, -0.4, 0.75, 0.25,
                       False, 0.004)
        p.play(BASSES, at, 4, low if low < 45 else low - 12, 0.8, 0.35, 0.8, 0.25)
        # drums: the war drum carries it, the sticks push
        p.bar(at, ["9.....7...9.....", "9.....7...9..7.8"][i % 2], "war", 1.7, room=0.4)
        p.bar(at, "9.........7.....", "bass", 1.2, room=0.3)
        if i > 1:
            p.bar(at, ["..3.7.3...3.7.33", "..3.7.3.3.3.7.57"][i % 2], "stick", 1.3)
        if calm:
            p.bar(at, "9.77.9.77.9.7777", "tom", 0.95)
            p.bar(at, "....8.......8...", "rim", 0.55)
        elif i > 7:
            p.bar(at, "....7.......7..5", "tom", 0.85)
        if i % 4 == 3:
            p.bar(at + 2, "56677889", "tom", 1.1)
        if not calm:
            for spot in ((0, 1.5, 3) if i % 2 == 0 else (0, 1.5)):
                p.play(STABS, at + spot, 0.9, low if low > 41 else low + 12, 0.5, 0.35, 0.8, 0.35, False)
        if 8 <= i < 16 or big:
            pads(p, at, 4, chord, 0.6 if big else 0.42, 0.75, False)
    for start in (32, 80):
        for i, part in enumerate(THEME):
            at, big = start + i * 8, start == 80
            p.line(HORNS, at, part, 0.95, -0.25, 0.85, -12, 0.45)
            p.line(BONES, at, part, 0.62, 0.3, 0.85, -12 if big else -24, 0.4)
            if big:
                p.line(VIOLINS, at, part, 0.75, -0.4, 0.8, 12, 0.45)
                p.line(VIOLINS, at, part, 0.55, -0.35, 0.8, 0, 0.45)
    # a zither run answers the brass while nothing else sings
    for at, text in ((8, "G#5:.25 F#5:.25 D#5:.25 C#5:.25 B4:.5 G#4:2.5"), (24, "D#5:.25 F#5:.25 G#5:.25 B5:.25 G#5:.5 F#5:.5 D#5:2"),
                     (64, "G#4:.25 B4:.25 C#5:.25 D#5:.25 F#5:.25 D#5:.25 C#5:.25 B4:.25 G#4:2"),
                     (68, "D#5:.25 F#5:.25 G#5:.25 F#5:.25 D#5:.25 C#5:.25 B4:.25 G#4:.25 F#4:2"),
                     (72, "G#4:.25 B4:.25 C#5:.25 D#5:.25 F#5:.25 G#5:.25 B5:.25 G#5:.25 F#5:2")):
        p.line(ZITHER, at, text, 0.72, -0.2, 0.9, 0, 0.35, False, 1.5)
    for at in (0, 32, 80):
        p.hit("gong", at, 0.6, 0.4)
        p.hit("clash", at, 0.5, 0.4)
    for at in (16, 48, 64, 96):
        p.hit("clash", at, 0.34, 0.4)
    for at in (32, 80, 112):
        p.rise("swellwood", at, 0.42)
    p.gliss("glissup", 80, 0.4)
    return p.mix(True, -17)


def win() -> np.ndarray:
    p = Piece(100, 11)
    p.bar(0, "9..79.9.9.......", "war", 1.1, room=0.5)
    p.hit("gong", 2, 0.6, 0.5)
    p.hit("clash", 2, 0.55, 0.5)
    p.line(HORNS, 0, "D#4:.75 F#4:.25 G#4:1 B4:6", 0.95, -0.25, 0.85, 0, 0.5)
    p.line(BONES, 0, "D#4:.75 F#4:.25 G#4:1 D#4:6", 0.7, 0.3, 0.85, -12, 0.5)
    pads(p, 2, 6, "B", 0.8, 0.8)
    p.line(VIOLINS, 2, "F#5:6", 0.6, -0.35, 0.8)
    p.gliss("glissup", 2.2, 0.55)
    return fade(p.mix(False, -17), 0.001, 1.5)


def lose() -> np.ndarray:
    p = Piece(60, 7)
    p.hit("gongsoft", 0, 0.9, 0.6)
    p.hit("war", 0, 0.9, 0.6)
    p.line(CELLOS, 0.1, "G#3:1.4 F#3:1.4 E3:3.4", 0.9, 0.3, 0.6, 0, 0.5)
    p.line(VIOLAS, 0.1, "B3:1.4 A#3:1.4 G#3:3.4", 0.7, 0.1, 0.6, 0, 0.5)
    p.line(BASSES, 0.1, "G#2:1.4 F#2:1.4 E2:3.4", 0.9, 0.35, 0.6, 0, 0.4)
    p.line(ZITHER, 1.4, "B4:.5 G#4:.5 D#4:3", 0.6, -0.3, 0.6, 0, 0.6, False, 4)
    return fade(p.mix(False, -19), 0.001, 1.5)


def alert() -> np.ndarray:
    """War horns: they have seen the hero."""
    p = Piece(120, 6)
    for voice, side in ((HORNS, -0.3), (BONES, 0.3)):
        p.line(voice, 0, "G#2:.5 D#3:2.5", 0.95, side, 0.95, 0, 0.6)
    p.bar(0, "9.9.9..7..5.....", "war", 1.0, room=0.5)
    p.hit("clash", 0, 0.3, 0.5)
    for k, name in enumerate(("3yell6", "yell11", "2yell4")):
        p.add(effects.even(effects.speed(effects.pack("yell", name + ".wav"), 0.95 - 0.05 * k)), 0.1 + 0.17 * k, 0.16, 0.6 - 0.6 * k, 0.6)
    return fade(p.mix(False, -17), 0.001, 1.0)


def dragon() -> np.ndarray:
    """Twelve seconds locked to Ultimate.tscn: eyes 2.4, cuts 3.13, 3.55 and 4.27, coil 5.45, release 8.16, victory 9.54."""
    p = Piece(60, 12)
    p.hit("gongsoft", 0, 0.8, 0.6)
    p.play(BASSES, 0, 2.7, note("G#1"), 1, 0.3, 0.7)
    p.play(SHIVER["cellos"], 0, 2.6, note("G#2"), 0.7, 0.3, 0.7)
    p.play(SHIVER["violas"], 0.8, 1.8, note("D#4"), 0.5, 0, 0.6, 0.5)
    for k in range(12):
        p.hit("handsoft" if k < 6 else "hand", 0.2 + k * 0.18, 0.25 + k * 0.05, 0.4)
    p.hit("war", 2.4, 1.0, 0.7)
    p.hit("bell", 2.42, 0.4, 0.7)
    p.play(VIOLINS, 2.4, 0.5, note("D#6"), 0.35, -0.3, 0.6, 0.7)
    for k, at in enumerate((3.13, 3.55, 4.27, 4.63, 4.87, 5.05, 5.2)):
        p.hit("war", at, 1.0, 0.45)
        p.hit("stick", at + 0.12, 0.45, 0.3)
        p.play(STABS, at, 0.4, note(["G#2", "G#2", "B2", "B2", "C#3", "C#3", "D#3"][k]), 0.75, 0.3, 0.85, 0.4, False)
        for voice, up in (("cellos", 0), ("violas", 12), ("violins", 24)):
            p.play(SHORT[voice], at, 0.5, note(["G#2", "G#2", "B2", "B2", "C#3", "C#3", "D#3"][k]) + up, 0.7, 0, 0.85, 0.3, False)
    for k in range(18):
        p.hit("tom", 3.13 + k * 0.12, 0.25 + 0.2 * (k % 3 == 0), 0.3)
    # the dragon coils: everything climbs into the release
    p.hit("gong", 5.45, 0.8, 0.6)
    p.hit("bass", 5.45, 1, 0.5)
    for k, name in enumerate(("G#2", "B2", "C#3", "D#3", "F#3")):
        at = 5.45 + k * 0.54
        p.play(HORNS, at, 0.6, note(name) + 12, 0.6 + k * 0.09, -0.25, 0.75, 0.5)
        p.play(BONES, at, 0.6, note(name), 0.5 + k * 0.08, 0.3, 0.8, 0.5)
        p.play(SHIVER["violins"], at, 0.6, note(name) + 24, 0.4 + k * 0.1, -0.35, 0.8, 0.4)
    for k in range(27):
        p.hit("stick" if k > 12 else "tick", 5.5 + 2.6 * (1 - (1 - k / 27) ** 1.5), 0.2 + 0.02 * k, 0.4)
    p.rise("swellwood", 8.12, 0.7)
    p.gliss("glissup", 8.14, 0.55)
    p.hit("gonghuge", 8.16, 1.0, 0.5)
    p.hit("clash", 8.16, 0.8, 0.5)
    p.hit("war", 8.16, 1.5, 0.6)
    p.hit("bass", 8.16, 1.4, 0.5)
    pads(p, 8.16, 1.4, "G#5", 0.9, 0.9)
    p.play(TUBA, 8.16, 1.4, note("G#1"), 0.9, 0.3, 0.9)
    for name in ("G#3", "D#4", "G#4"):
        p.play(HORNS, 8.16, 1.4, note(name), 0.75, -0.25, 0.9, 0.5)
    for at in (9.54, 9.72, 9.9):
        p.hit("war", at, 1.0, 0.5)
    p.hit("clash", 9.9, 0.5, 0.6)
    pads(p, 9.54, 2.4, "B", 0.95, 0.85)
    p.line(HORNS, 9.54, "F#4:.36 G#4:.18 B4:1.9", 0.95, -0.25, 0.9)
    p.line(BONES, 9.54, "B3:.36 D#4:.18 F#4:1.9", 0.7, 0.3, 0.85)
    return fade(p.mix(False, -15), 0.001, 0.9)


def film() -> np.ndarray:
    """The film's blade and dragon, apart from its music so that each follows its own volume setting."""
    p = Piece(60, 12)
    light, heavy, blows = list(effects.swing1()), list(effects.swing2()), list(effects.hit2())
    for x, at in ((light[0], 3.13 - 0.36), (light[1], 3.55 - 0.36), (heavy[0], 4.27 - 0.52), (heavy[1], 8.12 - 0.52)):
        p.add(x, at, 2.6, 0, 0.3)
    p.add(blows[1], 8.16, 1.3, 0, 0.4)
    p.add(next(effects.dragon()), 5.5, 0.9, 0, 0.3)
    return fade(p.mix(False, -17), 0.001, 0.9)


def film_spear() -> np.ndarray:
    """Zhang Fei's film: a whirl, a thrust, the leap and the stamp, a long breath and the shout that breaks the ground."""
    p = Piece(60, 12)
    light, heavy, blows = list(effects.swing1()), list(effects.swing2()), list(effects.hit2())
    for x, at in ((heavy[1], 3.43 - 0.52), (heavy[0], 3.62 - 0.52), (light[2], 4.74 - 0.36), (heavy[2], 6.05 - 0.52), (light[3], 6.47 - 0.36)):
        p.add(x, at, 2.2, 0, 0.3)
    claps, shouts = list(effects.thunder()), list(effects.roar())
    p.add(blows[2], 6.55, 2.6, 0.1, 0.4)
    p.add(claps[1], 6.55, 1.0, 0, 0.3)
    # The breath swells and stops dead before the voice.
    p.add(fade(effects.whoosh(1.0, 1.06, 950, 0.36), 0.01, 0.05), 7.02, 0.42, 0, 0.1)
    p.add(shouts[1], 8.1, 2.0, 0, 0.5)
    p.add(shouts[0], 8.14, 1.2, 0.2, 0.6)
    p.add(claps[2], 8.16, 1.2, 0, 0.5)
    # Rock breaks out nearer, then farther.
    for n, (at, side) in enumerate(((8.22, -0.4), (8.31, 0.45), (8.4, -0.6))):
        p.add(blows[n], at, 0.8, side, 0.5)
    # In battle the film is cut at 9.7, so the voice has died away by then.
    x = p.mix(False, -17)
    t = np.arange(len(x)) / RATE
    return fade(x * np.interp(t, (8.9, 9.6), (1, 0.12))[:, None], 0.001, 0.9)


def film_lance() -> np.ndarray:
    """Zhao Yun's film: three strokes, a draw of steel, seven passes from side to side and the star that breaks into spears."""
    p = Piece(60, 12)
    light, heavy, blows = list(effects.swing1()), list(effects.swing2()), list(effects.hit2())
    for x, at in ((light[0], 2.99 - 0.36), (light[1], 3.15 - 0.36), (heavy[0], 3.5 - 0.52), (heavy[2], 4.2 - 0.52)):
        p.add(x, at, 2.3, 0, 0.3)
    p.add(next(effects.forge())[int(0.2 * RATE):], 5.5, 0.35, 0.2, 0.4)
    for n in range(8):
        # Every pass is a little higher than the one before.
        p.add(speed(light[n % 4], 1.05 + 0.05 * n), 6.6 + 0.19 * n - 0.33, 2.4, 0.7 * (-1) ** n, 0.35)
    p.add(speed(blows[0], 1.25), 8.14, 1.6, 0, 0.5)
    p.add(list(effects.thunder())[1], 8.16, 0.7, 0, 0.5)
    p.hit("bell", 8.17, 1.1, 0.6, 1.5)
    p.gliss("glissdown", 8.75, 0.35)
    for n, side in enumerate((-0.5, 0.5, -0.2, 0.3)):
        p.add(speed(light[n], 1.5), 8.2 + 0.07 * n - 0.24, 1.2, side, 0.5)
    # In battle the film is cut at 9.7, so everything has died away by then.
    x = p.mix(False, -21.5)
    t = np.arange(len(x)) / RATE
    return fade(x * np.interp(t, (8.9, 9.6), (1, 0.12))[:, None], 0.001, 0.9)


def boss() -> np.ndarray:
    """Juhani Junkala's finished track (CC0). Bars 18 to 36 of 45: the two bars that match best, for a shorter loop."""
    url = "https://opengameart.org/sites/default/files/Juhani%20Junkala%20-%20Epic%20Boss%20Battle%20%5BSeamlessly%20Looping%5D.wav"
    x = load(str(fetch(url, CACHE / "packs/boss.wav")))
    bar, lap = len(x) // 45, RATE // 25
    x, before = x[18 * bar:36 * bar].copy(), x[18 * bar - lap:18 * bar]
    ramp = np.sqrt(np.linspace(0, 1, lap))[:, None]
    x[-lap:] = x[-lap:] * ramp[::-1] + before * ramp
    return limit(x * 10 ** ((-17 - loudness(x)) / 20))


LENGTHS = {"village": 64 * 60 / 76, "field": 50, "camp": 48, "battle": 112 * 60 / 138, "hulao": 64 * 60 / 76, "lubu": 48, "chibi": 64 * 60 / 88, "liao": 128 * 60 / 144}
if __name__ == "__main__":
    for name in sys.argv[1:] or ["village", "field", "camp", "hulao", "battle", "boss", "lubu", "chibi", "liao", "dragon", "film", "film_spear", "film_lance", "win", "lose", "alert"]:
        x = globals()[name]()
        if name in LENGTHS:
            assert abs(len(x) / RATE - LENGTHS[name]) < 0.001
        assert np.abs(x).max() <= 0.81, name
        # Chapters that are downloaded apart bring their own music along.
        save(x, ("../hulao/" if name in ("hulao", "lubu") else "../chibi/" if name in ("chibi", "liao") else "") + ("music_" if name not in ("film", "film_spear", "film_lance", "win", "lose", "alert") else "") + name + ".ogg", 4)
        print(f"{name}: {len(x) / RATE:.2f} s, {loudness(x):.1f} LUFS, peak {np.abs(x).max():.2f}")
