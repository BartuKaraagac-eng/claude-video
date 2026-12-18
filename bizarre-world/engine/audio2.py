"""Audio v2: the four independent sound layers of an episode (own synthesis only, no third-party audio).

  1. VO / dialogue      placed by post.place_vo, checked by vo_qc.py before export
  2. music              adaptive own score: a mood per shot (MUSIC_MOOD), crossfaded, with cues (MUSIC_CUES):
                        stop = a deliberate pause, hit = accent on a twist, riser = build into a reveal.
                        Ducked under the voice with a sidechain envelope (fast attack, slow release).
  3. SFX                situational effects (episode SFX list): steps, doors, cloth, magic, status windows, reactions ...
  4. ambience           continuous bed per set (AMB_KIND), crossfaded at cuts, with small detail events, so the
                        picture never goes acoustically dead when nobody speaks.

Episode keys (episode.py), all optional:
  MUSIC        "score" (default: own adaptive score) | "none" | "user" (the track in assets/music, looped)
  MUSIC_MOOD   {shot: "light"|"warm"|"tense"|"mystic"|"epic"|"rest"}; a shot without an entry keeps the previous mood
  MUSIC_CUES   [(shot, local_t, "stop"|"hit"|"riser", [seconds])]
  MUSIC_GAIN   1.0 = channel level
  LOUDNESS     target integrated loudness of the finished mixes in LUFS (default -19.5)
"""
import math
import os
import subprocess
import tempfile
import wave

import numpy as np

from sounddesign import SR, secs, tvec, filt, reverb, env_ad, midi, Bus, marimba, pizz, shaker, kick, hat, whoosh, ting, \
    sparkle, bird_chirp, breeze, plastic_step, click

TARGET_LUFS = -19.5
CEILING = 0.89                      # about -1 dBFS before the soft limiter


# ================================================================ 4. ambience
def _pan(out, i0, seg, pan):
    n = len(out)
    seg = seg[:max(0, n - i0)]
    out[i0:i0 + len(seg), 0] += seg * math.sqrt(0.5 * (1 - pan))
    out[i0:i0 + len(seg), 1] += seg * math.sqrt(0.5 * (1 + pan))


def _events(out, r, dur, every, make, gain, spread=0.8):
    t = r.uniform(0.2, every)
    k = 0
    while t < dur - 0.2:
        _pan(out, secs(t), make(k) * gain * r.uniform(0.6, 1.0), r.uniform(-spread, spread))
        t += r.uniform(0.6, 1.4) * every
        k += 1


def room_tone(n, r, level=1.0):
    hum = filt(r.standard_normal(n), lo=60, hi=260) * 0.6
    air = filt(r.standard_normal(n), lo=300, hi=4000) * 0.08
    return np.stack([hum + air, np.roll(hum, 400) + np.roll(air, 900)], 1) * 0.06 * level


def creak(seed):
    r = np.random.default_rng(seed)
    t = tvec(r.uniform(0.25, 0.5))
    f = r.uniform(180, 320) * (1 + 0.15 * np.sin(2 * np.pi * r.uniform(3, 7) * t))
    saw = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h for h in (1, 2, 3))
    return filt(saw * env_ad(len(t), 0.05, 0.3), lo=150, hi=2500)


def cricket(seed):
    r = np.random.default_rng(seed)
    f = r.uniform(4200, 5200)
    t = tvec(0.32)
    am = (np.sin(2 * np.pi * 28 * t) > 0.2).astype(float) * env_ad(len(t), 0.01, 0.25)
    return np.sin(2 * np.pi * f * t) * am


def clock_tick(seed):
    return click(seed) * 0.5


def clink(seed):
    r = np.random.default_rng(seed)
    t = tvec(0.25)
    f = r.uniform(1800, 3200)
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t / 0.05)


def drip(seed):
    t = tvec(0.12)
    f = 900 * np.exp(t * 6)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.03)


def car_pass(seed):
    r = np.random.default_rng(seed)
    d = r.uniform(2.2, 3.5)
    n = secs(d)
    x = filt(r.standard_normal(n), lo=80, hi=900)
    return x * np.hanning(n) ** 2


def ambience(kind, dur, seed=0):
    """Continuous bed for one shot (stereo). Unknown kinds fall back to room tone (never silence)."""
    r = np.random.default_rng(seed)
    n = secs(dur)
    out = np.zeros((n, 2))
    if kind in ("yard", "evening"):
        b = breeze(dur, seed)
        out += np.stack([b, np.roll(b, 900)], 1) * (0.05 if kind == "yard" else 0.035)
        _events(out, r, dur, 1.0 if kind == "yard" else 2.2,
                lambda k: reverb(bird_chirp(seed * 100 + k), 0.7, 0.25, seed=k), 0.05 if kind == "yard" else 0.025)
    elif kind == "room":
        out += room_tone(n, r)
        _events(out, r, dur, 3.5, lambda k: reverb(creak(seed + k), 0.6, 0.3, seed=k), 0.012)
    elif kind == "morning":                                     # day room: room tone + birds outside the window
        out += room_tone(n, r, 0.9)
        _events(out, r, dur, 1.3, lambda k: reverb(filt(bird_chirp(seed * 50 + k), lo=900), 0.7, 0.3, seed=k), 0.02, spread=0.5)
    elif kind == "kitchen":
        out += room_tone(n, r, 1.1)
        t = np.arange(n) / SR
        fridge = (np.sin(2 * np.pi * 118 * t) + 0.5 * np.sin(2 * np.pi * 236 * t)) * 0.006
        out += np.stack([fridge, fridge * 0.8], 1)
        _events(out, r, dur, 2.6, lambda k: reverb(clink(seed + k), 0.5, 0.3, seed=k), 0.02)
    elif kind == "night":
        out += room_tone(n, r, 0.8)
        _events(out, r, dur, 0.9, lambda k: cricket(seed * 31 + k), 0.012, spread=1.0)
        _events(out, r, dur, 4.0, lambda k: reverb(creak(seed + k), 0.6, 0.3, seed=k), 0.01)
        tk = 0.5
        while tk < dur - 0.1:
            _pan(out, secs(tk), clock_tick(int(tk * 10)) * 0.08, -0.5)
            tk += 1.0
    elif kind == "garage":
        b = breeze(dur, seed)
        out += np.stack([b, np.roll(b, 600)], 1) * 0.03 + room_tone(n, r, 0.6)
        _events(out, r, dur, 2.4, lambda k: reverb(drip(seed + k), 0.9, 0.35, seed=k), 0.02)
        _events(out, r, dur, 3.0, lambda k: reverb(bird_chirp(seed * 7 + k), 0.7, 0.3, seed=k), 0.015)
    elif kind == "street":
        tr = filt(r.standard_normal(n), lo=40, hi=420)
        out += np.stack([tr, np.roll(tr, 1500)], 1) * 0.055
    elif kind == "city":
        tr = filt(r.standard_normal(n), lo=40, hi=420)
        out += np.stack([tr, np.roll(tr, 1500)], 1) * 0.05
        _events(out, r, dur, 2.5, lambda k: car_pass(seed + k), 0.06, spread=1.0)
    elif kind == "rain":
        from post import rain_amb
        a, b = rain_amb(dur, seed), rain_amb(dur, seed + 1)
        out += np.stack([a, b], 1) * 0.16
    elif kind == "school":
        bab = filt(r.standard_normal(n), lo=300, hi=2500)
        env = filt(np.abs(r.standard_normal(n)), hi=6) * 3.0
        out += np.stack([bab * env, np.roll(bab * env, 2000)], 1) * 0.02
    elif kind == "wind":
        w = filt(r.standard_normal(n), lo=150, hi=1500) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * np.arange(n) / SR))
        out += np.stack([w, np.roll(w, 700)], 1) * 0.07
    elif kind == "dream":
        w = filt(r.standard_normal(n), lo=200, hi=1200) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.2 * np.arange(n) / SR))
        out += np.stack([w, np.roll(w, 700)], 1) * 0.04
        t = np.arange(n) / SR
        for j, m in enumerate((84, 88, 91, 95)):
            out[:, j % 2] += np.sin(2 * np.pi * midi(m) * t + j) * (0.5 + 0.5 * np.sin(2 * np.pi * (0.13 + 0.05 * j) * t)) * 0.0035
    else:
        print(f"ambience: unknown kind '{kind}' -> room tone")
        out += room_tone(n, r)
    return out


def ambience_track(TL, ORDER, kinds, total, fade=0.08):
    """All shots' beds, each faded in/out over `fade` s and overlapped, so cuts never click or drop out."""
    bus = Bus(total)
    for sid in ORDER:
        t0, sh = TL[sid]
        seg = ambience(kinds.get(sh.set_name, "room"), sh.dur + fade, seed=sum(ord(c) for c in sid) * 7)
        k = secs(fade)
        w = np.ones(len(seg))
        w[:k] = np.linspace(0, 1, k)
        w[-k:] = np.linspace(1, 0, k)
        bus.add(seg * w[:, None], max(0.0, t0 - fade / 2), 1.0)
    return bus.x


# ================================================================ 3. SFX kinds added in v2
def sfx_v2(kind, s):
    """(signal, gain) for the v2 kinds, or None. Mono signals; post adds them to the SFX bus."""
    r = np.random.default_rng(s)
    if kind == "door":                                          # latch click + soft swing + thud
        t = tvec(0.9)
        thud = np.sin(2 * np.pi * (90 * np.exp(-t * 4) + 50) * t) * np.exp(-np.maximum(0, t - 0.55) / 0.08) * (t > 0.55)
        swing = filt(r.standard_normal(len(t)), lo=200, hi=1200) * env_ad(len(t), 0.15, 0.4) * 0.3
        x = swing + thud
        x[:len(click(s))] += click(s)
        return reverb(x, 0.6, 0.2, seed=s), 0.3
    if kind == "steps":                                         # four soft footsteps
        x = np.zeros(secs(1.8))
        for j in range(4):
            st = plastic_step(s * 10 + j, 1.0)
            i0 = secs(j * 0.42)
            x[i0:i0 + len(st)] += st[:len(x) - i0]
        return x, 0.25
    if kind == "cloth":                                         # fabric rustle on a movement
        n = secs(0.35)
        return filt(r.standard_normal(n), lo=1500, hi=7000) * env_ad(n, 0.06, 0.25) * (0.6 + 0.4 * np.sin(np.arange(n) / 300)), 0.06
    if kind == "magic":                                         # shimmer + low swell
        t = tvec(1.4)
        sw = np.sin(2 * np.pi * (60 + 40 * t) * t) * env_ad(len(t), 0.5, 0.8)
        sh = sum(np.sin(2 * np.pi * midi(m) * t) * env_ad(len(t), 0.02 + 0.1 * j, 0.9) for j, m in enumerate((88, 92, 95, 100)))
        return reverb(sw * 0.6 + sh * 0.15, 1.2, 0.4, seed=s), 0.2
    if kind == "ui_open":                                       # digital status window: blip + data chirp
        t = tvec(0.22)
        x = np.sign(np.sin(2 * np.pi * (900 + 2400 * t) * t)) * env_ad(len(t), 0.003, 0.15) * 0.3
        return x + np.sin(2 * np.pi * 1760 * t) * np.exp(-t / 0.05) * 0.5, 0.08
    if kind == "ui_close":
        t = tvec(0.18)
        return np.sin(2 * np.pi * (1800 - 3000 * t) * t) * env_ad(len(t), 0.003, 0.12), 0.07
    if kind == "react":                                         # small comic reaction blip (no voice)
        t = tvec(0.16)
        return np.sin(2 * np.pi * np.cumsum(500 + 900 * t / 0.16) / SR) * env_ad(len(t), 0.005, 0.1), 0.08
    if kind == "gust":
        n = secs(1.6)
        return filt(r.standard_normal(n), lo=200, hi=2500) * np.hanning(n), 0.15
    if kind == "tick":
        return click(s), 0.15
    if kind == "signature_sting":                               # REGELN S4: THE BIZARRE sound, identical in every episode
        return signature_sting(), 0.42
    if kind == "impact":                                        # punchy low hit for a twist (SFX layer, survives no-music export)
        t = tvec(0.9)
        x = np.sin(2 * np.pi * np.cumsum(55 * np.exp(-t * 3) + 35) / SR) * env_ad(len(t), 0.004, 0.7)
        return x + filt(r.standard_normal(len(t)), lo=100, hi=2000) * np.exp(-t / 0.04) * 0.4, 0.3
    return None


def signature_sting(version=2):
    """The recognisable BIZARRE sting (about 1.0 s, own synthesis, fixed seed so it never changes):
    0.00-0.12 s reverse-noise suck-in, 0.12 s impact (sub drop + taiko-like thud + metallic clang),
    a dissonant brass stab (tritone) falling a tritone (F#4 -> C4) like a cartoon "dun-DUN", and a bright glint on top.
    Place it so 0.12 s lands on the stressed syllable "ZAR" of BIZARRE."""
    r = np.random.default_rng(1218)
    n = secs(1.05)
    t = tvec(1.05)
    x = np.zeros(n)
    i0 = secs(0.12)
    pre = filt(r.standard_normal(i0), lo=800, hi=9000) * np.linspace(0, 1, i0) ** 3
    x[:i0] += pre * 0.5
    u = t[: n - i0]
    sub = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-u * 9) + 38) / SR) * np.exp(-u / 0.45)
    thud = filt(r.standard_normal(len(u)), lo=40, hi=400) * np.exp(-u / 0.06) * 0.9
    clang = sum(np.sin(2 * np.pi * f * u + j) * np.exp(-u / (0.25 / (1 + j * 0.4))) for j, f in enumerate((523, 1187, 1993, 2871, 3517))) * 0.12
    def saw(f, uu):
        ph = np.cumsum(np.full(len(uu), f)) / SR
        return 2 * (ph - np.floor(ph + 0.5))
    stab_len = secs(0.34)
    su = u[:stab_len]
    stab = sum(saw(midi(m), su) for m in (54, 60, 66)) * env_ad(stab_len, 0.004, 0.3)
    stab = filt(stab, lo=120, hi=2600) * 0.33
    fall = np.zeros(len(u))
    j0 = secs(0.36)
    fu = u[: len(u) - j0]
    fall[j0:] = filt(sum(saw(midi(m), fu) for m in (48, 54, 60)), lo=90, hi=1800) * np.exp(-fu / 0.22) * 0.3
    glint = np.sin(2 * np.pi * 4186 * u) * np.exp(-u / 0.05) * 0.15
    body = sub * 0.9 + thud + clang + fall + glint
    body[:stab_len] += stab
    x[i0:] += body
    if version >= 2:                                            # V2 (18.12.): the camera snap-back gets its own whip
        j = secs(0.70)
        wl = secs(0.16)
        wu = tvec(0.16)
        whip = filt(r.standard_normal(wl), lo=600, hi=7000) * np.sin(np.pi * wu / 0.16) ** 2 * 0.35
        whip += np.sin(2 * np.pi * np.cumsum(900 - 3500 * wu) / SR) * env_ad(wl, 0.01, 0.12) * 0.12
        x[j:j + wl] += whip[:n - j]
    x = reverb(x, 0.9, 0.22, seed=12)
    return x / (np.max(np.abs(x)) + 1e-9) * 0.95


# ================================================================ 2. adaptive score (own composition)
def bed_light(total):
    from post import music_bed
    return music_bed(total)


def bed_warm(total):
    from post import soft_bed
    return soft_bed(total)


def bed_tense(total):
    """Low pulse at 100 bpm: muted thump on the 8ths, a dark drone (D) and a ticking hat."""
    bus = Bus(total)
    E = 60 / 100 / 2
    t, i = 0.0, 0
    tt = tvec(total + 1)
    drone = (np.sin(2 * np.pi * midi(38) * tt) + 0.5 * np.sin(2 * np.pi * midi(45) * tt) + 0.25 * np.sin(2 * np.pi * midi(50) * tt))
    drone *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.25 * tt) ** 2
    bus.add(drone * 0.05, 0.0, 1.0)
    while t < total:
        bus.add(kick(0.5 if i % 2 else 0.8), t, 0.12, 0.0)
        if i % 2:
            bus.add(hat(0.5, seed=i), t, 0.03, 0.3)
        if i % 8 == 6:
            bus.add(pizz(midi(50 if (i // 8) % 2 else 49), 0.4), t, 0.2, -0.2)
        t += E
        i += 1
    return bus.x


def bed_mystic(total):
    """Slow minor pad of detuned sines with a soft high arpeggio."""
    bus = Bus(total)
    chords = [(50, 57, 62, 65), (46, 53, 58, 62), (48, 55, 60, 63), (45, 52, 57, 61)]
    t, i = 0.0, 0
    while t < total:
        d = 3.2
        tt = tvec(d + 0.8)
        for m in chords[i % 4]:
            s = (np.sin(2 * np.pi * midi(m) * tt) + np.sin(2 * np.pi * midi(m) * 1.004 * tt)) * 0.5
            s *= np.minimum(1, tt / 0.8) * np.exp(-np.maximum(0, tt - d) / 0.4)
            bus.add(s, t, 0.06, (m % 7) / 7 - 0.4)
        for j, m in enumerate(chords[i % 4]):
            bus.add(marimba(midi(m + 24), 0.6, 0.4), t + 0.4 * j + 0.2, 0.05, 0.4)
        t += d
        i += 1
    return bus.x


def bed_epic(total):
    """Drone + low toms on the quarters + rising minor chords: the payoff / power-up."""
    bus = Bus(total)
    Q = 60 / 120
    tt = tvec(total + 1)
    bus.add((np.sin(2 * np.pi * midi(38) * tt) + 0.6 * np.sin(2 * np.pi * midi(26) * tt)) * 0.06, 0.0, 1.0)
    t, i = 0.0, 0
    chords = [(62, 65, 69), (60, 64, 67), (58, 62, 65), (60, 64, 69)]
    while t < total:
        bus.add(kick(1.0), t, 0.22, 0.0)
        if i % 2:
            bus.add(kick(0.7), t + Q / 2, 0.12, 0.0)
        if i % 4 == 0:
            d = 4 * Q
            ts = tvec(d)
            for m in chords[(i // 4) % 4]:
                saw = sum(np.sin(2 * np.pi * midi(m) * h * ts) / h for h in (1, 2, 3, 4))
                bus.add(saw * np.minimum(1, ts / 0.3) * np.exp(-np.maximum(0, ts - d + 0.3) / 0.2), t, 0.05, (m % 5) / 5 - 0.4)
        t += Q
        i += 1
    return bus.x


BEDS = {"light": bed_light, "warm": bed_warm, "tense": bed_tense, "mystic": bed_mystic, "epic": bed_epic}
BED_RMS = 0.0863


def music_hit(seed=0):
    t = tvec(1.6)
    boom = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 2) + 30) / SR) * env_ad(len(t), 0.004, 1.2)
    stab = sum(np.sin(2 * np.pi * midi(m) * t) for m in (62, 65, 69, 74)) * env_ad(len(t), 0.005, 0.6) * 0.25
    return reverb(boom + stab, 1.4, 0.35, seed=seed)


def music_riser(dur=1.5, seed=0):
    r = np.random.default_rng(seed)
    t = tvec(dur)
    n = filt(r.standard_normal(len(t)), lo=500, hi=6000) * (t / dur) ** 2
    tone = np.sin(2 * np.pi * np.cumsum(200 + 600 * (t / dur) ** 2) / SR) * (t / dur) ** 2 * 0.4
    return n * 0.6 + tone


def score(TL, ORDER, at, total, moods, cues, xf=0.6):
    """Own adaptive score: one bed per mood, gain-switched per shot with crossfades, plus cue events."""
    n = secs(total)
    mood_of, cur = {}, "light"
    for sid in ORDER:
        cur = moods.get(sid, cur)
        mood_of[sid] = cur
    used = sorted(set(mood_of.values()) - {"rest"})
    out = np.zeros((n, 2))
    k = secs(xf)
    for m in used:
        bed = BEDS[m](total + 1)[:n]
        rms = float(np.sqrt(np.mean(bed ** 2))) or 1.0
        bed = bed * (BED_RMS / rms) * {"warm": 0.8, "mystic": 0.9, "epic": 1.15}.get(m, 1.0)
        g = np.zeros(n)
        for sid in ORDER:
            if mood_of[sid] == m:
                t0, sh = TL[sid]
                g[secs(t0):secs(t0 + sh.dur)] = 1.0
        g = np.convolve(g, np.ones(k) / k, mode="same")          # equal-length crossfades at every mood change
        out[:len(bed)] += bed * g[:len(bed), None]
    # automatic accent where the story peaks: entering the epic bed (other accents are explicit MUSIC_CUES)
    prev = None
    for sid in ORDER:
        m = mood_of[sid]
        if prev is not None and m != prev and m == "epic":
            cues = list(cues) + [(sid, 0.0, "hit")]
        prev = m
    for c in cues:
        sid, lt, kind = c[0], c[1], c[2]
        T = at(sid, lt)
        i0 = secs(T)
        if kind == "stop":                                       # deliberate pause in the music
            d = c[3] if len(c) > 3 else 1.0
            g = np.ones(n)
            a, b = i0, min(n, i0 + secs(d))
            g[a:b] = 0.0
            fo, fi = secs(0.05), secs(0.35)
            g[max(0, a - fo):a] = np.linspace(1, 0, a - max(0, a - fo))
            g[b:min(n, b + fi)] = np.linspace(0, 1, min(n, b + fi) - b)
            out *= g[:, None]
        elif kind == "hit":
            x = music_hit(i0)
            m = min(len(x), n - i0)
            out[i0:i0 + m] += np.stack([x[:m], x[:m]], 1) * 0.12
        elif kind == "riser":
            d = c[3] if len(c) > 3 else 1.5
            x = music_riser(d, i0)
            a = max(0, i0 - len(x))
            out[a:i0] += np.stack([x[-(i0 - a):], x[-(i0 - a):]], 1) * 0.08
    fade = np.clip(np.arange(n) / SR / 0.3, 0, 1) * np.clip((total - np.arange(n) / SR) / 1.6, 0, 1)
    return out * fade[:, None] * 1.6, mood_of            # 1.6: bed sits ~5 dB under the voice between lines


def sidechain(vo, n, depth_db=-10.0, attack=0.06, release=0.4, look=0.08):
    """Gain curve (0..1) that ducks a layer under the voice: fast attack, slow release, a little look-ahead."""
    hop = SR // 100
    m = n // hop + 1
    v = np.zeros(m * hop)
    v[:min(len(vo), len(v))] = np.abs(vo[:len(v)])
    lvl = v.reshape(m, hop).max(1)
    key = np.clip(lvl / 0.05, 0, 1)
    key = np.roll(key, -int(look * 100))
    env = np.zeros(m)
    a, r = 1 - math.exp(-1 / (attack * 100)), 1 - math.exp(-1 / (release * 100))
    e = 0.0
    for i in range(m):
        e += (key[i] - e) * (a if key[i] > e else r)
        env[i] = e
    g = 10 ** (depth_db * env / 20)
    return np.interp(np.arange(n), np.arange(m) * hop, g)


# ================================================================ loudness + gaps
def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def lufs(x):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        p = f.name
    write_wav(p, x)
    r = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    os.unlink(p)
    v = [l for l in r.stderr.splitlines() if l.strip().startswith("I:")]
    return float(v[-1].split()[1]) if v else -70.0


def soft_limit(x):
    return np.tanh(x * 1.05) / np.tanh(1.05)


def loudness_gain(mix, target=TARGET_LUFS):
    """Gain that brings `mix` (after the soft limiter) to the target integrated loudness, peak below the ceiling."""
    g = 1.0
    for _ in range(3):
        y = mix * g
        pk = np.abs(y).max()
        if pk > CEILING * 1.6:                                   # keep the limiter gentle: at most ~4 dB of squash
            g *= CEILING * 1.6 / pk
            y = mix * g
        L = lufs(soft_limit(y))
        g *= 10 ** ((target - L) / 20)
    return g


def dead_air(mix, total, win=0.25, floor_db=-52.0, min_len=0.5):
    """Spans where the whole mix is near silent (unintended acoustic holes)."""
    h = secs(win)
    m = len(mix) // h
    rms = np.sqrt((mix[:m * h] ** 2).mean(1).reshape(m, h).mean(1)) + 1e-9
    db = 20 * np.log10(rms)
    out, start = [], None
    for i, d in enumerate(db):
        t = i * win
        quiet = d < floor_db and 0.3 < t < total - 1.6
        if quiet and start is None:
            start = t
        elif not quiet and start is not None:
            if t - start >= min_len:
                out.append((start, t))
            start = None
    return out
