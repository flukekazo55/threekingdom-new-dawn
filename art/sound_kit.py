"""Recorded instruments, hall reverb and mastering shared by score.py and effects.py.

Run both with the project's own Python: .ai/venv/bin/python art/score.py
The recordings (CC0, see ASSETS.md) are fetched once into .ai/cache/sound and never shipped as they are.
"""
import functools
import glob
import json
import re
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, resample, sosfilt

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".ai/cache/sound"
OUT = ROOT / "game/assets/audio"
RATE = 44100
FFMPEG = glob.glob(str(ROOT / ".ai/venv/lib/python3*/site-packages/imageio_ffmpeg/binaries/ffmpeg*"))[0]
REPOS = {"vcsl": "sgossner/VCSL", "vsco": "sgossner/VSCO-2-CE"}
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
random = np.random.default_rng(214)


def fetch(url: str, path: Path) -> Path:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=600) as reply:
            data = reply.read()
        path.write_bytes(data)
    return path


@functools.cache
def index(library: str) -> list[str]:
    url = f"https://api.github.com/repos/{REPOS[library]}/git/trees/master?recursive=1"
    return [item["path"] for item in json.loads(fetch(url, CACHE / f"{library}.json").read_text())["tree"]]


def find(library: str, pattern: str) -> list[str]:
    return [f"{library}:{path}" for path in index(library) if re.search(pattern, path)]


@functools.cache
def load(name: str) -> np.ndarray:
    """Stereo samples of 'library:path in its repository', or of any file path."""
    library, _, path = name.partition(":")
    if library in REPOS:
        url = f"https://raw.githubusercontent.com/{REPOS[library]}/master/{urllib.parse.quote(path)}"
        name = str(fetch(url, CACHE / library / path))
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", name, "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def level(x: np.ndarray, window: float = 0.01) -> np.ndarray:
    return np.sqrt(np.maximum(uniform_filter1d((x * x).mean(1), max(1, int(window * RATE))), 0))


def speed(x: np.ndarray, rate: float) -> np.ndarray:
    """Tape speed: higher is shorter and brighter."""
    if abs(rate - 1) < 1e-4:
        return x
    at = np.arange(0, len(x) - 1, rate)
    return np.stack([np.interp(at, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)


def band(x: np.ndarray, low: float = 0, high: float = 0, order: int = 2) -> np.ndarray:
    """Keep what is above low and below high (Hz)."""
    if low:
        x = sosfilt(butter(order, low, "high", fs=RATE, output="sos"), x, 0)
    return sosfilt(butter(order, high, "low", fs=RATE, output="sos"), x, 0) if high else x


def fade(x: np.ndarray, start: float = 0.002, end: float = 0.02) -> np.ndarray:
    x = x.copy()
    a, b = min(len(x), int(start * RATE)), min(len(x), int(end * RATE))
    if a:
        x[:a] *= np.linspace(0, 1, a)[:, None]
    if b:
        x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]
    return x


def attack(x: np.ndarray, share: float = 0.1) -> int:
    e = level(x)
    return int(np.argmax(e > e.max() * share))


def pan(x: np.ndarray, side: float) -> np.ndarray:
    """-1 left .. 1 right, constant power, keeping the recording's own width."""
    angle = (side + 1) * np.pi / 4
    return x * np.array([np.cos(angle), np.sin(angle)]) * np.sqrt(2)


def pitch_of(x: np.ndarray, near: float) -> float:
    """Exact pitch (MIDI) of a recording whose nominal note is known."""
    start = attack(x, 0.9)
    part = x[start + 2000:start + 34768].mean(1)
    power = np.abs(np.fft.rfft(part * np.hanning(len(part)), 1 << 19)) ** 2
    hz = np.fft.rfftfreq(1 << 19, 1 / RATE)
    best = max((sum(np.interp(h * f, hz, power) ** 0.5 / h for h in (1, 2, 3)), f)
               for f in 440 * 2 ** ((near - 69 + np.arange(-0.8, 0.8, 0.02)) / 12))
    return 69 + 12 * np.log2(best[1] / 440)


class Voice:
    """One sampled instrument. Files name their note one octave low (C3 = middle C)."""

    def __init__(self, library: str, pattern: str, loud: str = "", soft: str = "", tuned: bool = True):
        self.zones: dict[int, dict[str, list[str]]] = {}
        self.fine: dict[str, float] = {}
        self.tuned = tuned
        self.turn = 0
        for name in find(library, pattern):
            note = re.search(r"(?:^|[_/])([A-Ga-g]#?)(\d)_", name)
            midi = NOTES.index(note[1].upper()) + 12 * (int(note[2]) + 2)
            kind = "loud" if loud and re.search(loud, name) else "soft" if not soft or re.search(soft, name) else ""
            if kind:
                self.zones.setdefault(midi, {}).setdefault(kind, []).append(name)

    @functools.cache
    def sample(self, name: str, midi: int) -> tuple[np.ndarray, float]:
        x = load(name)
        x = x / (level(x, 0.3).max() * 6 + 1e-9)
        return x, midi if self.tuned else pitch_of(x, midi)

    def play(self, midi: float, length: float, force: float, sustain: bool) -> np.ndarray:
        kind = "loud" if force > 0.6 else "soft"
        usable = [z for z in self.zones if kind in self.zones[z]] or list(self.zones)
        zone = min(usable, key=lambda z: (abs(z - midi), z))
        names = self.zones[zone].get(kind) or next(iter(self.zones[zone].values()))
        self.turn += 1
        x, true = self.sample(names[self.turn % len(names)], zone)
        # Into the sound: bows and breath start slowly, and a late note sounds like a cheap keyboard.
        x = x[max(0, attack(x, 0.35 if sustain else 0.12) - int(0.004 * RATE)):]
        x = speed(x, 2 ** ((midi - true) / 12))
        need = int(length * RATE)
        if sustain:
            while len(x) < need + RATE // 2:  # longer than the recording: cross into its middle again
                lap = min(RATE // 2, len(x) // 4)
                body = x[len(x) // 4:int(len(x) * 0.8)]
                ramp = np.linspace(0, 1, lap)[:, None] ** 0.5
                keep = x[:int(len(x) * 0.8)]
                x = np.concatenate([keep[:-lap], keep[-lap:] * ramp[::-1] + body[:lap] * ramp, body[lap:]])
            x = fade(x[:need + int(0.16 * RATE)], min(0.09, length / 4), 0.2)
        else:
            x = fade(x[:need], 0.001, min(0.25, length / 2))
        return x * force ** 1.5


@functools.cache
def hall(seconds: float = 2.6, bright: float = 5200) -> np.ndarray:
    """A stereo hall: early reflections, then a tail whose highs die first."""
    noise = np.random.default_rng(7)
    size = int(seconds * RATE)
    t = np.arange(size) / RATE
    tail = np.zeros((size, 2))
    for low, high, life in ((0, 250, 1.1), (250, 1200, 1.0), (1200, 3500, 0.7), (3500, bright * 2, 0.4)):
        tail += band(noise.standard_normal((size, 2)), low, high) * np.exp(-6.9 * t / (seconds * life))[:, None]
    tail *= np.minimum(1, t / 0.03)[:, None]
    for _ in range(14):
        tail[int(noise.uniform(0.008, 0.07) * RATE), noise.integers(2)] += noise.uniform(-1, 1) * 9
    return tail / np.sqrt((tail ** 2).sum(0).mean())


def wet(x: np.ndarray, amount: float, seconds: float = 2.6) -> np.ndarray:
    """x with its room; the result is longer by the tail."""
    room = np.concatenate([np.zeros((int(0.018 * RATE), 2)), hall(seconds)])
    tail = np.stack([fftconvolve(x[:, c], room[:, c]) for c in (0, 1)], 1)
    tail = band(tail, 160) * amount
    tail[:len(x)] += x
    return tail


def limit(x: np.ndarray, ceiling: float = 0.8) -> np.ndarray:
    reach = int(0.004 * RATE)
    gain = np.minimum(1, ceiling / np.maximum(np.abs(x).max(1), 1e-9))
    gain = uniform_filter1d(minimum_filter1d(gain, reach * 2 + 1), reach)
    return x * gain[:, None]


def loudness(x: np.ndarray) -> float:
    """Integrated LUFS by ffmpeg."""
    log = subprocess.run([FFMPEG, "-hide_banner", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-", "-af", "ebur128",
                          "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])


def save(x: np.ndarray, name: str, quality: float = 4, mono: bool = False) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    codec = ["-c:a", "pcm_s16le"] if name.endswith(".wav") else ["-c:a", "libvorbis", "-q:a", str(quality)]
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-", "-map_metadata", "-1",
                    "-fflags", "+bitexact", "-flags:a", "+bitexact", *(["-ac", "1"] if mono else []), *codec, str(OUT / name)],
                   input=x.astype(np.float32).tobytes(), check=True)


class Track:
    """A piece being written: a dry part and a part that goes to the hall."""

    def __init__(self, seconds: float):
        self.size = int(round(seconds * RATE))
        self.dry = np.zeros((self.size + 12 * RATE, 2))
        self.send = np.zeros_like(self.dry)

    def add(self, x: np.ndarray, at: float, gain: float = 1, side: float = 0, room: float = 0.3) -> None:
        start = int(round(at * RATE))
        if start < 0:
            x, start = x[-start:], 0
        x = pan(x, side)[:len(self.dry) - start] * gain
        self.dry[start:start + len(x)] += x
        self.send[start:start + len(x)] += x * room

    def mix(self, loop: bool, target: float) -> np.ndarray:
        x = self.dry + wet(self.send, 1)[:len(self.dry)] - self.send
        x = band(x, 28)
        x += band(x, 5000) * 0.45  # a little air: halls and old recordings are dull on small speakers
        if loop:  # what rings past the end belongs over the beginning
            extra = x[self.size:]
            x = x[:self.size].copy()
            x[:len(extra)] += extra
            x = np.concatenate([x, x, x])
        for _ in range(2):
            x = limit(np.tanh(x * 10 ** ((target - loudness(x)) / 20) * 0.9) / 0.9)
        return x[self.size:self.size * 2] if loop else x[:self.size]
