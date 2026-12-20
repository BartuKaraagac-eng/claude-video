import math
"""Continuity QC (20.12.2026): checks every frame of a shot at 30 fps WITHOUT rendering (scene build only, ~0.02 s).

Reports, per shot, with time stamp, frame number, objects and severity:
  TELEPORT   a figure's head or a prop's centre moves faster than a sprint between two frames (default 30 units/s)
  POP-IN     a figure or prop appears inside a continuous shot after frame 0 (not at the start)
  POP-OUT    a figure or prop vanishes before the shot ends
  INTERSECT  a figure's head/torso/feet point lies inside a solid box listed by the shot (`solids`: [(x0,z0,x1,z1,ytop)])

Deliberate events (a comic pop, a prop put away) are declared on the shot as `continuity_ok = {(owner, kind), ...}`
and reported as INFO instead of errors. Usage: python3 bw.py <ep> continuity [shots...]"""
import numpy as np

FPS = 30
SPEED = 30.0          # units per second for figures; a sprint here is ~9-12
SPEED_PROP = 50.0     # props may fall or be thrown (free fall from carry height ~35 u/s)


def _centres(sc, info):
    """Figure heads/feet from info, prop centres from prim owners (everything that is not env or a figure)."""
    out = {}
    figs = set(info.keys())
    for name, v in info.items():
        o = v[0]
        if "head" in o:
            out[("fig", name)] = np.asarray(o["head"], float)
    acc = {}
    for pr in sc.prims:
        own = pr[8]
        if own in figs or own in ("env", None) or str(own).startswith("env"):
            continue
        P = pr[3].reshape(-1, 3)                 # bounding-box centre: robust when a prop gains a small part
        a = acc.setdefault(own, [np.full(3, np.inf), np.full(3, -np.inf)])
        a[0] = np.minimum(a[0], P.min(0))
        a[1] = np.maximum(a[1], P.max(0))
    for own, (lo, hi) in acc.items():
        out[("prop", own)] = (lo + hi) / 2
    return out


def _env_boxes(sc, figs):
    """Solid boxes of the set (not figures, not floor slabs): (Minv 3x4, half sizes) for a point-inside test."""
    import r3d2
    B = []
    for pr in sc.prims:
        if pr[0] != r3d2.TYPES["box"] or pr[8] in figs or pr[7] == 0:
            continue
        hx, hy, hz = pr[1][0] / 2, pr[1][1] / 2, pr[1][2] / 2
        if hy < 0.3 or min(hx, hz) < 0.15:     # floor slabs, decals, thin trims: not solid obstacles
            continue
        B.append((pr[2], np.array([hx, hy, hz]), pr[8]))
    return B


_G = np.array([(x, y, z) for x in (-0.85, 0.0, 0.85) for y in (0.1, 0.5, 0.9) for z in (-0.8, 0.0, 0.8)])


def _vol(o):
    """Solid volumes of a figure (V2, 20.12.): torso box (Tm local x +-1.95, y 0..3.2, z +-0.95) and head cylinder."""
    if "Tm" not in o:
        return None
    Tm = np.asarray(o["Tm"], float)
    Hm = np.asarray(o.get("Hm", Tm), float)
    tor = (Tm[:3, :3] @ (_G * np.array([1.95, 3.2, 0.95]) + np.array([0, 0, 0])).T).T + Tm[:3, 3]
    hc = (Hm @ np.array([0, 0, 0, 1.0]))[:3]
    hr = 1.22 * float(np.linalg.norm(Hm[:3, 0]))
    return dict(Ti=np.linalg.inv(Tm), tor=tor, hc=hc, hr=hr, hh=0.85 * float(np.linalg.norm(Hm[:3, 1])))


def _in_torso(V, P):
    q = (V["Ti"][:3, :3] @ P.T).T + V["Ti"][:3, 3]
    return np.any((np.abs(q[:, 0]) < 1.95 * 0.92) & (q[:, 1] > 0.15) & (q[:, 1] < 3.2 * 0.95) & (np.abs(q[:, 2]) < 0.95 * 0.9))


def _vols_hit(A, B):
    """Torso-torso, head-head (cylinders, 0.15 tolerance) or a head inside the other torso."""
    if _in_torso(B, A["tor"]) or _in_torso(A, B["tor"]):
        return True
    d = A["hc"] - B["hc"]
    if math.hypot(d[0], d[2]) < A["hr"] + B["hr"] - 0.3 and abs(d[1]) < A["hh"] + B["hh"] - 0.15:
        return True
    for X, Y in ((A, B), (B, A)):
        ring = X["hc"] + np.array([[X["hr"] * 0.8 * math.cos(a), 0.0, X["hr"] * 0.8 * math.sin(a)] for a in np.linspace(0, 6.28, 8, False)])
        if _in_torso(Y, ring):
            return True
    return False


def _body_points(o):
    pts = {}
    for k in ("head", "hand_r", "hand_l"):
        if k in o:
            pts[k] = np.asarray(o[k], float)
    if "Tm" in o:
        pts["torso"] = (o["Tm"] @ np.array([0, 1.6, 0, 1.0]))[:3]
        pts["hips"] = (o["Tm"] @ np.array([0, -0.6, 0, 1.0]))[:3]
    return pts


def check_shot(shot, name, speed=SPEED):
    n = max(1, int(round(shot.dur * FPS)))
    ok = getattr(shot, "continuity_ok", set())
    solids = getattr(shot, "solids", [])
    rows, prev = [], None
    cuts = set()
    try:                                       # hard camera cuts (blend 0): a state change there is an EDIT, not a teleport
        C = shot.CAM
        cuts = {int(round(sg.t0 * FPS)) for sg in C.segs if sg.t0 > 0 and sg.blend == 0}
    except Exception:
        pass
    for f in range(n):
        t = f / FPS
        sc, info = shot.scene(t)
        cur = _centres(sc, info)
        if prev is not None:
            for k in set(prev) | set(cur):
                kind = None
                if k in cur and k not in prev:
                    kind = "POP-IN"
                elif k in prev and k not in cur:
                    kind = "POP-OUT"
                else:
                    v = np.linalg.norm(cur[k] - prev[k]) * FPS
                    if v > (speed if k[0] == "fig" else SPEED_PROP):
                        kind = f"TELEPORT {v:.0f} u/s"
                if kind:
                    if (k[1], kind.split()[0]) in ok:
                        sev = "INFO"
                    elif f in cuts:
                        sev, kind = "CUT", kind + " @cut"
                    else:
                        sev = "HIGH" if k[0] == "fig" else "MID"
                    rows.append((name, f, t, k[0], k[1], kind, sev))
        figs = set(info.keys())
        if f % 3 == 0:                          # 10 Hz is enough for interpenetration (it lasts many frames when real)
            boxes = _env_boxes(sc, figs)
            for fn, v in info.items():
                for part, p in _body_points(v[0]).items():
                    ph = np.append(p, 1.0)
                    for Mi, h, own in boxes:
                        q = Mi @ ph
                        if np.all(np.abs(q) < h - 0.05):
                            ev = f"IN-SET {part}>{own}"
                            sev = "INFO" if (fn, "IN-SET") in ok else "HIGH"
                            rows.append((name, f, t, "fig", fn, ev, sev))
                            break
            V = {fn: _vol(v[0]) for fn, v in info.items()}
            names = [n_ for n_ in V if V[n_] is not None]
            for i, a_ in enumerate(names):
                for b_ in names[i + 1:]:
                    if _vols_hit(V[a_], V[b_]):
                        sev = "INFO" if (f"{a_}|{b_}", "BODY") in ok or (f"{b_}|{a_}", "BODY") in ok else "HIGH"
                        rows.append((name, f, t, "fig", f"{a_}|{b_}", "BODY-OVERLAP", sev))
        for s in solids:
            x0, z0, x1, z1, yt = s
            for fn, v in info.items():
                o = v[0]
                for part in ("head", "hand_r", "hand_l"):
                    p = o.get(part)
                    if p is not None and x0 < p[0] < x1 and z0 < p[2] < z1 and p[1] < yt:
                        rows.append((name, f, t, "fig", fn, f"INTERSECT {part}", "HIGH"))
        prev = cur
    return rows


def report(rows):
    lines = [f"{'shot':6} {'frame':>5} {'t':>6}  {'object':22} {'event':24} severity"]
    for name, f, t, kind, own, ev, sev in rows:
        lines.append(f"{name:6} {f:5d} {t:6.2f}  {kind + ':' + str(own):22} {ev:24} {sev}")
    hi = sum(r[6] == "HIGH" for r in rows)
    mid = sum(r[6] == "MID" for r in rows)
    lines.append(f"continuity: {hi} HIGH, {mid} MID, {sum(r[6] == 'CUT' for r in rows)} at cuts (review), "
                 f"{sum(r[6] == 'INFO' for r in rows)} INFO (declared)")
    return "\n".join(lines)
