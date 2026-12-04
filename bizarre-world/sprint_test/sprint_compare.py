"""Cinematic sprint test shot, separate from EP001 (no episode shot is touched).

    python3 sprint_compare.py <EP001_V5_2_code> [--qc-only]

Renders, with identical path, timing, character (lm_style.CAST["tiko"]) and lighting set:
  ORIGINAL  core.Runner          (fallback, same as bizarre-world/sprint_clip.py)
  CINEMATIC cinematic_sprint.CinematicRunner + sprint_camera() + sprint_light()
Outputs in out/: sprint_original.mp4, sprint_cinematic.mp4, sprint_side_by_side.mp4 (1080x960 per side),
sprint_qc.txt (sole/floor/airborne QC), sprint_contact_<name>.png (frame sheets).
"""
import os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(sys.argv[1])
sys.path[:0] = [os.path.join(SRC, "ep001"), SRC, HERE, os.path.join(HERE, "..")]

import cv2
import mfig, lm_style, core                                  # noqa: E402
from core import Runner, Walker, sole_corners, W, H, FPS     # noqa: E402
from r3d2 import Scene, Cam, Light, render, Mt, MAT_MATTE    # noqa: E402
from cinematic_sprint import CinematicRunner, sprint_camera, sprint_light  # noqa: E402

TIKO = lm_style.CAST["tiko"]
DUR = 3.5
PATH = [(-26.0, 3.0), (-8.0, 2.0), (14.0, 3.5)]
SPEED, T0 = 11.0, 0.3
STEP = 3                                                     # on threes, same as sprint_clip.py
DARK = np.array([0.012, 0.012, 0.018])
ORIG_LIGHT = Light(key=(-0.45, 0.85, 0.25), key_col=(1.0, 0.72, 0.42), key_i=3.4, fill=(0.8, 0.2, -0.6), fill_col=(0.35, 0.5, 1.0),
                   fill_i=0.25, rim=(0.6, 0.35, -0.75), rim_col=(0.45, 0.6, 1.0), rim_i=1.4, amb_i=0.18, sky=(0.1, 0.12, 0.2),
                   ground=(0.2, 0.12, 0.06), env_top=(0.05, 0.06, 0.1), env_hor=(0.25, 0.16, 0.08), env_bot=(0.05, 0.03, 0.02),
                   exposure=0.85, shadow_extent=30)
RUNNERS = {
    "original": lambda: Runner(PATH, t0=T0, speed=SPEED, y=0.0),
    "cinematic": lambda: CinematicRunner(PATH, t0=T0, speed=SPEED, y=0.0),
}


def scene_base():
    sc = Scene()
    sc.add("box", (200, 2, 120, 0.1), Mt(0, -1, 0), (92, 56, 32), 0.45, layer=0)   # floor top at y = 0
    sc.add("box", (200, 120, 2, 0.1), Mt(0, 50, -40), (26, 24, 30), 0.2, layer=0, mat=MAT_MATTE)
    # no cylinder: it blocked the side-tracking camera (QC of frames 4-5)
    return sc


def frame(args):
    name, k = args
    tc = k / FPS
    run = RUNNERS[name]()
    t = lm_style.stepped(tc, STEP)
    sc = scene_base()
    p = run.pose(t, face="grit_gleeful")
    mfig.build(sc, TIKO, p)
    if name == "original":
        x, z, _ = run.at(run.dist(tc))
        cam = Cam((x + 7.0, 4.0, z + 27.0), (x + 2.0, 4.6, z), fov=34, ap=0.6)
        img = render(sc, cam, ORIG_LIGHT, sky_fn=lambda c, f: DARK, bloom=0.18)
    else:
        cam = sprint_camera(run, tc, side=21.0, height=6.5, look_ahead=1.0, target_height=5.0, fov=40.0, ap=0.06)
        img = render(sc, cam, sprint_light(), sky_fn=lambda c, f: DARK, bloom=0.14)
    return img


def qc(name):
    """Foot/floor/airborne checks on every frame (world units; floor y = 0). Shared with the stepped timing."""
    run = RUNNERS[name]()
    rows, prev = [], None
    for k in range(int(DUR * FPS)):
        t = lm_style.stepped(k / FPS, STEP)
        p = run.pose(t, face="grit_gleeful")
        feet = sole_corners(p)
        ymin = [float(f[:, 1].min()) for f in feet]
        cen = [f.mean(0) for f in feet]
        rows.append((k, t, ymin, cen, p["y"]))
    lines = [f"QC {name}  path={PATH} speed={SPEED} t0={T0} step={STEP}"]
    pen = min(min(r[2]) for r in rows)
    lines.append(f"  floor penetration: min sole y = {pen:+.4f} (must be >= -0.02)")
    air = sum(1 for r in rows if min(r[2]) > 0.05)
    lines.append(f"  frames with both soles > 0.05 above floor: {air} / {len(rows)}")
    # stance slip: a sole within 0.02 of the floor must not move in x/z between consecutive distinct poses
    slips, n = [], 0
    for i in range(1, len(rows)):
        if rows[i][1] == rows[i - 1][1]:
            continue
        for fidx in (0, 1):
            if rows[i][2][fidx] < 0.02 and rows[i - 1][2][fidx] < 0.02:
                dx = np.linalg.norm(rows[i][3][fidx][[0, 2]] - rows[i - 1][3][fidx][[0, 2]])
                slips.append(dx)
                n += 1
    lines.append(f"  planted-foot slide (max per pose step): {max(slips) if slips else 0:.4f} units over {n} planted steps")
    lines.append(f"  torso lean/twist range used: lean {min(p_lean(run, r[1]) for r in rows):+.1f}..{max(p_lean(run, r[1]) for r in rows):+.1f} deg")
    return lines


def p_lean(run, t):
    return float(run.pose(t, face="grit_gleeful")["lean"])


if __name__ == "__main__":
    import multiprocessing as mp
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    report = []
    for name in RUNNERS:
        report += qc(name) + [""]
    open(os.path.join(out, "sprint_qc.txt"), "w").write("\n".join(report))
    print("\n".join(report))
    if "--qc-only" in sys.argv:
        sys.exit(0)
    n = int(DUR * FPS)
    frames = {}
    with mp.get_context("fork").Pool(4) as pool:
        for name in RUNNERS:
            ims = pool.map(frame, [(name, k) for k in range(n)], chunksize=2)
            frames[name] = ims
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                                   "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", os.path.join(out, f"sprint_{name}.mp4")],
                                  stdin=subprocess.PIPE)
            for im in ims:
                ff.stdin.write(im.tobytes())
            ff.stdin.close(); ff.wait()
            sel = [int(q * (n - 1)) for q in np.linspace(0, 1, 12)]
            sheet = np.hstack([cv2.resize(ims[i], (180, 320)) for i in sel[:6]])
            sheet2 = np.hstack([cv2.resize(ims[i], (180, 320)) for i in sel[6:]])
            cv2.imwrite(os.path.join(out, f"sprint_contact_{name}.png"), np.vstack([sheet, sheet2]))
        sbs = os.path.join(out, "sprint_side_by_side.mp4")
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H // 2}", "-r", str(FPS),
                               "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", sbs], stdin=subprocess.PIPE)
        for a, b in zip(frames["original"], frames["cinematic"]):
            pair = np.hstack([cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA),
                              cv2.resize(b, (W // 2, H // 2), interpolation=cv2.INTER_AREA)])
            cv2.putText(pair, "ORIGINAL", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
            cv2.putText(pair, "CINEMATIC", (W // 2 + 20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
            ff.stdin.write(pair.tobytes())
        ff.stdin.close(); ff.wait()
    print(sbs)
