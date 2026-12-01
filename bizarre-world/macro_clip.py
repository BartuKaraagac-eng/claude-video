"""Macro "real toy on a desk" look (refs: warm desk lamp, dark room, huge mug for scale, shallow focus).
    python3 macro_clip.py <EP001_V5_2_code>   -> out/macro_clip.mp4 (4 s)"""
import math, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(sys.argv[1])
sys.path[:0] = [os.path.join(SRC, "ep001"), SRC, HERE]
import mfig, lm_style                                     # noqa: E402
from core import key, spring, idle, clap, Walker, turn_in_place, FPS, W, H             # noqa: E402
from r3d2 import Scene, Cam, Light, render, Mt, MAT_MATTE  # noqa: E402

TIKO = lm_style.CAST["tiko"]
DUR = 7.0
WALK = Walker([(-9.0, -1.0), (-4.0, 1.5), (1.0, 3.0)], t0=0.2, speed=4.0)
T1 = WALK.t1
LIGHT = Light(key=(-0.45, 0.85, 0.25), key_col=(1.0, 0.72, 0.42), key_i=3.4, fill=(0.8, 0.2, -0.6), fill_col=(0.35, 0.5, 1.0), fill_i=0.25,
              rim=(0.6, 0.35, -0.75), rim_col=(0.45, 0.6, 1.0), rim_i=1.4, amb_i=0.18, sky=(0.1, 0.12, 0.2), ground=(0.2, 0.12, 0.06),
              env_top=(0.05, 0.06, 0.1), env_hor=(0.25, 0.16, 0.08), env_bot=(0.05, 0.03, 0.02), exposure=0.85, shadow_extent=30)
DARK = np.array([0.012, 0.012, 0.018])


def frame(k):
    tc = k / FPS                       # camera clock: on ones (smooth)
    t = lm_style.on_twos(tc)           # characters on twos, no motion blur (LEGO Movie rule)
    sc = Scene()
    sc.add("box", (200, 2, 120, 0.1), Mt(0, -1, 0), (92, 56, 32), 0.45, layer=0)              # wooden desk
    sc.add("box", (200, 120, 2, 0.1), Mt(0, 50, -40), (26, 24, 30), 0.2, layer=0, mat=MAT_MATTE)  # dark wall
    sc.add("cyl", (6.5, 6.5, 15, 48), Mt(-9, 7.5, -12), (236, 232, 222), 0.85)                # mug, 3x the figure's head
    sc.add("cyl", (0.6, 0.6, 30, 16), Mt(-22, 15, -26), (40, 40, 44), 0.7)                   # lamp stem
    sc.add("sph", (), Mt(-15, 29, -20) @ np.diag([2.2, 2.2, 2.2, 1]), (255, 236, 190), 1.0)  # bulb (bloom)
    if t < T1:                                                                       # walks in along the desk
        p = WALK.pose(t, face="yay_lines")
        ph = math.pi * WALK.dist(t) / WALK.S                    # LEGO Movie walk: stiff scissor legs, a small hop per step,
        p["y"] += 0.35 * abs(math.sin(ph))                      # body rocks onto the stance leg, arms swing straight
        p["roll"] += 5.0 * math.sin(ph)
        p["ra"], p["la"] = 1.6 * p["ra"], 1.6 * p["la"]
    else:
        x, z, yaw = WALK.at(WALK.D)
        d = t - T1
        yw, rl, ll, rlf, llf = turn_in_place(t, T1 + 0.1, yaw, 8.0, 0.55)                # small steps round to the camera
        p = mfig.pose(x=x, z=z, yaw=yw, rl=rl, ll=ll, rlift=rlf, llift=llf, t=t, face="skeptical")
        p["lean"] = spring(d, -5, f=1.6, z=4)                                         # overshoot on the stop
        idle(p, t, seed=1)
        p["hy"] = key(d, [(0.3, 0), (0.6, -45), (1.4, -45), (1.65, 25), (1.8, 18)])   # looks at the mug, snaps to camera
        p["face"] = "skeptical" if d < 1.6 else ("shock_open" if d < 2.3 else ("grit_gleeful" if d < 2.9 else "big_laugh"))
        if 2.3 <= d < 2.9:
            p = clap(p, t, T1 + 2.6, wind=-30)                                        # excited clap
        p["ra"] += key(d, [(3.0, 0), (3.35, 115), (3.5, 100)])                        # then waves
        p["rh"] = 25 * math.sin(max(0, d - 3.35) * 14) * (d > 3.35)
    mfig.build(sc, TIKO, p)
    u = tc / DUR
    cam = Cam((10.0 - 7.0 * u, 5.5, 28.0 - 6.0 * u), (-6.0 + 7.0 * min(1, u * 1.6), 6.5, 0.0), fov=34, ap=0.7)          # slow push-in, shallow focus
    img = render(sc, cam, LIGHT, sky_fn=lambda c, f: DARK, bloom=0.18)
    return img


if __name__ == "__main__":
    import multiprocessing as mp
    out = os.path.join(HERE, "out", "macro_clip.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with mp.get_context("fork").Pool(4) as pool:
        if "--test" in sys.argv:
            import cv2
            ims = pool.map(frame, [0, 45, 60, 95])
            cv2.imwrite(os.path.join(HERE, "out", "macro_test.png"), np.hstack([cv2.resize(i, (270, 480)) for i in ims]))
        else:
            for im in pool.imap(frame, range(int(DUR * FPS)), chunksize=2):
                ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
    print(out)
