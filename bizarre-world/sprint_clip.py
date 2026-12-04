"""Sprint test in the macro desk look (LEGO Movie rules: stiff legs, characters on threes for fast action, no motion blur).
    python3 sprint_clip.py <EP001_V5_2_code>   -> out/sprint_clip.mp4 (3.5 s)"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import macro_clip as M                                   # same desk, lamp light and dark room
from macro_clip import mfig, lm_style, Scene, Cam, render, Mt, FPS, W, H
from core import Runner

TIKO = lm_style.CAST["tiko"]
DUR = 3.5
RUN = Runner([(-26.0, 3.0), (-8.0, 2.0), (14.0, 3.5)], t0=0.3, speed=11.0)


def frame(k):
    tc = k / FPS
    t = lm_style.stepped(tc, 3)                          # fast action on threes
    sc = Scene()
    sc.add("box", (200, 2, 120, 0.1), Mt(0, -1, 0), (92, 56, 32), 0.45, layer=0)
    sc.add("box", (200, 120, 2, 0.1), Mt(0, 50, -40), (26, 24, 30), 0.2, layer=0)
    sc.add("cyl", (6.5, 6.5, 15, 48), Mt(-9, 7.5, -12), (236, 232, 222), 0.85)
    p = RUN.pose(t, face="grit_gleeful")
    mfig.build(sc, TIKO, p)
    x, z, _ = RUN.at(RUN.dist(tc))                       # camera follows on ones (smooth), slightly ahead
    cam = Cam((x + 7.0, 4.0, z + 27.0), (x + 2.0, 4.6, z), fov=34, ap=0.6)
    return render(sc, cam, M.LIGHT, sky_fn=lambda c, f: M.DARK, bloom=0.18)


if __name__ == "__main__":
    import multiprocessing as mp
    out = os.path.join(HERE, "out", "sprint_clip.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with mp.get_context("fork").Pool(4) as pool:
        for im in pool.imap(frame, range(int(DUR * FPS)), chunksize=2):
            ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
    print(out)
