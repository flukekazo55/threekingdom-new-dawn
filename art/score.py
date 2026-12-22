"""Original 12-second score. Synthesize a string, bells, war drums and blade swishes."""
from array import array
from math import exp, pi, sin, tau, tanh
from random import Random
from pathlib import Path
import wave

RATE = 44100
mix = [0.] * (12 * RATE)
rng = Random(178)


def note(start, f, gain, decay, kind):
    offset = round(start * RATE)
    noise = 0.
    for n in range(min(len(mix)-offset, int(RATE*decay*6))):
        t = n/RATE
        a = tau*f*t
        noise = noise*.81 + rng.uniform(-.19,.19)
        if kind == 'drum':
            v = sin(a+7*(1-exp(-41*t))) + .41*sin(1.51*a) + noise*exp(-19*t)
        elif kind == 'blade':
            v = 2*noise + .12*sin(a*(1+2*t))
        elif kind == 'bell':
            v = .6*sin(a)+.27*sin(2.763*a)+.14*sin(4.15*a)
        else:
            v = sin(a+.015*sin(t*29))+.36*sin(a*2.002)+.23*sin(a*3)*exp(-6*t)
        mix[offset+n] += min(1,t*(13 if kind == 'blade' else 310))*exp(-t/decay)*gain*v


for t in (0.03, 1.6, 2.4, 3.15, 3.73, 4.39, 4.59, 5.6, 6.2, 6.65, 7.1, 7.42, 7.66, 7.82, 8.15, 8.31, 9.6, 10.8):
    note(t, 58 if t < 7.9 else 45, .52 if t in (4.59,8.15,9.6) else .28,.24,'drum')
for t,f in [(0,146.83),(.42,220),(.81,293.66),(1.6,329.63),(1.89,440),(2.43,293.66),
            (3.14,220),(3.73,246.94),(4.6,146.83),(5.54,220),(5.92,293.66),
            (6.36,329.63),(6.8,440),(7.2,493.88),(7.64,587.33),(8.16,73.42),
            (9.6,146.83),(9.96,220),(10.36,293.66),(10.84,440)]:
    note(t,f,.17,.62,'string')
for t in (0.05,2.43,4.58,6.41,8.16,10.85):
    note(t,880 if t < 8 else 587.33,.14,1.1,'bell')
for t in (2.97,3.54,4.32,5.75,6.82,7.84,8.06,8.42):
    note(t,145,.42,.19 if t < 7 else .42,'blade')
out = array('h')
for i,v in enumerate(mix):
    fade = min(1,(len(mix)-i)/(RATE*.65))
    for lag in (.133,.194):
        delay = round(lag*RATE)
        echo = mix[i-delay] if i >= delay else 0.
        out.append(int(29500*fade*tanh(1.24*(v+echo*.21))))
with wave.open(str(Path(__file__).parent.parent / 'game/assets/audio/dragon.wav'), 'wb') as wav:
    wav.setparams((2,2,RATE,0,'NONE','not compressed'))
    wav.writeframes(out.tobytes())
