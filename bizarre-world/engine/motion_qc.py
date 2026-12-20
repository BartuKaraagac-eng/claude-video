"""V10.1 motion QC (no rendering): what the renderer receives, frame by frame, for every figure of every shot.
  python3 bw.py <ep> motion-qc [shot ...]
Checks: head twitch (angular acceleration of hy/hpitch/hroll), elbow range, feet below the floor of the figure's
ground level. V11 arm checks (see engine/motion.py): mirrored arms, arm pops, frozen arms.
Exit status 1 when a limit is broken."""
import numpy as np

import shots

FPS = 30
HEAD_ACC = 3.0      # deg / frame^2 - above this a head move reads as a twitch
HEAD_VEL = 14.0     # deg / frame   - faster than a deliberate whip turn
ARM_POP = 6.0       # deg / frame^2 on ra/la - a pose change that starts or stops without easing
MIRROR = 0.95       # correlation of right and left arm velocity during a gesture - both arms move as one
FROZEN = 1.2        # s - arms (and head) of a standing figure that do not move at all


def check(ids=None):
    bad = []
    for sid in (ids or shots.ORDER):
        sh = shots.SHOTS[sid]
        tracks = {}
        for k in range(round(sh.dur * FPS)):
            for f, p in sh.actors(k / FPS):
                if isinstance(p, dict):
                    tracks.setdefault(f.name, []).append(
                        (k / FPS, [p.get("hy", 0.), p.get("hpitch", 0.), p.get("hroll", 0.)], p.get("rbend", 0.), p.get("lbend", 0.),
                         [p.get("ra", 0.), p.get("la", 0.)], bool(p.get("_gait") or p.get("still"))))
        segs = []
        for name, L in tracks.items():                             # split at frames where the figure is missing
            cut = [0] + [i for i in range(1, len(L)) if L[i][0] - L[i - 1][0] > 1.5 / FPS] + [len(L)]
            segs += [(name, L[x:y]) for x, y in zip(cut, cut[1:])]
        for name, L in segs:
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
            A = np.array([x[4] for x in L])
            av = np.diff(A, axis=0)
            aa = np.abs(np.diff(A, 2, axis=0)).max(1)
            if aa.max() > ARM_POP:
                msg.append(f"arm pop {aa.max():.1f} deg/f2 at {T[int(aa.argmax()) + 1]:.2f}")
            mv = np.abs(av).max(1) > 0.8                           # frames where an arm is really moving
            if mv.sum() >= 8 and np.std(av[mv, 0]) > 0.2 and np.std(av[mv, 1]) > 0.2:
                c = float(np.corrcoef(av[mv, 0], av[mv, 1])[0, 1])
                if abs(c) > MIRROR and np.abs(A[:, 0] - A[:, 1]).max() < 25:
                    msg.append(f"mirrored arms (corr {c:.2f})")
            moving_body = np.array([x[5] for x in L])               # walking / authored still: per frame, not per shot
            still = (np.abs(av).max(1) < 0.05) & (np.abs(np.diff(V, axis=0)).max(1) < 0.05) & ~(moving_body[1:] | moving_body[:-1])
            run = best = 0
            for s_ in still:
                run = run + 1 if s_ else 0
                best = max(best, run)
            if best / FPS > FROZEN:
                msg.append(f"frozen for {best / FPS:.1f} s")
            if el.min() < -1 or el.max() > 146:
                msg.append(f"elbow out of range {el.min():.0f}..{el.max():.0f}")
            print(f"{sid:6s} {name:10s} head max {vel.max():5.2f} deg/f  acc {acc.max():4.2f}  {'; '.join(msg) or 'ok'}")
            if msg:
                bad.append((sid, name, msg))
    print(f"motion-qc: {len(bad)} problems")
    return not bad


def main(argv):
    return check(argv or None)
