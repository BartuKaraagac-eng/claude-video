"""EP007 act B: the vault under town hall - screens and tanks, the baker's file, the prophecy stone, the mayor's offer
(+ two memory inserts from Part 1 / Part 2), the decision and the tanks bursting. Lengths from t7 (the voice leads)."""
import math

import numpy as np

import w7
import t7
import vfx
import core
import sysui
import ep5u as E
import t10 as T10
from w7 import TIKO, MAYOR, stand, lerp, ss, _cam, act, spring, gaze, VIOLET, VIOLET_L, CYAN_L

L, D = t7.L, t7.dur
VB = w7.VZ_BACK
TK = (0.0, VB + 12.5)                       # Tiko in front of the old console (x, z), facing the stone
MY = (-10.0, -24.0)                         # where the mayor stops during the offer


def yaw_to(a, b):
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))


YAW_T2M = yaw_to(TK, MY)                    # Tiko facing the mayor
YAW_M2T = yaw_to(MY, TK)


def stair_y(z):
    """Floor height on the stairs (14 steps from y 30 at z 22 down to the floor)."""
    k = math.floor((22.0 - z) / 2.2)
    if k < 0:
        return w7.VH
    if k >= 14:
        return 0.0
    return w7.VH - (k + 1) * (w7.VH / 14)


class Vlt(w7.Vault):
    def tiko_lv(self, img, info, cam, size=56, lvl=65, style="blue"):
        return E.lv(img, info, cam, "tiko", lvl, style, size=size, lift=1.8)


# ------------------------------------------------------------------ the room
class V01(Vlt):
    """'Down there, screens tracked everyone in town, beside huge glowing tanks.' Crane down the stairwell behind Tiko,
    the room opens up: the wall of screens, cables, six glass tanks of violet energy."""
    name, dur = "V01", D("V01")
    _w = None

    def walker(self):
        if V01._w is None:
            V01._w = core.Walker([(-25.0, -2.0), (-14.0, -9.0), (-6.0, -14.0)], t0=0.0, speed=6.5, y=0.0)
        return V01._w

    def cast(self, t):
        p = w7.TA.walk_pose(self.walker(), t, face="gasp")
        p["hpitch"] = p.get("hpitch", 0.0) - 8.0
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t) ** 0.8
        return _cam([lerp(-15.0, -11.0, k), lerp(26.0, 14.0, k), lerp(16.0, 6.0, k)], [-2.0, lerp(10.0, 7.0, k), -40.0],
                    lerp(58, 62, k), 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.screens(img, cam, t)
        img = w7.tank_labels(img, cam)
        return self.tiko_lv(img, info, cam, size=50)


class V02(Vlt):
    """'One file showed a baker, thirty down to zero. Then his photo turned into a shadow.' One screen pops up as a file:
    the baker's photo, Lv.30 -> 0; the photo dissolves into a shadow, SENT TO: SHADOWLAND stamps on."""
    name, dur = "V02", D("V02")
    T_ZERO = L("V02", "V08", "zero", -0.1)
    T_SH = L("V02", "V09", "photo", 0.0)
    T_STAMP = L("V02", "V09", "shadow", 0.1)

    def cast(self, t):
        return []

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-4.0, -2.0, k), 20.0, VB + lerp(26.0, 22.0, k)], [lerp(-6.0, -4.0, k), 20.5, VB], 50, 0.002)

    def overlays(self, img, t, info):
        img = self.screens(img, info["cam"], t)
        img = E.grade(img, 0.55, (14, 6, 10))
        u = ss(0.5, self.T_ZERO, t)
        lvl = int(round(30 * (1 - u)))
        lines = [("BAKER", "dim"), (f"Lv.30  ->  {lvl}", "accent"), ("STATUS:", "dim"),
                 ("SENT TO SHADOWLAND" if t >= self.T_STAMP else "ACTIVE" if lvl > 0 else "DRAINED", "violet" if t >= self.T_STAMP else "")]
        img = w7.file_window(img, (540, 600), 940, (t - 0.05) / 0.3, w7.portrait("chef", "neutral" if lvl > 0 else "scared"), lines,
                             title="FILE  #0412", shadow=ss(self.T_SH, self.T_STAMP + 0.2, t), t=t)
        if t >= self.T_STAMP:
            k = ss(self.T_STAMP, self.T_STAMP + 0.12, t)
            img = w7.big_text(img, "SHADOWLAND", 1080, int(lerp(190, 120, k)), min(1.0, k * 1.5))
        return img


class V03(Vlt):
    """'So the shadows I'd met weren't monsters.' Close on Tiko, the screens' cold light on his face, the tanks glowing
    behind him; a beat of realisation."""
    name, dur = "V03", D("V03")
    P = (-2.0, -20.0)

    def extra_points(self, t):
        fl = 0.85 + 0.15 * math.sin(t * 13)
        return [((self.P[0], 11.0, self.P[1] - 6.0), CYAN_L, 5.0 * fl, 14.0)]

    def cast(self, t):
        p = stand(t, act([(0.0, 0.3, dict(la=10, lbend=30)), (0.5, 0.4, dict(hpitch=-4, ra=20, rbend=60, la=24, lbend=70))], 4.0, 31),
                  [(0.0, "shock"), (0.9, "sad")], x=self.P[0], z=self.P[1], yaw=180)
        p["look"] = gaze([(0.0, 0.0, 0.2), (0.8, -0.3, 0.0), (1.4, 0.0, -0.2)], t)
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([self.P[0] + lerp(1.4, 0.8, k), 9.8, self.P[1] - lerp(11.0, 9.8, k)], [self.P[0], 9.8, self.P[1]], 40, 0.003)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.tint(img, 0.12, (255, 200, 120))
        return self.tiko_lv(img, info, cam, size=74)


class V04(Vlt):
    """'They were people from my town nobody even remembered.' Slow pan along the screen wall: entry after entry flips
    to SHADOWLAND; Tiko stands small in front of it."""
    name, dur = "V04", D("V04")

    def cast(self, t):
        p = stand(t, act([(0.0, 0.4, dict(hpitch=-10, la=12, lbend=30, ra=12, rbend=30))], 4.0, 33), [(0.0, "sad")], x=-4.0, z=VB + 16.0,
                  yaw=180)
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-16.0, 10.0, k), 12.0, VB + 40.0], [lerp(-14.0, 8.0, k), 16.0, VB], 50, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.screens(img, cam, t, red_frac=lerp(0.34, 0.95, ss(0.2, self.dur - 0.3, t)))
        img = w7.tank_labels(img, cam)
        return self.tiko_lv(img, info, cam, size=44)


# ------------------------------------------------------------------ the prophecy
class P01(Vlt):
    """'An old stone showed shadows bowing to a tiny level one.' Push in past Tiko to the carved stone in the old niche:
    a tiny figure with a '1', a crown of shadow over it, rows of shadows bowing on both sides."""
    name, dur = "P01", D("P01")

    def extra_points(self, t):
        return [((0.0, 10.0, VB + 12.0), (0.9, 0.6, 1.0), 1.2, 20.0)]

    def cast(self, t):
        p = stand(t, act([(0.0, 0.4, dict(hpitch=10, la=10, lbend=30))], 4.0, 41), [(0.0, "confused")], x=TK[0] + 5.0, z=TK[1] + 1.0, yaw=190)
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t) ** 0.9
        return _cam([lerp(-3.0, -1.0, k), lerp(13.0, 10.5, k), VB + lerp(30.0, 18.0, k)], [0.0, lerp(10.0, 10.6, k), VB + 1.0], lerp(44, 40, k),
                    0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = w7.draw_tablet(img, cam, t, relief=1.0, sig_k=0.25, glow=0.35 * ss(0.4, 1.4, t))
        return img


class P02(Vlt):
    """'That was me until last month.' Close on Tiko: his badge flickers back to the old blue '1' of Part 1 for a moment,
    then 65 again; a small dry look."""
    name, dur = "P02", D("P02")

    def cast(self, t):
        p = stand(t, act([(0.0, 0.3, dict(hpitch=4)), (0.7, 0.3, dict(hpitch=-2, hroll=4))], 4.0, 43), [(0.0, "serious"), (0.7, "smug")],
                  x=TK[0] + 1.5, z=TK[1] + 1.0, yaw=200)
        p["look"] = gaze([(0.0, 0.0, 0.5), (0.7, 0.6, 0.0)], t)
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([TK[0] + 1.0, 9.8, TK[1] - lerp(8.6, 7.8, k)], [TK[0] + 1.5, 9.9, TK[1] + 1.0], 38, 0.003)

    def overlays(self, img, t, info):
        cam = info["cam"]
        one = 0.15 < t < self.dur - 0.45
        g = abs(t - 0.15) < 0.06 or abs(t - (self.dur - 0.45)) < 0.06
        img = vfx.chroma_glitch(img, 0.5 if g else 0.0, t, seed=9)
        return self.tiko_lv(img, info, cam, size=104, lvl=1 if one else 65, style="blue")


class P03(Vlt):
    """'Under it: "The weakest will rule the forgotten."' Insert on the stone's inscription; the letters light up line by
    line as the words are spoken."""
    name, dur = "P03", D("P03")
    T1, T2, T3 = L("P03", "V14", "weakest", -0.25), L("P03", "V14", "rule", -0.2), L("P03", "V14", "forgotten", -0.2)

    def cast(self, t):
        return []

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([0.0, 4.8, VB + lerp(21.0, 19.0, k)], [0.0, 4.3, VB + 1.0], 40, 0.002)

    def overlays(self, img, t, info):
        tk = ss(self.T1, self.T1 + 0.5, t) + ss(self.T2, self.T2 + 0.4, t) + ss(self.T3, self.T3 + 0.6, t)
        return w7.draw_tablet(img, info["cam"], t, relief=1.0, sig_k=0.2, text_k=tk, glow=0.2)


P4_TIKO = (-7.0, VB + 6.0)                  # P04: Tiko left of the stone


class P04(Vlt):
    """'My quests had the same symbol, so they were never the mayor's.' Tiko holds his violet quest window up beside the
    stone: the symbol on the window and the symbol on the stone flare up together."""
    name, dur = "P04", D("P04")
    T_FLARE = L("P04", "V15", "same", -0.1)

    def extra_points(self, t):
        return [((0.0, 15.0, VB + 3.0), VIOLET_L, 8.0 * ss(self.T_FLARE, self.T_FLARE + 0.3, t), 16.0)]

    def cast(self, t):
        up = ss(0.1, 0.5, t)
        # V2 (bw-qc MUSS: Tiko was cut at the left edge, face hidden, hand over the inscription): he stands left of the
        # stone, 3/4 to the lens, his window held up beside the stone's symbol - the two symbols side by side.
        p = stand(t, act([(0.0, 0.3, dict(hpitch=8))], 4.0, 45), [(0.0, "serious"), (self.T_FLARE + 0.3, "shock"), (2.0, "determined")],
                  x=P4_TIKO[0], z=P4_TIKO[1], yaw=35)
        p.update(ra=lerp(10, 150, up), rbend=lerp(30, 30, up), rsplay=lerp(0, 16, up), hy=8 * up)
        p["look"] = gaze([(0.0, 0.3, 0.4), (self.T_FLARE, 0.6, 0.2)], t)
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(2.6, 1.6, k), 13.0, VB + lerp(39.0, 36.5, k)], [-2.5, 9.5, VB + 4.0], 48, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        f = ss(self.T_FLARE, self.T_FLARE + 0.3, t)
        img = w7.draw_tablet(img, cam, t, relief=1.0, sig_k=0.25 + 0.75 * f, glow=0.3)
        img = w7.quest(img, "FINAL QUEST", [("DISCOVER THE TRUTH", ""), (" ", ""), (" ", "")], (t - 0.1) / 0.3, centre=(330, 560),
                       width=540, size=40)
        if t > 0.4:                                       # the symbol sits in the window's empty lines, never on the text
            img = w7.sigil(img, (330, 645), 70, 0.4 + 0.6 * f)
        return self.tiko_lv(img, info, cam, size=50)


# ------------------------------------------------------------------ the offer
def mayor_on_stairs():
    z = 3.3
    return (-25.0, stair_y(z), z)


class O01(Vlt):
    """'He was on the stairs right behind me.' Reverse angle over Tiko's shoulder: the mayor stands on the stairs, a
    silhouette against the light from the hatch; Tiko whips around."""
    name, dur = "O01", D("O01")
    film = dict(focus="mayor")                  # over-the-shoulder: the mayor on the stairs is the subject, Tiko's head soft

    def extra_points(self, t):
        return [((-25.0, 28.0, 14.0), (1.0, 0.75, 0.55), 10.0, 30.0)]

    def cast(self, t):
        turn = spring([(0.0, 0.0), (0.2, 1.0)], t, f=2.4, zeta=0.75)
        y0 = 200.0
        yaw = y0 + (yaw_to(TK, (-25.0, 3.3)) + 360 - y0) * turn
        p = stand(t, act([(0.0, 0.3, dict(la=10, lbend=30)), (0.25, 0.3, dict(la=40, lbend=80, ra=30, rbend=60))], 4.0, 51),
                  [(0.0, "serious"), (0.25, "shock")], x=TK[0] + 1.5, z=TK[1] + 1.0, yaw=yaw)
        mx, my, mz = mayor_on_stairs()
        m = stand(t, act([(0.0, 0.3, dict(la=20, lbend=80, ra=20, rbend=80))], 4.0, 52, persona="adult"), [(0.0, "smug")],
                  x=mx, z=mz, y=my, yaw=150)
        return [(TIKO, p), (MAYOR, m)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        mx, my, mz = mayor_on_stairs()
        return _cam([lerp(8.9, 8.6, k), 9.2, lerp(-39.5, -39.0, k)], [mx + 0.5, my + 5.0, mz], lerp(40.0, 37.0, k), 0.004)   # over his shoulder

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "mayor", 80, "gold", size=56, lift=2.0)
        return img


class O02(Vlt):
    """'He said it was a fairy tale, until the day I leveled up.' The mayor walks off the last step toward Tiko, flicks
    a dismissive hand at the stone, then points straight at Tiko's badge."""
    name, dur = "O02", D("O02")
    T_FLICK = 0.5
    T_POINT = L("O02", "V17", "until", -0.1)
    _w = None

    def walker(self):
        if O02._w is None:
            O02._w = core.Walker([(-22.0, -4.0), (-12.0, -10.0), MY], t0=0.0, speed=5.0, y=0.0)
        return O02._w

    def cast(self, t):
        m = w7.TA.walk_pose(self.walker(), t, face="smug")
        fl = math.sin(ss(self.T_FLICK, self.T_FLICK + 0.85, t) * math.pi)
        pt = ss(self.T_POINT, self.T_POINT + 0.3, t)
        m["ra"] = m.get("ra", 0.0) * (1 - max(fl, pt)) + 70 * fl * (1 - pt) + 92 * pt
        m["rbend"] = m.get("rbend", 0.0) * (1 - max(fl, pt)) + 70 * fl * (1 - pt) + 6 * pt
        m["rsplay"] = 30 * fl * (1 - pt) - 6 * pt
        m["face"] = "smug" if t < self.T_POINT else "villain"
        p = stand(t, act([(0.0, 0.3, dict(la=30, lbend=70))], 4.0, 53), [(0.0, "shock"), (1.0, "serious")], x=TK[0] + 1.5, z=TK[1] + 1.0,
                  yaw=YAW_T2M)
        return [(MAYOR, m), (TIKO, p)]

    def camera(self, t):
        x, z, _ = self.walker().at(self.walker().dist(t))
        return _cam([6.0, 10.5, TK[1] + 4.0], [x + 1.0, 8.4, z], 44, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        return E.lv(img, info, cam, "mayor", 80, "gold", size=56, lift=2.0)


class O03(Vlt):
    """'He nodded at the stolen levels.' Wide from behind the tanks: the mayor nods toward them, the tank plates
    (Lv.30, Lv.41 ...) in the foreground."""
    name, dur = "O03", D("O03")

    def cast(self, t):
        nod = math.sin(ss(0.3, 0.9, t) * math.pi)
        m = stand(t, act([(0.0, 0.3, dict(la=20, lbend=80, ra=30, rbend=70))], 4.0, 55, persona="adult"), [(0.0, "smug")], x=MY[0], z=MY[1],
                  yaw=YAW_M2T - 60 * ss(0.2, 0.5, t))
        m["hpitch"] = m.get("hpitch", 0.0) + 16 * nod
        p = stand(t, act([(0.0, 0.3, dict(la=24, lbend=70))], 4.0, 56), [(0.0, "serious")], x=TK[0] + 1.5, z=TK[1] + 1.0, yaw=YAW_T2M)
        return [(MAYOR, m), (TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(3.0, 2.0, k), 10.0, lerp(-13.0, -14.0, k)], [-15.0, 7.5, -27.0], 50, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = w7.tank_labels(img, cam)
        img = E.lv(img, info, cam, "mayor", 80, "gold", size=46, lift=2.0)
        return E.lv(img, info, cam, "tiko", 65, "blue", size=40, lift=1.8)


class O04(Vlt):
    """'"Take them. You'd never be the weakest again."' Close on the mayor, leaning in, an open hand toward the tanks;
    the tank's violet light on his face."""
    name, dur = "O04", D("O04")

    def extra_points(self, t):
        return [((MY[0] - 5.0, 9.0, MY[1] - 4.0), VIOLET_L, 6.0, 14.0)]

    def cast(self, t):
        lean = ss(0.1, 0.6, t)
        m = stand(t, act([(0.0, 0.3, dict(la=20, lbend=80)), (0.2, 0.45, dict(ra=70, rbend=20, rsplay=40, body_lean=5))], 4.0, 57,
                         persona="adult"), [(0.0, "smug"), (0.6, "villain"), (1.6, "smile")], x=MY[0], z=MY[1], yaw=YAW_M2T)
        m["body_lean"] = m.get("body_lean", 0.0) + 6 * lean
        m["hpitch"] = m.get("hpitch", 0.0) + 6 * lean
        return [(MAYOR, m)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        d = np.array([math.sin(math.radians(YAW_M2T)), math.cos(math.radians(YAW_M2T))])
        p = np.array(MY) + d * lerp(9.0, 7.6, k) + np.array([d[1], -d[0]]) * 2.0
        return _cam([p[0], 9.6, p[1]], [MY[0], 9.4, MY[1]], 38, 0.003)

    def overlays(self, img, t, info):
        img = E.tint(img, 0.12, VIOLET)
        return E.lv(img, info, info["cam"], "mayor", 80, "gold", size=64, lift=2.0)


class O05(Vlt):
    """'For a second, I wanted to.' Close on Tiko: his eyes go to the tanks, his hand rises a little toward them -
    and stops."""
    name, dur = "O05", D("O05")

    def extra_points(self, t):
        return [((TK[0] - 6.0, 9.0, TK[1] + 4.0), VIOLET_L, 5.0, 12.0)]

    def cast(self, t):
        reach = math.sin(ss(0.35, 1.3, t) * math.pi * 0.8)
        p = stand(t, act([(0.0, 0.3, dict(la=12, lbend=40))], 4.0, 59), [(0.0, "serious"), (0.4, "sad"), (1.2, "confused")],
                  x=TK[0] + 1.5, z=TK[1] + 1.0, yaw=YAW_T2M + 20)
        p.update(ra=lerp(12, 48, reach), rbend=lerp(40, 30, reach), rsplay=lerp(0, 10, reach))
        p["look"] = gaze([(0.0, 0.0, 0.0), (0.25, -0.8, -0.2), (1.3, -0.4, -0.1)], t)
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        a = math.radians(YAW_T2M + 20)
        c = np.array([TK[0] + 1.5, TK[1] + 1.0]) + np.array([math.sin(a), math.cos(a)]) * lerp(8.4, 7.6, k)
        return _cam([c[0], 9.8, c[1]], [TK[0] + 1.5, 9.4, TK[1] + 1.0], 40, 0.003)

    def overlays(self, img, t, info):
        img = E.tint(img, 0.15, VIOLET)
        return self.tiko_lv(img, info, info["cam"], size=70)


class O06(w7.Memory):
    """'But I kept seeing Axel laughing,' - memory: Part 1, Axel grinning 'Nice level, loser.'"""
    name, dur = "O06", D("O06")
    src = ("ep005", "S14", 0.0, 0.9)


class O07(w7.Memory):
    """'and that shadow with my cap.' - memory: Part 2, the little shadow holds Tiko's cap out to him."""
    name, dur = "O07", D("O07")
    src = ("ep006", "F03", 0.15, 0.75)      # V2 (bw-qc): the moment the little shadow hands the cap over and Tiko puts it on


# ------------------------------------------------------------------ the decision
class D01(Vlt):
    """'I said no and touched the old console.' Tiko shakes his head, turns from the mayor and lays his hand on the old
    stone console - it lights up violet under his palm."""
    name, dur = "D01", D("D01")
    T_NO = L("D01", "V22", "no", -0.1)
    T_TOUCH = L("D01", "V22", "touched", 0.2)

    def extra_points(self, t):
        return [((w7.CONSOLE[0], 6.5, w7.CONSOLE[1]), VIOLET_L, 9.0 * ss(self.T_TOUCH, self.T_TOUCH + 0.25, t), 16.0)]

    def cast(self, t):
        u = min(1.0, max(0.0, (t - self.T_NO + 0.05) / 0.9))
        shake = math.sin(u * 2 * math.pi * 2) * math.sin(u * math.pi) ** 2
        turn = ss(self.T_NO + 0.05, self.T_TOUCH - 0.1, t)
        reach = ss(self.T_TOUCH - 0.4, self.T_TOUCH, t)
        p = stand(t, act([(0.0, 0.3, dict(la=14, lbend=40))], 4.0, 61), [(0.0, "serious"), (self.T_NO, "determined")],
                  x=TK[0] + 0.6, z=TK[1] + 0.5 - 1.2 * turn, yaw=lerp(245.0, 180.0, turn))
        p["hy"] = p.get("hy", 0.0) + 11 * shake
        p.update(ra=lerp(10, 62, reach), rbend=lerp(30, 10, reach), rsplay=lerp(0, -8, reach), body_lean=4 * reach,
                 hpitch=10 * reach)
        return [(TIKO, p)]

    def more(self, sc, t):
        k = ss(self.T_TOUCH, self.T_TOUCH + 0.25, t)
        if k > 0:
            sc.add("box", (4.6, 0.06, 2.2, 0.05), w7.Mt(w7.CONSOLE[0], 4.65, w7.CONSOLE[1]) @ w7.Mx(-14),
                   tuple(int(c * (0.4 + 1.6 * k)) for c in (255, 90, 230)), 0.5, mat=w7.MAT_EMIT, shadow=False)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-12.5, -11.8, k), 10.6, lerp(-38.0, -37.6, k)], [1.2, 8.4, -34.0], 42, 0.004)   # his face: the 'no', then the touch

    def overlays(self, img, t, info):
        cam = info["cam"]
        k = ss(self.T_TOUCH, self.T_TOUCH + 0.25, t)
        if k > 0:
            (x, y), z = cam.world_to_screen(np.array([w7.CONSOLE[0], 4.8, w7.CONSOLE[1]]))
            img = vfx.glow(img, (x, y), 200 * k, (255, 90, 220), amt=0.9 * k)
        img = w7.draw_tablet(img, cam, t, relief=1.0, sig_k=0.3 + 0.7 * k, glow=0.3 + 0.5 * k)
        return self.tiko_lv(img, info, cam, size=50)


class D02(Vlt):
    """'My quest switched to freeing the forgotten.' Insert: the violet window rewrites itself - DISCOVER THE TRUTH is
    ticked off, FINAL OBJECTIVE: FREE THE FORGOTTEN writes in."""
    name, dur = "D02", D("D02")
    T_SW = L("D02", "V23", "switched", 0.0)

    def extra_points(self, t):
        return [((TK[0], 9.0, TK[1] - 4.0), VIOLET_L, 7.0, 16.0)]

    def cast(self, t):
        p = stand(t, act([(0.0, 0.3, dict(ra=40, rbend=30, hpitch=8))], 4.0, 63), [(0.0, "determined")], x=TK[0] + 0.6, z=TK[1] - 0.7,
                  yaw=180)
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([TK[0] + 2.0, 9.8, TK[1] - lerp(8.0, 9.0, k)], [TK[0] + 0.6, 9.6, TK[1] - 0.7], 46, 0.003)

    def overlays(self, img, t, info):
        img = E.tint(img, 0.2, VIOLET)
        img = E.grade(img, 0.25, (14, 4, 14))
        if t < self.T_SW:
            img = w7.quest(img, "FINAL QUEST", [("DISCOVER THE TRUTH:  DONE", "dim")], 1.0, centre=(540, 420), width=900, size=64)
        else:
            k = (t - self.T_SW) / 0.3
            img = vfx.chroma_glitch(img, 0.5 * (1 - min(1, k)), t, seed=11)
            img = w7.quest(img, "FINAL OBJECTIVE", [("FREE THE FORGOTTEN", "accent")], k, centre=(540, 420), width=900, size=70)
            img = w7.sigil(img, (540, 230), 80, min(1.0, k))
        return img


class D03(Vlt):
    """'Crack, every tank split open.' Wide: the glass of all six tanks bursts at once, the energy shoots up to the
    ceiling, shards fly; the mayor throws his arms up in front of his face."""
    name, dur = "D03", D("D03")
    T_CRACK = 0.12

    def state(self, t):
        b = ss(self.T_CRACK, self.T_CRACK + 0.1, t)
        return 1.0 + 0.6 * b, b, 1.0 - ss(0.6, 1.2, t) * 0.7

    def cast(self, t):
        cover = ss(self.T_CRACK, self.T_CRACK + 0.5, t)                # a flinch that still eases in and out
        cover2 = ss(self.T_CRACK + 0.1, self.T_CRACK + 0.65, t)
        m = stand(t, act([(0.0, 0.3, dict(la=20, lbend=80))], 4.0, 65, persona="adult"), [(0.0, "shock"), (self.T_CRACK + 0.1, "terror")],
                  x=MY[0], z=MY[1], yaw=YAW_M2T - 40)
        m.update(ra=lerp(20, 150, cover), rbend=lerp(60, 110, cover), la=lerp(20, 112, cover2), lbend=lerp(80, 96, cover2),
                 lsplay=-10 * cover2,
                 body_lean=-8 * cover, hpitch=-10 * cover)
        p = stand(t, act([(0.0, 0.3, dict(la=14, lbend=40))], 4.0, 66), [(0.0, "determined"), (self.T_CRACK + 0.1, "gasp")],
                  x=TK[0] + 0.6, z=TK[1] - 0.7, yaw=lerp(180, 200, cover))
        return [(MAYOR, m), (TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        sh = math.exp(-((t - self.T_CRACK - 0.05) / 0.25) ** 2) * 0.8
        return _cam([lerp(2.0, 0.0, k) + sh * math.sin(t * 70), lerp(20.0, 22.0, k) + sh * math.cos(t * 53), 22.0],
                    [0.0, 9.0, -22.0], 62, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        b = ss(self.T_CRACK, self.T_CRACK + 0.1, t)
        if b > 0:
            pts = [(x, 1.4 + w7.TANK_H * 0.5, z) for x, z in w7.TANKS]
            img = vfx.particles(img, cam, t, n=240, seed=71, life=1.2, emit=vfx.emit_points(pts, r=2.5), vel=(0, 6.0, 0), spread=12.0,
                                rise=-14.0, size=0.35, size_end=0.2, alpha=0.95, t0=self.T_CRACK, drag=1.2,
                                cols=((0.0, (255, 230, 255)), (1.0, (200, 160, 230))), amt=1.0 - ss(1.0, 1.6, t - self.T_CRACK))
            img = vfx.particles(img, cam, t, n=260, seed=72, life=1.4, emit=vfx.emit_points(pts, r=2.0), vel=(0, 16.0, 0), spread=3.0,
                                turb=1.2, size=0.5, size_end=0.15, alpha=0.9, t0=self.T_CRACK,
                                cols=((0.0, (255, 140, 240)), (1.0, (160, 50, 220))))
            img = T10.flash(img, 0.7 * (1 - ss(self.T_CRACK, self.T_CRACK + 0.25, t)), (255, 160, 240))
        return img


SHOTS = [V01(), V02(), V03(), V04(), P01(), P02(), P03(), P04(), O01(), O02(), O03(), O04(), O05(), O06(), O07(), D01(), D02(), D03()]
