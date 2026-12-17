"""EP008 act B: the brass plate arrives (K), the countdown (E: the offer at the villa, the limo to town hall, the plan),
the drawer (D), the twist and the richest man's midnight (W). Shot lengths come from t8 (the voice leads)."""
import math

import numpy as np

import core
import kit
import w8
import t8
from w8 import (TIKO, GRANDMA, RICH, CLERK, POSTMAN, stand, simple, lerp, ss, _cam, act, Mt, My, Mx, Ms, Mz, GOLD, BRASS)
from e8a import person, yaw_to, flashback, w7walk

L, D = t8.L, t8.dur
DOT = "·"
DAD = kit.DAD


# ------------------------------------------------------------------ small props of this act
def at_hand(fn):
    """Hold a prop at the hand position but in world orientation (the prop fn gets a pure translation)."""
    return lambda sc, M_, owner: fn(sc, Mt(*M_[:3, 3]), owner)


def plate_box(sc, M_, owner="env"):
    """The town's little wooden box (green velvet), the brass plate ROSE · 80 standing in it (front = +z)."""
    sc.add("box", (2.8, 0.9, 1.8, 0.12), M_ @ Mt(0, 0.45, 0), (122, 84, 52), 0.5, owner=owner)
    sc.add("box", (2.5, 0.1, 1.5, 0.04), M_ @ Mt(0, 0.86, 0), (40, 96, 56), 0.2, owner=owner, mat=w8.MAT_MATTE)
    Mp = M_ @ Mt(0, 1.45, 0.1) @ Mx(-14)
    sc.add("box", (2.4, 0.8, 0.12, 0.04), Mp, BRASS, 0.9, owner=owner)
    w8.tex_quad(sc, Mp, 2.3, 0.72, w8.plate_tex("ROSE " + DOT + " 80"), z=0.065, owner=owner)


def calendar(sc, M_, n, tear=None, owner="env"):
    """Tiko's countdown block (front = +z): a wooden stand, the sheet n; tear 0..1 flips the sheet n+1 up and away."""
    sc.add("box", (2.4, 0.3, 1.2, 0.06), M_ @ Mt(0, 0.15, 0), (150, 104, 64), 0.5, owner=owner)
    sc.add("box", (2.2, 2.6, 0.3, 0.04), M_ @ Mt(0, 1.6, -0.2) @ Mx(-8), (240, 238, 232), 0.3, owner=owner, mat=w8.MAT_MATTE)
    Mf = M_ @ Mt(0, 1.6, -0.2) @ Mx(-8)
    w8.tex_quad(sc, Mf, 2.0, 2.3, w8.countdown_tex(n), z=0.16, owner=owner)
    if tear is not None and tear < 1.0:                                   # the old sheet n+1 curls up over the top and flies off
        a = 200 * ss(0.0, 0.6, tear)
        Mt_ = Mf @ Mt(0, 1.15, 0.18) @ Mt(-3.0 * ss(0.4, 1.0, tear), 2.4 * ss(0.4, 1.0, tear), 0) @ Mx(-a) @ Mt(0, -1.15, 0)
        w8.tex_quad(sc, Mt_, 2.0, 2.3, w8.countdown_tex(n + 1), z=0.02, owner="fx")


def coin_jar(sc, M_, owner="env"):
    """A jam jar of coins with a paper tag $14.60 (front = +z)."""
    sc.add("cyl", (1.0, 1.0, 2.2, 20), M_ @ Mt(0, 1.1, 0), (196, 220, 230), 0.95, owner=owner, mat=w8.MAT_GLASS, shadow=False)
    sc.add("cyl", (1.06, 1.06, 0.4, 20), M_ @ Mt(0, 2.35, 0), (200, 60, 50), 0.6, owner=owner)
    r = np.random.default_rng(14)
    for i in range(26):
        a, d = r.uniform(0, 2 * math.pi), r.uniform(0.0, 0.7)
        y = 0.2 + 0.12 * (i // 4)
        col = (226, 186, 80) if i % 3 else (200, 202, 208)
        sc.add("cyl", (0.26, 0.26, 0.07, 12), M_ @ Mt(d * math.cos(a), y, d * math.sin(a)) @ Mx(r.uniform(-25, 25)), col, 0.95,
               owner=owner, shadow=False)
    w8.tex_quad(sc, M_ @ Mt(0, 1.0, 1.02), 1.5, 0.9, w8.note_tex(("$14.60",), 500, 300, ink=(30, 30, 34), lined=False, size=0.42,
                                                                 bg=(248, 244, 226)), owner=owner)


def P_pencil(sc, M_, owner="env"):
    """A plain yellow pencil (never purple: that ink is Grandma's), pink eraser up; a bit oversized so it reads."""
    sc.add("cyl", (0.17, 0.17, 3.0, 6), M_ @ Mt(0, 0.9, 0), (246, 196, 40), 0.6, owner=owner)
    sc.add("cyl", (0.17, 0.03, 0.6, 6), M_ @ Mt(0, -0.9, 0), (236, 206, 160), 0.4, owner=owner)
    sc.add("cyl", (0.18, 0.18, 0.45, 8), M_ @ Mt(0, 2.6, 0), (240, 140, 150), 0.4, owner=owner)


def P_stamp(sc, M_, owner="env"):
    sc.add("cyl", (0.5, 0.5, 0.3, 14), M_ @ Mt(0, 0.15, 0), (40, 40, 44), 0.6, owner=owner)
    sc.add("cyl", (0.18, 0.18, 0.9, 10), M_ @ Mt(0, 0.75, 0), (130, 90, 56), 0.5, owner=owner)
    sc.add("sph", (), M_ @ Mt(0, 1.3, 0) @ Ms(0.34), (130, 90, 56), 0.5, owner=owner)


def open_suitcase(sc, M_, owner="env"):
    """His suitcase lying open (W06): cash bundles and the NEW certificate he never filed."""
    blk = (32, 30, 34)
    sc.add("box", (3.2, 0.9, 2.2, 0.1), M_ @ Mt(0, 0.45, 0), blk, 0.6, owner=owner)
    sc.add("box", (3.0, 0.1, 2.0, 0.04), M_ @ Mt(0, 0.86, 0), (110, 30, 36), 0.3, owner=owner, mat=w8.MAT_MATTE)
    sc.add("box", (3.2, 2.2, 0.25, 0.1), M_ @ Mt(0, 1.0 + 1.1 * math.cos(math.radians(14)), -1.1 - 0.27) @ Mx(-14), blk, 0.6, owner=owner)
    for i in range(3):
        sc.add("box", (0.8, 0.3, 0.5, 0.04), M_ @ Mt(-1.0 + i * 0.5, 1.05, -0.55), (110, 170, 110), 0.4, owner=owner, mat=w8.MAT_MATTE)
    w8.paper(sc, M_ @ Mt(0.5, 0.92, 0.35) @ My(8), 1.5, 2.0, w8.cert_tex("ROBERT", "1947", False), owner=owner)


def held_cert(name, year, overwrite, yaw, tilt=0.0):
    """A certificate held up in a hand, facing yaw (world), tilted back by tilt."""
    def fn(sc, M_, owner):
        Mw = M_ @ My(yaw) @ Mt(0, 1.0, 0.25) @ Mx(90 - tilt)
        w8.paper(sc, Mw, 1.9, 2.5, w8.cert_tex(name, year, overwrite), owner=owner)
    return at_hand(fn)


# ================================================================== K: the brass plate arrives
class K01(w8.Yard):
    """'One evening, Grandma's brass plate arrived.' Dusk at the front door: the postman holds out a small wooden box with
    a brass plate ROSE · 80 standing in it; Grandma in the doorway looks at it."""
    name, dur = "K01", D("K01")
    set_name = "ep8_yard_eve_v1"
    evening = True
    PM = (2.3, -10.6)                    # QC1: the two stood 2.9 apart and overlapped on screen -> 4.8 apart, side by side
    GM = (-2.2, -11.8)
    BOX = (0.3, 5.0, -11.1)

    def t_ins(self):
        return L("K01", "V16", "plate", -0.12)  # cut to the plate insert (ROSE · 80 must be readable, QC1)

    def cast(self, t):
        tb = L("K01", "V16", "brass", -0.1)
        pm = person(POSTMAN, t, [(0.0, "neutral")], *self.PM, yaw_to(*self.PM, *self.GM) + 14,
                    [(0.0, 0.3, dict(ra=58, la=58, rbend=60, lbend=60, rsplay=-14, lsplay=-14, hpitch=6))], 61)
        gm = person(GRANDMA, t, [(0.0, "smile"), (tb, "gasp")], *self.GM, yaw_to(*self.GM, *self.PM) - 14,
                    [(0.0, 0.3, dict(ra=-2, la=-2)), (tb, 0.5, dict(la=40, lbend=100, lsplay=-20, hpitch=14))], 62, "grandma")
        return [pm, gm]

    def more(self, sc, t):
        plate_box(sc, Mt(*self.BOX) @ My(-6.0))

    def camera(self, t):
        ti = self.t_ins()
        if t < ti:
            k = ss(0.0, ti, t)
            return _cam([lerp(-0.6, -0.2, k), lerp(9.2, 9.0, k), lerp(2.6, 1.6, k)], [0.0, 7.0, -11.4], 44, 0.003)
        k = ss(ti, self.dur, t)
        bx, by, bz = self.BOX
        return _cam([bx + lerp(-0.6, -0.3, k), by + 2.6, bz + lerp(5.6, 4.8, k)], [bx, by + 1.3, bz], 36, 0.002)


class K02(w8.Kitchen):
    """'Sunday, midnight, next to Grandpa.' The kitchen table at night: the town's card (SUNDAY · MIDNIGHT · NEXT TO
    HENRY), the box with the plate, Tiko's countdown block at 7."""
    name, dur = "K02", D("K02")
    set_name = "ep8_kitchen_n_v1"
    night = True

    def cast(self, t):
        return []

    def more(self, sc, t):
        top = w8.TBL["top"] + 0.05
        w8.paper(sc, Mt(0.0, top, 1.4) @ My(-4), 3.9, 2.45, w8.card_tex())
        plate_box(sc, Mt(1.1, top, -1.1) @ My(-8))
        calendar(sc, Mt(-1.1, top, -2.8) @ My(10), 7)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([0.1, lerp(14.4, 13.6, k), lerp(8.6, 7.8, k)], [0.0, w8.TBL["top"] + 0.4, 0.4], 46, 0.002)


class K03(w8.Yard):
    """'I had seven days.' Close on Tiko at dusk; behind him (soft) Papa polishes a new wooden bench on the lawn."""
    name, dur = "K03", D("K03")
    set_name = "ep8_yard_eve_v1"
    evening = True
    TK = (-3.0, 4.0)

    def cast(self, t):
        ts = L("K03", "V17", "seven", -0.1)
        tk = person(TIKO, t, [(0.0, "sad"), (ts, "determined")], *self.TK, 16.0, [(0.0, 0.3, dict(ra=-3, la=-3, hpitch=4))], 63, "tiko")
        rub = math.sin(t * 2 * math.pi * 1.6)
        p = stand(t, act([(0.0, 0.3, dict(ra=70, rbend=30, la=40, lbend=50, body_lean=26, hpitch=24))], 4.0, 64, persona="adult"),
                  [(0.0, "neutral")], x=3.4, z=-6.8, yaw=-140.0)
        p["ra"] = 64 + 10 * rub
        p["rsplay"] = -6 + 14 * rub
        return [tk, (DAD, p)]

    def more(self, sc, t):
        w8.bench(sc, 1.2, -9.2, 0.0, L=7.0, wood=(196, 144, 92))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        x, z = self.TK
        return _cam([x - 1.8, 9.0, z + lerp(10.8, 10.0, k)], [x + 2.2, 8.2, z - 4.0], 40, 0.003)


# ================================================================== E: the countdown
class E01(w8.Kitchen):
    """'Six days left,' - the countdown block: sheet 7 flips up and away, 6."""
    name, dur = "E01", D("E01")

    def cast(self, t):
        return []

    def more(self, sc, t):
        calendar(sc, Mt(0.0, w8.TBL["top"] + 0.05, 0.0), 6, tear=ss(0.06, 0.5, t) if t < 0.5 else 1.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        top = w8.TBL["top"]
        return _cam([0.3, top + lerp(2.6, 2.4, k), lerp(7.6, 6.6, k)], [0.0, top + 1.7, 0.0], 40, 0.002)


TIKO_G = (0.6, 14.2)                       # Tiko outside the villa gate (E02-E04)


class E02(w8.Villa):
    """'I offered the richest man in town' - low behind Tiko at the gate; up on the balcony the old man leans on his cane."""
    name, dur = "E02", D("E02")

    def gate_open(self, t):
        return -0.3

    def cast(self, t):
        tk = person(TIKO, t, [(0.0, "determined")], *TIKO_G, 180.0, [(0.0, 0.3, dict(ra=20, la=20, rbend=60, lbend=60, hpitch=-16))],
                    65, "tiko")
        rm = stand(t, act([(0.0, 0.3, dict(ra=30, rbend=50, la=24, lbend=70, hpitch=12))], 4.0, 66, persona="grandma"), [(0.0, "smug")],
                   x=0.0, z=w8.BALC["z1"] - 2.6, y=w8.BALC["y"], yaw=0.0)
        rm["hold_r"] = core.holding(w8.P_cane, (0, 0, 0.3), length=6.0)
        return [tk, (RICH, rm)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(3.6, 3.0, k), lerp(12.6, 13.2, k), lerp(32.0, 30.0, k)], [0.0, lerp(15.0, 15.6, k), -40.0], 34, 0.003)


class E03(w8.Villa):
    """'fourteen dollars sixty for younger papers.' Close in front of the gate: Tiko holds up his jar of coins, a tag
    $14.60 on it; determined."""
    name, dur = "E03", D("E03")

    def gate_open(self, t):
        return -0.3

    def cast(self, t):
        up = ss(0.0, 0.5, t)
        g = act([(0.0, 0.3, dict(ra=78, la=78, rbend=40, lbend=40, rsplay=-18, lsplay=-18, hpitch=-6))], 4.0, 67, persona="tiko")
        p = stand(t, g, [(0.0, "determined"), (L("E03", "V18", "younger", -0.1), "smile")], x=TIKO_G[0], z=TIKO_G[1], yaw=180.0)
        p["ra"] = lerp(50.0, 80.0, up)
        p["la"] = lerp(50.0, 80.0, up)
        return [(TIKO, p)]

    def more(self, sc, t):
        up = ss(0.0, 0.5, t)
        coin_jar(sc, Mt(TIKO_G[0], lerp(4.6, 5.6, up), TIKO_G[1] - 1.7) @ My(100.0))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(6.6, 6.0, k), lerp(9.0, 8.8, k), lerp(10.6, 11.0, k)], [TIKO_G[0] - 0.7, 7.8, TIKO_G[1] - 1.0], 50, 0.002)   # QC1: Tiko off the left edge


class E04(w8.Villa):
    """'He laughed, "Ten thousand, kid, every year."' Up on the balcony he laughs; on 'every year' the gate swings shut
    in front of Tiko (seen from inside the courtyard)."""
    name, dur = "E04", D("E04")
    CUT = L("E04", "V19", "every", -0.12)

    def gate_open(self, t):
        return -0.3 * (1 - ss(self.CUT + 0.05, self.CUT + 0.45, t))

    def cast(self, t):
        rm = stand(t, act([(0.0, 0.3, dict(ra=30, rbend=50, la=60, lbend=90, lsplay=10)), (0.3, 0.4, dict(hpitch=-14, body_lean=-6)),
                           (0.9, 0.4, dict(la=40, lbend=40, lsplay=30, hpitch=4))], 4.0, 68, persona="grandma"),
                   [(0.0, "grin"), (0.25, "laugh"), (0.95, "smug")], x=0.0, z=w8.BALC["z1"] - 2.6, y=w8.BALC["y"], yaw=0.0)
        rm["hold_r"] = core.holding(w8.P_cane, (0, 0, 0.3), length=6.0)
        tk = person(TIKO, t, [(0.0, "determined"), (self.CUT + 0.3, "sad")], *TIKO_G, 180.0,
                    [(0.0, 0.3, dict(ra=40, la=40, rbend=50, lbend=50, hpitch=-14)), (self.CUT + 0.2, 0.4, dict(ra=-2, la=-2, hpitch=6))],
                    65, "tiko")
        tk[1]["hold_r"] = at_hand(lambda sc, M_, owner: coin_jar(sc, M_ @ Mt(0, -2.3, 0) @ My(180.0), owner))
        return [tk, (RICH, rm)]


    def camera(self, t):
        if t < self.CUT:
            k = ss(0.0, self.CUT, t)
            return _cam([lerp(3.2, 2.8, k), lerp(12.6, 13.0, k), lerp(-23.5, -25.0, k)], [0.0, 18.4, w8.BALC["z1"] - 2.6], 40, 0.003)
        k = ss(self.CUT, self.dur, t)
        return _cam([0.8, 7.6, lerp(1.0, 2.0, k)], [TIKO_G[0], 7.8, TIKO_G[1]], 44, 0.003)


class _Count2(w8.Kitchen):
    """E05 first beat: the countdown block at 2 (night)."""
    name = "E05a"
    set_name = "ep8_kitchen_n_v1"
    night = True

    def __init__(self, dur):
        super().__init__()
        self.dur = dur

    def cast(self, t):
        return []

    def more(self, sc, t):
        calendar(sc, Mt(0.0, w8.TBL["top"] + 0.05, 0.0), 2, tear=ss(0.0, 0.4, t) if t < 0.4 else 1.0)

    def camera(self, t):
        top = w8.TBL["top"]
        return _cam([0.3, top + 2.5, lerp(7.0, 6.4, ss(0.0, self.dur, t))], [0.0, top + 1.7, 0.0], 40, 0.002)


class E05(w8.Hall):
    """'Two days left, on his birthday, I followed his limo to town hall.' Countdown 2, then town hall at night: the black
    limo at the steps, he walks in with his suitcase; Tiko slips along the lamps after him."""
    name, dur = "E05", D("E05")
    clock = (23, 38)
    CUT = L("E05", "V20", "on", -0.06)
    _w = {}

    def walker(self, key, pts, t0, speed):
        if key not in E05._w:
            E05._w[key] = core.Walker(pts, t0=t0, speed=speed)
        return E05._w[key]

    def frame(self, t):
        if t < self.CUT:
            return E05a.frame(t)
        return super().frame(t)

    def cast(self, t):
        u = t - self.CUT
        wr = self.walker("rich", [(5.0, 9.0), (2.0, 2.0), (0.0, -6.0)], 0.0, 2.6)
        pr = w7walk(wr, u, "smug")
        pr["y"] = pr.get("y", 0.0) + w8.w7.WY
        pr["hold_l"] = core.holding(lambda sc, M_, owner: w8.P_suitcase(sc, M_ @ Mt(0, -2.4, 0) @ My(90), owner), (0, 0, 0))
        wt = self.walker("tiko", [(-16.0, 16.0), (-10.0, 11.0), (-6.0, 7.0)], 0.3, 3.6)
        pt = w7walk(wt, u, "serious")
        pt["y"] = pt.get("y", 0.0) + w8.w7.WY
        return [(RICH, pr), (TIKO, pt)]

    def more8(self, sc, t):
        w8.limo(sc, 10.0, 13.6)

    def camera(self, t):
        k = ss(self.CUT, self.dur, t)
        return _cam([lerp(-17.0, -15.0, k), lerp(7.0, 8.0, k), lerp(39.0, 35.0, k)], [lerp(-5.4, -4.4, k), 11.6, -4.0], 52, 0.003)


E05a = _Count2(E05.CUT)


# ================================================================== the archive: the plan, the drawer, the twist
TK_A = (-14.4, -35.0)                     # Tiko beside Grandma's drawer (the drawer is to his right)
RM_A = (-10.6, -33.0)                     # the richest man in the aisle (where his tree will stand)
CL_A = (-12.4, -28.2)                     # the night clerk with the flashlight (behind the two of them)
CL_W7 = (-5.4, -30.0)                     # ... where he stands when the tree comes (W07)
DR = w8.drawer_pos(*w8.ROSE_DR)           # front centre of the ROSE drawer (faces +x)


def tiko_light(p, i=2.0):
    """Tiko's own flashlight: a warm point light just in front of the lens."""
    return w8.flashlight_pt(p, i)


class E06(w8.Archive):
    """'My plan: one pencil, one number.' Dark archive: Tiko with his flashlight; on 'pencil' he holds up a yellow pencil."""
    name, dur = "E06", D("E06")

    def extra_points(self, t):
        return [tiko_light((-12.9, 8.0, -29.8), 2.2)]

    def cast(self, t):
        tp = L("E06", "V21", "pencil", -0.15)
        g = act([(0.0, 0.3, dict(la=60, lbend=40, lsplay=-10, ra=10, rbend=30)), (tp, 0.35, dict(ra=60, rbend=100, rsplay=22, hpitch=-4))],
                4.0, 71, persona="tiko")
        p = stand(t, g, [(0.0, "serious"), (tp + 0.1, "determined")], x=-12.4, z=-27.6, yaw=200.0)
        p["hold_l"] = core.holding(w8.P_flashlight, (0, 0, 0.2))
        p["hold_r"] = core.holding(P_pencil, (0, 0.0, 0.2))
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-9.0, -9.4, k), 9.4, lerp(-37.6, -36.6, k)], [-12.4, 8.0, -27.6], 42, 0.003)


class D01(w8.Archive):
    """'Eight minutes to midnight, I found Grandma's drawer.' The big wall clock at 11:52; cut: his flashlight finds the
    drawer ROSE, he pulls it open."""
    name, dur = "D01", D("D01")
    CUT = L("D01", "V22", "I", -0.08)

    def extra_points(self, t):
        if t < self.CUT:
            return []
        return [tiko_light((DR[0] + 3.0, DR[1] + 0.4, DR[2] + 0.6), 2.4)]

    def cast(self, t):
        if t < self.CUT:
            return []
        u = t - self.CUT
        g = act([(0.0, 0.3, dict(la=70, lbend=30, lsplay=-6, ra=20, rbend=40)), (0.4, 0.4, dict(ra=72, rbend=20, rsplay=4))], 4.0, 72,
                persona="tiko")
        p = stand(u, g, [(0.0, "serious"), (0.9, "gasp")], x=TK_A[0], z=TK_A[1], yaw=-90.0)
        p["hold_l"] = core.holding(w8.P_flashlight, (0, 0, 0.2))
        return [(TIKO, p)]

    def more(self, sc, t):
        w8.clock_at(sc, 23, 52)
        w8.rose_drawer(sc, 0.7 * ss(self.CUT + 0.75, self.CUT + 1.35, t) if t >= self.CUT else 0.0)

    def camera(self, t):
        if t < self.CUT:
            k = ss(0.0, self.CUT, t)
            return _cam([0.6, lerp(23.0, 24.0, k), lerp(-54.0, -57.0, k)], [w8.AR_CLOCK[0], w8.AR_CLOCK[1], w8.AR["z0"]], 44, 0.003)
        k = ss(self.CUT, self.dur, t)
        return _cam([lerp(-9.6, -10.2, k), 10.4, lerp(-45.6, -45.0, k)], [DR[0] + 2.0, DR[1] - 0.2, DR[2] + 0.6], 44, 0.003)


class D02(w8.Archive):
    """'Then I noticed the ink. One number was already purple.' Top-down into the drawer: ROSE, BORN 194_ - the last digit
    is a purple 6 written over a black 2. The camera pushes in on 'purple'."""
    name, dur = "D02", D("D02")

    def extra_points(self, t):
        return [tiko_light((DR[0] + 2.4, DR[1] + 3.6, DR[2]), 2.6)]

    def cast(self, t):
        return []

    def more(self, sc, t):
        w8.rose_drawer(sc, 0.7)

    def camera(self, t):
        k = ss(0.6, self.dur, t)
        kp = ss(L("D02", "V23", "purple", -0.5), self.dur, t)
        cx = DR[0] + 3.2 * 0.7 - 1.2                                     # the certificate centre
        return _cam([cx + lerp(2.6, 2.0, k), DR[1] + lerp(6.0, 5.0, k) - 1.4 * kp, DR[2] + 0.1],
                    [cx + 0.25 * kp, DR[1] - 0.6, DR[2] + 0.3 * kp], lerp(46, 42, kp), 0.002)


def tiko_cert(t, face, x=TK_A[0], z=TK_A[1], yaw=90.0, keys=None, seed=73, hold=True):
    g = act(keys or [(0.0, 0.3, dict(ra=46, la=46, rbend=60, lbend=60, rsplay=-12, lsplay=-12, hpitch=10))], 4.0, seed, persona="tiko")
    p = stand(t, g, face, x=x, z=z, yaw=yaw)
    if hold:
        p["hold_r"] = held_cert("ROSE", "1942", True, yaw + 180.0, tilt=-30.0)
    return p


class W01(w8.Archive):
    """'Grandma wasn't turning eighty. She was turning eighty-four.' Tiko turns with her certificate in his hands, the
    light goes cold on 'eighty-four'."""
    name, dur = "W01", D("W01")
    T_COLD = L("W01", "V24", "eighty-four", -0.2)

    @property
    def light(self):
        t = getattr(self, "_t", 0.0)
        k = ss(self.T_COLD, self.T_COLD + 0.5, t)
        warm = tiko_light((TK_A[0] + 2.6, 8.0, TK_A[1] - 0.4), 2.2 * (1 - 0.8 * k))
        cold = ((TK_A[0] + 3.0, 12.0, TK_A[1] + 2.0), (0.45, 0.65, 1.0), 3.2 * k, 26.0)
        return w8.with_points(w8.L_ARCH, [w8.DESK_LAMP] + w8.MOON_PTS + [warm, cold])

    def cast(self, t):
        return [(TIKO, tiko_cert(t, [(0.0, "confused"), (self.T_COLD, "shock")]))]

    def more(self, sc, t):
        w8.rose_drawer(sc, 0.7, show_cert=False)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([TK_A[0] + lerp(7.4, 6.2, k), lerp(9.2, 9.0, k), TK_A[1] + 0.6], [TK_A[0], 8.4, TK_A[1]], 42, 0.003)

    def overlays(self, img, t, info):
        return cold_grade(img, 0.4 * ss(self.T_COLD, self.T_COLD + 0.5, t))


def cold_grade(img, k):
    """The moment the light goes cold: blue up, red down (BGR)."""
    if k <= 0:
        return img
    x = img.astype(np.float32)
    x = x * (1 - k) + x * np.array([1.18, 1.0, 0.72], np.float32) * k
    return np.clip(x, 0, 255).astype(np.uint8)


class _Drawing(w8.Kitchen):
    """W02 second beat: the memory - his drawing on the fridge (DON'T BE A TREE TILL I'M 10), warm and faded."""
    name = "W02b"

    def __init__(self, dur):
        super().__init__()
        self.dur = dur

    def cast(self, t):
        return []

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        P = w8.DRAW_P
        return _cam([P[0] - lerp(12.0, 10.4, k), P[1] + lerp(1.0, 1.4, k), P[2]], [P[0], P[1] + lerp(0.8, 1.2, k), P[2]], 40, 0.002)

    def overlays(self, img, t, info):
        return flashback(img, t, self.dur)


class W02(w8.Archive):
    """(pause) 'She changed it right after my drawing.' Tiko stares at the paper (the pause); then the memory of his drawing."""
    name, dur = "W02", D("W02")
    CUT = L("W02", "V25", "She", -0.04)

    def frame(self, t):
        if t >= self.CUT:
            return W02b.frame(t - self.CUT)
        return super().frame(t)

    @property
    def light(self):
        cold = ((TK_A[0] + 3.0, 12.0, TK_A[1] + 2.0), (0.5, 0.7, 1.0), 2.4, 26.0)
        return w8.with_points(w8.L_ARCH, [w8.DESK_LAMP] + w8.MOON_PTS + [tiko_light((TK_A[0] + 2.6, 8.0, TK_A[1] - 0.4), 0.9), cold])

    def cast(self, t):
        return [(TIKO, tiko_cert(t, [(0.0, "sad")], keys=[(0.0, 0.3, dict(ra=40, la=40, rbend=64, lbend=64, rsplay=-12, lsplay=-12,
                                                                                hpitch=18))]))]

    def more(self, sc, t):
        w8.rose_drawer(sc, 0.7, show_cert=False)

    def camera(self, t):
        k = ss(0.0, self.CUT, t)
        return _cam([TK_A[0] + lerp(6.8, 6.2, k), lerp(9.0, 8.8, k), TK_A[1] + lerp(1.4, 1.0, k)], [TK_A[0], 8.2, TK_A[1]], 42, 0.003)

    def overlays(self, img, t, info):
        return cold_grade(img, 0.4)


W02b = _Drawing(W02.dur - W02.CUT)


class W03(w8.Archive):
    """'Click, he caught me and snatched her papers.' A flashlight clicks on: the clerk's beam hits Tiko; the richest man
    steps in and snatches the certificate out of Tiko's hands."""
    name, dur = "W03", D("W03")
    T_SNATCH = L("W03", "V26", "snatched", -0.05)

    @property
    def light(self):
        t = getattr(self, "_t", 0.0)
        on = ss(0.0, 0.08, t)
        beam = ((TK_A[0] + 3.6, 9.6, TK_A[1] + 3.0), (1.0, 0.96, 0.86), 4.0 * on, 24.0)
        return w8.with_points(w8.L_ARCH, [w8.DESK_LAMP] + w8.MOON_PTS + [beam])

    def cast(self, t):
        k = ss(self.T_SNATCH - 0.25, self.T_SNATCH + 0.1, t)
        tk = tiko_cert(t, [(0.0, "scared"), (self.T_SNATCH + 0.1, "shock")], yaw=95.0, hold=k < 0.6,
                       keys=[(0.0, 0.3, dict(ra=46, la=46, rbend=60, lbend=60, rsplay=-12, lsplay=-12)),
                             (0.05, 0.25, dict(la=80, lbend=120, lsplay=-30, hpitch=-6))])
        rx, rz = RM_A
        rm = stand(t, act([(0.0, 0.3, dict(ra=20, rbend=40, la=10)), (self.T_SNATCH - 0.3, 0.3, dict(ra=78, rbend=10, rsplay=-6)),
                           (self.T_SNATCH + 0.15, 0.35, dict(ra=100, rbend=60, rsplay=-10))], 4.0, 74, persona="grandma"),
                   [(0.0, "serious"), (self.T_SNATCH + 0.2, "smug")], x=rx, z=rz, yaw=yaw_to(rx, rz, *TK_A) - 35.0)
        if k >= 0.6:
            rm["hold_r"] = held_cert("ROSE", "1942", True, yaw_to(rx, rz, *TK_A) - 35.0, tilt=10.0)
        cl = person(CLERK, t, [(0.0, "serious")], *CL_A, yaw_to(*CL_A, *TK_A), [(0.0, 0.3, dict(ra=80, rbend=10, rsplay=-4))], 75)
        cl[1]["hold_r"] = core.holding(w8.P_flashlight, (0, 0, 0.2))
        return [(TIKO, tk), (RICH, rm), cl]

    def more(self, sc, t):
        w8.rose_drawer(sc, 0.7, show_cert=False)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-7.2, -7.8, k), 10.6, lerp(-44.0, -43.2, k)], [-12.2, 8.8, -34.0], 46, 0.003)


class W04(w8.Archive):
    """'"She's just like me. I'll report her."' Low from Tiko's height: he grins and holds her certificate up."""
    name, dur = "W04", D("W04")

    @property
    def light(self):
        beam = ((RM_A[0] + 2.0, 12.0, RM_A[1] + 3.0), (1.0, 0.94, 0.84), 2.4, 22.0)
        return w8.with_points(w8.L_ARCH, [w8.DESK_LAMP] + w8.MOON_PTS + [beam])

    def cast(self, t):
        rx, rz = RM_A
        yw = yaw_to(rx, rz, *TK_A) + 10.0
        rm = stand(t, act([(0.0, 0.3, dict(ra=120, rbend=40, rsplay=26, la=20, lbend=40, hpitch=4)), (0.9, 0.4, dict(hroll=6))], 4.0, 76,
                          persona="grandma"),
                   [(0.0, "smug"), (L("W04", "V27", "report", -0.1), "villain")], x=rx, z=rz, yaw=yw)
        rm["hold_r"] = held_cert("ROSE", "1942", True, yw, tilt=-10.0)
        return [(RICH, rm)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        rx, rz = RM_A
        return _cam([TK_A[0] - 1.2, lerp(6.0, 5.8, k), TK_A[1] - lerp(3.6, 3.2, k)], [rx - 1.0, lerp(7.9, 8.1, k), rz - 0.6], 46, 0.003)


class W05(w8.Archive):
    """'I pointed at the clock. He didn't look.' Behind them down the aisle: the wall clock at 11:59; Tiko points at it,
    the old man waves him off without turning."""
    name, dur = "W05", D("W05")

    def cast(self, t):
        tp = L("W05", "V28", "pointed", 0.0)
        tk = person(TIKO, t, [(0.0, "scared")], *TK_A, 180.0, [(0.0, 0.3, dict(ra=10, la=10)), (tp, 0.55, dict(ra=150, rbend=0, rsplay=6))],
                    77, "tiko")
        rx, rz = RM_A
        yw = yaw_to(rx, rz, *TK_A) + 10.0
        rm = stand(t, act([(0.0, 0.3, dict(ra=40, rbend=60, la=10)),
                           (L("W05", "V28", "didn't", -0.2), 0.3, dict(la=70, lbend=60, lsplay=30)),
                           (L("W05", "V28", "look", 0.0), 0.3, dict(la=50, lsplay=-10))], 4.0, 78, persona="grandma"),
                   [(0.0, "smug")], x=rx, z=rz, yaw=yw)
        rm["hold_r"] = held_cert("ROSE", "1942", True, yw, tilt=30.0)
        return [tk, (RICH, rm)]

    def more(self, sc, t):
        w8.clock_at(sc, 23, 59)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-13.4, -13.8, k), lerp(10.0, 10.4, k), lerp(-21.0, -22.6, k)], [-7.6, lerp(13.4, 14.2, k), -73.0], 44, 0.003)


class W06(w8.Archive):
    """'Bong, midnight. He'd forgotten his own papers.' The clock jumps to twelve; cut to the counter: his NEW certificate
    still lies in the open suitcase."""
    name, dur = "W06", D("W06")
    CUT = L("W06", "V29", "He'd", -0.06)

    def cast(self, t):
        return []

    def more(self, sc, t):
        w8.clock_at(sc, 0, 0) if t > 0.06 else w8.clock_at(sc, 23, 59)
        open_suitcase(sc, Mt(5.0, w8.COUNTER["h"] + 0.15, 4.0) @ My(180.0 - 10.0))

    def camera(self, t):
        if t < self.CUT:
            k = ss(0.0, self.CUT, t)
            return _cam([0.4, 24.6, lerp(-58.0, -60.0, k)], [w8.AR_CLOCK[0], w8.AR_CLOCK[1], w8.AR["z0"]], 40, 0.003)
        k = ss(self.CUT, self.dur, t)
        return _cam([lerp(4.6, 4.8, k), lerp(13.4, 12.4, k), lerp(-3.0, -2.0, k)], [5.0, w8.COUNTER["h"] + 0.8, 4.0], 42, 0.002)


class W07(w8.Archive):
    """'Whoosh, a tree, gold cane and all.' Green leaves whirl around him; a gnarled old tree shoots up in the aisle, his
    gold cane on a branch; the clerk drops his flashlight, Tiko looks up."""
    name, dur = "W07", D("W07")
    T_TREE = L("W07", "V30", "tree", -0.3)

    def extra_points(self, t):
        a = 1.0 - ss(1.0, 1.5, t)
        return [((RM_A[0], 8.0, RM_A[1] - 3.0), (0.5, 1.0, 0.6), 3.0 * a, 26.0), ((RM_A[0] + 5.0, 18.0, RM_A[1] - 6.0), (1.0, 0.9, 0.72), 2.2, 34.0)]

    def cast(self, t):
        out = []
        if t < self.T_TREE + 0.1:
            rx, rz = RM_A
            rm = stand(t, act([(0.0, 0.3, dict(ra=40, la=40, rsplay=30, lsplay=30, hpitch=-10))], 4.0, 79, persona="grandma"),
                       [(0.0, "terror")], x=rx, z=rz, yaw=yaw_to(rx, rz, *TK_A))
            out.append((RICH, rm))
        out.append(person(TIKO, t, [(0.0, "shock")], *TK_A, 50.0, [(0.0, 0.3, dict(ra=20, la=20, hpitch=-14))], 80, "tiko"))
        cl = person(CLERK, t, [(0.0, "shock")], *CL_W7, yaw_to(*CL_W7, *RM_A), [(0.0, 0.3, dict(ra=60, la=40, rsplay=20, lsplay=20, hpitch=-10))], 75)
        out.append(cl)
        return out

    def more(self, sc, t):
        rx, rz = RM_A
        w8.leaf_swirl(sc, (rx, 0.0, rz), t, -0.25, dur=1.0, n=80, r0=3.4, h=14.0, seed=7)
        g = ss(self.T_TREE, self.T_TREE + 0.8, t)
        w8.ptree(sc, rx, rz, s=1.2, seed=33, grow=g, item="cane", side=-1, gnarl=1.0, bark=(84, 66, 52), leaf_tint=0.6)
        u = ss(0.5, 0.85, t)                                                # the flashlight falls to the floor
        cx, cz = CL_W7
        w8.P_flashlight(sc, Mt(cx - 1.6, lerp(6.4, 0.3, u ** 2), cz - 1.2) @ My(30) @ Mz(lerp(0, 80, u)), on=True)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-1.6, -1.0, k), lerp(10.0, 11.0, k), lerp(-50.0, -52.0, k)], [-11.8, lerp(10.0, 11.6, k), -33.6], 54, 0.003)

    def overlays(self, img, t, info):
        return w8.swirl_glow(img, info["cam"], t, (RM_A[0], 0.0, RM_A[1]), -0.25, dur=1.0, h=14.0, amt=1.0 - ss(1.0, 1.5, t))


class W08(w8.Archive):
    """'He bought years for himself.' Tiko slides Grandma's certificate back into the drawer ROSE and pushes it shut."""
    name, dur = "W08", D("W08")

    def extra_points(self, t):
        return [tiko_light((DR[0] + 3.0, DR[1] + 0.6, DR[2] + 0.8), 2.2)]

    def cast(self, t):
        g = act([(0.0, 0.3, dict(ra=70, rbend=20, rsplay=4, la=60, lbend=40)), (0.55, 0.3, dict(ra=60, rbend=10))], 4.0, 81, persona="tiko")
        p = stand(t, g, [(0.0, "determined")], x=TK_A[0], z=TK_A[1], yaw=-90.0)
        p["hold_l"] = core.holding(w8.P_flashlight, (0, 0, 0.2))
        return [(TIKO, p)]

    def more(self, sc, t):
        k_in = ss(0.0, 0.45, t)
        o = 0.7 * (1 - ss(0.5, 0.95, t))
        w8.rose_drawer(sc, o, show_cert=False)
        p = DR
        dx = 3.2 * o
        x = lerp(p[0] + dx + 1.2, p[0] + dx - 1.2, k_in)
        w8.paper(sc, Mt(x, p[1] - w8.DR_H / 2 + 0.33 + 0.6 * (1 - k_in), p[2]) @ My(90) @ Mx(-8), 1.9, 2.5, w8.cert_tex("ROSE", "1942", True))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([DR[0] + 0.7, 8.8, lerp(TK_A[1] + 6.4, TK_A[1] + 5.8, k)], [TK_A[0] - 0.4, 7.6, TK_A[1] - 0.4], 46, 0.003)


class W09(w8.Hall):
    """'She borrowed four, for me.' Town hall at night (wide), the clock past twelve: Tiko runs out the door and down the
    steps toward us; the black limo waits for nobody."""
    name, dur = "W09", D("W09")
    clock = (0, 1)
    _w = {}

    def cast(self, t):
        if "tiko" not in W09._w:
            W09._w["tiko"] = core.Walker([(0.0, -8.0), (1.0, 4.0), (-3.0, 20.0)], t0=-0.3, speed=8.5)
        p = w7walk(W09._w["tiko"], t, "determined")
        p["y"] = p.get("y", 0.0) + w8.w7.WY
        return [(TIKO, p)]

    def more8(self, sc, t):
        w8.limo(sc, 10.0, 13.6)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-6.0, -6.6, k), lerp(9.0, 8.4, k), lerp(42.0, 40.0, k)], [lerp(0.0, -1.0, k), lerp(14.0, 12.0, k), -4.0], 50, 0.003)


SHOTS = [K01(), K02(), K03(), E01(), E02(), E03(), E04(), E05(), E06(), D01(), D02(), W01(), W02(), W03(), W04(), W05(), W06(), W07(),
         W08(), W09()]
HIDDEN = [E05a, W02b]
