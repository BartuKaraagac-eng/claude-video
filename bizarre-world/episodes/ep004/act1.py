"""EP004 act 1: the hook (broccoli = +10 XP), the rules (homework, Dad's jokes), Grandma lvl 99, school (lvl 4).

Cameras are authored per shot (fixed lens, the camera itself moves). The system UI (windows, level badges, XP pop-ups)
is a 2D overlay after the render (engine/sysui.py)."""
import math

import numpy as np

import gesture as G
import kit
import core
import tiko_anim as TA
from kit import TIKO, DAD, SISTER, GRANDMA, DShot, SE, stand, simple, smooth, lerp, hold_world, P_mug2
from r3d2 import Cam
import stages
import sysui
import world4 as W

FPS = 30


def ss(a, b, x):
    if b <= a:
        return 1.0 if x >= b else 0.0
    return smooth(min(1.0, max(0.0, (x - a) / (b - a))))


def _cam(pos, tgt, fov, ap=0.008):
    return Cam(np.asarray(pos, float), np.asarray(tgt, float), fov=fov, ap=ap)


def head_top(info, name):
    info = info.get("info", info)
    Hm = info[name][0]["Hm"]
    return (Hm @ np.array([0, 2.15, 0, 1.0]))[:3]


def key(t, pts):
    """Piecewise smooth keyframes [(t, v), ...]."""
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            return lerp(v0, v1, smooth((t - t0) / (t1 - t0)))
    return pts[-1][1]


def badges(img, info, cam, spec, alpha=1.0):
    """spec: [(fig name, level or (old, new, t_switch, t), gold)]"""
    figs = info.get("info", info)
    for name, lvl, gold in spec:
        if name in figs:
            img = sysui.badge(img, cam, head_top(info, name), lvl, gold=gold, lift=0.9, alpha=alpha)
    return img


def xp_pop(img, cam, world, text, t, t0, dur=1.3, style="blue", size=70, dx=0):
    (x, y), z = cam.world_to_screen(np.asarray(world, float))
    if z <= 0.2:
        return img
    return sysui.pop(img, (x + dx, y), text, (t - t0) / dur, style=style, size=size)


def level_burst(img, cam, world, t, t0):
    """Ring of light when a level goes up."""
    import cv2
    u = (t - t0) / 0.7
    if u <= 0 or u >= 1:
        return img
    (x, y), z = cam.world_to_screen(np.asarray(world, float))
    if z <= 0.2:
        return img
    H, W_ = img.shape[:2]
    lay = np.zeros((H, W_), np.float32)
    cv2.circle(lay, (int(x), int(y)), int(40 + 360 * u), 1.0, int(10 + 20 * (1 - u)))
    lay = cv2.GaussianBlur(lay, (0, 0), 10)[..., None] * (1 - u) * 1.6
    out = img.astype(np.float32) + lay * np.array([255, 220, 120], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)


def glow(img, cam, world, radius, strength, col=(255, 70, 150)):   # BGR purple
    """Soft coloured glow around a world point (shadow magic)."""
    import cv2
    if strength <= 0:
        return img
    (x, y), z = cam.world_to_screen(np.asarray(world, float))
    if z <= 0.2:
        return img
    H, W_ = img.shape[:2]
    lay = np.zeros((H, W_), np.float32)
    cv2.circle(lay, (int(x), int(y)), int(radius), 1.0, -1)
    lay = cv2.GaussianBlur(lay, (0, 0), radius * 0.6)[..., None] * strength
    return np.clip(img.astype(np.float32) + lay * np.array(col, np.float32), 0, 255).astype(np.uint8)


# ================================================================ dining room (ep4_dining)
class Dining(DShot):
    set_name = "ep4_dining4"
    light = kit.L_IN
    sky = kit.SKY_IN
    shadow_center = (0, 0, 4)

    def build_set(self, sc):
        W.dining(sc)


TK = (0.0, 5.6)                                # Tiko stands behind the table, facing the camera (-z)
DAD_X = SE.CHAIR_DAD[0] - 0.82
SIS_X = SE.CHAIR_GMA[0] + 0.82


def dad_seated(t, faces, **kw):
    p = simple(t, faces, x=DAD_X, y=SE.SIT_BASE_Y, z=0.0, yaw=90, sit=True)
    p.update(ra=22.0, la=22.0)
    p.update(kw)
    return p


def sis_seated(t, faces, **kw):
    p = simple(t, faces, x=SIS_X, y=SE.SIT_BASE_Y, z=0.0, yaw=-90, sit=True)
    p.update(ra=24.0, la=24.0)
    p.update(kw)
    return p


EAT = G.Gesture([
    (0.10, 0.60, "smooth", dict(ra=145, rbend=20, rsplay=-20, rroll=30, hpitch=-4)),   # broccoli up to the mouth (solved)
    (1.15, 0.45, "smooth", dict(ra=30, rbend=30, rsplay=20, rroll=0, hpitch=0)),
], t_end=6.0)


class S01(Dining):
    """Hook: he forces down a broccoli floret - a blue system window slams in, '+10 XP', his badge ticks 3 -> 4."""
    name, dur = "S01", 4.8
    T_BITE, T_WIN, T_LVL = 0.95, 1.35, 2.35

    def cast(self, t):
        p = stand(t, EAT, [(0.0, "serious"), (self.T_BITE, "chew"), (self.T_WIN + 0.1, "shock"), (self.T_LVL + 0.15, "grin")],
                  x=TK[0], z=TK[1], yaw=180)
        if t < self.T_BITE + 0.1:
            p["hold_r"] = hold_world(lambda sc, M, owner: W.P_broccoli(sc, M, owner, s=0.75), 180, offset=(0, -1.5, 0.35))
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        pos = [lerp(1.8, 1.0, k), lerp(8.4, 8.8, k), lerp(-11.0, -7.5, k)]
        return _cam(pos, [0.0, lerp(7.4, 8.0, k), TK[1]], 36)

    def overlays(self, img, t, info):
        cam = info["cam"]
        lvl = 3 if t < self.T_LVL else 4
        img = badges(img, info, cam, [("tiko", lvl, False)])
        img = level_burst(img, cam, head_top(info, "tiko") + np.array([0, 1.5, 0]), t, self.T_LVL)
        img = sysui.window(img, "SYSTEM", [("Ate a vegetable.", ""), ("+10 XP", "accent")], (540, 1400),
                           (t - self.T_WIN) / 0.35 if t < 3.9 else (4.25 - t) / 0.35 * 1.0, width=700, size=54)
        if self.T_LVL <= t < self.T_LVL + 1.4:
            img = sysui.pop(img, (540, 1140), "LEVEL UP!", (t - self.T_LVL) / 1.4, size=96)
        return img


class S02A(Dining):
    """Broccoli gives ten: Sister eats a whole floret, proud (+10 XP). Everyone has a badge (Dad 38)."""
    name, dur = "S02A", 2.6

    def cast(self, t):
        sis = sis_seated(t, [(0.0, "grin"), (0.9, "chew"), (1.6, "smug")])
        sis["ra"] = key(t, [(0.0, 24), (0.3, 92), (0.95, 92), (1.3, 30)])
        sis["rbend"] = key(t, [(0.0, 22), (0.3, 80), (0.95, 80), (1.3, 30)])
        if t < 0.95:
            sis["hold_r"] = hold_world(lambda sc, M, owner: W.P_broccoli(sc, M, owner, s=0.7), -90, offset=(0, 0.2, 0))
        dad = dad_seated(t, [(0.0, "smile")])
        tk = stand(t + 5.0, None, [(0.0, "neutral")], x=TK[0], z=TK[1], yaw=180)
        return [(TIKO, tk), (DAD, dad), (SISTER, sis)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-2.2, -1.8, k), 9.6, lerp(-6.6, -6.0, k)], [SIS_X, 7.6, 0.0], 40)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = badges(img, info, cam, [("tiko", 4, False), ("dad", 38, False), ("sister", 6, False)])
        return xp_pop(img, cam, head_top(info, "sister") + np.array([0, -0.6, 0]), "+10 XP", t, 1.0, dx=260)


class Room(DShot):
    set_name = "ep4_room_d"
    light = W.L_DAYROOM
    sky = W.SKY_DAYROOM
    shadow_center = (-6, 0, -4)

    def build_set(self, sc):
        W.room_day(sc)


STOOL = (-17.0, -9.7)
BOOK = np.array([-18.6, W.DESK["top"], -14.4])


class S02B(Room):
    """Homework gives twenty: he slaps his homework book shut at the desk, +20 XP."""
    name, dur = "S02B", 2.4
    T_SHUT = 0.85

    def cast(self, t):
        p = simple(t, [(0.0, "determined"), (self.T_SHUT + 0.15, "grin")], x=STOOL[0], y=4.4 - 1.55, z=STOOL[1] + 0.82, yaw=180, sit=True)
        p["ra"] = key(t, [(0.0, 58), (0.5, 78), (self.T_SHUT, 50), (1.6, 50)])
        p["rbend"] = key(t, [(0.0, 50), (0.5, 70), (self.T_SHUT, 36)])
        p["la"] = 50.0
        p["lbend"] = 50.0
        p["hpitch"] = key(t, [(0.0, 14), (self.T_SHUT + 0.2, 14), (1.3, -4)])
        return [(TIKO, p)]

    def props(self, sc, t):
        W.P_book(sc, kit.Mt(*BOOK) @ kit.My(10), open_=1.0 - ss(0.35, self.T_SHUT, t))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-5.5, -6.5, k), lerp(16.5, 16.0, k), lerp(-1.0, -2.0, k)], [-17.0, 8.6, -12.4], 40)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = badges(img, info, cam, [("tiko", 4, False)])
        return xp_pop(img, cam, BOOK + np.array([1.2, 1.2, 0]), "+20 XP", t, self.T_SHUT + 0.05)


FINGER_GUN = G.Gesture([
    (0.30, 0.30, "snap", dict(ra=86, rbend=20, rsplay=10, rh=-80, hroll=-8)),
    (2.20, 0.45, "smooth", dict(ra=22, rbend=22, rsplay=20, rh=0, hroll=0)),
], t_end=6.0)


class S03(Dining):
    """Dad's jokes give zero: big grin, finger gun at Tiko - '+0 XP'. Tiko and Sister stare."""
    name, dur = "S03", 3.4

    def cast(self, t):
        dad = dad_seated(t, [(0.0, "grin"), (0.35, "laugh"), (1.6, "grin"), (2.4, "confused")])
        s = FINGER_GUN.sample(t)
        dad.update(ra=s["ra"], rbend=s["rbend"], rsplay=s["rsplay"], rh=s["rh"], hroll=s["hroll"])
        sis = sis_seated(t, [(0.0, "neutral"), (1.2, "serious")])
        sis["hy"] = 18.0
        tk = stand(t + 5.0, None, [(0.0, "neutral"), (1.0, "serious")], x=TK[0], z=TK[1], yaw=180, extra=dict(hy=-28.0))
        return [(TIKO, tk), (DAD, dad), (SISTER, sis)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(4.4, 3.8, k), 10.2, lerp(-9.6, -8.8, k)], [-5.4, 8.4, 0.0], 40)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = badges(img, info, cam, [("tiko", 4, False), ("dad", 38, False), ("sister", 6, False)])
        return xp_pop(img, cam, head_top(info, "dad") + np.array([0, -0.6, 0]), "+0 XP", t, 1.0, dur=1.8, style="red", dx=-240)


# ---------------------------------------------------------------- Grandma, level 99, mostly knits
GM_POS = (W.ARMCHAIR[0] + 0.3, W.ARMCHAIR[2])
NEEDLES = np.array([W.ARMCHAIR[0] - 2.2, 6.4, W.ARMCHAIR[2]])


class S04(Dining):
    """Grandma (gold badge, lvl 99) in her armchair on a mountain of scarves. She sips her tea - and her needles keep
    knitting on their own for a beat, with a faint purple wisp (clue)."""
    name, dur = "S04", 5.8
    T_SIP0, T_SIP1 = 1.9, 3.9

    def cast(self, t):
        gm = simple(t, [(0.0, "smile"), (self.T_SIP0 + 0.4, "neutral"), (self.T_SIP1, "smile")], x=GM_POS[0], y=3.3 - 1.55,
                    z=GM_POS[1], yaw=-90, sit=True)
        sip = ss(self.T_SIP0, self.T_SIP0 + 0.5, t) * (1 - ss(self.T_SIP1 - 0.5, self.T_SIP1, t))
        gm["ra"] = lerp(52, 100, sip)
        gm["rbend"] = lerp(60, 92, sip)
        gm["rsplay"] = lerp(24, 18, sip)
        gm["la"] = lerp(52, 30, sip)
        gm["lbend"] = lerp(60, 40, sip)
        gm["hpitch"] = lerp(8, -6, sip)
        gm["hold_r"] = hold_world(lambda sc, M, owner: P_mug2(sc, M, owner, col=(214, 60, 80)), -90, offset=(0, 0.1, 0)) if sip > 0.02 else None
        return [(GRANDMA, gm)]

    def props(self, sc, t):
        W.P_needles(sc, kit.Mt(*NEEDLES) @ kit.My(-90), t=t)
        w = ss(self.T_SIP0 + 0.4, self.T_SIP0 + 0.8, t) * (1 - ss(self.T_SIP1 - 0.6, self.T_SIP1 - 0.2, t))
        if w > 0:                                   # a faint purple wisp curls round the needles while she drinks
            for k in range(6):
                a = t * 3.0 + k * 1.05
                sc.add("sph", (), kit.Mt(NEEDLES[0] + 0.3 * math.sin(a), NEEDLES[1] - 0.8 + 0.35 * k, NEEDLES[2] + 0.9 * math.cos(a))
                       @ kit.Ms(0.22 * w), (150, 60, 300), 0.2, mat=W.MAT_EMIT, shadow=False)
        if t < self.T_SIP0 + 0.2:
            P_mug2(sc, kit.Mt(W.ARMCHAIR[0] - 3.6, 0.0, W.ARMCHAIR[2] - 3.4), col=(214, 60, 80))   # on the floor by the chair

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        pos = [lerp(-9.0, -6.0, k), lerp(5.5, 8.5, k), lerp(25.0, 21.5, k)]
        return _cam(pos, [lerp(5.0, 7.0, k), lerp(6.5, 8.6, k), lerp(16.5, 15.2, k)], 40)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = badges(img, info, cam, [("grandma", 99, True)])
        w = ss(self.T_SIP0 + 0.4, self.T_SIP0 + 0.8, t) * (1 - ss(self.T_SIP1 - 0.6, self.T_SIP1 - 0.2, t))
        return glow(img, cam, NEEDLES, 120, 0.9 * w)


# ================================================================ school yard: level 4, the weakest kid in school
SY = SE.YARD_Y


def kid_walk(fig, path, t0, speed=5.0, face="smile"):
    wk = core.Walker(path, t0=t0, speed=speed, y=SY)
    return wk


class School(stages.SchoolShot):
    pass


class S05(School):
    """Three big-level kids stride past in the foreground; Tiko (lvl 4) small between them."""
    name, dur = "S05", 3.6
    WALKS = None

    def walkers(self):
        if self.WALKS is None:
            S05.WALKS = [(W.KID_A, core.Walker([(-12, 10.0), (22, 10.0)], t0=0.0, speed=6.0, y=SY), "smug"),
                         (W.KID_B, core.Walker([(-17, 13.5), (22, 13.5)], t0=0.3, speed=7.0, y=SY), "grin"),
                         (W.KID_C, core.Walker([(13, 6.5), (-22, 6.5)], t0=0.0, speed=6.0, y=SY), "smile")]
        return self.WALKS

    def cast(self, t):
        out = [(TIKO, stand(t, None, [(0.0, "neutral"), (1.4, "sad")], x=0.0, y=SY, z=-2.0, yaw=0, extra=dict(hpitch=-10)))]
        for fig, wk, face in self.walkers():
            out.append((fig, TA.walk_pose(wk, t, face=face)))
        return out

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-2.0, 1.0, k), 4.2, 26.0], [0.0, 7.0, -2.0], 40, 0.012)

    def overlays(self, img, t, info):
        cam = info["cam"]
        return badges(img, info, cam, [("tiko", 4, False), ("kid_a", 17, False), ("kid_b", 21, False), ("kid_c", 14, False)])


class S06(School):
    """A ball bounces off his cap: '-1 HP'."""
    name, dur = "S06", 2.4
    T_HIT = 0.75

    def cast(self, t):
        hit = ss(self.T_HIT, self.T_HIT + 0.16, t) * (1 - ss(self.T_HIT + 0.3, self.T_HIT + 0.9, t))
        p = stand(t, None, [(0.0, "sad"), (self.T_HIT, "shock"), (self.T_HIT + 0.6, "sad")], x=0.0, y=SY, z=-2.0, yaw=0,
                  extra=dict(hpitch=-10 + 11 * hit, hroll=5 * hit))
        return [(TIKO, p)]

    def ball(self, t):
        top = np.array([0.0, SY + 10.6, -2.2])
        if t < self.T_HIT:
            u = t / self.T_HIT
            return top + np.array([lerp(-14.0, 0.0, u), 6.0 * (1 - u) + 2.0 * math.sin(u * math.pi), 0.0])
        u = t - self.T_HIT
        return top + np.array([4.0 * u, 7.0 * u - 9.0 * u * u, 1.5 * u])

    def props(self, sc, t):
        W.P_ball(sc, kit.Mt(*self.ball(t)) @ kit.My(400 * t))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(3.0, 2.4, k), 9.0, lerp(17.0, 16.0, k)], [0.0, SY + 8.4, -2.0], 38, 0.01)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = badges(img, info, cam, [("tiko", 4, False)])
        return xp_pop(img, cam, head_top(info, "tiko") + np.array([1.5, 0.6, 0]), "-1 HP", t, self.T_HIT + 0.05, dur=1.4, style="red")


SHOTS = [S01(), S02A(), S02B(), S03(), S04(), S05(), S06()]
