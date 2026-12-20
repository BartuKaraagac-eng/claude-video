"""EP009 hook previews: rendered shots + placeholder VO + signature sting + street ambience + SFX + word captions -> MP4.
No music (the user adds his own sound on TikTok). Captions skip "BIZARRE" (the signature lettering shows it).

  python3 episodes/ep009/preview9.py [H1 H5 H3]      -> episodes/ep009/out/preview/EP009_hook_<H>.mp4
VO: scratchpad ep9vo/<H>.wav + .json (Kokoro placeholder at the Adam x1.20 rate, word times proportional)."""
import json
import os
import subprocess
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import numpy as np                                    # noqa: E402
import cv2                                            # noqa: E402
from PIL import Image, ImageDraw, ImageFont           # noqa: E402

import audio2 as A                                    # noqa: E402
from sounddesign import SR, secs, tvec, filt, env_ad, reverb, whoosh, ting, kick, click   # noqa: E402

VO_DIR = os.environ.get("EP9_VO", "/tmp/claude-0/s/441296776654/scratchpad/ep9vo")
SHOTS = os.environ.get("EP9_SHOTS") or os.path.join(HERE, "out", "shots")      # EP9_SHOTS=out/shots_draft for LQ
TAG = os.environ.get("EP9_TAG", "")                                               # file-name suffix, e.g. _LQ
OUT = os.path.join(HERE, "out", "preview")
FPS, W, H = 30, 1080, 1920
SIG_T0 = 0.50
CUTS = {"H1": ["H1", "Z1"], "H5": ["H5", "Z5"], "H3": ["H3"], "H3M": ["H3M"], "H3N": ["H3N"]}
CAP_Y = {"H3N": 1490}                                  # H3N: faces sit higher in the close-ups, captions on the chest
FONT = os.path.join(HERE, "..", "..", "engine", "fonts", "InterDisplay-ExtraBold.otf")
YELLOW, WHITE = (255, 228, 48), (255, 255, 255)


# ---------------------------------------------------------------- audio
def mono_wav(path):
    with wave.open(path) as w:
        n, sr, ch = w.getnframes(), w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), "<i2").astype(np.float64) / 32768
    if ch == 2:
        x = x.reshape(-1, 2).mean(1)
    if sr != SR:
        x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    return x


def put(bus, t, x, gain=1.0, pan=0.0):
    i0 = secs(t)
    if i0 >= len(bus):
        return
    x = x[:len(bus) - i0] * gain
    if x.ndim == 1:
        bus[i0:i0 + len(x), 0] += x * (1 - max(0.0, pan))
        bus[i0:i0 + len(x), 1] += x * (1 + min(0.0, pan))
    else:
        bus[i0:i0 + len(x)] += x


def engine_rumble(dur, rev=None, seed=1):
    t = tvec(dur)
    f = 38 + (rev(t) if rev else 0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.4 + np.sin(ph * 2) * 0.3
    x = filt(x, lo=30, hi=400) + filt(np.random.default_rng(seed).standard_normal(len(t)), lo=60, hi=500) * 0.3
    return x * env_ad(len(t), 0.05, 0.3)


def screech(dur, seed=2):
    t = tvec(dur)
    r = np.random.default_rng(seed)
    x = np.sin(2 * np.pi * np.cumsum(2300 + 400 * np.sin(t * 23) + 150 * r.standard_normal(len(t)).cumsum() / 400) / SR)
    x = x * 0.5 + filt(r.standard_normal(len(t)), lo=1800, hi=4200) * 0.6
    return x * np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.25)


def stamp(seed=3):
    t = tvec(0.35)
    thud = np.sin(2 * np.pi * (140 * np.exp(-t * 18) + 60) * t) * np.exp(-t / 0.07)
    x = thud + filt(np.random.default_rng(seed).standard_normal(len(t)), lo=200, hi=3000) * np.exp(-t / 0.02) * 0.6
    return reverb(x, 0.4, 0.15, seed=seed)


def slurp(dur=0.5, seed=4):
    t = tvec(dur)
    r = np.random.default_rng(seed)
    g = (np.sin(2 * np.pi * 14 * t) > 0.2) * 1.0
    return filt(r.standard_normal(len(t)), lo=500, hi=2500) * g * env_ad(len(t), 0.05, 0.3) * 0.7


def flutter(dur, seed=5):
    """Many bills through the air: paper flaps (band noise, fast amplitude modulation) + small whooshes."""
    t = tvec(dur)
    r = np.random.default_rng(seed)
    m = 0.5 + 0.5 * np.sin(2 * np.pi * (17 + 5 * np.sin(t * 3)) * t)
    x = filt(r.standard_normal(len(t)), lo=1200, hi=6500) * m * 0.5
    for k in range(int(dur * 6)):
        w = whoosh(0.25, 600, 4000, seed=seed * 50 + k, peak=0.4)
        i0 = secs(k / 6 + r.uniform(0, 0.1))
        x[i0:i0 + len(w)] += w[:len(x) - i0] * 0.5
    return x * np.minimum(1, t / 0.1) * np.minimum(1, (dur - t) / 0.4)


def sfx_for(h, bus):
    if h == "H1":
        rev = lambda t: 14 * np.clip((t - 1.0) / 0.4, 0, 1) + 10 * np.clip((t - 3.3) / 0.5, 0, 1)   # noqa: E731
        put(bus, 0.0, engine_rumble(4.3, rev), 0.10)
        put(bus, 0.20, stamp(), 0.30)
        put(bus, 0.0, click(7) * 2, 0.06, pan=-0.3)                   # cash rustle
        put(bus, 1.45, screech(1.7), 0.07, pan=0.2)
        put(bus, 3.30, whoosh(0.8, 120, 900, seed=8, peak=0.6), 0.18)
        put(bus, 4.30, A.sfx_v2("cloth", 9)[0], 0.05)
    elif h == "H5":
        put(bus, 0.05, click(11) * 2, 0.06)                             # the juice box changes hands
        put(bus, 0.40, stamp(12), 0.28)
        put(bus, 0.85, slurp(0.55, 13), 0.10)
        put(bus, 2.30, slurp(0.7, 14), 0.10)
        s, g = A.sfx_v2("steps", 15)
        put(bus, 1.60, s, g * 0.5)
        put(bus, 3.30, s, g * 0.5)
    elif h == "H3":
        put(bus, 0.0, flutter(4.6), 0.10)
        for k, tp in enumerate((1.75, 2.55, 3.35)):
            put(bus, tp, ting(), 0.08 + 0.03 * k)
        put(bus, 3.35, A.sfx_v2("impact", 16)[0], 0.20)
    elif h == "H3M":
        t = tvec(5.3)
        motor = filt(np.sign(np.sin(2 * np.pi * np.cumsum(118 + 6 * np.sin(t * 7)) / SR)), lo=80, hi=1800) * 0.4
        motor *= np.minimum(1, (5.3 - t) / 0.25)
        put(bus, 0.0, motor, 0.06, pan=-0.4)                           # the money blower
        put(bus, 0.0, flutter(5.6), 0.11)
        for k, tp in enumerate((3.35, 3.85, 4.25)):
            put(bus, tp, ting(), 0.08 + 0.03 * k)
        for k in range(20):                                             # the tag rolls like a slot machine
            put(bus, 4.65 + k * 0.033, click(30 + k), 0.12, pan=0.3)
        put(bus, 5.30, stamp(31), 0.30)                                 # ... and snaps back to $0
        put(bus, 5.30, A.sfx_v2("impact", 32)[0], 0.14)
        put(bus, 6.45, A.sfx_v2("react", 33)[0], 0.5)                   # small sad blip when he looks down
    elif h == "H3N":
        t = tvec(5.2)
        motor = filt(np.sign(np.sin(2 * np.pi * np.cumsum(118 + 6 * np.sin(t * 7)) / SR)), lo=80, hi=1800) * 0.4
        motor *= np.minimum(1, (5.2 - t) / 0.25)
        put(bus, 0.0, motor, 0.05, pan=-0.5)                           # the money blower (off screen left in A)
        put(bus, 0.0, flutter(6.4), 0.11)
        for k, tp in enumerate((0.15, 0.52, 0.98, 1.31, 1.79, 2.05)):   # bundles slap into Tiko's arms
            put(bus, tp, click(60 + k) * 1.6, 0.10, pan=0.1)
        put(bus, 2.30, whoosh(0.9, 150, 1400, seed=61, peak=0.5), 0.16)  # reveal move
        put(bus, 2.36, A.sfx_v2("cloth", 62)[0], 0.06)
        for k, tp in enumerate((3.70, 4.00, 4.22)):
            put(bus, tp, ting(), 0.08 + 0.03 * k)
        put(bus, 4.72, whoosh(0.3, 400, 3000, seed=63, peak=0.2), 0.16)  # punch-in
        for k in range(16):                                             # the tag rolls like a slot machine
            put(bus, 4.78 + k * 0.033, click(30 + k), 0.12, pan=0.2)
        put(bus, 5.30, stamp(31), 0.30)                                 # ... and snaps back to $0
        put(bus, 5.30, A.sfx_v2("impact", 32)[0], 0.14)
        put(bus, 6.10, A.sfx_v2("cloth", 64)[0], 0.07)                  # shoulders drop
        put(bus, 6.35, A.sfx_v2("react", 33)[0], 0.45)                  # small sad blip when he looks down


def build_audio(h, dur, vo):
    n = secs(dur)
    v = np.zeros((n, 2)); put(v, 0.0, vo, 1.0)
    s = np.zeros((n, 2)); put(s, SIG_T0, A.signature_sting(), 0.42)
    sfx_for(h, s)
    amb = A.ambience("city", dur, seed=9)[:n]
    if len(amb) < n:
        amb = np.vstack([amb, np.zeros((n - len(amb), 2))])
    duck = A.sidechain(v.mean(1), n) if hasattr(A, "sidechain") else 1.0
    mix = v + s + amb * (duck[:, None] if np.ndim(duck) else 1.0)
    g = A.loudness_gain(mix)
    out = A.soft_limit(mix * g)
    return out, A.lufs(out), np.abs(out).max()


# ---------------------------------------------------------------- captions
def word_list(js):
    out = []
    for piece in js:
        for w in piece["words"]:
            if w["text"].strip(",.!?").upper() == "BIZARRE":
                continue
            out.append((w["start"], w["end"], w["text"]))
    return out


def groups(words, maxw=3):
    gs, cur = [], []
    for w in words:
        if cur and (len(cur) >= maxw or w[0] - cur[-1][1] > 0.35 or cur[-1][2][-1] in ".?!,"):
            gs.append(cur); cur = []
        cur.append(w)
    if cur:
        gs.append(cur)
    return gs


_F = {}


def font(sz):
    if sz not in _F:
        _F[sz] = ImageFont.truetype(FONT, sz)
    return _F[sz]


def caption(img, t, gs, y=1330):
    for gi, g in enumerate(gs):
        end = g[-1][1] + 0.25
        if gi + 1 < len(gs):
            end = min(end, gs[gi + 1][0][0])
        if not (g[0][0] <= t < end):
            continue
        cur = max([k for k, w in enumerate(g) if w[0] <= t] or [0])
        im = Image.fromarray(img[..., ::-1])
        d = ImageDraw.Draw(im)
        sizes = [104 if k == cur else 88 for k in range(len(g))]
        txt = [w[2].upper() for w in g]
        widths = [d.textlength(s, font=font(z)) for s, z in zip(txt, sizes)]
        sp = 26
        x = (W - (sum(widths) + sp * (len(g) - 1))) / 2
        for k, (s, z, wd) in enumerate(zip(txt, sizes, widths)):
            if k > cur:
                break
            d.text((x, y), s, font=font(z), fill=YELLOW if k == cur else WHITE, anchor="lm", stroke_width=9,
                   stroke_fill=(0, 0, 0))
            x += wd + sp
        return np.asarray(im)[..., ::-1].copy()
    return img


# ---------------------------------------------------------------- video
def frames(shot_ids):
    for sid in shot_ids:
        cap = cv2.VideoCapture(os.path.join(SHOTS, sid + ".mp4"))
        while True:
            ok, f = cap.read()
            if not ok:
                break
            yield f
        cap.release()


def make(h):
    os.makedirs(OUT, exist_ok=True)
    js = json.load(open(os.path.join(VO_DIR, h + ".json")))
    vo = mono_wav(os.path.join(VO_DIR, h + ".wav"))
    gs = groups(word_list(js))
    n_fr = 0
    for sid in CUTS[h]:
        c = cv2.VideoCapture(os.path.join(SHOTS, sid + ".mp4"))
        n_fr += int(c.get(cv2.CAP_PROP_FRAME_COUNT)); c.release()
    dur = n_fr / FPS
    audio, L, pk = build_audio(h, dur, vo)
    wav = os.path.join(OUT, f"_{h}.wav")
    A.write_wav(wav, audio)
    dst = os.path.join(OUT, f"EP009_hook_{h}{TAG}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", dst], stdin=subprocess.PIPE)
    for k, f in enumerate(frames(CUTS[h])):
        if f.shape[:2] != (H, W):
            f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
        p.stdin.write(caption(f, k / FPS, gs, CAP_Y.get(h, 1330)).tobytes())
    p.stdin.close()
    rc = p.wait()
    os.unlink(wav)
    print(f"{h}: {dst}  {dur:.2f} s, {n_fr} frames, {L:.1f} LUFS, peak {20 * np.log10(pk):.1f} dBFS, ffmpeg rc {rc}")


if __name__ == "__main__":
    for h in sys.argv[1:] or ["H1", "H5", "H3", "H3M"]:
        make(h)
