"""EP007 act A: the hook (the mayor's 65 -> 0 fails, a level-zero vanish, the violet FINAL QUEST), Tiko's room, the
square at night with the mayor's statue and the hidden hatch. Shot lengths come from t7 (the voice leads).
Module name e7a (not act*/world* - those names exist in the EP004/EP005 dirs on sys.path)."""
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
import p3h
import t2b
import t10 as T10
from w7 import TIKO, MAYOR, stand, lerp, ss, _cam, act, spring, gaze, WY, VIOLET, VIOLET_L, Mt, My
from h5 import CAST

BAKER = CAST["chef"]
L, D = t7.L, t7.dur

# ------------------------------------------------------------------ the mayor's control room (EP006 K01-K03, same set)
CHAIR, WALL_Z = t2b.CHAIR, t2b.WALL_Z
MZ = CHAIR[1] + WALL_Z + 8.0                    # the mayor's seat z (he faces the screen wall, -z)


class Ctrl(t2b.Control):
    """EP006's control room under town hall; a coloured point light from the screens (green, red on ACCESS DENIED)."""
    screen_col, screen_i = (0.3, 1.0, 0.45), 1.4

    def screen_light(self, t):
        return self.screen_col, self.screen_i

    @property
    def light(self):
        t = getattr(self, "_t", 0.0)
        col, i = self.screen_light(t)
        return w7.with_points(kit.L_IN, [((0.0, 16.0, WALL_Z + 0.8), col, i, 30.0)])

    def actors(self, t):
        self._t = t
        return super().actors(t)


def confirm_win(img, t, k_open, pressed=0.0, y=1030, size=74, width=820):
    lines = [("TIKO", "accent"), ("Lv.65  ->  0", ""), ("[ CONFIRM ]" if pressed < 0.5 else "[ CONFIRMED ]", "accent")]
    return sysui.window(img, "LEVEL CONTROL", lines, (540, y), k_open, style="red", width=width, size=size)


class H01(Ctrl):
    """Frame 0: the mayor's screen, readable: LEVEL CONTROL - TIKO Lv.65 -> 0 - [CONFIRM]. 'In this town, level zero...'
    cut on 'level' to the street at night: the baker's badge drains 30 -> 0 and on 'disappear' he flickers into a shadow
    and is gone (dark smoke rising) - the rule, shown once for new viewers."""
    name, dur = "H01", D("H01")
    CUT = L("H01", "V01", "level", -0.08)
    T_GONE = L("H01", "V01", "disappear", 0.05)

    def cast(self, t):
        return []

    def camera(self, t):
        k = ss(0.0, self.CUT, t)
        return _cam([0.0, 9.4, WALL_Z + lerp(16.0, 14.0, k)], [0.0, 9.4, WALL_Z], 46, 0.002)

    def frame(self, t):
        if t >= self.CUT:
            return H01b.frame(t - self.CUT)
        return super().frame(t)

    def overlays(self, img, t, info):
        img = E.grade(img, 0.6, (6, 10, 6))
        return confirm_win(img, t, 1.0, y=900, size=96, width=960)


class _Vanish(w7.Square):
    """Street at night: the baker under a lamp; badge 30 -> 0, he flickers into a black shadow and is gone."""
    name, dur = "H01b", 2.0
    BX, BZ = -27.0, 8.0
    T_DRAIN = 0.15

    def __init__(self, t_gone):
        self.T_GONE = t_gone

    def visible(self, t):
        if t >= self.T_GONE + 0.22:
            return 0
        if t >= self.T_GONE:
            return 2 if int((t - self.T_GONE) * 30) % 2 == 0 else 0
        return 1

    def cast(self, t):
        v = self.visible(t)
        if not v:
            return []
        fear = ss(self.T_DRAIN + 0.3, self.T_GONE - 0.2, t)
        p = stand(t, act([(0.0, 0.3, dict(la=18, lbend=40)), (self.T_DRAIN + 0.2, 0.35, dict(ra=40, rbend=110, rsplay=-8, la=30,
                                                                                         lbend=90, lsplay=-8, hpitch=-14))],
                         4.0, 13, persona="adult"),
                  [(0.0, "neutral"), (self.T_DRAIN + 0.2, "confused"), (self.T_GONE - 0.45, "terror")],
                  x=self.BX, z=self.BZ, yaw=25 + 20 * fear, y=WY)
        return [(BAKER if v == 1 else w7.SHADOW_BAKER, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([self.BX + lerp(10.0, 8.5, k), WY + 9.0, self.BZ + lerp(26.0, 22.0, k)], [self.BX - 1.0, WY + 7.6, self.BZ - 2.0],
                    44, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        u = ss(self.T_DRAIN, self.T_GONE - 0.1, t)
        lvl = int(round(30 * (1 - u)))
        if t < self.T_GONE:
            img = E.lv(img, info, cam, "chef", lvl, "red" if lvl < 30 else "blue", size=int(84 + 26 * u), lift=1.8,
                       shake=2.5 * u, t=t)
        else:
            (x, y), z = cam.world_to_screen(np.array([self.BX, WY + 15.0, self.BZ]))
            img = w7.lv_big(img, (x, y), 0, 1.0 - ss(self.T_GONE + 0.4, self.T_GONE + 0.8, t), size=96, style="red")
        g = t - self.T_GONE
        if g > -0.05:
            img = vfx.particles(img, cam, t, n=90, seed=21, life=1.2, emit=vfx.emit_box((self.BX - 1.6, WY, self.BZ - 1.0),
                                                                                       (self.BX + 1.6, WY + 11.0, self.BZ + 1.0)),
                                vel=(0, 3.5, 0), turb=0.8, size=0.7, size_end=1.6, mode="dark", alpha=0.85,
                                cols=((0.0, (40, 10, 50)), (1.0, (10, 4, 14))), t0=self.T_GONE, amt=1.0 - ss(1.2, 1.9, g))
            img = vfx.particles(img, cam, t, n=40, seed=22, life=0.9, emit=vfx.emit_box((self.BX - 1.4, WY, self.BZ - 0.8),
                                                                                       (self.BX + 1.4, WY + 10.0, self.BZ + 0.8)),
                                vel=(0, 4.0, 0), turb=0.6, size=0.22, size_end=0.05, alpha=0.9, t0=self.T_GONE,
                                cols=((0.0, (255, 140, 230)), (1.0, (160, 40, 200))), amt=1.0 - ss(0.8, 1.4, g))
        return img


H01b = None


class H02(Ctrl):
    """'Last night, the mayor tried to set me to zero.' The mayor at his desk in the green screen light, the red window in
    front of him; on 'zero' his finger comes down - CLICK."""
    name, dur = "H02", D("H02")
    T_CLICK = L("H02", "V02", "zero", 0.05)

    def cast(self, t):
        press = ss(self.T_CLICK - 0.4, self.T_CLICK, t)
        lift = 1 - ss(self.T_CLICK + 0.1, self.T_CLICK + 0.5, t)
        p = self.mayor(t, [(0.0, "smug"), (self.T_CLICK - 0.6, "villain")], ra=60 + 22 * press * lift + 3 * math.sin(t * 2.1),
                       rbend=44 - 32 * press * lift, la=60 + 2.5 * math.sin(t * 1.6 + 1.0),
                       hpitch=4 + 8 * press + 1.5 * math.sin(t * 1.9), hy=-6 + 4 * press + 3.0 * math.sin(t * 1.3 + 0.4),
                       hroll=1.5 * math.sin(t * 1.1))
        p["body_lean"] = p.get("body_lean", 0.0) + 1.2 * math.sin(t * 1.7)
        return [(MAYOR, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([CHAIR[0] + lerp(16.0, 15.0, k), 11.5, lerp(-8.6, -8.0, k)], [CHAIR[0] - 0.6, 9.2, MZ - 1.0], 50, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.grade(img, 0.3, (10, 14, 8))
        img = self.screens(img, cam, t, hl=0.6)
        img = confirm_win(img, t, (t - 0.1) / 0.3, pressed=float(t >= self.T_CLICK), y=330)
        if t >= self.T_CLICK:
            img = T10.flash(img, 0.35 * (1 - ss(self.T_CLICK, self.T_CLICK + 0.15, t)), (255, 255, 255))
        return img


class H03(Ctrl):
    """'Turns out his computer said no. Not even he knew why.' Red ACCESS DENIED / PROTECTED BY UNKNOWN ENTITY - the red
    light floods his face; a violet glitch of an unknown symbol runs through the window; he leans back, irritated, then
    uneasy."""
    name, dur = "H03", D("H03")
    T_UNEASY = L("H03", "V03", "not", 0.0)

    def screen_light(self, t):
        bl = 0.75 + 0.25 * (math.sin(t * 18) > 0)
        return (1.0, 0.18, 0.15), 4.5 * bl

    def cast(self, t):
        back = spring([(0.0, 0.0), (0.15, 1.0)], t, f=2.2, zeta=0.55)
        back2 = spring([(0.0, 0.0), (0.32, 1.0)], t, f=1.6, zeta=0.8)
        p = self.mayor(t, [(0.0, "angry"), (self.T_UNEASY, "scared")], ra=lerp(70, 40, back), rbend=lerp(30, 70, back),
                       la=lerp(60, 72, back2) + 4 * math.sin(t * 1.4), lbend=lerp(40, 20, back2), hpitch=lerp(6, -8, back), hy=-8 * ss(self.T_UNEASY, self.T_UNEASY + 0.4, t))
        p["body_lean"] = p.get("body_lean", 0.0) - 9 * back
        p["look"] = gaze([(0.0, 0.0, 0.3), (self.T_UNEASY, -0.6, 0.0), (self.T_UNEASY + 0.6, 0.2, 0.4)], t)
        return [(MAYOR, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([CHAIR[0] + lerp(1.8, 1.2, k), 9.6, MZ - lerp(9.6, 8.0, k)], [CHAIR[0], 9.3, MZ], 44, 0.002)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.tint(img, 0.32, (40, 40, 230))
        lines = [("PROTECTED BY", ""), ("UNKNOWN ENTITY", "accent")]
        img = sysui.window(img, "ACCESS DENIED", lines, (540, 430), (t - 0.02) / 0.25, style="red", width=860, size=74)
        g = math.exp(-((t - 0.55) / 0.08) ** 2) + math.exp(-((t - 1.6) / 0.06) ** 2)          # the unknown symbol glitches through
        if g > 0.05:
            img = vfx.chroma_glitch(img, g, t, seed=3)
            img = w7.sigil(img, (540, 430), 120, g)
        return img


class H04(p3h.Night):
    """'That same second, my quest window popped up, purple this time.' Tiko on his bed at night; his badge glitches
    65 -> 0 -> 65 (the mayor's click arriving and bouncing off), then the violet window springs open and lights his face."""
    name, dur = "H04", D("H04")
    tv_on = False
    T_WIN = L("H04", "V04", "quest", -0.1)
    _base = p3h.Night.light

    @property
    def light(self):
        t = getattr(self, "_t", 0.0)
        k = ss(self.T_WIN, self.T_WIN + 0.3, t)
        fl = 0.85 + 0.15 * math.sin(t * 11)
        return w7.with_points(self._base, [((8.0, 18.0, -14.5), VIOLET_L, 7.0 * k * fl, 18.0)])

    def actors(self, t):
        self._t = t
        return super().actors(t)

    def cast(self, t):
        back = ss(self.T_WIN, self.T_WIN + 0.3, t)
        jolt = spring([(0.0, 0.0), (0.22, 1.0), (0.6, 0.0)], t, f=3.0, zeta=0.5)
        p = self.tiko_bed(t, [(0.0, "confused"), (0.25, "shock"), (self.T_WIN, "gasp"), (self.T_WIN + 0.8, "serious")],
                          L=8.0 + 6 * back, ra=lerp(30, 22, back), rbend=lerp(60, 40, back), la=lerp(30, 40, back),
                          lbend=lerp(60, 100, back), hpitch=-10 * jolt + 6 * back, hroll=-3 * back,
                          look=(0.0, 0.5 * back - 0.3 * jolt))
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(0.5, 2.0, k), 12.6, -12.2], [12.0, 12.8, -12.0], lerp(38, 34, k), 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.grade(img, 0.45, (16, 6, 12))
        g = 0.12 < t < 0.75
        if g:
            lvl = [65, 0, 65, 0, 65][min(4, int((t - 0.12) / 0.13))]
            img = vfx.chroma_glitch(img, 0.6, t, seed=8)
        else:
            lvl = 65
        img = E.lv(img, info, cam, "tiko", lvl, "red" if lvl == 0 else "blue", size=96, lift=1.7, shake=4.0 if g else 0.0, t=t)
        k = ss(self.T_WIN, self.T_WIN + 0.3, t)
        img = E.tint(img, 0.22 * k, VIOLET)
        img = w7.quest(img, "FINAL QUEST", [("DISCOVER THE TRUTH", ""), ("REWARD:  UNKNOWN", "accent")], (t - self.T_WIN) / 0.35,
                       centre=(540, 300), width=900, size=66)
        if k > 0.3:
            img = w7.sigil(img, (540, 140), 70, k)
        return img


# ------------------------------------------------------------------ the room: push-ups vs. the arrow
class R01(p3h.Night):
    """'Usually it orders push-ups,' - flat insert of the old blue window (DAILY QUEST - PUSH-UPS 0/100) over Tiko's
    unimpressed face, cool blue light."""
    name, dur = "R01", D("R01")
    tv_on = False

    def cast(self, t):
        return [(TIKO, self.tiko_bed(t, [(0.0, "neutral"), (0.4, "smug")], L=10.0, ra=24, rbend=50, la=30, lbend=60,
                                     hpitch=4.0, look=(0.1, 0.5)))]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-1.0, 0.0, k), 13.0, -11.0], [12.0, 12.6, -12.0], 40, 0.004)

    def overlays(self, img, t, info):
        img = E.grade(img, 0.45, (16, 6, 6))
        img = E.tint(img, 0.25, (255, 160, 60))
        img = E.lv(img, info, info["cam"], "tiko", 65, "blue", size=70, lift=1.8)
        return sysui.window(img, "DAILY QUEST", [("PUSH-UPS   0 / 100", ""), ("SIT-UPS   0 / 100", "dim")], (540, 280),
                            (t + 0.2) / 0.3, width=860, size=66)


class R02(p3h.Night):
    """'but this one had an arrow.' Back to the violet window - a big glowing arrow under it points out of the room;
    Tiko pulls his cap tight (anticipation, the hand goes up, a small tug) and his face sets."""
    name, dur = "R02", D("R02")
    tv_on = False
    _base = p3h.Night.light

    @property
    def light(self):
        return w7.with_points(self._base, [((8.0, 18.0, -14.5), VIOLET_L, 6.5, 18.0)])

    def cast(self, t):
        up = ss(0.35, 0.75, t)
        tug = math.sin(ss(0.75, 1.1, t) * math.pi) ** 2
        down = ss(1.12, 1.6, t)
        p = self.tiko_bed(t, [(0.0, "serious"), (0.8, "determined")], L=10.0 - 3 * up,
                          ra=lerp(24, 168, up * (1 - down)), rbend=lerp(50, 70 + 10 * tug, up * (1 - down)), rsplay=lerp(0, 18, up * (1 - down)),
                          la=30, lbend=60, hpitch=-6 * tug + 3, look=(0.3, 0.3))
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-3.0, -2.0, k), 13.5, lerp(-7.0, -8.0, k)], [12.0, 12.0, -12.0], 42, 0.004)

    def overlays(self, img, t, info):
        img = E.grade(img, 0.45, (16, 6, 12))
        img = E.tint(img, 0.2, VIOLET)
        img = E.lv(img, info, info["cam"], "tiko", 65, "blue", size=64, lift=1.8)
        img = w7.quest(img, "FINAL QUEST", [("DISCOVER THE TRUTH", ""), ("REWARD:  UNKNOWN", "accent")], 1.0, centre=(540, 230),
                       width=860, size=58)
        return w7.arrow(img, (700, 620), (1, 0), 240, ss(0.05, 0.3, t), t)


# ------------------------------------------------------------------ the square at night: the statue and the hatch
class A01(w7.Square):
    """'I followed it to a secret staircase' - wide over the night square: Tiko crosses toward town hall, the violet
    arrow floats a few steps ahead of him and swings toward the mayor's statue."""
    name, dur = "A01", D("A01")
    _w = None

    def walker(self):
        if A01._w is None:
            # V2 (bw-qc: 0.7 s hidden behind the kerb tree at x 30, z 6.4): he passes on the street side of the tree's
            # planter (z > 8.6) and only then cuts in to the statue
            A01._w = core.Walker([(40.0, 11.5), (30.0, 11.0), (20.0, 6.5), (12.0, 4.5)], t0=-0.4, speed=8.0, y=WY)
        return A01._w

    def cast(self, t):
        return [(TIKO, w7.TA.walk_pose(self.walker(), t, face="determined")), w7.statue_actor()]

    def more(self, sc, t):
        w7.statue(sc)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        # V2: lower and closer (bw-qc: Tiko tiny, lower 40 % empty street)
        return _cam([lerp(52.0, 44.0, k), WY + lerp(24.0, 21.0, k), lerp(50.0, 44.0, k)], [lerp(30.0, 20.0, k), WY + 6.0, lerp(10.0, 6.0, k)],
                    46, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        w = self.walker()
        x, z, yaw = w.at(min(w.dist(t) + 7.0, w.L))
        img = w7.arrow_world(img, cam, (x, WY + 6.0 + 0.6 * math.sin(t * 5), z), w7.HATCH, t)
        return E.lv(img, info, cam, "tiko", 65, "blue", size=54, lift=1.8)


class A02(w7.Square):
    """'behind the mayor's statue.' Low behind the statue: Tiko arrives, the floor plate grinds aside, violet light
    pours up out of a stairwell and lights him from below."""
    name, dur = "A02", D("A02")
    T_OPEN = 0.25

    def open_amt(self, t):
        return ss(self.T_OPEN, self.T_OPEN + 0.9, t)

    def extra_points(self, t):
        o = self.open_amt(t)
        return [((w7.HATCH[0], WY + 1.2, w7.HATCH[1]), VIOLET_L, 9.0 * o, 22.0)]

    def cast(self, t):
        p = stand(t, act([(0.0, 0.3, dict(hpitch=10)), (self.T_OPEN + 0.2, 0.35, dict(hpitch=24, la=20, lbend=60, ra=30, rbend=40))],
                         4.0, 7), [(0.0, "determined"), (self.T_OPEN + 0.3, "gasp"), (1.2, "serious")],
                  x=w7.HATCH[0] - 4.6, z=w7.HATCH[1] - 0.4, yaw=90, y=WY)
        return [(TIKO, p), w7.statue_actor()]

    def more(self, sc, t):
        w7.statue(sc)
        w7.hatch(sc, self.open_amt(t))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(1.0, 2.5, k), WY + lerp(14.0, 15.0, k), lerp(11.0, 10.0, k)], [w7.HATCH[0] - 1.0, WY + 2.5, w7.HATCH[1] + 0.5],
                    46, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        o = self.open_amt(t)
        (x, y), z = cam.world_to_screen(np.array([w7.HATCH[0], WY + 0.5, w7.HATCH[1]]))
        if z > 0.2 and o > 0:
            img = vfx.glow(img, (x, y), 260 * o, (255, 90, 220), amt=0.8 * o)
            img = vfx.particles(img, cam, t, n=60, seed=31, life=1.6, emit=vfx.emit_box((w7.HATCH[0] - 2.4, WY, w7.HATCH[1] - 1.5),
                                                                                        (w7.HATCH[0] + 2.4, WY + 0.5, w7.HATCH[1] + 1.5)),
                                vel=(0, 3.0, 0), turb=0.5, size=0.18, size_end=0.05, alpha=0.9 * o, t0=self.T_OPEN,
                                cols=((0.0, (255, 160, 240)), (1.0, (170, 60, 220))))
        return E.lv(img, info, cam, "tiko", 65, "blue", size=56, lift=1.8)


H01b = _Vanish(H01.T_GONE - H01.CUT)
H01b.dur = H01.dur - H01.CUT

SHOTS = [H01(), H02(), H03(), H04(), R01(), R02(), A01(), A02()]
HIDDEN = [H01b]
