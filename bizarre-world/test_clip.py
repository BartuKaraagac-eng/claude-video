"""Motion test with the new cast: smooth (on ones), weighted, expressive - not stiff.

    python3 test_clip.py <EP001_V5_2_code> [preview|render] [--scale 0.5]

preview -> out/test_preview.png (contact sheet), render -> out/test_clip.mp4

Beats (one scene clock T, shots cut on it so motion stays continuous across cuts):
  A  0.0-2.0  low hero shot, Grandma struts toward the lens (bouncy weight, swinging arms, head bob)
  B  2.0-3.6  medium close: she settles with an overshoot, smirks at camera, big wind-up, CLAP -> time stops
  C  3.6-5.6  frozen world: camera arcs around Tiko, frozen at the top of his jump (gasp)
  D  5.6-7.0  macro on Grandma: mischievous look over to him, then a wink-laugh to camera
"""
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(sys.argv[1])
sys.path[:0] = [os.path.join(SRC, "ep001"), SRC, HERE]

import core                                    # noqa: E402
import mfig                                    # noqa: E402
import lm_style                                # noqa: E402  (faces, prints, moulded hair)
from lm_style import CAST                      # noqa: E402
from core import (Shot, Walker, Cam, key, spring, clamp01, ease, FWD, idle, hip_bend, glasses_point,  # noqa: E402
                  glint_overlay, W, H, FPS)
import sets3                                   # noqa: E402
import sets_ep as SE                           # noqa: E402

TIKO, GMA = CAST["tiko"], CAST["grandma"]
PATH_Y, LAWN_Y = SE.YARD_FLOOR["path"], SE.YARD_FLOOR["lawn"]
T_CLAP = 3.2
HEAD = mfig.HIP_TOP + 1.6 + mfig.NECK_H + 1.07     # head centre above the soles

# ------------------------------------------------------------------ Grandma
WALK = Walker([(1.6, 3.0), (1.0, 7.5), (0.2, 11.6)], t0=0.15, speed=5.2, y=PATH_Y)
GX, GZ, GYAW = WALK.at(WALK.D)
T_STOP = WALK.t1


def grandma(T):
    if T < T_STOP:
        p = WALK.pose(T, face="smirk_teeth")
        d = WALK.dist(T)
        ph = 2 * math.pi * d / WALK.S
        # strut: head bobs a beat behind the steps, shoulders swing wider, chin up
        p["hy"] += 4.0 * math.sin(ph / 2 - 0.9)
        p["lean"] += 1.2 * math.sin(ph - 0.6)
        p["ra"] *= 1.35
        p["la"] *= 1.35
    else:
        p = core.pose(x=GX, y=PATH_Y, z=GZ, yaw=GYAW, t=T, face="smirk_teeth")
        dt = T - T_STOP
        # arrival: the body keeps travelling, overshoots forward, springs back and settles
        p["lean"] += FWD(spring(dt, 5.0, f=1.6, z=4.0))
        p["ra"] = p["la"] = spring(dt, 14.0, f=1.8, z=4.5)
        idle(p, T, seed=2, amt=0.8)
        # look to camera with a little lead from the eyes and a delayed head turn
        p["hy"] = key(T, [(T_STOP, 0), (T_STOP + 0.25, 0), (T_STOP + 0.55, 14), (T_STOP + 0.7, 11)])
        p["look"] = (key(T, [(T_STOP + 0.1, 0), (T_STOP + 0.25, 1.4), (T_STOP + 0.7, 0.4)]), 0.0)
        p = core.clap(p, T, T_CLAP, wind=-38.0)           # bigger anticipation than V5
        # body sells the clap: crouch into the wind-up, pop up on contact
        p["lean"] += FWD(key(T, [(T_CLAP - 0.45, 0), (T_CLAP - 0.15, -4), (T_CLAP, 5), (T_CLAP + 0.25, -1), (T_CLAP + 0.6, 1.5)]))
        p["roll"] += key(T, [(T_CLAP - 0.45, 0), (T_CLAP - 0.15, 3), (T_CLAP + 0.1, -2), (T_CLAP + 0.5, 0)])
        # expressions: smug -> gleeful squint at the clap -> mischief looking at the boy -> wink-laugh to camera
        if T < T_CLAP - 0.15:
            p["face"] = "smirk_teeth"
        elif T < T_CLAP + 0.9:
            p["face"] = "grit_gleeful"
        elif T < 6.15:
            p["face"] = "mischief"
            p["hy"] = key(T, [(T_CLAP + 0.9, 11), (T_CLAP + 1.3, -38), (5.9, -36), (6.25, 8)])
            p["look"] = (key(T, [(T_CLAP + 0.85, 0), (T_CLAP + 1.05, -1.5), (6.0, -1.5), (6.15, 0)]), 0.0)
        else:
            p["face"] = "laugh_wink"
            p["hy"] = key(T, [(6.15, 8), (6.3, 12), (6.6, 6)])
            p["lean"] += FWD(-3.0 * math.sin(clamp01((T - 6.15) / 0.7) * math.pi) + spring(T - 6.15, 2.0, f=5.0, z=5.0))
    return p


# ------------------------------------------------------------------ Tiko: jumping, frozen at the apex
TX, TZ, TYAW = -6.6, 10.4, 35.0
JP = 0.95                                       # jump cycle
J0 = T_CLAP - 0.5 * JP - 3 * JP                 # the clap lands exactly on an apex


def tiko(T):
    Tf = min(T, T_CLAP)
    u = ((Tf - J0) % JP) / JP if Tf >= J0 else 0.0
    p = core.pose(x=TX, y=LAWN_Y, z=TZ, yaw=TYAW, t=Tf, face="yay_lines")
    if u < 0.22:                                # crouch / anticipation
        c = math.sin(u / 0.22 * math.pi * 0.5)
        hip_bend(p, 14 * c)
        p["ra"] = p["la"] = -30 * c
    elif u < 0.82:                              # airborne: ballistic arc, arms fling up, legs split
        a = (u - 0.22) / 0.6
        h = 4.0 * 3.2 * a * (1 - a)
        p["ground"] = False
        p["y"] = LAWN_Y + h + 0.02
        p["ra"] = key(a, [(0, -30), (0.25, 150), (0.5, 165), (1, 40)])
        p["la"] = key(a, [(0, -30), (0.3, 140), (0.5, 158), (1, 30)])
        p["rl"] = key(a, [(0, 0), (0.5, 28), (1, 4)])
        p["ll"] = key(a, [(0, 0), (0.5, -22), (1, -2)])
        p["lean"] = FWD(key(a, [(0, 4), (0.5, -6), (1, 3)]))
        p["face"] = "joy_lines" if a < 0.42 else "gasp"     # freezes on the gasp at the apex
    else:                                       # landing absorb
        c = math.sin((u - 0.82) / 0.18 * math.pi)
        hip_bend(p, 10 * c)
        p["ra"] = p["la"] = 30 * (1 - (u - 0.82) / 0.18)
    return p


# ------------------------------------------------------------------ shots
class Base(Shot):
    set_name = "yard"
    light = SE.L_OUT
    sky = staticmethod(sets3.sky_outdoor)
    colored = ("grandma",)
    shadow_center = (-2, 0, 10)
    T0 = 0.0

    def build_set(self, sc):
        SE.yard(sc)

    def actors(self, t):
        T = self.T0 + t
        return [(TIKO, tiko(T)), (GMA, grandma(T))]


def handheld(t, amp=0.05, seed=0):
    return np.array(lm_style.handheld(t, amp, seed))


class A(Base):
    name, dur, T0 = "A", 2.0, 0.0

    def camera(self, t):
        T = self.T0 + t
        x, z, _ = WALK.at(WALK.dist(T))
        tgt = np.array([x, PATH_Y + 5.0, z])
        pos = np.array([x + 3.0, PATH_Y + 1.6, z + 16.0 + 1.5 * ease(t / self.dur)]) + handheld(T, 0.05, 1)
        return Cam(tuple(pos), tuple(tgt), fov=36, ap=0.12)


class B(Base):
    name, dur, T0 = "B", 1.6, 2.0
    clap_t = T_CLAP - 2.0

    def camera(self, t):
        T = self.T0 + t
        u = ease(clamp01(t / self.dur))
        tgt = np.array([GX, PATH_Y + HEAD - 1.6, GZ])
        pos = tgt + np.array([2.0 - 0.5 * u, 0.8, 13.0 - 2.2 * u]) + handheld(T, 0.03, 2)
        return Cam(tuple(pos), tuple(tgt), fov=30, ap=0.2)


class C(Base):
    name, dur, T0 = "C", 2.0, 3.6
    frozen_from_start = True

    def camera(self, t):
        u = ease(clamp01(t / self.dur))
        tgt = np.array([TX, LAWN_Y + 7.6, TZ])
        a = math.radians(-8 + 26 * u)
        r = 23.0 - 3.5 * u
        pos = tgt + np.array([r * math.sin(a), -2.5 - 1.5 * u, r * math.cos(a)])
        return Cam(tuple(pos), tuple(tgt), fov=34, ap=0.2)


class D(Base):
    name, dur, T0 = "D", 1.4, 5.6
    frozen_from_start = True

    def camera(self, t):
        T = self.T0 + t
        head = np.array([GX, PATH_Y + HEAD, GZ])
        head = head + np.array([0.0, 0.4, 0.0])
        pos = head + np.array([1.5, 0.3, 13.5 - 0.9 * ease(t / self.dur)]) + handheld(T, 0.02, 3)
        return Cam(tuple(pos), tuple(head), fov=22, ap=0.35)

    def overlays(self, img, t, info):
        gp = glasses_point(info["info"], info["cam"])
        return glint_overlay(img, gp, self.T0 + t - 6.3)


SHOTS = [A(), B(), C(), D()]
OUT = os.path.join(HERE, "out")


def _frame(args):
    i, k, scale = args
    import cv2
    im = SHOTS[i].frame(k / FPS)
    if scale != 1.0:
        im = cv2.resize(im, (int(W * scale) // 2 * 2, int(H * scale) // 2 * 2), interpolation=cv2.INTER_AREA)
    return im


def main():
    import multiprocessing as mp
    import cv2
    mode = sys.argv[2] if len(sys.argv) > 2 else "preview"
    scale = float(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 1.0
    os.makedirs(OUT, exist_ok=True)
    with mp.get_context("fork").Pool(4) as pool:
        if mode == "preview":
            jobs = [(i, int(sh.dur * FPS * q), 0.25) for i, sh in enumerate(SHOTS) for q in (0.1, 0.4, 0.7, 0.95)]
            ims = pool.map(_frame, jobs)
            rows = [np.hstack(ims[r * 4:(r + 1) * 4]) for r in range(len(SHOTS))]
            out = os.path.join(OUT, "test_preview.png")
            cv2.imwrite(out, np.vstack(rows))
        else:
            jobs = [(i, k, scale) for i, sh in enumerate(SHOTS) for k in range(round(sh.dur * FPS))]
            w, h = int(W * scale) // 2 * 2, int(H * scale) // 2 * 2
            out = os.path.join(OUT, "test_clip.mp4")
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                                   "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
            for im in pool.imap(_frame, jobs, chunksize=2):
                ff.stdin.write(im.tobytes())
            ff.stdin.close()
            if ff.wait() != 0:
                raise RuntimeError("ffmpeg failed")
    print(out)


if __name__ == "__main__":
    main()
