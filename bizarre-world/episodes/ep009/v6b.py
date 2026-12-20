"""EP009 V6 act 2 - home and Bill (17.18-35.33 s).

K1 17.18-19.74 "Today's my birthday. Dad's never missed one."   kitchen, banner; Dad crowns Tiko with a party hat
K2 19.74-22.03 "He sings off-key. I pretend to hate it."       Dad sings (sour notes), Tiko holds his ears - and smiles
B1 22.03-23.78 "Then billionaire Bill bought him."              Bill in the door, slaps cash on Dad's tag: SOLD, Dad is led off
B2 23.78-24.95 "Dinner's at six."                               Tiko alone with his hat; the clock says 4, the note says 6
P1 24.95-27.83 "Bill's never paid full price for anything, except people."  Bill at his villa clipping a coupon; his
                three SOLD butlers behind him (the pan lands on them on "except people")
P2 27.83-30.98 "I told him, 'I'm a hundred percent off.' 'A freebie!'"  Tiko points at his $0, the 100% OFF sticker slaps on,
                Bill's money eyes + manga lines, he grabs: SOLD
P3 30.98-35.33 "He handed me his card. 'Buy bargains. You two, never let me pay full price.'"  the gold card; the order to
                both - Tiko and Dad side by side; Tiko's sly look (he has a plan)"""
import math
import os
import sys

import numpy as np

_EP8 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ep008")
for _d in (_EP8, os.path.join(os.path.dirname(_EP8), "ep007")):
    if _d not in sys.path:
        sys.path.append(_d)
import w8   # noqa: E402
import w7   # noqa: E402
import kit   # noqa: E402
import life2   # noqa: E402
import w9   # noqa: E402
from v6base import *   # noqa: F401,F403,E402
from v6base import TIKO, BILL, DAD, BUTLER, Mt, My, Mx, Mz, Ms, ss, lerp   # noqa: E402
from r3d2 import MAT_EMIT   # noqa: E402

FY = 0.0                       # kitchen floor
TB = w8.TBL
DAD_TAG, BILL_TAG = "$80", "$9,999,999,999"


def party_hat(sc, info, who="tiko", t=0.0, t_on=-1.0, giver=None):
    """Party hat on `who`'s head from t_on. With `giver` it is IN the giver's hand before that and is put on
    (hand -> head over the last 0.2 s) - it never appears out of nowhere."""
    if who not in info:
        return
    B = kit.top_mount(sc, who, info[who][0]["Hm"], ring=1.25) @ Mt(0, -0.12, 0) @ Mz(7.0)   # 21.12.: wider ring sits AROUND the dome, slight tilt
    if t < t_on:
        if giver is None or giver not in info:
            return
        hp = np.asarray(info[giver][0]["hand_r"], float) + np.array([0, 0.35, 0])
        tr = t_on - 0.5                                       # released at the top of his arm swing: a lobbed throw
        if t < tr:
            B = Mt(*hp)
        else:
            k = (t - tr) / (t_on - tr)
            p = (1 - k) * hp + k * B[:3, 3] + np.array([0, 3.2 * 4 * k * (1 - k), 0])   # parabola, apex 3.2 up
            B = Mt(*p) @ Mz(-360.0 * k)                       # it spins once in flight
    else:
        drop = 0.0
    sc.add("cyl", (1.25, 0.05, 2.9, 16), B @ Mt(0, 1.37, 0), (90, 170, 240), 0.5, owner="hat")
    sc.add("sph", (), B @ Mt(0, 2.85, 0) @ Ms(0.32), (250, 210, 60), 0.5, owner="hat")
    sc.add("cyl", (1.28, 1.28, 0.14, 16), B @ Mt(0, 0.0, 0), (250, 210, 60), 0.5, owner="hat")      # rim band hides the seam


def clock(sc, pos, hour=4.0, owner="env"):
    """Wall clock facing +z at pos (hands for `hour`)."""
    x, y, z = pos
    sc.add("cyl", (1.6, 1.6, 0.3, 28), Mt(x, y, z) @ Mx(90), (250, 250, 246), 0.5, owner=owner)
    sc.add("cyl", (1.75, 1.75, 0.25, 28), Mt(x, y, z - 0.05) @ Mx(90), (60, 60, 66), 0.5, owner=owner)
    a = math.radians(hour / 12 * 360)
    sc.add("box", (0.18, 0.9, 0.08, 0.02), Mt(x, y, z + 0.2) @ Mz(-math.degrees(a)) @ Mt(0, 0.45, 0), (30, 30, 34), 0.4, owner=owner)
    sc.add("box", (0.12, 1.3, 0.08, 0.02), Mt(x, y, z + 0.22) @ Mt(0, 0.65, 0), (30, 30, 34), 0.4, owner=owner)


class Kit(w8.Kitchen):
    T0 = 0.0
    film = dict(focus="tiko")
    night = False

    def camera(self, t):
        return cam_at(self.CAM, t)

    def more(self, sc, t):
        clock(sc, (-11.0, 17.5, -13.6), getattr(self, "hour", 4.0))
        # birthday garland over the window + balloons
        for k in range(9):
            sc.add("box", (1.2, 1.4, 0.1, 0.05), Mt(-13.0 + k * 1.9, 21.5 - 0.6 * math.sin(k / 8 * math.pi), -13.5) @ Mz(45),
                   [(230, 70, 80), (250, 200, 50), (80, 160, 240)][k % 3], 0.4, owner="env")
        for k, (x, col) in enumerate(((-13.0, (230, 70, 80)), (-11.4, (80, 160, 240)), (12.0, (250, 200, 50)))):
            sc.add("sph", (), Mt(x, 16.0 + k * 0.8 + 0.2 * math.sin(t * 1.3 + k), -11.0) @ Ms(1.2, 1.4, 1.2), col, 0.85, owner="env")
            sc.add("cyl", (0.03, 0.03, 9.0, 4), Mt(x, 11.0, -11.0), (240, 240, 240), 0.3, owner="env")
        self.more2(sc, t)

    def more2(self, sc, t):
        pass

    def banner(self, img, c, t):
        return label(img, c, (-3.0, 22.0, -13.4), "HAPPY BIRTHDAY TIKO", 40, (255, 255, 255), (60, 70, 220), 1.0, -2)


TK_K, DAD_K = (3.2, 8.0), (-3.2, 7.4)
POSES_UNIMP = dict(body_lean=2.0, hpitch=-3.0, hroll=3.5)


class K1(Kit):
    name, dur, T0 = "K1", 2.56, 17.18
    CAM = cam(("SLOW_ORBIT", 0.0, 2.56, (0.0, FY + 7.4, 7.6), dict(dist=19.0, fov=40, azim=18.0, elev=5.0, rate=3.0, side=0.0)),
              floor=FY + 1.0)

    @property
    def t_hat(self):
        return word_t("birthday", self.T0) + 0.15

    @property
    def acting(self):
        th = self.t_hat
        return dict(
            dad=dict(moves=[pose_seq((th - 0.45, dict(ra=120.0, rbend=70.0, rsplay=10.0, body_lean=-5.0, twist=-10.0)),
                                     (th, dict(ra=125.0, rbend=60.0, rsplay=8.0, body_lean=-6.0, twist=-12.0), 0.2),
                                     (th + 0.5, dict(ra=20.0, rbend=40.0, body_lean=-1.0, hroll=4.0), 0.6),
                                     (word_t("never", self.T0), "chest_out", 0.5))],
                     faces=[(0.0, "_beam"), (word_t("never", self.T0), "_proud", 0.3)]),
            tiko=dict(moves=[pose_seq((0.0, "rest"), (th, dict(hpitch=-4.0, pelvis_y=-0.04), 0.3), (th + 0.6, "unimpressed", 0.8))],
                      faces=[(0.0, "_flat"), (th + 0.1, ("_hide", 0.8), 0.3)]))

    life2 = dict(look={"dad": "tiko", "tiko": life2.gaze_keys([(0.0, (0.0, 9.0, 30.0)), (1.2, "dad", 0.4)])})

    def cast(self, t):
        return [(TIKO, kid(TIKO, t, [(0.0, "neutral")], *TK_K, -30.0, y=FY)),
                (DAD, adult(DAD, t, [(0.0, "smile")], *DAD_K, 60.0, y=FY))]

    def more2(self, sc, t):
        party_hat(sc, self.info, "tiko", t, self.t_hat, giver="dad")

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.banner(img, c, t)
        return tags(img, c, info, [("dad", DAD_TAG, 0.0, 48), ("tiko", "$0", 0.0, 48)], t)


class K2(Kit):
    name, dur, T0 = "K2", 2.29, 19.74
    CAM = cam(("STATIC", 0.0, 1.05, (DAD_K[0], FY + 9.0, DAD_K[1]), dict(dist=17.0, fov=40, azim=30.0, elev=4.0)),
              ("EMOTIONAL_PUSH_IN", 1.05, 2.29, Face("tiko"), dict(dist=14.0, fov=40, azim=-18.0, elev=3.0, push=0.15)),
              floor=FY + 1.0)

    @property
    def t_ear(self):
        return word_t("pretend", self.T0) - 0.25

    @property
    def acting(self):
        te = self.t_ear
        ears = dict(POSES_UNIMP, hroll=7.0, hpitch=-4.0)
        return dict(
            dad=dict(moves=[pose_seq((0.0, dict(ra=60.0, la=60.0, rsplay=40.0, lsplay=40.0, rbend=50.0, lbend=50.0, body_lean=4.0,
                                                hpitch=-6.0, hroll=6.0), 0.4),
                                     (0.6, dict(ra=70.0, la=55.0, rsplay=45.0, lsplay=35.0, rbend=40.0, lbend=60.0, body_lean=5.0,
                                                hpitch=-7.0, hroll=-6.0), 0.5),
                                     (1.3, dict(ra=65.0, la=65.0, rsplay=40.0, lsplay=40.0, rbend=45.0, lbend=45.0, body_lean=5.5,
                                                hpitch=-8.0, hroll=7.0), 0.6))],
                     faces=[(0.0, "_sing")]),
            tiko=dict(moves=[pose_seq((te - 0.3, dict(hpitch=-2.0), 0.0), (te, ears, 0.6), (te + 1.1, dict(ears, hroll=-5.0, hpitch=2.0), 0.3))],
                      faces=[(0.0, "_cringe"), (te + 0.1, "_flat", 0.2), (te + 0.75, "_hide", 0.35)]))

    life2 = dict(look={"dad": (0.0, 14.0, 30.0), "tiko": life2.gaze_keys([(0.0, "dad"), (1.3, (TK_K[0] + 6.0, 6.0, 30.0), 0.4)])})

    def cast(self, t):
        return [(TIKO, kid(TIKO, t, [(0.0, "neutral")], *TK_K, -30.0, y=FY)),
                (DAD, adult(DAD, t, [(0.0, "smile")], *DAD_K, 40.0, y=FY))]

    def more2(self, sc, t):
        party_hat(sc, self.info, "tiko", t, -1.0)

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.banner(img, c, t)
        (mx, my), _ = c.world_to_screen(head_world(info, "dad", up=0.3))
        img = notes(img, (mx, my), t, 0.05, n=5, sour=True, seed=2)
        return tags(img, c, info, [("dad", DAD_TAG, 0.0, 46), ("tiko", "$0", 0.0, 46)], t)


BILL_K = (-9.5, 11.0)


class B1(Kit):
    name, dur, T0 = "B1", 1.75, 22.03
    CAM = cam(("STATIC", 0.0, 1.75, (-4.6, FY + 8.4, 9.0), dict(dist=17.0, fov=42, azim=25.0, elev=5.0)), floor=FY + 1.0)

    @property
    def t_pay(self):
        return word_t("bought", self.T0) - 0.1

    @property
    def acting(self):
        tp = self.t_pay
        return dict(
            bill=dict(moves=[pose_seq((0.0, "chest_out", 0.3), (tp - 0.25, dict(ra=110.0, rbend=40.0, body_lean=-3.0, twist=-8.0)),
                                      (tp, dict(ra=80.0, rbend=10.0, body_lean=-6.0, twist=-14.0), 0.15),
                                      (tp + 0.4, "chest_out", 0.6))],
                      faces=[(0.0, "smug"), (tp + 0.1, "_greed", 0.2)]),
            dad=dict(moves=[(tp + 0.05, "startle", dict(amp=0.9)), pose_seq((tp + 0.5, dict(body_lean=3.0, hpitch=-3.0), 0.5))],
                     faces=[(0.0, "_sing"), (tp + 0.05, "_aghast", 0.1), (tp + 0.6, "_flat", 0.3)]),
            tiko=dict(moves=[(tp + 0.15, "take", dict(amp=0.6))], faces=[(0.0, "_hide"), (tp + 0.15, "_aghast", 0.12)]))

    life2 = dict(look={"bill": "dad", "dad": life2.gaze_keys([(0.0, (0.0, 14.0, 30.0)), (0.9, "bill", 0.12)]),
                       "tiko": life2.gaze_keys([(0.0, "dad"), (1.0, "bill", 0.15)])})

    def handovers(self):                                  # 20.12.: the cash goes hand to hand
        return [(self.t_pay + 0.05, ("bill", "r"), ("dad", "l"))]

    handover_gap = 5.0                                    # 21.12.: two adults - heads touched at 3.2

    def cast(self, t):
        bx = BILL_K[0] + 1.5 * ss(0.0, 0.5, t)                 # 21.12.: 3.0 -> 1.5 (he walked into Dad)                 # Bill strides in
        tp = self.t_pay
        pd = adult(DAD, t, [(0.0, "smile")], *DAD_K, lerp(40.0, -60.0, ss(tp, tp + 0.3, t)), y=FY)
        pb = adult(BILL, t, [(0.0, "smug")], bx, BILL_K[1], 110.0, y=FY)
        if t < tp + 0.05:                                     # review: the payment is visible - the cash changes hands
            pb["hold_r"] = kit.hold_world(P_cash, 110.0, (0, 0.2, 0.4))
        else:
            pd["hold_l"] = kit.hold_world(P_cash, -60.0, (0, 0.2, 0.4))
        return [(DAD, pd), (BILL, pb)]

    def more2(self, sc, t):
        party_hat(sc, self.info, "tiko", t, -1.0)

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.banner(img, c, t)
        sold = max(0.0, t - self.t_pay)
        img = tags(img, c, info, [("dad", DAD_TAG, sold, 48), ("bill", BILL_TAG, 0.0, 40), ("tiko", "$0", 0.0, 44)], t)
        if sold > 0:
            (x, y), _ = c.world_to_screen(head_world(info, "dad", up=4.0))
            img = speed_lines(img, (x, y), math.exp(-sold * 5))
        return img


class B2(Kit):
    name, dur, T0 = "B2", 1.17, 23.78
    CAM = cam(("EMOTIONAL_PUSH_IN", 0.0, 1.17, Face("tiko"), dict(dist=20.0, fov=38, azim=-26.0, elev=6.0, push=0.2)),
              floor=FY + 1.0)
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, (BILL_K[0], 8.0, BILL_K[1] + 6)), (0.55, (-11.0, 17.5, -13.6), 0.4)])},
                 calm={"tiko": [(0.0, 1.17)]})
    acting = dict(tiko=dict(moves=[pose_seq((0.0, "sigh", 0.4), (0.7, "deflate", 0.5))], faces=[(0.0, "_hurt")]))

    def cast(self, t):
        return [(TIKO, kid(TIKO, t, [(0.0, "neutral")], *TK_K, -50.0, y=FY))]

    def more2(self, sc, t):
        party_hat(sc, self.info, "tiko", t, -1.0)
        P_cake(sc, Mt(0.0, TB["top"], -1.0), lit=0.0, t=t)

    def overlays(self, img, t, info):
        c = info["cam"]
        img = label(img, c, (-11.0, 14.6, -13.4), "DINNER 6:00", 40, (40, 40, 40), (120, 230, 250), popk(t, 0.25), 3)
        return tags(img, c, info, [("tiko", "$0", 0.0, 46)], t)


# ================================================================ Bill's villa
VY = 0.13
BL, TV = (0.0, -22.0), (6.0, -20.0)
BUT = [(-9.0, -27.0), (-14.0, -29.0), (-19.0, -31.0)]


class Vil(w8.Villa):
    T0 = 0.0
    film = dict(focus="bill")

    def camera(self, t):
        return cam_at(self.CAM, t)

    def butlers(self, t):
        return [(w9.named(BUTLER, f"butler{k}"), adult(BUTLER, t + k * 0.7, [(0.0, "_flat")], x, z, 30.0, y=VY, ra=3.0, la=3.0))
                for k, (x, z) in enumerate(BUT)]

    def butler_tags(self, img, c, info, t):
        for k, p in enumerate(("$40,000", "$65,000", "$90,000")):
            nm = f"butler{k}"
            if nm in info.get("info", info):
                img, _ = w9.price_tag(img, c, head_world(info, nm), p, sold=1.0, size=40, lift=2.2, t=t)
        return img


class P1(Vil):
    name, dur, T0 = "P1", 2.88, 24.95
    CAM = cam(("STATIC", 0.0, 1.6, (BL[0], VY + 8.0, BL[1]), dict(dist=20.0, fov=38, azim=20.0, elev=5.0)),
              ("DRAMATIC_REVEAL", 1.6, 2.88, (-12.0, VY + 8.0, -28.0), dict(dist=34.0, fov=40, azim=30.0, elev=6.0, rate=8.0,
                                                                         move=1.0, from_aim=(BL[0], VY + 8.0, BL[1]), swing=1.0)),
              floor=VY + 1.0)

    @property
    def acting(self):
        tc = word_t("full", self.T0)
        return dict(bill=dict(moves=[pose_seq((0.0, dict(ra=60.0, la=60.0, rbend=80.0, lbend=80.0, body_lean=-4.0, hpitch=4.0), 0.5),
                                              (tc, dict(ra=62.0, la=58.0, rbend=84.0, lbend=76.0, body_lean=-5.0, hpitch=5.0,
                                                        rsplay=-6.0), 0.4))],
                              faces=[(0.0, "_greed")]))

    life2 = dict(look={"bill": (0.0, VY + 4.0, -18.0)})

    def cast(self, t):
        pb = adult(BILL, t, [(0.0, "smug")], *BL, 20.0, y=VY)
        pb["hold_r"] = kit.hold_world(P_coupon, 20.0, (0.4, 0.0, 0.0), cut=ss(0.6, 1.4, t))
        return [(BILL, pb)] + self.butlers(t)

    def overlays(self, img, t, info):
        c = info["cam"]
        img = tags(img, c, info, [("bill", BILL_TAG, 0.0, 40)], t)
        img = label(img, c, (BL[0] + 2.0, VY + 6.0, BL[1] + 2.0), "-50%", 50, (255, 255, 255), (40, 40, 220), popk(t, 1.2), -12)
        return self.butler_tags(img, c, info, t)


def P_coupon(sc, M_, owner="coupon", cut=0.0):
    sc.add("box", (2.4, 0.04, 1.6, 0.02), M_, (250, 244, 200), 0.3, owner=owner)
    sc.add("box", (0.9, 0.05, 0.5, 0.02), M_ @ Mt(0.5, 0.01, 0.3), (220, 60, 60), 0.3, owner=owner)
    sc.add("box", (0.1, 0.3, 0.9, 0.02), M_ @ Mt(-0.8 + 1.5 * cut, 0.25, -0.2) @ My(20), (180, 184, 190), 0.9, owner=owner)  # scissors


class P2(Vil):
    name, dur, T0 = "P2", 3.15, 27.83
    CAM = cam(("SLOW_ORBIT", 0.0, 2.1, (3.0, VY + 7.0, -21.0), dict(dist=28.0, fov=38, azim=-22.0, elev=5.0, rate=-3.0)),
              ("COMEDIC_PUNCH_IN", 2.1, 3.15, Face("bill"), dict(dist=22.0, fov=38, azim=25.0, elev=5.0, snap_at=0.0,
                                                                            snap=0.1, zoom=0.88)),
              floor=VY + 1.0)

    @property
    def t_off(self):
        return word_t("off", self.T0)

    @property
    def t_free(self):
        return word_t("freebie", self.T0)

    @property
    def acting(self):
        to, tf = self.t_off, self.t_free
        point = dict(ra=150.0, rsplay=20.0, rbend=30.0, hpitch=-6.0)
        return dict(
            tiko=dict(moves=[(0.0, "gait_body", dict(until=0.9)),
                             pose_seq((1.2, "tell_set", 0.2), (to - 0.3, point, 0.5), (to + 0.6, "chest_out", 0.6))],
                      faces=[(0.0, "_flat"), (to - 0.2, "_sly", 0.3)]),
            bill=dict(moves=[(0.3, "interest", dict(amp=0.6)), (tf - 0.1, "take", dict(jump=1.2)),
                             pose_seq((tf + 0.35, "greedy", 0.5))],
                      faces=[(0.0, "unimpressed" if "unimpressed" in mfig.FACE else "smug"), (to + 0.2, "_wide", 0.2),
                             (tf - 0.05, "money", 0.1)]))

    life2 = dict(look={"tiko": "bill", "bill": life2.gaze_keys([(0.0, "tiko"), (1.9, (TV[0], VY + 13.0, TV[1] + 1), 0.25),
                                                                 (2.6, "tiko", 0.2)])})

    def cast(self, t):
        if t < 0.9:
            pt = walk(TIKO, t, [lead_in(TV, (TV[0] + 9.0, TV[1] + 4.0), 4.5, 0.9), TV], 4.5, y=VY)   # arrives exactly at the cut to standing
        else:
            pt = kid(TIKO, t, [(0.0, "neutral")], *TV, yaw_to(*TV, *BL))
        return [(TIKO, pt), (BILL, adult(BILL, t, [(0.0, "smug")], *BL, yaw_to(*BL, *TV), y=VY))]

    def overlays(self, img, t, info):
        c = info["cam"]
        tf = self.t_free
        img = tags(img, c, info, [("bill", BILL_TAG, 0.0, 40), ("tiko", "$0", max(0.0, t - tf - 0.35), 54)], t)
        if t >= self.t_off - 0.05 and "tiko" in info.get("info", info):
            (x, y), _ = c.world_to_screen(head_world(info, "tiko") + np.array([0, 2.6, 0]))
            img = sticker(img, (x + 70, y - 40), "100% OFF", 46, (255, 255, 255), (40, 40, 220), popk(t, self.t_off - 0.05, 0.18), 12)
        if t >= tf - 0.05:
            (x, y), _ = c.world_to_screen(head_world(info, "bill", up=0.5))
            img = speed_lines(img, (x, y), max(0.0, 1.0 - (t - tf) * 1.4), seed=7)
            img = sticker(img, (x, y - 260), "A FREEBIE!", 60, (40, 40, 40), (80, 220, 250), popk(t, tf - 0.05, 0.15), -6)
        return img


class P3(Vil):
    name, dur, T0 = "P3", 4.35, 30.98
    DD = (10.5, -18.5)
    CAM = cam(("STATIC", 0.0, 1.2, (3.0, VY + 6.8, -21.0), dict(dist=26.0, fov=38, azim=-10.0, elev=3.0)),
              ("SLOW_ORBIT", 1.2, 4.35, (4.4, VY + 7.2, -20.4), dict(dist=29.0, fov=50, azim=-12.0, elev=6.0, rate=3.0)),
              floor=VY + 1.0)

    @property
    def t_card(self):
        return word_t("card", self.T0)

    @property
    def t_two(self):
        return word_t("two", self.T0)

    @property
    def acting(self):
        tc, t2 = self.t_card, self.t_two
        point2 = dict(ra=95.0, rsplay=0.0, rbend=8.0, body_lean=-4.0, twist=-6.0, hpitch=-2.0)
        return dict(
            bill=dict(moves=[pose_seq((tc - 0.4, dict(ra=70.0, rbend=30.0, body_lean=-3.0)), (tc, dict(ra=75.0, rbend=25.0,
                             body_lean=-4.0), 0.3), (tc + 0.5, "chest_out", 0.5), (t2 - 0.15, point2, 0.9),
                             (t2 + 1.4, dict(point2, ra=105.0, hpitch=-5.0), 0.6))],
                      faces=[(0.0, "_greed"), (t2, "serious", 0.2)]),
            tiko=dict(moves=[pose_seq((tc + 0.1, dict(ra=40.0, rbend=70.0, hpitch=3.0), 0.5), (t2 + 0.2, "freeze", 0.6),
                             (self.dur - 0.9, dict(hroll=8.0, twist=8.0, hpitch=-1.0), 0.6))],
                      faces=[(0.0, "_wide"), (tc + 0.2, ("_awe", 0.6), 0.2), (t2 + 0.3, "_flat", 0.2), (self.dur - 0.8, "_sly", 0.25)]),
            dad=dict(moves=[pose_seq((t2 + 0.25, "freeze", 0.8))], faces=[(0.0, "_flat"), (self.dur - 0.7, "_hope", 0.3)]))

    life2 = dict(look={"bill": life2.gaze_keys([(0.0, "tiko"), (1.9, "dad", 0.3), (2.6, "tiko", 0.3)]),
                       "tiko": life2.gaze_keys([(0.0, "bill"), (0.5, (TV[0], VY + 4.5, TV[1] + 1.0), 0.2), (1.0, "bill", 0.2),
                                                (3.5, "dad", 0.3)]),
                       "dad": life2.gaze_keys([(0.0, "bill"), (3.6, "tiko", 0.3)])})

    def handovers(self):                                  # 20.12.: the card goes hand to hand
        return [(self.t_card + 0.12, ("bill", "r"), ("tiko", "r"))]

    def cast(self, t):
        pt = kid(TIKO, t, [(0.0, "neutral")], *TV, yaw_to(*TV, *BL))
        pb = adult(BILL, t, [(0.0, "smug")], *BL, yaw_to(*BL, *TV), y=VY)
        cb = kit.hold_world(P_card, 0.0, (0, 0.1, 0.2))
        if t < self.t_card + 0.12:
            pb["hold_r"] = cb
        else:
            pt["hold_r"] = cb
        pd = adult(DAD, t, [(0.0, "neutral")], *self.DD, yaw_to(*self.DD, *BL), y=VY)
        return [(TIKO, pt), (BILL, pb), (DAD, pd)]

    def overlays(self, img, t, info):
        c = info["cam"]
        img = tags(img, c, info, [("bill", BILL_TAG, 0.0, 40), ("tiko", "$0", 1.0, 48), ("dad", DAD_TAG, 1.0, 48)], t)
        t2 = self.t_two
        if t >= t2 - 0.1:
            img = sticker(img, (540, 1330), "ORDER:\nNEVER LET ME PAY\nFULL PRICE", 50, (40, 30, 10), (60, 200, 250),
                          popk(t, t2 - 0.1, 0.2), -3)
        tb = word_t("Buy", self.T0)
        if tb - 0.05 <= t < t2 - 0.1:
            img = sticker(img, (540, 1330), "BUY BARGAINS", 50, (255, 255, 255), (40, 40, 220), popk(t, tb - 0.05, 0.15), 4)
        return img


SHOTS = [K1(), K2(), B1(), B2(), P1(), P2(), P3()]
