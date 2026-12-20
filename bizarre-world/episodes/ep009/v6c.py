"""EP009 V6 act 3 - the bargains (35.33-51.27 s), on Bill's card, street of shops.

C1 35.33-37.00 "Bill can't resist a discount."            a SALE sign pulls Bill like a magnet; Tiko and Dad exchange a look
C2 37.00-39.08 "So: forty coffees, half off."             the cafe counter: a tower of 40 cups in Dad's arms, more in Tiko's
C3 39.08-40.74 "He smiled and screamed."                  Bill smiles at -50% ... reads 40 x: screams (punch-in, lines)
D1 40.74-44.05 "A dinosaur, ninety percent off. Dad and I carried it."  low reveal of the skeleton (-90%), then the two
                carry it overhead down the street, Bill dancing in front (the running gag starts)
D2 44.05-45.97 "His accountant called; Bill hung up."     phone: ACCOUNTANT - declined; the dino passes behind him
V1 45.97-48.59 "Then a volcano, free to a good home."     a small, sleepy, cute volcano on a pallet with its sign - awe
V2 48.59-51.27 "How bad could it be? Bill kissed the receipt."  Tiko shrugs (dino still overhead), Bill kisses the $0.00 slip"""
import math

import numpy as np

import cast_ext
import kit
import life2
import w9
from v6base import *   # noqa: F401,F403
from v6base import TIKO, BILL, DAD, CLERK, WY, Mt, My, Mx, Mz, Ms, ss, lerp
from v6b import DAD_TAG, BILL_TAG
from r3d2 import MAT_EMIT, MAT_GLASS

CARD_TAGS = lambda: [("bill", BILL_TAG, 0.0, 40), ("tiko", "$0", 1.0, 46), ("dad", DAD_TAG, 1.0, 46)]


class Shop(w9.Street9):
    T0 = 0.0
    film = dict(focus="bill")

    def camera(self, t):
        return cam_at(self.CAM, t)


def carry(p, up=True):
    """Both arms straight up under a load (locked: acting and life leave them)."""
    p.update(ra=168.0, la=168.0, rbend=8.0, lbend=8.0, rsplay=6.0, lsplay=6.0, lock_r=True, lock_l=True)
    return p


def dino_between(sc, info, a="dad", b="tiko", s=0.62, t=0.0):
    """The skeleton rests on the two figures' raised hands (neck over a, tail over b), bobbing with their steps."""
    I = info
    if a not in I or b not in I:
        return
    mid, yaw, pitch, sway = dino_carry(I, a, b, t)
    P_dino(sc, Mt(mid[0], mid[1] + 0.55, mid[2]) @ My(yaw) @ Mx(-pitch) @ Mz(sway), s=s)


def dino_carry(I, a, b, t):
    """Where the carried skeleton is: spine on the carriers' hands -> (mid point, yaw, pitch, sway) in degrees."""
    ha, hb = grip(I, a), grip(I, b)                    # review: the spine rests ON the carriers' raised hands
    mid = (ha + hb) / 2
    d = ha - hb
    yaw = math.degrees(math.atan2(d[0], d[2]))
    pitch = math.degrees(math.atan2(d[1], np.hypot(d[0], d[2])))
    sway = 2.5 * math.sin(t * 3.1) + 1.2 * math.sin(t * 5.3)      # its weight rocks a little with their steps
    return mid, yaw, pitch, sway


def grip(I, who):
    """Top of a carrier's hands: the raised hands' mean (falls back to the head when no hands are reported)."""
    o = I[who][0]
    hs = [np.asarray(o[k], float) for k in ("hand_r", "hand_l") if k in o]
    if not hs:
        return (o["Hm"] @ np.array([0, 0, 0, 1.0]))[:3] + np.array([0.0, 4.5, 0.0])
    top = max(hs, key=lambda h: h[1])                 # the raised hand carries it (the other may be busy grabbing Bill)
    if len(hs) == 1:
        return top
    # 20.12.: weight by height - the skeleton rests on whatever hand is up there; a rising hand takes load only as it
    # arrives (continuous, no jump when a hand lets go of Bill or comes back up)
    w = np.array([math.exp(-(top[1] - h[1]) / 0.35) for h in hs])
    return (np.array(hs) * w[:, None]).sum(0) / w.sum()


# ---------------------------------------------------------------- C1
class C1(Shop):
    name, dur, T0 = "C1", 1.67, 35.33
    BX = (-2.0, 1.0)
    CAM = cam(("DYNAMIC_TRACKING", 0.0, 1.67, lambda t: (-2.0 - 3.0 * ss(0.3, 1.5, t), WY + 7.0, 0.0),
               dict(dist=34.0, fov=38, azim=-12.0, elev=5.0)))
    acting = dict(bill=dict(moves=[pose_seq((0.25, "greedy", 0.4), (0.9, dict(body_lean=-10.0, hpitch=4.0, twist=-10.0, ra=40.0,
                                            la=40.0, rbend=60.0, lbend=60.0, rsplay=10.0, lsplay=10.0), 0.6))],
                            faces=[(0.0, "smug"), (0.3, "_greed", 0.2)]),
                  tiko=dict(faces=[(0.0, "_flat"), (1.0, "_sly", 0.3)]), dad=dict(faces=[(0.0, "_flat")]))
    life2 = dict(look={"bill": (-14.0, WY + 9.0, -9.0), "tiko": life2.gaze_keys([(0.0, "bill"), (1.0, "dad", 0.3)]),
                       "dad": life2.gaze_keys([(0.0, "bill"), (1.05, "tiko", 0.3)])})

    def cast(self, t):
        g = ss(0.3, 1.5, t)
        bx = self.BX[0] - 5.0 * g
        return [(BILL, adult(BILL, t, [(0.0, "smug")], bx, self.BX[1] - 1.5 * g, -100.0)),
                (TIKO, kid(TIKO, t, [(0.0, "neutral")], 4.5, 2.5, -80.0)),
                (DAD, adult(DAD, t, [(0.0, "neutral")], 8.0, 1.5, -80.0))]

    def overlays(self, img, t, info):
        c = info["cam"]
        img = sticker(img, (250, 560), "SALE", 70, (255, 255, 255), (40, 40, 220), 1.0, -8,
                    1.0 + 0.08 * math.sin(t * 9))
        return tags(img, c, info, CARD_TAGS(), t)


# ---------------------------------------------------------------- cafe
CAFE = (0.0, -7.0)


def cafe_counter(sc, t=0.0):
    x, z = CAFE
    sc.add("box", (16.0, 6.0, 3.0, 0.4), Mt(x, WY + 3.0, z), (150, 92, 60), 0.5, owner="env")
    sc.add("box", (16.4, 0.4, 3.4, 0.1), Mt(x, WY + 6.2, z), (236, 232, 224), 0.6, owner="env")
    sc.add("box", (18.0, 0.5, 6.0, 0.2), Mt(x, WY + 21.0, z + 1.0) @ Mx(14), (220, 60, 60), 0.4, owner="env")       # awning
    for k in range(5):
        sc.add("box", (1.8, 0.55, 6.1, 0.1), Mt(x - 7.2 + k * 3.6, WY + 21.05, z + 1.0) @ Mx(14), (250, 246, 238), 0.4, owner="env")
    sc.add("cyl", (0.9, 0.9, 2.8, 16), Mt(x + 5.5, WY + 7.8, z - 0.2), (60, 60, 66), 0.8, owner="env")             # machine
    for k in range(6):                                                                                              # steam
        u = (t * 0.6 + k / 6) % 1.0
        sc.add("sph", (), Mt(x + 5.5 + 0.4 * math.sin(k + t), WY + 9.6 + 3.0 * u, z) @ Ms(0.5 + 0.6 * u), (250, 250, 250), 0.2,
               owner="steam", shadow=False)


class Cafe(Shop):
    def props(self, sc, t):
        cafe_counter(sc, t)
        self.more(sc, t)

    def more(self, sc, t):
        pass


TK_C, DAD_C, BILL_C = (3.0, 0.0), (-4.0, 0.5), (9.5, 1.5)


class C2(Cafe):
    name, dur, T0 = "C2", 2.08, 37.00
    CAM = cam(("SLOW_ORBIT", 0.0, 2.08, (0.0, WY + 8.0, -1.0), dict(dist=34.0, fov=40, azim=16.0, elev=6.0, rate=3.0)))

    @property
    def t40(self):
        return word_t("forty", self.T0)

    @property
    def acting(self):
        return dict(dad=dict(moves=[pose_seq((self.t40, dict(body_lean=-6.0, pelvis_y=-0.1, hpitch=3.0), 0.8))],
                             faces=[(0.0, "_strain")]),
                    tiko=dict(faces=[(0.0, "_flat")]),
                    bill=dict(moves=[(0.2, "proud", dict(amp=0.7))], faces=[(0.0, "_beam")]),
                    clerk=dict(faces=[(0.0, "_wide")]))

    life2 = dict(look={"dad": (DAD_C[0], WY + 18.0, DAD_C[1] + 3.0), "tiko": "dad", "bill": "dad", "clerk": "dad"})

    def cast(self, t):
        pd = adult(DAD, t, [(0.0, "neutral")], *DAD_C, 20.0)
        pd.update(ra=70.0, la=70.0, rbend=95.0, lbend=95.0, lock_r=True, lock_l=True)
        pt = kid(TIKO, t, [(0.0, "neutral")], *TK_C, -10.0)
        pt.update(ra=55.0, la=55.0, rbend=100.0, lbend=100.0, lock_r=True, lock_l=True)
        return [(DAD, pd), (TIKO, pt), (BILL, adult(BILL, t, [(0.0, "smug")], *BILL_C, -40.0)),
                (CLERK, adult(CLERK, t, [(0.0, "neutral")], CAFE[0] - 0.6, CAFE[1] - 3.0, 0.0))]          # 20.12.: arm was in the door pillar

    def more(self, sc, t):
        n = int(min(40, 12 + 28 * ss(self.t40 - 0.2, self.t40 + 0.5, t)))           # the tower grows as he says forty
        I = self.info
        if "dad" in I:
            h = (I["dad"][0]["Hm"] @ np.array([0, 0, 0, 1.0]))[:3]
            P_cups(sc, Mt(h[0], h[1] - 9.0, h[2] + 2.6) @ My(20), n=min(n - 6, 30), cols=(3, 3), wob=0.25 * math.sin(t * 3))
        if "tiko" in I:
            h = (I["tiko"][0]["Hm"] @ np.array([0, 0, 0, 1.0]))[:3]
            P_cups(sc, Mt(h[0], h[1] - 6.8, h[2] + 2.2), n=6, cols=(2, 2))

    def overlays(self, img, t, info):
        c = info["cam"]
        img = tags(img, c, info, CARD_TAGS() + [("clerk", "$22", 0.0, 38)], t)
        img = sticker(img, (540, 300), "40 x COFFEE", 64, (255, 255, 255), (60, 90, 140), popk(t, self.t40 - 0.05), -4)
        th = word_t("half", self.T0)
        return sticker(img, (700, 430), "-50%", 64, (255, 255, 255), (40, 40, 220), popk(t, th - 0.05), 10)


class C3(Cafe):
    name, dur, T0 = "C3", 1.66, 39.08
    CAM = cam(("STATIC", 0.0, 0.78, (BILL_C[0], WY + 8.6, BILL_C[1]), dict(dist=20.0, fov=38, azim=-30.0, elev=4.0)),
              ("COMEDIC_PUNCH_IN", 0.78, 1.66, Face("bill"), dict(dist=20.0, fov=38, azim=-30.0, elev=4.0,
                                                                                     snap_at=0.0, snap=0.08, zoom=0.7)))

    @property
    def t_scream(self):
        return word_t("screamed", self.T0) - 0.05

    @property
    def acting(self):
        ts = self.t_scream
        rec = dict(ra=85.0, rbend=100.0, hpitch=4.0)
        return dict(bill=dict(moves=[pose_seq((0.0, rec, 0.5), (ts - 0.12, dict(rec, body_lean=-2.0, pelvis_y=-0.05)),
                                              (ts + 0.05, dict(rec, la=90.0, lbend=120.0, lsplay=40.0, body_lean=8.0, hpitch=-8.0,
                                                               pelvis_y=0.1), 0.7))],
                              faces=[(0.0, "_beam"), (ts, "_scream", 0.06)]))

    life2 = dict(look={"bill": (BILL_C[0] + 1.0, WY + 6.0, BILL_C[1] + 2.0)})

    def cast(self, t):
        pb = adult(BILL, t, [(0.0, "smug")], *BILL_C, -40.0)
        pb["hold_r"] = kit.hold_world(P_receipt, -40.0, (0, 0.3, 0.3))
        return [(BILL, pb)]

    def overlays(self, img, t, info):
        c = info["cam"]
        img = tags(img, c, info, [("bill", BILL_TAG, 0.0, 40)], t)
        ts = self.t_scream
        if t >= ts:
            (x, y), _ = c.world_to_screen(head_world(info, "bill", up=0.4))
            img = speed_lines(img, (x, y), 1.0, seed=11, col=(40, 40, 220))
            img = sticker(img, (540, 420), "$140.00", 72, (255, 255, 255), (40, 40, 220), popk(t, ts, 0.12), -8)
        return img


def P_receipt(sc, M_, owner="receipt", text=None):
    sc.add("box", (1.6, 0.05, 3.4, 0.02), M_ @ Mx(70), (252, 252, 248), 0.3, owner=owner)
    for k in range(4):
        sc.add("box", (1.1, 0.06, 0.12, 0.01), M_ @ Mx(70) @ Mt(0, 0.03, -1.1 + 0.6 * k), (60, 60, 64), 0.3, owner=owner)


# ---------------------------------------------------------------- the dinosaur
MUSEUM = (-6.0, -9.0)


class D1(Shop):
    name, dur, T0 = "D1", 3.31, 40.74

    @property
    def t_carry(self):
        return word_t("Dad", self.T0) - 0.1

    @property
    def CAM(self):
        tc = self.t_carry
        return cam(("DRAMATIC_REVEAL", 0.0, tc, (MUSEUM[0], WY + 8.0, MUSEUM[1]), dict(dist=48.0, fov=42, azim=10.0, elev=-3.0,
                                                                                     rate=6.0, rise=3.0)),
                   ("DYNAMIC_TRACKING", tc, 3.31, lambda t: (12.0 - 3.2 * max(0.0, t - tc), WY + 10.0, 0.0),
                    dict(dist=50.0, fov=40, azim=18.0, elev=7.0)), floor=WY - 4.0)

    @property
    def acting(self):
        tc = self.t_carry
        return dict(bill=dict(moves=[(0.5, "take", dict(jump=1.0)), pose_seq((tc + 0.2, "chest_out", 0.3),
                                                                             (tc + 0.8, "greedy", 0.3), (tc + 1.4, "chest_out", 0.5))],
                              faces=[(0.0, "_awe"), (0.6, "money", 0.15), (tc, "_beam", 0.3)]),
                    tiko=dict(faces=[(0.0, "_wide"), (tc + 0.3, "_strain", 0.3)]),
                    dad=dict(faces=[(0.0, "_awe"), (tc + 0.3, "_strain", 0.3)]))

    life2 = dict(look={"bill": (MUSEUM[0], WY + 12.0, MUSEUM[1]), "tiko": (MUSEUM[0], WY + 12.0, MUSEUM[1])})

    def cast(self, t):
        tc = self.t_carry
        if t < tc:
            return [(BILL, adult(BILL, t, [(0.0, "smug")], 4.0, 4.0, -150.0)),
                    (TIKO, kid(TIKO, t, [(0.0, "neutral")], 9.0, 5.0, -150.0)),
                    (DAD, adult(DAD, t, [(0.0, "neutral")], 12.0, 3.0, -150.0))]
        u = t - tc
        pd = carry(walk(DAD, u, [(10.0, 0.0), (-20.0, 0.0)], 3.2))
        pt = carry(walk(TIKO, u, [(18.5, 0.0), (-11.5, 0.0)], 3.2))
        pb = walk(BILL, u, [(2.0, 2.5), (-28.0, 2.5)], 3.6, face="smile")
        return [(DAD, pd), (TIKO, pt), (BILL, pb)]

    def props(self, sc, t):
        if t < self.t_carry:
            P_dino(sc, Mt(MUSEUM[0], WY + 7.6, MUSEUM[1]) @ My(70), s=0.95)
            sc.add("box", (6.0, 0.6, 3.0, 0.2), Mt(MUSEUM[0], WY + 0.3, MUSEUM[1]), (120, 110, 100), 0.4, owner="env")
        else:
            dino_between(sc, self.info, "dad", "tiko", t=t)

    def overlays(self, img, t, info):
        c = info["cam"]
        tn = word_t("ninety", self.T0)
        if t < self.t_carry:
            img = label(img, c, (MUSEUM[0], WY + 19.0, MUSEUM[1]), "MUSEUM CLEARANCE", 44, (255, 255, 255), (60, 60, 70), 1.0, 0)
            img = label(img, c, (MUSEUM[0] + 6.0, WY + 14.0, MUSEUM[1] + 2.0), "-90%", 84, (255, 255, 255), (40, 40, 220),
                        popk(t, tn - 0.05), -10)
        return tags(img, c, info, CARD_TAGS(), t)


class D2(Shop):
    name, dur, T0 = "D2", 1.92, 44.05
    BP = (0.0, 4.0)
    CAM = cam(("STATIC", 0.0, 1.92, (0.0, WY + 8.6, 4.0), dict(dist=21.0, fov=38, azim=-8.0, elev=4.0)))

    @property
    def t_hang(self):
        return word_t("hung", self.T0) - 0.1

    @property
    def acting(self):
        th = self.t_hang
        hold = dict(ra=80.0, rbend=115.0, rsplay=-4.0, hpitch=4.0)
        return dict(bill=dict(moves=[pose_seq((0.0, hold, 0.5), (th - 0.1, dict(hold, ra=88.0)),
                                              (th + 0.2, dict(ra=30.0, rbend=60.0, body_lean=2.0), 0.1),
                                              (th + 0.42, dict(ra=34.0, rbend=128.0, rsplay=-12.0, twist=6.0), 0.12),   # into the inner pocket
                                              (th + 0.75, "chest_out", 0.5))],
                              faces=[(0.0, "unimpressed" if False else "_flat"), (th + 0.3, "smug", 0.2)]))

    life2 = dict(look={"bill": life2.gaze_keys([(0.0, (1.0, WY + 7.0, 6.5)), (1.2, (0.0, WY + 9.0, 30.0), 0.3)])})

    def cast(self, t):
        pb = adult(BILL, t, [(0.0, "smug")], *self.BP, 0.0)
        if t < self.t_hang + 0.15:                        # review: the phone is AT HIS EAR, then down on "hung up"
            pb.update(ra=58.0, rsplay=38.0, rbend=148.0, lock_r=True)
        if t < self.t_hang + 0.5:                         # 20.12.: it stays in his hand until it goes into the jacket
            pb["hold_r"] = kit.hold_world(P_phone, 0.0, (0, 0.2, 0.2))
        u = t + 2.5
        pd = carry(walk(DAD, t, [(12.0, -5.8), (-28.0, -5.8)], 3.2))          # 20.12.: off the facade (hands were in the wall)
        pt = carry(walk(TIKO, t, [(20.5, -5.8), (-19.5, -5.8)], 3.2))
        return [(BILL, pb), (DAD, pd), (TIKO, pt)]

    def props(self, sc, t):
        dino_between(sc, self.info, "dad", "tiko", t=t)

    def overlays(self, img, t, info):
        c = info["cam"]
        th = self.t_hang
        img = tags(img, c, info, [("bill", BILL_TAG, 0.0, 40)], t)
        if t < th + 0.1:
            img = sticker(img, (540, 400), "ACCOUNTANT\ncalling...", 52, (255, 255, 255), (60, 160, 70), popk(t, 0.1), 0)
        else:
            img = sticker(img, (540, 400), "DECLINED", 60, (255, 255, 255), (40, 40, 220), popk(t, th + 0.1, 0.12), -8)
        return img


def P_phone(sc, M_, owner="phone"):
    sc.add("box", (0.9, 1.7, 0.15, 0.1), M_, (30, 30, 34), 0.8, owner=owner)
    sc.add("box", (0.75, 1.45, 0.02, 0.02), M_ @ Mt(0, 0, 0.09), (90, 200, 110), 0.3, MAT_EMIT, owner=owner, shadow=False)


# ---------------------------------------------------------------- the volcano on the lot
VOL = (-3.0, -8.0)


class Lot(Shop):
    def props(self, sc, t):
        sc.add("box", (9.0, 0.8, 7.0, 0.2), Mt(VOL[0], WY + 0.4, VOL[1]), (176, 140, 92), 0.5, owner="env")      # pallet
        P_volcano(sc, Mt(VOL[0], WY + 0.8, VOL[1]), s=0.55, glow=0.15 + 0.05 * math.sin(t * 2.0), face=0.15)
        sc.add("box", (0.3, 7.0, 0.3, 0.1), Mt(VOL[0] - 6.5, WY + 3.5, VOL[1] + 2.0), (120, 90, 60), 0.5, owner="env")
        dino_between(sc, self.info, "dad", "tiko", t=t)
        self.more(sc, t)

    def more(self, sc, t):
        pass

    def smoke(self, img, c, t, amt=0.5):
        return vfx.particles(img, c, t, n=40, seed=4, life=2.4, emit=vfx.emit_sphere((VOL[0], WY + 6.6, VOL[1]), 0.5),
                             vel=(0.3, 2.2, 0.0), spread=0.5, rise=0.6, turb=0.4) if amt > 0 else img


TK_V, DAD_V, BILL_V = (11.0, 2.0), (3.0, 4.0), (-9.0, 2.0)


class V1(Lot):
    name, dur, T0 = "V1", 2.62, 45.97
    CAM = cam(("STATIC", 0.0, 1.1, (VOL[0] + 3.0, WY + 6.0, VOL[1] + 4.0), dict(dist=34.0, fov=40, azim=-6.0, elev=-2.0)),
              ("EMOTIONAL_PUSH_IN", 1.1, 2.62, (VOL[0], WY + 5.0, VOL[1]), dict(dist=26.0, fov=40, azim=-6.0, elev=-4.0, push=0.12)))
    acting = dict(bill=dict(moves=[(0.3, "double_take", dict(amp=0.8)), pose_seq((1.4, "greedy", 0.8))],
                            faces=[(0.0, "_flat"), (0.4, "_awe", 0.2), (1.5, "_greed", 0.3)]),
                  tiko=dict(faces=[(0.0, "_awe")]), dad=dict(faces=[(0.0, "_awe")]))
    life2 = dict(look={n: (VOL[0], WY + 5.0, VOL[1]) for n in ("bill", "tiko", "dad")})

    def cast(self, t):
        pd = carry(adult(DAD, t, [(0.0, "neutral")], *DAD_V, -150.0))
        pt = carry(kid(TIKO, t, [(0.0, "neutral")], *TK_V, -150.0))
        return [(BILL, adult(BILL, t, [(0.0, "smug")], *BILL_V, 170.0)), (DAD, pd), (TIKO, pt)]

    def overlays(self, img, t, info):
        c = info["cam"]
        img = label(img, c, (VOL[0], WY + 10.5, VOL[1] + 2.0), "FREE\nTO A GOOD HOME", 44, (40, 40, 40), (250, 250, 246),
                    popk(t, word_t("free", self.T0) - 0.1), -3)
        return tags(img, c, info, CARD_TAGS() + [("volc", "", 0.0, 1)], t)


class V2(Lot):
    name, dur, T0 = "V2", 2.68, 48.59
    CAM = cam(("STATIC", 0.0, 1.25, (TK_V[0] - 3.0, WY + 8.0, TK_V[1]), dict(dist=30.0, fov=40, azim=-14.0, elev=4.0)),
              ("COMEDIC_PUNCH_IN", 1.25, 2.68, Face("bill"), dict(dist=19.0, fov=38, azim=60.0, elev=4.0,
                                                                                      snap_at=0.0, snap=0.1, zoom=0.85)))

    @property
    def t_kiss(self):
        return word_t("kissed", self.T0)

    @property
    def acting(self):
        tk = self.t_kiss
        rec = dict(ra=95.0, rbend=125.0, rsplay=-10.0, body_lean=-2.0, hpitch=3.0)
        return dict(tiko=dict(moves=[pose_seq((0.25, dict(hroll=9.0, hpitch=-2.0, body_lean=1.5), 0.7))],
                              faces=[(0.0, "_flat"), (0.3, "_sly", 0.3)]),
                    dad=dict(faces=[(0.0, "_hope")]),
                    bill=dict(moves=[pose_seq((tk - 0.4, dict(rec, ra=70.0)), (tk, rec, 0.6), (tk + 0.8, dict(rec, body_lean=4.0,
                                                                                                      hpitch=-5.0), 0.3))],
                              faces=[(0.0, "_greed"), (tk - 0.05, "_kiss", 0.12)]))

    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, (VOL[0], WY + 5.0, VOL[1])), (0.3, (TK_V[0] - 2.0, WY + 9.0, 40.0), 0.3)]),
                       "bill": (BILL_V[0] + 1.0, WY + 9.0, BILL_V[1] + 2.0), "dad": "tiko"})

    def cast(self, t):
        pd = carry(adult(DAD, t, [(0.0, "neutral")], *DAD_V, -150.0))
        pt = carry(kid(TIKO, t, [(0.0, "neutral")], *TK_V, -150.0))
        pb = adult(BILL, t, [(0.0, "smug")], *BILL_V, 75.0)
        pb["hold_r"] = kit.hold_world(P_receipt, 75.0, (0, 0.3, 0.3))
        return [(BILL, pb), (DAD, pd), (TIKO, pt)]

    def overlays(self, img, t, info):
        c = info["cam"]
        img = tags(img, c, info, CARD_TAGS(), t)
        tk = self.t_kiss
        if t >= tk - 0.05:
            (x, y), _ = c.world_to_screen(head_world(info, "bill", up=0.4))
            img = sticker(img, (x + 120, y - 120), "$0.00", 60, (40, 120, 40), (250, 250, 246), popk(t, tk - 0.05, 0.15), 8)
            img = sticker(img, (x - 130, y - 220), "♥", 70, (255, 255, 255), (120, 80, 240), popk(t, tk + 0.1, 0.2), -10)
        return img


SHOTS = [C1(), C2(), C3(), D1(), D2(), V1(), V2()]
