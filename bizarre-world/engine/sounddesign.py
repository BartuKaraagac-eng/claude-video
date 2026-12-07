"""Sound design for the Tiko clips, fully synthesised (no samples, no third-party audio).

  python3 sounddesign.py look   out.wav   -> Looktest (walk, point, Grandma's time stop)
  python3 sounddesign.py sprint out.wav   -> Sprint test

Buses: ambience (birds, breeze), music (marimba, pizzicato bass, light percussion), foley (plastic footsteps,
whooshes, clicks) and comedy / story SFX. Every event is tied to the animation timing read from the clip
modules, so picture and sound stay in sync when timings change."""
import math
import sys
import wave
import numpy as np

SR = 48000
# gain staging (pre-master): music sits under the foley, the time-stop hit peaks just below full scale
MUSIC_GAIN = 0.42


# ================================================================ helpers
def secs(x):
    return int(round(x * SR))


def tvec(dur):
    return np.arange(secs(dur)) / SR


def filt(x, lo=None, hi=None):
    """Zero-phase FFT filter, ~24 dB/oct skirts."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    m = np.ones_like(f)
    if hi:
        m /= 1 + (f / hi) ** 4
    if lo:
        m /= 1 + (lo / np.maximum(f, 1e-3)) ** 4
    return np.fft.irfft(X * m, n)


def reverb(x, sec=1.6, mix=0.3, seed=1, damp=6000):
    n = secs(sec)
    r = np.random.default_rng(seed)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / sec)
    ir = filt(ir, hi=damp)
    ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n
    wet = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)
    dry = np.concatenate([x, np.zeros(n)])
    return dry * (1 - mix) + wet * mix * 1.6


def env_ad(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


class Bus:
    def __init__(self, dur):
        self.x = np.zeros((secs(dur), 2))

    def add(self, sig, t0, gain=1.0, pan=0.0):
        i0 = secs(t0)
        if i0 >= len(self.x) or len(sig) == 0:
            return
        if i0 < 0:
            sig = sig[-i0:]; i0 = 0
        i1 = min(len(self.x), i0 + len(sig))
        g = np.array([math.sqrt(0.5 * (1 - pan)), math.sqrt(0.5 * (1 + pan))]) * gain
        s = sig[:i1 - i0]
        self.x[i0:i1] += (s[:, None] if s.ndim == 1 else s) * g


# ================================================================ instruments
def marimba(f, dur=0.7, vel=1.0):
    t = tvec(dur)
    a = np.minimum(1, t / 0.0015)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.24) + 0.32 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t / 0.045)
         + 0.1 * np.sin(2 * np.pi * 9.2 * f * t) * np.exp(-t / 0.012))
    click = filt(np.random.default_rng(int(f)).standard_normal(len(t)), lo=1500, hi=6000) * np.exp(-t / 0.003) * 0.15
    return (s * a + click) * vel


def pizz(f, dur=0.6, vel=1.0):
    t = tvec(dur)
    s = sum((1 / k) * np.sin(2 * np.pi * k * f * t) * np.exp(-t * (5 + 3 * k)) for k in range(1, 7))
    return s * np.minimum(1, t / 0.003) * vel


def kick(vel=1.0):
    t = tvec(0.35)
    f = 45 + 80 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12) * vel


def snare(vel=1.0, seed=0):
    t = tvec(0.25)
    n = filt(np.random.default_rng(seed).standard_normal(len(t)), lo=1200, hi=7000)
    return (0.8 * n * np.exp(-t / 0.07) + 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.04)) * vel


def hat(vel=1.0, seed=0):
    t = tvec(0.08)
    return filt(np.random.default_rng(seed).standard_normal(len(t)), lo=7000) * np.exp(-t / 0.018) * vel


def shaker(vel=1.0, seed=0):
    t = tvec(0.09)
    e = np.sin(np.pi * np.minimum(1, t / 0.07)) ** 2
    return filt(np.random.default_rng(seed).standard_normal(len(t)), lo=4000, hi=11000) * e * vel


# ================================================================ foley / sfx
def plastic_step(seed, weight=1.0):
    """Minifig sole on a tile: hard plastic tick + small resonance + soft body thump."""
    r = np.random.default_rng(seed)
    t = tvec(0.12)
    fr = r.uniform(1500, 2100)
    tick = filt(r.standard_normal(len(t)), lo=2500) * np.exp(-t / 0.0025)
    res = np.sin(2 * np.pi * fr * t) * np.exp(-t / 0.011) * 0.5
    thump = np.sin(2 * np.pi * r.uniform(120, 160) * t) * np.exp(-t / 0.025) * 0.7 * weight
    return (tick * 0.6 + res + thump) * 0.9


def whoosh(dur=0.35, lo=300, hi=3000, seed=0, peak=0.5):
    t = tvec(dur)
    n = filt(np.random.default_rng(seed).standard_normal(len(t)), lo=lo, hi=hi)
    e = np.interp(t, [0, dur * peak, dur], [0, 1, 0]) ** 1.5
    return n * e


def click(seed=0):
    t = tvec(0.05)
    return filt(np.random.default_rng(seed).standard_normal(len(t)), lo=3000) * np.exp(-t / 0.002) + \
        np.sin(2 * np.pi * 2600 * t) * np.exp(-t / 0.006) * 0.4


def ting():
    t = tvec(1.2)
    s = (np.sin(2 * np.pi * 3520 * t) + 0.6 * np.sin(2 * np.pi * 5280 * t) + 0.3 * np.sin(2 * np.pi * 7900 * t)) * env_ad(len(t), 0.002, 0.18)
    return reverb(s, 1.2, 0.35, seed=3)


def sparkle():
    out = np.zeros(secs(0.9))
    for i, f in enumerate((2093, 2637, 3136, 4186)):
        s = np.sin(2 * np.pi * f * tvec(0.5)) * env_ad(secs(0.5), 0.002, 0.12)
        i0 = secs(0.045 * i)
        out[i0:i0 + len(s)] += s[:len(out) - i0] * (0.8 - 0.1 * i)
    return reverb(out, 0.9, 0.35, seed=5)


def slide_whistle_down(dur=0.42):
    """Comedy 'uh-oh' for Tiko's gasp."""
    t = tvec(dur)
    f = 1650 * (600 / 1650) ** (t / dur) * (1 + 0.025 * np.sin(2 * np.pi * 7 * t))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    breath = filt(np.random.default_rng(9).standard_normal(len(t)), lo=1500, hi=5000) * 0.08
    return (s + breath) * np.interp(t, [0, 0.03, dur * 0.75, dur], [0, 1, 0.8, 0])


def record_scratch():
    t = tvec(0.42)
    f = np.interp(t, [0, 0.1, 0.22, 0.32, 0.42], [260, 1500, 380, 900, 150])
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1) - 1
    n = filt(np.random.default_rng(13).standard_normal(len(t)), lo=800, hi=6000)
    s = filt(saw * 0.6 + n * 0.5 * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * f * t / 4))), hi=5000)
    return s * np.interp(t, [0, 0.01, 0.38, 0.42], [0, 1, 0.8, 0])


def snare_roll(dur, seed=0):
    """Accelerating, swelling roll (comic tension)."""
    out = np.zeros(secs(dur + 0.3))
    tk, k = 0.0, 0
    while tk < dur:
        g = 0.25 + 0.75 * (tk / dur) ** 1.5
        s = snare(g, seed=seed + k)
        i0 = secs(tk)
        out[i0:i0 + len(s)] += s[:len(out) - i0]
        tk += 0.09 - 0.05 * (tk / dur); k += 1
    return out


def bird_chirp(seed):
    r = np.random.default_rng(seed)
    out = []
    for _ in range(r.integers(2, 5)):
        d = r.uniform(0.04, 0.09)
        t = tvec(d)
        f0, f1 = r.uniform(2600, 3600), r.uniform(3800, 5200)
        if r.random() < 0.4:
            f0, f1 = f1, f0
        f = f0 + (f1 - f0) * (t / d) + 120 * np.sin(2 * np.pi * 38 * t)
        out.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2)
        out.append(np.zeros(secs(r.uniform(0.03, 0.08))))
    return np.concatenate(out)


def breeze(dur, seed=0):
    t = tvec(dur)
    n = filt(np.random.default_rng(seed).standard_normal(len(t)), lo=80, hi=520)
    m = 0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t + 1.3) * np.sin(2 * np.pi * 0.07 * t)
    return n * m


def ambience(bus, t0, t1, gain=1.0, seed=0, bird_until=None):
    r = np.random.default_rng(seed)
    b = breeze(t1 - t0, seed)
    b *= np.interp(tvec(t1 - t0), [0, 0.3, t1 - t0 - 0.05, t1 - t0], [0, 1, 1, 0])
    bus.add(np.stack([b, np.roll(b, 900)], 1), t0, 0.05 * gain)
    tb, k = t0 + r.uniform(0.2, 0.6), 0
    stop = bird_until if bird_until is not None else t1
    while tb < stop - 0.3:
        bus.add(reverb(bird_chirp(seed * 100 + k), 0.7, 0.25, seed=k), tb, 0.05 * gain * r.uniform(0.6, 1.0), r.uniform(-0.8, 0.8))
        tb += r.uniform(0.7, 1.5); k += 1


# ================================================================ time-stop design (Looktest)
def timestop(bus, TC):
    r = np.random.default_rng(7)
    # menacing rumble (pulses like the lettering), swells into the release and stays low under the frozen world
    t = tvec(2.6)
    rum = filt(r.standard_normal(len(t)), hi=140) * 6 + 0.5 * np.sin(2 * np.pi * 41 * t) + 0.3 * np.sin(2 * np.pi * 61.5 * t)
    rum *= 0.55 + 0.45 * np.sin(2 * np.pi * 7.5 * t)
    rum *= np.interp(t, [0, 0.55, 0.62, 1.2, 2.6], [0.0, 1.0, 0.5, 0.25, 0.0])
    bus.add(rum, TC - 0.6, 0.28)
    # reverse riser
    t = tvec(0.6)
    bus.add(filt(r.standard_normal(len(t)), lo=1500) * (t / t[-1]) ** 3, TC - 0.6, 0.3)
    # release: sub drop, inharmonic gong, crack, sinking warp chord, long tail
    t = tvec(1.6)
    f = 90 * np.exp(-t * 3) + 32
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(t), 0.003, 0.6)
    gong = sum(a * np.sin(2 * np.pi * fr * t + p) * np.exp(-t / d) for fr, a, d, p in
               [(196, 1.0, 1.4, 0), (196 * 2.76, 0.6, 0.9, 1), (196 * 5.4, 0.35, 0.5, 2), (196 * 8.93, 0.2, 0.3, 3), (233, 0.5, 1.2, 4)])
    crack = filt(r.standard_normal(len(t)), lo=2500) * env_ad(len(t), 0.001, 0.04)
    fw = 880 * np.exp(-t * 2.2) + 60
    warp = sum(np.sin(2 * np.pi * np.cumsum(fw * m) / SR) / (k + 1) for k, m in enumerate([1, 1.5, 2.01, 3])) * np.interp(t, [0, 0.05, 1.3, 1.6], [0, 1, 0.3, 0])
    bus.add(reverb(0.9 * sub + 0.32 * gong + 0.5 * crack + 0.22 * warp, 3.0, 0.45, seed=2), TC, 0.3)
    # frozen-world clock, slowing down
    tk, gap, k = TC + 0.4, 0.22, 0
    while tk < TC + 1.75:
        t = tvec(0.08)
        c = filt(r.standard_normal(len(t)), lo=3000) * env_ad(len(t), 0.0005, 0.008) + np.sin(2 * np.pi * (2100 if k % 2 else 1600) * t) * env_ad(len(t), 0.0005, 0.02)
        bus.add(reverb(c, 0.8, 0.4, seed=k), tk, 0.22 * math.exp(-(tk - TC - 0.4) * 0.6), 0.25 if k % 2 else -0.25)
        tk += gap; gap *= 1.22; k += 1


def tape_stop(x, t0, d):
    """Music bus winds down like a stopping tape between t0 and t0 + d, silence after."""
    out = x.copy()
    i0, i1 = secs(t0), min(len(x), secs(t0 + d))
    tt = np.arange(i1 - i0) / SR
    pos = (t0 + tt - tt ** 2 / (2 * d)) * SR
    for c in range(x.shape[1]):
        out[i0:i1, c] = np.interp(pos, np.arange(len(x)), x[:, c]) * np.interp(tt, [0, d * 0.7, d], [1, 0.8, 0])
    out[i1:] = 0
    return out


# ================================================================ mixes
def mix_look():
    import lookclip3 as L
    END = L.END
    amb, mus, fx = Bus(END), Bus(END), Bus(END)
    TA, TC = L.TA, L.TC
    # --- walk contacts from the gait itself (step index changes) + the settle step
    steps, prev = [], None
    for i in range(int(TA * 1000)):
        t = i / 1000
        d = L.trap(t - L.T_HOLD, TA - L.T_HOLD, L.DIST)
        k = math.floor((d + L.STRIDE / 2) / L.STRIDE)
        if prev is not None and k != prev:
            steps.append(t)
        prev = k
    steps.append(steps[-1] + 0.3)                     # last half step closes the feet
    # ambience: birds stop when the menace starts (nature senses it), everything cuts when time stops
    ambience(amb, 0.0, TC, 1.0, seed=4, bird_until=TC - 0.75)
    # --- music: jaunty walk theme, eighth notes ON Tiko's footsteps ("mickey-mousing"), C major
    E = float(np.mean(np.diff(steps[1:-2])))        # eighth note = one step
    T0 = steps[0] - 2 * E                             # pickup so the first downbeat lands on the first step
    melody = [72, None, 76, 79, 74, None, 71, 74, 76, None, 72, 76, 77, 76, 74, None, 71, 74, 77, 79]
    bass = [48, 55, 43, 50, 45, 52, 41, 48, 43, 50]
    chords = [(60, 64, 67), (59, 62, 67), (57, 60, 64), (57, 60, 65), (59, 62, 65)]
    for i, m in enumerate(melody):
        if m is not None:
            mus.add(marimba(midi(m), vel=0.9 if i % 2 == 0 else 0.7), T0 + 2 * E + i * E, 0.32, 0.15)
    for i, m in enumerate(bass):
        mus.add(pizz(midi(m)), T0 + 2 * E + i * 2 * E, 0.42, -0.1)
    for h, ch in enumerate(chords):
        for j in (1, 3):
            for m in ch:
                mus.add(marimba(midi(m), 0.4, 0.5), T0 + 2 * E + (4 * h + j) * E, 0.1, -0.25)
    for i in range(24):
        mus.add(shaker(0.8 if i % 2 else 0.5, seed=i), T0 + i * E, 0.07, 0.3)
    mus.add(marimba(midi(67), vel=0.8), T0, 0.28); mus.add(marimba(midi(69), vel=0.8), T0 + E, 0.28)   # pickup
    mus.x = tape_stop(mus.x, 5.62, 0.26)            # comic beat: the music grinds to a halt when Grandma turns smug
    # --- foley
    for k, ts in enumerate(steps):
        fx.add(plastic_step(100 + k, 1.0 if k < len(steps) - 1 else 0.6), ts, 0.3, -0.1 if k % 2 else 0.1)
    fx.add(plastic_step(200, 0.5), TA + 0.35, 0.18, -0.3)       # turn, two pivot steps
    fx.add(plastic_step(201, 0.5), TA + 0.6, 0.18, -0.3)
    fx.add(whoosh(0.32, 400, 3500, seed=3, peak=0.6), TA + 0.68, 0.22, -0.3)    # the point
    fx.add(sparkle(), TA + 1.15, 0.16, -0.3)                        # smug grin
    fx.add(click(4), 5.79, 0.25, 0.5)                               # Grandma pushes her glasses...
    fx.add(ting(), 5.84, 0.25, 0.5)                                 # ...glint
    fx.add(whoosh(0.4, 300, 2500, seed=5, peak=0.5), 5.95, 0.22, 0.5)   # arms sweep back
    fx.add(plastic_step(300, 0.6), 6.13, 0.18, 0.5)
    fx.add(plastic_step(301, 0.6), 6.31, 0.18, 0.5)
    fx.add(slide_whistle_down(), 6.24, 0.13, -0.4)                  # Tiko's gasp
    fx.add(whoosh(0.22, 500, 6000, seed=6, peak=0.75), 6.42, 0.45, 0.2)   # the release
    timestop(fx, TC)
    fx.add(ting(), 8.02, 0.2, 0.3)                                  # final glint as a button
    return amb.x + MUSIC_GAIN * mus.x + fx.x


def mix_sprint():
    import sprint as S
    END = S.END
    amb, mus, fx = Bus(END), Bus(END), Bus(END)
    ambience(amb, 0.0, END, 1.0, seed=8)
    # wind-up: comic snare roll building to the launch, head snap whoosh
    mus.add(snare_roll(S.T_GO - 0.3, seed=40), 0.3, 0.12)
    fx.add(whoosh(0.2, 600, 4000, seed=21, peak=0.5), 0.36, 0.12)
    # chase theme (A minor), eighth note = one sprint step, cut by a record scratch at the skid
    E = float(np.median(np.diff(S.CONTACTS[-7:])))     # top-speed step interval (the first steps are quicker/shorter)
    t0 = S.T_GO
    bass = [45, 45, 52, 45, 43, 45, 48, 50]
    mel = [69, None, 72, 76, 74, 72, 69, None, 67, None, 71, 74, 72, 71, 67, 64]
    n8 = int((S.T_SKID - t0) / E)
    for i in range(n8):
        mus.add(pizz(midi(bass[i % 8]), 0.3), t0 + i * E, 0.4)
        m = mel[i % 16]
        if m is not None and i >= 4:
            mus.add(marimba(midi(m), 0.4, 0.85), t0 + i * E, 0.26, 0.2)
        mus.add(hat(0.8 if i % 2 else 0.4, seed=i), t0 + i * E, 0.08, -0.3)
        if i % 4 == 0:
            mus.add(kick(), t0 + i * E, 0.4)
        if i % 4 == 2:
            mus.add(snare(0.7, seed=60 + i), t0 + i * E, 0.18)
    m = mus.x; m[secs(S.T_SKID):] = 0; mus.x = m
    mus.add(kick(1.2), t0, 0.45); mus.add(marimba(midi(57), 0.8), t0, 0.3)
    mus.add(record_scratch(), S.T_SKID - 0.02, 0.32)
    # foley
    fx.add(whoosh(0.6, 600, 4000, seed=22, peak=0.2), S.T_GO - 0.05, 0.4)
    for k, tc in enumerate(S.CONTACTS):
        fx.add(plastic_step(500 + k), tc, 0.32, -0.1 if k % 2 else 0.1)
    t = tvec(S.T_STOP - S.T_SKID + 0.1)
    r = np.random.default_rng(31)
    scrape = filt(r.standard_normal(len(t)), hi=2500) * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * t))
    squeak = 0.25 * np.sin(2 * np.pi * np.cumsum(1300 - 500 * t / t[-1]) / SR)
    fx.add((scrape + squeak) * np.interp(t, [0, 0.03, t[-1] * 0.8, t[-1]], [0, 1, 0.7, 0]), S.T_SKID, 0.32)
    fx.add(plastic_step(600, 1.6), S.T_STOP, 0.4)
    fx.add(whoosh(0.25, 500, 3500, seed=23, peak=0.5), S.T_SKID + 0.05, 0.25)     # arms flail
    # comedy button: tiny ta-da when he grins at the camera
    tg = S.T_SKID + 0.98
    for i, mm in enumerate((67, 72, 76)):
        fx.add(marimba(midi(mm), 0.8, 0.9), tg + i * 0.09, 0.14 if i < 2 else 0.18, 0.2)
    return amb.x + 0.8 * MUSIC_GAIN * mus.x + fx.x


def master(x, path):
    x = x - x.mean(0)
    x = np.tanh(x * 1.1) / np.tanh(1.1)               # gentle soft-clip on peaks only
    x *= 0.89 / max(1e-6, np.abs(x).max())                      # peak -1 dBFS
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    which, out = sys.argv[1], sys.argv[2]
    master(mix_look() if which == "look" else mix_sprint(), out)
