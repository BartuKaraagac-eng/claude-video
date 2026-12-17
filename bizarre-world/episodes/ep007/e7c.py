"""EP007 act C: the screens die, the lamps turn violet, the portal over town hall, the town looks up, the shadows pour
out, the cap guy, FINAL QUEST COMPLETED, 65 -> 100, HIDDEN CLASS: SHADOW MONARCH, the bow, the mayor outranked, the
shadows become people again, the baker and his kids, SYSTEM OFFLINE, the closing shot. Lengths from t7."""
import copy
import math

import numpy as np

import w7
import t7
import vfx
import core
import kit
import sysui
import ep5u as E
import looks7
import t10 as T10
import t2a
from h5 import CAST
from w7 import TIKO, MAYOR, AXEL, SISTER, stand, lerp, ss, _cam, act, spring, gaze, WY, VIOLET, VIOLET_L, Mt, My, Ms, TC

L, D = t7.L, t7.dur
TX_, TZ_ = TC
TY = w7.floor_y(TZ_)
PC = w7.PORTAL_C


def yaw_to(a, b):
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))


# ------------------------------------------------------------------ the crowd of shadows (and the people they were)
def _crowd():
    rng = np.random.default_rng(77)
    people = [CAST[k] for k in ("nerd", "goth", "jock", "cheer", "punk", "gamer", "scientist", "hippie", "postman", "painter")]
    kids = [kit.KID2, kit.KID4]
    avoid = [(w7.STATUE_P, 5.0), (w7.HATCH, 4.0)] + [((x, z), 2.5) for x, z in w7.LAMPS] + [((TX_, TZ_), 7.0)]
    out = []
    kinds = ["imp", "brute", "gargoyle", "imp", "brute", "stalker", "gargoyle", "imp"]
    for ring, (r, n) in enumerate(((9.5, 9), (15.0, 12), (21.0, 13), (28.0, 12))):
        for k in range(n):
            a = math.radians(-96 + 192 * (k + 0.5) / n + rng.uniform(-5, 5))
            x, z = TX_ + math.sin(a) * r * 1.25, TZ_ + math.cos(a) * r
            if z < -2.0 or any(math.hypot(x - p[0], z - p[1]) < d for p, d in avoid):
                continue
            kind = kinds[(k + ring * 3) % len(kinds)]
            if kind == "stalker" and ring < 2:
                kind = "brute"
            lv = int(rng.integers(4, 48))
            fig = people[(k * 3 + ring) % len(people)]
            out.append(dict(kind=kind, x=x, z=z, y=w7.floor_y(z), yaw=yaw_to((x, z), TC), ph=rng.uniform(0, 6), col=w7.SHADE_COL[k % 6],
                            s=0.85 + 0.25 * rng.random(), d=math.hypot(x - TX_, z - TZ_), fig=fig, lv=lv, seed=int(rng.integers(0, 999))))
    out.sort(key=lambda c: c["d"])
    # the baker + his two kids stand in the first ring, front left of Tiko (Z02); the cap guy (imp) is right in front of Tiko
    out[0].update(kind="brute", fig=CAST["chef"], lv=30, baker=True)
    out[1].update(kind="imp", fig=kids[0], lv=6, kid=True)
    out[2].update(kind="imp", fig=kids[1], lv=8, kid=True)
    for i, c in enumerate(out):                    # every townsperson is an own figure (own name: badges, masks, motion-qc)
        f = copy.copy(c["fig"])
        f.name = f"{c['fig'].name}_{i}"
        c["fig"] = f
    return out


CROWD = _crowd()
BAKER_I = 0
CAP = (TX_ + 3.1, TZ_ + 6.1)                         # the cap guy's spot (V3: a little further off - his snout touched Tiko)


def _seg_d(p, a, b):
    a, b, p = np.asarray(a, float), np.asarray(b, float), np.asarray(p, float)
    ab = b - a
    u = float(np.clip(np.dot(p - a, ab) / max(1e-9, np.dot(ab, ab)), 0.0, 1.0))
    return float(np.linalg.norm(a + ab * u - p))


R_BLOCK = {"brute": 5.2, "gargoyle": 5.5, "stalker": 4.4, "imp": 3.2}     # how wide each kind is (line-of-sight test)


def blocks(c, cam, r=None, keep=()):
    """True if crowd member c stands in the camera's line of sight to Tiko or to the camera target (low cameras only).
    cam may be a list (start / middle / end of the shot): the member is left out for the whole shot, so nobody pops.
    keep: more world points (x, y, z) that must stay visible (e.g. the mayor's head)."""
    if isinstance(cam, (list, tuple)):
        return any(blocks(c, k, r, keep) for k in cam)
    if cam is None or cam.pos[1] > 30.0:
        return False
    r = r or R_BLOCK[c["kind"]] * c["s"]
    e = cam.pos[[0, 2]]
    p = (c["x"], c["z"])
    if np.hypot(p[0] - e[0], p[1] - e[1]) < 6.0:
        return True
    return (_seg_d(p, e, TC) < r or _seg_d(p, e, cam.target[[0, 2]]) < r
            or any(_seg_d(p, e, (q[0], q[2])) < r for q in keep))


def _seg_box(a, b, lo, hi):
    """Does the segment a-b pass through the box lo..hi (slab test)?"""
    d = b - a
    t0, t1 = 0.0, 1.0
    for k in range(3):
        if abs(d[k]) < 1e-9:
            if a[k] < lo[k] or a[k] > hi[k]:
                return False
            continue
        u0, u1 = (lo[k] - a[k]) / d[k], (hi[k] - a[k]) / d[k]
        if u0 > u1:
            u0, u1 = u1, u0
        t0, t1 = max(t0, u0), min(t1, u1)
        if t0 > t1:
            return False
    return True


def in_view(sc, n0, cam, pad=0.4, keep=()):
    """True if the primitives built since n0 (one creature / one person) cut a line of sight: camera -> Tiko's head,
    camera -> Tiko's chest, camera -> camera target. Exact (built geometry), so wings and horns count too."""
    if cam is None or len(sc.prims) <= n0:
        return False
    cams = cam if isinstance(cam, (list, tuple)) else [cam]
    P = np.concatenate([np.asarray(p[3]).reshape(-1, 3) for p in sc.prims[n0:]])
    lo, hi = P.min(0) - pad, P.max(0) + pad
    for k in cams:
        if k.pos[1] > 30.0:
            continue
        for g in [np.array([TX_, TY + 9.0, TZ_]), np.array([TX_, TY + 5.0, TZ_]), np.asarray(k.target, float)] + \
                [np.asarray(q, float) for q in keep]:
            if _seg_box(np.asarray(k.pos, float), g, lo, hi):
                return True
    return False


def _turn_to(y0, y1, k):
    """Yaw k of the way from y0 to y1 (degrees, the short way round)."""
    return y0 + ((y1 - y0 + 180.0) % 360.0 - 180.0) * k


def crowd(sc, t, mode="shade", bow=lambda c: 0.0, flown=1.0, people_k=0.0, cam=None, keep=()):
    """Draw the crowd. mode 'shade' (creatures), 'people' (the townspeople again). flown 0..1: creatures still gliding
    down from the portal (1 = landed). Returns eye points for the glow pass."""
    eyes = []
    for i, c in enumerate(CROWD):
        f = min(1.0, max(0.0, flown * 1.6 - c["d"] / 50.0))
        if f <= 0.0 or blocks(c, cam, keep=keep):   # a spot that blocks the view stays empty, also while gliding in
            continue
        x, y, z = c["x"], c["y"], c["z"]
        if f < 1.0:                                   # glide down from the portal along a curve
            u = 1 - (1 - f) ** 2
            x = lerp(PC[0] + (c["x"] - PC[0]) * 0.3, c["x"], u)
            z = lerp(PC[2] + 6.0, c["z"], u)
            y = lerp(PC[1] - 8.0, c["y"], u) + math.sin(u * math.pi) * 6.0
        n0 = len(sc.prims)
        e = w7.shade(sc, c["kind"], x, y, z, c["yaw"], c["s"], t, bow=bow(c), ph=c["ph"], col=c["col"])
        if f >= 1.0 and in_view(sc, n0, cam, keep=keep):
            del sc.prims[n0:]
            continue
        eyes += list(e or [])
    return eyes


def crowd_people(t, react=None, cam=None):
    """The townspeople (after the change): (fig, pose) list. react(c) -> dict of pose overrides."""
    out = []
    for i, c in enumerate(CROWD):
        if c["d"] > 30.0 or blocks(c, cam):
            continue
        p = person(c, t, [(0.0, "smile")])
        if react:
            p.update(react(c) or {})
        out.append((c["fig"], p))
    return out


def person(c, t, faces, keys=None, fig=None, **kw):
    """One townsperson at its crowd spot: adults with the gesture engine (breathing, weight shifts, own seed), kids with
    a soft sway - so the crowd is never frozen and no two arms move as one."""
    fig = fig or c["fig"]
    x, z, y, yaw = kw.pop("x", c["x"]), kw.pop("z", c["z"]), kw.pop("y", c["y"]), kw.pop("yaw", c["yaw"])
    ph = c["ph"]
    if getattr(fig, "short", False):
        p = kit.simple(t, faces, x=x, z=z, y=y, yaw=yaw, ra=14 + 6 * math.sin(t * 1.7 + ph), la=12 + 5 * math.sin(t * 1.3 + 2 * ph),
                       rbend=30 + 8 * math.sin(t * 2.1 + ph), lbend=26, hy=6 * math.sin(t * 0.9 + ph), hroll=3 * math.sin(t * 1.4 + ph))
    else:
        k0 = keys or [(0.0, 0.4, dict(la=14 + 6 * (c["seed"] % 3), lbend=30 + 10 * (c["seed"] % 4), ra=10 + 4 * (c["seed"] % 5),
                                       rbend=24 + 8 * (c["seed"] % 3)))]
        p = stand(t + ph, act(k0, 12.0, c["seed"], persona="adult"), faces, x=x, z=z, y=y, yaw=yaw)
        p["t"] = t
        p["ra"] = p.get("ra", 0.0) + 5 * math.sin(t * 1.6 + ph)          # idle life: arms and head drift, each on its own phase
        p["la"] = p.get("la", 0.0) + 4 * math.sin(t * 1.25 + 2 * ph)
        p["hy"] = p.get("hy", 0.0) + 5 * math.sin(t * 0.8 + ph)
        p["hroll"] = p.get("hroll", 0.0) + 2 * math.sin(t * 1.1 + 3 * ph)
    p.update(kw)
    return p


class Sq(w7.Square):
    """The square from the portal on: portal open, lamps violet, the crowd."""
    def portal_amt(self, t):
        return 1.0

    def lamp_violet(self, t):
        return 1.0

    def actors(self, t):
        self._t = t
        return self.cast(t) + [w7.statue_actor()]

    def cams(self):
        """Cameras whose line of sight the crowd keeps clear (start, middle, end of the shot)."""
        if getattr(self, "_cams", None) is None:
            self._cams = [self.camera(u * self.dur) for u in (0.0, 0.5, 1.0)]
        return self._cams

    def more(self, sc, t):
        w7.statue(sc)
        w7.hatch(sc, 1.0)
        self.more2(sc, t)

    def more2(self, sc, t):
        pass

    def tiko(self, t, faces, keys=None, seed=81, yaw=0.0, **kw):
        p = stand(t, act(keys or [(0.0, 0.3, dict(la=12, lbend=30, ra=12, rbend=30))], 6.0, seed), faces, x=TX_, z=TZ_, y=TY, yaw=yaw)
        p.update(kw)
        return p

    def portal_fx(self, img, cam, t, amt=None):
        return self.draw_portal(img, cam, t, self.portal_amt(t) if amt is None else amt)

    def lv_tiko(self, img, info, cam, lvl=65, size=56, style=None):
        style = style or ("violet" if lvl == 100 else "blue")
        return E.lv(img, info, cam, "tiko", lvl, style, size=size, lift=1.8)


# ------------------------------------------------------------------ X: the screens die, violet lamps, the portal
class X01(w7.Vault):
    """'The screens died,' - the screen wall goes dark panel by panel, sparks; the tanks are empty shells."""
    name, dur = "X01", D("X01")

    def state(self, t):
        return 0.0, 1.0, 1.0 - ss(0.0, 0.55, t)

    def cast(self, t):
        return []

    def camera(self, t):
        return _cam([4.0, 14.0, w7.VZ_BACK + 30.0], [0.0, 19.0, w7.VZ_BACK], 52, 0.003)

    def overlays(self, img, t, info):
        cam = info["cam"]
        on = 1.0 - ss(0.0, 0.55, t)
        img = w7.draw_tablet(img, cam, t, relief=1.0, sig_k=0.6 * on, text_k=3.0, glow=0.3 * on)
        img = self.screens(img, cam, t, on=on * (0.6 + 0.4 * (math.sin(t * 50) > 0)))
        img = vfx.particles(img, cam, t, n=50, seed=91, life=0.5, emit=vfx.emit_box((-30, 14, w7.VZ_BACK + 1), (30, 27, w7.VZ_BACK + 1.5)),
                            vel=(0, -2, 4), spread=4.0, rise=-20.0, size=0.15, size_end=0.05, t0=0.0,
                            cols=((0.0, (200, 255, 255)), (1.0, (80, 160, 255))), amt=1.0 - ss(0.4, 0.75, t))
        return img


class X02(Sq):
    """'and the streetlights turned purple.' Street at night: one lamp after the other flickers and burns violet; the
    sky above town hall starts to glow."""
    name, dur = "X02", D("X02")

    def lamp_violet(self, t):
        return ss(0.15, 0.6, t) * (0.7 + 0.3 * (math.sin(t * 40) > -0.3)) if t < 0.9 else 1.0

    def portal_amt(self, t):
        return 0.0

    def cast(self, t):
        return []

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(62.0, 56.0, k), WY + 9.0, 20.0], [lerp(10.0, 6.0, k), WY + 14.0, -6.0], 54, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        (x, y), z = cam.world_to_screen(PC)
        if z > 0.2:
            img = vfx.glow(img, (x, y), 700, (255, 70, 210), amt=0.45 * ss(0.6, self.dur, t))
        return img


class X03(Sq):
    """'Then a giant portal ripped open over town hall.' Aerial over the night town: the sky tears open above town hall
    and spins into a huge violet portal; its light floods the facade and the street."""
    name, dur = "X03", D("X03")

    def portal_amt(self, t):
        return ss(0.15, 1.4, t)

    def cast(self, t):
        return []

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        sh = math.exp(-((t - 0.4) / 0.25) ** 2) * 0.8
        return _cam([lerp(10.0, 4.0, k) + sh * math.sin(t * 60), lerp(46.0, 40.0, k), lerp(110.0, 96.0, k)],
                    [0.0, lerp(36.0, 40.0, k), -16.0], 58, 0.003)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.draw_portal(img, cam, t, self.portal_amt(t))
        return T10.flash(img, 0.35 * math.exp(-((t - 0.3) / 0.12) ** 2), (255, 150, 240))


class X04(Sq):
    """'My sister, my dog, even Axel looked up.' On the road: the sister, the dog and Axel stop and look up into the
    violet light, all in one frame."""
    name, dur = "X04", D("X04")
    P_S, P_D, P_A = (6.0, 18.0), (9.0, 17.0), (13.0, 19.5)

    def extra_points(self, t):
        return [((10.0, 26.0, 8.0), VIOLET_L, 6.0, 30.0)]

    def cast(self, t):
        up = lambda t0: ss(t0, t0 + 0.5, t)
        s = kit.simple(t, [(0.0, "smile"), (0.3, "gasp")], x=self.P_S[0], z=self.P_S[1], y=0.0, yaw=200, hpitch=-26 * up(0.2),
                       hy=5 * math.sin(t * 1.2), hroll=3 * math.sin(t * 1.6 + 1), ra=20 + 25 * up(0.35) + 4 * math.sin(t * 2.0),
                       rbend=40 + 30 * up(0.35), la=18 + 5 * math.sin(t * 1.5 + 2), lbend=30)
        a = stand(t, act([(0.0, 0.3, dict(la=20, lbend=60, ra=20, rbend=60))], 4.0, 93, persona="adult"), [(0.0, "smug"), (0.9, "shock")],
                  x=self.P_A[0], z=self.P_A[1], y=0.0, yaw=210)
        a["hpitch"] = a.get("hpitch", 0.0) - 30 * up(0.85)
        return [(SISTER, s), (AXEL, a)]

    def more2(self, sc, t):
        kit.P_dog(sc, Mt(self.P_D[0], 0.0, self.P_D[1]) @ My(200) @ Ms(1.2), tail=25 * math.sin(t * 9), head_yaw=0.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(9.0, 9.6, k), 4.2, lerp(-1.0, 0.5, k)], [9.6, 10.5, 18.5], 56, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.tint(img, 0.12, VIOLET)
        img = E.lv(img, info, cam, "sister", 27, "blue", size=48, lift=1.6)
        img = E.lv(img, info, cam, AXEL.name, 50, "gold", size=52, lift=1.8)
        (x, y), z = cam.world_to_screen(np.array([self.P_D[0], 7.4, self.P_D[1]]))
        if z > 0.2:
            img = w7.lv_big(img, (x, y), 12, 1.0, size=44, style="blue")
        return img


class X05(Sq):
    """'And out came hundreds of shadows.' Low on the square: shadows pour out of the portal in a dark stream and glide
    down onto the square all around."""
    name, dur = "X05", D("X05")

    def cast(self, t):
        return [(TIKO, self.tiko(t, [(0.0, "shock")], yaw=180.0, hpitch=-28 + 2.5 * math.sin(t * 2.3),   # head follows the swarm
                                 hy=6.0 * math.sin(t * 1.4 + 0.5), hroll=2.0 * math.sin(t * 1.9)))]

    def more2(self, sc, t):
        self.eyes = crowd(sc, t, flown=ss(0.0, self.dur + 0.6, t), cam=self.cams())

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(18.0, 14.0, k), WY + 6.0, lerp(46.0, 40.0, k)], [0.0, lerp(36.0, 26.0, k), -10.0], 64, 0.003)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.portal_fx(img, cam, t)
        img = vfx.particles(img, cam, t, n=320, seed=95, life=1.8, emit=vfx.emit_disk(PC, (1, 0, 0), w7.PORTAL_UP, 0.0, w7.PORTAL_R * 0.7),
                            vel=(0, -24.0, 22.0), spread=8.0, turb=2.0, size=1.6, size_end=2.6, mode="dark", alpha=0.75,
                            cols=((0.0, (40, 10, 50)), (1.0, (10, 4, 14))))
        img = vfx.eyes(img, cam, getattr(self, "eyes", []), 1.0)
        return self.lv_tiko(img, info, cam, size=44)


class X06(Sq):
    """'That's when I spotted my little cap guy.' Low over the little shadow's shoulder: it hops up in front of Tiko and
    nods; Tiko's shock melts into a smile."""
    name, dur = "X06", D("X06")
    T_SPOT = L("X06", "V29", "spotted", -0.1)

    def cast(self, t):
        """V3 (bw-qc: the 'cap guy' must read): Tiko recognises him and touches the brim of the cap the little shadow
        brought back in Part 2 - a small salute."""
        up = ss(self.T_SPOT + 0.45, self.T_SPOT + 0.8, t)
        tip = math.sin(ss(self.T_SPOT + 0.8, self.T_SPOT + 1.15, t) * math.pi) ** 2
        p = self.tiko(t, [(0.0, "serious"), (self.T_SPOT, "gasp"), (self.T_SPOT + 0.5, "smile")], seed=97,
                      yaw=_turn_to(yaw_to(TC, CAP), yaw_to(TC, self._campos()), 0.2),
                      hpitch=12 * ss(self.T_SPOT, self.T_SPOT + 0.3, t) - 5 * tip,
                      look=(0.0, -0.4 * ss(self.T_SPOT, self.T_SPOT + 0.2, t)))
        # V4 (draft 6 seen in motion: at ra 168 the arm swung out past the head) - end on the pose where the hand sits on
        # the brim (ra 130, rbend 62), the tip is a small forearm nod
        p.update(ra=lerp(p.get("ra", 12), 130, up), rbend=lerp(p.get("rbend", 30), 62 + 9 * tip, up), rsplay=lerp(0, 14, up))
        return [(TIKO, p)]

    def more2(self, sc, t):
        self.eyes = crowd(sc, t, flown=1.0, cam=self.cams())
        hop = abs(math.sin(t * 7.0)) * 1.2 * (1 - ss(1.4, 1.8, t))
        nod = 14 * math.sin(ss(self.T_SPOT + 0.2, self.T_SPOT + 0.9, t) * math.pi * 2)
        self.imp_eyes, _ = t2a.imp_at(sc, t, CAP[0], CAP[1], _turn_to(yaw_to(CAP, TC), yaw_to(CAP, self._campos()), 0.45),
                                      hop=hop, nod=nod)                 # 3/4 to the lens: his big orange eyes read

    def _campos(self, t=0.0):
        mx, mz = (TX_ + CAP[0]) / 2, (TZ_ + CAP[1]) / 2
        a = math.atan2(CAP[1] - TZ_, CAP[0] - TX_) + math.radians(75.0)
        d = lerp(25.0, 23.5, ss(0.0, self.dur, t))
        return (mx + d * math.cos(a), mz + d * math.sin(a))

    def camera(self, t):
        """Low side two-shot (V2, like the imp shots in EP006): the little shadow and Tiko side by side - nobody blocks
        the other's face."""
        x, z = self._campos(t)
        return _cam([x, WY + 5.5, z], [TX_ * 0.72 + CAP[0] * 0.28, WY + 4.4, TZ_ * 0.72 + CAP[1] * 0.28], 46, 0.003)   # V3: Tiko off the edge

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.portal_fx(img, cam, t)
        img = vfx.eyes(img, cam, getattr(self, "eyes", []), 0.8)
        img = vfx.eyes(img, cam, getattr(self, "imp_eyes", []), 0.55, col=(40, 150, 255), size=0.3, streak=0.0)
        return self.lv_tiko(img, info, cam, size=56)


# ------------------------------------------------------------------ M: the transformation
class M01(Sq):
    """(silence) Tiko looks up; the window builds itself: FINAL QUEST COMPLETED - in gold and violet."""
    name, dur = "M01", D("M01")
    T_WIN = L("M01", "V30", "quest", -0.55)

    def cast(self, t):
        return [(TIKO, self.tiko(t, [(0.0, "smile"), (self.T_WIN, "shock"), (self.T_WIN + 0.8, "starstruck")], seed=101,
                                 hpitch=-10 * ss(0.2, 0.8, t)))]

    def extra_points(self, t):
        return [((TX_, 22.0, TZ_ + 8.0), (1.0, 0.8, 0.5), 5.0 * ss(self.T_WIN, self.T_WIN + 0.3, t), 24.0)]

    def more2(self, sc, t):
        self.eyes = crowd(sc, t, cam=self.cams())

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([TX_ + lerp(4.0, 3.0, k), WY + 7.0, TZ_ + lerp(15.0, 12.0, k)], [TX_, WY + 9.6, TZ_], 44, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.portal_fx(img, cam, t)
        img = vfx.eyes(img, cam, getattr(self, "eyes", []), 0.6)
        img = self.lv_tiko(img, info, cam, size=60)
        k = (t - self.T_WIN) / 0.4
        img = sysui.window(img, "FINAL QUEST", [("COMPLETED", "accent")], (540, 330), k, style="gold", width=880, size=84)
        if k > 0.8:
            img = w7.sigil(img, (540, 140), 80, min(1.0, k - 0.8) * 1.0, col=(120, 220, 255))
        return img


class M02(Sq):
    """'Seventy, eighty, ninety, ninety-nine, one hundred.' Low angle: the badge climbs on every word - each number with
    a pulse of light and a ring; violet sparks rise around Tiko."""
    name, dur = "M02", D("M02")
    WORDS = [("seventy", 70), ("eighty", 80), ("ninety", 90), ("ninety-nine", 99), ("hundred", 100)]

    def level(self, t):
        lv, t0 = 65, -9.0
        for w, n in self.WORDS:
            try:
                tw = L("M02", "V31", w, -0.05)
            except KeyError:
                continue
            if t >= tw:
                lv, t0 = n, tw
        return lv, t - t0

    def extra_points(self, t):
        lv, u = self.level(t)
        return [((TX_, 12.0, TZ_ + 3.0), VIOLET_L, 3.0 + 10.0 * math.exp(-u / 0.2) + 4.0 * (lv - 65) / 35, 20.0)]

    @staticmethod
    def bump(u, tau=0.2):
        """Smooth pulse: 0 with zero speed at u = 0, peak 1 at u = tau, then fades."""
        if u <= 0:
            return 0.0
        return (u / tau) ** 2 * math.exp(2 * (1 - u / tau))

    def cast(self, t):
        b = 0.0
        for w, n in self.WORDS:                    # one smooth pulse per number, summed (no reset when the next word starts)
            try:
                b += self.bump(t - L("M02", "V31", w, -0.05))
            except KeyError:
                pass
        b = min(b, 1.4)
        return [(TIKO, self.tiko(t, [(0.0, "starstruck"), (1.2, "determined")], seed=103, hpitch=-6 - 3 * b, body_lean=-1.5 * b))]

    def more2(self, sc, t):
        self.eyes = crowd(sc, t, cam=self.cams())

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([TX_ + lerp(3.0, 2.0, k), WY + 3.2, TZ_ + lerp(11.0, 9.0, k)], [TX_, WY + 11.0, TZ_], 50, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        lv, u = self.level(t)
        img = self.portal_fx(img, cam, t)
        img = vfx.particles(img, cam, t, n=140, seed=105, life=1.4, emit=vfx.emit_disk((TX_, TY + 0.2, TZ_), (1, 0, 0), (0, 0, 1), 1.5, 4.5),
                            vel=(0, 6.0, 0), turb=0.8, size=0.22, size_end=0.06, alpha=0.9, cols=((0.0, (255, 170, 255)), (1.0, (160, 50, 220))),
                            amt=0.4 + 0.6 * (lv - 65) / 35)
        hc = E.head_c(info, "tiko") if "tiko" in info.get("info", {}) else None
        if hc is not None:
            (x, y), z = cam.world_to_screen(hc + np.array([0, 4.2, 0]))
            pulse = math.exp(-u / 0.18)
            img = vfx.ring(img, (x, y), 60 + 600 * (1 - math.exp(-u / 0.25)), 14, (255, 140, 240), amt=pulse)
            img = w7.lv_big(img, (x, y), lv, 1.0, size=int(130 * (1 + 0.18 * pulse)), style="violet" if lv >= 100 else "blue")
        return img


class M03(Sq):
    """'And I didn't steal a single one.' Wide: the drained levels stream up out of the hatch and flow into the shadows
    (not into Tiko); Tiko's own light comes from the old symbol above him."""
    name, dur = "M03", D("M03")

    def cast(self, t):
        return [(TIKO, self.tiko(t, [(0.0, "determined")], seed=107, hpitch=-6))]

    def more2(self, sc, t):
        self.eyes = crowd(sc, t, cam=self.cams())

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(34.0, 30.0, k), WY + 22.0, lerp(46.0, 42.0, k)], [6.0, WY + 4.0, 4.0], 52, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.portal_fx(img, cam, t)
        tg = [(c["x"], c["y"] + 4.0, c["z"]) for c in CROWD[:24]]
        hx, hz = w7.HATCH
        for j, p in enumerate(tg[::2]):                        # one stream per creature: hatch -> creature, arcing up
            pts = []
            for s_ in np.linspace(0, 1, 9):
                q = (1 - s_) * np.array([hx, WY + 1.0, hz]) + s_ * np.array(p)
                q[1] += math.sin(s_ * math.pi) * 9.0
                pts.append(q)
            img = vfx.particles(img, cam, t, n=26, seed=200 + j, life=0.9, emit=vfx.emit_points(pts, r=0.5), vel=(0, 0.5, 0), size=0.3,
                                size_end=0.12, alpha=0.9, cols=((0.0, (255, 170, 255)), (1.0, (190, 60, 230))))
        img = vfx.eyes(img, cam, getattr(self, "eyes", []), 0.9)
        hc = E.head_c(info, "tiko") if "tiko" in info.get("info", {}) else None
        if hc is not None:
            (x, y), z = cam.world_to_screen(hc + np.array([0, 5.0, 0]))
            img = w7.sigil(img, (x, y), 46, 0.9, col=(120, 220, 255))
        return self.lv_tiko(img, info, cam, lvl=100, size=48)


def tiko_eyes(info):
    o = info["info"]["tiko"][0]
    Hm = o["Hm"]
    return [(Hm @ np.array([sx * 0.40, 0.20, 1.26, 1.0]))[:3] for sx in (-1, 1)]


class M04(Sq):
    """'I'd unlocked a hidden class: Shadow Monarch.' Close, low: Tiko's eyes ignite violet, a dark aura rises around
    him; HIDDEN CLASS UNLOCKED - SHADOW MONARCH - RULER OF THE FORGOTTEN."""
    name, dur = "M04", D("M04")
    T_EYES = 0.25
    T_TITLE = L("M04", "V33", "shadow", -0.15)

    def extra_points(self, t):
        return [((TX_, 9.0, TZ_ + 3.5), VIOLET_L, 6.0 * ss(self.T_EYES, self.T_EYES + 0.4, t), 12.0)]

    def cast(self, t):
        return [(TIKO, self.tiko(t, [(0.0, "determined"), (self.T_EYES, "serious")], seed=109, hpitch=-4,
                                 keys=[(0.0, 0.4, dict(la=16, lbend=40, ra=16, rbend=40, rsplay=10, lsplay=10))]))]

    def more2(self, sc, t):
        self.eyes = crowd(sc, t, cam=self.cams())

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([TX_ + lerp(2.0, 1.2, k), WY + lerp(6.8, 7.4, k), TZ_ + lerp(9.5, 8.0, k)], [TX_, WY + 9.2, TZ_], 40, 0.003)

    def overlays(self, img, t, info):
        cam = info["cam"]
        H, W_ = img.shape[:2]
        img = self.portal_fx(img, cam, t)
        k = ss(self.T_EYES, self.T_EYES + 0.5, t)
        m = vfx.mask("tiko", H, W_)
        img = vfx.aura(img, m, t, amt=k, height=1.2, width=1.1)
        if "tiko" in info.get("info", {}):
            img = vfx.eyes(img, cam, tiko_eyes(info), k, size=0.22, streak=0.8, occlude=False)
        kt = (t - self.T_TITLE) / 0.35
        if kt <= 0:
            img = self.lv_tiko(img, info, cam, lvl=100, size=62)
        img = sysui.window(img, "HIDDEN CLASS UNLOCKED", [("RULER OF THE FORGOTTEN", "accent")], (540, 210), kt, style="violet",
                           width=900, size=56)
        if kt > 0:
            img = w7.big_text(img, "SHADOW MONARCH", 400, 112, min(1.0, kt))
        return img


class M05(Sq):
    """'Every shadow in town bowed to me.' Aerial over the square: the bow runs through the crowd like a wave, ring
    after ring, around the small boy in the middle (the stone's picture, for real)."""
    name, dur = "M05", D("M05")
    T_BOW = 0.1

    def bow(self, c, t):
        d0 = self.T_BOW + c["d"] * 0.022
        return ss(d0, d0 + 0.45, t)

    def cast(self, t):
        return [(TIKO, self.tiko(t, [(0.0, "serious")], seed=111, hpitch=4))]

    def more2(self, sc, t):
        self.eyes = crowd(sc, t, bow=lambda c: self.bow(c, t), cam=self.cams())

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([TX_ + lerp(4.0, 2.0, k), lerp(58.0, 52.0, k), TZ_ + lerp(46.0, 40.0, k)], [TX_, 0.0, TZ_ + 8.0], 54, 0.003)

    def overlays(self, img, t, info):
        cam = info["cam"]
        H, W_ = img.shape[:2]
        img = vfx.aura(img, mt := vfx.mask("tiko", H, W_), t, occ=vfx.in_front(mt, H, W_), amt=0.8, height=1.0, width=1.4)
        img = vfx.eyes(img, cam, getattr(self, "eyes", []), 0.8)
        return self.lv_tiko(img, info, cam, lvl=100, size=50)


class M06(Sq):
    """'For once, somebody outranked the mayor,' - close on the mayor, stunned; behind him, out of focus, Tiko in his
    aura under the violet 100."""
    name, dur = "M06", D("M06")
    PM = (TX_ - 7.0, TZ_ + 9.0)
    film = dict(focus="mayor")                  # his stunned face is the beat; Tiko soft behind him

    def cast(self, t):
        m = stand(t, act([(0.0, 0.3, dict(la=30, lbend=60, ra=30, rbend=60))], 4.0, 113, persona="adult"), [(0.0, "shock"), (0.7, "scared")],
                  x=self.PM[0], z=self.PM[1], y=w7.floor_y(self.PM[1]), yaw=yaw_to(self.PM, TC) + 200)
        m["hpitch"] = m.get("hpitch", 0.0) - 6
        return [(MAYOR, m), (TIKO, self.tiko(t, [(0.0, "serious")], seed=115))]

    def more2(self, sc, t):
        self.eyes = crowd(sc, t, bow=lambda c: 1.0, cam=self.cams())

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        a = math.radians(yaw_to(self.PM, TC) + 200)
        c = np.array(self.PM) + np.array([math.sin(a), math.cos(a)]) * lerp(10.5, 9.5, k)
        return _cam([c[0], WY + 8.6, c[1]], [self.PM[0] * 0.7 + TX_ * 0.3, WY + 7.6, self.PM[1] * 0.7 + TZ_ * 0.3], 40, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        H, W_ = img.shape[:2]
        img = vfx.aura(img, mt := vfx.mask("tiko", H, W_), t, occ=vfx.in_front(mt, H, W_), amt=1.4, height=1.0, width=1.4)
        img = E.lv(img, info, cam, "mayor", 80, "gold", size=54, lift=2.0)
        return self.lv_tiko(img, info, cam, lvl=100, size=60)


class M07(Sq):
    """'and he couldn't touch me.' Side on: the mayor lunges and grabs for Tiko - a violet shock ring throws his hand
    back; Tiko doesn't even move."""
    name, dur = "M07", D("M07")
    PM = (TX_ - 4.2, TZ_ + 1.0)
    T_HIT = 0.45

    def cast(self, t):
        reach = ss(0.05, self.T_HIT, t)
        back = spring([(0.0, 0.0), (self.T_HIT, 1.0)], t, f=1.6, zeta=0.75)
        m = stand(t, act([(0.0, 0.3, dict(la=30, lbend=60))], 4.0, 117, persona="adult"), [(0.0, "angry"), (self.T_HIT, "shock")],
                  x=self.PM[0] - 1.4 * back, z=self.PM[1], y=TY, yaw=60)     # cheated 3/4 to the lens: faces read
        m.update(ra=lerp(30, 92, reach) - 50 * back, rbend=lerp(60, 4, reach) + 40 * back, rsplay=-6, body_lean=8 * reach - 12 * back)
        return [(MAYOR, m), (TIKO, self.tiko(t, [(0.0, "serious")], seed=119, yaw=-62))]

    def more2(self, sc, t):
        self.eyes = crowd(sc, t, bow=lambda c: 1.0, cam=self.cams(),
                          keep=[(self.PM[0], TY + 9.0, self.PM[1]), (self.PM[0], TY + 5.0, self.PM[1])])   # the mayor stays free

    def camera(self, t):
        return _cam([TX_ - 2.6, WY + 8.2, TZ_ + 20.5], [TX_ - 2.6, WY + 6.8, TZ_ + 0.5], 44, 0.004)   # both faces in frame

    def overlays(self, img, t, info):
        cam = info["cam"]
        H, W_ = img.shape[:2]
        img = vfx.aura(img, mt := vfx.mask("tiko", H, W_), t, occ=vfx.in_front(mt, H, W_), amt=0.9, height=1.0)
        u = t - self.T_HIT
        if u > 0:
            (x, y), z = cam.world_to_screen(np.array([TX_ - 1.6, WY + 6.5, TZ_ + 1.0]))
            img = vfx.ring(img, (x, y), 30 + 700 * (1 - math.exp(-u / 0.2)), 16, (255, 120, 240), amt=math.exp(-u / 0.35))
            img = vfx.glow(img, (x, y), 220, (255, 120, 240), amt=math.exp(-u / 0.15))
        img = E.lv(img, info, cam, "mayor", 80, "gold", size=48, lift=2.0)
        return self.lv_tiko(img, info, cam, lvl=100, size=54)


# ------------------------------------------------------------------ Z: the shadows become people again, the end
WARM = dict(gain=(0.88, 1.05, 1.06), hi=(0.90, 1.03, 1.06), sh=(1.04, 1.01, 0.98), ray_col=(190, 225, 255),
            haze=(40, 62, 96))   # BGR: warm lamps, no violet cast


class Restored(Sq):
    """Scene 7 (V2, rule H 'light tells the story'): the system is offline, so the street lamps burn warm again and the
    grade turns warm. Violet is left only on Tiko (aura, badge) and in the portal until it closes."""
    film = WARM

    def lamp_violet(self, t):
        return 0.0

    def portal_glow(self, t):
        return 0.35 * self.portal_amt(t)                         # the portal is dying: it no longer floods the square


class Z01(Restored):
    """'I raised my hand, and the shadows became people again.' Tiko raises his hand; a wave of light runs out through
    the crowd - every shadow flares and stands up as a person, a level badge over every head."""
    name, dur = "Z01", D("Z01")
    T_UP = 0.15
    T_CH = L("Z01", "V36", "shadows", 0.0)
    film = None

    def lamp_violet(self, t):
        return 1.0 - ss(self.T_CH, self.T_CH + 0.7, t)          # the wave of light turns the lamps warm again

    def portal_glow(self, t):
        return self.portal_amt(t) * lerp(1.0, 0.35, ss(self.T_CH, self.T_CH + 0.7, t))

    def film_at(self, t):
        u = ss(self.T_CH, self.T_CH + 0.7, t)
        night = looks7.LOOKS["ep7_square_night_v1"]
        return {k: tuple(lerp(a, b, u) for a, b in zip(night[k], v)) for k, v in WARM.items()}

    def change(self, c, t):
        return ss(self.T_CH + c["d"] * 0.015, self.T_CH + c["d"] * 0.015 + 0.15, t)

    def cast(self, t):
        up = ss(self.T_UP, self.T_UP + 0.5, t)
        p = self.tiko(t, [(0.0, "serious"), (self.T_CH, "determined"), (self.T_CH + 0.8, "smile")], seed=121)
        p.update(ra=lerp(12, 168, up), rbend=lerp(30, 12, up), rsplay=lerp(0, 10, up))
        out = [(TIKO, p)]
        out += [(f, q) for (f, q), c in zip(crowd_people(t, react=lambda c: dict(hpitch=-6), cam=self.cams()),
                                    [c for c in CROWD if c["d"] <= 30.0 and not blocks(c, self.cams())])
                if self.change(c, t) >= 0.5]
        return out

    def more2(self, sc, t):
        eyes = []
        for c in CROWD:
            if (c["d"] <= 30.0 and self.change(c, t) >= 0.5) or blocks(c, self.cams()):
                continue
            n0 = len(sc.prims)
            e = w7.shade(sc, c["kind"], c["x"], c["y"], c["z"], c["yaw"], c["s"], t, bow=1.0 - ss(self.T_UP, self.T_CH, t), ph=c["ph"],
                         col=c["col"])
            if in_view(sc, n0, self.cams()):
                del sc.prims[n0:]
                continue
            eyes += list(e or [])
        self.eyes = eyes

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([TX_ + lerp(6.0, 4.0, k), WY + lerp(16.0, 20.0, k), TZ_ + lerp(30.0, 34.0, k)], [TX_, WY + 6.0, TZ_ + 6.0], 54, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        H, W_ = img.shape[:2]
        img = self.portal_fx(img, cam, t)
        img = vfx.aura(img, mt := vfx.mask("tiko", H, W_), t, occ=vfx.in_front(mt, H, W_), amt=0.8 * (1 - ss(self.T_CH + 0.6, self.dur, t) * 0.6), height=1.0)
        img = vfx.eyes(img, cam, getattr(self, "eyes", []), 0.8)
        for c in CROWD:
            if c["d"] > 30.0 or blocks(c, self.cams()):
                continue
            ch = self.change(c, t)
            if 0.0 < ch < 1.0 or abs(t - (self.T_CH + c["d"] * 0.015 + 0.08)) < 0.12:
                (x, y), z = cam.world_to_screen(np.array([c["x"], c["y"] + 6.0, c["z"]]))
                if z > 0.2:
                    img = vfx.glow(img, (x, y), 140, (255, 180, 250), amt=0.9 * math.sin(min(1.0, ch) * math.pi) + 0.2)
            if ch >= 1.0:
                (x, y), z = cam.world_to_screen(np.array([c["x"], c["y"] + 14.5, c["z"]]))
                if z > 0.2:
                    img = w7.lv_big(img, (x, y), c["lv"], min(1.0, (t - self.T_CH - c["d"] * 0.015) / 0.3), size=34, style="blue")
        return self.lv_tiko(img, info, cam, lvl=100, size=46)


class Z02(Restored):
    """'The baker got his thirty back and hugged his kids.' The baker, Lv.30 again, drops to the kids and pulls them into
    a hug; around them more families find each other."""
    name, dur = "Z02", D("Z02")
    film = dict(WARM, focus="chef")             # the baker's face, the kids' backs soft in front

    def cast(self, t):
        c = CROWD[BAKER_I]
        bx, bz = c["x"], c["z"]
        hr = ss(0.3, 0.95, t)                                    # right arm first, the left a beat later: a real hug
        hl = ss(0.42, 1.1, t)
        b = stand(t, act([(0.0, 0.3, dict(la=30, lbend=40, ra=30, rbend=40))], 4.0, 123, persona="adult"), [(0.0, "gasp"), (0.4, "laugh"),
                                                                                                             (1.6, "smile")],
                  x=bx, z=bz, y=c["y"], yaw=0)
        b.update(ra=lerp(30, 72, hr) + 3 * math.sin(t * 2.3), rbend=lerp(40, 104, hr), rsplay=lerp(0, -30, hr),
                 la=lerp(30, 64, hl) + 3 * math.sin(t * 1.9 + 1), lbend=lerp(40, 92, hl), lsplay=lerp(0, -24, hl),
                 body_lean=6 * hr + 1.5 * math.sin(t * 3.0) * hl, hpitch=10 * hr, hroll=4 * math.sin(t * 2.6) * hl)
        k1u, k1v, k2u, k2v = ss(0.2, 0.75, t), ss(0.38, 1.05, t), ss(0.32, 0.9, t), ss(0.12, 0.62, t)   # each arm on its own beat
        k1 = kit.simple(t, [(0.0, "laugh")], x=bx - 1.4, z=bz + 2.6, y=c["y"], yaw=170, ra=lerp(10, 112, k1u) + 4 * math.sin(t * 2.2),
                        rbend=60, la=lerp(10, 96, k1v) + 3 * math.sin(t * 1.4 + 2), lbend=74, hy=5 * math.sin(t * 1.8), hpitch=-8 * k1u)
        k2 = kit.simple(t, [(0.0, "smile"), (0.5, "laugh")], x=bx + 1.5, z=bz + 2.4, y=c["y"], yaw=190, ra=lerp(10, 90, k2u),
                        rbend=78, la=lerp(10, 104, k2v) + 4 * math.sin(t * 2.5 + 1), lbend=66, hy=-4 * math.sin(t * 1.5), hpitch=-8 * k2u)
        out = [(CAST["chef"], b), (CROWD[1]["fig"], k1), (CROWD[2]["fig"], k2)]
        for c2 in CROWD[3:9]:                                    # more families around them (none in front of the camera)
            if blocks(c2, self.cams()):
                continue
            out.append((c2["fig"], person(c2, t, [(0.0, "laugh")], yaw=c2["yaw"] + 180)))
        return out

    def camera(self, t):
        c = CROWD[BAKER_I]
        k = ss(0.0, self.dur, t)
        s_ = 1.0 if c["x"] < TX_ else -1.0
        # V2: in front of the baker, over the kids' heads - his face (laughing, looking down at them) is the beat
        return _cam([c["x"] + s_ * lerp(5.0, 4.2, k), c["y"] + 13.5, c["z"] + lerp(21.0, 19.0, k)], [c["x"], c["y"] + 6.4, c["z"] + 1.0], 42,
                    0.005)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.portal_fx(img, cam, t)
        k = ss(0.1, 0.4, t)
        return E.lv(img, info, cam, "chef", 30, "gold", size=int(64 * (1 + 0.15 * math.sin(min(1.0, k) * math.pi))), lift=2.0, alpha=k)


class Z03(Restored):
    """'People think I'm Shadow Monarch because I hit a hundred.' Three townspeople point at Tiko's violet 100 and
    whisper to each other; Tiko, in the background, shrugs it off."""
    name, dur = "Z03", D("Z03")

    def cast(self, t):
        out = [(TIKO, self.tiko(t, [(0.0, "smile"), (1.6, "smug")], seed=125, keys=[(0.0, 0.3, dict(la=12, lbend=30)),
                                                                                      (1.5, 0.4, dict(ra=40, rbend=100, rsplay=18, la=40,
                                                                                                      lbend=100, lsplay=18))]))]
        for j, (key, dx, dz) in enumerate((("nerd", -6.0, 11.0), ("cheer", -3.0, 13.0), ("punk", 1.5, 12.0))):
            x, z = TX_ + dx, TZ_ + dz
            pt = ss(0.2 + 0.25 * j, 0.8 + 0.25 * j, t)
            p = stand(t, act([(0.0, 0.3, dict(la=20, lbend=60))], 4.0, 127 + j, persona="adult"), [(0.0, "gasp"), (0.9, "smile")],
                      x=x, z=z, y=w7.floor_y(z), yaw=yaw_to((x, z), TC) + (-25 if j == 1 else 0))
            if j != 1:
                p.update(ra=lerp(20, 95, pt), rbend=lerp(60, 4, pt))
            else:
                p.update(ra=lerp(20, 140, pt), rbend=lerp(60, 120, pt), hroll=-10 * pt)    # whispering behind her hand
            out.append((CAST[key], p))
        return out

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([TX_ + lerp(-11.0, -10.0, k), WY + 12.0, TZ_ + lerp(25.0, 23.0, k)], [TX_ - 1.5, WY + 8.5, TZ_ + 3.0], 42, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.portal_fx(img, cam, t)
        return self.lv_tiko(img, info, cam, lvl=100, size=66)


class Z04(w7.Vault):
    """'Pretty sure it's because I gave the stolen levels back.' The empty vault: six broken, empty tanks, all screens
    dead except one - SYSTEM OFFLINE."""
    name, dur = "Z04", D("Z04")

    def state(self, t):
        return 0.0, 1.0, 0.0

    def extra_points(self, t):
        # V3 (bw-qc round 2: the tanks still glowed, the picture was dark): no violet left - the red OFFLINE screen and a
        # cool, neutral work light from above that keeps the empty room readable
        return [((0.0, 20.0, w7.VZ_BACK + 4.0), (1.0, 0.3, 0.25), 5.0, 26.0), ((0.0, 26.0, -18.0), (0.72, 0.78, 0.92), 7.5, 55.0)]

    @property
    def light(self):
        return w7.with_points(w7.L_VAULT, self.extra_points(0.0))    # the six tanks are dead: no tank lights

    def props(self, sc, t):
        pass                                                          # ... and no energy left inside them

    def cast(self, t):
        return []

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        # V2 (bw-qc: only the stone was in frame): high wide shot under the ceiling (y 30) - the back rows of burst,
        # empty tanks frame the portrait on both sides, the dead stone with its one SYSTEM OFFLINE screen in the middle
        return _cam([0.0, lerp(26.0, 24.5, k), lerp(24.0, 20.0, k)], [0.0, 4.0, -30.0], 58, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = w7.draw_tablet(img, cam, t, relief=1.0, sig_k=0.0, text_k=3.0, glow=0.0)
        xy, z = vfx.project(cam, np.array([[-7.2, 26.4, w7.VZ_BACK + 0.9], [7.2, 18.6, w7.VZ_BACK + 0.9]]))
        if (z > 0.3).all():
            import cv2
            x0, y0, x1, y1 = (int(v) for v in (xy[0, 0], xy[0, 1], xy[1, 0], xy[1, 1]))
            bl = 0.75 + 0.25 * (math.sin(t * 5) > 0)
            ov = img.copy()
            cv2.rectangle(ov, (x0, y0), (x1, y1), (20, 20, 90), -1)
            img = cv2.addWeighted(ov, 0.8, img, 0.2, 0)
            fs = (x1 - x0) / 300.0
            for txt, row in (("SYSTEM", 0.4), ("OFFLINE", 0.8)):
                (tw, th), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, fs, max(1, int(fs * 2.4)))
                cv2.putText(img, txt, (int((x0 + x1 - tw) / 2), int(y0 + (y1 - y0) * row)), cv2.FONT_HERSHEY_SIMPLEX, fs,
                            tuple(int(c * bl) for c in (120, 120, 255)), max(1, int(fs * 2.4)), cv2.LINE_AA)
        return img


class Z05(Restored):
    """'Nobody gets being forgotten like a level one.' Close on Tiko, a small smile - pull back and up: Tiko, Lv.100,
    among the families on the square; the portal closes over town hall. Hold."""
    name, dur = "Z05", D("Z05")

    def portal_amt(self, t):
        return 1.0 - ss(1.2, self.dur - 0.3, t)

    def cast(self, t):
        out = [(TIKO, self.tiko(t, [(0.0, "smile"), (1.4, "grin")], seed=131, hpitch=-2))]
        out += crowd_people(t, react=lambda c: dict(face="smile"), cam=[_cam([TX_ + 2.0, WY + 10.0, TZ_ + 34.0], [TX_, WY + 9.0, TZ_], 40)])
        return out

    def camera(self, t):
        k = ss(0.6, self.dur - 0.2, t) ** 1.3
        return _cam([TX_ + lerp(1.0, 4.0, k), WY + lerp(9.2, 34.0, k), TZ_ + lerp(7.5, 52.0, k)],
                    [TX_, WY + lerp(9.0, 16.0, k), TZ_ + lerp(0.0, -6.0, k)], lerp(40, 58, k), 0.003)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.portal_fx(img, cam, t)
        k = ss(0.6, 1.6, t)
        img = self.lv_tiko(img, info, cam, lvl=100, size=int(lerp(80, 50, k)))
        corr = [_cam([TX_ + 2.0, WY + 10.0, TZ_ + 34.0], [TX_, WY + 9.0, TZ_], 40)]
        for c in CROWD:
            if c["d"] > 22.0 or blocks(c, corr):
                continue
            (x, y), z = cam.world_to_screen(np.array([c["x"], c["y"] + 14.5, c["z"]]))
            if z > 0.2:
                img = w7.lv_big(img, (x, y), c["lv"], k, size=30, style="blue")
        return img


SHOTS = [X01(), X02(), X03(), X04(), X05(), X06(), M01(), M02(), M03(), M04(), M05(), M06(), M07(), Z01(), Z02(), Z03(), Z04(), Z05()]
