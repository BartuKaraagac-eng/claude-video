"""EP009 V6 voice track (19.12.2026): the real recordings -> VO line files for engine/post.py + the master timeline.

Inputs (vo/eingang_19_12/, local only, voice samples are not committed):
  adam_erzaehler_roh_85s.mp3  narrator, Adam eleven_v4, RAW -> x1.20 tempo applied here exactly ONCE (atempo, pitch kept)
  fish_2_0s.wav               the user's own "BIZARRE" (replaces Adam's word, natural length, no tempo change)
  fish_6_8s.wav               Dad singing off-key (own voice); only the first "Happy birthday to you" (0-3.0 s) is used
  lines_adam_roh_wortzeiten.json  word times of the raw Adam file (local ASR + script alignment, vo/)

Outputs: vo/V01.mp3 ... (one file per sentence), vo/words.json (line-local word times), vo/master.json (absolute timeline:
lines with start/end/words, the BIZARRE and singing windows) and a scratch master wav for previews.
Run: python3 vo9.py"""
import json
import os
import re
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VO = os.path.join(HERE, "vo")
IN = os.path.join(VO, "eingang_19_12")
SR = 48000
TEMPO = 1.20                       # once, on the raw Adam file only
LEAD = 0.10                        # first word starts at 0.10 s of the episode
SING_GAP = (0.55, 0.45)            # air before / after Dad's singing
SING_USE = (0.0, 3.0)              # first phrase of the take


def dec(path, atempo=None):
    af = ["-af", f"atempo={atempo}"] if atempo else []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, *af, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def enc(x, path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "-", "-c:a", "libmp3lame",
                    "-b:a", "192k", path], input=x.astype(np.float32).tobytes(), check=True)


def voiced(x, thr=0.02):
    i = np.nonzero(np.abs(x) > thr)[0]
    return (i[0] / SR, i[-1] / SR) if len(i) else (0.0, len(x) / SR)


def main():
    adam = dec(os.path.join(IN, "adam_erzaehler_roh_85s.mp3"), TEMPO)
    W = json.load(open(os.path.join(VO, "lines_adam_roh_wortzeiten.json")))[0]["words"]
    W = [dict(w, start=w["start"] / TEMPO, end=w["end"] / TEMPO) for w in W]
    # sentences: split after . ! ? (also inside quotes), a quote closing a sentence stays with it
    sents, cur = [], []
    for w in W:
        cur.append(w)
        if re.search(r"[.!?][\"”]?$", w["text"]):
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)
    bz = np.asarray(dec(os.path.join(IN, "fish_2_0s.wav")))
    b0, b1 = voiced(bz, 0.03)
    bz = bz[int(max(0, b0 - 0.02) * SR):int((b1 + 0.08) * SR)]
    sing = dec(os.path.join(IN, "fish_6_8s.wav"))[int(SING_USE[0] * SR):int(SING_USE[1] * SR)]
    sing *= np.interp(np.arange(len(sing)), [0, len(sing) - int(0.12 * SR), len(sing)], [1, 1, 0])
    # master timeline
    master = np.zeros(int(100 * SR), np.float32)
    lines, shift, t_bz, t_sing = [], LEAD - W[0]["start"], None, None
    for i, s in enumerate(sents):
        txt = " ".join(w["text"] for w in s)
        if txt.startswith("Dad bought me too"):                 # Dad sings first (STORY.md: off-key callback)
            prev_end = lines[-1]["end"]
            t_sing = prev_end + SING_GAP[0]
            shift = t_sing + len(sing) / SR + SING_GAP[1] - s[0]["start"]
        a = s[0]["start"]
        nxt = sents[i + 1][0]["start"] if i + 1 < len(sents) else len(adam) / SR
        e = min(s[-1]["end"] + 0.12, (s[-1]["end"] + nxt) / 2)
        seg = adam[int(max(0, a - 0.05) * SR):int(e * SR)].copy()
        words = [dict(text=w["text"], start=round(w["start"] - a + 0.05, 3), end=round(w["end"] - a + 0.05, 3), type="word")
                 for w in s]
        if i == 0:                                              # "In this [BIZARRE] world, ..." - own BIZARRE spliced in
            k = next(j for j, w in enumerate(s) if w["text"] == "BIZARRE")
            cut0, cut1 = s[k]["start"] - a + 0.05, s[k + 1]["start"] - a + 0.05 - 0.03
            head, tail = seg[:int(cut0 * SR)], seg[int(cut1 * SR):]
            fl = int(0.01 * SR)
            head[-fl:] *= np.linspace(1, 0, fl)
            tail[:fl] *= np.linspace(0, 1, fl)
            gap = np.zeros(int(0.04 * SR), np.float32)
            seg = np.concatenate([head, gap, bz * 0.92, gap, tail])
            d = (len(seg) - len(head) - len(tail)) / SR - (cut1 - cut0)
            t_bz = (a - 0.05 + shift + cut0 + 0.04, a - 0.05 + shift + cut0 + 0.04 + len(bz) / SR)
            for j, w in enumerate(words):
                if j == k:
                    w.update(start=round(cut0 + 0.04, 3), end=round(cut0 + 0.04 + len(bz) / SR, 3))
                elif j > k:
                    w.update(start=round(w["start"] + d, 3), end=round(w["end"] + d, 3))
            shift += d
            st = a - 0.05 + shift - d
        else:
            st = a - 0.05 + shift
        vid = f"V{i + 1:02d}"
        enc(seg, os.path.join(VO, vid + ".mp3"))
        p = int(st * SR)
        master[p:p + len(seg)] += seg
        lines.append(dict(id=vid, text=txt, start=round(st, 3), end=round(st + len(seg) / SR, 3), dur=round(len(seg) / SR, 3),
                          words=[dict(w, start=round(st + w["start"], 3), end=round(st + w["end"], 3)) for w in words],
                          local=words))
    p = int(t_sing * SR)
    master[p:p + len(sing)] += sing * 0.95
    total = lines[-1]["end"] + 0.6
    master = master[:int(total * SR)]
    enc(sing, os.path.join(VO, "VSING.mp3"))
    W_ = {l["id"]: dict(prompt=l["text"], dur=l["dur"], words=l["local"]) for l in lines}
    W_["VSING"] = dict(prompt="Happy birthday to you", dur=round(len(sing) / SR, 3),
                       words=[dict(text=t, start=s, end=e, type="word") for t, s, e in
                              (("Happy", 0.05, 0.6), ("birthday", 0.6, 1.2), ("to", 1.2, 2.2), ("you!", 2.2, 2.95))])
    json.dump(W_, open(os.path.join(VO, "words.json"), "w"), indent=1)
    for l in lines:
        l.pop("local")
    json.dump(dict(total=round(total, 3), bizarre=[round(v, 3) for v in t_bz], sing=[round(t_sing, 3), round(t_sing + len(sing) / SR, 3)],
                   lines=lines), open(os.path.join(VO, "master.json"), "w"), indent=1)
    enc(master, os.path.join(VO, "master_preview.mp3"))
    print(f"{len(lines)} lines, total {total:.2f} s, BIZARRE {t_bz[0]:.2f}-{t_bz[1]:.2f}, singing {t_sing:.2f}-{t_sing + len(sing) / SR:.2f}")
    for l in lines:
        print(f"{l['id']} {l['start']:6.2f}-{l['end']:6.2f}  {l['text']}")


if __name__ == "__main__":
    main()
