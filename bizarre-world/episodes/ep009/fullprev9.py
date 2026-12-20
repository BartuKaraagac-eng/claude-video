"""EP009 full-episode LQ preview (19.12.2026): H3R hook (its own finished preview, sound included) + all episode shots in
shotplan order (writers/7_shotplan.md), placeholder VO (Kokoro, Adam x1.20 rate, vo/fullvo.py) laid at the start of the
shot that carries each line, own score (audio2.score, moods per section), ambience, word captions as in the hook previews.
Provisional: SFX only in the hook; timing follows the placeholder voice and is re-cut after the real Adam recording."""
import os, re, sys, json, subprocess
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "engine"), HERE]
os.environ.setdefault("EP9_SHOTS", os.path.join(HERE, "out", "shots_draft"))
import paths; paths.setup(HERE)
import preview9 as P
import audio2 as A
FPS, W, H, SR = P.FPS, P.W, P.H, A.SR
VO = os.environ.get("EP9_FULLVO", "/tmp/claude-0/s/441296776654/scratchpad/ep9full")
HOOK = os.path.join(HERE, "out", "preview", "EP009_hook_H3R_LQ.mp4")
OUT = os.path.join(HERE, "out", "preview", "EP009_full_LQ.mp4")
# shot order + which VO line starts in which shot, from the shotplan timeline table
ORDER, LINE_AT = [], {}
for l in open(os.path.join(HERE, "writers", "7_shotplan.md")):
    m = re.match(r"\| ([A-Z][0-9]{1,2}[a-c]?|M[1-3]) \| [0-9,]+-[0-9,]+ \| (V\d\d)?", l)
    if m and m.group(1) not in ORDER:
        ORDER.append(m.group(1))
        if m.group(2):
            LINE_AT[m.group(2)] = m.group(1)
MOOD = {"Z0": "rest", "R01a": "light", "G01": "warm", "B01": "tense", "P03": "tense", "P04a": "rest", "P04b": "mystic",
        "P06": "epic", "P08a": "warm", "E01a": "light"}
CAP_Y = 1330


def nframes(p):
    c = cv2.VideoCapture(p); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); c.release(); return n


def main():
    missing = [s for s in ORDER if not os.path.exists(os.path.join(P.SHOTS, s + ".mp4"))]
    if missing:
        print("missing shots:", missing); sys.exit(1)
    t0h = nframes(HOOK) / FPS
    TL, t = {}, t0h
    for s in ORDER:
        d = nframes(os.path.join(P.SHOTS, s + ".mp4")) / FPS
        TL[s] = (t, type("S", (), {"dur": d, "set_name": s})()); t += d
    total = t
    n = int(round(total * SR))
    # hook audio as finished (VO + sting + SFX + ambience)
    wav = "/tmp/claude-0/s/441296776654/scratchpad/_hook9.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", HOOK, "-vn", "-ac", "2", "-ar", str(SR), wav], check=True)
    hk = A.read_wav(wav) if hasattr(A, "read_wav") else None
    if hk is None:
        import wave
        w = wave.open(wav); hk = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32768
    vo = np.zeros((n, 2)); words = []
    meta = {m["id"]: m for m in json.load(open(os.path.join(VO, "lines.json")))}
    for vid, sid in sorted(LINE_AT.items()):
        st = TL[sid][0] + 0.06
        x = P.mono_wav(os.path.join(VO, vid + ".wav"))
        P.put(vo, st, x, 1.0)
        words += [(st + w["start"], st + w["end"], w["text"]) for w in meta[vid]["words"]]
    at = lambda sid, dt=0.0: TL[sid][0] + dt
    mus = A.score(TL, ORDER, at, total, MOOD, [])[0][:n]
    amb = A.ambience("city", total, seed=19)[:n]
    duck = A.sidechain(vo.mean(1), n)
    m_ = min(len(mus), len(amb), n); body = vo.copy(); body[:m_] += (mus[:m_] * 0.55 + amb[:m_] * 0.8) * duck[:m_, None]
    g = A.loudness_gain(body)
    body = A.soft_limit(body * g)
    k = len(hk)
    fade = np.linspace(0, 1, int(0.15 * SR))
    body[k:k + len(fade)] *= fade[:, None]
    body[:k] = hk[:k]
    A.write_wav("/tmp/claude-0/s/441296776654/scratchpad/_full9.wav", body)
    gs = []
    for g in P.groups(words):                     # no caption line wider than the frame: split long groups
        cur = []
        for w in g:
            if cur and sum(len(x[2]) + 1 for x in cur) + len(w[2]) > 15:
                gs.append(cur); cur = []
            cur.append(w)
        gs.append(cur)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r",
                          str(FPS), "-i", "-", "-i", "/tmp/claude-0/s/441296776654/scratchpad/_full9.wav", "-c:v", "libx264",
                          "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    c = cv2.VideoCapture(HOOK)
    while True:
        ok, f = c.read()
        if not ok:
            break
        p.stdin.write(cv2.resize(f, (W, H)).tobytes())
    c.release()
    for k2, f in enumerate(P.frames(ORDER)):
        if f.shape[:2] != (H, W):
            f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
        p.stdin.write(P.caption(f, t0h + k2 / FPS, gs, CAP_Y).tobytes())
    p.stdin.close(); rc = p.wait()
    print(f"{OUT}: {total:.1f} s, {len(ORDER)} shots, LUFS {A.lufs(body):.1f}, rc {rc}")
    json.dump({s: round(TL[s][0], 2) for s in ORDER}, open(OUT[:-4] + "_timeline.json", "w"), indent=0)


if __name__ == "__main__":
    main()
