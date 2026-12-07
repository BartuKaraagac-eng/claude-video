"""Contact sheet of single frames:  python3 bw.py <ep> sheet out.jpg S01:0.5 S01:2.5 S03:1 ...  (shot:local seconds).
Each cell 360x640, six per row. This is the preview the producer approves before the full render."""
import cv2
import numpy as np


def main(argv):
    import shots
    out, specs = argv[0], argv[1:]
    if specs in (["all"], []):                         # default: start, middle and end of every shot
        specs = [f"{sid}:{t:.2f}" for sid in shots.ORDER for t in (0.15, shots.SHOTS[sid].dur / 2, shots.SHOTS[sid].dur - 0.15)]
    ims = []
    for a in specs:
        sid, t = a.split(":")
        sh = shots.SHOTS[sid]
        img = sh.frame(min(float(t), sh.dur - 1e-3))
        img = cv2.resize(img, (360, 640), interpolation=cv2.INTER_AREA)
        cv2.putText(img, a, (8, 630), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        ims.append(img)
    rows = [np.hstack(ims[i:i + 6] + [np.zeros_like(ims[0])] * (6 - len(ims[i:i + 6]))) for i in range(0, len(ims), 6)]
    cv2.imwrite(out, np.vstack(rows))
    print(f"{len(ims)} frames -> {out}")
