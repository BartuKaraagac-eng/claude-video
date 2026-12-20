#!/usr/bin/env python3
"""Bizarre World production CLI - every step of an episode is one command.

  python3 bw.py new ep003 "Title"              scaffold episodes/ep003 from episodes/_template
  python3 bw.py ep003 timeline                 shot list with start/duration, total length, VO lines vs their windows
  python3 bw.py ep003 vo-import lines.json     save generated VO (mp3 + word timings) into episodes/ep003/vo
  python3 bw.py ep003 sheet out.jpg [S01:0.5 ...|all]   preview contact sheet (the producer approves this)
  python3 bw.py ep003 render [S01 S02 ...|all] [--procs 4] [--draft 0.5]   (--draft: low-res test render -> out/shots_draft/)
  python3 bw.py ep003 post [out_dir]           VO placement, SFX, ambience, music, mix, captions, final MP4s
  python3 bw.py ep003 motion-qc [S01 ...]      QC before rendering: head twitch, head whips, elbow range (V10.1)
  python3 bw.py ep003 vo-qc                    VO QC before export: whisper, monotone, artificial pauses, rate, level
  python3 bw.py ep003 qc-sheet                 QC contact sheets from the rendered (draft) shots -> out/qc/ (for agent bw-qc)
  python3 bw.py ep003 check                    QC: frame counts, VO coverage, final length, loudness
  python3 bw.py ep003 deliver <dir>            copy finished files (+ contact sheet) into a delivery folder
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "engine"))
import paths  # noqa: E402


def ep_path(ep):
    d = os.path.join(paths.EPISODES, ep)
    if not os.path.isdir(d):
        sys.exit(f"no episode folder {d}")
    return d


def cmd_new(ep, title):
    src, dst = os.path.join(paths.EPISODES, "_template"), os.path.join(paths.EPISODES, ep)
    if os.path.exists(dst):
        sys.exit(f"{dst} exists")
    shutil.copytree(src, dst)
    cfg = os.path.join(dst, "episode.py")
    s = open(cfg).read().replace("EP000", ep.upper()).replace("Untitled", title)
    open(cfg, "w").write(s)
    print(f"created {dst}")


def cmd_timeline():
    import shots
    import episode as EP
    from core import FPS
    t = 0.0
    starts = {}
    for sid in shots.ORDER:
        sh = shots.SHOTS[sid]
        n = round(sh.dur * FPS)
        starts[sid] = t
        print(f"{sid:6s} {t:7.2f}s  {sh.dur:5.2f}s  set={getattr(sh, 'set_name', '?')}")
        t += n / FPS
    print(f"TOTAL  {t:.2f}s ({round(t * FPS)} frames)")
    vo = os.path.join(paths.vo_dir(), "words.json")
    if os.path.exists(vo):
        W = json.load(open(vo))
        plan = EP.vo_plan(lambda sid, dt=0.0: starts[sid] + dt)
        for i, (vid, pieces) in enumerate(plan):
            a = pieces[0][1]
            nxt = plan[i + 1][1][0][1] if i + 1 < len(plan) else t
            d = W.get(vid, {}).get("dur")
            flag = "" if d is None or a + d <= nxt + 0.05 else "  <-- longer than its window: pieces must be anchored later / shots longer"
            print(f"{vid}: starts {a:6.2f}s, {('%.2fs' % d) if d else 'missing':>8}, window {nxt - a:5.2f}s{flag}")


def cmd_vo_import(src):
    """lines.json: [{"id": "V01", "prompt": "...", "url": "https://...mp3", "dur": 4.2, "words": [{"text","start","end"}...]}]"""
    vd = paths.vo_dir()
    os.makedirs(vd, exist_ok=True)
    wpath = os.path.join(vd, "words.json")
    W = json.load(open(wpath)) if os.path.exists(wpath) else {}
    for line in json.load(open(src)):
        mp3 = os.path.join(vd, line["id"] + ".mp3")
        subprocess.run(["curl", "-sS", "-f", "-o", mp3, line["url"]], check=True)
        words = [dict(w, type=w.get("type", "word")) for w in line.get("words", [])]
        dur = line.get("dur") or float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3],
                                                      capture_output=True, text=True).stdout.strip())
        W[line["id"]] = {"prompt": line["prompt"], "dur": dur, "words": words}
        print(f"{line['id']}: {dur:.2f}s, {len(words)} words")
    json.dump(W, open(wpath, "w"), indent=1)


def frames(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return int(r.stdout.strip())
    except ValueError:
        return -1


def cmd_check():
    import shots
    import episode as EP
    from core import FPS
    ok = True
    total = 0
    for sid in shots.ORDER:
        want = round(shots.SHOTS[sid].dur * FPS)
        total += want
        f = paths.shots_dir(sid + ".mp4")
        got = frames(f) if os.path.exists(f) else None
        if got != want:
            ok = False
            print(f"SHOT {sid}: want {want} frames, have {got}")
    print(f"shots: {len(shots.ORDER)}, {total} frames ({total / FPS:.2f}s)")
    W = json.load(open(os.path.join(paths.vo_dir(), "words.json"))) if os.path.exists(os.path.join(paths.vo_dir(), "words.json")) else {}
    for vid, _ in EP.vo_plan(lambda sid, dt=0.0: 0.0):
        if vid not in W or not os.path.exists(os.path.join(paths.vo_dir(), vid + ".mp3")):
            ok = False
            print(f"VO {vid}: missing")
    fin = paths.out_dir("final", EP.NAME + ".mp4")
    if os.path.exists(fin):
        got = frames(fin)
        print(f"final: {got} frames" + ("" if got == total else f"  <-- expected {total}"))
        ok &= got == total
        r = subprocess.run(["ffmpeg", "-nostats", "-i", fin, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
        lufs = [l for l in r.stderr.splitlines() if l.strip().startswith("I:")]
        if lufs:
            print("loudness:", lufs[-1].strip(), "(target about -20 to -19 LUFS)")
        nm = paths.out_dir("final", EP.NAME + "_nomusic.mp4")
        if os.path.exists(nm):
            got = frames(nm)
            print(f"no-music version: {got} frames" + ("" if got == total else f"  <-- expected {total}"))
            ok &= got == total
        else:
            ok = False
            print("no-music version: missing (run post)")
        aq = paths.out_dir("final", "audio_qc.txt")
        if os.path.exists(aq):
            dead = [l for l in open(aq) if l.startswith("dead air")]
            print(dead[0].strip() if dead else "dead air: ?")
            ok &= bool(dead) and dead[0].strip().endswith("none")
    else:
        print("final: not built yet")
    import vo_qc
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        vo_ok = vo_qc.main()
    print("vo-qc:", "ok (see out/final/vo_qc.txt)" if vo_ok else "lines to fix - run: python3 bw.py <ep> vo-qc")
    ok &= vo_ok
    print("CHECK OK" if ok else "CHECK FAILED")
    return ok


def cmd_deliver(dst):
    import episode as EP
    os.makedirs(dst, exist_ok=True)
    fin = paths.out_dir("final")
    for f in (f"{EP.NAME}.mp4", f"{EP.NAME}_clean.mp4", f"{EP.NAME}_nomusic.mp4", f"{EP.NAME}_nomusic_clean.mp4"):
        shutil.copy2(os.path.join(fin, f), dst)
    for f in ("vo_qc.txt", "audio_qc.txt"):
        if os.path.exists(os.path.join(fin, f)):
            shutil.copy2(os.path.join(fin, f), os.path.join(dst, f"{EP.NAME}_{f}"))
    shutil.copy2(os.path.join(fin, "captions.srt"), os.path.join(dst, f"{EP.NAME}.srt"))
    stems = os.path.join(dst, "audio_stems")
    os.makedirs(stems, exist_ok=True)
    for k in ("music", "ambience", "sfx", "vo", "mix", "mix_nomusic"):
        if os.path.exists(os.path.join(fin, f"{k}.wav")):
            shutil.copy2(os.path.join(fin, f"{k}.wav"), os.path.join(stems, f"{EP.NAME}_{k}.wav"))
    if os.path.exists(os.path.join(fin, "timings.csv")):
        shutil.copy2(os.path.join(fin, "timings.csv"), os.path.join(dst, f"{EP.NAME}_timings.csv"))
    sheet = os.path.join(dst, f"{EP.NAME}_kontaktbogen.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(fin, f"{EP.NAME}.mp4"), "-vf", "fps=1/4,scale=216:-1,tile=11x3",
                    "-frames:v", "1", sheet], check=True)
    print(f"delivered to {dst}")



def cmd_qc_sheet():
    """Contact sheets of the rendered shots for the bw-qc agent: first 3 s every 0.25 s, then every 0.5 s, time stamped."""
    import shots
    qc = paths.out_dir("qc")
    os.makedirs(qc, exist_ok=True)
    lst = os.path.join(qc, "list.txt")
    d = paths.out_dir("shots_draft")                 # QC looks at the draft renders when they are complete
    if not all(os.path.exists(os.path.join(d, s + ".mp4")) for s in shots.ORDER):
        d = paths.out_dir("shots")
    print(f"qc-sheet from {d}")
    with open(lst, "w") as f:
        for sid in shots.ORDER:
            f.write(f"file '{os.path.join(d, sid + '.mp4')}'\n")
    cut = os.path.join(qc, "cut.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", cut], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", cut],
                               capture_output=True, text=True).stdout)
    font = os.path.join(paths.FONT_DIR, "DejaVuSans-Bold.ttf")
    stamp = f"drawtext=fontfile={font}:text='%{{pts\\:flt}}s':x=12:y=h-60:fontsize=44:fontcolor=white:box=1:boxcolor=black@0.6"
    jobs = [("1_first3s", 0.0, min(3.0, dur), 4, "6x2")]
    t, k = 3.0, 2
    while t < dur - 0.01:
        jobs.append((f"{k}_{t:04.1f}s", t, min(dur, t + 6.0), 2, "6x2"))
        t += 6.0
        k += 1
    for name, a, b, fps, tile in jobs:
        out = os.path.join(qc, name + ".jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-to", f"{b}", "-i", cut, "-vf",
                        f"setpts=PTS+{a}/TB,tpad=stop_mode=clone:stop_duration=0.5,fps={fps},{stamp},scale=270:-1,tile={tile}", "-frames:v", "1", out], check=True)
        print(out)

def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return
    if argv[0] == "new":
        return cmd_new(argv[1], argv[2] if len(argv) > 2 else "Untitled")
    ep, cmd, rest = argv[0], argv[1], argv[2:]
    if "--draft" in rest:                            # low-res test run: 3D at a fraction of 1080x1920, overlays sharp
        i = rest.index("--draft")
        if cmd not in ("render", "post", "check"):
            sys.exit(f"--draft only works with render, post and check (not {cmd})")
        if i + 1 >= len(rest):
            sys.exit("--draft needs a factor between 0 and 1, e.g. --draft 0.5")
        os.environ["BW_DRAFT"] = rest[i + 1]
        rest = rest[:i] + rest[i + 2:]
    try:
        draft = paths.draft()                        # also catches a stale or invalid BW_DRAFT from the shell
    except ValueError as e:
        sys.exit(str(e))
    paths.setup(ep_path(ep))
    if cmd == "timeline":
        cmd_timeline()
    elif cmd == "vo-import":
        cmd_vo_import(rest[0])
    elif cmd == "sheet":
        import sheet
        sheet.main(rest)
    elif cmd == "render":
        if not draft:                                 # full render only after the independent QC (agent bw-qc) gave its OK
            qc = os.path.join(paths.ep_dir(), "writers", "6_qc.md")
            lines = open(qc).read().strip().splitlines() if os.path.exists(qc) else []
            last = lines[-1].strip() if lines else ""
            newer = [f for f in os.listdir(paths.ep_dir()) if f.endswith(".py") and os.path.exists(qc)
                     and os.path.getmtime(os.path.join(paths.ep_dir(), f)) > os.path.getmtime(qc)]
            if newer and "--no-qc" not in rest:      # the release belongs to the shots it saw, not to later edits
                sys.exit(f"QC release is older than {', '.join(sorted(newer))}: new draft + bw-qc first (--no-qc overrides)")
            if last != "FREIGABE: JA" and "--no-qc" not in rest:
                sys.exit("no QC release: run a draft (render ... --draft 0.5), qc-sheet and agent bw-qc first "
                         "(writers/6_qc.md must end with 'FREIGABE: JA'); --no-qc overrides for old episodes")
        rest = [a for a in rest if a != "--no-qc"]
        import render
        render.main(rest)
    elif cmd == "post":
        import post
        post.main(rest[0] if rest else paths.out_dir("final"))
    elif cmd == "continuity":                     # 20.12.: teleports, pop-in/out, intersections - every frame, no render
        import continuity_qc
        import shots as _S
        ids = rest or list(getattr(_S, "ORDER", _S.SHOTS))
        rows = []
        for sid in ids:
            S = _S.SHOTS[sid]
            rows += continuity_qc.check_shot(S() if isinstance(S, type) else S, sid)
        print(continuity_qc.report(rows))
        sys.exit(0 if not any(r[6] == "HIGH" for r in rows) else 1)
    elif cmd == "motion-qc":
        import motion_qc
        sys.exit(0 if motion_qc.main(rest) else 1)
    elif cmd == "vo-qc":
        import vo_qc
        sys.exit(0 if vo_qc.main(rest) else 1)
    elif cmd == "qc-sheet":
        cmd_qc_sheet()
    elif cmd == "check":
        sys.exit(0 if cmd_check() else 1)
    elif cmd == "deliver":
        cmd_deliver(rest[0])
    else:
        sys.exit(f"unknown command {cmd}\n{__doc__}")


if __name__ == "__main__":
    main(sys.argv[1:])
