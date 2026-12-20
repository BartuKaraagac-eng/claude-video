"""EP008 delivery extras (after `bw.py ep008 deliver <dst>`):
- EP008_ohne_Platzhalterstimme.mp4 / _musik.mp4: picture without captions + sound without the placeholder voice
  (ambience + SFX, with and without the score) - the producer lays Adam's take x1.20 over it
- EP008_vo_timing.json: every VO piece with start, end, the words with their times, the shot it starts in and the
  direction tags - the structure the real take has to fit (or to be retimed from: t8.py)
- EP008_skript.txt: the script as recorded (tags + text)
Call:  cd bizarre-world && python3 episodes/ep008/extras7.py episodes/ep008/out/delivery"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t8  # noqa: E402


def tags():
    out, cur = {}, None
    for line in open(os.path.join(HERE, "writers", "4_skript.txt")):
        m = re.match(r"# (V\d\d) (\[.*\])", line.strip())
        if m:
            cur = m.group(1)
            out[cur] = {"tags": m.group(2)}
        elif line.startswith("#"):
            cur = None
        elif cur and line.strip():
            out[cur]["text"] = (out[cur].get("text", "") + " " + line.strip()).strip()
    return out


def shot_of(t_abs):
    cur = t8.ORDER[0]
    for n in t8.ORDER:
        if t8.START[n] <= t_abs + 1e-6:
            cur = n
    return cur


def main(dst):
    fin = os.path.join(HERE, "out", "final")
    os.makedirs(dst, exist_ok=True)
    tg = tags()
    pieces = []
    for v in sorted(t8.VO_T):
        ws = [{"word": w["text"], "start": round(t8.wt(v, i), 3), "end": round(t8.wt(v, i, True), 3)}
              for i, w in enumerate(t8.W[v]["words"])]
        pieces.append({"id": v, "text": tg.get(v, {}).get("text", ""), "direction": tg.get(v, {}).get("tags", ""),
                       "start": round(t8.VO_T[v], 3), "end": round(t8.vend(v), 3), "shot": shot_of(t8.VO_T[v]), "words": ws})
    doc = {"episode": "EP008", "title": "The Tree That Talks Too Much", "runtime_s": round(t8.END, 3),
           "voice_note": ("Placeholder voice (Kokoro am_fenrir, tempo 1.134) paced like the producer's Adam take at x1.20. "
                          "The real take: Adam at x1.20, pitch unchanged - apply x1.20 once, never twice. Cut it into V01-V37, "
                          "install as vo/V*.mp3 + vo/words.json and run t8.py: every shot retimes to the new voice."),
           "shots": [{"id": n, "start": t8.START[n], "dur": t8.DUR[n]} for n in t8.ORDER], "vo": pieces}
    with open(os.path.join(dst, "EP008_vo_timing.json"), "w") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
    with open(os.path.join(dst, "EP008_skript.txt"), "w") as f:
        for p in pieces:
            f.write(f"{p['id']}  {p['start']:6.2f}-{p['end']:6.2f}  {p['direction']}\n    {p['text']}\n")
    video = os.path.join(fin, "EP008_clean.mp4")
    amb, sfx, mus = (os.path.join(fin, k + ".wav") for k in ("ambience", "sfx", "music"))
    for name, ins in (("EP008_ohne_Platzhalterstimme.mp4", [amb, sfx]), ("EP008_ohne_Platzhalterstimme_musik.mp4", [amb, sfx, mus])):
        ins = [p for p in ins if os.path.exists(p)]
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", video]
        for p in ins:
            cmd += ["-i", p]
        mix = "".join(f"[{i + 1}:a]" for i in range(len(ins))) + f"amix=inputs={len(ins)}:normalize=0,alimiter=limit=0.89[a]"
        cmd += ["-filter_complex", mix, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
                os.path.join(dst, name)]
        subprocess.run(cmd, check=True)
    print("extras ->", dst)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "delivery"))
