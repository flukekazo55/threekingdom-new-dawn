"""Original battle sounds, synthesized from noise and sine waves. python3 art/effects.py"""
from array import array
from math import exp, pi, sin, tanh, tau
from pathlib import Path
from random import Random
import wave

RATE = 22050
OUT = Path(__file__).parent.parent/'game/assets/audio'


def noise(rng, cutoff):
    """One-pole low-passed noise. cutoff is a function of time in Hz."""
    level = 0.
    def sample(t):
        nonlocal level
        k = 1-exp(-tau*cutoff(t)/RATE)
        level += k*(rng.uniform(-1,1)-level)
        return level
    return sample


def save(name, seconds, voice, peak):
    data = [voice(n/RATE) for n in range(round(seconds*RATE))]
    loudest = max(map(abs,data))
    tail = .02*RATE
    out = array('h',[round(32767*peak*v/loudest*min(1,(len(data)-n)/tail,n/12)) for n,v in enumerate(data)])
    with wave.open(str(OUT/f'{name}.wav'),'wb') as wav:
        wav.setparams((1,2,RATE,0,'NONE','not compressed'))
        wav.writeframes(out.tobytes())


def ring(t, partials, decay):
    return sum(g*sin(tau*f*t)*exp(-t*(decay+k*6)) for k,(f,g) in enumerate(partials))


def swing(seed, pitch, length):
    """Air rushing past the blade: a band of noise that rises, then falls."""
    rng = Random(seed)
    arc = lambda t: sin(pi*min(1,t/length))
    high, low = noise(rng,lambda t:pitch*(.5+arc(t))), 0.
    def voice(t):
        nonlocal low
        v = high(t)
        low += .06*(v-low)
        return (v-low)*arc(t)**2
    return voice


def cut(seed, thud, bright):
    a,b = noise(Random(seed),lambda t:1300), noise(Random(seed+1),lambda t:7000)
    return lambda t: (tanh(2.2*sin(tau*(thud*t+3.2*(1-exp(-34*t))))*exp(-17*t)) + 2.6*a(t)*exp(-26*t)
                      + bright*b(t)*exp(-48*t) + .22*bright*ring(t,[(2130,1),(3340,.6),(5120,.4)],19))


def clang(seed):
    a = noise(Random(seed),lambda t:6000)
    return lambda t: (ring(t,[(612,.7),(1433,1),(2241,.8),(3672,.6),(5210,.4)],9)+1.4*a(t)*exp(-70*t)
                      + .9*sin(tau*140*t)*exp(-28*t))


def step(seed, cutoff, body):
    a = noise(Random(seed),lambda t:cutoff)
    return lambda t: a(t)*(exp(-46*t)+.45*exp(-((t-.055)*62)**2)) + body*sin(tau*84*t)*exp(-52*t)


def tune(notes, decay=.32):
    """Plucked strings over a soft drum."""
    def voice(t):
        v = 0.
        for at,f,g in notes:
            u = t-at
            if u > 0:
                v += g*min(1,u*220)*exp(-u/decay)*(sin(tau*f*u)+.4*sin(tau*2.003*f*u)*exp(-4*u)+.2*sin(tau*3*f*u)*exp(-9*u))
                v += .5*g*sin(tau*(70*u+1.6*(1-exp(-30*u))))*exp(-12*u)
        return v
    return voice


def twang(t):
    a = 220*t+9*(1-exp(-22*t))
    return (sin(tau*a)+.5*sin(tau*2.01*a))*exp(-19*t)+.7*air(t)*exp(-((t-.05)*24)**2)


def grunt(t):
    f = 168*t-90*t*t
    throat = sum(sin(tau*k*f)/k*g for k,g in [(1,1),(2,1.3),(3,1.5),(4,.9),(5,.6),(6,.3)])
    return throat*min(1,t*60)*exp(-9*t)+1.1*air(t)*exp(-16*t)


if __name__ == '__main__':
    air = noise(Random(5),lambda t:3800)
    save('swing1',.24,swing(11,2600,.24),.42)
    save('swing2',.3,swing(12,1900,.3),.46)
    save('hit1',.3,cut(21,72,.9),.8)
    save('hit2',.34,cut(22,58,1.2),.86)
    save('block',.5,clang(31),.6)
    save('hurt',.3,grunt,.62)
    save('arrow',.26,twang,.42)
    save('step_stone',.12,step(41,2100,.5),.24)
    save('step_grass',.15,step(42,4600,.16),.2)
    save('alert',.42,tune([(0,196,1),(.09,293.66,1)],.16),.5)
    low, crack = noise(Random(61),lambda t:900*exp(-3*t)+90), noise(Random(62),lambda t:9000)
    save('thunder',1.1,lambda t:tanh(9*low(t)*exp(-3.4*t)+3*crack(t)*exp(-34*t)+.5*sin(tau*(46*t+2*(1-exp(-20*t))))*exp(-5*t)),.7)
    # A cracked temple bell under a rising growl.
    growl = noise(Random(63),lambda t:420+500*min(1,t*2))
    save('roar',1.5,lambda t:ring(t,[(98,1),(196.6,.7),(261,.55),(392.8,.35),(523,.2)],1.6)*min(1,t*300)
         +2.6*growl(t)*sin(pi*min(1,t/1.1))**2*(1+.5*sin(tau*31*t)),.7)
    breath = noise(Random(64),lambda t:1200+2600*exp(-6*t))
    save('fire',.5,lambda t:breath(t)*min(1,t*40)*exp(-6*t)*(1+.4*sin(tau*23*t)),.5)
    save('heal',.7,tune([(0,587.33,1),(.09,739.99,.9),(.18,880,1)],.2),.42)
    save('win',2.4,tune([(0,293.66,1),(.16,329.63,.9),(.32,440,1),(.48,587.33,1.1),(.8,493.88,.7),(.96,587.33,1.2)],.42),.62)
    save('lose',2.2,tune([(0,293.66,1),(.3,246.94,1),(.62,220,1),(1.0,146.83,1.3)],.5),.6)
