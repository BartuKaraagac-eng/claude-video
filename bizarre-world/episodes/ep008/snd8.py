"""EP008 sound additions (episode level, engine/audio2.py untouched): extra SFX kinds and ambience beds on top of the
EP006/EP007 ones (snd6, snd7), hooked in by wrapping audio2.sfx_v2 / audio2.ambience again. All synthesized here (own
material, no samples).

SFX kinds: bong (tower clock at midnight), rustle (a crown of leaves stirs), leaf_swirl (leaves whirl up around a person),
           tree_grow (wood creaks and stretches upward), applause (neighbours clap), swing (rope creak, twice),
           gate_shut (iron gate clangs shut), gate_creak (it swings), drawer (wooden drawer slides out), drawer_shut,
           jar (coins rattle in a jar), paper (a sheet flicks / is snatched), clock_tick (one big tick), flash_drop (a
           flashlight clatters on stone), car_door (heavy limo door), confetti (pop + paper flutter), whisper_tree (soft
           airy rustle with a shimmer), blossom (tiny pops as blossoms open), sniff (a dog sniffs), hat_drop (soft felt
           landing), pen_click
Ambience kinds: park_night (crickets, wind in leaves, a far owl), park_day (birds, wind in leaves, far children),
                archive (big quiet hall, a slow clock tick, fluorescent hum), villa (birds, a fountain), limit (dusk wind
                over fields, crickets), kitchen_n (night kitchen: fridge hum, a wall clock)"""
import numpy as np

import audio2 as A2
import snd7  # noqa: F401  (EP006 + EP007 kinds first)
from snd6 import _noise, scrape
from sounddesign import SR, secs, tvec, reverb, env_ad, midi, click, bird_chirp, filt

_sfx0 = A2.sfx_v2
_amb0 = A2.ambience


def _bell(f0, d, r):
    t = tvec(d)
    x = np.zeros(len(t))
    for k, (m, a, dec) in enumerate(((0.5, 0.8, 3.2), (1.0, 1.0, 2.4), (1.19, 0.5, 1.8), (1.56, 0.4, 1.2), (2.0, 0.45, 1.0),
                                     (2.74, 0.25, 0.7), (3.76, 0.15, 0.5))):
        x += a * np.sin(2 * np.pi * f0 * m * t + r.uniform(0, 6)) * np.exp(-t / dec)
    x += _noise(r, len(t), 800, 5000) * np.exp(-t / 0.02) * 0.6             # the hammer
    return x


def _rustle(r, d, lo=1200, hi=7000, rate=7.0):
    n = secs(d)
    t = np.arange(n) / SR
    am = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * rate * t + r.uniform(0, 6))) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.3 * t))
    return _noise(r, n, lo, hi) * am


def _creak(r, d, f0=95.0):
    t = tvec(d)
    f = f0 * (1 + 0.25 * np.sin(2 * np.pi * r.uniform(1.5, 3.0) * t)) * (1 + 0.6 * t / d)
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1.0) - 1
    return filt(saw * (0.6 + 0.4 * (r.random(len(t)) > 0.3)), lo=150, hi=2500)


def _mine(kind, s):
    r = np.random.default_rng(s + 800)
    if kind == "bong":
        return reverb(_bell(110.0, 3.4, r), 2.2, 0.45, seed=s), 0.55
    if kind == "rustle":
        n = secs(1.3)
        return _rustle(r, 1.3) * env_ad(n, 0.25, 0.7), 0.16
    if kind == "leaf_swirl":
        n = secs(1.8)
        t = tvec(1.8)
        sw = np.sin(2 * np.pi * np.cumsum(250 + 900 * t / 1.8) / SR) * 0.15
        return reverb((_rustle(r, 1.8, 900, 8000, 11.0) + sw) * env_ad(n, 0.4, 0.9), 1.0, 0.3, seed=s), 0.3
    if kind == "tree_grow":
        n = secs(1.6)
        x = _creak(r, 1.6, 70.0) * env_ad(n, 0.3, 0.9) * 0.8 + _rustle(r, 1.6, 600, 5000, 5.0) * env_ad(n, 0.7, 0.8) * 0.6
        x += _noise(r, n, 40, 180) * env_ad(n, 0.5, 0.8) * 0.9
        return reverb(x, 1.2, 0.3, seed=s), 0.36
    if kind == "applause":
        n = secs(2.4)
        x = np.zeros(n)
        for j in range(170):
            i0 = int(r.uniform(0, n - secs(0.03)))
            m = secs(0.025)
            x[i0:i0 + m] += _noise(r, m, 900, 6000) * np.exp(-tvec(0.025) / 0.006) * r.uniform(0.4, 1.0)
        return reverb(x * env_ad(n, 0.15, 1.6), 0.8, 0.25, seed=s), 0.24
    if kind == "swing":
        x = np.zeros(secs(1.6))
        for d0 in (0.0, 0.8):
            c = _creak(r, 0.4, 260.0) * env_ad(secs(0.4), 0.05, 0.2)
            x[secs(d0):secs(d0) + len(c)] += c
        return x, 0.12
    if kind == "gate_shut":
        t = tvec(1.6)
        x = _bell(196.0, 1.6, r) * 0.5 * np.exp(-t / 0.5) + _noise(r, len(t), 100, 2500) * np.exp(-t / 0.05) * 1.2
        return reverb(x, 1.0, 0.3, seed=s), 0.42
    if kind == "gate_creak":
        n = secs(0.9)
        return _creak(r, 0.9, 210.0) * env_ad(n, 0.15, 0.5), 0.12
    if kind == "drawer":
        n = secs(0.7)
        x = scrape(r, 0.7, 200, 1600)[:n] * 0.8 + _noise(r, n, 60, 300) * env_ad(n, 0.1, 0.4) * 0.4
        return x, 0.3
    if kind == "drawer_shut":
        t = tvec(0.6)
        x = scrape(r, 0.3, 200, 1600)[:secs(0.6)]
        x = np.pad(x, (0, max(0, len(t) - len(x))))[:len(t)] * 0.6
        th = np.sin(2 * np.pi * (120 * np.exp(-t * 6) + 60) * t) * np.exp(-np.maximum(0, t - 0.28) / 0.06) * (t > 0.28)
        return x + th, 0.36
    if kind == "jar":
        n = secs(0.9)
        x = np.zeros(n)
        for j in range(16):
            i0 = int(r.uniform(0, n - secs(0.06)))
            tt = tvec(0.06)
            x[i0:i0 + len(tt)] += np.sin(2 * np.pi * r.uniform(2800, 5200) * tt) * np.exp(-tt / 0.012) * r.uniform(0.4, 1.0)
        return x, 0.2
    if kind == "paper":
        n = secs(0.35)
        return _noise(r, n, 1500, 9000) * env_ad(n, 0.03, 0.12), 0.24
    if kind == "clock_tick":
        t = tvec(0.25)
        x = np.sin(2 * np.pi * 1300 * t) * np.exp(-t / 0.02) * 0.5
        c = click(s)
        x[:len(c)] += c
        return reverb(x, 1.0, 0.4, seed=s), 0.2
    if kind == "flash_drop":
        n = secs(0.9)
        x = np.zeros(n)
        for j, (d0, a) in enumerate(((0.0, 1.0), (0.22, 0.6), (0.38, 0.35), (0.5, 0.2))):
            tt = tvec(0.08)
            b = _noise(r, len(tt), 600, 5000) * np.exp(-tt / 0.015) + np.sin(2 * np.pi * 900 * tt) * np.exp(-tt / 0.02) * 0.5
            x[secs(d0):secs(d0) + len(tt)] += b * a
        return reverb(x, 1.0, 0.35, seed=s), 0.3
    if kind == "car_door":
        t = tvec(0.5)
        x = np.sin(2 * np.pi * (80 * np.exp(-t * 5) + 45) * t) * np.exp(-t / 0.1) + _noise(r, len(t), 200, 2000) * np.exp(-t / 0.03) * 0.5
        return reverb(x, 0.8, 0.25, seed=s), 0.4
    if kind == "confetti":
        n = secs(1.2)
        x = _noise(r, n, 2000, 9000) * env_ad(n, 0.1, 0.6) * 0.5
        tt = tvec(0.1)
        x[:len(tt)] += np.sin(2 * np.pi * (500 * np.exp(-tt * 30) + 200) * tt) * np.exp(-tt / 0.03)
        return x, 0.22
    if kind == "whisper_tree":
        n = secs(2.0)
        t = tvec(2.0)
        shim = sum(np.sin(2 * np.pi * midi(m) * t + r.uniform(0, 6)) for m in (84, 88, 91)) * 0.06 * (0.5 + 0.5 * np.sin(2 * np.pi * 1.3 * t))
        return reverb((_rustle(r, 2.0, 1500, 8000, 3.0) * 0.8 + shim) * env_ad(n, 0.6, 1.0), 1.4, 0.35, seed=s), 0.2
    if kind == "blossom":
        n = secs(1.0)
        x = np.zeros(n)
        for j in range(9):
            i0 = int(r.uniform(0, n - secs(0.08)))
            tt = tvec(0.08)
            x[i0:i0 + len(tt)] += np.sin(2 * np.pi * r.uniform(1200, 2600) * (1 - 4 * tt) * tt) * np.exp(-tt / 0.02)
        return reverb(x, 0.8, 0.3, seed=s), 0.16
    if kind == "sniff":
        x = np.zeros(secs(0.7))
        for d0 in (0.0, 0.18, 0.36):
            m = secs(0.12)
            x[secs(d0):secs(d0) + m] += _noise(r, m, 1500, 6000) * np.hanning(m)
        return x, 0.14
    if kind == "hat_drop":
        t = tvec(0.4)
        return np.sin(2 * np.pi * (150 * np.exp(-t * 8) + 70) * t) * np.exp(-t / 0.05) + _noise(r, len(t), 200, 1500) * np.exp(-t / 0.03) * 0.4, 0.3
    if kind == "pen_click":
        return click(s) * 1.0, 0.16
    return None


def sfx_v2(kind, s):
    v = _mine(kind, s)
    if v is None:
        return _sfx0(kind, s)
    x, g = v
    return x / max(1e-6, float(np.abs(x).max())), g


def _bed(x, lag=1100):
    return np.stack([x, np.roll(x, lag)], 1)


def ambience(kind, dur, seed=0):
    r = np.random.default_rng(seed + 2900)
    n = secs(dur)
    if kind == "park_night":
        out = _amb0("night", dur, seed) * 0.7
        out += _bed(_rustle(r, dur, 800, 5000, 1.2)) * 0.012
        A2._events(out, r, dur, 0.5, lambda k: np.sin(2 * np.pi * 4300 * tvec(0.05)) * np.hanning(secs(0.05)), 0.012, spread=1.0)
        A2._events(out, r, dur, 6.0, lambda k: reverb(np.concatenate([np.sin(2 * np.pi * 410 * tvec(0.28)) * np.hanning(secs(0.28)),
                                                                        np.zeros(secs(0.12)),
                                                                        np.sin(2 * np.pi * 380 * tvec(0.4)) * np.hanning(secs(0.4))]),
                                                       1.6, 0.4, seed=k), 0.01)                                # a far owl
        return out
    if kind == "park_day":
        out = _amb0("yard", dur, seed)
        out += _bed(_rustle(r, dur, 800, 5000, 1.0)) * 0.012
        out += _bed(_noise(r, n, 300, 2500)) * 0.006                                                        # far children
        return out
    if kind == "archive":
        out = A2.room_tone(n, r, 1.3)
        t = np.arange(n) / SR
        hum = (np.sin(2 * np.pi * 100 * t) + 0.4 * np.sin(2 * np.pi * 200 * t)) * 0.004
        out += _bed(hum, 300)
        tk = 0.3
        while tk < dur - 0.1:
            A2._pan(out, secs(tk), reverb(click(int(tk * 7)), 1.4, 0.5, seed=int(tk)) * 0.05, -0.3)
            tk += 1.0
        return out
    if kind == "villa":
        out = _amb0("yard", dur, seed) * 0.9
        out += _bed(_noise(r, n, 1500, 6000) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.9 * np.arange(n) / SR))) * 0.01   # fountain
        return out
    if kind == "limit":
        out = _amb0("evening", dur, seed)
        out += _bed(_noise(r, n, 80, 700)) * 0.03
        A2._events(out, r, dur, 0.8, lambda k: np.sin(2 * np.pi * 4100 * tvec(0.05)) * np.hanning(secs(0.05)), 0.01, spread=1.0)
        return out
    if kind == "kitchen_n":
        out = _amb0("kitchen", dur, seed) * 0.8
        tk = 0.4
        while tk < dur - 0.1:
            A2._pan(out, secs(tk), click(int(tk * 9)) * 0.03, 0.4)
            tk += 1.0
        return out
    return _amb0(kind, dur, seed)


A2.sfx_v2 = sfx_v2
A2.ambience = ambience
