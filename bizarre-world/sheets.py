"""Render the approval sheets for the new LM-style cast.

    python3 sheets.py <path-to-EP001_V5_2_code> cast        -> out/cast_lineup.png
    python3 sheets.py <path-to-EP001_V5_2_code> faces [who] -> out/faces_<who>.png
"""
import os
import sys
import multiprocessing as mp
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(sys.argv[1])
sys.path.insert(0, SRC)
sys.path.insert(0, HERE)

import mfig                                    # noqa: E402
import lm_style                                # noqa: E402,F401  (patches the rig)
from lm_style import CAST, LM_FACE              # noqa: E402
from r3d2 import Scene, Cam, Light, render, Mt  # noqa: E402

OUT = os.path.join(HERE, "out")
BG = (236, 226, 204)
HEAD_Y = mfig.HIP_TOP + 1.6 + mfig.NECK_H + 1.07


def _stage(sc):
    sc.add("box", (400, 1.0, 400, 0.1), Mt(0, -0.5, 0), (214, 200, 172), 0.3, layer=0)
    sc.add("box", (400, 200, 1.0, 0.1), Mt(0, 100, -30), BG, 0.2, layer=0)


def _light():
    return Light(key=(-0.5, 0.75, 0.6), key_i=2.6, fill_i=0.45, rim_i=1.2, exposure=0.78)


def head_shot(args):
    who, expr = args
    sc = Scene()
    _stage(sc)
    fig = CAST[who]
    hy = mfig.SHORT_TOP + 1.6 + mfig.NECK_H + 1.07 if fig.short else HEAD_Y
    p = mfig.pose(face=expr, t=0.9, look=(0.0, 0.0), hy=-8)
    mfig.build(sc, fig, p)
    cam = Cam((2.0, hy + 0.3, 11.0), (0, hy - 0.1, 0), fov=24, ap=0.25)
    img = render(sc, cam, _light())
    h, w = img.shape[:2]
    img = img[(h - w) // 2:(h + w) // 2]
    img = cv2.resize(img, (300, 300), interpolation=cv2.INTER_AREA)
    cv2.rectangle(img, (0, 270), (300, 300), (30, 30, 34), -1)
    cv2.putText(img, expr, (8, 291), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
    return img


def cast_shot(args):
    who, yaw = args
    sc = Scene()
    _stage(sc)
    fig = CAST[who]
    face = {"tiko": "yay_lines", "grandma": "smirk_teeth", "dad": "unimpressed", "sister": "braces_grin", "bully": "tongue_smirk"}[who]
    p = mfig.pose(face=face, t=0.9, yaw=yaw, ra=18 if who != "grandma" else 0, la=-8, hy=-yaw * 0.4)
    mfig.build(sc, fig, p)
    cy = 4.0 if fig.short else 5.0
    cam = Cam((0, cy + 1.5, 26.0), (0, cy, 0), fov=26, ap=0.15)
    img = render(sc, cam, _light())
    h, w = img.shape[:2]
    img = img[int(h * 0.05):int(h * 0.88)]
    img = cv2.resize(img, (360, int(360 * img.shape[0] / w)), interpolation=cv2.INTER_AREA)
    cv2.putText(img, f"{who}  {yaw:+.0f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (30, 30, 34), 2, cv2.LINE_AA)
    return img


def grid(ims, cols):
    rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
    rows[-1] = rows[-1] + [np.full_like(ims[0], 255)] * (cols - len(rows[-1]))
    return np.vstack([np.hstack(r) for r in rows])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    mode = sys.argv[2]
    with mp.get_context("fork").Pool(4) as pool:
        if mode == "cast":
            jobs = [(w, y) for w in ("tiko", "grandma", "dad", "sister", "bully") for y in (0.0, 35.0)]
            ims = pool.map(cast_shot, jobs)
            out = os.path.join(OUT, "cast_lineup.png")
            cv2.imwrite(out, grid(ims, 5) if False else np.hstack([np.vstack(ims[i:i + 2]) for i in range(0, len(ims), 2)]))
        else:
            who = sys.argv[3] if len(sys.argv) > 3 else "tiko"
            names = list(LM_FACE)
            ims = pool.map(head_shot, [(who, n) for n in names])
            out = os.path.join(OUT, f"faces_{who}.png")
            cv2.imwrite(out, grid(ims, 6))
    print(out)
