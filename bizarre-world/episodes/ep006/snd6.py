"""EP006 sound additions (episode level, engine/audio2.py untouched): extra SFX kinds and ambience beds, hooked in by wrapping
audio2.sfx_v2 and audio2.ambience. All synthesized here (own material).

SFX kinds: wings (heavy dragon wing beats), roar (distant, low), growl, claws (on stone), gravel, kid_breath, thud_body,
           cap_land, imp_patter, chirp_imp, tear_open (the ground rips, suction), bed_bounce, rip_paper (calendar),
           coin, splash, crowd_cheer, sneeze_hit, keys (typing), beep_err, click_big, server_hum_up, pulse_up (level up),
           spoon_clink, dog_jump, whoosh_split
Ambience kinds: shadow (wind over rock, lava bubbling, far growls, crackling embers), square (crowd murmur, birds),
                control (server fans, mains hum, tiny relay ticks), dawn (birds, soft wind, far traffic)"""
import math

import numpy as np

import audio2 as A2
from sounddesign import SR, secs, tvec, filt, reverb, env_ad, midi, click, bird_chirp

_sfx0 = A2.sfx_v2
_amb0 = A2.ambience


def _noise(r, n, lo, hi):
    return filt(r.standard_normal(n), lo=lo, hi=hi)


def wings(r, beats=3, gap=0.42):
    """Big leathery wing beats: a low air 'whump' with a cloth flutter on each down-stroke."""
    x = np.zeros(secs(beats * gap + 0.8))
    for j in range(beats):
        n = secs(0.55)
        t = np.arange(n) / SR
        whump = _noise(r, n, 40, 380) * np.exp(-((t - 0.12) / 0.09) ** 2) * 1.6
        flut = _noise(r, n, 600, 3200) * env_ad(n, 0.04, 0.35) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * t)) * 0.35
        i0 = secs(j * gap * r.uniform(0.92, 1.08))
        x[i0:i0 + n] += (whump + flut)[:len(x) - i0] * (1.0 - 0.12 * j)
    return reverb(x, 1.4, 0.3, seed=int(r.integers(1000)))


def roar(r, d=1.6):
    t = tvec(d)
    f0 = 70 + 25 * np.sin(2 * np.pi * 1.3 * t) * env_ad(len(t), 0.3, 1.0)
    saw = sum(np.sin(2 * np.pi * np.cumsum(f0 * h) / SR) / h for h in range(1, 7))
    rasp = _noise(r, len(t), 200, 1800) * 0.5
    x = (saw * 0.6 + rasp) * env_ad(len(t), 0.25, d - 0.3) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t))
    return reverb(filt(x, lo=40, hi=2200), 2.0, 0.45, seed=int(r.integers(1000)))


def growl(r, d=0.9):
    t = tvec(d)
    f0 = 95 + 15 * np.sin(2 * np.pi * 3 * t)
    am = 0.6 + 0.4 * (np.sin(2 * np.pi * 24 * t) > 0)
    x = sum(np.sin(2 * np.pi * np.cumsum(f0 * h) / SR) / h for h in range(1, 5)) * am + _noise(r, len(t), 150, 900) * 0.4
    return reverb(filt(x, lo=60, hi=1500) * env_ad(len(t), 0.12, d - 0.15), 0.8, 0.25, seed=int(r.integers(1000)))


def scrape(r, d=0.5, lo=1500, hi=6000):
    n = secs(d)
    t = np.arange(n) / SR
    grain = (r.random(n) > 0.995).astype(float) * r.uniform(0.5, 1, n)
    return (filt(grain, lo=lo, hi=hi) * 3 + _noise(r, n, lo, hi) * 0.15) * env_ad(n, 0.02, d - 0.05) * (1 + 0.5 * np.sin(2 * np.pi * 11 * t))


def ksweep(f0, f1, d, r=None, decay=None):
    t = tvec(d)
    f = f0 * (f1 / f0) ** (t / d)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return x * (np.exp(-t / decay) if decay else env_ad(len(t), 0.005, d - 0.01))


def _mine(kind, s):
    r = np.random.default_rng(s + 600)
    if kind == "wings":
        return wings(r), 0.55
    if kind == "roar":
        return roar(r), 0.32
    if kind == "growl":
        return growl(r), 0.3
    if kind == "claws":
        x = np.zeros(secs(0.9))
        for j in range(4):
            c = scrape(r, 0.16, 1800, 7000)
            i0 = secs(j * 0.19 + r.uniform(0, 0.05))
            x[i0:i0 + len(c)] += c[:len(x) - i0]
        return x, 0.35
    if kind == "gravel":
        return scrape(r, 0.7, 300, 3000), 0.4
    if kind == "kid_breath":                                       # three quick, out-of-breath pants (no voice)
        x = np.zeros(secs(1.3))
        for j in range(3):
            n = secs(0.22)
            b = _noise(r, n, 500, 2600) * env_ad(n, 0.03, 0.18)
            i0 = secs(j * 0.38)
            x[i0:i0 + n] += b
        return x, 0.12
    if kind == "thud_body":
        t = tvec(0.6)
        x = np.sin(2 * np.pi * np.cumsum(80 * np.exp(-t * 6) + 45) / SR) * np.exp(-t / 0.12)
        return x + _noise(r, len(t), 200, 2500) * np.exp(-t / 0.05) * 0.6 + scrape(r, 0.6, 400, 3000)[:len(t)] * 0.5, 0.42
    if kind == "cap_land":
        t = tvec(0.25)
        return _noise(r, len(t), 400, 2500) * np.exp(-t / 0.03) + np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.04) * 0.5, 0.18
    if kind == "imp_patter":                                       # quick light scuttle on stone
        x = np.zeros(secs(0.8))
        for j in range(7):
            c = _noise(r, secs(0.03), 1500, 6000) * np.hanning(secs(0.03))
            i0 = secs(j * 0.1 + r.uniform(0, 0.03))
            x[i0:i0 + len(c)] += c
        return x, 0.25
    if kind == "chirp_imp":                                        # curious little creature trill (not a word)
        t = tvec(0.45)
        f = 700 + 500 * np.sin(2 * np.pi * 7 * t) * (t / 0.45) + 300 * t
        return reverb(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(t), 0.03, 0.35) * 0.7, 0.5, 0.2, seed=s), 0.12
    if kind == "tear_open":                                        # the ground rips + suction swell
        t = tvec(1.2)
        rip = _noise(r, len(t), 600, 6000) * np.exp(-t / 0.18) * (r.random(len(t)) > 0.4)
        suck = _noise(r, len(t), 80, 700) * env_ad(len(t), 0.5, 0.6) * 1.3
        sub = np.sin(2 * np.pi * np.cumsum(40 + 40 * t) / SR) * env_ad(len(t), 0.3, 0.8)
        return reverb(rip + suck + sub, 1.0, 0.35, seed=s), 0.42
    if kind == "bed_bounce":
        t = tvec(0.5)
        spring_ = np.sin(2 * np.pi * (220 + 60 * np.sin(2 * np.pi * 9 * t)) * t) * np.exp(-t / 0.15) * 0.3
        return spring_ + np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 5) + 50) / SR) * np.exp(-t / 0.1), 0.35
    if kind == "rip_paper":                                        # calendar page torn off
        n = secs(0.32)
        x = _noise(r, n, 1200, 8000) * (r.random(n) > 0.55) * env_ad(n, 0.02, 0.28)
        return x, 0.16
    if kind == "coin":
        t = tvec(0.6)
        return (np.sin(2 * np.pi * 2600 * t) + 0.6 * np.sin(2 * np.pi * 3900 * t)) * np.exp(-t / 0.15) * (1 + (t > 0.09) * 0.6), 0.12
    if kind == "splash":
        n = secs(0.7)
        t = np.arange(n) / SR
        x = _noise(r, n, 300, 6000) * np.exp(-t / 0.15) + sum(np.sin(2 * np.pi * r.uniform(500, 1400) * t) * np.exp(-(t - d) * 30) * (t > d)
                                                              for d in r.uniform(0.05, 0.4, 6)) * 0.3
        return x, 0.35
    if kind == "crowd_cheer":
        n = secs(2.2)
        t = np.arange(n) / SR
        bab = _noise(r, n, 300, 3000) * (0.6 + 0.4 * filt(np.abs(r.standard_normal(n)), hi=8) * 3)
        claps = np.zeros(n)
        for _ in range(60):
            i0 = int(r.uniform(0, n - 600))
            claps[i0:i0 + 300] += r.standard_normal(300) * np.exp(-np.arange(300) / 40)
        return (bab + filt(claps, lo=800, hi=6000) * 0.6) * env_ad(n, 0.25, 1.9), 0.22
    if kind == "sneeze_hit":                                       # comic, non-verbal sneeze burst
        t = tvec(0.5)
        x = _noise(r, len(t), 800, 5000) * np.exp(-((t - 0.25) / 0.05) ** 2) + np.sin(2 * np.pi * 200 * t) * np.exp(-((t - 0.25) / 0.04) ** 2)
        return reverb(x, 0.5, 0.2, seed=s), 0.25
    if kind == "keys":
        x = np.zeros(secs(0.7))
        for j in range(4):
            c = click(s + j) * 0.8
            i0 = secs(j * 0.15 + r.uniform(0, 0.03))
            x[i0:i0 + len(c)] += c[:len(x) - i0]
        return x, 0.22
    if kind == "beep_err":
        t = tvec(0.5)
        return np.sign(np.sin(2 * np.pi * 880 * t)) * ((t % 0.25) < 0.12) * 0.4, 0.06
    if kind == "click_big":                                        # the CONFIRM click: hard, dry, final
        t = tvec(0.3)
        x = np.sin(2 * np.pi * 1600 * t) * np.exp(-t / 0.006) + np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 20) + 40) / SR) * np.exp(-t / 0.06)
        return x, 0.55
    if kind == "server_hum_up":
        t = tvec(1.5)
        return np.sin(2 * np.pi * 120 * t) * env_ad(len(t), 0.8, 0.6) * 0.5 + _noise(r, len(t), 1000, 4000) * env_ad(len(t), 1.0, 0.4) * 0.2, 0.2
    if kind == "pulse_up":                                         # level up: bright rising arpeggio + bloom
        t = tvec(1.4)
        x = sum(np.sin(2 * np.pi * midi(m) * t) * env_ad(len(t), 0.01 + 0.08 * j, 1.0 - 0.1 * j) * (t > 0.08 * j)
                for j, m in enumerate((72, 76, 79, 84, 88)))
        return reverb(x * 0.25 + ksweep(200, 1200, 1.4) * 0.15, 1.2, 0.35, seed=s), 0.3
    if kind == "spoon_clink":
        t = tvec(0.3)
        return (np.sin(2 * np.pi * 3100 * t) + 0.5 * np.sin(2 * np.pi * 4700 * t)) * np.exp(-t / 0.05), 0.1
    if kind == "dog_jump":
        t = tvec(0.6)
        land = np.sin(2 * np.pi * np.cumsum(110 * np.exp(-np.maximum(0, t - 0.35) * 8) + 60) / SR) * np.exp(-np.maximum(0, t - 0.35) / 0.06) * (t > 0.35)
        return land + _noise(r, len(t), 1500, 5000) * env_ad(len(t), 0.05, 0.2) * 0.3, 0.3
    if kind == "whoosh_split":
        n = secs(0.5)
        return _noise(r, n, 500, 5000) * np.hanning(n) * (1 + np.linspace(0, 1, n)), 0.18
    return None


def sfx_v2(kind, s):
    v = _mine(kind, s)
    if v is None:
        return _sfx0(kind, s)
    x, g = v
    return x / max(1e-6, float(np.abs(x).max())), g          # every new kind peaks at 1; the gain sets its level


def ambience(kind, dur, seed=0):
    r = np.random.default_rng(seed + 900)
    n = secs(dur)
    if kind == "shadow":                                           # wind over rock, lava, embers, far growls
        out = np.zeros((n, 2))
        t = np.arange(n) / SR
        w = _noise(r, n, 90, 900) * (0.65 + 0.35 * np.sin(2 * np.pi * 0.23 * t + seed))
        out += np.stack([w, np.roll(w, 900)], 1) * 0.09
        rum = _noise(r, n, 25, 120)
        out += np.stack([rum, rum], 1) * 0.12
        A2._events(out, r, dur, 0.5, lambda k: _noise(np.random.default_rng(k), secs(0.03), 2000, 7000) * np.hanning(secs(0.03)), 0.05)
        A2._events(out, r, dur, 0.9, lambda k: ksweep(120, 60, 0.25, decay=0.08), 0.06)                  # lava blobs
        A2._events(out, r, dur, 3.0, lambda k: growl(np.random.default_rng(k + seed), 0.8), 0.06)
        return out
    if kind == "square":
        out = _amb0("street", dur, seed)
        bab = _noise(r, n, 300, 2500) * (0.6 + 0.4 * filt(np.abs(r.standard_normal(n)), hi=6) * 3)
        out += np.stack([bab, np.roll(bab, 1500)], 1) * 0.03
        A2._events(out, r, dur, 1.4, lambda k: bird_chirp(seed * 10 + k), 0.04)
        return out
    if kind == "control":
        out = np.zeros((n, 2))
        t = np.arange(n) / SR
        fan = _noise(r, n, 200, 3000)
        hum = (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 120 * t)) * 0.4
        out += np.stack([fan * 0.04 + hum * 0.03, np.roll(fan, 700) * 0.04 + hum * 0.03], 1)
        A2._events(out, r, dur, 0.7, lambda k: click(k) * 0.3, 0.05)
        return out
    if kind == "dawn":
        out = _amb0("yard", dur, seed)
        A2._events(out, r, dur, 0.8, lambda k: bird_chirp(seed * 7 + k), 0.05)
        return out
    return _amb0(kind, dur, seed)


A2.sfx_v2 = sfx_v2
A2.ambience = ambience
