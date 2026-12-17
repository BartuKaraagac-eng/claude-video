"""EP007 sound additions (episode level, engine/audio2.py untouched): extra SFX kinds and ambience beds on top of the
EP006 ones (snd6), hooked in by wrapping audio2.sfx_v2 / audio2.ambience again. All synthesized here (own material).

SFX kinds: denied (a hard low error buzz), glitch (digital stutter), power_down (screens die), glass_burst (tanks shatter),
           energy_rush (released levels whoosh), stone_slide (the hatch plate), portal_open (sky tears + deep suction),
           portal_hum (long low drone), swarm (many wings/whispers), shock_ring (repel), lv_tick (one level step),
           lv_hundred (the final 100), transform (shadow -> person shimmer), crowd_gasp, crowd_joy, bow_wave, heartbeat,
           system_off (the system's last tone)
Ambience kinds: vault (server hum, bubbling energy tanks, drips, far machinery), night_sq (night town: soft wind, far
                traffic, a dog far off, crickets)"""
import numpy as np

import audio2 as A2
import snd6  # noqa: F401  (EP006 kinds first)
from snd6 import _noise, ksweep, scrape, wings
from sounddesign import SR, secs, tvec, reverb, env_ad, midi, click, bird_chirp

_sfx0 = A2.sfx_v2
_amb0 = A2.ambience


def _sweep(f0, f1, d, curve=3.0):
    t = tvec(d)
    f = f0 + (f1 - f0) * (1 - np.exp(-t * curve / d)) / (1 - np.exp(-curve))
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def _mine(kind, s):
    r = np.random.default_rng(s + 700)
    if kind == "denied":
        t = tvec(0.7)
        x = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.5 + np.sin(2 * np.pi * 55 * t)
        return x * env_ad(len(t), 0.01, 0.5) * ((t % 0.3) < 0.24), 0.16
    if kind == "glitch":
        n = secs(0.5)
        x = np.zeros(n)
        for j in range(7):
            i0, m = int(r.uniform(0, n - secs(0.05))), secs(r.uniform(0.015, 0.05))
            x[i0:i0 + m] += np.sign(np.sin(2 * np.pi * r.uniform(300, 2400) * tvec(m / SR))) * 0.6
        return x, 0.12
    if kind == "power_down":
        t = tvec(1.0)
        x = _sweep(900, 50, 1.0, 2.0) * np.exp(-t / 0.45) + _noise(r, len(t), 2000, 8000) * np.exp(-t / 0.08) * 0.5
        return x, 0.3
    if kind == "glass_burst":
        t = tvec(1.4)
        x = _noise(r, len(t), 1500, 9000) * np.exp(-t / 0.09) + _noise(r, len(t), 60, 400) * np.exp(-t / 0.15) * 0.8
        for j in range(14):                                      # falling shards
            i0 = secs(0.05 + r.uniform(0, 1.0))
            m = secs(0.12)
            if i0 + m < len(t):
                x[i0:i0 + m] += np.sin(2 * np.pi * r.uniform(2500, 6500) * tvec(0.12)) * np.exp(-tvec(0.12) / 0.03) * 0.4
        return reverb(x, 0.9, 0.3, seed=s), 0.45
    if kind == "energy_rush":
        n = secs(1.4)
        x = _noise(r, n, 300, 6000) * env_ad(n, 0.35, 0.9) + _sweep(150, 900, 1.4) * env_ad(n, 0.4, 0.8) * 0.4
        return reverb(x, 1.0, 0.3, seed=s), 0.32
    if kind == "stone_slide":
        return scrape(r, 1.0, 120, 1400) * 0.9, 0.38
    if kind == "portal_open":
        t = tvec(2.6)
        rum = _noise(r, len(t), 25, 160) * env_ad(len(t), 0.6, 1.6) * 1.4
        tear = _noise(r, len(t), 600, 5000) * env_ad(len(t), 0.05, 0.6) * (t < 1.0)
        suck = _sweep(60, 220, 2.6, 1.5) * env_ad(len(t), 0.9, 1.2) * 0.6
        return reverb(rum + tear + suck, 1.6, 0.4, seed=s), 0.55
    if kind == "portal_hum":
        t = tvec(3.0)
        x = (np.sin(2 * np.pi * 48 * t) + 0.6 * np.sin(2 * np.pi * 72.5 * t) + 0.3 * np.sin(2 * np.pi * 97 * t)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t))
        return x * env_ad(len(t), 0.8, 1.2) + _noise(r, len(t), 200, 1200) * 0.15, 0.16
    if kind == "swarm":
        n = secs(2.2)
        x = _noise(r, n, 250, 3000) * env_ad(n, 0.4, 1.2) * 0.7
        for j in range(5):
            w = wings(np.random.default_rng(s + j), beats=2, gap=0.3)[:n] * 0.4
            i0 = secs(r.uniform(0, 0.9))
            x[i0:i0 + len(w)] += w[:n - i0]
        return x, 0.3
    if kind == "shock_ring":
        t = tvec(0.9)
        x = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 10) + 40) / SR) * np.exp(-t / 0.12) + _sweep(2400, 300, 0.9) * np.exp(-t / 0.2) * 0.5
        return reverb(x + _noise(r, len(t), 800, 6000) * np.exp(-t / 0.05) * 0.6, 0.9, 0.35, seed=s), 0.5
    if kind == "lv_tick":
        t = tvec(0.5)
        m = 79 + (s % 5) * 2
        x = (np.sin(2 * np.pi * midi(m) * t) + 0.5 * np.sin(2 * np.pi * midi(m + 12) * t)) * np.exp(-t / 0.18)
        return reverb(x, 0.6, 0.25, seed=s), 0.22
    if kind == "lv_hundred":
        t = tvec(2.0)
        x = sum(np.sin(2 * np.pi * midi(m) * t) * env_ad(len(t), 0.02, 1.6) for m in (60, 67, 72, 76, 84)) * 0.3
        return reverb(x + _noise(r, len(t), 60, 200) * np.exp(-t / 0.3) * 0.8, 1.6, 0.45, seed=s), 0.42
    if kind == "transform":
        n = secs(1.0)
        x = _noise(r, n, 3000, 10000) * env_ad(n, 0.25, 0.6) * 0.5 + _sweep(300, 1400, 1.0) * env_ad(n, 0.3, 0.6) * 0.5
        return reverb(x, 1.0, 0.35, seed=s), 0.28
    if kind == "crowd_gasp":
        n = secs(0.9)
        return _noise(r, n, 350, 2600) * env_ad(n, 0.12, 0.7), 0.2
    if kind == "crowd_joy":
        n = secs(2.0)
        x = _noise(r, n, 300, 3000) * env_ad(n, 0.25, 1.4) * 0.6
        for j in range(8):                                       # short 'hey!' blips (no words): pitched noise bursts
            i0, m = secs(r.uniform(0, 1.4)), secs(0.18)
            x[i0:i0 + m] += _noise(r, m, 500, 1800) * np.hanning(m) * 0.7
        return x, 0.22
    if kind == "bow_wave":
        n = secs(1.6)
        return _noise(r, n, 150, 1400) * env_ad(n, 0.5, 1.0) + scrape(r, 1.6, 200, 1200)[:n] * 0.3, 0.26
    if kind == "heartbeat":
        t = tvec(0.9)
        x = sum(np.sin(2 * np.pi * 50 * (t - d)) * np.exp(-np.maximum(0, t - d) / 0.06) * (t > d) for d in (0.0, 0.22))
        return x, 0.4
    if kind == "system_off":
        t = tvec(1.2)
        return reverb(_sweep(660, 330, 1.2, 1.0) * env_ad(len(t), 0.02, 1.0) * 0.6, 1.0, 0.3, seed=s), 0.16
    return None


def sfx_v2(kind, s):
    v = _mine(kind, s)
    if v is None:
        return _sfx0(kind, s)
    x, g = v
    return x / max(1e-6, float(np.abs(x).max())), g


def ambience(kind, dur, seed=0):
    r = np.random.default_rng(seed + 1900)
    n = secs(dur)
    if kind == "vault":
        out = _amb0("control", dur, seed) * 0.8
        bub = _noise(r, n, 80, 500) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.31 * np.arange(n) / SR + seed))
        out += np.stack([bub, np.roll(bub, 1100)], 1) * 0.04
        A2._events(out, r, dur, 1.7, lambda k: np.sin(2 * np.pi * 1900 * tvec(0.08)) * np.exp(-tvec(0.08) / 0.015), 0.025)   # drips
        A2._events(out, r, dur, 0.6, lambda k: ksweep(260, 120, 0.12, decay=0.04), 0.03)                                       # bubbles
        return out
    if kind == "night_sq":
        out = _amb0("night", dur, seed)
        w = _noise(r, n, 120, 900)
        out += np.stack([w, np.roll(w, 1300)], 1) * 0.03
        A2._events(out, r, dur, 0.9, lambda k: np.sin(2 * np.pi * 4300 * tvec(0.05)) * np.hanning(secs(0.05)), 0.012)          # crickets
        return out
    return _amb0(kind, dur, seed)


A2.sfx_v2 = sfx_v2
A2.ambience = ambience
