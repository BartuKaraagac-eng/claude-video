"""VO QC (audio v2): checks every voice-over line before the final export.   python3 bw.py <ep> vo-qc

Per line (from the mp3 + the word timings in vo/words.json):
  whisper   share of voiced frames among the spoken frames (pitch detector). Whispered speech has almost no pitch.
  pitch     spread of the voice melody in semitones. A small spread = monotone delivery.
  pauses    gaps between words. Long gaps inside a sentence = artificial pauses.
  rate      words per second over the spoken span (too slow drags, too fast mumbles).
  level     loudness of the spoken part against the episode median (a dropped-off line sounds tired).
  tags      delivery tags in the prompt ([whispers], [quietly] ...).

A flag is not automatically an error: dramaturgically intended deliveries are declared in episode.py
    VO_INTENT = {"V06": "whisper: sneaking past the dreamer"}
and are then listed as intended instead of failing the check. Pronunciation needs a transcript (see SKILL.md).
"""
import json
import os
import re
import subprocess

import numpy as np

import paths
import episode as EP

SR = 16000
HOP, WIN = 160, 640                      # 10 ms hop, 40 ms window
WHISPER_TAGS = ("whisper", "quietly", "softly", "hushed", "murmur")

# thresholds (tuned on EP002-EP004 Liam lines: normal speech voiced 0.55-0.8, whispered lines below 0.3)
VOICED_MIN = 0.35
PITCH_ST_MIN = 1.6
PAUSE_IN_SENTENCE = 0.45
PAUSE_ANY = 0.75
RATE_MIN, RATE_MAX = 1.7, 4.2
LEVEL_DROP_DB = 5.0


def decode(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def frames(x):
    n = 1 + max(0, (len(x) - WIN) // HOP)
    idx = np.arange(WIN)[None, :] + HOP * np.arange(n)[:, None]
    return x[idx] * np.hanning(WIN)[None, :]


def analyse(x):
    F = frames(x)
    rms = np.sqrt((F ** 2).mean(1)) + 1e-9
    db = 20 * np.log10(rms)
    active = db > max(-48.0, db.max() - 32.0)
    # normalised autocorrelation pitch detector, 70-450 Hz
    lo, hi = SR // 450, SR // 70
    spec = np.fft.rfft(F, 2 * WIN)
    ac = np.fft.irfft(np.abs(spec) ** 2)[:, :WIN]
    ac /= ac[:, :1] + 1e-12
    seg = ac[:, lo:hi]
    k = seg.argmax(1)
    peak = seg.max(1)
    voiced = active & (peak > 0.45)
    f0 = SR / (k + lo)
    st = 12 * np.log2(f0[voiced] / 100.0) if voiced.any() else np.array([0.0])
    if len(st) > 4:                                   # robust spread: drop octave errors
        q1, q9 = np.percentile(st, [10, 90])
        spread = float(np.std(st[(st >= q1) & (st <= q9)]))
    else:
        spread = 0.0
    return dict(voiced=float(voiced.sum() / max(1, active.sum())), pitch_st=spread,
                level=float(20 * np.log10(np.sqrt(np.mean((F[active] ** 2))) + 1e-9)) if active.any() else -99.0)


def main(argv=()):
    W = json.load(open(os.path.join(paths.vo_dir(), "words.json")))
    intent = getattr(EP, "VO_INTENT", {})
    rows = []
    for vid, d in W.items():
        p = os.path.join(paths.vo_dir(), vid + ".mp3")
        if not os.path.exists(p):
            continue
        a = analyse(decode(p))
        words = [w for w in d["words"] if w.get("type", "word") == "word" and not re.fullmatch(r"\[.*\]", w["text"])]
        gaps = []
        for w0, w1 in zip(words, words[1:]):
            g = w1["start"] - w0["end"]
            sentence_end = w0["text"].rstrip("\"'”)").endswith((".", "?", "!", ":"))
            ellipsis = w0["text"].endswith("...") or w1["text"].startswith("...")
            if g > PAUSE_ANY or (g > PAUSE_IN_SENTENCE and not sentence_end and not ellipsis):
                gaps.append(f"{g:.2f}s after '{w0['text']}'")
        span = (words[-1]["end"] - words[0]["start"]) if words else 1.0
        rate = len(words) / max(0.3, span)
        tags = re.findall(r"\[([^\]]+)\]", d["prompt"])
        rows.append(dict(id=vid, text=d["prompt"], gaps=gaps, rate=rate, tags=tags, **a))
    med = float(np.median([r["level"] for r in rows])) if rows else 0.0
    fails = 0
    out = [f"VO-QC {EP.NAME}: {len(rows)} lines, median level {med:.1f} dBFS",
           "id    voiced  pitch(st)  rate(w/s)  level   verdict"]
    for r in rows:
        flags = []
        if r["voiced"] < VOICED_MIN or any(t.lower().startswith(WHISPER_TAGS) for t in r["tags"]):
            flags.append(f"whisper/quiet (voiced {r['voiced']:.2f}, tags {r['tags']})")
        if r["pitch_st"] < PITCH_ST_MIN and len(r["text"].split()) > 3:
            flags.append(f"monotone ({r['pitch_st']:.1f} st)")
        if r["gaps"]:
            flags.append("long pauses: " + ", ".join(r["gaps"]))
        if len(r["text"].split()) > 3 and not RATE_MIN <= r["rate"] <= RATE_MAX:
            flags.append(f"rate {r['rate']:.1f} w/s")
        if r["level"] < med - LEVEL_DROP_DB:
            flags.append(f"level {r['level'] - med:+.1f} dB vs median")
        if flags and r["id"] in intent:
            verdict = "INTENDED (" + intent[r["id"]] + "): " + "; ".join(flags)
        elif flags:
            verdict = "FIX: " + "; ".join(flags)
            fails += 1
        else:
            verdict = "ok"
        out.append(f"{r['id']:5s} {r['voiced']:6.2f}  {r['pitch_st']:8.1f}  {r['rate']:9.1f}  {r['level']:6.1f}  {verdict}")
        out.append(f"      \"{r['text']}\"")
    out.append(f"vo-qc: {fails} line(s) to fix")
    txt = "\n".join(out)
    print(txt)
    os.makedirs(paths.out_dir("final"), exist_ok=True)
    open(paths.out_dir("final", "vo_qc.txt"), "w").write(txt + "\n")
    return fails == 0
