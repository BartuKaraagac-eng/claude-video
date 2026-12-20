"""Episode framework: animation helpers, path walking, time stop, props, effects, shot base class, QC hooks.

Conventions (see CINEMATIC_MASTER.md):
  * pose "lean" > 0 tilts BACK, < 0 tilts FORWARD  -> always use FWD(deg) for forward tilt.
  * yaw 0 faces +z; yaw = atan2(dx, dz).
  * Only real minifig joints (hips, shoulder pitch, wrists, neck yaw) + whole-figure x/y/z/yaw/lean/roll.
"""
import math
import os
import sys
import copy
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import mfig                                                     # noqa: E402
from mfig import build, pose, gait_pose, ease, lerp, Fig        # noqa: E402,F401
from r3d2 import Scene, Cam, Light, render, Mt, My, Mx, Mz, Ms, W, H, MAT_PLASTIC, MAT_MATTE, MAT_GLASS  # noqa: E402,F401
import cine                                                     # noqa: E402

FPS = 30

# walking style for the whole episode (tuned and QC'd in the look test / sprint work)
mfig.WALK_ROLL = 6.5
mfig.WALK_ARM = 1.55
mfig.WALK_TWIST = 0.42
mfig.WALK_LIFT = 0.65
mfig.WALK_ROCK_IN = 0.18
mfig.WALK_SWING_POW = 2.0
mfig.SWING_LIFT_POW = 0.35


def ROLL_LIFT_RIGHT(deg):
    """Side tilt that lifts the figure's RIGHT foot (roll > 0 lifts the LEFT foot in this rig)."""
    return -deg


def FWD(deg):
    """Forward tilt in degrees -> pose 'lean' value (lean > 0 is BACKWARD in this rig)."""
    return -deg


# ================================================================ curves
def key(t, ks):
    """Monotone cubic (PCHIP) through keys (t, v); flat at the ends, velocity carries through inner keys."""
    if t <= ks[0][0]:
        return ks[0][1]
    if t >= ks[-1][0]:
        return ks[-1][1]
    n = len(ks)
    ts = [k[0] for k in ks]
    vs = [k[1] for k in ks]
    sl = [(vs[i + 1] - vs[i]) / max(1e-6, ts[i + 1] - ts[i]) for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if sl[i - 1] * sl[i] > 0:
            h0, h1 = ts[i] - ts[i - 1], ts[i + 1] - ts[i]
            w1, w2 = 2 * h1 + h0, h1 + 2 * h0
            m[i] = (w1 + w2) / (w1 / sl[i - 1] + w2 / sl[i])
    i = max(j for j in range(n - 1) if ts[j] <= t)
    h = max(1e-6, ts[i + 1] - ts[i])
    u = (t - ts[i]) / h
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return h00 * vs[i] + h10 * h * m[i] + h01 * vs[i + 1] + h11 * h * m[i + 1]


def keyv(t, ks):
    """key() for tuples/vectors: ks = [(t, (a, b, c)), ...]."""
    dim = len(ks[0][1])
    return tuple(key(t, [(k[0], k[1][i]) for k in ks]) for i in range(dim))


def spring(d, amp, f=2.2, z=4.5):
    if d <= 0:
        return 0.0
    return amp * math.exp(-z * d) * math.sin(2 * math.pi * f * d)


def clamp01(x):
    return min(1.0, max(0.0, x))


def trap(t, T, D, ta=0.45, td=0.55):
    """Distance along a move of length D in time T with ease-in ta and ease-out td (trapezoid speed)."""
    if D <= 0 or T <= 0:
        return 0.0
    ta, td = min(ta, T * 0.45), min(td, T * 0.45)
    v = D / (T - 0.5 * ta - 0.5 * td)
    if t <= 0:
        return 0.0
    if t < ta:
        return 0.5 * v * t * t / ta
    if t < T - td:
        return 0.5 * v * ta + v * (t - ta)
    if t < T:
        r = T - t
        return D - 0.5 * v * r * r / td
    return D


# ================================================================ path walking (distance driven: no foot sliding)
SMOOTH = dict(ra=(0.07, 0.0), la=(0.07, 0.0), rh=(0.07, 0.0), lh=(0.07, 0.0), twist=(0.07, 0.0),
              roll=(0.05, 0.04), rlift=(0.03, 0.02), llift=(0.03, 0.02))


def _catmull(pts, n=24):
    P = [np.array(p, float) for p in pts]
    if len(P) == 2:
        return np.array([P[0] + (P[1] - P[0]) * u for u in np.linspace(0, 1, n * 2)])
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for u in np.linspace(0, 1, n, endpoint=False):
            u2, u3 = u * u, u * u * u
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3))
    out.append(P[-2])
    return np.array(out)


class Walker:
    """Walks a figure along a smooth path through waypoints [(x, z), ...].

    t0: start time; speed: cruise speed (studs*2/s units); the distance is snapped to whole strides so the
    figure starts and stops with both feet together. short=True: short-legged figure (waddle, by design)."""

    def __init__(self, path, t0=0.0, speed=6.0, y=0.0, stride=2.2, short=False, ta=0.45, td=0.55, yaw_end=None, floor_fn=None):
        self.floor_fn = floor_fn
        self.pts = _catmull(path)
        seg = np.linalg.norm(np.diff(self.pts, axis=0), axis=1)
        self.cum = np.concatenate([[0.0], np.cumsum(seg)])
        self.L = float(self.cum[-1])
        self.short = short
        if short:
            self.S = 1.2
            self.D = self.L
        else:
            n = max(1, round(self.L / stride))
            self.S = self.L / n                      # whole strides -> feet together at both ends
            self.D = self.L
        self.t0, self.y, self.speed = t0, y, speed
        self.T = self.D / speed + 0.5 * (ta + td)
        self.ta, self.td = ta, td
        self.yaw_end = yaw_end

    @property
    def t1(self):
        return self.t0 + self.T

    def dist(self, t):
        return trap(t - self.t0, self.T, self.D, self.ta, self.td)

    def at(self, d):
        d = min(max(d, 0.0), self.L)
        x = float(np.interp(d, self.cum, self.pts[:, 0]))
        z = float(np.interp(d, self.cum, self.pts[:, 1]))
        a, b = max(0.0, d - 0.6), min(self.L, d + 0.6)
        if b - a < 1e-6:
            a, b = max(0.0, self.L - 1.2), self.L
        dx = float(np.interp(b, self.cum, self.pts[:, 0]) - np.interp(a, self.cum, self.pts[:, 0]))
        dz = float(np.interp(b, self.cum, self.pts[:, 1]) - np.interp(a, self.cum, self.pts[:, 1]))
        return x, z, math.degrees(math.atan2(dx, dz))

    def floor_y(self, d):
        """Surface height under the figure; curbs/steps are ramped over ~0.8 units (no pop, no floating)."""
        if self.floor_fn is None:
            return self.y
        ys = []
        for o in np.linspace(-0.4, 0.4, 9):
            x, z, _ = self.at(min(max(d + o, 0.0), self.L))
            ys.append(self.floor_fn(x, z))
        return float(np.mean(ys))

    def _raw(self, t, face="smile"):
        d = self.dist(t)
        x, z, yaw = self.at(d)
        if self.floor_fn is not None:
            self.y = self.floor_y(d)
        if self.short:
            p = gait_pose(d, self.S, face=face, short=True, x=x, z=z, yaw=yaw, t=t)
            moving = 0.0 < d < self.D
            k = ease(clamp01(min(d, self.D - d) / 0.6)) if moving else 0.0
            for q in ("roll", "ra", "la"):
                p[q] *= k
            p["y"] = self.y + p["y"] * k
            p["airborne"] = p["y"] > self.y + 0.02          # the little hop of the short-legged waddle (by design)
            return d, p
        S = self.S
        p = gait_pose(d + S / 2, S, face=face, x=x, y=self.y, z=z, yaw=yaw, t=t, lo=S / 2, hi=self.D + S / 2)
        kin = ease(clamp01(d / S)) * ease(clamp01((self.D - d) / S))
        ph = 2 * math.pi * d / S
        # slight eager forward lean while walking (replaces the gait's built-in backward lean)
        p["lean"] = FWD(2.5 * kin + 1.0 * kin * (0.5 + 0.5 * math.cos(ph)))
        p["roll"] *= kin
        p["hy"] = -0.9 * p["twist"]
        sw = math.sin(ph / 2 - 0.5)
        p["rh"], p["lh"] = 18 * sw * kin, -18 * sw * kin
        return d, p

    def pose(self, t, face="smile"):
        d, p = self._raw(t, face)
        if not self.short:
            cache = {}
            for k_, (sig, lead) in SMOOTH.items():
                offs = np.round(np.linspace(-2.5 * sig, 2.5 * sig, 9) + lead, 4)
                w = np.exp(-0.5 * ((offs - lead) / sig) ** 2)
                acc = 0.0
                for wi, o in zip(w, offs):
                    if o not in cache:
                        cache[o] = self._raw(t + o, face)[1]
                    acc += wi * cache[o][k_]
                p[k_] = float(acc / w.sum())
        if self.yaw_end is not None and t > self.t1:
            p["yaw"] = self.yaw_end
        return p

    def contacts(self):
        """Heel strikes (shot-local times) for footstep sounds."""
        out, prev = [], None
        for i in range(int(self.T * 500) + 2):
            t = self.t0 + i / 500
            d = self.dist(t)
            k = math.floor((d + (0 if self.short else self.S / 2)) / self.S)
            if prev is not None and k != prev:
                out.append(t)
            prev = k
        if not self.short and out:
            out.append(self.t1 - 0.08)            # closing half step
        return out


class Runner(Walker):
    """Sprint along a path (port of the QC'd sprint V4 cycle): explosive start, stride grows with speed,
    soft touchdowns (|sin|^1.5 bounce), upper body forward, legs compensated in the hip, arms pump."""

    def __init__(self, path, t0=0.0, speed=11.0, y=0.0, tau=0.28, stride=2.7, stride_min=1.1, hop=0.55, fwd=12.0, ph0=0.4 * math.pi):
        super().__init__(path, t0, speed, y)
        self.V, self.tau, self.Smax, self.Smin, self.hop, self.fwd, self.ph0 = speed, tau, stride, stride_min, hop, fwd, ph0
        ts = np.linspace(0, 6.0, 3001)
        v = speed * (1 - np.exp(-ts / tau))
        st = stride_min + (stride - stride_min) * np.minimum(1, v / speed) ** 0.7
        dt = ts[1] - ts[0]
        self._ts = ts
        self._v = v
        self._d = np.concatenate([[0.0], np.cumsum((v[1:] + v[:-1]) / 2 * dt)])
        rate = math.pi * v / st
        self._ph = ph0 + np.concatenate([[0.0], np.cumsum((rate[1:] + rate[:-1]) / 2 * dt)])

    def dist(self, t):
        return float(np.interp(t - self.t0, self._ts, self._d)) if t > self.t0 else 0.0

    def pose(self, t, face="determined", hold_arm=None):
        u = t - self.t0
        d = min(self.dist(t), self.L)
        x, z, yaw = self.at(d)
        p = pose(x=x, y=self.y, z=z, yaw=yaw, t=t, face=face)
        if u <= 0:
            return p
        v = float(np.interp(u, self._ts, self._v))
        ph = float(np.interp(u, self._ts, self._ph))
        s = math.sin(ph)
        ramp = ease(clamp01(u / 0.25))
        k = min(1.0, (self.Smin + (self.Smax - self.Smin) * min(1, v / self.V) ** 0.7 - self.Smin) / (self.Smax - self.Smin))
        A = (22 + 30 * k) * ramp
        f = lerp(0.0, self.fwd + 1.5 * math.cos(2 * ph), ease(clamp01(u / 0.3)))
        comp = 0.7 * f
        p["rl"], p["ll"] = A * s + comp, -A * s + comp
        p["rlift"] = 0.35 * max(0.0, math.cos(ph)) * ramp
        p["llift"] = 0.35 * max(0.0, -math.cos(ph)) * ramp
        p["y"] = self.y + self.hop * min(1.0, v / self.V) ** 2 * ramp * abs(s) ** 1.5
        p["airborne"] = p["y"] > self.y + 0.03
        arm = 64 * (0.75 + 0.25 * k)
        p["ra"], p["la"] = -arm * s * ramp + 10, arm * s * ramp + 10
        if hold_arm == "r":
            p["ra"] = 0.45 * p["ra"] + 12
        elif hold_arm == "l":
            p["la"] = 0.45 * p["la"] + 12
        p["rh"], p["lh"] = 22 * math.cos(ph) * ramp, -22 * math.cos(ph) * ramp
        p["lean"] = FWD(f)
        p["roll"] = 2.5 * s * ramp
        p["twist"] = -12 * s * ramp
        p["hy"] = 10 * s * ramp
        return p

    def contacts(self):
        out, k = [], 1
        for i, tt in enumerate(self._ts):
            if self._ph[i] >= k * math.pi:
                out.append(self.t0 + float(tt)); k += 1
        return out


def blend_pose(pa, pb, w):
    out = dict(pb)
    for k in ("x", "y", "z", "yaw", "lean", "roll", "hy", "ra", "la", "rh", "lh", "rl", "ll", "rlift", "llift", "twist"):
        out[k] = pa[k] + (pb[k] - pa[k]) * w
    return out


def turn_in_place(t, t0, yaw0, yaw1, dur=0.5):
    """Turn on the spot with two small pivot steps. Returns (yaw, rl, ll, rlift, llift)."""
    u = clamp01((t - t0) / dur)
    dy = (yaw1 - yaw0 + 180.0) % 360.0 - 180.0          # shortest way round (never a full spin)
    yaw = yaw0 + dy * ease(u)
    q1, q2 = clamp01(u / 0.5), clamp01((u - 0.5) / 0.5)
    rl = 6 * math.sin(math.pi * q1) if u < 0.5 else 0.0
    ll = 6 * math.sin(math.pi * q2) if u >= 0.5 else 0.0
    return yaw, rl, ll, 0.25 * math.sin(math.pi * q1) if u < 0.5 else 0.0, 0.25 * math.sin(math.pi * q2) if u >= 0.5 else 0.0


def pivot_turn(t, t0, x0, z0, yaw0, yaw1, dur=0.6):
    """Turn on the spot WITHOUT foot sliding: first half pivots on the planted left foot while the right foot swings,
    second half pivots on the (now planted) right foot. The body centre drifts a little, the soles never slide.
    Returns (x, z, yaw, rl, ll, rlift, llift)."""
    dy = (yaw1 - yaw0 + 180.0) % 360.0 - 180.0
    u = clamp01((t - t0) / dur)
    FL, FR = (0.97, 0.3), (-0.97, 0.3)

    def foot(cx, cz, yaw, f):
        a = math.radians(yaw)
        c, s_ = math.cos(a), math.sin(a)
        return cx + f[0] * c + f[1] * s_, cz - f[0] * s_ + f[1] * c

    def centre(P, yaw, f):
        a = math.radians(yaw)
        c, s_ = math.cos(a), math.sin(a)
        return P[0] - (f[0] * c + f[1] * s_), P[1] - (-f[0] * s_ + f[1] * c)

    ym = yaw0 + dy * 0.5
    PL = foot(x0, z0, yaw0, FL)                      # planted during the first half
    cm = centre(PL, ym, FL)
    PR = foot(cm[0], cm[1], ym, FR)                  # where the right foot lands at mid-turn
    if u < 0.5:
        q = clamp01(u / 0.5)
        yaw = yaw0 + dy * 0.5 * ease(clamp01(q / 0.8))       # the swinging foot arrives, then sets down vertically
        x, z = centre(PL, yaw, FL)
        return x, z, yaw, 6 * math.sin(math.pi * q), 0.0, 0.25 * math.sin(math.pi * q), 0.0
    q = clamp01((u - 0.5) / 0.5)
    yaw = ym + dy * 0.5 * ease(clamp01(q / 0.8))
    x, z = centre(PR, yaw, FR)
    return x, z, yaw, 0.0, 6 * math.sin(math.pi * q), 0.0, 0.25 * math.sin(math.pi * q)


def idle(p, t, seed=0, amt=1.0):
    """Standing life: breathing, weight shift, tiny arm sway. Deterministic per seed."""
    ph = seed * 1.37
    p["roll"] += 0.9 * amt * math.sin(t * 1.6 + ph)
    p["lean"] += 0.5 * amt * math.sin(t * 2.1 + ph * 0.7)
    p["ra"] += 2.5 * amt * math.sin(t * 1.6 + ph + 0.5)
    p["la"] += 2.5 * amt * math.sin(t * 1.6 + ph + 2.0)
    return p


def hip_bend(p, deg):
    """Bow forward at the HIP JOINT by deg: torso tilts, legs counter-rotate (stay vertical), feet stay planted."""
    from mfig import LEG_L
    p["lean"] += FWD(deg)
    p["rl"] += deg
    p["ll"] += deg
    a = math.radians(p["yaw"])
    s = LEG_L * math.sin(math.radians(deg))
    p["x"] -= math.sin(a) * s
    p["z"] -= math.cos(a) * s
    return p


def talk(p, t, base="serious", open_face="grin", rate=7.0, amt=0.65, seed=0.0):
    """Mouth flaps between a closed and an open expression (dialogue / scolding)."""
    v = 0.5 + 0.5 * math.sin(t * rate + seed) * math.sin(t * rate * 0.53 + 1.1 + seed)
    p["face"], p["face2"], p["fw"] = base, open_face, amt * max(0.0, v)
    return p


def look_at_yaw(x, z, tx, tz):
    return math.degrees(math.atan2(tx - x, tz - z))


def clap(p, t, tc, base=0.0, wind=-22.0):
    """Minifig clap: anticipation, arms snap together in front (hands can't touch: shoulder width), small rebound.
    wind: anticipation angle (V5: seated at a table the wind-up goes UP, not down through the table top)."""
    a = key(t, [(tc - 0.4, base), (tc - 0.14, wind), (tc, 84), (tc + 0.07, 72), (tc + 0.35, 76), (tc + 0.75, base)])
    p["ra"] = p["la"] = a
    w = key(t, [(tc - 0.14, 0), (tc, 1), (tc + 0.35, 1), (tc + 0.75, 0)])
    p["rh"] = -35 * w
    p["lh"] = 35 * w
    p["lean"] += FWD(key(t, [(tc - 0.4, 0), (tc - 0.14, -2.5), (tc, 2.5), (tc + 0.3, 1.0), (tc + 0.75, 0)]))
    return p


# ================================================================ props (owner decides freeze colouring)
def P_ball(sc, M, owner, col=(232, 72, 52)):
    sc.add("sph", (), M @ Ms(1.05), col, 0.85, owner=owner)
    sc.add("sph", (), M @ Mt(0, 0, 0) @ Ms(1.07, 0.32, 1.07), (250, 250, 248), 0.85, owner=owner)


def P_cake(sc, M, owner, scale=1.0):
    """Slice of cake with cream top and a cherry (sits on M's origin)."""
    s = scale
    sc.add("box", (2.0 * s, 0.9 * s, 1.5 * s, 0.12), M @ Mt(0, 0.45 * s, 0), (196, 132, 80), 0.6, owner=owner)
    sc.add("box", (2.04 * s, 0.22 * s, 1.54 * s, 0.1), M @ Mt(0, 0.55 * s, 0), (250, 238, 226), 0.7, owner=owner)
    sc.add("box", (2.06 * s, 0.32 * s, 1.56 * s, 0.14), M @ Mt(0, 1.02 * s, 0), (252, 246, 240), 0.75, owner=owner)
    sc.add("sph", (), M @ Mt(0.2 * s, 1.35 * s, 0) @ Ms(0.32 * s), (210, 30, 40), 0.9, owner=owner)


def P_plate(sc, M, owner="env"):
    sc.add("cyl", (1.45, 1.25, 0.18, 28), M @ Mt(0, 0.09, 0), (248, 248, 246), 0.85, owner=owner)     # V5: smaller - stays on the table


def P_lunchbox(sc, M, owner, col=(46, 120, 214)):
    sc.add("box", (2.4, 1.6, 1.3, 0.22), M @ Mt(0, -0.95, 0), col, 0.85, owner=owner)
    sc.add("box", (2.46, 0.18, 1.36, 0.06), M @ Mt(0, -0.42, 0), (250, 220, 60), 0.85, owner=owner)
    sc.add("tube", (0.5, 0.36, 0.25, math.radians(0), math.radians(180), 12), M @ Mt(0, -0.1, 0) @ Mx(90), (40, 40, 44), 0.7, owner=owner)


def P_moneybag(sc, M, owner):
    b = sc.add("sph", (), M @ Mt(0, -1.2, 0) @ Ms(1.15, 1.2, 1.0), (214, 196, 150), 0.45, owner=owner, mat=MAT_MATTE)
    sc.add("cyl", (0.45, 0.6, 0.6, 14), M @ Mt(0, -0.15, 0), (190, 170, 126), 0.45, owner=owner, mat=MAT_MATTE)
    sc.add("cyl", (0.5, 0.5, 0.14, 14), M @ Mt(0, 0.05, 0), (160, 40, 40), 0.7, owner=owner)
    # "$" print on the sack (two bars + S approximated by a vertical bar and two hooks), facing +z of the hand frame
    for pts in ([(-0.06, -1.75), (0.06, -1.75), (0.06, -0.7), (-0.06, -0.7)],
                [(-0.4, -1.0), (0.4, -1.0), (0.4, -0.88), (-0.4, -0.88)], [(-0.4, -1.32), (0.4, -1.32), (0.4, -1.2), (-0.4, -1.2)],
                [(-0.4, -1.62), (0.4, -1.62), (0.4, -1.5), (-0.4, -1.5)], [(-0.4, -1.32), (-0.28, -1.32), (-0.28, -0.88), (-0.4, -0.88)],
                [(0.28, -1.62), (0.4, -1.62), (0.4, -1.2), (0.28, -1.2)]):
        sc.decal([(M @ np.array([x, y, 1.02, 1.0]))[:3] for x, y in pts], (46, 110, 52), b, 0.5, owner=owner)


def hand_frame(Hd):
    """Matrix at the grip of a minifig hand (Hd from build's hold callback)."""
    return Hd


def holding(prop_fn, offset=(0, 0, 0), rot=None, **kw):
    """hold_r / hold_l callback that attaches a prop to the hand."""
    def cb(sc, Hd, owner):
        M = Hd @ Mt(*offset)
        if rot is not None:
            M = M @ rot
        prop_fn(sc, M, owner, **kw)
    return cb


# ================================================================ 2D effects
FONT_DIR = os.path.join(HERE, "fonts")                 # V5.2: fonts ship with the project (licences in fonts/licenses)


def font_file(name, system_path):
    """Bundled copy first (identical renders on every machine), the system install second."""
    p = os.path.join(FONT_DIR, name)
    return p if os.path.isfile(p) else system_path


_FONT_JP = font_file("ipag.ttf", "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf")
_FONT_B = font_file("DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
FONT_EMOJI = font_file("NotoColorEmoji.ttf", "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
FONT_CAPTION = font_file("InterDisplay-ExtraBold.otf", "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")
_FONT_FALLBACK_JP = (
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
)
_FONT_FALLBACK = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
)


_FONT_WARNED = set()


def _resolve_font(path):
    """Use the authored font when installed, otherwise choose a glyph-safe fallback."""
    if path and os.path.isfile(path):
        return path
    candidates = _FONT_FALLBACK_JP if path == _FONT_JP else _FONT_FALLBACK
    for candidate in candidates:
        if os.path.isfile(candidate):
            if path not in _FONT_WARNED:                # V5.2: a substituted font changes the look - say so once
                _FONT_WARNED.add(path)
                print(f"core: WARNING font {path!r} missing, using {candidate!r}", file=sys.stderr, flush=True)
            return candidate
    raise FileNotFoundError(f"No usable font found for requested font: {path!r}")


def shock_ring(img, center, d, dur=0.5, col=(255, 252, 245)):
    if not (0 <= d < dur):
        return img
    r = int(20 + 1900 * ease(d / dur) ** 0.7)
    th = max(3, int(44 * (1 - d / dur)))
    ov = img.copy()
    cv2.circle(ov, (int(center[0]), int(center[1])), r, col, th, cv2.LINE_AA)
    a = 0.85 * (1 - d / dur)
    return cv2.addWeighted(ov, a, img, 1 - a, 0)


def negative_flash(img, d, dur=2.0 / FPS):
    """Two-frame colour negative on the clap (classic time-stop accent)."""
    if 0 <= d < dur:
        return 255 - img
    return img


def radial_mix(img_a, img_b, center, radius, feather=40):
    """img_b inside the circle, img_a outside (time-stop wave)."""
    yy, xx = np.ogrid[:img_a.shape[0], :img_a.shape[1]]
    r = np.sqrt((xx - center[0]) ** 2 + (yy - center[1]) ** 2)
    m = np.clip((radius - r) / feather + 0.5, 0, 1)[..., None]
    return (img_a * (1 - m) + img_b * m).astype(np.uint8)


def glint_overlay(img, p2, d, dur=0.35):
    """Star-shaped sparkle on the glasses."""
    if not (0 <= d < dur) or p2 is None:
        return img
    a = math.sin(math.pi * d / dur)
    ov = img.copy()
    x, y = int(p2[0]), int(p2[1])
    L = int(70 * a)
    for ang, ln in ((0, L), (90, L), (45, L // 2), (135, L // 2)):
        dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        cv2.line(ov, (int(x - dx * ln), int(y - dy * ln)), (int(x + dx * ln), int(y + dy * ln)), (255, 255, 255), max(2, int(6 * a)), cv2.LINE_AA)
    cv2.circle(ov, (x, y), int(10 * a) + 1, (255, 255, 255), -1, cv2.LINE_AA)
    return cv2.addWeighted(ov, 0.9, img, 0.1, 0)


def text_layer(img, items):
    """items: list of dict(text, x, y, size, fill, stroke, stroke_w, font, anchor, angle, alpha, shear)."""
    from PIL import Image, ImageDraw, ImageFont
    if not items:
        return img
    Hh, Ww = img.shape[:2]
    lay = Image.new("RGBA", (Ww, Hh), (0, 0, 0, 0))
    for it in items:
        size = max(6, int(it.get("size", 80)))
        font = ImageFont.truetype(_resolve_font(it.get("font", _FONT_B)), size)
        g = Image.new("RGBA", (int(size * (len(it["text"]) + 2) * 0.9) + 40, int(size * 2.2)), (0, 0, 0, 0))
        dr = ImageDraw.Draw(g)
        sw = int(it.get("stroke_w", size // 10))
        if it.get("shadow", True):
            dr.text((20 + size // 14, size // 2 + size // 14), it["text"], font=font, fill=it.get("shadow_col", (20, 0, 30, 200)),
                    stroke_width=sw, stroke_fill=it.get("shadow_col", (20, 0, 30, 200)))
        dr.text((20, size // 2), it["text"], font=font, fill=it.get("fill", (255, 255, 255, 255)), stroke_width=sw,
                stroke_fill=it.get("stroke", (0, 0, 0, 255)))
        bb = g.getbbox()
        if bb:
            g = g.crop(bb)
        sh = it.get("shear", 0.0)
        if sh:
            w0, h0 = g.size
            g = g.transform((int(w0 + abs(sh) * h0), h0), Image.AFFINE, (1, sh, -abs(sh) * h0 if sh > 0 else 0, 0, 1, 0), Image.BICUBIC)
        if it.get("angle", 0):
            g = g.rotate(it["angle"], Image.BICUBIC, expand=True)
        al = it.get("alpha", 1.0)
        if al < 1:
            a_ = np.asarray(g).copy(); a_[..., 3] = (a_[..., 3] * al).astype(np.uint8); g = Image.fromarray(a_)
        ax, ay = it.get("anchor", (0.5, 0.5))
        lay.alpha_composite(g, (int(it["x"] - g.size[0] * ax), int(it["y"] - g.size[1] * ay)))
    a = np.asarray(lay).astype(np.float32)
    al = a[..., 3:4] / 255.0
    return (img.astype(np.float32) * (1 - al) + a[..., :3][..., ::-1] * al).astype(np.uint8)


def menace_items(t, specs, char="ゴ"):
    """Purple manga lettering that pops in and throbs (deterministic, no random jitter)."""
    out = []
    for i, (t0, fx, fy, sz, tilt) in enumerate(specs):
        d = t - t0
        if d < 0:
            continue
        pop = key(d, [(0.0, 0.2), (0.08, 1.25), (0.18, 0.95), (0.3, 1.0)])
        size = sz * pop * (1 + 0.04 * math.sin(t * 9 + i))
        out.append(dict(text=char, x=fx * W + 3 * math.sin(t * 2 * math.pi * 7 + i * 1.7), y=fy * H + 2 * math.sin(t * 2 * math.pi * 5 + i),
                        size=size, font=_FONT_JP, fill=(150, 50, 205, 255), stroke=(40, 8, 60, 255), stroke_w=max(3, int(size / 9)),
                        angle=tilt, shear=0.28, shadow_col=(30, 0, 45, 230)))
    return out


# ================================================================ shot base
_ENV_CACHE = {}


def env_scene(name, builder):
    if name not in _ENV_CACHE:
        sc = Scene()
        builder(sc)
        _ENV_CACHE[name] = sc
    return _ENV_CACHE[name]


# Draft mode (BW_DRAFT=0.5 etc., set by `bw.py <ep> render ... --draft 0.5`): the 3D image is rendered at a fraction of
# 1080x1920 and scaled up before the overlays, so UI, badges and captions stay sharp and every later step works unchanged.
import paths as _paths                            # noqa: E402
DRAFT = _paths.draft()


def _draft_render(sc, cam, L, sky, **kw):
    import r3d2
    if not 0 < DRAFT < 1:
        return render(sc, cam, L, sky, **kw)
    W0, H0 = r3d2.W, r3d2.H
    r3d2.W, r3d2.H = int(W0 * DRAFT) // 2 * 2, int(H0 * DRAFT) // 2 * 2
    w, h = r3d2.W, r3d2.H

    def sky_lo(c, fr):                                # sky functions paint full size (and full-size fov): scale down
        r3d2.W, r3d2.H = W0, H0
        lo, c.fpx = c.fpx, fpx
        try:
            s = sky(c, fr)
        finally:
            r3d2.W, r3d2.H = w, h
            c.fpx = lo
        return cv2.resize(s, (w, h), interpolation=cv2.INTER_AREA) if s.shape[:2] != (h, w) else s

    fpx = cam.fpx
    cam.fpx = fpx * h / H0                            # same field of view at the lower resolution
    try:
        img = render(sc, cam, L, sky_lo if sky is not None else None, **kw)
    finally:
        r3d2.W, r3d2.H = W0, H0
        cam.fpx = fpx
    return cv2.resize(img, (W0, H0), interpolation=cv2.INTER_LINEAR)


ACTIVE = None                                      # the shot whose frame is being built


class Shot:
    """Subclass and implement: dur, set_name, build_set(sc), actors(t) -> [(Fig, pose)], camera(t).
    Optional: props(sc, t), freeze_amt(t), colored, clap_events (list of shot-local clap times + actor name),
    unfreeze_t, overlays(img, t, info), events() for sound."""
    name = "S00"
    dur = 1.0
    set_name = "none"
    light = None
    sky = None
    colored = ("grandma",)
    clap_t = None            # time-stop wave starts here (shot-local)
    clap_who = "grandma"
    wave_dur = 0.42
    unfreeze_t = None        # colour returns here (shot-local)
    frozen_from_start = False
    shadow_center = (0, 0, 0)

    def build_set(self, sc):
        raise NotImplementedError

    def actors(self, t):
        return []

    def props(self, sc, t):
        pass

    def camera(self, t):
        raise NotImplementedError

    def overlays(self, img, t, info):
        return img

    def events(self):
        return []

    # ---- time stop state
    def freeze_amt(self, t):
        a = 1.0 if self.frozen_from_start else 0.0
        if self.clap_t is not None and t >= self.clap_t:
            a = 1.0
        if self.unfreeze_t is not None and t >= self.unfreeze_t:
            a = max(0.0, 1.0 - (t - self.unfreeze_t) / 0.3)
        return a

    def scene(self, t):
        env = env_scene(self.set_name, self.build_set)
        sc = Scene()
        sc.static_count = len(env.prims)
        sc.prims, sc.decals, sc.texq = list(env.prims), list(env.decals), list(env.texq)
        info = {}
        for fig, p in self.actors(t):
            info[fig.name] = (build(sc, fig, p), p)
        self.props(sc, t)
        return sc, info

    def frame(self, t):
        global ACTIVE
        ACTIVE = self                              # 20.12.: lets camera subjects (e.g. a tracked face) query this shot
        sc, info = self.scene(t)
        cam = self.camera(t)
        fr = self.freeze_amt(t)
        kw = dict(shadow_center=self.shadow_center, colored=self.colored, grade=cine.grade)
        img = None
        if self.clap_t is not None and 0 <= t - self.clap_t < self.wave_dur and not self.frozen_from_start:
            # time-stop wave: frozen look spreads out in a ring from the clapper's hands
            a = _draft_render(sc, cam, self.light, self.sky, freeze=0.0, **kw)
            b = _draft_render(sc, cam, self.light, self.sky, freeze=1.0, **kw)
            c = self.clap_center(cam, info)
            d = t - self.clap_t
            img = radial_mix(a, b, c, 30 + 2100 * ease(d / self.wave_dur) ** 0.75, feather=60)
            img = negative_flash(img, d)
            img = shock_ring(img, c, d, 0.5)
        else:
            img = _draft_render(sc, cam, self.light, self.sky, freeze=fr, **kw)
            if self.clap_t is not None and self.wave_dur <= t - self.clap_t < 0.5:
                img = shock_ring(img, self.clap_center(cam, info), t - self.clap_t, 0.5)
        if self.unfreeze_t is not None and 0 <= t - self.unfreeze_t < 0.4:
            # colour comes back with a soft inward ring
            d = t - self.unfreeze_t
            c = self.clap_center(cam, info)
            ov = img.copy()
            r = int(1600 * (1 - ease(d / 0.4)) + 30)
            cv2.circle(ov, (int(c[0]), int(c[1])), r, (255, 240, 250), max(2, int(26 * (1 - d / 0.4))), cv2.LINE_AA)
            img = cv2.addWeighted(ov, 0.6 * (1 - d / 0.4), img, 1 - 0.6 * (1 - d / 0.4), 0)
        return self.overlays(img, t, dict(info=info, cam=cam))

    def clap_center(self, cam, info):
        if self.clap_who in info:
            out = info[self.clap_who][0]
            hp = (out["hand_r"] + out["hand_l"]) / 2
            return cam.world_to_screen(hp)[0]
        return (W / 2, H / 2)


def sole_corners(p):
    """World corners of both soles exactly as build() places them (incl. ground contact, lean, roll, lift)."""
    from mfig import LEG_L
    if p.get("planted_knees"):                    # V6: articulated legs - sole corners from ankle + foot pitch
        R0 = Mt(p["x"], p["y"], p["z"]) @ My(p["yaw"]) @ Mx(-p["lean"]) @ Mz(p["roll"])
        F0 = np.array([[sx * 0.875, p.get("sole_y", -0.62), sz, 1.0] for sx in (-1, 1) for sz in (-0.74, 1.20)])   # V7: per-figure sole
        return [((R0 @ Mt(*p["ankle_" + s]) @ Mx(p.get("foot_pitch_" + s, 0.0))) @ F0.T)[:3].T for s in ("r", "l")]
    C0 = np.array([[sx * 0.96, -LEG_L, 0.3 + sz * 1.05, 1.0] for sx in (-1, 1) for sz in (-1, 1)])
    Rt = Mx(-p["lean"]) @ Mz(p["roll"])
    low = 0.0
    for sg, k in ((-1, "rl"), (1, "ll")):
        Lr = Rt @ Mt(sg * 0.97, LEG_L + p["rlift" if sg < 0 else "llift"], 0) @ Mx(-p[k])
        low = min(low, float((Lr @ C0.T)[1].min()))
    R0 = Mt(p["x"], p["y"] - low, p["z"]) @ My(p["yaw"]) @ Mx(-p["lean"]) @ Mz(p["roll"])
    out = []
    for sg, k in ((-1, "rl"), (1, "ll")):
        Lp = R0 @ Mt(sg * 0.97, LEG_L + p["rlift" if sg < 0 else "llift"], 0) @ Mx(-p[k])
        out.append((Lp @ C0.T)[:3].T)
    return out


def screen_of(cam, P):
    p2, z = cam.world_to_screen(np.asarray(P, float))
    return p2 if z > 0 else None


def glasses_point(info, cam, who="grandma"):
    if who not in info:
        return None
    Hm = info[who][0]["Hm"]
    return screen_of(cam, (Hm @ np.array([0.36, 0.16, 1.25, 1.0]))[:3])
