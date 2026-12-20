"""EP008 act C: home at night (the purple pen, 'You said ten'), Sunday midnight next to Grandpa (eighty-four candles, the
purple-gold swirl, her tree with purple blossoms and her glasses), Tiko on Papa's bench, the end. Shot lengths from t8.

Overlay colours (vfx) are BGR. Purple belongs to Grandma only: her ink, her sugar writing, her blossoms, her swirl."""
import math

import numpy as np

import core
import mfig
import r3d2
import vfx
import w8
import t8
from w8 import (TIKO, SISTER, GRANDMA, DAD, stand, simple, lerp, ss, _cam, act, Mt, My, Mx, Ms, PURPLE, HENRY, ROSE, S_ROSE,
                S_HENRY)
from e8a import person, sitter, yaw_to

L, D = t8.L, t8.dur
DOT = "·"

# ------------------------------------------------------------------ kitchen (Grandma sits on her chair, she faces -x)
GM_K = w8.SE.CHAIR_GMA                     # (5.68, 0.0)
GM_Y = w8.SE.SIT_BASE_Y
TK_K = (3.2, 4.2)                          # Tiko stands at the table corner next to her (outside the table: z > 3.2)
TOP = w8.TBL["top"]

# ------------------------------------------------------------------ the park on Sunday at midnight
CAKE_T = (ROSE[0], ROSE[1] + 5.2)          # her cake table, right in front of the spot where her tree will grow
GM_P = (ROSE[0], ROSE[1] + 1.4)            # Grandma behind the cake (= where her tree grows)
TK_P = (CAKE_T[0] - 2.6, CAKE_T[1] + 4.0)  # Tiko in front of the table, left
SIS_P = (-16.2, -18.4)
DAD_P = (-17.6, -22.0)                     # the family stands left, so the right side stays free for her tree
PAPA_BENCH = (-3.4, -22.6)                 # the new bench Papa polished (K03), next to her glasses branch
RTREE = dict(s=S_ROSE, seed=17, plate="ROSE " + DOT + " 80", side=-1)   # QC1: glasses branch away from the bench
GOLD_B = (110, 200, 250)                   # BGR gold
PURP_B = (240, 150, 200)                   # BGR purple
LILA_B = (250, 200, 236)                   # BGR light purple


def rose_tree(sc, t, grow=1.0, sway=0.0, blossom=1.0, glasses=True):
    w8.ptree(sc, *ROSE, grow=grow, sway=sway, t=t, blossom=blossom, item="glasses" if glasses else "branch",
             plate_k=ss(0.75, 1.0, grow), **RTREE)


def garland(sc, a, b, y=15.0, sag=2.6, n=14, owner="env"):
    """A string of warm bulbs between two poles (her own small party, not Walter's big one)."""
    for x, z in (a, b):
        sc.add("cyl", (0.24, 0.28, y, 10), Mt(x, y / 2, z), (70, 54, 40), 0.5, owner=owner, mat=r3d2.MAT_MATTE)
    pts = [np.array([a[0] + (b[0] - a[0]) * k / n, y - sag * 4 * (k / n) * (1 - k / n), a[1] + (b[1] - a[1]) * k / n]) for k in range(n + 1)]
    for k, p in enumerate(pts):
        if k < n:
            q = pts[k + 1]
            d = q - p
            yaw = math.degrees(math.atan2(d[0], d[2]))
            pitch = math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
            sc.add("cyl", (0.04, 0.04, float(np.linalg.norm(d)), 4), Mt(*((p + q) / 2)) @ My(yaw) @ Mx(90 - pitch), (30, 30, 30), 0.5,
                   owner=owner, shadow=False)
        sc.add("sph", (), Mt(p[0], p[1] - 0.4, p[2]) @ Ms(0.3, 0.4, 0.3), w8.BULB_COLS[k % 3], 0.6, owner=owner, mat=r3d2.MAT_EMIT,
               shadow=False)


class _Sunday(w8.Park):
    """Her party: the park at midnight, a small garland behind the two trees, warm light over her table."""

    def extra_points(self, t):
        return [((CAKE_T[0] + 1.0, 12.0, CAKE_T[1] + 3.0), (1.0, 0.74, 0.46), 2.4, 30.0)]

    def more(self, sc, t):
        garland(sc, (-34.0, -36.0), (-16.0, -37.0))
        garland(sc, (-16.0, -37.0), (2.0, -36.0))
        self.more2(sc, t)

    def more2(self, sc, t):
        pass


def family(t, count=0.0, look_up=0.0):
    """Papa, the sister and Tiko at her table. count 0..1: Tiko's finger hops along the candles."""
    up = -16.0 * look_up
    out = [person(DAD, t, [(0.0, "smile")], *DAD_P, yaw_to(*DAD_P, *GM_P), [(0.0, 0.3, dict(la=40, lbend=90, lsplay=-20, hpitch=up))], 93)]
    out.append(person(SISTER, t, [(0.0, "smile")], *SIS_P, yaw_to(*SIS_P, *GM_P), [(0.0, 0.3, dict(hpitch=up))], 94, "kid"))
    g = act([(0.0, 0.3, dict(ra=58, rbend=18, rsplay=-6, hpitch=10 + up))], 8.0, 95, persona="tiko")
    p = stand(t, g, [(0.0, "smile")], x=TK_P[0], z=TK_P[1], yaw=yaw_to(*TK_P, *CAKE_T))
    if count > 0:                                                            # the finger hops from candle to candle
        p["rsplay"] = p.get("rsplay", 0.0) + count * 9.0 * math.sin(t * 2 * math.pi * 1.6)
        p["ra"] = p.get("ra", 0.0) + count * 3.0 * abs(math.sin(t * 2 * math.pi * 3.2))
    p["ra"] = lerp(6.0, p.get("ra", 0.0), max(count, 0.0))                 # count 0: the arm rests
    p["rbend"] = lerp(20.0, p.get("rbend", 0.0), max(count, 0.0))
    out.append((TIKO, p))
    return out


def cake_on(sc, t, flame=1.0):
    y = w8.table(sc, *CAKE_T, h=4.2)                                         # low: her face stays above the candles
    w8.cake(sc, Mt(CAKE_T[0], y, CAKE_T[1]), "84", flame, t, small=84, r=2.4, digit_px=0.2, text_col=PURPLE, sugar=("84", PURPLE))   # QC1: the 84 as candle digits like the red 80 in B01


# ================================================================== Z: home, the pen
class _Night(w8.Kitchen):
    set_name = "ep8_kitchen_n_v1"
    night = True

    def gm(self, t, faces, yaw=-90.0, **kw):
        p = simple(t, faces, x=GM_K[0], z=GM_K[1], y=GM_Y, yaw=yaw, sit=True)
        p.update(ra=30.0, la=26.0, rbend=60.0, lbend=60.0)
        p.update(kw)
        return p


class Z01(_Night):
    """'At home, Grandma was waiting up.' The kitchen at night under the lamp: Grandma alone at the table with her
    thermos; his drawing on the fridge behind her. She lifts her head when he comes in."""
    name, dur = "Z01", D("Z01")

    def cast(self, t):
        return [(GRANDMA, self.gm(t, [(0.0, "sad"), (0.7, "smile")], hpitch=14.0 * (1 - ss(0.5, 1.0, t))))]

    def more(self, sc, t):
        w8.P_thermos(sc, Mt(3.0, TOP + 0.05, -0.9))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-9.6, -8.6, k), 11.2, lerp(7.6, 6.8, k)], [6.0, 7.6, -1.6], 44, 0.003)


def tiko_pen(t, faces, seed, reach=1.0):
    yw = yaw_to(*TK_K, *GM_K)
    g = act([(0.0, 0.3, dict(ra=lerp(8.0, 72.0, reach), rbend=lerp(30.0, 12.0, reach), rsplay=lerp(-2.0, -24.0, reach), hpitch=6.0))], 4.0,
            seed, persona="tiko")
    p = stand(t, g, faces, x=TK_K[0], z=TK_K[1], yaw=yw)
    p["hold_r"] = lambda sc, M_, owner: w8.P_pen(sc, Mt(*M_[:3, 3]) @ My(yw) @ Mx(90) @ Mt(0, -0.3, 0) @ Ms(1.5), owner)   # points at her
    return p


class Z02(_Night):
    """'I held out her purple pen, "Change it again."' Tiko at her side holds out the purple pen; she turns to him."""
    name, dur = "Z02", D("Z02")
    T_HOLD = L("Z02", "V32", "held", -0.15)

    def cast(self, t):
        tk = tiko_pen(t, [(0.0, "serious"), (L("Z02", "V32", "change", -0.1), "determined")], 91, ss(self.T_HOLD, self.T_HOLD + 0.45, t))
        turn = ss(0.0, 0.6, t)
        gm = self.gm(t, [(0.0, "smile"), (L("Z02", "V32", "change", 0.25), "sad")], yaw=lerp(-90.0, -48.0, turn), hy=lerp(0.0, 17.0, turn),
                     la=14.0, lbend=80.0)                            # QC1: her hand stays by her side, clear of his pen
        return [(TIKO, tk), (GRANDMA, gm)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-7.2, -6.6, k), 9.8, lerp(-5.6, -5.0, k)], [4.7, 7.5, 1.9], 44, 0.003)   # QC1: Tiko was cut at the right edge


class Z03(_Night):
    """'She put her hand on mine. "You said ten."' Close: her hand comes down over his hand with the pen; cut to her face -
    a tear on her cheek, and a smile."""
    name, dur = "Z03", D("Z03")
    CUT = L("Z03", "V33", "you", -0.1)

    def gm_pose(self, t):
        r = ss(0.15, 0.75, t)
        return self.gm(t, [(0.0, "sad"), (self.CUT + 0.25, "smile")], yaw=-48.0, hy=17.0, hpitch=8.0,
                       la=lerp(26.0, 74.0, r), lbend=lerp(60.0, 10.0, r), lsplay=lerp(0.0, -14.0, r))

    def cast(self, t):
        tk = tiko_pen(t, [(0.0, "sad"), (self.CUT + 0.4, "smile")], 92, 0.78)
        return [(TIKO, tk), (GRANDMA, self.gm_pose(t))]

    def more(self, sc, t):
        if t >= self.CUT:                                                   # one tear runs slowly down her cheek
            u = ss(self.CUT, self.dur, t)
            Hm = mfig.build(r3d2.Scene(), GRANDMA, dict(self.gm_pose(t), hold_r=None, hold_l=None))["Hm"]
            sc.add("sph", (), Hm @ Mt(-0.46, 0.02 - 0.36 * u, 1.18) @ Ms(0.09, 0.12, 0.07), (140, 196, 246), 1.0, owner="fx",
                   mat=r3d2.MAT_GLASS, shadow=False)

    def camera(self, t):
        if t < self.CUT:                                                    # the hands
            k = ss(0.0, self.CUT, t)
            return _cam([lerp(-4.6, -4.2, k), lerp(9.6, 9.4, k), lerp(-3.8, -3.4, k)], [4.6, 7.2, 2.0], 38, 0.002)   # QC1: two-shot, no macro
        k = ss(self.CUT, self.dur, t)                                       # her face
        return _cam([lerp(0.6, 1.0, k), 9.0, lerp(2.2, 2.0, k)], [GM_K[0], 8.3, GM_K[1] + 0.6], 34, 0.002)


# ================================================================== Sunday, midnight, next to Grandpa
def gm_party(t, keys, faces):
    g = act(keys, 4.0, 96, persona="grandma")
    return (GRANDMA, stand(t, g, faces, x=GM_P[0], z=GM_P[1], yaw=0.0))


class Z04(_Sunday):
    """'On Sunday, she let me count' - midnight next to Grandpa: her cake is full of tiny candles, PURPLE sugar 84 on top;
    Grandma beams behind it, Tiko's finger counts along the candles."""
    name, dur = "Z04", D("Z04")

    def cast(self, t):
        return family(t, count=1.0) + [gm_party(t, [(0.0, 0.3, dict(ra=24, la=24, rbend=70, lbend=70, rsplay=-10, lsplay=-10))],
                                                [(0.0, "grin")])]

    def more2(self, sc, t):
        cake_on(sc, t)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-7.8, -8.1, k), lerp(10.6, 10.3, k), lerp(-13.2, -14.0, k)], [-10.4, 6.0, -23.0], 40, 0.003)


class Z05(_Sunday):
    """'all eighty-four candles.' (pause) She leans in and blows them all out; a swirl of purple and gold leaves rises
    around her, she is gone, and on the beat her tree starts to grow where she stood."""
    name, dur = "Z05", D("Z05")
    T_BLOW = L("Z05", "V34", "candles", end=True) + 0.02
    T_SW = T_BLOW + 0.18
    T_GONE = T_SW + 0.6
    T_TREE = T_GONE - 0.15

    def cast(self, t):
        out = family(t, count=1.0 - ss(self.T_BLOW - 0.5, self.T_BLOW - 0.1, t), look_up=ss(self.T_SW, self.T_GONE + 0.3, t))
        if t < self.T_GONE:
            out.append(gm_party(t, [(0.0, 0.3, dict(ra=24, la=24, rbend=70, lbend=70, rsplay=-10, lsplay=-10)),
                                    (self.T_BLOW - 0.35, 0.3, dict(body_lean=14, hpitch=12)),
                                    (self.T_BLOW + 0.12, 0.3, dict(body_lean=0, hpitch=-6, ra=46, la=46, rsplay=26, lsplay=26))],
                                [(0.0, "grin"), (self.T_BLOW - 0.3, "gasp"), (self.T_BLOW + 0.1, "laugh")]))
        return out

    def more2(self, sc, t):
        cake_on(sc, t, 1.0 - ss(self.T_BLOW - 0.05, self.T_BLOW + 0.15, t))
        w8.leaf_swirl(sc, (GM_P[0], 0.0, GM_P[1]), t, self.T_SW, dur=1.3, n=110, r0=3.6, h=15.0, cols=w8.LEAF_ROSE, seed=12)
        g = ss(self.T_TREE, self.T_TREE + 1.4, t)
        if g > 0:
            rose_tree(sc, t, grow=g, blossom=0.0, glasses=False)

    def camera(self, t):
        k = ss(self.T_SW - 0.2, self.dur, t)
        return _cam([lerp(-9.0, -8.6, k), lerp(10.0, 12.6, k), lerp(-8.4, -4.6, k)], [-10.0, lerp(8.4, 11.4, k), lerp(-24.0, -25.0, k)], 44,
                    0.003)

    def overlays(self, img, t, info):
        return w8.swirl_glow(img, info["cam"], t, (GM_P[0], 0.0, GM_P[1]), self.T_SW, dur=1.3, h=15.0,
                             cols=((0.0, LILA_B), (0.5, GOLD_B), (1.0, PURP_B)))


class Z06(_Sunday):
    """'Her tree has purple blossoms, glasses and all.' Her tree finishes growing next to Grandpa's: the blossoms pop open
    on 'purple', her round glasses on the branch on 'glasses'; HENRY · 80 with his hat behind. The family looks up."""
    name, dur = "Z06", D("Z06")
    G0 = ss(Z05.T_TREE, Z05.T_TREE + 1.4, Z05.dur)
    T_BL = L("Z06", "V35", "purple", -0.15)
    T_GL = L("Z06", "V35", "glasses", -0.12)

    def cast(self, t):
        return family(t, look_up=1.0)

    def more2(self, sc, t):
        cake_on(sc, t, 0.0)
        rose_tree(sc, t, grow=lerp(self.G0, 1.0, ss(0.0, 0.6, t)), blossom=ss(self.T_BL, self.T_BL + 0.6, t), sway=0.4,
                  glasses=t >= self.T_GL)

    def extra_points(self, t):
        return super().extra_points(t) + [((ROSE[0] + 4.0, 16.0, ROSE[1] + 6.0), (1.0, 0.8, 0.6), 1.6, 26.0)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(12.0, 11.0, k), lerp(9.5, 10.5, k), lerp(-10.0, -12.0, k)], [-15.0, lerp(13.0, 13.5, k), -27.0], 48, 0.003)

    def overlays(self, img, t, info):
        top = w8.tree_top(*ROSE, s=S_ROSE)
        return vfx.particles(img, info["cam"], t, n=50, seed=21, life=1.8, emit=vfx.emit_sphere(top + np.array([0, 4.4, 0]), 4.6),
                             vel=(0.0, 0.5, 0.0), turb=0.5, size=0.2, size_end=0.06, cols=((0.0, LILA_B), (1.0, GOLD_B)),
                             alpha=0.6 * ss(self.T_BL, self.T_BL + 0.5, t), occlude=True, max_px=14)


class Z07(w8.Park):
    """'Now I know why some trees whisper. Somebody they love sits with them.' Another night: Tiko alone on Papa's new
    bench under her glasses branch; her crown stirs and shimmers purple and gold, as if it whispers to him."""
    name, dur = "Z07", D("Z07")
    T_SB = L("Z07", "V36", "somebody", -0.1)

    def cast(self, t):
        lk = ss(0.2, 0.9, t)
        return [sitter(TIKO, t, [(0.0, "sad"), (self.T_SB, "smile")], PAPA_BENCH[0], PAPA_BENCH[1] + 0.3, 0.0,
                       hy=lerp(0.0, -42.0, lk), hpitch=lerp(0.0, -16.0, lk))]

    def more(self, sc, t):
        rose_tree(sc, t, sway=0.6 + 0.4 * ss(L("Z07", "V36", "whisper", -0.2), L("Z07", "V36", "whisper", 0.4), t))
        w8.bench(sc, *PAPA_BENCH, 0.0, L=7.0, wood=(196, 144, 92))

    def extra_points(self, t):
        return [((ROSE[0] + 2.0, 13.0, ROSE[1] + 5.0), (0.9, 0.78, 1.0), 1.2, 22.0)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(3.6, 2.8, k), lerp(5.8, 5.6, k), lerp(-6.4, -8.6, k)], [lerp(-8.4, -8.6, k), 12.4, -25.0], 46, 0.003)   # QC1: head off the branch line

    def overlays(self, img, t, info):
        top = w8.tree_top(*ROSE, s=S_ROSE)
        return vfx.particles(img, info["cam"], t, n=90, seed=22, life=1.7, emit=vfx.emit_sphere(top + np.array([0, 4.6, 0]), 5.0),
                             vel=(0.3, 0.4, 0.0), turb=0.6, size=0.22, size_end=0.06, cols=((0.0, LILA_B), (0.6, GOLD_B), (1.0, PURP_B)),
                             alpha=0.75, occlude=True, max_px=14)


class Z08(w8.Park):
    """'Every night, I visit. She still talks too much.' The park at night, wide: Tiko on the bench, her tree and
    Grandpa's; on 'talks' both crowns rustle at once and Tiko laughs. The camera cranes up slowly; end."""
    name, dur = "Z08", D("Z08")
    T_TK = L("Z08", "V37", "talks", -0.15)

    def props(self, sc, t):
        self.henry_sway = 0.2 + 1.0 * ss(self.T_TK, self.T_TK + 0.4, t)
        super().props(sc, t)

    def cast(self, t):
        return [sitter(TIKO, t, [(0.0, "smile"), (self.T_TK + 0.25, "laugh")], PAPA_BENCH[0], PAPA_BENCH[1] + 0.3, 0.0,
                       hy=-30.0 * ss(self.T_TK, self.T_TK + 0.5, t), hpitch=-10.0 * ss(self.T_TK, self.T_TK + 0.5, t))]

    def more(self, sc, t):
        rose_tree(sc, t, sway=0.2 + 1.0 * ss(self.T_TK, self.T_TK + 0.4, t))
        w8.bench(sc, *PAPA_BENCH, 0.0, L=7.0, wood=(196, 144, 92))

    def extra_points(self, t):
        return [((ROSE[0] + 2.0, 13.0, ROSE[1] + 5.0), (0.9, 0.78, 1.0), 1.2, 22.0)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(12.0, 16.0, k), lerp(10.0, 17.0, k), lerp(-6.0, 0.0, k)], [lerp(-15.0, -16.0, k), lerp(12.0, 12.5, k), -26.0], 52,
                    0.003)

    def overlays(self, img, t, info):
        out = img
        a = 0.35 + 0.5 * ss(self.T_TK, self.T_TK + 0.4, t)
        for (cx, cz), s_, sd in ((ROSE, S_ROSE, 23), (HENRY, S_HENRY, 24)):
            top = w8.tree_top(cx, cz, s=s_)
            out = vfx.particles(out, info["cam"], t, n=50, seed=sd, life=1.7, emit=vfx.emit_sphere(top + np.array([0, 4.6, 0]), 5.0),
                                vel=(0.0, 0.5, 0.0), turb=0.6, size=0.22, size_end=0.06, cols=((0.0, LILA_B), (1.0, GOLD_B)),
                                alpha=a, occlude=True, max_px=12)
        return out


SHOTS = [Z01(), Z02(), Z03(), Z04(), Z05(), Z06(), Z07(), Z08()]
HIDDEN = []
