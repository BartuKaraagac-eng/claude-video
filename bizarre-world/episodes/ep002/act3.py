"""EP002 act 3: escalation + twist (S13-S20)."""
import math

import numpy as np

from kit import *  # noqa: F401,F403
from kit import (DShot, fig_plan, fixed, stand, simple, hold_world, rise, lerp, smooth, caption_title,
                P_balloon, P_string, P_cake, P_present, P_skyrod, P_hat, P_mug, P_card, P_jbox, P_necklace, P_hedgehog,
                P_heart_cloud, P_cloud, P_biplane, P_umbrella)
import kit
import act2  # noqa: F401  (calendar in the kitchen)
from act1 import StreetShot, KitchenShot, YardShot

WY = SE.WALK_Y
PATH_Y = SE.YARD_FLOOR["path"]
YELLOW = (250, 200, 40)
BR = 1.4                       # sister's balloon radius
RIB = 5.0                      # ribbon present <-> balloon


def mid(a, b):
    return (np.asarray(a, float) + np.asarray(b, float)) / 2


def cake_at(sc, pos, t, yaw=0.0, flame=1.0, s=1.0, owner="cake"):
    P_cake(sc, Mt(*pos) @ My(yaw) @ Ms(s), owner, flame=flame, t=t)


def present_vertical(sc, grip, owner="present"):
    P_present(sc, Mt(*grip) @ Mt(0, 1.4, 0) @ Mx(90), owner)


# ================================================================ S13 the sister hands him the cake (+ her balloon)
SIS13, TK13 = (-2.0, 9.0), (2.0, 9.0)
T_HAND, T_TIE = 1.45, 3.6
BAL13_A, BAL13_B = np.array([-3.7, BR * 1.12, 10.6]), np.array([3.3, BR * 1.12, 10.9])

TIKO13 = G.Gesture([
    (0.9, 0.45, "smooth", dict(ra=58, rbend=74, rsplay=18, hpitch=-6)),
    (T_HAND + 0.2, 0.4, "smooth", dict(hpitch=-16, body_lean=G.FWD(-3))),
    (2.9, 0.4, "smooth", dict(la=30, lsplay=26, hy=18, hpitch=-14)),
    (T_TIE + 0.3, 0.4, "smooth", dict(la=14, hy=-6, hpitch=-4)),
], t_end=7.0)


def sis13(t):
    p = simple(t, [(0.0, "smile"), (T_HAND + 0.3, "smug"), (T_TIE + 0.2, "grin")], x=SIS13[0], z=SIS13[1], yaw=62)
    p["ra"] = key(t, [(0.0, 52), (T_HAND - 0.3, 62), (T_HAND, 64), (T_HAND + 0.4, 12), (6.3, 10)])
    p["la"] = key(t, [(0.0, 52), (T_HAND - 0.3, 62), (T_HAND, 64), (T_HAND + 0.4, 12), (2.8, 12), (3.3, 58), (T_TIE, 62), (T_TIE + 0.5, 10)])
    p["hy"] = key(t, [(0.0, 0), (2.8, 0), (3.2, 14), (T_TIE + 0.4, 0)])
    return p


class S13(KitchenShot):
    name, dur = "S13", 6.3

    def cast(self, t):
        p = stand(t, TIKO13, [(0.0, "smile"), (T_HAND + 0.15, "shock"), (2.6, "scared"), (T_TIE + 0.5, "serious")],
                  x=TK13[0], z=TK13[1], yaw=-62)
        return [(SISTER, sis13(t)), (TIKO, p)]

    def props(self, sc, t):
        so, to = self.info[SISTER.name][0], self.info["tiko"][0]
        if t < T_HAND:
            c = mid(so["hand_r"], so["hand_l"]) + np.array([0, 0.25, 0])
        else:
            k = smooth((t - T_HAND) / 0.25)
            c = lerp(mid(so["hand_r"], so["hand_l"]) + np.array([0, 0.25, 0]), np.asarray(to["hand_r"]) + np.array([0.3, 0.2, 0]), k) \
                if t < T_HAND + 0.25 else np.asarray(to["hand_r"]) + np.array([0.3, 0.2, 0])
        cake_at(sc, c, t)
        present_vertical(sc, to["hand_l"])
        k = smooth((t - 3.0) / 1.2)
        bc = lerp(BAL13_A, BAL13_B, k) + np.array([0, 0.12 * abs(math.sin(t * 3.0)), 0])
        P_balloon(sc, Mt(*bc) @ Mz(8 * math.sin(t * 2.0)), "balloon", col=YELLOW, r=BR)
        knot = bc - np.array([0, BR * 1.12 + 0.3, 0])
        hand = so["hand_l"] if t < T_TIE else to["hand_l"]
        P_string(sc, hand, knot, sag=0.5)

    def plan(self, t, parts):
        u = smooth(t / self.dur)
        return fixed((0.3, 6.6, lerp(26.2, 25.0, u)), (0.0, 5.0, 9.4), fov=56)


# ================================================================ S14 present tied to the balloon, proud walk
TK14 = (20.0, 1.0)
T_REL = 0.75
HOVER = WY + BR * 1.12 + 1.9


def present14(t, hand_l0):
    """Present centre: in his raised hand until T_REL, then up until the ribbon is taut above the balloon."""
    if t < T_REL:
        return None
    u = t - T_REL
    start = np.asarray(hand_l0) + np.array([0, 0.9, 0])
    return start + np.array([0, rise(u, 9.0, 7.0), 0])


TIKO14 = G.Gesture([
    (0.0, 0.3, "smooth", dict(la=118, lbend=30, lsplay=30, ra=52, rbend=74, hpitch=-14)),
    (T_REL, 0.1, "snap", dict(lh=40)),
    (T_REL + 0.35, 0.45, "smooth", dict(la=40, lbend=40, lh=0, hpitch=-26, hy=-14)),
    (1.9, 0.45, "smooth", dict(ra=52, la=52, rbend=64, lbend=64, rsplay=14, lsplay=14, hpitch=-4, hy=0)),
], t_end=5.0)


class S14A(StreetShot):
    name, dur = "S14A", 4.1

    def __init__(self):
        super().__init__()
        self._h0 = None

    def cast(self, t):
        p = stand(t, TIKO14, [(0.0, "determined"), (T_REL + 0.5, "smug"), (2.4, "grin")], x=TK14[0], y=WY, z=TK14[1], yaw=20,
                  spans=None)
        return [(TIKO, p)]

    def _hand0(self):
        if self._h0 is None:
            self._h0 = kit.hand_pos(TIKO, self.cast(T_REL - 0.01)[0][1], "l")
        return self._h0

    def balloon(self, t):
        x = TK14[0] + 2.9
        pr = present14(t, self._hand0())
        rest = np.array([x, WY + BR * 1.12, TK14[1] + 0.8])
        if pr is None:
            return rest, None
        bal_top = rest[1] + BR * 1.12
        if pr[1] - RIB < bal_top:                                  # ribbon still slack
            return rest, pr
        lift = smooth((pr[1] - RIB - bal_top) / 3.0)               # present pulls, balloon pulls back: they meet halfway
        c = rest + np.array([0, (HOVER - rest[1]) * lift + 0.18 * math.sin(t * 2.6), 0])
        pr = np.array([x + 0.2 * math.sin(t * 1.7), c[1] + BR * 1.12 + RIB, rest[2]])
        return c, pr

    def props(self, sc, t):
        out = self.info["tiko"][0]
        c, pr = self.balloon(t)
        P_balloon(sc, Mt(*c) @ Mz(6 * math.sin(t * 2.2)), "balloon", col=YELLOW, r=BR)
        P_string(sc, out["hand_l"], c - np.array([0, BR * 1.12 + 0.3, 0]), sag=0.4)
        if pr is None:
            P_present(sc, Mt(*(np.asarray(out["hand_l"]) + np.array([0, 0.5, 0]))) @ My(90), "present")
            top = np.asarray(out["hand_l"]) + np.array([0, 0.5, 0])
        else:
            P_present(sc, Mt(*pr) @ My(90 + 8 * math.sin(t * 1.3)), "present")
            top = pr
        P_string(sc, c + np.array([0, BR * 1.12, 0]), top - np.array([0, 0.36, 0]), col=(250, 214, 60), r=0.07)
        if t < 1.9:
            cake_at(sc, np.asarray(out["hand_r"]) + np.array([0.0, 0.2, 0.3]), t, yaw=20)
        else:
            cake_at(sc, mid(out["hand_r"], out["hand_l"]) + np.array([0, 0.15, 0.4]), t, yaw=20)

    def plan(self, t, parts):
        c, pr = self.balloon(t)
        ex = [c + np.array([BR, -BR, 0]), c + np.array([-BR, BR, 0])]
        if pr is not None and t > 1.6:
            ex.append(pr + np.array([0, 0.8, 0]))
        return fig_plan(parts, ["tiko"], yaw=20, az=8, elev=6, fill=0.64, tau=0.7, extra=np.vstack(ex), fov=40)


W14 = core.Walker([(10.0, 1.0), (27.0, 1.0)], t0=0.0, speed=4.6, y=WY)


def walk14(t):
    p = TA.walk_pose(W14, t, face="grin")
    p["ra"] = p["la"] = 52.0
    p["rbend"] = p["lbend"] = 64.0
    p["rsplay"] = p["lsplay"] = 14.0
    p["rh"] = p["lh"] = 0.0
    p["hy"] = key(t, [(0, 0), (1.6, 0), (2.0, -24), (2.8, -24), (3.2, 0)])     # proud glance back at the present
    return p


def trail14(t, out, p):
    """Balloon trailing behind-left on the wrist string, present floating above it."""
    hl = np.asarray(out["hand_l"])
    c = np.array([p["x"] - 3.0, HOVER + 0.25 * math.sin(t * 5.0), p["z"] + 2.0])
    return c, c + np.array([0.3 * math.sin(t * 1.9), BR * 1.12 + RIB, 0]), hl


class S14B(StreetShot):
    name, dur = "S14B", 3.3

    def cast(self, t):
        return [(TIKO, walk14(t))]

    def props(self, sc, t):
        out, p = self.info["tiko"]
        c, pr, hl = trail14(t, out, p)
        P_balloon(sc, Mt(*c) @ Mz(90 * t) , "balloon", col=YELLOW, r=BR)                       # rolls along behind him
        P_string(sc, hl, c - np.array([0, 0, -BR * 0.9]) - np.array([0, BR * 0.6, 0]), sag=0.3)
        P_present(sc, Mt(*pr) @ My(90 + 10 * math.sin(t * 1.5)), "present")
        P_string(sc, c + np.array([0, BR * 1.1, 0]), pr - np.array([0, 0.36, 0]), col=(250, 214, 60), r=0.07)
        cake_at(sc, mid(out["hand_r"], out["hand_l"]) + np.array([0.4, 0.15, 0]), t, yaw=90)

    def plan(self, t, parts):
        out_p = parts["tiko"][1]
        c = np.array([out_p["x"] - 3.0, HOVER, out_p["z"] + 2.0])
        ex = np.vstack([c + np.array([0, BR * 1.12 + RIB + 0.8, 0]), c - np.array([BR, BR, 0])])
        return fig_plan(parts, ["tiko"], yaw=90, az=-28, elev=6, fill=0.6, tau=0.35, extra=ex, fov=40)


# ================================================================ S15 the hedgehog: POP
HOG = (31.0, -0.6)
T_POP = 1.3


def bal15(t):
    x = HOG[0] - 3.9 + 3.0 * t
    y = WY + BR * 1.12 + 0.75 + 0.15 * math.sin(t * 6)
    return np.array([x, y, HOG[1] + 0.1])


class S15A(StreetShot):
    name, dur = "S15A", 2.1

    def props(self, sc, t):
        hog = Mt(HOG[0], WY, HOG[1]) @ My(-70)
        sq = 1.0 - 0.12 * math.exp(-8 * max(0.0, t - T_POP)) * (t >= T_POP)
        P_hedgehog(sc, hog @ Ms(1.0, sq, 1.0), "hog")
        if t < T_POP:
            c = bal15(t)
            P_balloon(sc, Mt(*c) @ Mz(-110 * t), "balloon", col=YELLOW, r=BR)
            P_string(sc, c, c + np.array([-7.0, 1.0, -1.0]), sag=0.4)
            P_string(sc, c + np.array([0, BR * 1.12, 0]), c + np.array([0.4, 9.0, 0]), col=(250, 214, 60), r=0.07)
        else:
            u = t - T_POP
            c = bal15(T_POP)
            rng = np.random.default_rng(13)
            for i in range(14):                                     # rubber scraps: in this world they fall UP
                d = rng.normal(size=3); d /= np.linalg.norm(d)
                pos = c + d * (5.0 * u) + np.array([0, rise(u, 6.0, 6.0), 0])
                sc.add("box", (0.5, 0.06, 0.4, 0.02), Mt(*pos) @ My(400 * u * (i % 3 + 1)) @ Mx(300 * u), YELLOW, 0.8, owner="scrap",
                       shadow=False)
            P_string(sc, c + np.array([0, BR * 1.12 + rise(u, 20, 20), 0]), c + np.array([0.4, 9.0 + rise(u, 20, 20), 0]),
                     col=(250, 214, 60), r=0.07)

    def plan(self, t, parts):
        return fixed((HOG[0] + 1.6, WY + 1.4, HOG[1] + 9.2), (HOG[0] - 0.6, WY + 2.0, HOG[1]), fov=46)

    def frame(self, t):
        img = super().frame(t)
        u = t - T_POP
        if 0 <= u < 0.12:
            img = np.clip(img.astype(np.float32) * (1 - 0.6 * (1 - u / 0.12)) + 255 * 0.6 * (1 - u / 0.12), 0, 255).astype(np.uint8)
        if u >= 0:
            a = clamp01(1 - (u - 0.45) / 0.3)
            s = int(210 * (0.7 + 0.3 * ease(clamp01(u / 0.12))))
            img = core.text_layer(img, [dict(text="POP!", x=core.W * 0.5, y=core.H * 0.3, size=s, stroke_w=14, font=core.FONT_CAPTION,
                                             fill=(255, 214, 40, 255), angle=-8, alpha=a)])
        return img


TK15 = (27.0, 1.0)


class S15B(StreetShot):
    name, dur = "S15B", 2.0

    def cast(self, t):
        p = stand(t, None, [(0.0, "shock")], x=TK15[0], y=WY, z=TK15[1], yaw=70,
                  extra=dict(ra=52, la=52, rbend=64, lbend=64, rsplay=14, lsplay=14, hpitch=-30 - 4 * t))
        return [(TIKO, p)]

    def pres(self, t):
        return np.array([HOG[0] - 0.2, WY + 9.0 + rise(t + 0.15, 16.0, 11.0), HOG[1]])

    def props(self, sc, t):
        out = self.info["tiko"][0]
        cake_at(sc, mid(out["hand_r"], out["hand_l"]) + np.array([0.3, 0.15, 0.2]), t, yaw=70)
        pr = self.pres(t)
        P_present(sc, Mt(*pr) @ My(90) @ Mz(20 * t), "present")
        P_string(sc, pr - np.array([0, 0.36, 0]), pr - np.array([0.3, RIB, 0]), col=(250, 214, 60), r=0.07)

    def plan(self, t, parts):
        pr = self.pres(min(t, 0.9))
        return fig_plan(parts, ["tiko"], yaw=70, az=30, elev=-12, fill=0.62, tau=0.5, extra=(pr + np.array([0, 1.0, 0]))[None], fov=44)


# ================================================================ S16 the dive: present caught, cake gone
T_LET, T_CATCH, T_LAND16 = 0.5, 1.1, 1.55
TK16 = (28.0, 1.0)


def dive_y(t):
    a, b = 0.62, T_LAND16
    if a <= t <= b:
        u = (t - a) / (b - a)
        return 3.2 * 4 * u * (1 - u)
    return 0.0


DIVE = G.Gesture([
    (0.0, 0.2, "smooth", dict(ra=52, la=52, rbend=64, lbend=64, rsplay=14, lsplay=14, hpitch=-28)),
    (0.3, 0.25, "smooth", dict(pelvis_y=-0.4, body_lean=G.FWD(8))),
    (T_LET, 0.14, "snap", dict(ra=165, rbend=10, rsplay=12, la=120, lbend=20, lsplay=40, pelvis_y=0.145, body_lean=G.FWD(-4), hpitch=-34)),
    (T_CATCH, 0.08, "snap", dict(rh=-20)),
    (T_LAND16 - 0.05, 0.16, "snap", dict(pelvis_y=-0.38, la=40, body_lean=G.FWD(5))),
    (T_LAND16 + 0.3, 0.4, "smooth", dict(pelvis_y=0.145, la=10, lbend=10, lsplay=22, body_lean=0, hpitch=-36)),
    (2.6, 0.6, "smooth", dict(hpitch=-40, hy=12)),
], t_end=6.0)


class S16A(StreetShot):
    name, dur = "S16A", 4.2

    def cast(self, t):
        p = stand(t, DIVE, [(0.0, "shock"), (T_LET, "determined"), (T_LAND16 + 0.2, "gasp"), (2.4, "sad")],
                  x=TK16[0], y=WY, z=TK16[1], yaw=80)
        p["y"] = p["y"] + dive_y(t)
        return [(TIKO, p)]

    def let_pos(self):
        if not hasattr(self, "_lp"):
            p = self.cast(T_LET - 0.01)[0][1]
            self._lp = mid(kit.hand_pos(TIKO, p, "r"), kit.hand_pos(TIKO, p, "l")) + np.array([0.3, 0.15, 0.2])
            pc = self.cast(T_CATCH)[0][1]
            self._cp = kit.hand_pos(TIKO, pc, "r")
        return self._lp

    def cake(self, t):
        lp = self.let_pos()
        u = max(0.0, t - T_LET)
        return lp + np.array([0.5 * u, 0.3 * u + rise(u, 1.6, 2.6), -0.4 * u])

    def pres(self, t, hand):
        self.let_pos()
        if t < T_CATCH:
            end = self._cp + np.array([0.6 * (T_CATCH - t), 4.0 * (T_CATCH - t), 0])
            return end + np.array([0.3, RIB, 0]), end
        h = np.asarray(hand)
        return h + np.array([0.3 * math.sin(t * 2), RIB, 0]), h

    def props(self, sc, t):
        out = self.info["tiko"][0]
        if t < T_LET:
            cake_at(sc, mid(out["hand_r"], out["hand_l"]) + np.array([0.3, 0.15, 0.2]), t, yaw=80)
        else:
            cake_at(sc, self.cake(t), t, yaw=80 + 25 * (t - T_LET))
        pr, end = self.pres(t, out["hand_r"])
        P_present(sc, Mt(*pr) @ My(90) @ Mz(6 * math.sin(t * 2)), "present")
        P_string(sc, pr - np.array([0, 0.36, 0]), end, col=(250, 214, 60), r=0.07)

    def plan(self, t, parts):
        ex = [self.pres(max(t, 0.9), parts["tiko"][0]["hand_c"][0])[0] + np.array([0, 0.8, 0])]
        if T_LET < t < 3.0:
            ex.append(self.cake(t) + np.array([0, 2.2, 0]))
        return fig_plan(parts, ["tiko"], yaw=80, az=-24, elev=2, fill=0.7, tau=0.6, extra=np.vstack(ex), fov=42)


class S16B(StreetShot):
    name, dur = "S16B", 3.4

    def cast(self, t):
        p = stand(t, None, [(0.0, "sad"), (1.7, "serious"), (2.6, "determined")], x=TK16[0], y=WY, z=TK16[1], yaw=80,
                  extra=dict(ra=165, rbend=10, rsplay=12, rh=-20, la=10, lsplay=22))
        p["hpitch"] = key(t, [(0, -34), (1.5, -36), (2.0, -22), (3.4, -20)])
        p["hy"] = key(t, [(0, 16), (1.5, 18), (2.0, -8), (3.4, -10)])
        return [(TIKO, p)]

    def props(self, sc, t):
        out = self.info["tiko"][0]
        h = np.asarray(out["hand_r"])
        pr = h + np.array([0.3 * math.sin((t + 4.2) * 2), RIB, 0])
        P_present(sc, Mt(*pr) @ My(90), "present")
        P_string(sc, pr - np.array([0, 0.36, 0]), h, col=(250, 214, 60), r=0.07)

    def plan(self, t, parts):
        return fig_plan(parts, ["tiko"], yaw=80, az=-18, elev=-10, fill=0.72, tau=0.6, close=True, dy=0.6)


# ================================================================ S17 Grandma's door: the present is a sky rod
GMA17, TK17 = (-2.2, -8.2), (2.3, -5.8)
GYAW, TYAW = 58.0, -122.0
T_TAKE, T_BURST = 0.8, 1.45


def rod_len(t):
    return lerp(1.2, 7.5, smooth((t - T_BURST - 0.35) / 0.8))


def gma17(t):
    p = simple(t, [(0.0, "smile"), (T_BURST, "gasp"), (2.6, "laugh"), (3.8, "smile")], x=GMA17[0], y=PATH_Y, z=GMA17[1], yaw=GYAW)
    p["ra"] = key(t, [(0.0, 10), (T_TAKE - 0.4, 120), (T_TAKE, 128), (T_BURST, 64), (4.8, 66)])
    p["rbend"] = key(t, [(0.0, 10), (T_TAKE, 20), (T_BURST, 40), (4.8, 40)])
    p["la"] = key(t, [(0.0, 10), (T_BURST - 0.2, 40), (T_BURST + 0.4, 18)])
    p["hpitch"] = key(t, [(0.0, -10), (T_BURST, -18), (T_BURST + 0.6, -30), (4.8, -26)])
    return p


TIKO17 = G.Gesture([
    (0.0, 0.2, "smooth", dict(ra=150, rbend=10, rsplay=12, hpitch=-10)),
    (T_TAKE + 0.1, 0.4, "smooth", dict(ra=20, rbend=20, rh=0)),
    (T_BURST + 0.3, 0.4, "smooth", dict(hpitch=-22)),
], t_end=6.0)


class S17(YardShot):
    name, dur = "S17", 4.8

    def cast(self, t):
        tp = stand(t, TIKO17, [(0.0, "smile"), (T_BURST + 0.2, "grin")], x=TK17[0], y=PATH_Y, z=TK17[1], yaw=TYAW)
        return [(GRANDMA, gma17(t)), (TIKO, tp)]

    def props(self, sc, t):
        go, to = self.info[GRANDMA.name][0], self.info["tiko"][0]
        if t < T_BURST:
            hand = to["hand_r"] if t < T_TAKE else go["hand_r"]
            k = smooth((t - T_TAKE) / (T_BURST - T_TAKE))
            pr = np.asarray(hand) + np.array([0.2 * math.sin(t * 2), lerp(RIB, 1.0, k), 0])
            P_present(sc, Mt(*pr) @ My(GYAW + 90 * k), "present")
            P_string(sc, pr - np.array([0, 0.36, 0]), hand, col=(250, 214, 60), r=0.07)
        else:
            P_skyrod(sc, Mt(*go["hand_r"]) @ My(GYAW) @ Mx(8) @ Mt(0, -0.7, 0), "rod", length=rod_len(t))
            u = t - T_BURST
            rng = np.random.default_rng(21)
            c0 = np.asarray(go["hand_r"]) + np.array([0, 1.0, 0])
            for i in range(16):                                     # the wrapping paper falls up
                d = rng.normal(size=3); d[1] = abs(d[1]); d /= np.linalg.norm(d)
                pos = c0 + d * 3.5 * u + np.array([0, rise(u, 5.0, 6.0), 0])
                col = (46, 120, 214) if i % 4 else (250, 214, 60)
                sc.add("box", (0.7, 0.05, 0.6, 0.02), Mt(*pos) @ My(300 * u * (1 + i % 3)) @ Mx(250 * u), col, 0.6, owner="paper",
                       shadow=False)

    def plan(self, t, parts):
        top = np.asarray(parts[GRANDMA.name][0]["hand_c"][0]) + np.array([0, 9.0, 0])
        return fig_plan(parts, [GRANDMA.name, "tiko"], yaw=0, az=10, elev=8, fill=0.62, tau=0.8, extra=top[None], fov=40)


# ================================================================ S18 she fishes her cloud
HEART = np.array([34.0, 74.0, 96.0])
CAKE_SKY = np.array([4.0, 36.0, 46.0])
GMA18 = (-1.5, 2.0)
G18YAW = math.degrees(math.atan2(HEART[0] - GMA18[0], HEART[2] - GMA18[1]))
TK18 = (2.6, 0.6)
T_CAST = 1.3


def rod_tilt18(t):
    return key(t, [(0.0, 12), (0.8, -28), (T_CAST, -30), (T_CAST + 0.25, 38), (4.5, 30)])


def gma18(t, yaw=G18YAW):
    p = simple(t, [(0.0, "determined"), (T_CAST + 0.5, "smile")], x=GMA18[0], y=PATH_Y, z=GMA18[1], yaw=yaw)
    p["ra"] = key(t, [(0.0, 70), (0.8, 140), (T_CAST, 146), (T_CAST + 0.25, 96), (4.5, 92)])
    p["rbend"] = 30.0
    p["la"] = 40.0
    p["lbend"] = 50.0
    p["hpitch"] = -34.0
    return p


def hook18(t, tip):
    u = smooth((t - T_CAST) / 1.6)
    return lerp(np.asarray(tip), HEART + np.array([4.0, -3.0, 6.0]), u) + np.array([0, 8.0 * math.sin(math.pi * u), 0])


class SkyYard(YardShot):
    set_name = "yard_sky"

    def build_set(self, sc):
        SE.yard(sc)
        P_heart_cloud(sc, Mt(*HEART) @ My(-20) @ Ms(2.2))
        for i, (x, y, z) in enumerate(((40, 70, -120), (-90, 60, -80), (10, 95, -160))):
            P_cloud(sc, Mt(x, y, z), s=1.8, seed=i + 3)


class S18A(SkyYard):
    name, dur = "S18A", 4.5

    def cast(self, t):
        tk = simple(t, [(0.0, "serious"), (2.2, "confused")], x=TK18[0], y=PATH_Y, z=TK18[1], yaw=G18YAW + 25)
        tk["hpitch"] = key(t, [(0, -20), (1.8, -26), (2.6, -34)])
        tk["hy"] = key(t, [(0, -14), (2.2, -14), (2.8, 12)])
        return [(GRANDMA, gma18(t)), (TIKO, tk)]

    def props(self, sc, t):
        go = self.info[GRANDMA.name][0]
        tip = P_skyrod(sc, Mt(*go["hand_r"]) @ My(G18YAW) @ Mx(rod_tilt18(t)) @ Mt(0, -0.7, 0), "rod", length=7.5)
        if t >= T_CAST:
            P_string(sc, tip, hook18(t, tip), col=(240, 240, 240), r=0.05, n=8, sag=1.5 * (1 - smooth((t - T_CAST) / 1.6)))
        cake_at(sc, CAKE_SKY + np.array([0.4 * t, 0.9 * t, 0]), t, yaw=30 * t, s=1.6)

    def plan(self, t, parts):
        u = smooth(t / self.dur)
        return fixed((lerp(-7.5, -7.0, u), PATH_Y + 7.5, lerp(-4.0, -3.4, u)), (15.0, lerp(25.5, 28.5, u), 35.0), fov=64)


T_HAT = 2.4


class S18B(SkyYard):
    name, dur = "S18B", 3.0

    def cast(self, t):
        p = gma18(4.5 + t)
        p["la"] = 60 + 22 * math.sin(t * 9)                         # reeling
        p["lbend"] = 60 + 18 * math.cos(t * 9)
        p["ra"] = 100.0
        return [(GRANDMA, p)]

    def props(self, sc, t):
        go = self.info[GRANDMA.name][0]
        tip = P_skyrod(sc, Mt(*go["hand_r"]) @ My(G18YAW) @ Mx(24) @ Mt(0, -0.7, 0), "rod", length=7.5)
        u = smooth(t / T_HAT) ** 0.8
        far = HEART + np.array([4.0, -3.0, 6.0])
        hat = lerp(far, np.asarray(tip) + np.array([0, 2.6, 0]), u)
        P_string(sc, tip, hat, col=(240, 240, 240), r=0.05, n=2)
        P_hat(sc, Mt(*(hat + np.array([0, 0.3, 0]))) @ My(40 * t) @ Mz(12 * math.sin(t * 3)) @ Ms(1.4), "hat")

    def plan(self, t, parts):
        go = parts[GRANDMA.name][1]
        u = smooth(t / self.dur)
        g = np.array([go["x"], PATH_Y, go["z"]])
        return fixed(tuple(g + np.array([-13.0, 9.0, 0.0])), tuple(g + np.array([lerp(4.0, 1.5, u), lerp(22.0, 14.0, u), lerp(12.0, 5.0, u)])),
                     fov=56)


class S18C(SkyYard):
    name, dur = "S18C", 2.8

    def cast(self, t):
        g = simple(t, [(0.0, "smile"), (1.2, "laugh")], x=GMA18[0], y=PATH_Y, z=GMA18[1], yaw=30)
        g["ra"] = 70.0; g["rbend"] = 30.0
        g["la"] = 54.0; g["lbend"] = 60.0
        g["hpitch"] = -16.0
        g["hold_l"] = hold_world(lambda sc, M, owner: P_hat(sc, M @ Ms(0.9), owner), 30, offset=(0, 0.2, 0.8))
        tk = simple(t, [(0.0, "shock"), (1.6, "gasp")], x=TK18[0], y=PATH_Y, z=TK18[1] + 1.6, yaw=-40)
        tk["hpitch"] = -30.0
        tk["hy"] = -8.0
        return [(GRANDMA, g), (TIKO, tk)]

    def items(self, t, tip):
        k = 1.0 - smooth(t / 1.1)
        off = np.array([0, 22.0 * k, 0])
        sw = 0.25 * math.sin(t * 2.4)
        return [(np.asarray(tip) + np.array([sw, 1.8, 0]) + off, "mug"), (np.asarray(tip) + np.array([-0.9 - sw, 3.6, 0.3]) + off, "card"),
                (np.asarray(tip) + np.array([0.8 + sw, 5.4, -0.2]) + off * 1.1, "jbox")]

    def props(self, sc, t):
        go = self.info[GRANDMA.name][0]
        tip = P_skyrod(sc, Mt(*go["hand_r"]) @ My(30) @ Mx(10) @ Mt(0, -0.7, 0), "rod", length=7.5)
        prev = tip
        for pos, kind in self.items(t, tip):
            P_string(sc, prev, pos - np.array([0, 0.6, 0]), col=(240, 240, 240), r=0.04, n=1)
            M = Mt(*pos) @ My(30 + 20 * math.sin(t * 1.5))
            if kind == "mug":
                P_mug(sc, M @ Mt(0, -0.6, 0) @ Ms(1.2), "mug")
            elif kind == "card":
                P_card(sc, M @ Mx(-10) @ Ms(1.3), "card")
            else:
                P_jbox(sc, M @ Mt(0, -0.6, 0) @ Ms(1.2), "jbox", lid=35)
                P_necklace(sc, M @ Mt(0, -1.5, 0.75) @ Ms(1.0), "necklace", r=0.9)
            prev = pos

    def plan(self, t, parts):
        tip = np.asarray(parts[GRANDMA.name][0]["hand_c"][0]) + np.array([0, 8.6, 0])
        ex = np.vstack([tip + np.array([0, 6.6, 0]), tip + np.array([1.5, 2.0, 0]), tip + np.array([-1.5, 3.0, 0])])
        return fig_plan(parts, [GRANDMA.name, "tiko"], yaw=0, az=12, elev=6, fill=0.72, tau=0.8, extra=ex, fov=40)


# ================================================================ S19 dinner: she wears all of it. No cake.
GX = SE.CHAIR_GMA[0] + 0.82
TK19 = (4.7, 3.3)


class S19(KitchenShot):
    name, dur = "S19", 3.8

    def cast(self, t):
        g = simple(t, [(0.0, "laugh"), (1.6, "smile")], x=GX, y=SE.SIT_BASE_Y, z=0.0, yaw=-90, sit=True)
        g["ra"] = key(t, [(0.0, 54), (1.0, 62), (2.0, 56)])
        g["rbend"] = 70.0
        g["la"] = 74.0; g["lsplay"] = 46.0; g["lbend"] = 40.0                # arm round Tiko
        g["hy"] = 14.0
        g["hroll"] = 6.0
        g["hold_r"] = hold_world(lambda sc, M, owner: P_mug(sc, M @ Ms(1.0), owner), -90, offset=(0.0, 0.1, 0.0))
        tk = stand(t, None, [(0.0, "smile"), (1.4, "grin")], x=TK19[0], z=TK19[1], yaw=-120,
                   extra=dict(body_roll=-6, hroll=-10, hy=12, ra=10, la=24, lsplay=40))
        return [(GRANDMA, g), (TIKO, tk)]

    def props(self, sc, t):
        out = self.info[GRANDMA.name][0]
        Hm, Tm = np.asarray(out["Hm"]), np.asarray(out["Tm"])
        P_hat(sc, Hm @ Mt(0, 1.55, 0) @ Ms(0.92), "hat")
        P_necklace(sc, Tm @ Mt(0, 2.15, 1.02) @ Ms(1.0), "necklace", r=1.0)
        plate = Mt(0.9, SE.TABLE["top"], 1.2)                              # the empty cake plate
        sc.add("cyl", (1.9, 1.7, 0.16, 24), plate @ Mt(0, 0.08, 0), (248, 248, 246), 0.85, owner="plate")
        rng = np.random.default_rng(2)
        for i in range(7):
            sc.add("sph", (), plate @ Mt(rng.uniform(-1.0, 1.0), 0.2, rng.uniform(-1.0, 1.0)) @ Ms(0.12), (120, 70, 46), 0.4, owner="plate")
        P_umbrella(sc, Mt(-8.0, SE.SIT_BASE_Y + 3.6, -1.2) @ Mz(-6), col=(250, 200, 40), r=4.6, handle=14.8 - SE.SIT_BASE_Y - 3.6)

    def plan(self, t, parts):
        u = smooth(t / self.dur)
        return fixed((lerp(-6.8, -6.0, u), 9.2, lerp(3.8, 3.3, u)), (5.4, 7.4, 1.4), fov=46)


# ================================================================ S20 high above: a pilot gets the cake
def highsky(sc):
    rng = np.random.default_rng(8)
    for i in range(46):
        x, z = rng.uniform(-170, 170), rng.uniform(-200, 10)
        P_cloud(sc, Mt(x, rng.uniform(-6, 2), z), s=rng.uniform(2.0, 3.4), seed=i + 10, col=(252, 252, 255))
    for i in range(6):
        P_cloud(sc, Mt(rng.uniform(-120, 120), rng.uniform(40, 70), rng.uniform(-220, -120)), s=2.4, seed=i + 70, col=(250, 250, 255))


PLANE_Y, PLANE_Z = 30.0, 0.0
T_GRAB, T_BLOW = 2.5, 3.7


def plane_x(t):
    return -24.0 + 6.4 * t


def plane_bob(t):
    return 0.35 * math.sin(t * 1.3)


def pilot_pose(t):
    """V2: the pilot sits IN the front cockpit (torso + head above the rim), grabs the floating cake with both hands,
    blows the candles out and celebrates."""
    x = plane_x(t)
    p = simple(t, [(0.0, "smile"), (T_GRAB - 0.7, "shock"), (T_GRAB + 0.15, "grin"), (T_BLOW - 0.2, "gasp"), (T_BLOW + 0.45, "laugh"),
                   (5.6, "grin")], x=x, y=PLANE_Y + plane_bob(t), z=PLANE_Z, yaw=90, sit=True)
    hold = [(0.0, 0), (1.4, 0), (T_GRAB - 0.3, 1), (7.6, 1)]
    k = key(t, hold)
    cheer = smooth((t - (T_BLOW + 0.6)) / 0.4) * (0.5 + 0.5 * math.sin((t - T_BLOW) * 9.0))
    p["ra"] = 26 + 34 * k + 8 * cheer
    p["la"] = 22 + 38 * k + 8 * cheer
    p["rsplay"] = 14 + 10 * k
    p["lsplay"] = 14 + 10 * k
    p["rbend"] = 30 + 40 * k
    p["lbend"] = 30 + 40 * k
    p["hy"] = key(t, [(0.0, -10), (1.2, 10), (1.8, 36), (T_GRAB - 0.2, 20), (T_GRAB + 0.4, 0), (7.6, 0)])
    p["hpitch"] = key(t, [(0.0, 0), (T_GRAB, 6), (T_BLOW - 0.3, 16), (T_BLOW + 0.5, -6), (7.6, -4)])
    p["hroll"] = 6 * cheer
    p["still"] = True
    return p


class S20(DShot):
    name, dur = "S20", 7.6
    set_name = "highsky"
    light = kit.L_HIGH
    sky = kit.SKY_HIGH
    shadow_center = (0, 20, 0)

    def build_set(self, sc):
        highsky(sc)

    def cast(self, t):
        return [(kit.PILOT, pilot_pose(t))]

    def hold_pt(self, out):
        return (np.asarray(out["hand_r"]) + np.asarray(out["hand_l"])) / 2 + np.array([0.9, -0.9, -0.3])

    def grab_pos(self):
        if not hasattr(self, "_gp"):
            import r3d2, mfig
            sc = r3d2.Scene()
            out = mfig.build(sc, kit.PILOT, dict(pilot_pose(T_GRAB), hold_r=None, hold_l=None))
            self._gp = self.hold_pt(out)
        return self._gp

    def props(self, sc, t):
        x = plane_x(t)
        M = Mt(x, PLANE_Y + plane_bob(t), PLANE_Z) @ My(90)
        kit.P_airplane(sc, M, prop=260 * t, t=t)
        out = self.info["pilot"][0]
        kit.P_aviator(sc, out["Hm"], out["Tm"], t)
        flame = 1.0 - smooth((t - T_BLOW) / 0.25)
        if t < T_GRAB:                                                        # the cake floats up beside the cockpit
            c = self.grab_pos() + np.array([0.6 * (t - T_GRAB), 1.6 * (t - T_GRAB), 0.0])
        else:
            c = self.hold_pt(out)
        cake_at(sc, c, t, yaw=0, flame=flame, s=0.8)
        if t > T_BLOW:                                                       # smoke curls from the candles, blown backwards
            u = t - T_BLOW
            for i in range(4):
                for k in range(3):
                    v = u - k * 0.25
                    if v <= 0:
                        continue
                    a = math.radians(45 + i * 90)
                    pos = c + np.array([0.8 * math.cos(a) - 2.6 * v, 2.6 + 1.0 * v, 0.8 * math.sin(a)])
                    sc.add("sph", (), Mt(*pos) @ Ms(0.12 + 0.18 * v), (230, 230, 236), 0.2, owner="smoke", mat=MAT_MATTE, shadow=False)
        rng = np.random.default_rng(4)                                       # wind streaks
        for i in range(12):
            sx = (rng.uniform(-30, 30) - 40 * t) % 60 - 30 + x
            sc.add("cyl", (0.03, 0.03, 3.0, 4), Mt(sx, PLANE_Y + rng.uniform(-6, 10), rng.uniform(-8, 8)) @ Mz(90), (255, 255, 255), 0.5,
                   owner="wind", shadow=False, mat=MAT_GLASS)

    def plan(self, t, parts):
        x = plane_x(t)
        u = smooth((t - 1.0) / 2.0)
        pos = (x + lerp(22.0, 15.5, u), PLANE_Y + lerp(9.0, 10.0, u), PLANE_Z + lerp(30.0, 19.0, u))
        tgt = (x + lerp(-1.0, 2.6, u), PLANE_Y + lerp(3.0, 5.4, u), PLANE_Z)
        return fixed(pos, tgt, fov=lerp(50, 46, u))

    def frame(self, t):
        img = super().frame(t)
        return img                     # V3: no end title (user request)


SHOTS = [S13(), S14A(), S14B(), S15A(), S15B(), S16A(), S16B(), S17(), S18A(), S18B(), S18C(), S19(), S20()]
