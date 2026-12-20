"""Episode post: VO placement (word-anchored), own synthesised sound (music, ambience, SFX), ducked mix, captions (ASS + SRT),
picture concat, final mux (captioned + clean).   python3 bw.py <ep> post [out_dir]"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np

import paths  # noqa: E402  (episode selected by bw.py)
import shots  # noqa: E402
import episode as EP  # noqa: E402  (episode config: VO_PLAN, SFX, ambience map, caption tweaks)
import sounddesign as SD  # noqa: E402
import audio2 as A2  # noqa: E402  (audio v2: ambience beds, score, v2 SFX, sidechain, loudness, gap check)
from sounddesign import SR, secs, tvec, filt, reverb, env_ad, midi, Bus, marimba, pizz, shaker, plastic_step, whoosh, click, ting, \
    sparkle, slide_whistle_down, bird_chirp, breeze  # noqa: E402

FPS = 30
VO_DIR = paths.vo_dir()
SHOT_DIR = paths.shots_dir()                      # out/shots, or out/shots_draft with --draft (test cuts)
FONT_DIR = paths.FONT_DIR
MUSIC_RMS = 0.0863          # level of the channel music bed (= the EP002 synthesized bed it replaced)


# ================================================================ timeline
def timeline():
    t, out = 0.0, {}
    order = []
    for sid in shots.ORDER:
        sh = shots.SHOTS[sid]
        out[sid] = (t, sh)
        order.append(sid)
        t += round(sh.dur * FPS) / FPS
    return out, order, t


TL, ORDER, TOTAL = timeline()


def at(sid, dt=0.0):
    return TL[sid][0] + dt


# ================================================================ voice-over: split at sentence words, anchored to picture
# (VO id, [(first word of the piece, absolute start)])  - a piece runs until the next piece's first word
VO_PLAN = EP.vo_plan(at)
GAP = 0.18


def _decode(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def _speech_rms(x):
    h = secs(0.05)
    m = len(x) // h
    r = np.sqrt((x[:m * h] ** 2).reshape(m, h).mean(1))
    act = r[r > r.max() * 0.1] if m else r
    return float(np.sqrt(np.mean(act ** 2))) if len(act) else 1e-6


def place_vo():
    if not os.path.exists(os.path.join(VO_DIR, "words.json")) and getattr(EP, "SILENT_CAPTIONS", None):
        # test cut without a voice: captions from the script, words spread evenly over each line's window
        caps = []
        for a, b, txt in EP.SILENT_CAPTIONS:
            ws = txt.split()
            if not ws:
                continue
            d = (b - a) / len(ws)
            caps += [(a + i * d, a + (i + 1) * d - 0.02, w) for i, w in enumerate(ws)]
        return np.zeros(secs(TOTAL + 1)), caps
    words = json.load(open(os.path.join(VO_DIR, "words.json")))
    vo = np.zeros(secs(TOTAL + 1))
    caps = []                                         # (start, end, text) per word, absolute
    # audio v2: gentle line leveling - each line moves halfway toward the episode's median speech level,
    # so a whispered or shouted take keeps its character without jumping out of (or vanishing under) the mix
    lv = {vid: _speech_rms(_decode(os.path.join(VO_DIR, vid + ".mp3"))) for vid, _ in VO_PLAN}
    med = float(np.median(list(lv.values())))
    for vid, pieces in VO_PLAN:
        x = _decode(os.path.join(VO_DIR, vid + ".mp3"))
        x = x * min(2.0, (med / max(lv[vid], 1e-6)) ** 0.5)
        ws = [w for w in words[vid]["words"] if w.get("type") == "word" and not w["text"].startswith("[")]
        if not ws:                                    # no alignment returned: spread the script words over the voiced span
            import re
            txt = re.sub(r"\[[^\]]*\]", "", words[vid]["prompt"]).split()
            lv = np.nonzero(np.abs(x) > 0.02)[0]
            v0, v1 = lv[0] / SR, lv[-1] / SR
            L = sum(len(w) + 1 for w in txt)
            c = v0
            for w in txt:
                d = (len(w) + 1) / L * (v1 - v0)
                ws.append(dict(text=w, start=c, end=c + d * 0.85))
                c += d
        # piece boundaries in word indices
        idx, k = [], 0
        for first, _ in pieces:
            w0, _, w1 = first.partition("|")
            while ws[k]["text"] != w0 or (w1 and ws[k + 1]["text"] != w1):
                k += 1
            idx.append(k)
            k += 1
        cursor = None
        for p, (first, anchor) in enumerate(pieces):
            a = idx[p]
            b = idx[p + 1] if p + 1 < len(pieces) else len(ws)
            s0 = ws[a]["start"] - 0.04 if p > 0 else 0.0
            s1 = (ws[b - 1]["end"] + ws[b]["start"]) / 2 if b < len(ws) else len(x) / SR
            s0 = max(0.0, min(s0, (ws[a - 1]["end"] + ws[a]["start"]) / 2)) if p > 0 else 0.0
            if p == 0:
                s0 = max(0.0, ws[a]["start"] - 0.06)
            start = anchor if anchor is not None else cursor
            if cursor is not None and start < cursor:
                start = cursor
            seg = x[secs(s0):secs(s1)].copy()
            fade = min(len(seg) // 4, secs(0.012))
            if fade > 0:
                seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
            i0 = secs(start)
            vo[i0:i0 + len(seg)] += seg[:len(vo) - i0]
            for w in ws[a:b]:
                caps.append((start + w["start"] - s0, start + w["end"] - s0, w["text"]))
            cursor = start + (s1 - s0) + (GAP if anchor is None else 0.0)
    return vo, caps


# ================================================================ sound design (own synthesis only)
def slide_up(dur=0.5):
    return slide_whistle_down(dur)[::-1].copy()


def pop_big(seed=0):
    r = np.random.default_rng(seed)
    t = tvec(0.5)
    n = filt(r.standard_normal(len(t)), lo=500, hi=9000) * np.exp(-t / 0.018)
    thump = np.sin(2 * np.pi * (180 * np.exp(-t * 9) + 50) * t) * np.exp(-t / 0.09)
    return reverb(n * 1.0 + thump * 0.8, 0.8, 0.25, seed=seed)


def rip(seed=0, dur=0.32):
    r = np.random.default_rng(seed)
    t = tvec(dur)
    am = (np.abs(np.sin(2 * np.pi * 38 * t)) ** 3) * 0.6 + 0.4
    return filt(r.standard_normal(len(t)), lo=1500, hi=8000) * am * env_ad(len(t), 0.01, dur * 0.7)


def splat(seed=0):
    r = np.random.default_rng(seed)
    t = tvec(0.25)
    return filt(r.standard_normal(len(t)), lo=200, hi=2200) * np.exp(-t / 0.05) + 0.5 * np.sin(2 * np.pi * 110 * t) * np.exp(-t / 0.06)


def ratchet(dur, rate=18.0, seed=0):
    out = np.zeros(secs(dur))
    t = 0.0
    k = 0
    while t < dur - 0.02:
        c = click(seed + k)
        i = secs(t)
        out[i:i + len(c)] += c[:len(out) - i] * 0.7
        t += 1.0 / rate
        k += 1
    return out


def engine(dur, f0=72.0):
    t = tvec(dur)
    ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.01 * np.sin(2 * np.pi * 0.7 * t))) / SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 9))
    am = 0.75 + 0.25 * np.sin(2 * np.pi * 14 * t)
    return filt(saw * am, hi=1400) * 0.5


def rain_amb(dur, seed=0):
    r = np.random.default_rng(seed)
    n = filt(r.standard_normal(secs(dur)), lo=900, hi=7000)
    drops = np.zeros(secs(dur))
    for k in range(int(dur * 25)):
        i = r.integers(0, len(drops) - 600)
        drops[i:i + 300] += filt(r.standard_normal(300), lo=2000, hi=8000) * np.exp(-np.arange(300) / 60) * r.uniform(0.2, 1)
    return n * 0.5 + drops * 0.4


AMB_KIND = {"bank": "street", "bank_rain": "rain", "kitchen": "room", "yard": "yard", "school": "school", "gma_window": "evening",
            "highsky": "wind"}
AMB_KIND.update(getattr(EP, "AMB_KIND", {}))       # set_name -> ambience kind (room, street, rain, yard, evening, school, wind)


def ambience(kind, dur, seed=0):
    r = np.random.default_rng(seed)
    n = secs(dur)
    out = np.zeros((n, 2))
    if kind in ("yard", "evening"):
        b = breeze(dur, seed)
        out += np.stack([b, np.roll(b, 900)], 1) * (0.05 if kind == "yard" else 0.035)
        tb = r.uniform(0.1, 0.5)
        k = 0
        while tb < dur - 0.3:
            s = reverb(bird_chirp(seed * 100 + k), 0.7, 0.25, seed=k)
            i0 = secs(tb)
            pan = r.uniform(-0.8, 0.8)
            seg = s[:n - i0] * (0.05 if kind == "yard" else 0.025) * r.uniform(0.6, 1.0)
            out[i0:i0 + len(seg), 0] += seg * math.sqrt(0.5 * (1 - pan))
            out[i0:i0 + len(seg), 1] += seg * math.sqrt(0.5 * (1 + pan))
            tb += r.uniform(0.6, 1.4) * (1 if kind == "yard" else 2.2)
            k += 1
    elif kind == "room":
        hum = filt(r.standard_normal(n), lo=60, hi=260) * 0.6
        out += np.stack([hum, hum], 1) * 0.035
    elif kind == "street":
        tr = filt(r.standard_normal(n), lo=40, hi=420)
        out += np.stack([tr, np.roll(tr, 1500)], 1) * 0.055
    elif kind == "rain":
        a, b = rain_amb(dur, seed), rain_amb(dur, seed + 1)
        out += np.stack([a, b], 1) * 0.16
    elif kind == "school":
        bab = filt(r.standard_normal(n), lo=300, hi=2500)
        env = filt(np.abs(r.standard_normal(n)), hi=6) * 3.0
        out += np.stack([bab * env, np.roll(bab * env, 2000)], 1) * 0.02
    elif kind == "wind":
        w = filt(r.standard_normal(n), lo=150, hi=1500) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * np.arange(n) / SR))
        out += np.stack([w, np.roll(w, 700)], 1) * 0.07
    return out


def user_music_bed(path, n, rms_ref, xf=0.35, fade_in=0.4, fade_out=1.6):
    """The channel's own track, looped with equal-power crossfades under the whole episode."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    L, X = len(x), secs(xf)
    out = np.zeros((n, 2))
    w_in = np.sin(np.linspace(0, np.pi / 2, X))[:, None]
    w_out = np.cos(np.linspace(0, np.pi / 2, X))[:, None]
    pos = 0
    while pos < n:
        seg = x.copy()
        if pos > 0:
            seg[:X] *= w_in
        seg[-X:] *= w_out
        m = min(L, n - pos)
        out[pos:pos + m] += seg[:m]
        pos += L - X
    rms = float(np.sqrt(np.mean(out ** 2)))
    out *= rms_ref / max(rms, 1e-9)
    t = np.arange(n) / SR
    out *= np.clip(t / fade_in, 0, 1)[:, None] * np.clip((n / SR - t) / fade_out, 0, 1)[:, None]
    return out


def music_bed(total):
    """Light floating theme (F major, 104 bpm, marimba + pizzicato + shaker) - own composition."""
    bus = Bus(total)
    E = 60 / 104 / 2
    prog = [(41, (57, 60, 65)), (48, (60, 64, 67)), (50, (57, 62, 65)), (46, (58, 62, 65))]
    mel = [77, None, 81, 84, 82, 81, 79, None, 77, None, 76, 79, 77, None, 72, None,
           74, None, 77, 81, 79, 77, 74, None, 70, None, 74, 77, 76, 74, 72, None]
    i, t = 0, 0.0
    while t < total:
        root, chord = prog[(i // 8) % 4]
        if i % 2 == 0:
            bus.add(pizz(midi(root if i % 4 == 0 else root + 7), 0.45), t, 0.4, -0.1)
        m = mel[i % len(mel)]
        if m is not None:
            bus.add(marimba(midi(m), 0.6, 0.8 if i % 2 == 0 else 0.6), t, 0.22, 0.15)
        if i % 4 in (1, 3):
            for c in chord:
                bus.add(marimba(midi(c), 0.35, 0.4), t, 0.06, -0.25)
        bus.add(shaker(0.7 if i % 2 else 0.4, seed=i), t, 0.04, 0.3)
        t += E
        i += 1
    return bus.x


def soft_bed(total):
    """Warm sustained pad for Grandma's moments (slow, soft sines)."""
    bus = Bus(total)
    chords = [(53, 57, 60, 64), (50, 53, 57, 60), (46, 50, 53, 57), (48, 52, 55, 60)]
    t, i = 0.0, 0
    while t < total:
        for m in chords[i % 4]:
            d = 2.4
            tt = tvec(d + 0.6)
            s = np.sin(2 * np.pi * midi(m) * tt) * np.minimum(1, tt / 0.6) * np.exp(-np.maximum(0, tt - d) / 0.3)
            bus.add(s * 0.5, t, 0.09, (m % 5) / 5 - 0.4)
        t += 2.4
        i += 1
    return bus.x


SFX = list(EP.SFX)          # (shot, local t, kind) - kinds are the branches of build_audio below


def build_audio(vo):
    tot = TOTAL + 0.5
    amb, mus, sfx = Bus(tot), Bus(tot), Bus(tot)
    amb.x[:] += A2.ambience_track(TL, ORDER, AMB_KIND, tot)[:len(amb.x)]
    for k, (sid, lt, kind) in enumerate(SFX):
        T = at(sid, lt)
        s = k + 1
        if kind == "boing":
            sfx.add(slide_up(0.3), T, 0.25)
        elif kind == "whoosh_up":
            sfx.add(whoosh(0.9, 300, 3000, seed=s, peak=0.7), T, 0.25)
        elif kind == "whoosh_fast":
            sfx.add(whoosh(0.5, 400, 5000, seed=s, peak=0.6), T, 0.32)
        elif kind == "sparkle":
            sfx.add(sparkle(), T, 0.2)
        elif kind == "pour":
            r = np.random.default_rng(s)
            n = secs(1.8)
            sfx.add(filt(r.standard_normal(n), lo=2500, hi=9000) * np.interp(np.arange(n), [0, n * 0.1, n * 0.8, n], [0, 1, 1, 0]), T, 0.06)
        elif kind == "splat":
            sfx.add(splat(s), T, 0.45)
        elif kind == "hop":
            sfx.add(whoosh(0.3, 500, 3500, seed=s, peak=0.5), T, 0.25)
        elif kind == "land":
            sfx.add(plastic_step(s, 1.6), T, 0.35)
        elif kind == "slide_up":
            sfx.add(slide_up(0.5), T, 0.22)
        elif kind == "steps":
            for j in range(8):
                sfx.add(plastic_step(s * 10 + j, 0.9), T + 0.2 + j * 0.37, 0.18)
        elif kind == "kid_steps":                                    # V3: three light steps before the trip
            for j in range(3):
                sfx.add(plastic_step(s * 10 + j, 0.5), T + j * 0.22, 0.12, -0.2 if j % 2 else 0.2)
        elif kind == "steps_small":
            for j in range(14):
                sfx.add(plastic_step(s * 10 + j, 0.4), T + j * 0.4, 0.1, -0.3 if j % 2 else 0.3)
        elif kind.startswith("ratchet"):
            d = {"ratchet1": 0.8, "ratchet3": 3.0, "ratchet_fast": 1.4}[kind]
            sfx.add(ratchet(d, 26 if kind == "ratchet_fast" else 14, s), T, 0.12)
        elif kind == "taunt":
            notes = [(67, 0.0), (64, 0.3), (69, 0.6), (67, 0.9)]
            for m, dt in notes:
                tt = tvec(0.28)
                sfx.add(np.sign(np.sin(2 * np.pi * midi(m) * tt)) * env_ad(len(tt), 0.01, 0.2) * 0.3, T + dt, 0.12)
        elif kind == "chime":                                       # EP004: system window - two rising glassy notes
            for m, dt in ((81, 0.0), (88, 0.09)):
                tt = tvec(0.9)
                x = (np.sin(2 * np.pi * midi(m) * tt) + 0.35 * np.sin(4 * np.pi * midi(m) * tt)) * env_ad(len(tt), 0.004, 0.8)
                sfx.add(x * 0.5, T + dt, 0.11)
        elif kind == "alarm":                                       # EP004: penalty - three two-tone square beeps
            for j in range(3):
                for m, dt in ((76, 0.0), (71, 0.16)):
                    tt = tvec(0.15)
                    sfx.add(np.sign(np.sin(2 * np.pi * midi(m) * tt)) * env_ad(len(tt), 0.005, 0.12) * 0.3, T + j * 0.38 + dt, 0.075)
        elif kind == "bass":                                        # EP004: low hit under a window slam
            tt = tvec(0.7)
            f = 70 * np.exp(-tt * 2.5) + 38
            sfx.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(tt), 0.005, 0.6), T, 0.3)
        elif kind == "ting":
            sfx.add(ting(), T, 0.2)
        elif kind in ("ting2", "ting3"):
            x = ting()
            f = 1.26 if kind == "ting2" else 1.5
            sfx.add(np.interp(np.arange(0, len(x), f), np.arange(len(x)), x), T, 0.2)
        elif kind == "rip":
            sfx.add(rip(s), T, 0.25)
        elif kind == "click":
            sfx.add(click(s), T, 0.3)
        elif kind == "pop":
            sfx.add(pop_big(s), T, 0.9)
        elif kind == "cast":
            sfx.add(whoosh(1.2, 600, 7000, seed=s, peak=0.25), T, 0.35)
        elif kind == "engine":
            d = TL["S20"][1].dur
            e = engine(d)
            env = np.interp(np.arange(len(e)), [0, secs(1.2), secs(d - 1.5), len(e)], [0.3, 1.0, 1.0, 0.4])
            sfx.add(e * env, T, 0.16)
        elif kind == "bloop":                                       # V2: rubbery balloon hop on the pavement
            tt = tvec(0.11)
            f = 260 * np.exp(-tt * 9)
            sfx.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(tt), 0.004, 0.08), T, 0.07)
        elif kind == "tear":                                        # V2: tiny glassy glint as the tear wells up
            sfx.add(ting(), T, 0.06)
        elif kind == "tear_up":
            x = ting()
            sfx.add(np.interp(np.arange(0, len(x), 1.5), np.arange(len(x)), x), T, 0.05)
        elif kind == "blow":
            r = np.random.default_rng(s)
            n = secs(0.6)
            sfx.add(filt(r.standard_normal(n), lo=300, hi=3000) * env_ad(n, 0.05, 0.35), T, 0.3)
        else:
            v2 = A2.sfx_v2(kind, s)
            if v2 is None:
                print(f"SFX: unknown kind '{kind}' at {sid} {lt}s - skipped")
            else:
                sfx.add(v2[0], T, v2[1], ((k * 37) % 7) / 7 - 0.43)
    # music (layer 2): own adaptive score by default; "none" leaves the layer empty; "user" loops assets/music
    mode = getattr(EP, "MUSIC", "score")
    gain = getattr(EP, "MUSIC_GAIN", 1.0)
    if mode == "user" and paths.music_file():
        mus.x += user_music_bed(paths.music_file(), len(mus.x), rms_ref=MUSIC_RMS * gain)
    elif mode == "score":
        m, _ = A2.score(TL, ORDER, at, tot, getattr(EP, "MUSIC_MOOD", {}), getattr(EP, "MUSIC_CUES", []))
        mus.x[:len(m)] += m * gain
    # sidechain: music ducks about 8 dB under the voice, ambience about 4 dB (fast attack, slow release, look-ahead)
    n = len(mus.x)
    mus.x *= A2.sidechain(vo, n, -8.0)[:, None]
    amb.x *= A2.sidechain(vo, n, -4.0)[:, None]
    vox = np.zeros((n, 2))
    vv = vo[:n] / max(1e-6, np.abs(vo).max()) * 0.8
    vox[:len(vv)] = np.stack([vv, vv], 1)
    return dict(music=mus.x * 0.34, ambience=amb.x * 3.0, sfx=sfx.x, vo=vox)


def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


# ================================================================ captions
def chunks(caps, max_words=4, max_gap=0.45):
    out, cur = [], []
    for w in caps:
        if cur and (len(cur) >= max_words or w[0] - cur[-1][1] > max_gap or cur[-1][2][-1] in ".?!,"):
            out.append(cur); cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    ev = []
    for i, c in enumerate(out):
        s, e = c[0][0], c[-1][1] + 0.15
        if i + 1 < len(out):
            e = min(e, out[i + 1][0][0])
        ev.append((s, e, " ".join(w[2] for w in c)))
    return ev


def ts_ass(t):
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def ts_srt(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_subs(ev, ass_path, srt_path):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display ExtraBold,100,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,8,4,2,110,150,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(ass_path, "w") as f:
        f.write(head)
        # CAPTION_LOW entries: (first shot, last shot) -> MarginV 300, or (first, last, margin_v) for a custom height
        lows = [(TL[c[0]][0], TL[c[1]][0] + TL[c[1]][1].dur, c[2] if len(c) > 2 else 300) for c in getattr(EP, "CAPTION_LOW", [])]
        for s, e, txt in ev:
            mv = next((m for l0, l1, m in lows if l0 - 0.05 <= s < l1), 0)
            fx = "" if getattr(EP, "CAPTION_MODE", "") == "words" else "{\\fad(40,40)}"
            f.write(f"Dialogue: 0,{ts_ass(s)},{ts_ass(e)},Cap,,0,0,{mv},,{fx}{txt}\n")
    with open(srt_path, "w") as f:
        for i, (s, e, txt) in enumerate(ev, 1):
            f.write(f"{i}\n{ts_srt(s)} --> {ts_srt(e)}\n{txt}\n\n")


# word-by-word captions (CAPTION_MODE = "words"): each word appears when it is spoken, the chunk's later words are reserved
# (invisible) so the line never jumps; CAPTION_HL colours key words (gold / red / blue / green), the newest word pops in.
HL_COL = {"gold": "&H0030D0FF&", "red": "&H004040FF&", "blue": "&H00FFB050&", "green": "&H0060E070&"}


def chunk_words(caps, max_words=3, max_gap=0.45):
    out, cur = [], []
    for w in caps:
        if cur and (len(cur) >= max_words or w[0] - cur[-1][1] > max_gap or cur[-1][2][-1] in ".?!,:"):
            out.append(cur); cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return out


def _hl(word):
    k = "".join(ch for ch in word.lower() if ch.isalnum() or ch in "'?:")
    hl = getattr(EP, "CAPTION_HL", {})
    return hl.get(k) or hl.get(k.strip("?:"))


def write_subs_words(caps, ass_path, srt_path):
    groups = chunk_words(caps, max_words=getattr(EP, "CAPTION_WORDS_MAX", 3))
    base = getattr(EP, "CAPTION_BASE", "&H00FFFFFF&")          # reference style: "&H0030E6FF&" = yellow, one word at a time
    big = getattr(EP, "CAPTION_BIG", 100)                        # key words (any CAPTION_HL word) drawn this % larger
    ev = []
    for gi, g in enumerate(groups):
        g_end = g[-1][1] + 0.25
        if gi + 1 < len(groups):
            g_end = min(g_end, groups[gi + 1][0][0])
        for k, w in enumerate(g):
            s = w[0]
            e = g[k + 1][0] if k + 1 < len(g) else g_end
            if e - s < 0.02:
                continue
            parts = []
            for j, x in enumerate(g):
                c = {**HL_COL, **getattr(EP, "CAPTION_HL_COLS", {})}.get(_hl(x[2]) or "", base)
                z = big if _hl(x[2]) else 100
                if j < k:
                    parts.append(f"{{\\alpha&H00&\\1c{c}\\fscx{z}\\fscy{z}}}{x[2]}")
                elif j == k:
                    parts.append(f"{{\\alpha&H00&\\1c{c}\\fscx{int(z * 1.18)}\\fscy{int(z * 1.18)}\\t(0,90,\\fscx{z}\\fscy{z})}}{x[2]}")
                else:
                    parts.append(f"{{\\alpha&HFF&\\fscx100\\fscy100}}{x[2]}")
            ev.append((s, e, " ".join(parts), " ".join(x[2] for x in g[:k + 1])))
    return ev


# ================================================================ assemble
def write_timings(path, caps):
    """One CSV for the edit: shot starts, every VO word and every SFX cue (seconds on the episode timeline)."""
    with open(path, "w") as f:
        f.write("track,start_s,end_s,item\n")
        for sid in ORDER:
            t0, sh = TL[sid]
            f.write(f"picture,{t0:.3f},{t0 + round(sh.dur * FPS) / FPS:.3f},{sid}\n")
        for vid, pieces in VO_PLAN:
            for first, anchor in pieces:
                if anchor is not None:
                    f.write(f"vo_piece,{anchor:.3f},,{vid}:{first}\n")
        for s, e, w in caps:
            f.write(f"vo_word,{s:.3f},{e:.3f},\"{w.replace(chr(34), chr(39))}\"\n")
        for sid, lt, kind in SFX:
            f.write(f"sfx,{at(sid, lt):.3f},,{kind}\n")


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    vo, caps = place_vo()
    stems = build_audio(vo)
    target = getattr(EP, "LOUDNESS", A2.TARGET_LUFS)
    mix = sum(stems.values())
    nomusic = mix - stems["music"]
    g = A2.loudness_gain(mix, target) * 10 ** (getattr(EP, "MASTER_GAIN_DB", 0.0) / 20)
    g_nm = A2.loudness_gain(nomusic, target) * 10 ** (getattr(EP, "MASTER_GAIN_DB", 0.0) / 20)
    for k, v in stems.items():                    # stems at the mix gain, so they sum back to the mix (remix without re-render)
        write_wav(os.path.join(out_dir, f"{k}.wav"), A2.soft_limit(v * g))
    write_wav(os.path.join(out_dir, "mix.wav"), A2.soft_limit(mix * g))
    write_wav(os.path.join(out_dir, "mix_nomusic.wav"), A2.soft_limit(nomusic * g_nm))
    holes = A2.dead_air(nomusic * g_nm, TOTAL)
    with open(os.path.join(out_dir, "audio_qc.txt"), "w") as f:
        f.write(f"music mode: {getattr(EP, 'MUSIC', 'score')}\n")
        f.write("dead air (no voice, ambience or SFX audible, >= 0.5 s): " + (", ".join(f"{a:.2f}-{b:.2f}s" for a, b in holes) or "none") + "\n")
    print("dead air:", ", ".join(f"{a:.2f}-{b:.2f}s" for a, b in holes) or "none")
    write_timings(os.path.join(out_dir, "timings.csv"), caps)
    ass, srt = os.path.join(out_dir, "captions.ass"), os.path.join(out_dir, "captions.srt")
    sig = getattr(EP, "SIGNATURE", None)              # REGELN S2: the BIZARRE lettering replaces the burned caption of that word
    burn = [c for c in caps if not (sig and "bizarre" in c[2].lower() and c[0] < 4.0)] if sig else caps
    if getattr(EP, "CAPTION_MODE", "") == "words":
        wev = write_subs_words(burn, ass, srt)
        write_subs([(a, b, t) for a, b, t, _ in wev], ass, srt)
        with open(srt, "w") as f:                     # plain SRT: one cue per chunk (platform captions), not per word
            for i, (a, b, t) in enumerate(chunks(caps), 1):
                f.write(f"{i}\n{ts_srt(a)} --> {ts_srt(b)}\n{t}\n\n")
        ev = wev
    else:
        ev = chunks(burn)
        write_subs(ev, ass, srt)
    lst = os.path.join(out_dir, "concat.txt")
    with open(lst, "w") as f:
        for sid in ORDER:
            f.write(f"file '{os.path.join(SHOT_DIR, sid + '.mp4')}'\n")
    pic = os.path.join(out_dir, "picture.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", pic], check=True)
    clean = os.path.join(out_dir, f"{EP.NAME}_clean.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pic, "-i", os.path.join(out_dir, "mix.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", clean], check=True)
    capd = os.path.join(out_dir, f"{EP.NAME}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", clean, "-vf", f"ass={ass}:fontsdir={FONT_DIR}", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy", capd], check=True)
    # versions without background music (the producer adds a sound on TikTok / Shorts): same picture, other audio
    nm = os.path.join(out_dir, "mix_nomusic.wav")
    for src, dst in ((capd, f"{EP.NAME}_nomusic.mp4"), (clean, f"{EP.NAME}_nomusic_clean.mp4")):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", nm, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", "-shortest", os.path.join(out_dir, dst)], check=True)
    print(f"total {TOTAL:.2f}s, {len(ev)} caption events -> {capd}")



