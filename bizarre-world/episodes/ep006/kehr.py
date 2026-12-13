"""EP006 Teil 2 - the other side ("Kehrseite"): the town turned over. The street of EP005 is the ground (drained to grey-red),
a second copy hangs upside down from a red-black sky, every clock reads 00:00. Here: the grey man (Lv.0, no hat), shadow
shapes far away, lost numbers raining like coins, the red debt window. Preview shots K01-K03 (no VO yet)."""
import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(os.path.dirname(_HERE), "ep005"))
sys.path.append(os.path.join(os.path.dirname(_HERE), "ep004t5"))
import t10 as T            # noqa: E402
import kit                 # noqa: E402
import sysui               # noqa: E402
import motion as M         # noqa: E402
import world5              # noqa: E402
import ep5u as E           # noqa: E402
from mfig import Fig, C    # noqa: E402
from kit import TIKO, stand, lerp, Mt, Mz, Ms   # noqa: E402
from r3d2 import Light, MAT_EMIT   # noqa: E402

ss, _cam, WY = T.ss, T._cam, T.WY
HANG = 150.0                                     # the hanging town's ground level (its rooftops reach down to ~60)

sysui.STYLES.setdefault("gray", dict(edge=(170, 170, 176), glow=(110, 110, 120), fill=(26, 26, 30), text=(225, 225, 230),
                                     accent=(200, 200, 206)))

# the man from the EP005 hook, now level 0: all grey, no beanie (bald), arms a little longer in the sleeves
GRAY = Fig("grayman", C("#8C8C90"), C("#5E5E64"), "bald", C("#8C8C90"), skin=(168, 168, 172), brows=C("#6A6A70"),
           torso_print=("jacket",), arms=C("#8C8C90"), feet=(70, 70, 74))
SHADE = Fig("shade", (18, 14, 20), (14, 10, 16), "bald", (18, 14, 20), skin=(22, 16, 24), brows=(22, 16, 24), arms=(18, 14, 20),
            feet=(10, 8, 12), scale=1.25)

L_KEHR = Light(key=(-0.35, 0.55, 0.6), key_col=(1.0, 0.42, 0.3), key_i=2.3, fill=(0.6, -0.2, 0.5), fill_col=(0.55, 0.32, 0.65),
               fill_i=0.55, rim=(0.4, 0.5, -0.75), rim_col=(1.0, 0.5, 0.32), rim_i=1.4, sky=(0.55, 0.14, 0.12),
               ground=(0.22, 0.06, 0.06), amb_i=0.6, env_top=(0.35, 0.05, 0.06), env_hor=(0.85, 0.2, 0.12),
               env_bot=(0.15, 0.04, 0.04), exposure=0.66, fog=(0.30, 0.04, 0.05), fog_k=0.0045, shadow_extent=44)
SKY_KEHR = staticmethod(kit._grad_sky((0.06, 0.0, 0.03), (0.72, 0.12, 0.07), (0.25, 0.03, 0.03), sun=(0.2, 0.25, -0.9),
                                      sun_col=(0.9, 0.35, 0.15)))


class _Flipped:
    """Proxy scene: everything built through it is turned upside down about the x axis line y = HANG/2 (rotation, no mirror)."""

    def __init__(self, sc):
        self.sc = sc
        self.R = Mt(0.0, HANG, 0.0) @ Mz(180.0)

    def _p(self, P):
        P = np.asarray(P, float)
        return P @ self.R[:3, :3].T + self.R[:3, 3]

    def add(self, kind, args, M, *a, **k):
        return self.sc.add(kind, args, self.R @ M, *a, **k)

    def faces(self, quads, *a, **k):
        return self.sc.faces([self._p(q) for q in quads], *a, **k)

    def decal(self, pts3, *a, **k):
        return self.sc.decal(self._p(pts3), *a, **k)

    def tex(self, o, e1, e2, *a, **k):
        R3 = self.R[:3, :3]
        return self.sc.tex(self._p(o), np.asarray(e1, float) @ R3.T, np.asarray(e2, float) @ R3.T, *a, **k)

    def __getattr__(self, n):
        return getattr(self.sc, n)


def _drain(sc, i0, d0, t0, sat=0.25, mul=0.8, red=0.16):
    """Takes the colour out of everything added since index i0 and pushes it to a dull red-grey."""
    def f(c):
        c = np.asarray(c, float)
        g = c.mean()
        out = (g + (c - g) * sat) * mul
        return out * (1 - red) + np.array([210.0, 70.0, 60.0]) * red * (g / 255.0)
    for i in range(i0, len(sc.prims)):
        p = list(sc.prims[i])
        p[5] = f(p[5])
        sc.prims[i] = tuple(p)
    for i in range(d0, len(sc.decals)):
        d = list(sc.decals[i])
        d[1] = f(d[1])
        sc.decals[i] = tuple(d)
    for i in range(t0, len(sc.texq)):
        q = list(sc.texq[i])
        rgba = np.array(q[3], float)
        if rgba.ndim == 3 and rgba.shape[2] >= 3:
            sc_ = 255.0 if rgba[..., :3].max() > 1.5 else 1.0
            rgb = rgba[..., :3] / sc_ * 255.0
            g = rgb.mean(-1, keepdims=True)
            rgb = (g + (rgb - g) * sat) * mul
            rgb = rgb * (1 - red) + np.array([210.0, 70.0, 60.0]) * red * (g / 255.0)
            rgba[..., :3] = rgb / 255.0 * sc_
            q[3] = rgba.astype(np.asarray(q[3]).dtype)
        sc.texq[i] = tuple(q)


def clock(sc, x, y, z, r=2.4, yaw=0.0, up=True):
    """Round street clock face with 00:00 (both hands straight up / down on the hanging side)."""
    Ry = kit.My(yaw)
    sc.add("cyl", (r, r, 0.5, 24), Mt(x, y, z) @ Ry @ kit.Mx(90), (30, 22, 24), 0.6)
    sc.add("cyl", (r * 0.86, r * 0.86, 0.56, 24), Mt(x, y, z) @ Ry @ kit.Mx(90), (236, 226, 214), 0.4)
    s = 1.0 if up else -1.0
    sc.add("box", (0.18, r * 0.75, 0.2, 0.05), Mt(x, y + s * r * 0.36, z) @ Ry @ Mt(0, 0, 0.34), (20, 14, 16), 0.5)
    sc.add("box", (0.26, r * 0.55, 0.2, 0.05), Mt(x, y + s * r * 0.26, z) @ Ry @ Mt(0, 0, 0.36), (160, 20, 24), 0.5)


def kehr_extras(sc):
    """Clocks on poles at 00:00, a few red glowing cracks in the road, cold street lamps."""
    for x, z in ((-14.0, 4.5), (9.0, 6.5), (26.0, 3.5)):
        sc.add("cyl", (0.35, 0.35, 9.0, 10), Mt(x, WY + 4.5, z), (40, 34, 36), 0.5)
        clock(sc, x, WY + 10.6, z + 0.3)
    rng = np.random.default_rng(66)
    for k in range(10):                                              # glowing cracks
        x, z = rng.uniform(-36, 36), rng.uniform(-4, 18)
        a = rng.uniform(0, 180)
        sc.add("box", (rng.uniform(2.5, 6.0), 0.06, 0.22, 0.02), Mt(x, WY + 0.03, z) @ kit.My(a), (255, 70, 40), 0.3, mat=MAT_EMIT,
               shadow=False)


class Kehrseite(E.Town5):
    """The other side: drained street below, the same street hanging upside down above, red-black sky."""
    set_name = "kehrseite_v2"
    light = L_KEHR
    sky = SKY_KEHR
    shadow_center = (0, 0, 6)

    def build_set(self, sc):
        i0, d0, t0 = len(sc.prims), len(sc.decals), len(sc.texq)
        E.Town5.build_set(self, sc)
        _drain(sc, i0, d0, t0, sat=0.22, mul=0.62, red=0.22)
        i1, d1, t1 = len(sc.prims), len(sc.decals), len(sc.texq)
        E.Town5.build_set(self, _Flipped(sc))
        _drain(sc, i1, d1, t1, sat=0.15, mul=0.42, red=0.32)
        kehr_extras(sc)
        for x, z in ((-20.0, -20.0), (16.0, -26.0)):                 # clocks on the hanging side too
            clock(sc, x, HANG - 14.0, z, r=3.2, up=False)


def kgrade(img):
    """Darker, harder look for the other side: crushed blacks, red-black vignette."""
    import cv2
    H, W_ = img.shape[:2]
    f = img.astype(np.float32) / 255.0
    f = np.clip((f - 0.06) / 0.94, 0, 1) ** 1.15
    yy, xx = np.mgrid[0:H, 0:W_]
    v = ((xx - W_ / 2) / (W_ * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.7)) ** 2
    f *= np.clip(1.0 - 0.55 * v, 0.35, 1.0)[..., None]
    return np.clip(f * 255, 0, 255).astype(np.uint8)


def numbers_rain(img, t, n=9, seed=0, big=1.4):
    """Lost levels falling like coins: small grey-gold digits tumbling down the frame."""
    H, W_ = img.shape[:2]
    for k in range(n):
        r1, r2, r3 = (math.sin((k + seed) * 12.9898 + s) * 43758.5453 % 1.0 for s in (1.0, 2.0, 3.0))
        sp = 380 + 420 * r2
        y = ((t * sp + r3 * H * 1.4) % (H * 1.15)) - H * 0.1
        x = r1 * W_ + math.sin(t * 2.0 + k) * 24
        if y > H * 0.66:                                             # keep the caption zone clear
            continue
        size = int((34 + 46 * r3) * big)
        col = (90, 200, 250) if k % 3 else (170, 170, 176)
        img = E.digits(img, (x, y), str(1 + int(r2 * 40)), size=size, col=col, alpha=0.75, box=False)
    return img


def shades(t, xs=(-62.0, -54.0, -47.0, 44.0, 52.0, 60.0), z=12.0):
    """Shadow shapes far away on the horizon, motionless, watching (seed for "They")."""
    out = []
    for k, x in enumerate(xs):
        p = stand(t, None, [(0.0, "neutral")], x=x, y=WY, z=z + 5 * (k % 2), yaw=(-70 if x > 0 else 70))
        p["still"] = True
        out.append((SHADE, p))
    return out


class K01(Kehrseite):
    """Landing: Tiko gets up from a crouch, looks up at the hanging town, turns slowly; badge "?"; numbers rain."""
    name, dur = "K01", 4.0
    ARMS = M.Act([(0.0, 0.5, dict(ra=40, rbend=60, la=34, lbend=64, hpitch=10)),
                  (0.9, 0.6, dict(ra=22, rbend=30, la=48, lbend=40, lsplay=30, hpitch=-26)),
                  (2.4, 0.6, dict(ra=30, rbend=34, la=16, lbend=22, hpitch=-34, hroll=-6))], t_end=4.0, lead="l", seed=61,
                 persona="tiko", breathe=0.6)

    def cast(self, t):
        up = ss(0.1, 0.9, t)
        p = stand(t, self.ARMS, [(0.0, "terror"), (1.0, "confused")], x=0.0, y=WY, z=8.0, yaw=lerp(-10, 25, ss(0.5, 3.6, t)))
        p["y"] = p.get("y", WY) - 1.6 * (1 - up)
        p["lean"] = p.get("lean", 0.0) + 18 * (1 - up)
        p["look"] = (0.1, lerp(0.2, 0.95, ss(0.6, 1.6, t)))
        return [(TIKO, p)] + shades(t)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        c = ss(0.9, 3.7, t) ** 1.2                 # starts close on him getting up, then cranes back and tilts up: the reveal
        near = ([2.0, WY + 7.5, 30.0], [0.0, WY + 7.0, 8.0], 40)
        far = ([lerp(-10.0, 6.0, k), WY + 15.0, 92.0], [0.0, WY + 52.0, -10.0], 62)
        pos = [lerp(a, b, c) for a, b in zip(near[0], far[0])]
        tgt = [lerp(a, b, c) for a, b in zip(near[1], far[1])]
        return _cam(pos, tgt, lerp(near[2], far[2], c), 0.002)

    def overlays(self, img, t, info):
        img = numbers_rain(kgrade(img), t, seed=1)
        return E.lv(img, info, info["cam"], "tiko", "?", "red", size=90, lift=2.4, shake=1.5, t=t)


class K02(Kehrseite):
    """The grey man (Lv.0, no hat) touches his bald head; Tiko next to him stares; shadow shapes far behind."""
    name, dur = "K02", 3.2
    ARMS = M.Act([(0.2, 0.6, dict(ra=150, rbend=110, la=18, lbend=24, hpitch=8)),
                  (1.6, 0.6, dict(ra=158, rbend=118, la=26, lbend=30, hpitch=14, hroll=4))], t_end=3.2, lead="r", seed=62,
                 persona="adult", breathe=0.3)
    TK = M.Act([(0.4, 0.5, dict(ra=24, rbend=40, la=20, lbend=34, lsplay=24, hpitch=-4))], t_end=3.2, lead="r", seed=63,
               persona="tiko", breathe=0.8)

    def cast(self, t):
        g = stand(t, self.ARMS, [(0.0, "sad")], x=3.2, y=WY, z=6.0, yaw=-30)
        g["still"] = True
        tk = stand(t, self.TK, [(0.0, "confused")], x=-3.6, y=WY, z=8.5, yaw=35)
        tk["look"] = (0.5, 0.1)
        return [(GRAY, g), (TIKO, tk)] + shades(t)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-3.0, -1.0, k), WY + 8.0, lerp(48.0, 44.0, k)], [-0.2, WY + 8.6, 6.0], 36, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = kgrade(img)
        img = E.lv(img, info, cam, "grayman", 0, "gray", size=80, lift=2.4)
        return E.lv(img, info, cam, "tiko", "?", "red", size=80, lift=2.4, shake=1.0, t=t)


class K03(Kehrseite):
    """Close: the red debt window opens over Tiko; red light on his face."""
    name, dur = "K03", 3.0
    T_WIN = 0.5
    TK = M.Act([(0.3, 0.4, dict(ra=14, rbend=50, la=12, lbend=54, hpitch=-8)),
                (0.8, 0.3, dict(ra=10, rbend=70, la=8, lbend=76, hpitch=-14, hroll=-3))], t_end=3.0, lead="l", seed=64,
               persona="tiko", breathe=1.0)

    def cast(self, t):
        tk = stand(t, self.TK, [(0.0, "confused"), (self.T_WIN + 0.2, "terror")], x=0.0, y=WY, z=8.0, yaw=12)
        tk["look"] = (0.0, 0.7)
        return [(TIKO, tk)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([2.4, WY + 9.5, lerp(34.0, 30.0, k)], [0.0, WY + 8.6, 8.0], 34, 0.012)

    def overlays(self, img, t, info):
        img = E.tint(kgrade(img), 0.25 * ss(self.T_WIN, self.T_WIN + 0.3, t), (40, 30, 230))
        lines = [("PAY YOUR DEBT. OR STAY.", "accent"), "100 SIT-UPS", "100 PUSH-UPS", "5 KM"]
        return sysui.window(img, "SYSTEM", lines, (540, 420), (t - self.T_WIN) / 0.35, style="red", width=900, size=56)


SHOTS = [K01(), K02(), K03()]
