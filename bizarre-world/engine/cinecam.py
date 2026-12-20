"""Adaptive Continuous Cinematic Camera (System 2, 18.12.2026).

A camera is a list of segments. Each segment has a MODE, a subject (a point or fn(t) -> world point, usually a head or
the midpoint of two heads) and a few parameters. Between segments the camera either cuts or blends (eased, no jump in
position, aim or lens). Every mode keeps its rotation inside the rate band of its dramatic job:

    mode                rotation (deg/s)   use
    ESTABLISHING        0 - 3              world first, slow drift / descent
    SLOW_ORBIT          2 - 5              narration over action
    MICRO_DRIFT         0.5 - 2            dialogue, listening, small breathing camera
    DYNAMIC_TRACKING    follows subject    walks / runs, lateral dolly with lead room, damped (no shake)
    EMOTIONAL_PUSH_IN   0 - 0.5            slow dolly toward the face (feelings land)
    EMOTIONAL_LOCK      0 - 0.5            nearly still; the actor does the work
    COMEDIC_PUNCH_IN    0 (lens snap)      fast zoom with a small overshoot, then hold
    DRAMATIC_REVEAL     8 - 15 briefly     fast arc/crane that eases into a hold
    STATIC              0                  key moments

choose(kind) maps the beat type (narration, dialogue, reveal, emotion, key, comedy, action, establish) to a mode and rate.
Framing: `frame` = share of the frame height the subject height should fill (default 0.70, a guide - the director may
override it per segment). Collision: boxes the camera may not enter and a floor it may not go below.
qc(cam, t0, t1) measures orbit / pan rate, lens change, jerk and direction reversals per segment."""
import math

import numpy as np

FPS = 30
MODES = {
    "ESTABLISHING": (0.0, 3.0), "SLOW_ORBIT": (2.0, 5.0), "MICRO_DRIFT": (0.0, 2.0), "DYNAMIC_TRACKING": (0.0, 12.0),
    "EMOTIONAL_PUSH_IN": (0.0, 0.5), "EMOTIONAL_LOCK": (0.0, 0.5), "COMEDIC_PUNCH_IN": (0.0, 1.0),
    "DRAMATIC_REVEAL": (0.0, 15.0), "STATIC": (0.0, 0.05),
}
BEATS = {                                   # beat type -> (mode, default orbit rate deg/s)
    "establish": ("ESTABLISHING", 1.5), "narration": ("SLOW_ORBIT", 3.0), "dialogue": ("MICRO_DRIFT", 1.0),
    "reveal": ("DRAMATIC_REVEAL", 11.0), "emotion": ("EMOTIONAL_PUSH_IN", 0.3), "key": ("STATIC", 0.0),
    "comedy": ("COMEDIC_PUNCH_IN", 0.0), "action": ("DYNAMIC_TRACKING", 0.0), "listen": ("EMOTIONAL_LOCK", 0.2),
}


def choose(kind, moving=False):
    """Adaptive mode choice from the beat: a moving subject always gets tracking unless the beat is emotional / key."""
    mode, rate = BEATS.get(kind, ("MICRO_DRIFT", 1.0))
    if moving and kind not in ("emotion", "key", "comedy", "listen"):
        mode, rate = "DYNAMIC_TRACKING", 0.0
    return mode, rate


def ss(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (u * 6 - 15) + 10)


def _n(t, seed, rate):
    """Smooth value noise (-1..1), quintic, deterministic."""
    x = t * rate + seed * 17.31
    i = math.floor(x)
    f = x - i
    u = f * f * f * (f * (f * 6 - 15) + 10)

    def h(k):
        return ((math.sin(k * 12.9898 + seed * 78.233) * 43758.5453) % 1.0) * 2 - 1
    return h(i) + (h(i + 1) - h(i)) * u


def _pt(x, t):
    return np.asarray(x(t) if callable(x) else x, float)


def dist_for(height, fov, frame=0.70):
    """Camera distance so that `height` fills `frame` of the vertical frame at this vertical fov."""
    return height / (frame * 2.0 * math.tan(math.radians(fov) / 2.0))


def smooth_track(fn, t, lag=0.35, lead=0.0, n=9):
    """Stateless critically damped follow: weighted average of the past (exponential kernel) plus look-ahead."""
    ws, acc = 0.0, np.zeros(3)
    for i in range(n):
        dt = lag * 2.2 * i / (n - 1)
        w = math.exp(-dt / max(1e-3, lag))
        acc += w * _pt(fn, t - dt)
        ws += w
    p = acc / ws
    if lead:
        p = p + (_pt(fn, t + lead) - _pt(fn, t)) * 0.6
    return p


class Seg:
    def __init__(self, mode, t0, t1, subject, height=12.0, frame=0.70, fov=40.0, azim=0.0, elev=8.0, rate=None,
                 dist=None, side=0.0, blend=0.0, seed=1, **kw):
        """azim: camera bearing around the subject in deg (0 = camera on +z looking at -z); elev: camera height angle.
        rate: orbit deg/s (signed); dist: overrides the framing distance; side: lateral offset of the aim (thirds);
        blend: seconds to blend in from the previous segment (0 = hard cut)."""
        lo, hi = MODES[mode]
        if rate is None:
            rate = {"SLOW_ORBIT": 3.0, "MICRO_DRIFT": 0.8, "ESTABLISHING": 1.5, "DRAMATIC_REVEAL": 11.0}.get(mode, 0.0)
        if mode != "DYNAMIC_TRACKING":
            rate = math.copysign(min(hi, max(lo, abs(rate))), rate if rate else 1.0) if rate else 0.0
        self.mode, self.t0, self.t1, self.subject = mode, t0, t1, subject
        self.height, self.frame, self.fov, self.azim, self.elev, self.rate = height, frame, fov, azim, elev, rate
        self.dist, self.side, self.blend, self.seed, self.kw = dist, side, blend, seed, kw

    # ---- one mode = one function of local time u (s) -> (pos, tgt, fov)
    def at(self, t):
        u = t - self.t0
        D = self.t1 - self.t0
        m, kw = self.mode, self.kw
        fov = self.fov
        subj = _pt(self.subject, t)
        az, el = self.azim, self.elev
        d = self.dist or dist_for(self.height, fov, self.frame)
        aim_up = kw.get("aim_up", 0.0)
        aim_shift = np.zeros(3)
        if m == "ESTABLISHING":
            az += self.rate * u
            el += kw.get("descend", -4.0) * ss(u / D)
        elif m == "SLOW_ORBIT":
            # the angular speed eases in and out, so the orbit starts and ends soft (no monotone spin)
            az = self.azim + self.rate * _eased_time(u, D, kw.get("ease", 0.6))
        elif m == "MICRO_DRIFT":
            az += self.rate * _eased_time(u, D, 0.5) + 0.6 * _n(t, self.seed, 0.18)
            el += 0.5 * _n(t, self.seed + 3, 0.15)
            d *= 1.0 + 0.012 * _n(t, self.seed + 5, 0.12)
        elif m == "DYNAMIC_TRACKING":
            lag, lead = kw.get("lag", 0.30), kw.get("lead", 0.35)
            subj = smooth_track(self.subject, t, lag, lead)
            # the bearing stays fixed in the world: a lateral dolly that travels with the subject
            az += self.rate * u
        elif m == "EMOTIONAL_PUSH_IN":
            d *= 1.0 - kw.get("push", 0.30) * ss(u / D)
            fov = fov - kw.get("lens", 0.0) * ss(u / D)
            az += self.rate * u
        elif m == "EMOTIONAL_LOCK":
            d *= 1.0 + 0.004 * _n(t, self.seed + 7, 0.1)
            az += self.rate * _eased_time(u, D, 0.6)
        elif m == "COMEDIC_PUNCH_IN":
            ts, dur = kw.get("snap_at", 0.0), kw.get("snap", 0.14)
            v = (u - ts) / dur
            k = ss(v)
            over = 0.09 * math.exp(-((v - 1.35) / 0.45) ** 2) if v > 0.6 else 0.0   # small overshoot, then settle
            fov = fov * (1 - (1 - kw.get("zoom", 0.62)) * (k + over))
            if kw.get("focus") is not None:                    # the camera stays put, only the aim swings to the gag
                aim_shift = (np.asarray(kw["focus"], float) - subj) * min(1.0, k + over)
        elif m == "DRAMATIC_REVEAL":
            # arcs INTO the final framing (azim / elev are where it lands), fast then eased into a hold
            mv = kw.get("move", min(D, 1.0))
            k = ss(u / max(1e-3, mv))
            sweep = self.rate * mv / 1.875                     # peak speed of the quintic ease = rate
            az -= sweep * (1 - k)
            el -= kw.get("rise", 6.0) * (1 - k)
            d *= 1.0 + kw.get("pull", 0.15) * (k - 1)
            if kw.get("from_aim") is not None:                 # the aim swings from the foreground figure to the reveal
                ka = ss(u / max(1e-3, kw.get("swing", mv)))
                aim_shift = (_pt(kw["from_aim"], t) - subj) * (1 - ka)
        elif m == "STATIC":
            pass
        a, e = math.radians(az), math.radians(el)
        tgt = subj + np.array([0.0, aim_up, 0.0])
        right = np.array([math.cos(a), 0.0, -math.sin(a)])
        tgt = tgt + right * self.side
        pos = tgt + d * np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
        return pos, tgt + aim_shift, fov


def _eased_time(u, D, ease):
    """Integral of an angular speed that ramps 0 -> 1 over `ease` s at both ends (so orbit starts/ends gently)."""
    e = max(1e-3, min(ease, D / 2))

    def ramp_int(x):                          # integral of smoothstep-like ramp (1-cos)/2 over [0, x], x <= e
        return 0.5 * (x - e / math.pi * math.sin(math.pi * x / e))
    if u <= 0:
        return 0.0
    if u < e:
        return ramp_int(u)
    if u < D - e:
        return ramp_int(e) + (u - e)
    if u < D:
        return ramp_int(e) + (D - 2 * e) + (ramp_int(e) - ramp_int(D - u))
    return 2 * ramp_int(e) + (D - 2 * e)


class CineCam:
    """cam(t) -> (pos, tgt, fov). boxes: list of (xmin, xmax, ymin, ymax, zmin, zmax) the camera must stay out of;
    floor: lowest camera y."""

    def __init__(self, segs, boxes=(), floor=None, margin=0.8):
        self.segs = sorted(segs, key=lambda s: s.t0)
        self.boxes, self.floor, self.margin = list(boxes), floor, margin

    def seg_at(self, t):
        cur = self.segs[0]
        for s in self.segs:
            if t >= s.t0:
                cur = s
        return cur

    def raw(self, t):
        i = self.segs.index(self.seg_at(t))
        s = self.segs[i]
        pos, tgt, fov = s.at(t)
        if s.blend > 0 and i > 0 and t < s.t0 + s.blend:
            p0, t0, f0 = self.segs[i - 1].at(t)          # the previous move keeps running while we blend away from it
            w = ss((t - s.t0) / s.blend)
            pos, tgt, fov = p0 + (pos - p0) * w, t0 + (tgt - t0) * w, f0 + (fov - f0) * w
        return pos, tgt, fov

    def collide(self, pos, tgt):
        pos = np.array(pos, float)
        for (x0, x1, y0, y1, z0, z1) in self.boxes:
            m = self.margin
            if x0 - m < pos[0] < x1 + m and y0 - m < pos[1] < y1 + m and z0 - m < pos[2] < z1 + m:
                # push out along the axis with the smallest way out (never through the set)
                outs = [(pos[0] - (x0 - m), 0, x0 - m), ((x1 + m) - pos[0], 0, x1 + m), ((y1 + m) - pos[1], 1, y1 + m),
                        (pos[2] - (z0 - m), 2, z0 - m), ((z1 + m) - pos[2], 2, z1 + m)]
                _, ax, v = min(outs)
                pos[ax] = v
        if self.floor is not None:
            pos[1] = max(pos[1], self.floor)
        return pos

    def __call__(self, t):
        pos, tgt, fov = self.raw(t)
        return self.collide(pos, tgt), np.asarray(tgt, float), fov


# ---------------------------------------------------------------- composition (18.12.2026 r3)
def _basis(azim, elev):
    a, e = math.radians(azim), math.radians(elev)
    fwd = -np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    right = np.array([math.cos(a), 0.0, -math.sin(a)])
    up = np.cross(right, fwd)
    return right, up / np.linalg.norm(up), fwd


def compose(items, fov=40.0, azim=0.0, elev=8.0, fill=0.82, gaze=0.0, top=0.10, anchor=0.42, face_max=0.62,
            feet=True, aspect=9 / 16):
    """Frame the whole ACTION, not one figure. items: list of (point, kind) with kind
        "face"  - must stay readable: above `face_max` of the frame height (the subtitle zone is below),
        "body"  - head top / hands of a relevant figure (inside the frame),
        "feet"  - only kept in frame when feet=True (cut them for emotion / dialogue: no wasted street),
        "prop"  - a relevant object (inside the frame).
    The frame is the smallest one holding every item at `fill` (vertical) / 0.9*fill (horizontal); the content centre sits
    at `anchor` of the frame height from the top, never with less than `top` headroom, faces never below `face_max`;
    lead room: `gaze` (-1..1) * 12 % of the frame width; NEGATIVE gaze = free space on camera-right (subject looks right). In 9:16 a wide row of figures forces a
    wide frame full of floor - stage them in depth instead (a guide for the director, not a law).
    Returns (target, dist) for Seg(subject=target, dist=dist)."""
    right, up, fwd = _basis(azim, elev)
    P = [(np.asarray(p, float), k) for p, k in items if feet or k != "feet"]
    xs = np.array([p @ right for p, _ in P])
    ys = np.array([p @ up for p, _ in P])
    zs = np.array([p @ fwd for p, _ in P])
    faces = [p @ up for p, k in P if k == "face"]
    y1, y0 = ys.max(), ys.min()
    Hf = max((y1 - y0) / fill, (xs.max() - xs.min()) / (0.9 * fill * aspect), 1e-3)
    if faces:
        Hf = max(Hf, (y1 - min(faces)) / max(0.1, face_max - top))
    ftop = (y1 + y0) / 2 + anchor * Hf                      # frame top with the content centre at `anchor`
    ftop = max(ftop, y1 + top * Hf)                         # headroom
    if faces:
        ftop = min(ftop, min(faces) + face_max * Hf)        # faces out of the subtitle zone
    ftop = max(ftop, y1 + 0.02 * Hf)
    cy = ftop - Hf / 2
    cx = (xs.max() + xs.min()) / 2 - gaze * 0.12 * Hf * aspect
    tgt = right * cx + up * cy + fwd * zs.mean()
    return tgt, Hf / (2.0 * math.tan(math.radians(fov) / 2.0))


def figure_items(x, z, y0, height=10.0, reach=3.2, face=True):
    """The usual items of a standing figure at (x, y0, z): head top, face, both hands' reach, feet."""
    it = [((x, y0 + height, z), "body"), ((x - reach, y0 + height * 0.45, z), "body"),
          ((x + reach, y0 + height * 0.45, z), "body"), ((x, y0, z), "feet")]
    if face:
        it.append(((x, y0 + height * 0.74, z), "face"))       # mouth ~7.4 of 10.0 (measured)
    return it


# ---------------------------------------------------------------- QC
def qc(cam, t0, t1, fps=FPS, cuts=()):
    """Per segment: max orbit rate (bearing of the camera around its aim point), max pan rate (view direction), max lens
    change (deg/s), direction reversals of the orbit within 0.5 s, max jerk of the camera path. Cuts are skipped."""
    ts = np.arange(t0, t1, 1.0 / fps)
    P, T, F = [], [], []
    for t in ts:
        p, g, f = cam(t)
        P.append(p)
        T.append(g)
        F.append(f)
    P, T, F = np.array(P), np.array(T), np.array(F)
    segs0 = cam.segs if hasattr(cam, "segs") else []
    if segs0:                                     # orbit = bearing around the segment's subject (an aim swing is a pan)
        S = np.array([_pt(cam.seg_at(t).subject, t) for t in ts])
        rel = P - S
    else:
        rel = P - T
    bear = np.degrees(np.unwrap(np.arctan2(rel[:, 0], rel[:, 2])))
    vd = (T - P) / np.linalg.norm(T - P, axis=1, keepdims=True)
    pan = np.degrees(np.arccos(np.clip(np.sum(vd[1:] * vd[:-1], 1), -1, 1))) * fps
    orb = np.diff(bear) * fps
    lens = np.diff(F) * fps
    acc = np.diff(P, 2, axis=0) * fps * fps
    jerk = np.linalg.norm(np.diff(acc, axis=0), axis=1) * fps
    segs = cam.segs if hasattr(cam, "segs") else []
    cut_at = set(round(s.t0 * fps) for s in segs if s.blend == 0) | set(round(c * fps) for c in cuts)
    out = []
    for s in segs or [None]:
        a, b = (s.t0, s.t1) if s else (t0, t1)
        snap = (a + s.kw.get("snap_at", 0.0) - 1.5 / fps, a + s.kw.get("snap_at", 0.0) + 3.4 * s.kw.get("snap", 0.14)) \
            if s and s.mode == "COMEDIC_PUNCH_IN" else (-1, -1)          # the snap itself is the gag: measured apart
        idx = [i for i in range(len(orb)) if a <= ts[i] < b - 1.0 / fps and not snap[0] <= ts[i] <= snap[1]
               and all(abs(i + 1 - c) > 1 and abs(i - c) > 1 for c in cut_at)]
        if not idx:
            continue
        o = orb[idx]
        # a reversal = the orbit turns round less than 0.5 s after it last changed direction (a tracking camera that
        # lags at the start of a walk and catches up at its end is not a reversal)
        sign = np.sign(np.where(np.abs(o) > 0.3, o, 0))
        rev, last, since = 0, 0, 99.0
        for i, sg in enumerate(sign):
            since += 1.0 / fps
            if sg and last and sg != last:
                if since < 0.5:
                    rev += 1
                since = 0.0
            if sg:
                last = sg
        jj = [jerk[i] for i in idx if i < len(jerk)]
        lo, hi = MODES[s.mode] if s else (0, 99)
        k = segs.index(s) if s in segs else -1
        if s and s.blend > 0 and k > 0:                  # while blending in, the previous move's band still applies
            bl = [j for j, i in enumerate(idx) if ts[i] < s.t0 + s.blend]
            if bl:
                hi_prev = MODES[segs[k - 1].mode][1]
                o = np.array([min(abs(v), hi) if j in bl and abs(v) <= max(hi, hi_prev) + 0.3 else v for j, v in enumerate(o)])
        out.append(dict(mode=s.mode if s else "-", t=(round(a, 2), round(b, 2)), orbit_max=round(float(np.max(np.abs(o))), 2),
                        pan_max=round(float(np.max(pan[idx])), 2), lens_max=round(float(np.max(np.abs(lens[idx]))), 1),
                        reversals=rev, jerk_p95=round(float(np.percentile(jj, 95)) if jj else 0.0, 1),
                        band=(lo, hi), ok=bool(np.max(np.abs(o)) <= hi + 0.3 and rev == 0)))
    return out
