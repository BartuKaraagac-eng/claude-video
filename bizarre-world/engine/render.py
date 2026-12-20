"""Render episode shots to individual video files (parallel, per-shot temp names, verified frame counts).

  python3 bw.py <ep> render S01 S02 ...   |  python3 bw.py <ep> render all  [--procs 4]
Output: episodes/<ep>/out/shots/<ID>.mp4 (1080x1920, 30 fps, x264 crf 14).
V6 (EP007): resumable chunks in out/tmp/<ID>/ (see render_shot)."""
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


CHUNK = int(os.environ.get("BW_CHUNK", "6"))       # V6 (EP007): frames per resumable chunk


def _signature(sid, n):
    """Code + settings fingerprint of a shot: chunks from another code state are never reused."""
    import hashlib
    h = hashlib.sha1(f"{sid}|{n}|{paths.draft()}|{os.environ.get('BW_FILM', '')}|{os.environ.get('BW_SSAA', '')}".encode())
    dirs = [paths.ep_dir(), paths.ENGINE] + sorted({os.path.abspath(d) for d in sys.path if d and os.path.abspath(d).startswith(paths.EPISODES)})
    for d in dict.fromkeys(dirs):
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".py"):
                with open(os.path.join(d, fn), "rb") as f:
                    h.update(fn.encode()); h.update(f.read())
    return h.hexdigest()


def _chunk_worker(args):
    sid, f0, f1, path = args
    part = path + ".part.mp4"
    _worker((sid, f0, f1, part))
    if count_frames(part) != f1 - f0:
        raise RuntimeError(f"{sid} chunk {f0}-{f1}: frame count mismatch")
    os.replace(part, path)                            # a chunk on disk is always complete
    return path


def render_shot(sid, procs=4):
    """V6 (EP007): the shot is cut into small chunks (CHUNK frames) that are rendered in a shared pool (better load
    balance than one contiguous part per process) and kept on disk until the shot is joined. An interrupted render
    (container restart, kill) resumes: chunks of the same code signature are reused, everything else is rendered."""
    import shots
    from core import FPS
    sh = shots.SHOTS[sid]
    n = int(round(sh.dur * FPS))
    OUT = paths.shots_dir()
    CD = paths.out_dir("tmp", ("draft_" if paths.draft() else "") + sid)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CD, exist_ok=True)
    sig = _signature(sid, n)
    sig_f = os.path.join(CD, "signature.txt")
    if not os.path.exists(sig_f) or open(sig_f).read().strip() != sig:
        for fn in os.listdir(CD):
            os.remove(os.path.join(CD, fn))
        with open(sig_f, "w") as f:
            f.write(sig + "\n")
    chunks = [(sid, f0, min(n, f0 + CHUNK), os.path.join(CD, f"c{f0:05d}.mp4")) for f0 in range(0, n, CHUNK)]
    todo = [c for c in chunks if not os.path.exists(c[3])]
    t0 = time.time()
    if len(todo) < len(chunks):
        print(f"{sid}: resuming, {len(chunks) - len(todo)}/{len(chunks)} chunks already rendered", flush=True)
    lst = os.path.join(CD, "list.txt")
    out = os.path.join(OUT, f"{sid}.mp4")
    tmp_out = os.path.join(CD, "joined.partial.mp4")
    if todo:
        # ProcessPoolExecutor reports a killed worker (e.g. out of memory) as BrokenProcessPool instead of hanging
        with ProcessPoolExecutor(max_workers=max(1, min(procs, len(todo))), mp_context=mp.get_context("fork")) as pool:
            list(pool.map(_chunk_worker, todo))
    with open(lst, "w") as f:
        for c in chunks:
            f.write(f"file '{c[3]}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", tmp_out], check=True)
    got = count_frames(tmp_out)
    if got != n:
        raise RuntimeError(f"{sid}: expected {n} frames, the joined file has {got} - old shot file kept")
    os.replace(tmp_out, out)                          # atomic: out/shots(_draft)/<id>.mp4 is either the old or the complete new shot
    for fn in os.listdir(CD):
        os.remove(os.path.join(CD, fn))
    os.rmdir(CD)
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
