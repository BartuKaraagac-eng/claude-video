"""Macro "real toy on a desk" look (refs: warm desk lamp, dark room, huge mug for scale, shallow focus).
    python3 macro_clip.py <EP001_V5_2_code>   -> out/macro_clip.mp4 (4 s)"""
import math, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(sys.argv[1])
sys.path[:0] = [os.path.join(SRC, "ep001"), SRC, HERE]
import mfig, lm_style                                     # noqa: E402
from core import key, spring, idle, FPS, W, H             # noqa: E402
from r3d2 import Scene, Cam, Light, render, Mt, MAT_MATTE  # noqa: E402

TIKO = lm_style.CAST["tiko"]
DUR = 4.0
LIGHT = Light(key=(-0.45, 0.85, 0.25), key_col=(1.0, 0.72, 0.42), key_i=3.4, fill=(0.8, 0.2, -0.6), fill_col=(0.35, 0.5, 1.0), fill_i=0.25,
              rim=(0.6, 0.35, -0.75), rim_col=(0.45, 0.6, 1.0), rim_i=1.4, amb_i=0.18, sky=(0.1, 0.12, 0.2), ground=(0.2, 0.12, 0.06),
              env_top=(0.05, 0.06, 0.1), env_hor=(0.25, 0.16, 0.08), env_bot=(0.05, 0.03, 0.02), exposure=0.85, shadow_extent=30)
DARK = np.array([0.012, 0.012, 0.018])


def frame(k):
    t = k / FPS
    sc = Scene()
    sc.add("box", (200, 2, 120, 0.1), Mt(0, -1, 0), (92, 56, 32), 0.45, layer=0)              # wooden desk
    sc.add("box", (200, 120, 2, 0.1), Mt(0, 50, -40), (26, 24, 30), 0.2, layer=0, mat=MAT_MATTE)  # dark wall
    sc.add("cyl", (6.5, 6.5, 15, 48), Mt(-9, 7.5, -12), (236, 232, 222), 0.85)                # mug, 3x the figure's head
    sc.add("cyl", (0.6, 0.6, 30, 16), Mt(-22, 15, -26), (40, 40, 44), 0.7)                   # lamp stem
    sc.add("sph", (), Mt(-15, 29, -20) @ np.diag([2.2, 2.2, 2.2, 1]), (255, 236, 190), 1.0)  # bulb (bloom)
    p = mfig.pose(t=t, yaw=-20, face="neutral")
    idle(p, t, seed=1, amt=1.2)
    p["hy"] = key(t, [(0, -35), (1.2, -35), (1.55, 18), (1.7, 12)]) + spring(t - 1.55, 4, f=3, z=6)  # glance at mug, snap to camera
    p["ra"] = key(t, [(2.3, 0), (2.7, 110), (2.9, 95), (3.6, 100)])                        # waves
    p["rh"] = 25 * math.sin(max(0, t - 2.7) * 14) * (t > 2.7)
    p["face"] = "skeptical" if t < 1.5 else ("shock_open" if t < 2.2 else "big_laugh")
    mfig.build(sc, TIKO, p)
    u = t / DUR
    cam = Cam((8.0 - 2.5 * u, 5.5, 30.0 - 6.0 * u), (-3.0, 8.0, -4.0), fov=34, ap=0.7)          # slow push-in, shallow focus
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
