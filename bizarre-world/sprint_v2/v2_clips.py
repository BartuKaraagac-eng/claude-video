"""Two short V2 test clips with the approved cast (no EP001 shot touched):
  walk_v2.mp4   - LEGO-Movie-style walk (core.Walker + stiff-leg hop/roll polish), front 3/4 tracking camera
  sprint_v2.mp4 - CinematicRunnerV2 (original Runner legs, matched defaults, visible anticipation)

    python3 v2_clips.py <EP001_V5_2_code> [walk|sprint|both] [--test]
"""
import math, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(sys.argv[1])
sys.path[:0] = [os.path.join(SRC, "ep001"), SRC, HERE, os.path.join(HERE, "..")]
import cv2                                                       # noqa: E402
import mfig, lm_style                                            # noqa: E402
from core import Walker, FPS, W, H                               # noqa: E402
from r3d2 import Scene, render, Mt, MAT_MATTE                    # noqa: E402
from cinematic_sprint_v2 import CinematicRunnerV2, sprint_camera_v2, sprint_light_v2  # noqa: E402

TIKO = lm_style.CAST["tiko"]
PATH = [(-26.0, 3.0), (-8.0, 2.0), (14.0, 3.5)]
LIGHT = sprint_light_v2()
BG = np.array([0.03, 0.035, 0.05])
STEP = 2                                                         # characters on twos (LEGO Movie rule), camera on ones

CLIPS = {
    "walk": dict(dur=4.0, actor=lambda: Walker([(-6.0, 3.0), (0.0, 2.6), (8.0, 3.0)], t0=0.2, speed=3.6, y=0.0)),
    "sprint": dict(dur=3.5, actor=lambda: CinematicRunnerV2(PATH, t0=0.18, speed=11.0, y=0.0)),
}


def walk_pose(w, t):
    p = w.pose(t, face="yay_lines")
    if w.t0 < t < w.t1:                                          # stiff scissor legs + small hop + rock onto stance leg
        ph = math.pi * w.dist(t) / w.S
        p["y"] += 0.3 * abs(math.sin(ph))
        p["roll"] += 4.0 * math.sin(ph)
        p["ra"], p["la"] = 1.5 * p["ra"], 1.5 * p["la"]
    return p


def frame(args):
    name, k = args
    tc = k / FPS
    t = lm_style.stepped(tc, STEP)
    a = CLIPS[name]["actor"]()
    sc = Scene()
    sc.add("box", (200, 2, 120, 0.1), Mt(0, -1, 0), (128, 118, 106), 0.4, layer=0)      # neutral table top (y = 0)
    sc.add("box", (200, 120, 2, 0.1), Mt(0, 50, -40), (34, 36, 44), 0.2, layer=0, mat=MAT_MATTE)
    p = walk_pose(a, t) if name == "walk" else a.pose(t, face="grit_gleeful")
    mfig.build(sc, TIKO, p)
    cam = sprint_camera_v2(a, tc, front=17.0, side=7.0, height=6.0, look_ahead=1.0, target_height=4.4, fov=40.0)
    return render(sc, cam, LIGHT, sky_fn=lambda c, f: BG, bloom=0.1)


def main():
    import multiprocessing as mp
    which = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "both"
    names = list(CLIPS) if which == "both" else [which]
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    with mp.get_context("fork").Pool(4) as pool:
        for name in names:
            n = int(CLIPS[name]["dur"] * FPS)
            if "--test" in sys.argv:
                ks = [int(q * (n - 1)) for q in (0.05, 0.3, 0.6, 0.95)]
                ims = pool.map(frame, [(name, k) for k in ks])
                cv2.imwrite(os.path.join(out, f"{name}_test.png"), np.hstack([cv2.resize(i, (270, 480)) for i in ims]))
                continue
            path = os.path.join(out, f"{name}_v2.mp4")
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                                   "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
            for im in pool.imap(frame, [(name, k) for k in range(n)], chunksize=2):
                ff.stdin.write(im.tobytes())
            ff.stdin.close(); ff.wait()
            print(path)


if __name__ == "__main__":
    main()
