"""EP002 act 2: Tiko's problem (S09-S12)."""
import copy
import math

import cv2
import numpy as np

from kit import *  # noqa: F401,F403
from kit import (DShot, fig_plan, fixed, stand, simple, hold_world, rise, lerp, smooth, P_mug, P_card, P_jbox, P_necklace,
                P_heart_cloud, P_cloud, P_present, P_calendar)
import kit
import act1
from act1 import YardShot, KitchenShot, TK3

PATH_Y = SE.YARD_FLOOR["path"]


# ================================================================ S09 "Me, I drop things." + three flashbacks
SHRUG = G.Gesture([
    (0.15, 0.25, "smooth", dict(hpitch=-3, body_lean=G.FWD(-2))),
    (0.40, 0.22, "snap", dict(ra=30, la=30, rsplay=48, lsplay=48, rbend=82, lbend=82, rroll=-38, lroll=-38, rh=-30, lh=30, hroll=10)),
    (1.50, 0.40, "smooth", dict(ra=6, la=6, rsplay=22, lsplay=22, rbend=26, lbend=26, rroll=0, lroll=0, rh=0, lh=0, hroll=0)),
], t_end=3.0)


class S09A(YardShot):
    name, dur = "S09A", 2.2

    def cast(self, t):
        p = stand(t, SHRUG, [(0.0, "smile"), (0.5, "confused")], x=0.0, y=PATH_Y, z=8.0, yaw=0, spans=[(0.15, 0.6), (0.75, 1.35)])
        return [(TIKO, p)]

    def plan(self, t, parts):
        return fig_plan(parts, ["tiko"], yaw=0, az=15, fill=0.72, tau=0.6)


T_SLIP = 0.75
DROP = G.Gesture([
    (0.0, 0.3, "smooth", dict(ra=48, rbend=60, rsplay=22, hpitch=6)),
    (T_SLIP, 0.12, "snap", dict(rh=35, ra=56)),
    (T_SLIP + 0.15, 0.35, "snap", dict(ra=110, rbend=20, hpitch=-26, body_lean=G.FWD(-4))),          # grabs after it, too late
    (T_SLIP + 0.9, 0.6, "smooth", dict(ra=20, rbend=26, rh=0, hpitch=-30)),
], t_end=4.0)


def flash_grade(img, label, t):
    f = img.astype(np.float32)
    g = f @ np.array([0.11, 0.59, 0.3])
    sep = np.stack([g * 0.82, g * 0.98, g * 1.12], -1)                 # BGR warm sepia
    f = f * 0.45 + sep * 0.55
    Hh, Ww = f.shape[:2]
    yy, xx = np.mgrid[0:Hh, 0:Ww]
    v = ((xx - Ww / 2) / (Ww * 0.62)) ** 2 + ((yy - Hh / 2) / (Hh * 0.62)) ** 2
    f *= np.clip(1.15 - 0.55 * v, 0.35, 1.0)[..., None]
    img = np.clip(f, 0, 255).astype(np.uint8)
    return core.text_layer(img, [dict(text=label, x=core.W / 2, y=core.H * 0.12, size=78, stroke_w=6, font=core.FONT_CAPTION,
                                      alpha=clamp01(t / 0.2))])


# V3: in the flashbacks Tiko is younger -> smaller (uniform scale, same design/proportions). The camera frames
# the space a grown-up Tiko would fill, so he visibly grows from shot to shot (6 -> 9 -> last year -> now).
def kid_tiko(s):
    f = copy.copy(TIKO)
    f.scale = s
    return f


_REF_BOX = {}


def adult_box(x, z, yaw=0):
    """Bounding-box corners of a full-size standing Tiko at (x, z): the framing reference for the flashbacks."""
    key = (round(x, 3), round(z, 3), yaw)
    if key not in _REF_BOX:
        p = stand(0.0, None, [(0.0, "smile")], x=x, y=PATH_Y, z=z, yaw=yaw)
        P = CD.figure_parts(TIKO, p)["all"]
        lo, hi = P.min(0), P.max(0)
        _REF_BOX[key] = np.array([[xx, yy, zz] for xx in (lo[0], hi[0]) for yy in (lo[1], hi[1]) for zz in (lo[2], hi[2])])
    return _REF_BOX[key]


class Flashback(YardShot):
    label, item, age = "", None, 1.0

    @property
    def kid(self):
        if not hasattr(self, "_kid"):
            self._kid = kid_tiko(self.age)
        return self._kid

    def cast(self, t):
        p = stand(t, DROP, [(0.0, "smile"), (T_SLIP + 0.08, "gasp"), (T_SLIP + 1.3, "shock")], x=0.0, y=PATH_Y, z=6.0, yaw=0)
        p["still"] = True
        if t < T_SLIP:
            p["hold_r"] = hold_world(lambda sc, M, owner: self.item(sc, M @ Ms(self.age), owner), 0,
                                     offset=tuple(np.array(self.hold_off) * self.age))
        return [(self.kid, p)]

    def item_pos(self, t):
        if not hasattr(self, "_h0"):
            p = stand(T_SLIP - 0.01, DROP, [(0, "smile")], x=0.0, y=PATH_Y, z=6.0, yaw=0)
            self._h0 = kit.hand_pos(self.kid, p, "r") + np.array(self.hold_off) * self.age
        u = t - T_SLIP
        return self._h0 + np.array([self.drift * math.sin(u * 2.5), rise(u, 4.0, 6.5), -0.3 * u])

    def props(self, sc, t):
        if t >= T_SLIP:
            u = t - T_SLIP
            self.item(sc, Mt(*self.item_pos(t)) @ My(self.spin * u) @ Mz(self.rock * math.sin(u * 4.0)) @ Ms(self.age), "item")

    def plan(self, t, parts):
        ex = [adult_box(0.0, 6.0)]
        if t >= T_SLIP:
            ex.append(self.item_pos(min(t, T_SLIP + 1.1)) + np.array([[0, 1.4, 0]]))
        return fig_plan(parts, ["tiko"], yaw=0, az=self.az, fill=0.7, tau=0.45, extra=np.vstack(ex), elev=2)

    def frame(self, t):
        return flash_grade(super().frame(t), self.label, t)


class S09B(Flashback):
    name, dur, label, age = "S09B", 2.55, "AGE 6", 0.58
    hold_off, drift, spin, rock, az = (0.0, -0.9, 0.5), 0.3, 60, 8, 15
    item = staticmethod(lambda sc, M, owner: P_mug(sc, M @ Ms(1.25), owner))


# ---------------------------------------------------------------- S09C (V3): age 9 - he trips, falls flat, the present flies off
def P_gift(sc, M, owner="env"):
    """Small wrapped gift box (centre at M): pink paper, gold ribbon cross, bow on top."""
    pink, gold = (236, 96, 156), (250, 206, 60)
    sc.add("box", (1.5, 1.2, 1.5, 0.12), M, pink, 0.55, owner=owner)
    sc.add("box", (1.56, 1.26, 0.3, 0.06), M, gold, 0.8, owner=owner)
    sc.add("box", (0.3, 1.26, 1.56, 0.06), M, gold, 0.8, owner=owner)
    for sx in (-1, 1):
        sc.add("sph", (), M @ Mt(sx * 0.3, 0.72, 0) @ Mz(sx * 25) @ Ms(0.36, 0.2, 0.22), gold, 0.85, owner=owner)
    sc.add("sph", (), M @ Mt(0, 0.7, 0) @ Ms(0.14), gold, 0.85, owner=owner)


T_TRIP, T_LAND = 1.05, 1.5
FALL_YAW, FALL_X0, FALL_Z = 0.0, 0.0, 0.5


def fall_u(t):
    """0 upright .. 1 flat on the belly (gravity: accelerating), with a little bounce on landing."""
    if t <= T_TRIP:
        return 0.0
    if t <= T_LAND:
        return ((t - T_TRIP) / (T_LAND - T_TRIP)) ** 2
    v = t - T_LAND
    return 1.0 - 0.07 * math.exp(-v * 9.0) * abs(math.sin(v * 16.0))


class S09C(Flashback):
    """Age 9: walks along the path with Grandma's present, catches his toe, falls flat - the present sails up and away."""
    name, dur, label, age = "S09C", 3.4, "AGE 9", 0.76
    az = 14
    SPEED = 2.6

    def walk_d(self, t):
        return self.SPEED * min(t, T_TRIP) + 0.5 * self.SPEED * max(0.0, min(t, T_LAND) - T_TRIP)

    def pose(self, t):
        d = self.walk_d(t)
        yr = math.radians(FALL_YAW)
        x, z = FALL_X0 + d * math.sin(yr), FALL_Z + d * math.cos(yr)
        u = fall_u(t)
        faces = [(0.0, "smile"), (T_TRIP + 0.05, "gasp"), (T_LAND + 0.05, "shock"), (T_LAND + 0.9, "sad")]
        tw = min(t, T_TRIP)
        ph = tw * 2 * math.pi * 2.3
        sw = 26 * math.sin(ph) * (1 - u)
        trip = clamp01((t - T_TRIP) / 0.25)
        p = simple(t, faces, x=x, y=PATH_Y, z=z, yaw=FALL_YAW)
        p["rl"] = lerp(sw, -18.0, trip)                 # the back leg trails...
        p["ll"] = lerp(-sw, 24.0, trip)                 # ...the front one is caught
        p["lean"] = core.FWD(87.0 * u)
        arms = clamp01((t - T_TRIP) / 0.3)
        p["ra"] = lerp(58.0, 165.0, smooth(arms))     # holding the box -> thrown forward, superman landing
        p["la"] = lerp(58.0, 158.0, smooth(arms))
        p["rh"], p["lh"] = 0.0, 0.0
        p["hpitch"] = 8.0 if t < T_TRIP else lerp(8.0, -48.0, smooth(clamp01((t - T_LAND - 0.35) / 0.5)))
        p["look"] = (0.0, 0.0) if t < T_LAND + 0.4 else (0.0, 0.55)
        p["still"] = True
        return p

    def cast(self, t):
        return [(self.kid, self.pose(t))]

    def _hands(self, t):
        sc = r3d2.Scene()
        out = mfig.build(sc, self.kid, dict(self.pose(t), hold_r=None, hold_l=None))
        return (np.asarray(out["hand_r"]) + np.asarray(out["hand_l"])) / 2

    T_REL = T_TRIP + 0.14

    def gift_pos(self, t):
        yr = math.radians(FALL_YAW)
        fwd = np.array([math.sin(yr), 0.0, math.cos(yr)])
        if t <= self.T_REL:
            return self._hands(t) + fwd * 0.75 * self.age + np.array([0, -0.15, 0])
        if not hasattr(self, "_g0"):
            self._g0 = self.gift_pos(self.T_REL)
        u = t - self.T_REL
        return self._g0 + fwd * (1.4 * u) / (1 + 1.2 * u) + np.array([0, 2.4 * u + rise(u, 2.6, 4.5), 0])

    def props(self, sc, t):
        g = self.gift_pos(t)
        u = max(0.0, t - self.T_REL)
        P_gift(sc, Mt(*g) @ My(FALL_YAW + 160 * u) @ Mz(-60 * u) @ Ms(self.age), "item")

    def plan(self, t, parts):
        yr = math.radians(FALL_YAW)
        ex = [adult_box(FALL_X0 + 2.0 * math.sin(yr), FALL_Z + 2.0 * math.cos(yr), FALL_YAW),
              adult_box(FALL_X0 + 6.5 * math.sin(yr), FALL_Z + 6.5 * math.cos(yr), FALL_YAW)[::2]]
        if t > self.T_REL:
            ex.append(self.gift_pos(min(t, self.T_REL + 1.5))[None] + np.array([[0, 1.2, 0]]))
        return fig_plan(parts, ["tiko"], yaw=FALL_YAW, az=self.az, fill=0.78, tau=0.7, extra=np.vstack(ex), elev=3)


class S09D(Flashback):
    name, dur, label, age = "S09D", 3.35, "LAST YEAR", 0.9
    hold_off, drift, spin, rock, az = (0.0, -0.7, 0.5), 0.4, 50, 10, 15

    @staticmethod
    def item(sc, M, owner):
        P_jbox(sc, M @ Ms(1.4), owner, lid=35)
        P_necklace(sc, M @ Mt(0, 0.95, 0.1) @ Ms(0.35), owner)


# ================================================================ S10 school: "Butterfingers", "Sky Delivery"
class SchoolShot(DShot):
    set_name = "school"
    light = kit.L_DAY
    sky = kit.SKY_DAY
    shadow_center = (0, 0, 6)

    def build_set(self, sc):
        SE.school(sc)


SY = SE.YARD_Y


def pointer(fig, x, z, yaw, t, seed, face="laugh"):
    p = simple(t + seed, [(0.0, face)], x=x, y=SY, z=z, yaw=yaw)
    p["ra"] = 88 + 4 * math.sin(t * 9 + seed)
    p["rsplay"] = 6.0
    p["la"] = 30 + 20 * abs(math.sin(t * 6 + seed))            # holds the belly, laughing
    p["lean"] = core.FWD(4 + 4 * abs(math.sin(t * 7 + seed)))
    p["hy"] = 10 * math.sin(t * 5 + seed)
    return p


T_PUSH, T_TEAR = 3.1, 4.3


class S10(SchoolShot):
    """V2: the taunts, then the camera pushes into Tiko's face - he is hurt, a tear wells up and (falls-up world) floats away."""
    name, dur = "S10", 6.8

    def cast(self, t):
        tk = simple(t, [(0.0, "sad"), (1.2, "serious"), (2.3, "sad")], x=0.0, y=SY, z=6.0, yaw=0)
        tk["hy"] = key(t, [(0.0, -18), (1.6, -18), (2.3, 30), (3.2, 30), (3.9, 4), (6.8, 2)])
        tk["hpitch"] = key(t, [(0.0, 0), (3.3, 0), (4.0, 9), (5.6, 7), (6.4, -6)])     # head sinks, then follows the tear up
        tk["look"] = (0.0, -0.4) if 3.6 < t < 5.5 else ((0.0, 0.5) if t >= 5.5 else (0.0, 0.0))
        tk["still"] = True
        sis = simple(t, [(0.0, "smile"), (2.3, "laugh")], x=6.2, y=SY, z=7.0, yaw=-60)
        sis["ra"] = key(t, [(0.0, 10), (2.2, 10), (2.5, 128), (6.8, 125)])          # hand over the mouth, giggling
        sis["lean"] = core.FWD(5 * abs(math.sin(t * 8))) if t > 2.4 else 0.0
        return [(TIKO, tk), (kit.KID3, pointer(kit.KID3, -5.4, 8.5, 125, t, 0.0)), (kit.KID4, pointer(kit.KID4, -2.6, 10.5, 155, t, 0.7)),
                (SISTER, sis)]

    def props(self, sc, t):
        if t > T_TEAR:
            kit.P_tear(sc, self.info["tiko"][0]["Hm"], t, T_TEAR, side=1)

    def plan(self, t, parts):
        if t < T_PUSH:
            return fig_plan(parts, ["tiko", "kid3", "kid4", "sister"], yaw=0, az=10, elev=8, fill=0.6, tau=0.8, fit_width=15.0, fov=40)
        hm = np.asarray(self.info_hm(t))
        ex = hm[None] + np.array([[0, 2.6, 0], [0, -1.6, 0]])
        return fig_plan(parts, ["tiko"], yaw=0, az=24, elev=7, fill=0.5, tau=0.95, close=True, extra=ex, fov=34)

    def info_hm(self, t):
        fp = self.parts(round(t, 6))["tiko"][0]
        return fp["head_c"]


# ================================================================ S11 Grandma at the window, the same cloud every evening
WIN = dict(x0=-5.0, x1=5.0, y0=8.0, y1=17.0)
CLOUD = (30.0, 62.0, 70.0)


def window_set(sc):
    import yard3
    B = yard3.box
    wall, trim = (196, 214, 232), (248, 248, 246)
    sc.add("box", (400, 0.8, 400, 0.1), Mt(0, -0.4, 60), C("#4FA845"), 0.5, layer=0, mat=r3d2.MAT_GRASS)
    B(sc, -22, 0, -0.8, WIN["x0"], 30, 0.0, wall, 0.4, r3d2.MAT_BRICK, step=8.0)
    B(sc, WIN["x1"], 0, -0.8, 22, 30, 0.0, wall, 0.4, r3d2.MAT_BRICK, step=8.0)
    B(sc, WIN["x0"], 0, -0.8, WIN["x1"], WIN["y0"], 0.0, wall, 0.4, r3d2.MAT_BRICK, step=8.0)
    B(sc, WIN["x0"], WIN["y1"], -0.8, WIN["x1"], 30, 0.0, wall, 0.4, r3d2.MAT_BRICK, step=8.0)
    B(sc, -22, 30, -12, 22, 31, 0.6, (90, 70, 60), 0.4)                                  # eave
    # frame + sill
    B(sc, WIN["x0"] - 0.6, WIN["y0"] - 0.6, -0.9, WIN["x1"] + 0.6, WIN["y0"], 1.2, trim, 0.6)
    B(sc, WIN["x0"] - 0.6, WIN["y1"], -0.9, WIN["x1"] + 0.6, WIN["y1"] + 0.6, 0.3, trim, 0.6)
    for x in (WIN["x0"] - 0.6, WIN["x1"]):
        B(sc, x, WIN["y0"], -0.9, x + 0.6, WIN["y1"], 0.3, trim, 0.6)
    for sx in (-1, 1):                                                                   # open shutters
        B(sc, (WIN["x0"] - 3.6) if sx < 0 else WIN["x1"] + 0.7, WIN["y0"], 0.1, (WIN["x0"] - 0.7) if sx < 0 else WIN["x1"] + 3.6, WIN["y1"], 0.5,
          C("#2E5E9E"), 0.5)
    # flower box
    B(sc, WIN["x0"], WIN["y0"] - 2.4, 0.0, WIN["x1"], WIN["y0"] - 0.6, 1.8, (150, 96, 58), 0.5)
    rng = np.random.default_rng(4)
    for i in range(14):
        sc.add("sph", (), Mt(WIN["x0"] + 0.6 + i * 0.68, WIN["y0"] - 0.2 + rng.uniform(0, 0.5), 0.9) @ Ms(0.42),
               [C("#FF5D8F"), C("#FFD43B"), (250, 250, 250)][i % 3], 0.6)
    # room behind: warm lamp-lit walls, a picture
    B(sc, -12, 0, -14, 12, 30, -13, (216, 170, 120), 0.4, r3d2.MAT_MATTE)
    B(sc, -12, 0, -14, -11, 30, -0.8, (216, 170, 120), 0.4, r3d2.MAT_MATTE)
    B(sc, 11, 0, -14, 12, 30, -0.8, (216, 170, 120), 0.4, r3d2.MAT_MATTE)
    B(sc, -12, 0, -14, 12, 0.2, -0.8, (140, 96, 60), 0.4, r3d2.MAT_MATTE)
    B(sc, -12, 26, -14, 12, 27, -0.8, (230, 200, 160), 0.4, r3d2.MAT_MATTE)
    B(sc, -2.5, 11.5, -13.1, 2.5, 15.5, -12.8, (196, 152, 64), 0.6)
    sc.add("sph", (), Mt(6.5, 13.0, -10.0) @ Ms(1.1), (255, 228, 160), 1.0, mat=MAT_GLASS, shadow=False)   # lamp glow
    import sets3
    sets3.bush(sc, -11, 2.5, 1.3, flowers=C("#FF5D8F"))
    sets3.bush(sc, 11, 2.5, 1.2)
    P_heart_cloud(sc, Mt(*CLOUD) @ My(-25) @ Ms(1.6))
    for i, (x, y, z) in enumerate(((-60, 70, 90), (-20, 90, 120), (70, 80, 110))):
        P_cloud(sc, Mt(x, y, z), s=1.6, seed=i, col=(250, 236, 236))


class WindowShot(DShot):
    set_name = "gma_window"
    light = kit.L_DUSK
    sky = kit.SKY_DUSK
    shadow_center = (0, 0, 0)

    def build_set(self, sc):
        window_set(sc)


def gma_window(t):
    p = simple(t, [(0.0, "smile")], x=0.0, y=4.6, z=-2.4, yaw=0, sit=True)
    p["ra"] = p["la"] = 38.0
    p["rbend"] = p["lbend"] = 42.0
    p["hpitch"] = -20.0 + 2 * math.sin(t * 0.8)
    p["hy"] = 16.0
    p["blink"] = 1.0 if 2.1 < (t % 4.0) < 2.22 else 0.0
    return p


class S11A(WindowShot):
    name, dur = "S11A", 4.2

    def cast(self, t):
        return [(GRANDMA, gma_window(t))]

    def plan(self, t, parts):
        u = smooth(t / self.dur)
        return fixed((lerp(7.0, 5.0, u), lerp(7.0, 8.0, u), lerp(26.0, 20.0, u)), (0.4, 11.6, -1.5), fov=40)


class S11B(WindowShot):
    name, dur = "S11B", 4.3

    def cast(self, t):
        return [(GRANDMA, gma_window(4.2 + t))]

    def plan(self, t, parts):
        u = smooth(t / self.dur)
        u = smooth((t - 0.3) / (self.dur - 0.6))
        tgt = np.array([lerp(0.0, CLOUD[0], u), lerp(12.0, CLOUD[1] - 4, u), lerp(-1.0, CLOUD[2], u)])
        return fixed((lerp(-9.0, -3.0, u), lerp(9.5, 8.0, u), lerp(17.0, 12.0, u)), tuple(tgt), fov=lerp(44, 38, u))


# ================================================================ S12 calendar + wrapping the present
CAL = (0.2, 12.0, SE.ROOM["z0"] + 0.1)


class S12A(KitchenShot):
    name, dur = "S12A", 2.3

    def plan(self, t, parts):
        u = smooth(t / self.dur)
        return fixed((CAL[0] + lerp(1.4, 0.6, u), CAL[1] + 0.2, CAL[2] + lerp(15.5, 12.8, u)), (CAL[0], CAL[1] - 0.3, CAL[2]), fov=40)


WRAP = G.Gesture([
    (0.1, 0.4, "smooth", dict(ra=52, la=52, rbend=70, lbend=70, rsplay=26, lsplay=26, hpitch=14)),
], t_end=6.0)
PRES = (0.2, SE.TABLE["top"] + 0.36, 2.0)
TAPE_T = (1.0, 2.0, 3.0)


class S12B(KitchenShot):
    name, dur = "S12B", 4.6

    def cast(self, t):
        p = stand(t, WRAP, [(0.0, "determined"), (3.7, "grin")], x=TK3[0], z=TK3[1], yaw=180)
        w = math.sin(t * 7.5)
        p["ra"] += 6 * w; p["la"] -= 6 * w
        p["hy"] = 8 * math.sin(t * 1.3)
        return [(TIKO, p)]

    def props(self, sc, t):
        M = Mt(*PRES) @ My(90)
        sc.add("box", (0.7, 0.7, 6.0, 0.12), M, (46, 120, 214), 0.6, owner="present")
        for i, tt in enumerate(TAPE_T):                                  # three times round with tape
            if t >= tt:
                z = (i - 1) * 1.6
                a = clamp01((t - tt) / 0.35)
                sc.add("box", (0.76, 0.76, 0.22 * a + 0.02, 0.06), M @ Mt(0, 0, z), (250, 214, 60), 0.75, owner="present")
        out = self.info["tiko"][0]
        sc.add("tube", (0.45, 0.3, 0.35, 0, 2 * math.pi, 16), Mt(*out["hand_r"]) @ Mx(90), (240, 236, 220), 0.5, owner="tape")

    def plan(self, t, parts):
        u = smooth(t / self.dur)
        return fixed((lerp(5.0, 4.2, u), lerp(11.4, 10.6, u), lerp(-5.6, -4.6, u)), (0.3, 6.8, 3.6), fov=48)


# the calendar hangs in the family kitchen from S03 on (static)
_kitchen = act1.kitchen


def kitchen_with_calendar(sc):
    _kitchen(sc)
    P_calendar(sc, Mt(*CAL))


act1.kitchen = kitchen_with_calendar
KitchenShot.build_set = lambda self, sc: act1.kitchen(sc)

SHOTS = [S09A(), S09B(), S09C(), S09D(), S10(), S11A(), S11B(), S12A(), S12B()]
