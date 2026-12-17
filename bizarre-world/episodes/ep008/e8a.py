"""EP008 act A: the hook (Walter at 80 becomes a tree at his midnight party), life under the rule (whispering trees, the
dog, the town limit, the swing), the richest man (112, cake 79, the papers), Tiko and Grandma and her seeds (purple ink,
candles, the drawing, Grandpa's tree). Shot lengths come from t8 (the voice leads)."""
import copy
import math

import numpy as np

import core
import kit
import vfx
import w8
import t8
from w8 import (TIKO, SISTER, GRANDMA, WALTER, WIFE, RICH, CLERK, FRIEND, stand, simple, lerp, ss, _cam, act, Mt, My, Mx, Ms, Mz,
                PURPLE, GOLD, WALTER_P, TABLE, CLOCK_P, HENRY, BENCH, S_WALTER, S_HENRY, SIT_Y)
from h5 import CAST

L, D = t8.L, t8.dur
DOT = "·"


def named(fig, name):
    f = copy.copy(fig)
    f.name = name
    return f


def person(fig, t, faces, x, z, yaw=0.0, keys=None, seed=0, persona="adult", y=0.0, extra=None, t_end=8.0):
    g = act(keys or [(0.0, 0.3, {})], t_end, seed, persona=persona)
    return (fig, stand(t, g, faces, x=x, z=z, yaw=yaw, y=y, extra=extra))


def sitter(fig, t, faces, x, z, yaw=0.0, y=SIT_Y, **kw):
    p = simple(t, faces, x=x, z=z, yaw=yaw, y=y, sit=True)
    p.update(ra=12.0, la=10.0, rbend=30.0, lbend=30.0)
    p.update(kw)
    return (fig, p)


def clapping(p, t, amt=1.0, f=2.4, ph=0.0):
    """Continuous applause: both arms forward, hands meet and part (minifig hands can't touch)."""
    if amt <= 0:
        return p
    s = 0.5 + 0.5 * math.sin(2 * math.pi * f * t + ph)
    for a, v in (("ra", 70 + 10 * s), ("la", 70 + 10 * s), ("rsplay", 2 + 10 * (1 - s)), ("lsplay", 2 + 10 * (1 - s)), ("rbend", 40.0),
                 ("lbend", 40.0)):
        p[a] = lerp(p.get(a, 0.0), v, amt)
    p["rh"] = lerp(p.get("rh", 0.0), -30.0, amt)
    p["lh"] = lerp(p.get("lh", 0.0), 30.0, amt)
    return p


def yaw_to(x, z, tx, tz):
    return math.degrees(math.atan2(tx - x, tz - z))


def flashback(img, t, dur):
    """The flashback look (S02): warm faded colours, soft vignette, a slight glow."""
    import cv2
    x = img.astype(np.float32)
    g = x @ np.array([0.114, 0.587, 0.299], np.float32)
    x = x * 0.55 + g[..., None] * 0.45
    x = x * np.array([0.92, 1.0, 1.08], np.float32) + np.array([6, 10, 18], np.float32)
    x = cv2.GaussianBlur(x, (0, 0), 3.0) * 0.25 + x * 0.75
    H, W_ = x.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W_].astype(np.float32)
    v = 1 - 0.6 * np.clip(((xx - W_ / 2) / (W_ * 0.6)) ** 2 + ((yy - H / 2) / (H * 0.55)) ** 2 - 0.25, 0, 1)
    return np.clip(x * v[..., None], 0, 255).astype(np.uint8)


# ================================================================== B: the hook
WTREE = dict(s=S_WALTER, seed=21, plate="WALTER " + DOT + " 80", side=1, item="branch")
HAT_REST = w8.item_spot(WALTER_P[0], WALTER_P[1], S_WALTER, 1.0)          # where his hat ends up (B03)


def guests(t, claps=1.0):
    """The party guests (each their own figure): the sister claps, two neighbours clap, Grandma and the wife watch."""
    out = []
    p = stand(t, act([(0.0, 0.3, {})], 8.0, 3, persona="kid"), [(0.0, "smile")], x=14.0, z=-13.0, yaw=yaw_to(14, -13, *WALTER_P))
    out.append((SISTER, clapping(p, t, claps, 2.8)))
    for i, (fig, x, z, ph) in enumerate(((CAST["painter"], 18.0, -19.0, 0.7), (CAST["hippie"], -4.0, -24.0, 2.1))):
        p = stand(t, act([(0.0, 0.3, {})], 8.0, 11 + i, persona="adult"), [(0.0, "smile")], x=x, z=z, yaw=yaw_to(x, z, *WALTER_P))
        out.append((named(fig, fig.name + "_g%d" % i), clapping(p, t, claps, 2.2, ph)))
    return out


class B01(w8.Park):
    """Frame 0: the 80 cake in front, Walter behind it inside a rising swirl of leaves (the action already runs).
    The camera cranes up into the midnight party; on 'become' the leaves close over him, on 'tree' a tree shoots up
    where he stood, his brass plate appears; his hat rises with the leaves. Tiko stands still, arms at his sides."""
    name, dur = "B01", D("B01")
    fest, walter = True, None
    T_SW = -0.5
    T_GONE = L("B01", "V01", "become", -0.05)
    T_TREE = L("B01", "V01", "tree", -0.3)

    def grow(self, t):
        return ss(self.T_TREE, self.T_TREE + 1.1, t)

    def cast(self, t):
        out = guests(t)
        if t < self.T_GONE:
            p = stand(t, act([(0.0, 0.3, dict(ra=24, la=26, rbend=40, lbend=40, rsplay=30, lsplay=30)),
                              (0.9, 0.6, dict(ra=40, la=44, rsplay=40, lsplay=40, hpitch=-8))], 4.0, 7, persona="grandma"),
                      [(0.0, "smile"), (0.9, "laugh")], x=WALTER_P[0], z=WALTER_P[1], yaw=0)
            out.append((WALTER, p))
        out.append(person(WIFE, t, [(0.0, "smile"), (self.T_GONE, "sad")], -1.0, -21.0, yaw_to(-1, -21, *WALTER_P),
                          [(0.0, 0.3, dict(la=70, lbend=110, lsplay=-10)), (self.T_GONE, 0.5, dict(la=86, lbend=120))], 5, "grandma"))
        out.append(person(GRANDMA, t, [(0.0, "smile")], -9.0, -12.0, yaw_to(-9, -12, *WALTER_P), None, 6, "grandma"))
        out.append(person(TIKO, t, [(0.0, "serious"), (self.T_TREE, "sad")], -5.0, -11.0, yaw_to(-5, -11, *WALTER_P),
                          [(0.0, 0.3, dict(ra=-2, la=-2, rsplay=4, lsplay=4))], 2, "tiko"))
        return out

    def more(self, sc, t):
        y = w8.table(sc, *TABLE)
        w8.cake(sc, Mt(TABLE[0], y, TABLE[1]), "80", 1.0, t, digit_px=0.3, text_col=(226, 64, 58))
        w8.leaf_swirl(sc, (WALTER_P[0], 0.0, WALTER_P[1]), t, self.T_SW, dur=1.9, n=90, r0=3.6, h=15.0, seed=4)
        g = self.grow(t)
        w8.ptree(sc, *WALTER_P, grow=g, plate_k=ss(0.75, 1.0, g), **dict(WTREE, plate=WTREE["plate"]))
        if t >= self.T_GONE:                                                    # the hat rises with the leaves
            u = ss(self.T_GONE, self.dur + 0.6, t)
            a = 5.0 * u
            P = np.array([WALTER_P[0] + 2.2 * u * math.cos(a), 11.2 + 6.5 * u, WALTER_P[1] + 1.2 + 2.2 * u * math.sin(a)])
            kit.P_hat(sc, Mt(*P) @ My(400 * u) @ Mz(12 * math.sin(a)) @ Ms(0.5), owner="fx")

    def camera(self, t):
        k = ss(0.25, 2.35, t)
        ky = ss(0.15, 2.0, t)
        return _cam([lerp(6.2, 9.0, k), lerp(15.5, 30.0, ky), lerp(-3.0, 34.0, k)], [6.0, lerp(7.6, 11.0, k), lerp(-20.0, -22.0, k)],
                    lerp(48, 50, k), 0.003)

    def overlays(self, img, t, info):
        return w8.swirl_glow(img, info["cam"], t, (WALTER_P[0], 0.0, WALTER_P[1]), self.T_SW, h=15.0, amt=1.0 - ss(self.T_TREE + 0.8,
                                                                                                                      self.dur, t))


class B02(w8.Park):
    """'At midnight. It doesn't hurt.' The park clock at twelve, the camera tilts down to the new tree: Walter's wife has
    her hand on the bark, next to his brass plate. Bong on the first frame."""
    name, dur = "B02", D("B02")
    fest = True
    CUT = L("B02", "V02", "It", -0.08)

    def cast(self, t):
        x, z = 9.4, -20.6
        return [person(WIFE, t, [(0.0, "sad"), (self.CUT + 0.35, "smile")], x, z, yaw_to(x, z, *WALTER_P) + 18.0,
                       [(0.0, 0.3, dict(la=74, lbend=24, lsplay=6, hpitch=8, hy=-14))], 5, "grandma")]

    def camera(self, t):
        if t < self.CUT:
            k = ss(0.0, self.CUT, t)
            return _cam([lerp(-6.0, -5.4, k), 13.0, lerp(-20.0, -21.0, k)], [CLOCK_P[0], 17.0, CLOCK_P[1] + 0.5], 42, 0.003)
        k = ss(self.CUT, self.dur, t)
        return _cam([lerp(-8.0, -7.2, k), 8.5, lerp(-12.5, -13.4, k)], [lerp(6.6, 7.0, k), 6.8, -21.4], 44, 0.003)


class B03(w8.Park):
    """'You keep one thing,' - close on the branch: Walter's hat drops out of the night and lands on it (a small bounce)."""
    name, dur = "B03", D("B03")
    fest, walter = True, None
    T_LAND = 0.42

    def cast(self, t):
        return []

    def more(self, sc, t):
        w8.ptree(sc, *WALTER_P, **WTREE)
        h = 5.0 * (1 - ss(0.0, self.T_LAND, t)) ** 1.6
        h += 0.35 * math.sin(math.pi * ss(self.T_LAND, self.T_LAND + 0.22, t))
        tilt = 25 * (1 - ss(0.0, self.T_LAND, t)) - 8
        kit.P_hat(sc, Mt(HAT_REST[0], HAT_REST[1] + 0.12 + h, HAT_REST[2]) @ Mz(tilt) @ My(60 * (1 - ss(0.0, self.T_LAND, t))) @ Ms(0.5),
                  owner="fx")

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([HAT_REST[0] + lerp(5.0, 4.4, k), HAT_REST[1] + 1.2, HAT_REST[2] + lerp(10.0, 8.6, k)],
                    [HAT_REST[0] - 0.6, HAT_REST[1] + 0.6, HAT_REST[2]], 42, 0.003)


class B04(w8.Park):
    """'but you never come home.' Past the trunk with the hat: the guests walk away along the path; Tiko stops, turns and
    looks back at the tree."""
    name, dur = "B04", D("B04")
    fest = True
    _w = {}

    def walker(self, key, pts, t0, speed, short=False):
        if key not in B04._w:
            B04._w[key] = core.Walker(pts, t0=t0, speed=speed, short=short)
        return B04._w[key]

    def cast(self, t):
        out = []
        for key, fig, pts, t0, sp, short in (("wife", WIFE, [(10.0, -10.0), (22.0, -2.0), (40.0, -1.0)], -0.6, 4.5, False),
                                             ("gma", GRANDMA, [(0.0, -8.0), (14.0, -2.0), (34.0, -2.5)], -0.4, 4.5, False),
                                             ("sis", SISTER, [(3.0, -6.0), (17.0, 0.0), (36.0, 0.5)], -0.4, 4.8, True)):
            w = self.walker(key, pts, t0, sp, short)
            out.append((fig, w7walk(w, t, "sad" if key == "wife" else "neutral")))
        turn = ss(0.25, 0.85, t)
        p = stand(t, act([(0.0, 0.3, dict(ra=-2, la=-2)), (0.6, 0.6, dict(hy=-10, hpitch=4))], 4.0, 9, persona="tiko"),
                  [(0.0, "neutral"), (0.55, "sad")], x=-1.0, z=-4.0, yaw=lerp(70.0, 200.0, turn))
        out.append((TIKO, p))
        return out

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(11.0, 10.2, k), 10.4, lerp(-26.5, -25.6, k)], [lerp(1.0, 0.0, k), 8.8, -4.0], 46, 0.003)


def w7walk(w, t, face):
    return w8.w7.TA.walk_pose(w, t, face=face)


class B05(w8.Park):
    """'Some trees whisper at night. Nobody knows why.' The alley at night after the party: rows of person trees with brass
    plates, lanterns. Grandpa's crown stirs and glitters as if it whispers; Grandma sits small on the bench next to it."""
    name, dur = "B05", D("B05")
    henry_sway = 1.0

    def cast(self, t):
        return [sitter(GRANDMA, t, [(0.0, "smile")], BENCH[0] - 2.8, BENCH[1] + 0.3, 0.0, hy=-25.0)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-12.0, -13.2, k), lerp(9.5, 9.2, k), lerp(6.0, 3.0, k)], [lerp(-24.0, -24.6, k), 10.5, lerp(-24.0, -24.5, k)], 46,
                    0.003)

    def overlays(self, img, t, info):
        top = w8.tree_top(*HENRY, s=S_HENRY)
        return vfx.particles(img, info["cam"], t, n=120, seed=8, life=1.6, emit=vfx.emit_sphere(top + np.array([0, 5.0, 0]), 5.5),
                             vel=(0.3, 0.6, 0.0), turb=0.6, size=0.34, size_end=0.1, cols=((0.0, (190, 255, 235)), (1.0, (90, 220, 160))),
                             alpha=0.95, occlude=True)


# ================================================================== G: life under the rule
class G01(w8.Park):
    """'Dogs here pick their trees very carefully.' Day. A dog sits in front of FRANK · 80, tilts its head at the plate,
    hops back, and sits down happily at the lamppost next to it."""
    name, dur = "G01", D("G01")
    set_name = "ep8_park_day_v1"
    night = False

    def cast(self, t):
        return []

    def dog_state(self, t):
        a = np.array([-51.6, -16.2])
        b = np.array([-45.6, -12.2])
        k = ss(0.95, 1.55, t)
        hop = abs(math.sin(math.pi * 3 * k)) * 0.9 * (k > 0 and k < 1)
        pos = a + (b - a) * k
        yaw = lerp(180.0, 330.0, ss(0.9, 1.6, t))
        return pos, yaw, hop

    def more(self, sc, t):
        pos, yaw, hop = self.dog_state(t)
        tilt = 22.0 * math.sin(math.pi * ss(0.15, 0.85, t))
        back = 1.2 * math.sin(math.pi * ss(0.75, 1.0, t))
        tail = 0.0 if t < 1.5 else 1.0 + 0.6 * math.sin(t * 22)
        Md = Mt(pos[0], hop, pos[1] + back) @ My(yaw)
        kit.P_dog(sc, Md, tail=tail, head_yaw=tilt if t < 1.0 else 0.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-38.5, -39.5, k), 5.2, lerp(0.0, -1.0, k)], [lerp(-50.0, -47.5, k), 4.4, -16.0], 44, 0.003)


class G02(w8.Limit):
    """'Moving away doesn't help. He made it to the sign.' Dusk on the country road: TOWN LIMIT - and right next to the
    sign a tree with a suitcase in its branches (GUS · 80)."""
    name, dur = "G02", D("G02")

    def cast(self, t):
        return []

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(2.0, 20.0, k), lerp(6.0, 8.0, k), lerp(34.0, 22.0, k)], [lerp(10.0, 13.6, k), lerp(8.8, 8.3, k), lerp(-16.0, -17.5, k)],
                    46, 0.003)


SWING = w8.item_spot(*w8.OTTO, s=1.3, side=-1.0)


class G03(w8.Park):
    """'My best friend swings on his grandpa.' Day: a rope swing hangs from OTTO · 80, Tiko's best friend swings high and
    laughs."""
    name, dur = "G03", D("G03")
    set_name = "ep8_park_day_v1"
    night = False
    ROPE = SWING[1] - 2.6

    def theta(self, t):
        return 30.0 * math.sin(2 * math.pi * (t + 0.35) / 2.1)

    def seat(self, t):
        th = math.radians(self.theta(t))
        return np.array([SWING[0] - 0.4 + self.ROPE * math.sin(th), SWING[1] - self.ROPE * math.cos(th), SWING[2]])

    def cast(self, t):
        s = self.seat(t)
        p = simple(t, [(0.0, "laugh")], x=s[0], z=s[2], y=s[1] + 0.15 - 1.55, yaw=90.0, sit=True)
        p.update(ra=150.0, la=150.0, rbend=10.0, lbend=10.0, roll=-self.theta(t) * 0.6)
        return [(FRIEND, p)]

    def more(self, sc, t):
        s = self.seat(t)
        th = self.theta(t)
        for dz in (-1.0, 1.0):
            top = np.array([SWING[0] - 0.4, SWING[1], SWING[2] + dz])
            bot = np.array([s[0], s[1], s[2] + dz])
            sc.add("cyl", (0.08, 0.08, float(np.linalg.norm(top - bot)), 6), Mt(*((top + bot) / 2)) @ Mz(th), (200, 180, 140), 0.4)
        sc.add("box", (2.4, 0.3, 2.6, 0.08), Mt(*s) @ Mz(th), (150, 100, 60), 0.5)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(47.4, 47.0, k), 7.5, lerp(-5.2, -6.6, k)], [48.0, 7.6, -29.0], 46, 0.003)


# ================================================================== R: the richest man
class R01(w8.Villa):
    """'The richest man in town is a hundred and twelve.' Day: up over the gold-tipped gate to the villa; on the balcony a
    very old man in a black suit with a gold cane, round dark glasses, smug."""
    name, dur = "R01", D("R01")

    def cast(self, t):
        bz = w8.BALC["z1"] - 2.6
        p = stand(t, act([(0.0, 0.3, dict(ra=40, rbend=60, rsplay=-6, la=-4, hpitch=-4)),
                          (1.2, 0.6, dict(la=30, lbend=80, lsplay=20, hy=-8))], 5.0, 21, persona="grandma"),
                  [(0.0, "smug"), (1.4, "grin")], x=0.0, z=bz, y=w8.BALC["y"], yaw=0)
        p["hold_r"] = core.holding(w8.P_cane, (0, 0, 0.3), length=6.0)
        return [(RICH, p)]

    def camera(self, t):
        ky = ss(0.0, 1.2, t)
        kz = ss(0.5, self.dur, t)
        return _cam([lerp(2.0, 4.0, kz), lerp(6.0, 23.0, ky), lerp(26.0, -18.0, kz)], [0.0, lerp(16.0, 23.4, ky), -39.0], 46, 0.003)


class R02(w8.Villa):
    """'His cake says seventy-nine.' Evening on the terrace: a three-tier cake with 7 and 9 candles; he leans in and blows
    them out."""
    name, dur = "R02", D("R02")
    set_name = "ep8_villa_eve_v1"
    evening = True
    T_BLOW = 0.75
    CK = (w8.TERRACE[0] - 0.6, w8.TERRACE[1] + 0.2)           # the cake on the table (left)
    RX, RZ = w8.TERRACE[0] + 2.8, w8.TERRACE[1] - 4.2           # he stands behind the table, right of it

    def cast(self, t):
        p = stand(t, act([(0.0, 0.3, dict(ra=20, la=20, rbend=60, lbend=60)), (self.T_BLOW - 0.25, 0.3, dict(body_lean=10, hpitch=8))],
                         4.0, 22, persona="grandma"),
                  [(0.0, "smug"), (self.T_BLOW - 0.2, "gasp"), (self.T_BLOW + 0.4, "grin")], x=self.RX, z=self.RZ,
                  yaw=yaw_to(self.RX, self.RZ, *self.CK) + 10.0)
        return [(RICH, p)]

    def more(self, sc, t):
        y = w8.table(sc, *w8.TERRACE, cloth=(250, 246, 232))
        fl = 1.0 - ss(self.T_BLOW, self.T_BLOW + 0.15, t)
        w8.cake(sc, Mt(self.CK[0], y, self.CK[1]), "79", fl, t, tiers=2, r=2.0, digit_px=0.24, text_col=GOLD,
                body=(74, 46, 36), icing=(52, 32, 26), pearl=GOLD)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([w8.TERRACE[0] + lerp(-1.6, -1.0, k), lerp(12.2, 11.8, k), w8.TERRACE[1] + lerp(15.0, 13.8, k)],
                    [w8.TERRACE[0] + 1.0, 8.8, w8.TERRACE[1] - 1.2], 46, 0.003)


class R03(w8.Archive):
    """'The rule only reads your papers.' Inside the archive under town hall: the camera glides along endless drawers of
    BIRTH RECORDS; the night clerk files a folder."""
    name, dur = "R03", D("R03")

    def cast(self, t):
        return [person(CLERK, t, [(0.0, "neutral")], -15.5, -35.0, -90.0, [(0.0, 0.3, dict(ra=70, rbend=60, la=60, lbend=70))], 3)]

    def more(self, sc, t):
        w8.clock_at(sc, 23, 49)
        w8.rose_drawer(sc, 0.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-6.0, -8.0, k), 14.0, lerp(-6.0, -20.0, k)], [-18.0, lerp(11.0, 10.0, k), lerp(-26.0, -42.0, k)], 50, 0.003)


class R04(w8.Hall):
    """'So every year, minutes before midnight, he buys younger ones.' Town hall at night, the clock at 11:57, his black
    limo at the steps; cut inside to the counter: the suitcase opens ($10,000), the clerk stamps a new certificate."""
    name, dur = "R04", D("R04")
    clock = (23, 57)
    CUT = L("R04", "V09", "he", -0.1)

    def cast(self, t):
        p = stand(t, act([(0.0, 0.3, dict(ra=-4, la=8, lbend=30))], 4.0, 23, persona="grandma"), [(0.0, "smug")], x=-5.0, z=9.8,   # QC1: off the red hydrant
                  y=w8.w7.WY, yaw=-20)
        p["hold_l"] = core.holding(lambda sc, M_, owner: w8.P_suitcase(sc, M_ @ Mt(0, -2.4, 0) @ My(90), owner), (0, 0, 0))
        return [(RICH, p)]

    def more8(self, sc, t):
        w8.limo(sc, 8.0, 13.6)

    def camera(self, t):
        k = ss(0.0, self.CUT, t)
        return _cam([lerp(-9.0, -8.0, k), lerp(5.5, 6.2, k), lerp(34.0, 30.0, k)], [-2.0, lerp(15.0, 16.0, k), -6.0], 50, 0.003)

    def frame(self, t):
        if t >= self.CUT:
            return R04b.frame(t - self.CUT)
        return super().frame(t)


class _Counter(w8.Archive):
    """The archive counter: his suitcase opens on the counter (bundles of cash, a tag $10,000); the clerk's stamp comes down
    on a new certificate."""
    name, dur = "R04b", 2.4

    def __init__(self, dur):
        super().__init__()
        self.dur = dur

    T_OPEN, T_STAMP = 0.2, 1.25

    def cast(self, t):
        stamp = math.sin(math.pi * ss(self.T_STAMP - 0.35, self.T_STAMP + 0.3, t))
        pc = stand(t, act([(0.0, 0.3, dict(ra=55, rbend=50, la=30, lbend=60))], 4.0, 24), [(0.0, "neutral"), (self.T_STAMP, "serious")],
                   x=9.2, z=-0.6, yaw=0)
        pc["ra"] = lerp(70.0, 42.0, stamp)
        pr = stand(t, act([(0.0, 0.3, dict(ra=40, la=40, rbend=50, lbend=50))], 4.0, 25, persona="grandma"), [(0.0, "smug")],
                   x=5.2, z=10.4, yaw=175)
        return [(CLERK, pc), (RICH, pr)]

    def more(self, sc, t):
        w8.clock_at(sc, 23, 57)
        top = w8.COUNTER["h"] + 0.4
        ko = ss(self.T_OPEN, self.T_OPEN + 0.5, t)
        M_ = Mt(5.0, top, 4.2) @ My(180)
        w8.P_suitcase(sc, M_ @ Mx(-90) @ Mt(0, -0.5, 0) if False else M_, "env")
        # the open lid with the cash (bundles) and the tag
        for i in range(3):
            for j in range(2):
                sc.add("box", (0.8, 0.4, 0.5, 0.04), M_ @ Mt(-0.9 + i * 0.9, 2.25 + 0.0 * ko, -0.2 + j * 0.5) @ Mt(0, 0.2 * ko, 0),
                       (110, 170, 110), 0.4, mat=w8.MAT_MATTE)
        w8.paper(sc, Mt(5.0, top + 2.5 + 0.3 * ko, 5.6) @ Mx(70 * ko), 2.2, 1.0, w8.note_tex(("$10,000",), 600, 270, ink=(30, 30, 34),
                                                                                       lined=False, size=0.42, bg=(244, 238, 210)))
        w8.paper(sc, Mt(7.6, top, 3.6) @ My(-8), 1.9, 2.5, w8.cert_tex("ROBERT", "1947", False))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(5.8, 6.0, k), lerp(17.0, 16.4, k), lerp(13.0, 12.6, k)], [6.0, 7.2, 3.4], 50, 0.003)


R04b = _Counter(R04.dur - R04.CUT)


# ================================================================== I: everybody claps - except me
def admirers(t, claps=1.0):
    out = []
    for i, (fig, x, z, ph) in enumerate(((CAST["painter"], 1.0, -15.0, 0.4), (CAST["postman"], 3.6, -12.4, 1.7), (CAST["chef"], 11.8, -14.6, 2.9),
                                         (kit.PASSER1, 13.8, -11.8, 0.9))):
        p = stand(t, act([(0.0, 0.3, {})], 8.0, 31 + i, persona="adult"), [(0.0, "smile")], x=x, z=z, yaw=yaw_to(x, z, *WALTER_P))
        out.append((named(fig, fig.name + "_i%d" % i), clapping(p, t, claps, 2.3, ph)))
    return out


TIKO_I = (8.8, -13.6)                     # Tiko among the clapping neighbours (I01/I02)


def ribbon(sc):
    """A big red bow on Walter's trunk (the honour)."""
    x, z = WALTER_P
    r = 0.95 * S_WALTER + 0.12
    sc.add("cyl", (r + 0.05, r + 0.05, 0.6, 18), Mt(x, 7.4, z), (200, 30, 40), 0.6)
    for sg in (-1, 1):
        sc.add("sph", (), Mt(x + sg * 0.8, 7.5, z + r + 0.2) @ Mz(sg * 30) @ Ms(0.9, 0.5, 0.3), (210, 36, 46), 0.6)
    sc.add("sph", (), Mt(x, 7.45, z + r + 0.25) @ Ms(0.35), (180, 26, 36), 0.6)


CONF_COLS = ((226, 54, 50), (250, 200, 40), (60, 140, 230), (70, 190, 90), (250, 250, 246), (240, 120, 40))   # no purple


def confetti(sc, t, a, b, n=110, seed=5, y0=17.0):
    """Paper confetti (3D, deterministic): flat flakes fall from y0 inside the box a..b (x, z), flutter and spin."""
    r = np.random.default_rng(seed)
    X = r.uniform(a[0], b[0], n)
    Z = r.uniform(a[1], b[1], n)
    ph = r.uniform(0, 1, n)
    sp = r.uniform(2.2, 3.4, n)
    for i in range(n):
        u = (ph[i] + t * sp[i] / y0) % 1.0                              # loops: always some in the air
        y = y0 * (1 - u)
        x = X[i] + 0.6 * math.sin(t * 3.1 + i)
        z = Z[i] + 0.5 * math.cos(t * 2.7 + i * 1.3)
        sc.add("box", (0.34, 0.02, 0.22, 0.0), Mt(x, y, z) @ My(i * 37 + t * 200) @ Mx(40 * math.sin(t * 6 + i)),
               CONF_COLS[i % len(CONF_COLS)], 0.3, owner="fx", shadow=False, mat=w8.MAT_MATTE)


class I01(w8.Park):
    """'Everybody says turning eighty is an honor.' Next day: neighbours clap in front of Walter's tree (a red bow on the
    trunk, confetti). Tiko among them, his arms stay down."""
    name, dur = "I01", D("I01")
    set_name = "ep8_park_day_v1"
    night = False

    def cast(self, t):
        return admirers(t) + [person(TIKO, t, [(0.0, "serious")], TIKO_I[0], TIKO_I[1], yaw_to(*TIKO_I, *WALTER_P),
                                     [(0.0, 0.3, dict(ra=-3, la=-3, rsplay=2, lsplay=2))], 2, "tiko")]

    def more(self, sc, t):
        ribbon(sc)
        confetti(sc, t, (0.0, -24.0), (14.0, -8.0))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(7.8, 7.4, k), 15.0, lerp(3.0, 1.0, k)], [6.6, 9.4, -22.0], 48, 0.003)


class I02(w8.Park):
    """'Except me.' Close on Tiko: arms at his sides, the clapping goes on behind him (soft)."""
    name, dur = "I02", D("I02")
    set_name = "ep8_park_day_v1"
    night = False

    def cast(self, t):
        return admirers(t) + [person(TIKO, t, [(0.0, "sad")], TIKO_I[0], TIKO_I[1], yaw_to(*TIKO_I, *WALTER_P),
                                     [(0.0, 0.3, dict(ra=-4, la=-4, rsplay=0, lsplay=0, hpitch=6))], 2, "tiko")]

    def more(self, sc, t):
        ribbon(sc)
        confetti(sc, t + 1.8, (2.0, -11.5), (16.0, -2.0), n=60)          # only behind him

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        x, z = TIKO_I
        return _cam([x + 0.6, 8.9, z - lerp(10.4, 9.8, k)], [x, 8.1, z], 42, 0.003)


class I03(w8.Yard):
    """'I'm ten, and my favorite person is seventy-nine.' Late afternoon on the porch bench: Tiko and Grandma laugh about
    something, she winks at him."""
    name, dur = "I03", D("I03")
    set_name = "ep8_yard_eve_v1"
    evening = True

    def cast(self, t):
        bx, bz = w8.PORCH_BENCH
        tw = L("I03", "V11", "seventy", -0.1)
        return [sitter(TIKO, t, [(0.0, "laugh"), (tw, "grin")], bx - 1.9, bz + 0.3, 12.0, hy=14.0),
                sitter(GRANDMA, t, [(0.0, "laugh"), (tw, "wink")], bx + 1.9, bz + 0.3, -12.0, hy=-16.0)]

    def camera(self, t):
        bx, bz = w8.PORCH_BENCH
        k = ss(0.0, self.dur, t)
        return _cam([bx + lerp(2.0, 0.6, k), 8.0, bz + lerp(15.5, 13.0, k)], [bx, 6.6, bz], 44, 0.003)


# ================================================================== S: Grandma's seeds
class S01(w8.Kitchen):
    """'Grandma writes everything in purple ink.' Morning, the kitchen table: Tiko's lunchbox, an apple, her note in purple:
    EAT THE APPLE TOO, a heart; her purple pen next to it."""
    name, dur = "S01", D("S01")

    def cast(self, t):
        return []

    def more(self, sc, t):
        top = w8.TBL["top"] + 0.05
        lx, lz = 0.9, -1.6
        sc.add("box", (3.0, 1.0, 2.0, 0.2), Mt(lx, top + 0.5, lz), (60, 130, 200), 0.8)
        sc.add("box", (2.6, 0.1, 1.6, 0.1), Mt(lx, top + 1.0, lz), (40, 90, 150), 0.8)
        sc.add("box", (1.0, 0.3, 1.0, 0.1), Mt(lx + 0.5, top + 1.2, lz), (236, 200, 140), 0.4)
        sc.add("sph", (), Mt(lx - 2.4, top + 0.55, lz + 0.4) @ Ms(0.6), (200, 30, 40), 0.7)
        sc.add("cyl", (0.05, 0.05, 0.4, 6), Mt(lx - 2.4, top + 1.25, lz + 0.4), (90, 60, 30), 0.5)
        sc.add("sph", (), Mt(lx - 2.2, top + 1.35, lz + 0.4) @ Mz(-40) @ Ms(0.24, 0.08, 0.14), (70, 150, 60), 0.5)
        w8.paper(sc, Mt(0.4, top, 1.2) @ My(-6), 2.6, 1.7, w8.note_tex(("EAT THE", "APPLE TOO"), 720, 480, heart=True, size=0.2))
        w8.P_pen(sc, Mt(2.0, top + 0.13, 1.6) @ Mz(90) @ My(70))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(0.6, 0.5, k), lerp(13.4, 12.4, k), lerp(7.6, 6.8, k)], [0.3, w8.TBL["top"] + 0.4, 0.9], 44, 0.002)


class S02(w8.Kitchen):
    """'She blows out her candles before anyone can count.' Flashback (warm, faded): her birthday cake full of small candles,
    the sister starts counting with her finger - Grandma has already blown them all out and grins."""
    name, dur = "S02", D("S02")
    T_BLOW = 0.9

    def cast(self, t):
        g = stand(t, act([(0.0, 0.3, dict(ra=90, rbend=10, rsplay=-10, hpitch=10)), (0.4, 0.15, dict(ra=96)), (0.7, 0.15, dict(ra=88)),
                          (self.T_BLOW + 0.3, 0.4, dict(ra=10, rbend=40, hpitch=0))], 4.0, 41, persona="kid"),
                  [(0.0, "smile"), (self.T_BLOW + 0.25, "shock")], x=-2.6, z=-4.0, yaw=40.0)
        gm = simple(t, [(0.0, "smile"), (self.T_BLOW - 0.3, "gasp"), (self.T_BLOW + 0.35, "grin")], x=w8.SE.CHAIR_GMA[0], z=w8.SE.CHAIR_GMA[1],
                    y=w8.SE.SIT_BASE_Y, yaw=-90.0, sit=True)
        gm.update(ra=30.0, la=30.0, rbend=40.0, lbend=40.0)
        return [(SISTER, g), (GRANDMA, gm)]

    def more(self, sc, t):
        fl = 1.0 - ss(self.T_BLOW, self.T_BLOW + 0.18, t)
        w8.cake(sc, Mt(1.8, w8.TBL["top"] + 0.05, 0.0), None, fl, t, small=30, r=2.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(3.2, 3.6, k), 11.6, lerp(18.6, 17.4, k)], [3.7, 7.6, 0.2], 50, 0.003)   # QC1: her face in frame

    def overlays(self, img, t, info):
        return flashback(img, t, self.dur)


class S03(w8.Kitchen):
    """'My drawing on the fridge says, "Don't be a tree till I'm ten."' Tiko looks at the fridge; the camera pushes in until
    the crayon drawing fills the frame."""
    name, dur = "S03", D("S03")

    def cast(self, t):
        return [person(TIKO, t, [(0.0, "smile")], 4.4, -9.2, 62.0, [(0.0, 0.3, dict(ra=-2, la=4))], 2, "tiko")]

    def camera(self, t):
        k = ss(0.0, self.dur - 0.3, t)
        P = w8.DRAW_P
        return _cam([lerp(-1.0, P[0] - 8.2, k), lerp(9.6, P[1] + 0.1, k), lerp(2.0, P[2], k)], [P[0], P[1] + 0.1, P[2]], lerp(50, 46, k), 0.002)


class S04(w8.Park):
    """'Every night, she visits Grandpa's tree. She says he still talks too much.' Night: Grandma on the bench next to
    HENRY · 80 (his hat in the branches), she raises her thermos cup to him and laughs; his crown rustles back."""
    name, dur = "S04", D("S04")
    henry_sway = 1.0

    def cast(self, t):
        raise_ = ss(0.6, 1.2, t) * (1 - ss(2.6, 3.2, t))
        p = simple(t, [(0.0, "smile"), (L("S04", "V15", "talks", -0.2), "laugh")], x=BENCH[0] - 2.8, z=BENCH[1] + 0.3, y=SIT_Y, yaw=-20.0,
                   sit=True)
        p.update(ra=lerp(20.0, 80.0, raise_), rbend=lerp(40.0, 60.0, raise_), la=14.0, lbend=30.0, hy=-20.0)
        p["hold_r"] = core.holding(w8.P_thermos, (0, -0.3, 0.3))
        return [(GRANDMA, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-11.0, -15.5, k), lerp(9.5, 9.0, k), lerp(-5.0, -6.5, k)], [lerp(-23.0, -24.0, k), 9.0, -23.5], 44, 0.003)

    def overlays(self, img, t, info):
        top = w8.tree_top(*HENRY, s=S_HENRY)
        return vfx.particles(img, info["cam"], t, n=60, seed=9, life=1.6, emit=vfx.emit_sphere(top + np.array([0, 4.5, 0]), 4.2),
                             vel=(0.2, 0.5, 0.0), turb=0.6, size=0.2, size_end=0.08, cols=((0.0, (170, 255, 230)), (1.0, (90, 210, 150))),
                             alpha=0.7 * ss(1.4, 2.0, t), occlude=True)


SHOTS = [B01(), B02(), B03(), B04(), B05(), G01(), G02(), G03(), R01(), R02(), R03(), R04(), I01(), I02(), I03(), S01(), S02(), S03(), S04()]
HIDDEN = [R04b]
