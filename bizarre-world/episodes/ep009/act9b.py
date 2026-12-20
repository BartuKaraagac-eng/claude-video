"""EP009 package B (writers/7_shotplan.md "Paket B"): school yard, Grandma's living room, the villa, town hall.

Shots (durations cover the gap to the next shot; VO = placeholder ep9full/lines.json, + 0.2 s breath between lines):
  S02a 1.6  school yard wide: captains buy kids (1 COOKIE, $2, SOLD), Tiko alone by the hoop with $0, a kid turns away
  S02b 1.7  close on Tiko over the kid's shoulder: thumb up to the buyers, thumb DOWN on "broken" - Tiko goes still
  G01  3.0  Grandma's living room, empty: slow dolly onto the music box, $0 pops on "zero", first warm glow at 1.8
  G02a 1.3  Grandma holds the box, strokes the lid, "priceless" = the $0 glows warm, she looks up and winks
  G02b 1.0  Tiko close, skeptical: brow up, eyes narrow, eye roll on "weird", half a sigh
  B01  1.2  the billionaire next to his limo: stretches, breathes in, opens his arms (the street is his); the tag runs off
  B02  1.4  close: he fans a bundle of cash, eyes scan the houses, punch-in on "Buying"
  B06  0.8  town hall steps by day: the mayor hesitates, takes the money case, SOLD

Exports for package C: P_musicbox(sc, M_, owner, glow, lid) and musicbox_tag(img, cam, box_pos, glow, ...).
Purple belongs to Grandma only (cardigan, her knitting)."""
import copy
import math
import os
import sys

import cv2
import numpy as np

_EPS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.join(_EPS, "ep008") not in sys.path:
    sys.path.append(os.path.join(_EPS, "ep008"))

import kit                       # noqa: E402
import life2                     # noqa: E402
import acting                    # noqa: E402
import cinecam as CC             # noqa: E402
import stages                    # noqa: E402
import cast_ext                  # noqa: E402
import mfig                      # noqa: E402
import w9                        # noqa: E402
import w8                        # noqa: E402
import act9a                     # noqa: E402  (P_van)
from w9 import TIKO, BILL, ss, _cam, lerp, Mt, My, Mx, Mz, Ms, stand, simple, price_tag, head_world, P_cash   # noqa: E402
from r3d2 import MAT_EMIT, MAT_MATTE, MAT_TILE, MAT_GLASS   # noqa: E402
from yard3 import box, window_1x4x3   # noqa: E402

GRANDMA = mfig.GRANDMA
MAYOR = cast_ext.CAST["mayor"]
WY = kit.SE.WALK_Y
SY = kit.SE.YARD_Y
H = acting._hermite
TAG, TK_TAG = 50, 58                       # price tag sizes (constant over the package, L7)


def named(fig, name):
    f = copy.copy(fig)
    f.name = name
    return f


def yaw_to(x, z, tx, tz):
    return math.degrees(math.atan2(tx - x, tz - z))


def keyed(t, keys):
    """keys [(t, value)] -> slow-in / slow-out value (monotone Hermite, no invented overshoot)."""
    return H(keys, t)


def arms_at(t, keys):
    """keys [(t, {channel: value})] -> {channel: value}, each channel through the Hermite spline."""
    names = set()
    for _, d in keys:
        names |= set(d)
    return {k: H([(tt, d[k]) for tt, d in keys if k in d], t) for k in names}


# custom face mixes (only parameters the acting face layer carries; no new artwork)
for _k, _v in {"_skeptic": dict(eo=0.86, es=1.0, ba=8.0, by=0.0, mc=-0.22, mo=0.0, mw=0.30, sk=-0.75, asym=1.0),
               "_narrow": dict(eo=0.66, es=1.0, ba=14.0, by=-0.04, mc=-0.25, mo=0.0, mw=0.30, sk=-0.8, asym=1.0),
               "_resigned": dict(eo=0.82, es=1.0, ba=-8.0, by=0.03, mc=-0.3, mo=0.0, mw=0.32, sk=-0.45),
               "_hope": dict(eo=1.1, es=1.05, ba=-8.0, by=0.08, mc=0.3, mo=0.0, mw=0.36),
               "_softsmile": dict(eo=0.8, es=1.0, ba=-4.0, by=0.03, mc=0.7, mo=0.0, mw=0.40),
               "_wink": dict(eo=1.0, es=1.0, ba=4.0, by=0.05, mc=0.85, mo=0.0, mw=0.42, sk=0.45, wink=1.0),
               "_flat": dict(eo=1.02, es=1.0, ba=-4.0, by=0.04, mc=-0.06, mo=0.0, mw=0.34),
               "_greedy": dict(eo=0.7, es=1.0, ba=10.0, by=0.0, mc=0.85, mo=0.0, mw=0.44, sk=0.6)}.items():
    mfig.FACE.setdefault(_k, _v)


# ================================================================ the music box (exported, package C uses it)
WOOD_MB = (128, 74, 40)
BRASS = (214, 170, 80)


def P_musicbox(sc, M_, owner="musicbox", glow=0.0, lid=0.0):
    """Grandma's music box (origin = bottom centre, front = +z local, about 3.2 x 2.2 x 2.2). glow 0..1: the warm light
    from inside (lid seam, keyhole, the little star on top); lid 0..1 opens the lid backwards."""
    sc.add("box", (3.2, 1.6, 2.2, 0.18), M_ @ Mt(0, 0.8, 0), WOOD_MB, 0.75, owner=owner)                      # body
    sc.add("box", (3.32, 0.22, 2.32, 0.06), M_ @ Mt(0, 0.11, 0), (96, 54, 28), 0.7, owner=owner)                # foot
    sc.add("box", (3.0, 0.12, 2.0, 0.04), M_ @ Mt(0, 1.0, 1.11), BRASS, 0.95, owner=owner, shadow=False)        # brass band
    Ml = M_ @ Mt(0, 1.6, -1.1) @ Mx(-70.0 * lid) @ Mt(0, 0, 1.1)
    sc.add("box", (3.3, 0.5, 2.3, 0.2), Ml @ Mt(0, 0.25, 0), (146, 86, 46), 0.8, owner=owner)                  # lid
    sc.add("box", (2.4, 0.06, 1.5, 0.03), Ml @ Mt(0, 0.52, 0), (176, 112, 62), 0.6, owner=owner, shadow=False)  # inlay
    g = max(0.0, min(1.5, glow))
    star = tuple(int(c) for c in np.array((255, 214, 140)) * (1.0 + 1.6 * g))
    sc.add("sph", (), Ml @ Mt(0, 0.6, 0) @ Ms(0.32, 0.14, 0.32), star if g > 0.02 else BRASS, 0.9,
           mat=MAT_EMIT if g > 0.02 else 0, owner=owner, shadow=False)                                         # star
    sc.add("cyl", (0.16, 0.16, 0.1, 12), M_ @ Mt(0, 0.7, 1.12) @ Mx(90), BRASS, 0.95, owner=owner, shadow=False)  # keyhole plate
    if g > 0.02:
        seam = tuple(int(c) for c in np.array((255, 190, 110)) * (0.8 + 1.8 * g))
        sc.add("box", (3.05, 0.07, 2.05, 0.02), M_ @ Mt(0, 1.62, 0), seam, 0.5, mat=MAT_EMIT, owner=owner, shadow=False)
        sc.add("sph", (), M_ @ Mt(0, 0.7, 1.15) @ Ms(0.07), seam, 0.5, mat=MAT_EMIT, owner=owner, shadow=False)
    # winding key at the side
    sc.add("cyl", (0.08, 0.08, 0.5, 8), M_ @ Mt(1.85, 0.9, 0) @ Mz(90), BRASS, 0.95, owner=owner)
    sc.add("box", (0.1, 0.6, 0.36, 0.04), M_ @ Mt(2.12, 0.9, 0), BRASS, 0.95, owner=owner)


def _glow_sprite(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    d = np.sqrt(xx ** 2 + yy ** 2) / r
    return np.clip(1.0 - d, 0, 1) ** 2.2


def warm_glow(img, xy, amt, radius=150, col=(120, 200, 255)):
    """Additive warm halo (BGR col) at screen point xy."""
    if amt <= 0.01 or xy is None:
        return img
    r = int(radius)
    spr = _glow_sprite(r)
    x, y = int(xy[0]), int(xy[1])
    Hh, Ww = img.shape[:2]
    x0, y0, x1, y1 = max(0, x - r), max(0, y - r), min(Ww, x + r + 1), min(Hh, y + r + 1)
    if x0 >= x1 or y0 >= y1:
        return img
    s = spr[y0 - (y - r):y1 - (y - r), x0 - (x - r):x1 - (x - r)][..., None] * amt
    out = img.astype(np.float32)
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] + s * np.array(col, np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)


def musicbox_tag(img, cam, box_pos, glow=0.0, pop=1.0, size=TAG, lift=3.4, t=0.0):
    """The music box's own price tag '$0' over it. pop 0..1 scales it in (overshoot), glow 0..1 = the warm light of
    'priceless' (halo behind the tag + a warm tint of the card). Returns img."""
    if pop <= 0.0:
        return img
    k = min(1.0, pop)
    sc_ = (1.0 - (1.0 - k) ** 3) * (1.0 + 0.18 * math.sin(math.pi * k) * (k < 1.0))
    (x, y), z = cam.world_to_screen(np.asarray(box_pos, float) + np.array([0.0, lift, 0.0]))
    if z <= 0.2:
        return img
    img = warm_glow(img, (x, y - size * 0.5), 0.85 * glow, radius=int(size * 3.2))
    img, xy = price_tag(img, cam, np.asarray(box_pos, float), "$0", size=size, lift=lift, t=t, scale=max(0.05, sc_))
    if glow > 0.02 and xy is not None:
        img = warm_glow(img, xy, 0.45 * glow, radius=int(size * 1.3), col=(90, 170, 255))
    return img


# ================================================================ helpers for the props in hands
def thumb_cb(yaw, flip, amax=150.0, zoff=0.15, L=0.9, r=0.2):
    """A fist with a thumb (the minifig hand cannot do it): small yellow nub at the hand, flip 0 = up, 1 = down.
    amax: end angle of the flip (rotation about the figure's forward axis), zoff: thumb offset along it."""
    def cb(sc, Hd, owner):
        pos = (Hd @ np.array([0, 0, 0, 1.0]))[:3]
        ang = amax * flip                  # down and a little sideways (straight down leaves the frame)
        Mh = Mt(*pos) @ My(yaw)
        sc.add("sph", (), Mh @ Ms(0.55, 0.5, 0.5), (250, 206, 40), 0.5, owner=owner)
        sc.add("cyl", (r, r, L, 10), Mh @ Mz(-ang) @ Mt(0.0, 0.2 + L / 2, zoff), (250, 206, 40), 0.5, owner=owner)
    return cb


def cookie_cb(yaw):
    def cb(sc, Hd, owner):
        pos = (Hd @ np.array([0, 0, 0, 1.0]))[:3]
        Mh = Mt(*pos) @ My(yaw) @ Mt(0, 0.3, 0.4) @ Mx(80)
        sc.add("cyl", (0.75, 0.75, 0.22, 18), Mh, (196, 140, 70), 0.4, owner=owner)
        for a in range(5):
            sc.add("sph", (), Mh @ Mt(0.4 * math.cos(a * 1.3), 0.12, 0.4 * math.sin(a * 1.3)) @ Ms(0.12), (70, 40, 24), 0.4, owner=owner)
    return cb


def cash_cb(yaw, n=1, fan=0.0, up=0.0):
    """Bills in the hand; fan > 0 spreads n bills into a fan (upright, facing the figure's front)."""
    def cb(sc, Hd, owner):
        pos = (Hd @ np.array([0, 0, 0, 1.0]))[:3]
        Mh = Mt(*pos) @ My(yaw)
        if fan <= 0.0:
            P_cash(sc, Mh @ Mt(0, 0.2, 0.6) @ Mx(70), owner=owner, n=n)
            return
        for k in range(n):
            a = up + fan * (k - (n - 1) / 2) / max(1, n - 1)
            P_cash(sc, Mh @ Mt(0, 0.1, 0.35 + 0.03 * k) @ Mz(a) @ Mx(90) @ Mt(0.95, 0, 0), owner=owner)
    return cb


def case_cb(yaw):
    def cb(sc, Hd, owner):
        pos = (Hd @ np.array([0, 0, 0, 1.0]))[:3]
        Mh = Mt(*pos) @ My(yaw) @ Mt(0, -1.5, 0.9) @ My(90)
        sc.add("box", (3.0, 2.2, 0.9, 0.12), Mh @ Mt(0, 1.1, 0), (196, 198, 204), 0.9, owner=owner)            # aluminium
        sc.add("box", (3.06, 0.18, 0.96, 0.04), Mh @ Mt(0, 1.45, 0), (120, 122, 128), 0.8, owner=owner)
        for x in (-1.0, 1.0):
            sc.add("box", (0.22, 0.3, 0.98, 0.03), Mh @ Mt(x, 1.85, 0), w8.GOLD, 0.9, owner=owner)
        sc.add("tube", (0.5, 0.36, 0.22, math.pi, 2 * math.pi, 12), Mh @ Mt(0, 2.25, 0) @ Mx(90), (40, 40, 44), 0.5, owner=owner)
        P_cash(sc, Mh @ Mt(0.6, 2.22, 0.0) @ My(20), owner=owner, n=1)                     # a bill sticks out of it
    return cb


def chair_cb(yaw):
    """A gold armchair carried in front of the body."""
    def cb(sc, Hd, owner):
        pos = (Hd @ np.array([0, 0, 0, 1.0]))[:3]
        Mh = Mt(*pos) @ My(yaw) @ Mt(1.2, -2.8, 1.6) @ Ms(0.7)
        G_ = w8.GOLD
        sc.add("box", (3.2, 0.5, 2.8, 0.15), Mh @ Mt(0, 2.2, 0), (170, 30, 40), 0.5, owner=owner)
        sc.add("box", (3.4, 0.4, 3.0, 0.1), Mh @ Mt(0, 1.9, 0), G_, 0.95, owner=owner)
        sc.add("box", (3.4, 3.6, 0.4, 0.15), Mh @ Mt(0, 3.9, -1.3), G_, 0.95, owner=owner)
        sc.add("box", (2.8, 3.0, 0.2, 0.1), Mh @ Mt(0, 3.9, -1.05), (170, 30, 40), 0.5, owner=owner)
        for sx in (-1.5, 1.5):
            for sz in (-1.2, 1.2):
                sc.add("cyl", (0.18, 0.12, 1.9, 8), Mh @ Mt(sx, 0.95, sz), G_, 0.95, owner=owner)
    return cb


# ================================================================ S02: the school yard
def _yard_xz(sx, depth, aim=(0.5, 7.0), azim=20.0, dist=38.0, hfov=12.85):
    """World (x, z) of a figure that should stand at screen x `sx` (0..1) and `depth` units behind the aim (S02a)."""
    a = math.radians(azim)
    off = (sx - 0.5) * 2.0 * (dist + depth) * math.tan(math.radians(hfov))
    return (aim[0] + math.cos(a) * off - math.sin(a) * depth, aim[1] - math.sin(a) * off - math.cos(a) * depth)


TK_S = _yard_xz(0.17, 9.0)             # Tiko alone at the left edge, further back
PICK = _yard_xz(0.40, 3.0)                     # the kid next to him who turns away (later: the thumb)
CAP_A = _yard_xz(0.62, 0.5)                     # captain A (jock) with the cookie
CAP_B = _yard_xz(0.76, 12.0)                    # captain B (nerd) pays $2
KID_A = _yard_xz(0.80, -4.0)                     # kid bought for 1 cookie
KID_B = _yard_xz(0.93, 11.0)                    # kid bought for $2
WAIT = [_yard_xz(0.52, 13.0), _yard_xz(0.60, 16.0)]     # the line that forms behind
JOCK = named(mfig.extra(31), "jock")
NERD = named(cast_ext.CAST["nerd"], "nerd")
PICKY = named(kit.KID, "kid")
KA = named(kit.KID2, "kid2")
KB = named(kit.KID4, "kid4")
WL1 = named(mfig.extra(21), "kid_w1")
WL2 = named(mfig.extra(25), "kid_w2")
T_SOLD_A, T_SOLD_B = 0.55, 1.05        # S02a: the two SOLD stamps


class _School(stages.SchoolShot):
    film = dict(focus="tiko")
    _cam_ = None

    def actors(self, t):
        return kit._actors_lively(self, t)

    def camera(self, t):
        pos, tgt, fov = self.CAM(t)
        return _cam(list(pos), list(tgt), fov, self.AP)


def _kid(fig, t, faces, xz, yaw, **kw):
    return (fig, simple(t, faces, x=xz[0], z=xz[1], yaw=yaw, y=SY, **kw))


class S02a(_School):
    """'At school, nobody picks the free kid.' Wide: the captains buy kids on the right, the line forms; Tiko alone by the
    pole on the left. Picture direction: the deals pull right, Tiko stands at the edge."""
    name, dur = "S02a", 1.6
    AP = 0.004
    CAM = CC.CineCam([CC.Seg("STATIC", 0.0, 1.6, (0.5, SY + 5.5, 7.0), dist=38.0, fov=44, azim=20.0, elev=12.0)])

    life2 = dict(
        look={"tiko": life2.gaze_keys([(0.0, "jock"), (0.62, "kid2", 0.3), (1.12, "kid4", 0.35)]),
              "kid": life2.gaze_keys([(0.0, "tiko"), (0.36, "jock", 0.5)]),
              "jock": life2.gaze_keys([(0.0, "kid2")]),
              "nerd": life2.gaze_keys([(0.0, "kid4")]),
              "kid2": life2.gaze_keys([(0.0, "jock")]),
              "kid4": life2.gaze_keys([(0.0, "nerd")]),
              "kid_w1": life2.gaze_keys([(0.0, "nerd"), (0.8, "jock", 0.4)]),
              "kid_w2": life2.gaze_keys([(0.0, "kid_w1"), (0.5, "jock", 0.4)])})
    acting = dict(
        intensity=1.2,
        # Tiko: "pick me" - up on the toes toward the deals, then the hope drains when the second kid is taken
        tiko=dict(moves=[(-0.2, "pose", dict(seq=[(0.15, "peer_r", 0.35), (0.62, dict(body_lean=-4.0, twist=-6.0, hpitch=-3.5,
                                                                                          hroll=2.0, pelvis_y=0.05), 0.35),
                                                    (1.22, dict(body_lean=-1.0, twist=-3.0, hpitch=1.0, hroll=-1.0), 0.0),
                                                    (1.62, "sigh", 0.3)], drift=0.08))],
                  faces=[(0.0, "_hope"), (1.18, ("_resigned", 0.8), 0.5)]),
        # the kid beside him: a look at Tiko, then the shoulder turns away toward the captain (he wants to be picked)
        kid=dict(moves=[(0.38, "pose", dict(seq=[(0.12, dict(twist=-4.0, hroll=-3.0)), (0.42, dict(twist=8.0, body_lean=-3.0,
                                                                                                   hroll=2.0), 0.6)]))],
                 faces=[(0.0, "neutral"), (0.45, ("smug", 0.5), 0.4)]),
        # captain A offers the cookie (arm keyed in cast), the body leans in and nods: deal
        jock=dict(moves=[(0.15, "pose", dict(seq=[(0.2, dict(body_lean=-3.5, twist=4.0, hpitch=2.0), 0.3),
                                                  (0.6, dict(body_lean=-1.0, twist=2.0, hpitch=-2.0), 0.6)])),
                         (0.62, "nod", dict(amp=0.8))],
                  faces=[(0.0, "smile"), (0.6, ("grin", 0.5), 0.3)]),
        nerd=dict(moves=[(0.55, "pose", dict(seq=[(0.25, dict(body_lean=-3.0, twist=-3.0), 0.3), (0.62, dict(body_lean=1.5), 0.4)]))],
                  faces=[(0.0, "serious"), (1.0, ("smile", 0.6), 0.3)]),
        kid2=dict(moves=[(0.58, "pose", dict(seq=[(0.1, dict(pelvis_y=-0.03)), (0.3, dict(body_lean=3.0, hpitch=-3.0, pelvis_y=0.04), 0.5)]))], faces=[(0.0, "neutral"), (0.6, "smile", 0.3)]),
        kid4=dict(moves=[(1.08, "proud", dict(amp=0.6))], faces=[(0.0, "neutral"), (1.1, "smile", 0.3)]))

    def cast(self, t):
        out = []
        pt = stand(t, None, [(0.0, "neutral")], x=TK_S[0], y=SY, z=TK_S[1], yaw=yaw_to(*TK_S, *CAP_A) - 25.0)
        out.append((TIKO, pt))
        # captain A: the cookie goes out (anticipation: the arm draws back a little first), kid2 takes it
        pa = stand(t, None, [(0.0, "smile")], x=CAP_A[0], y=SY, z=CAP_A[1], yaw=yaw_to(*CAP_A, *KID_A))
        ya = yaw_to(*CAP_A, *KID_A)
        pa.update(arms_at(t, [(0.0, dict(ra=22.0, rbend=60.0, rsplay=14.0)), (0.12, dict(ra=16.0, rbend=70.0, rsplay=14.0)),
                              (0.42, dict(ra=62.0, rbend=18.0, rsplay=6.0)), (0.56, dict(ra=58.0, rbend=20.0, rsplay=6.0)),
                              (0.9, dict(ra=20.0, rbend=40.0, rsplay=18.0))]))
        pa["lock_r"] = True                  # keyed arm (acting would blend it with the rest pose)
        if t < T_SOLD_A:
            pa["hold_r"] = cookie_cb(ya)
        out.append((JOCK, pa))
        pb = stand(t, None, [(0.0, "serious")], x=CAP_B[0], y=SY, z=CAP_B[1], yaw=yaw_to(*CAP_B, *KID_B))
        yb = yaw_to(*CAP_B, *KID_B)
        pb.update(arms_at(t, [(0.0, dict(ra=30.0, rbend=70.0, rsplay=12.0)), (0.62, dict(ra=26.0, rbend=76.0, rsplay=12.0)),
                              (0.95, dict(ra=64.0, rbend=16.0, rsplay=6.0)), (1.1, dict(ra=60.0, rbend=18.0, rsplay=6.0)),
                              (1.5, dict(ra=24.0, rbend=40.0, rsplay=16.0))]))
        pb["lock_r"] = True
        if t < T_SOLD_B:
            pb["hold_r"] = cash_cb(yb, n=2)
        out.append((NERD, pb))
        out.append(_kid(PICKY, t, [(0.0, "neutral")], PICK, 25.0))      # half to camera: Tiko and the captain both in reach
        pk = simple(t, [(0.0, "neutral")], x=KID_A[0], z=KID_A[1], yaw=yaw_to(*KID_A, *CAP_A), y=SY)
        pk.update(arms_at(t, [(0.0, dict(la=8.0, lbend=24.0)), (T_SOLD_A - 0.2, dict(la=12.0, lbend=26.0)),
                              (T_SOLD_A, dict(la=40.0, lbend=50.0)), (1.6, dict(la=38.0, lbend=52.0))]))
        pk["lock_l"] = True
        if t >= T_SOLD_A:
            pk["hold_l"] = cookie_cb(yaw_to(*KID_A, *CAP_A))
        out.append((KA, pk))
        pk2 = simple(t, [(0.0, "neutral")], x=KID_B[0], z=KID_B[1], yaw=yaw_to(*KID_B, *CAP_B), y=SY)
        pk2.update(arms_at(t, [(0.0, dict(ra=8.0, rbend=24.0)), (T_SOLD_B - 0.2, dict(ra=12.0, rbend=26.0)),
                               (T_SOLD_B, dict(ra=40.0, rbend=50.0)), (1.6, dict(ra=38.0, rbend=52.0))]))
        pk2["lock_r"] = True
        if t >= T_SOLD_B:
            pk2["hold_r"] = cash_cb(yaw_to(*KID_B, *CAP_B), n=2)
        out.append((KB, pk2))
        out.append((WL1, stand(t, None, [(0.0, "neutral")], x=WAIT[0][0], y=SY, z=WAIT[0][1], yaw=yaw_to(*WAIT[0], *CAP_A))))
        out.append((WL2, stand(t, None, [(0.0, "smile")], x=WAIT[1][0], y=SY, z=WAIT[1][1], yaw=yaw_to(*WAIT[1], *CAP_A))))
        return out

    def props(self, sc, t):
        for k in range(5):                                   # foreground fence posts (out of focus, bottom left)
            x = -14.0 + 3.6 * k
            sc.add("box", (0.5, 4.2, 0.5, 0.1), Mt(x, SY + 2.1, 22.0), (246, 246, 244), 0.6, owner="fg")
        sc.add("box", (16.0, 0.4, 0.4, 0.1), Mt(-7.0, SY + 3.6, 22.0), (246, 246, 244), 0.6, owner="fg")

    def overlays(self, img, t, info):
        cam = info["cam"]
        sold = lambda t0: max(0.0, t - t0)
        img, _ = price_tag(img, cam, head_world(info, "kid2"), "1 COOKIE", sold=sold(T_SOLD_A), size=TAG, lift=1.2, t=t)
        img, _ = price_tag(img, cam, head_world(info, "kid4"), "$2", sold=sold(T_SOLD_B), size=TAG, lift=3.2, t=t)
        img, _ = price_tag(img, cam, head_world(info, "kid"), "$5", size=TAG, t=t)
        img, _ = price_tag(img, cam, head_world(info, "jock"), "$40", size=TAG, t=t)
        img, _ = price_tag(img, cam, head_world(info, "nerd"), "$12", size=TAG, t=t)
        img, _ = price_tag(img, cam, head_world(info, "tiko"), "$0", size=TK_TAG, t=t)
        return img


TK_S2 = (-15.0, 9.0)                   # R2: 6 units further from the school wall (room for the camera)
SA, SS, SB = 115.0, 50.0, 20.0         # R2: the kid's thumb arm (left) up and out to the side, against the fence
PK_S2 = (-10.9, TK_S2[1] - 3.8)                  # the kid stands in front of Tiko (camera behind the kid)


class S02b(_School):
    """'"Free stuff's usually broken."' Close on Tiko over the kid's shoulder: the kid's thumb points up (to the buyers),
    snaps DOWN on "broken" (1.01). Tiko holds completely still, then one slow blink, the mouth goes a little crooked
    (resigned, not sad)."""
    name, dur = "S02b", 1.7
    AP = 0.010
    T_DOWN = 1.0
    CAM = CC.CineCam([CC.Seg("MICRO_DRIFT", 0.0, 1.7, (-13.4, SY + 7.5, TK_S2[1] - 1.4), dist=18.0, fov=52,
                             azim=160.0, elev=2.0, rate=0.4, side=-0.9)])   # R2: wider over the kid's back, the thumb free

    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, "kid")]),
                       "kid": life2.gaze_keys([(0.0, "tiko")])},
                 calm={"tiko": [(1.05, 1.5)]})
    acting = dict(
        intensity=0.8,
        # Tiko: still listening (small lift of the head when the kid speaks), then the verdict: no flinch - he freezes,
        # the air goes out after the blink (shoulders down a touch)
        tiko=dict(moves=[(0.0, "pose", dict(seq=[(0.25, dict(hpitch=-1.5, hroll=1.5), 0.6), (1.06, dict(hpitch=-1.2, hroll=1.5), 0.4),
                                                 (1.62, dict(hpitch=2.5, hroll=-1.0, body_lean=-1.0, pelvis_y=-0.02), 0.1)],
                                            drift=0.04))],
                  # R2 (QC M3): no smile at all - listening flat (mouth shut, a little hopeful brow), "broken" hits (brows
                  # up, eyes open, 0.35 s frozen), then the slow blink into hurt (inner brows up, mouth corners down)
                  faces=[(0.0, "_flat"), (1.06, ("_wide", 0.45), 0.15),
                         (1.42, ("sad", 0.75), 0.4)]),
        kid=dict(moves=[(0.0, "pose", dict(seq=[(0.2, dict(twist=10.0, hroll=-3.0), 0.5), (0.96, dict(twist=-4.0, hroll=4.0, body_lean=-2.0)),
                                                (1.15, dict(twist=-2.0, hroll=2.0), 0.4)]))]))

    def cast(self, t):
        pt = stand(t, None, [(0.0, "neutral")], x=TK_S2[0], y=SY, z=TK_S2[1], yaw=yaw_to(*TK_S2, *PK_S2) + 12.0)
        yk = yaw_to(*PK_S2, *TK_S2)
        pk = simple(t, [(0.0, "neutral")], x=PK_S2[0], z=PK_S2[1], yaw=yk, y=SY)
        # the thumb: arm out to the side (toward the buyers, off right), up ... a quick wind-up, then DOWN (0.15 s)
        pk.update(arms_at(t, [(0.0, dict(la=32.0, lsplay=26.0, lbend=40.0)), (0.36, dict(la=SA, lsplay=SS, lbend=SB)),
                              (0.86, dict(la=SA + 4.0, lsplay=SS, lbend=SB)), (0.94, dict(la=SA + 8.0, lsplay=SS, lbend=SB - 4.0)),
                              (self.T_DOWN + 0.12, dict(la=SA + 2.0, lsplay=SS + 4.0, lbend=SB)),
                              (1.7, dict(la=SA, lsplay=SS + 4.0, lbend=SB + 2.0))]))
        pk["lock_l"] = True
        flip = ss(self.T_DOWN - 0.03, self.T_DOWN + 0.12, t)
        pk["hold_l"] = thumb_cb(yk, flip, amax=165.0, zoff=-0.3, L=1.15, r=0.24)
        return [(TIKO, pt), (PICKY, pk)]

    def props(self, sc, t):
        pass

    def overlays(self, img, t, info):
        img, _ = price_tag(img, info["cam"], head_world(info, "tiko"), "$0", size=TK_TAG, t=t)
        return img


# ================================================================ G: Grandma's living room (new small set)
ROOM = dict(x0=-24.0, x1=26.0, z0=-16.0, z1=30.0, h=26.0)
SHELF = dict(x0=-5.5, x1=5.5, z0=-15.8, z1=-12.4)
MB_SHELF = (0.0, 9.0, -13.9)             # the music box on the middle board (bottom centre)
CHAIR = (13.0, -7.0)
LAMP = (-11.0, -9.0)
WALLP = (222, 200, 160)
WOOD = (150, 98, 58)
WOOD_D = (110, 70, 40)


def oma_room(sc):
    R = ROOM
    box(sc, R["x0"] - 2, -0.8, R["z0"] - 2, R["x1"] + 2, 0.0, R["z1"] + 2, (156, 108, 70), 0.4, MAT_TILE, layer=0, step=4.0)
    box(sc, R["x0"], 0.0, R["z0"] - 0.8, R["x1"], R["h"], R["z0"], WALLP, 0.25, MAT_MATTE)                     # back wall
    box(sc, R["x0"] - 0.8, 0.0, R["z0"], R["x0"], R["h"], R["z1"], (214, 190, 150), 0.25, MAT_MATTE)          # left wall
    box(sc, R["x1"], 0.0, R["z0"], R["x1"] + 0.8, R["h"], R["z1"], (214, 190, 150), 0.25, MAT_MATTE)          # right wall
    for x in np.arange(R["x0"] + 1.5, R["x1"], 3.0):                                                           # wallpaper stripes
        box(sc, float(x), 0.0, R["z0"] - 0.02, float(x) + 0.5, R["h"], R["z0"] + 0.02, (208, 184, 142), 0.2, MAT_MATTE)
    box(sc, R["x0"], 0.0, R["z0"], R["x1"], 1.3, R["z0"] + 0.35, (246, 240, 228), 0.5)                        # skirting
    box(sc, R["x0"], 8.4, R["z0"], R["x1"], 8.9, R["z0"] + 0.3, (246, 240, 228), 0.5)                         # dado rail
    window_1x4x3(sc, 14.0, 8.0, R["z0"], (246, 240, 228), glass=(200, 220, 236))
    for sg in (-1, 1):                                                                                         # curtains (warm red)
        box(sc, 14.0 + sg * 5.6 - 1.1, 5.0, R["z0"] + 0.4, 14.0 + sg * 5.6 + 1.1, 17.8, R["z0"] + 1.4, (176, 64, 52), 0.3, MAT_MATTE)
    # the bookcase (the music box sits on its middle board)
    S = SHELF
    box(sc, S["x0"], 0.0, S["z0"], S["x1"], 18.0, S["z0"] + 0.4, WOOD_D, 0.5)
    for x in (S["x0"], S["x1"] - 0.6):
        box(sc, x, 0.0, S["z0"], x + 0.6, 18.0, S["z1"], WOOD, 0.55)
    for y in (0.4, 4.6, 8.6, 13.2, 17.6):
        box(sc, S["x0"], y - 0.4, S["z0"], S["x1"], y, S["z1"], WOOD, 0.55)
    cols = [(196, 70, 60), (60, 120, 110), (226, 186, 90), (70, 96, 150), (150, 110, 70)]
    for row, y in enumerate((0.4, 4.6, 13.2)):
        x = S["x0"] + 0.9
        k = 0
        while x < S["x1"] - 1.4:
            w = 0.6 + 0.35 * ((k * 7 + row) % 3)
            hgt = 3.0 + 0.4 * ((k * 5 + row) % 3) if row < 2 else 3.4
            box(sc, x, y, S["z0"] + 0.6, x + w, y + hgt, S["z1"] - 0.4, cols[(k + row) % 5], 0.5)
            x += w + 0.08
            k += 1
    for x in (-3.8, 3.6):                                                                                      # photo frames beside the box
        box(sc, x - 0.8, 8.6, -14.6, x + 0.8, 10.6, -14.3, (190, 150, 80), 0.8)
        box(sc, x - 0.6, 8.8, -14.31, x + 0.6, 10.4, -14.25, (210, 196, 170), 0.3, MAT_MATTE)
    # the armchair (her knitting with purple wool on the seat)
    cx, cz = CHAIR
    Mc = Mt(cx, 0, cz) @ My(-25.0)
    chairc = (120, 140, 90)
    for (sx, sy, sz, px, py, pz) in ((7.0, 3.6, 6.4, 0, 1.8, 0), (7.0, 7.0, 1.6, 0, 6.6, -2.6), (1.4, 5.0, 6.4, -3.6, 3.6, 0),
                                     (1.4, 5.0, 6.4, 3.6, 3.6, 0)):
        sc.add("box", (sx, sy, sz, 0.6), Mc @ Mt(px, py, pz), chairc, 0.3, mat=MAT_MATTE)
    sc.add("box", (5.6, 0.9, 4.6, 0.4), Mc @ Mt(0, 4.0, 0.6), (140, 160, 108), 0.3, mat=MAT_MATTE)            # cushion
    sc.add("sph", (), Mc @ Mt(1.0, 5.0, 1.4) @ Ms(0.95), w8.PURPLE, 0.3, mat=MAT_MATTE)                      # ball of wool
    sc.add("box", (2.6, 0.25, 1.6, 0.1), Mc @ Mt(-0.9, 4.6, 1.2) @ My(20), w8.PURPLE, 0.3, mat=MAT_MATTE)    # knitted piece
    for a in (-12, 14):
        sc.add("cyl", (0.07, 0.07, 3.4, 6), Mc @ Mt(-0.6, 4.8, 1.3) @ My(a) @ Mz(80), (220, 220, 226), 0.9)    # needles
    # rug, side table with a doily, floor lamp, a clock on the wall, a plant
    sc.add("cyl", (9.0, 9.0, 0.15, 40), Mt(2.0, 0.08, -2.0) @ Ms(1.0, 1.0, 0.7), (170, 70, 50), 0.2, mat=MAT_MATTE, layer=0)
    sc.add("cyl", (6.6, 6.6, 0.17, 40), Mt(2.0, 0.09, -2.0) @ Ms(1.0, 1.0, 0.7), (214, 160, 90), 0.2, mat=MAT_MATTE, layer=0)
    sc.add("cyl", (2.2, 2.2, 0.4, 24), Mt(20.0, 6.0, -10.0), WOOD, 0.6)
    sc.add("cyl", (0.4, 0.5, 6.0, 10), Mt(20.0, 3.0, -10.0), WOOD_D, 0.6)
    lx, lz = LAMP
    sc.add("cyl", (1.6, 1.8, 0.4, 20), Mt(lx, 0.2, lz), (60, 50, 40), 0.6)
    sc.add("cyl", (0.18, 0.18, 15.0, 8), Mt(lx, 7.7, lz), (60, 50, 40), 0.7)
    sc.add("cyl", (1.6, 2.6, 2.8, 20), Mt(lx, 16.2, lz), (250, 220, 170), 0.3, mat=MAT_MATTE)
    sc.add("sph", (), Mt(lx, 15.4, lz) @ Ms(0.8), (255 * 2, 214 * 2, 150 * 2), 0.5, mat=MAT_EMIT, shadow=False)
    sc.add("cyl", (2.2, 2.2, 0.4, 32), Mt(-14.0, 17.0, ROOM["z0"] + 0.2) @ Mx(90), (240, 234, 220), 0.6)
    sc.add("cyl", (2.5, 2.5, 0.3, 32), Mt(-14.0, 17.0, ROOM["z0"] + 0.1) @ Mx(90), (120, 80, 40), 0.7)
    w8.clock_hands(sc, Mt(-14.0, 17.0, ROOM["z0"] + 0.45), 4, 10, 1.8)
    for (x, z, s_) in ((-20.0, -12.0, 1.0), (22.0, 2.0, 0.9)):
        sc.add("cyl", (1.3 * s_, 1.0 * s_, 2.4 * s_, 16), Mt(x, 1.2 * s_, z), (196, 110, 70), 0.5)
        for k in range(7):
            a = k * 0.9
            sc.add("sph", (), Mt(x + 0.9 * s_ * math.cos(a), (3.0 + 0.6 * (k % 3)) * s_, z + 0.9 * s_ * math.sin(a)) @ Ms(1.0 * s_, 1.5 * s_, 1.0 * s_),
                   (64, 130, 60), 0.4, mat=MAT_MATTE)


L_OMA = w8.with_points(kit.L_IN, [((LAMP[0], 15.0, LAMP[1] + 1.0), (1.0, 0.74, 0.45), 2.4, 34.0),
                                  ((14.0, 12.0, ROOM["z0"] + 4.0), (1.0, 0.86, 0.66), 1.6, 40.0)])
L_OMA.key_c = np.array((1.0, 0.80, 0.58)) * 2.2               # warm key (about 2700 K), rim on the hair
L_OMA.rim_c = np.array((1.0, 0.74, 0.46)) * 1.3
FILM_OMA = dict(air=0.024, dust=60, grad=0.14, haze=(150, 190, 235), haze_k=0.0030, haze_max=0.16, rays=0.28,
                ray_col=(170, 210, 255), lift=(0.030, 0.016, 0.008), gain=(1.03, 1.00, 0.96), sh=(1.07, 1.00, 0.95),
                hi=(0.95, 1.00, 1.06), sat=1.05, con=1.07, hal=0.20, dof=0.9, grain=2.4)


class _Oma(kit.DShot):
    set_name = "ep9_oma_v1"
    light = L_OMA
    sky = kit.SKY_IN
    shadow_center = (0, 0, -4)
    film = FILM_OMA

    def build_set(self, sc):
        oma_room(sc)

    def actors(self, t):
        return kit._actors_lively(self, t)

    def camera(self, t):
        pos, tgt, fov = self.CAM(t)
        return _cam(list(pos), list(tgt), fov, self.AP)


T_ZERO, T_GLOW1 = 0.80, 1.80           # G01: "zero" (V09 w0.84) pops the tag, first warm glow


def glow_pulse(t, t0, dur=0.45, peak=1.0):
    if t < t0:
        return 0.0
    u = (t - t0) / dur
    return peak * (ss(0.0, 0.25, u) * (1.0 - ss(0.45, 1.0, u)))


class G01(_Oma):
    """'The only other zero I know is Grandma's music box.' The room is empty, the clock ticks; a slow dolly from the
    bookcase onto the box. $0 pops over it on "zero", a first warm glow at 1.8 s (the seed)."""
    name, dur = "G01", 3.0
    AP = 0.012
    CAM = CC.CineCam([CC.Seg("EMOTIONAL_PUSH_IN", 0.0, 3.0, lambda t: (0.0, lerp(9.8, 10.4, ss(0.0, 3.0, t)), MB_SHELF[2]),
                             dist=17.0, fov=34, azim=10.0, elev=4.0, push=0.40, rate=0.0)])   # R2: box big from frame 0

    def glow(self, t):
        return glow_pulse(t, T_GLOW1, 0.5, 0.55)

    def props(self, sc, t):
        P_musicbox(sc, Mt(*MB_SHELF), glow=self.glow(t))
        # foreground (left, out of focus): the lamp's stand and a plant on a stool give the dolly depth
        sc.add("cyl", (1.6, 1.4, 4.4, 16), Mt(-4.6, 2.2, 3.0), (90, 60, 40), 0.5, owner="fg")
        for k in range(9):
            a = k * 0.8
            sc.add("sph", (), Mt(-4.6 + 1.2 * math.cos(a), 5.6 + 0.9 * (k % 3), 3.0 + 1.2 * math.sin(a)) @ Ms(1.2, 1.8, 1.2),
                   (60, 124, 56), 0.4, mat=MAT_MATTE, owner="fg")

    def overlays(self, img, t, info):
        cam = info["cam"]
        pop = max(0.0, (t - T_ZERO) / 0.28)
        img = warm_glow(img, cam.world_to_screen(np.array(MB_SHELF) + np.array([0, 1.4, 0]))[0], 0.5 * self.glow(t), radius=260)
        return musicbox_tag(img, cam, MB_SHELF, glow=self.glow(t), pop=pop, size=TAG, lift=2.6, t=t)


OMA_P = (3.0, -4.0)
T_PRICELESS, T_LOOKUP, T_WINK = 0.62, 0.80, 1.02


class G02a(_Oma):
    """'She says it's priceless.' Grandma with the box in her hands at chest height, her face in the upper half. She
    strokes the lid, on "priceless" the $0 glows warm; she looks up from the box to us (to Tiko) and winks."""
    name, dur = "G02a", 1.3
    AP = 0.010
    CAM = CC.CineCam([CC.Seg("STATIC", 0.0, 1.3, (OMA_P[0], 6.4, OMA_P[1]), dist=19.0, fov=26, azim=-10.0, elev=6.0)])

    def box_pos(self, info):
        out = info["info"]["grandma"][0]
        hr, hl = np.asarray(out["hand_r"]), np.asarray(out["hand_l"])
        c = (hr + hl) / 2
        return c

    life2 = dict(look={"grandma": life2.gaze_keys([(0.0, (OMA_P[0] - 0.4, 6.6, OMA_P[1] + 2.0)), (T_LOOKUP, None, 0.32)])},
                 cfg={"grandma": dict(energy=0.5)})
    acting = dict(
        intensity=0.8,
        # Grandma: tenderness, a secret she enjoys - head bowed to the box, then she lifts it (head leads, body follows),
        # the wink, a small proud settle
        grandma=dict(profile=dict(tempo=0.75, size=0.8, react=0.32, weight=1, hips=0.10, tilt=3.0, lean=-1.5,
                                  rest=dict(ra=4.0, la=4.0, rbend=22.0, lbend=22.0), splay=(22.0, 22.0)),
                     moves=[(0.0, "pose", dict(seq=[(0.0, dict(hpitch=7.0, hroll=4.0, body_lean=-1.5), 0.7),
                                                    (T_LOOKUP + 0.18, dict(hpitch=-1.5, hroll=5.5, body_lean=0.5)),
                                                    (T_WINK + 0.1, dict(hpitch=-2.0, hroll=7.5, body_lean=1.0), 0.2)],
                                               drift=0.05))],
                     faces=[(0.0, "_softsmile"), (T_PRICELESS, ("smile", 0.9), 0.4), (T_WINK, "_wink", 0.12),
                            (T_WINK + 0.26, "_softsmile", 0.2)]))

    def glow(self, t):
        return glow_pulse(t, T_PRICELESS, 0.7, 1.35)            # R2: the box clearly lights up on "priceless"

    def cast(self, t):
        p = stand(t, None, [(0.0, "smile")], x=OMA_P[0], y=0.0, z=OMA_P[1], yaw=-8.0)
        # both hands hold the box at chest height; the left hand strokes the lid twice (keyed here: the arms carry a prop)
        stroke = arms_at(t, [(0.0, dict(la=36.0, lbend=58.0, lsplay=-2.0)), (0.22, dict(la=44.0, lbend=46.0, lsplay=4.0)),
                             (0.5, dict(la=38.0, lbend=56.0, lsplay=-4.0)), (0.74, dict(la=45.0, lbend=46.0, lsplay=4.0)),
                             (1.02, dict(la=37.0, lbend=56.0, lsplay=-2.0)), (1.3, dict(la=37.0, lbend=56.0, lsplay=-2.0))])
        p.update(ra=34.0, rbend=58.0, rsplay=-2.0, rh=-10.0, **stroke)
        p["hold_r"] = self.box_cb()
        p["lock_l"] = True
        return [(GRANDMA, p)]

    def box_cb(self):
        def cb(sc, Hd, owner):
            pos = (Hd @ np.array([0, 0, 0, 1.0]))[:3]
            Mb = Mt(*pos) @ My(-8.0) @ Mt(1.45, -0.9, 0.35) @ Ms(0.72)
            self._box = (Mb @ np.array([0, 0, 0, 1.0]))[:3]
            self._front = (Mb @ np.array([0, 0.2, 1.3, 1.0]))[:3]      # R2: the tag hangs on the box's own front
            P_musicbox(sc, Mb, owner=owner, glow=self.glow(self._t))
        return cb

    def scene(self, t):
        self._t = t
        return super().scene(t)

    def overlays(self, img, t, info):
        cam = info["cam"]
        g = self.glow(t)
        b = getattr(self, "_box", None)
        if b is not None:
            img = warm_glow(img, cam.world_to_screen(np.asarray(b) + np.array([0, 1.4, 0]))[0], 0.6 * g, radius=230)
            # R2 (QC M4): the $0 sits on the box itself (not beside Grandma's shoulder) - it is the box's price
            img = musicbox_tag(img, cam, self._front, glow=g, pop=1.0, size=TAG, lift=0.0, t=t)
        return img


TK_G = (6.0, 4.0)


class G02b(_Oma):
    """'Grandma's weird.' Tiko close, skeptical (left half of the frame, looking off left to Grandma): brow up, mouth
    to the side; eyes narrow; on "weird" (0.40) the eyes roll up and to the right, the head tilts; half a sigh."""
    name, dur = "G02b", 1.0
    AP = 0.012
    T_ROLL = 0.38
    CAM = CC.CineCam([CC.Seg("EMOTIONAL_LOCK", 0.0, 1.0, (TK_G[0], 7.5, TK_G[1]), dist=14.0, fov=28, azim=15.0, elev=2.0,
                             rate=0.2, side=1.0)])
    OMA_OFF = (TK_G[0] - 12.0, 9.0, TK_G[1] - 4.0)
    ROLL_TO = (TK_G[0] + 1.5, 13.0, TK_G[1] + 6.0)

    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, OMA_OFF), (T_ROLL, ROLL_TO, 0.4), (0.84, OMA_OFF, 0.4)])},
                 calm={"tiko": [(0.0, 0.3)]})
    acting = dict(
        intensity=1.3,
        tiko=dict(moves=[(-0.3, "pose", dict(seq=[(0.3, dict(hroll=-2.0, hpitch=1.0, body_lean=1.0), 0.15),
                                                  (0.3 + T_ROLL, dict(hroll=5.0, hpitch=-3.0, body_lean=1.5, twist=2.0)),
                                                  (0.3 + T_ROLL + 0.3, dict(hroll=6.0, hpitch=-2.0, body_lean=1.8, twist=2.0), 0.1),
                                                  (1.32, dict(hroll=4.0, hpitch=2.5, body_lean=-1.0, pelvis_y=-0.03), 0.2)],
                                             drift=0.05))],
                  faces=[(0.0, ("_skeptic", 0.4)), (0.06, "_skeptic", 0.3), (0.2, ("_narrow", 1.0), 0.25),
                         (T_ROLL + 0.08, ("_skeptic", 1.0), 0.3), (0.8, ("_resigned", 0.6), 0.25)]))

    def cast(self, t):
        return [(TIKO, stand(t, None, [(0.0, "neutral")], x=TK_G[0], y=0.0, z=TK_G[1], yaw=0.0))]

    def overlays(self, img, t, info):
        img, _ = price_tag(img, info["cam"], head_world(info, "tiko"), "$0", size=TK_TAG, t=t)
        return img


# ================================================================ B01 / B02: the billionaire moves in (villa, day)
BILL_TAG = "$9,999,999,999,999,999"
BL = (6.0, 22.0)                       # Bill on the sidewalk in front of the gate
LIMO = (9.0, 11.6)
MOVER = (-6.0, 22.0)                   # R2: in front of the van side, left of Bill (not hidden behind him)
VAN = (-14.0, 14.6)                    # R2: van centre (forward -x, the open back at x = -2.95, side to the camera)


def bill_tag(img, cam, head, size=TAG, t=0.0, overflow=True):
    """Bill's tag: so long it runs out of the frame on the right (no clamping)."""
    (x, y), z = cam.world_to_screen(np.asarray(head, float) + np.array([0.0, 2.2, 0.0]))
    if z <= 0.2:
        return img
    spr = w9._tag_sprite(BILL_TAG, size)
    sw = math.sin(t * 2.3 + head[0]) * 2.0
    cx = x + spr.shape[1] * 0.5 - size * 0.9 if overflow else x
    return w9._blit(img, spr, cx, y - spr.shape[0] * 0.5, 1.0, sw, 1.0)


def van(sc, x, z, yaw=0.0, owner="env"):
    """A small moving van (box body + cab) - package A builds its own P_van; this one only stands in the background."""
    M_ = Mt(x, 0, z) @ My(yaw)
    sc.add("box", (7.4, 8.6, 14.0, 0.4), M_ @ Mt(0, 6.0, -2.0), (240, 240, 236), 0.5, owner=owner)
    sc.add("box", (7.2, 6.0, 5.0, 0.6), M_ @ Mt(0, 4.6, 7.4), (230, 120, 40), 0.6, owner=owner)
    sc.add("box", (6.6, 2.4, 0.2, 0.2), M_ @ Mt(0, 6.6, 9.95), (60, 80, 100), 0.95, MAT_GLASS, owner=owner)
    sc.add("box", (7.5, 1.4, 14.1, 0.1), M_ @ Mt(0, 3.2, -2.0), (230, 120, 40), 0.6, owner=owner)
    for wz in (-6.0, 7.0):
        for sx in (-1, 1):
            sc.add("cyl", (1.6, 1.6, 1.0, 18), M_ @ Mt(sx * 3.5, 1.6, wz) @ Mz(90), (30, 30, 32), 0.4, owner=owner)
    sc.add("box", (6.6, 0.3, 5.0, 0.1), M_ @ Mt(0, 1.2, -11.5) @ Mx(-14), (150, 150, 156), 0.6, owner=owner)      # ramp


class _Villa(w8.Villa):
    film = dict(focus="bill")

    def actors(self, t):
        return kit._actors_lively(self, t)

    def camera(self, t):
        pos, tgt, fov = self.CAM(t)
        return _cam(list(pos), list(tgt), fov, self.AP)


class B01(_Villa):
    """'Then a billionaire moved in.' He has just stepped out of the limo (door open): stretches, breathes in, opens his
    arms - the whole street is his. The movers carry a gold chair behind him; his tag runs out of the frame."""
    name, dur = "B01", 1.2
    AP = 0.005
    # R2 (Schnitt "moved in" not in the picture): further round to the right - the van side, its open back with boxes and
    # the mover with the gold chair lie between the camera-left edge and Bill
    CAM = CC.CineCam([CC.Seg("STATIC", 0.0, 1.2, (0.0, WY + 7.2, BL[1] - 1.0), dist=32.0, fov=40, azim=60.0, elev=3.0)])

    life2 = dict(look={"bill": life2.gaze_keys([(0.0, (BL[0] - 10.0, WY + 11.0, BL[1] + 16.0)),
                                                 (0.55, (BL[0] + 4.0, WY + 12.0, BL[1] + 20.0), 0.4)]),
                       "mover": life2.gaze_keys([(0.0, "bill")])})
    acting = dict(
        intensity=1.2,
        # Bill: owner's arrival - dip (anticipation), the chest rises with a big breath, arms open low and wide (not
        # over the head), chin up, holds it (moving hold), settles proud
        bill=dict(moves=[(0.0, "pose", dict(seq=[(0.12, dict(body_lean=-1.5, hpitch=2.0, pelvis_y=-0.04, ra=-2.0, la=-2.0)),
                                                 (0.5, dict(body_lean=5.0, hpitch=-6.0, hroll=-3.0, pelvis_y=0.05, ra=34.0, la=36.0,
                                                            rsplay=30.0, lsplay=32.0, rbend=24.0, lbend=26.0, rh=-30.0, lh=30.0)),
                                                 (0.62, dict(body_lean=5.6, hpitch=-6.8, hroll=-3.4, pelvis_y=0.06, ra=37.0, la=39.0,
                                                             rsplay=32.0, lsplay=34.0, rbend=22.0, lbend=24.0, rh=-30.0, lh=30.0), 0.5)],
                                            drift=0.10))],
                  faces=[(0.0, "smug"), (0.42, ("_greedy", 1.0), 0.4)]),
        mover=dict(moves=[(0.3, "weight", dict(to=-1, amp=0.8))], faces=[(0.0, "serious")]))

    def cast(self, t):
        pb = stand(t, None, [(0.0, "smug")], x=BL[0], y=WY, z=BL[1], yaw=20.0)
        pm = stand(t, None, [(0.0, "serious")], x=MOVER[0], y=WY, z=MOVER[1], yaw=45.0)
        pm.update(ra=30.0, la=30.0, rbend=50.0, lbend=50.0, rsplay=6.0, lsplay=6.0)
        pm["hold_r"] = chair_cb(45.0)
        pm["lock_l"] = True
        return [(BILL, pb), (named(mfig.WORKER, "mover"), pm)]

    def more(self, sc, t):
        w8.limo(sc, LIMO[0], LIMO[1], yaw=115.0)
        sc.add("box", (0.3, 4.2, 5.4, 0.2), Mt(LIMO[0] - 4.0, 4.6, LIMO[1] - 6.2) @ My(-60.0) @ Mt(0, 0, 2.7), (22, 22, 26), 0.9)  # open door
        # R2 (Schnitt): the moving van (package A's P_van) behind the mover, its open back toward Bill; boxes everywhere
        Mv = Mt(VAN[0], WY, VAN[1]) @ My(180.0)
        act9a.P_van(sc, Mv, owner="env")
        rx = VAN[0] + 11.05                                                                      # the open back
        sc.add("box", (0.12, 10.4, 8.0, 0.05), Mt(rx, WY + 9.3, VAN[1]), (44, 38, 34), 0.3, mat=MAT_MATTE, shadow=False)
        for (bx, by, bz) in ((-0.9, 4.2, -2.0), (-0.9, 4.2, 1.6), (-0.9, 6.6, -0.4), (-0.9, 9.0, -2.2)):
            sc.add("box", (1.6, 2.3, 2.4, 0.1), Mt(rx + bx, WY + by, VAN[1] + bz), (196, 160, 110), 0.3, mat=MAT_MATTE)
        sc.add("box", (5.0, 0.3, 4.6, 0.1), Mt(rx + 2.4, WY + 1.6, VAN[1]) @ Mz(-34.0), (150, 150, 156), 0.6)    # ramp
        for k, (bx, bz, st) in enumerate(((-10.5, 21.0, 0), (-10.5, 21.0, 1), (-12.0, 23.5, 0), (-1.5, 24.0, 0))):
            sc.add("box", (2.6, 2.2, 2.6, 0.1), Mt(bx, WY + 1.1 + 2.2 * st, bz) @ My(8 * k), (196, 160, 110), 0.3, mat=MAT_MATTE)
            sc.add("box", (2.64, 0.3, 0.5, 0.02), Mt(bx, WY + 2.15 + 2.2 * st, bz) @ My(8 * k), (170, 130, 80), 0.3,
                   mat=MAT_MATTE, shadow=False)                                                 # tape

    def overlays(self, img, t, info):
        cam = info["cam"]
        img, _ = price_tag(img, cam, head_world(info, "mover"), "$15", size=TAG, t=t)
        return bill_tag(img, cam, head_world(info, "bill"), size=TAG, t=t)


class B02(_Villa):
    """'His hobby? Buying people.' Close: he fans a bundle of cash, the eyes scan the houses left to right, the brows go
    up, the bundle comes up - punch-in on "Buying" (0.48)."""
    name, dur = "B02", 1.4
    AP = 0.006
    T_BUY = 0.48
    BP = (BL[0], BL[1])
    CAM = CC.CineCam([CC.Seg("COMEDIC_PUNCH_IN", 0.0, 1.4, (BL[0], WY + 7.0, BL[1]), dist=15.0, fov=30, azim=-10.0, elev=2.0, side=-0.9,
                             snap_at=0.48, snap=0.14, zoom=0.80)])

    life2 = dict(look={"bill": life2.gaze_keys([(0.0, (BL[0] - 16.0, WY + 9.0, BL[1] + 14.0)),
                                                 (0.12, (BL[0] + 16.0, WY + 9.0, BL[1] + 14.0), 0.36),
                                                 (0.6, (BL[0] - 2.0, WY + 8.0, BL[1] + 14.0), 0.22)])})
    acting = dict(
        intensity=1.2,
        bill=dict(moves=[(0.0, "pose", dict(seq=[(0.1, dict(twist=-3.0, hroll=-1.5, body_lean=2.0), 0.2),
                                                 (0.42, dict(twist=3.0, hroll=2.0, body_lean=1.0, hpitch=1.0)),
                                                 (0.6, dict(twist=1.0, hroll=-2.0, body_lean=-2.5, hpitch=-2.0, pelvis_y=0.03), 0.6)],
                                            drift=0.08))],
                  faces=[(0.0, "smug"), (0.42, ("_greedy", 1.0), 0.25)]))

    def cast(self, t):
        pb = stand(t, None, [(0.0, "smug"), (self.T_BUY + 0.04, "money")], x=BL[0], y=WY, z=BL[1], yaw=-8.0)
        # the bundle hand: waist -> chest (anticipation down first), the fan opens on "Buying"
        a = arms_at(t, [(0.0, dict(ra=44.0, rbend=66.0, rsplay=2.0)), (0.36, dict(ra=40.0, rbend=62.0, rsplay=2.0)),
                        (0.58, dict(ra=50.0, rbend=84.0, rsplay=6.0)), (0.7, dict(ra=48.0, rbend=82.0, rsplay=6.0)),
                        (1.4, dict(ra=49.0, rbend=83.0, rsplay=6.0))])
        pb.update(rh=-20.0, **a)
        fan = keyed(t, [(0.0, 18.0), (0.44, 20.0), (0.62, 70.0), (1.4, 72.0)])
        pb["hold_r"] = cash_cb(-8.0, n=7, fan=fan, up=keyed(t, [(0.0, 162.0), (0.6, 158.0), (1.4, 156.0)]))
        return [(BILL, pb)]

    def acting_at(self, t):                   # the dollar eyes of "money" are a meme overlay: stand() draws that face
        if t >= self.T_BUY:
            spec = dict(self.acting["bill"])
            spec.pop("faces")
            return {"bill": spec}
        return None

    def more(self, sc, t):
        w8.limo(sc, LIMO[0], LIMO[1], yaw=90.0)

    def overlays(self, img, t, info):
        return bill_tag(img, info["cam"], head_world(info, "bill"), size=TAG, t=t)


# ================================================================ B06: the mayor (town hall square by day)
ZF = kit.SE.BANK["zf"]
MY_P = (1.5, ZF + 1.6)                 # the mayor on the top step
MY_Y = WY + 1.2
BL6 = (-3.6, ZF + 9.0)                 # Bill below, left, half cut by the frame


class B06(w8.Hall):
    """'Then the mayor.' The mayor at the top of the town hall steps reaches out, hesitant ... takes the money case
    (0.30), SOLD on "mayor" (0.55), a small thankful bow. Bill below in the left foreground, half in frame."""
    name, dur = "B06", 0.8
    set_name = "ep9_square_day_v1"
    AP = 0.006
    T_TAKE, T_SOLD = 0.30, 0.55
    light = kit.L_DAY
    sky = kit.SKY_DAY
    film = dict(focus="mayor")
    # R2 (Schnitt): from Bill's right side - the mayor's face and the case open to the camera, Bill only a profile at the edge
    CAM = CC.CineCam([CC.Seg("STATIC", 0.0, 0.8, (MY_P[0] - 2.6, MY_Y + 5.0, MY_P[1] + 2.0), dist=26.0, fov=36, azim=32.0,
                             elev=-4.0)])

    life2 = dict(look={"mayor": life2.gaze_keys([(0.0, "bill"), (0.36, (MY_P[0] - 1.0, MY_Y + 6.0, MY_P[1] + 3.0), 0.2),
                                                  (0.58, "bill", 0.2)]),
                       "bill": life2.gaze_keys([(0.0, "mayor")])})
    acting = dict(
        intensity=1.1,
        mayor=dict(moves=[(0.0, "pose", dict(seq=[(0.0, dict(body_lean=1.5, hpitch=-1.0, hroll=-2.0)),
                                                  (0.25, dict(body_lean=-3.0, hpitch=2.0, hroll=1.0, twist=-4.0)),
                                                  (0.5, dict(body_lean=-1.0, hpitch=0.0, twist=-2.0)),
                                                  (0.7, dict(body_lean=-4.5, hpitch=6.0, hroll=-1.0, twist=-2.0), 0.1)]))],
                   faces=[(0.0, ("_hope", 0.6)), (0.3, ("smile", 1.0), 0.3)]),
        bill=dict(moves=[(0.32, "pose", dict(seq=[(0.2, "chest_out", 0.3)]))], faces=[(0.0, "smug")]))

    def build_set(self, sc):
        w8.w7.E.Town5.build_set(self, sc)
        w8.square8_extras(sc)

    def actors(self, t):
        return kit._actors_lively(self, t)

    def clock_time(self, t):
        return (10, 10)

    def cast(self, t):
        ym = yaw_to(*MY_P, *BL6) * 0.6
        pm = stand(t, None, [(0.0, "smile")], x=MY_P[0], y=MY_Y, z=MY_P[1], yaw=ym)
        pm.update(arms_at(t, [(0.0, dict(la=24.0, lbend=40.0, lsplay=12.0)), (0.22, dict(la=58.0, lbend=24.0, lsplay=8.0)),
                              (self.T_TAKE, dict(la=60.0, lbend=24.0, lsplay=8.0)), (0.6, dict(la=38.0, lbend=62.0, lsplay=8.0)),
                              (0.8, dict(la=36.0, lbend=66.0, lsplay=8.0))]))
        yb = yaw_to(*BL6, *MY_P)
        pb = stand(t, None, [(0.0, "smug")], x=BL6[0], y=WY, z=BL6[1], yaw=yb)
        pb.update(arms_at(t, [(0.0, dict(ra=74.0, rbend=20.0, rsplay=14.0)), (self.T_TAKE, dict(ra=78.0, rbend=16.0, rsplay=14.0)),
                              (0.6, dict(ra=12.0, rbend=24.0, rsplay=26.0)), (0.8, dict(ra=8.0, rbend=24.0, rsplay=27.0))]))
        pm["lock_l"] = True                  # keyed arms: acting must not blend them with the rest pose
        pb["lock_r"] = True
        if t < self.T_TAKE:                  # the hand-over happens on the camera side (Bill's right, the mayor's left)
            pb["hold_r"] = case_cb(yb)
        else:
            pm["hold_l"] = case_cb(ym)
        return [(MAYOR, pm), (BILL, pb)]

    def more8(self, sc, t):
        pass

    def camera(self, t):
        pos, tgt, fov = self.CAM(t)
        return _cam(list(pos), list(tgt), fov, self.AP)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img, _ = price_tag(img, cam, head_world(info, "mayor"), "$2,000,000", sold=max(0.0, t - self.T_SOLD), size=TAG, t=t)
        return img


SHOTS = [S02a(), S02b(), G01(), G02a(), G02b(), B01(), B02(), B06()]
