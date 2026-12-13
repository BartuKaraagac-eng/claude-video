"""Render episode shots to individual video files (parallel, per-shot temp names, verified frame counts).

  python3 bw.py <ep> render S01 S02 ...   |  python3 bw.py <ep> render all  [--procs 4]
Output: episodes/<ep>/out/shots/<ID>.mp4 (1080x1920, 30 fps, x264 crf 14)."""
import os
import sys
import time
import subprocess
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor

import paths  # noqa: E402  (episode selected by bw.py)


def _worker(args):
    sid, f0, f1, path = args
    import shots
    sh = shots.SHOTS[sid]
    from core import FPS, W, H
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for k in range(f0, f1):
            p.stdin.write(sh.frame(k / FPS).tobytes())
    finally:
        p.stdin.close()
        rc = p.wait()
    if rc != 0:                                       # V5.2: a failed encoder must never pass as a finished part
        raise RuntimeError(f"{sid} frames {f0}-{f1}: ffmpeg exited with {rc}")
    return path


def count_frames(path):
    """decoded frame count of a video file (V5.2: every shot is verified before it may replace the old one)"""
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return int(r.stdout.strip().split(",")[0])
    except ValueError:
        return -1


def render_shot(sid, procs=4):
    import shots
    from core import FPS
    sh = shots.SHOTS[sid]
    n = int(round(sh.dur * FPS))
    OUT, TMP = paths.shots_dir(), paths.out_dir("tmp")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    step = (n + procs - 1) // procs
    jobs = [(sid, i * step, min(n, (i + 1) * step), os.path.join(TMP, f"{sid}_{i}.mp4")) for i in range(procs) if i * step < n]
    t0 = time.time()
    lst = os.path.join(TMP, f"{sid}.txt")
    out = os.path.join(OUT, f"{sid}.mp4")
    tmp_out = os.path.join(TMP, f"{sid}.partial.mp4")
    try:
        # V5.2: ProcessPoolExecutor reports a killed worker (e.g. out of memory) as BrokenProcessPool instead of hanging
        with ProcessPoolExecutor(max_workers=len(jobs), mp_context=mp.get_context("fork")) as pool:
            parts = list(pool.map(_worker, jobs))
        with open(lst, "w") as f:
            for p in parts:
                f.write(f"file '{p}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", tmp_out], check=True)
        got = count_frames(tmp_out)
        if got != n:
            raise RuntimeError(f"{sid}: expected {n} frames, the joined file has {got} - old shot file kept")
        os.replace(tmp_out, out)                      # atomic: out/shots(_draft)/<id>.mp4 is either the old or the complete new shot
    finally:
        for p in [j[3] for j in jobs] + [lst, tmp_out]:
            if os.path.exists(p):
                os.remove(p)
    print(f"{sid}: {n} frames in {time.time() - t0:.0f}s -> {out}", flush=True)
    return out


def main(argv):
    import shots
    args = [a for a in argv if not a.startswith("--")]
    procs = 4
    if "--procs" in argv:
        procs = int(argv[argv.index("--procs") + 1])
        args = [a for a in args if a != str(procs)]
    ids = shots.ORDER if args in (["all"], []) else args
    for sid in ids:
        render_shot(sid, procs)
