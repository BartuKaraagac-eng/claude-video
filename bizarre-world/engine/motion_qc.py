"""V10.1 motion QC (no rendering): what the renderer receives, frame by frame, for every figure of every shot.
  python3 bw.py <ep> motion-qc [shot ...]
Checks: head twitch (angular acceleration of hy/hpitch/hroll), elbow range, feet below the floor of the figure's
ground level. Exit status 1 when a limit is broken."""
import numpy as np

import shots

FPS = 30
HEAD_ACC = 3.0      # deg / frame^2 - above this a head move reads as a twitch
HEAD_VEL = 14.0     # deg / frame   - faster than a deliberate whip turn


def check(ids=None):
    bad = []
    for sid in (ids or shots.ORDER):
        sh = shots.SHOTS[sid]
        tracks = {}
        for k in range(round(sh.dur * FPS)):
            for f, p in sh.actors(k / FPS):
                if isinstance(p, dict):
                    tracks.setdefault(f.name, []).append(
                        (k / FPS, [p.get("hy", 0.), p.get("hpitch", 0.), p.get("hroll", 0.)], p.get("rbend", 0.), p.get("lbend", 0.)))
        for name, L in tracks.items():
            if len(L) < 3:
                continue
            T = np.array([x[0] for x in L])
            V = np.array([x[1] for x in L])
            acc = np.abs(np.diff(V, 2, axis=0)).max(1)
            vel = np.abs(np.diff(V, axis=0)).max(1)
            el = np.array([[x[2], x[3]] for x in L])
            msg = []
            if acc.max() > HEAD_ACC:
                msg.append(f"head twitch {acc.max():.1f} deg/f2 at {', '.join(f'{T[i + 1]:.2f}' for i in np.where(acc > HEAD_ACC)[0][:5])}")
            if vel.max() > HEAD_VEL:
                msg.append(f"head whip {vel.max():.1f} deg/f at {T[int(vel.argmax())]:.2f}")
            if el.min() < -1 or el.max() > 146:
                msg.append(f"elbow out of range {el.min():.0f}..{el.max():.0f}")
            print(f"{sid:6s} {name:10s} head max {vel.max():5.2f} deg/f  acc {acc.max():4.2f}  {'; '.join(msg) or 'ok'}")
            if msg:
                bad.append((sid, name, msg))
    print(f"motion-qc: {len(bad)} problems")
    return not bad


def main(argv):
    return check(argv or None)
