"""EP009 V6 act 4 - the volcano and the birthday (51.27-76.85 s).

Garden of Bill's villa, evening (the volcano on the lawn, a pool beside it; Dad and Tiko still carry the dinosaur):
V3 51.27-53.08 "At five-forty, it woke up."                 wide garden, 5:40 PM; the volcano opens its eyes, grows, rumbles
V4 53.08-55.50 "Removal: ten thousand, no discounts."       a removal worker with his sign; Bill reads it: aghast
V5 55.50-56.95 "Bill lunged with cash."                     Bill lunges at the worker with a cash brick (speed lines)
V6 56.95-60.67 "Dad and I grabbed his arms, still carrying the dinosaur. His own order."  they hold him back, dino
                overhead; the ORDER sticker returns, punch-in on Tiko's deadpan
V7 60.67-63.54 "Lava reached the pool. 'You're free! Both of you!'"  steam burst; Bill gives up: FREE stamps on both
E1 63.54-66.75 "We left the dinosaur and ran. Five fifty-eight."     the dino drops, they run for the gate, 5:58 PM
Kitchen, night:
E2 66.75-70.42 (Dad sings "Happy birthday to you", off-key)  lit cake, sour notes; Tiko fights a smile
E3 70.42-72.65 "Dad bought me too. Zero dollars."           Dad taps Tiko's $0 tag: SOLD, with a heart
E4 72.65-76.85 "His first order: 'Make a wish.' I'd have done it for free."  Tiko blows the candles out, smoke, soft
                look into the lens, push-in, hold"""
import math
import os
import sys

import numpy as np

_EP8 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ep008")
if _EP8 not in sys.path:
    sys.path.append(_EP8)
import w8   # noqa: E402
import kit   # noqa: E402
import life2   # noqa: E402
import vfx   # noqa: E402
from v6base import *   # noqa: F401,F403,E402
from v6base import TIKO, BILL, DAD, WORKER, Mt, My, Mx, Mz, Ms, ss, lerp, _cam   # noqa: E402
from v6b import DAD_TAG, BILL_TAG, Vil, Kit, VY, FY, TB, party_hat   # noqa: E402
from v6c import carry, dino_between, dino_carry   # noqa: E402
from r3d2 import MAT_EMIT   # noqa: E402

VOLC = (-20.0, -34.0)                 # volcano base centre
POOL = (-20.0, -14.0)                 # pool centre (13 x 8)
DAD_G, TIKO_G, BILL_G = (-6.5, -10.0), (0.0, -10.0), (-3.2, -6.5)
BILL_HELD = (-3.5, -5.2)
WK = (-6.0, 3.0)                      # the removal worker (back to the lens: over-the-shoulder)
T_WOKE, T_POOL = 52.56, 61.65         # absolute


# ---------------------------------------------------------------- the volcano over the whole act (absolute time A)
def vol_state(A):
    s = 0.55 + 0.25 * ss(52.5, 53.2, A) + 0.35 * ss(53.2, 60.0, A) + 0.15 * ss(60.0, 64.0, A)
    glow = 0.2 + 0.4 * ss(52.5, 53.0, A) + 0.4 * ss(53.0, 61.0, A)
    face = 0.15 + 0.85 * ss(52.5, 52.75, A)
    erupt = ss(52.6, 53.4, A) * (0.6 + 0.4 * ss(58.0, 61.5, A))
    flow = ss(59.4, T_POOL, A)
    return s, glow, face, erupt, flow


def P_pool(sc):
    x, z = POOL
    sc.add("box", (13.6, 0.5, 8.6, 0.1), Mt(x, 0.25, z), (236, 232, 222), 0.5, owner="env")
    sc.add("box", (12.0, 0.12, 7.0, 0.05), Mt(x, 0.52, z), (70, 150, 214), 0.95, owner="env")


def P_cash(sc, M_, owner="cash"):
    sc.add("box", (1.6, 0.9, 0.8, 0.05), M_, (96, 170, 92), 0.4, owner=owner)
    sc.add("box", (0.3, 0.95, 0.85, 0.02), M_, (240, 236, 220), 0.4, owner=owner)


class Garden(Vil):
    evening = True
    film = dict(focus="bill")
    SHAKE = ()                        # ((t0, t1, amp), ...) shot-local

    @property
    def light(self):
        s, glow, *_ = vol_state(self.T0 + getattr(self, "_t", 0.0))
        return w8.with_points(w8.L_VILLA_EVE, [((w8.TERRACE[0], 10.0, w8.TERRACE[1] + 4), (1.0, 0.76, 0.5), 2.2, 30.0),
                                               ((VOLC[0], VY + 12.0 * s, VOLC[1] + 6.0), (1.0, 0.45, 0.15), 1.2 + 2.6 * glow, 50.0)])

    def camera(self, t):
        pos, tgt, fov = self.CAM(t)
        a = sum(amp * math.sin(math.pi * min(1.0, max(0.0, (t - t0) / max(1e-3, t1 - t0)))) for t0, t1, amp in self.SHAKE
                if t0 <= t <= t1)
        if a > 0:
            j = np.array([math.sin(t * 61.0) + 0.5 * math.sin(t * 97.0), math.sin(t * 73.0 + 1.0), 0.0]) * a
            pos, tgt = np.asarray(pos, float) + j, np.asarray(tgt, float) + 0.6 * j
        return _cam(list(pos), list(tgt), fov, 0.004)

    def props(self, sc, t):
        self._t = t
        A = self.T0 + t
        s, glow, face, erupt, flow = vol_state(A)
        P_pool(sc)
        P_volcano(sc, Mt(VOLC[0], VY, VOLC[1]), s=s, glow=glow, face=face)
        if flow > 0:                                                   # the lava tongue across the lawn to the pool
            z0, z1 = VOLC[1] + 6.0 * s, POOL[1] - 4.3
            zf = lerp(z0, z1, flow)
            L = max(0.2, zf - z0)
            sc.add("box", (2.6, 0.35, L, 0.1), Mt(VOLC[0] + 0.5, VY + 0.18, z0 + L / 2), (255, 110, 24), 0.3, MAT_EMIT, owner="lava",
                   shadow=False)
        self.more(sc, t)

    def more(self, sc, t):
        pass

    def fx(self, img, c, t, steam=True):
        A = self.T0 + t
        s, glow, face, erupt, flow = vol_state(A)
        top = (VOLC[0], VY + 10.0 * s + 0.4, VOLC[1])
        if erupt > 0:
            img = vfx.particles(img, c, A, n=70, seed=31, life=3.2, emit=vfx.emit_sphere(top, 0.8 * s), vel=(0.8, 4.5, 0.0),
                                spread=1.2, rise=0.8, turb=0.5, size=1.4, size_end=4.2, mode="dark",
                                cols=((0.0, (70, 70, 76)), (1.0, (110, 110, 116))), alpha=0.7, amt=erupt)
            img = vfx.particles(img, c, A, n=110, seed=32, life=1.5, emit=vfx.emit_sphere(top, 0.6 * s), vel=(0.0, 10.0 * s, 0.0),
                                spread=3.2, rise=-5.0, size=0.35, cols=((0.0, (120, 220, 255)), (1.0, (30, 80, 255))), amt=erupt)
            (x, y), z = c.world_to_screen(np.asarray(top, float))
            if z > 0:
                img = vfx.glow(img, (x, y), 260 * s * 30.0 / max(z, 10.0), (40, 120, 255), 0.5 * glow)
        if steam and A >= T_POOL - 0.05:
            img = vfx.particles(img, c, A, n=90, seed=33, life=2.2, emit=vfx.emit_sphere((POOL[0], VY + 1.0, POOL[1] - 3.0), 2.5),
                                vel=(0.0, 6.0, 0.0), spread=2.0, rise=1.0, turb=0.8, size=1.2, size_end=4.5, t0=T_POOL - 0.05,
                                cols=((0.0, (245, 245, 250)), (1.0, (200, 200, 210))), alpha=0.55)
        return img


def carry_one(p, up="l"):
    """One arm up under the dinosaur, the other free for grabbing (locked)."""
    if up == "l":
        p.update(la=168.0, lbend=8.0, lsplay=6.0, lock_l=True)
    else:
        p.update(ra=168.0, rbend=8.0, rsplay=6.0, lock_r=True)
    return p


def grab(p, side="r"):
    k = dict(r=("ra", "rbend", "rsplay", "lock_r"), l=("la", "lbend", "lsplay", "lock_l"))[side]
    p.update({k[0]: 78.0, k[1]: 25.0, k[2]: 8.0, k[3]: True})
    return p


CARD_TAGS = lambda: [("bill", BILL_TAG, 0.0, 40), ("tiko", "$0", 1.0, 44), ("dad", DAD_TAG, 1.0, 44)]


def bearers(t, faces_d=(), faces_t=()):
    pd = carry(adult(DAD, t, [(0.0, "neutral")], *DAD_G, yaw_to(*DAD_G, *BILL_G) * 0.5, y=VY))
    pt = carry(kid(TIKO, t, [(0.0, "neutral")], *TIKO_G, yaw_to(*TIKO_G, *BILL_G) * 0.5, y=VY))
    return [(DAD, pd), (TIKO, pt)]


# ---------------------------------------------------------------- V3
class V3(Garden):
    name, dur, T0 = "V3", 1.81, 51.27
    SHAKE = ((T_WOKE - 51.27, 1.81, 0.35),)

    @property
    def CAM(self):
        tw = T_WOKE - self.T0
        return cam(("STATIC", 0.0, tw, (-9.0, VY + 9.0, -18.0), dict(dist=66.0, fov=40, azim=18.0, elev=12.0)),
                   ("COMEDIC_PUNCH_IN", tw, self.dur, (VOLC[0], VY + 6.0, VOLC[1]), dict(dist=40.0, fov=40, azim=14.0, elev=6.0,
                                                                                        snap_at=0.0, snap=0.1, zoom=0.8)),
                   floor=VY + 1.0)

    @property
    def acting(self):
        tw = T_WOKE - self.T0
        return dict(bill=dict(moves=[(tw + 0.05, "startle", dict(amp=1.0))], faces=[(0.0, "smug"), (tw + 0.05, "_wide", 0.08)]),
                    dad=dict(faces=[(0.0, "_flat"), (tw + 0.1, "_wide", 0.1)]),
                    tiko=dict(faces=[(0.0, "_flat"), (tw + 0.1, "_wide", 0.1)]))

    life2 = dict(look={n: (VOLC[0], VY + 5.0, VOLC[1]) for n in ("bill", "dad", "tiko")})

    def cast(self, t):
        return [(BILL, adult(BILL, t, [(0.0, "smug")], *BILL_G, yaw_to(*BILL_G, *VOLC), y=VY))] + bearers(t)

    def more(self, sc, t):
        dino_between(sc, self.info, "dad", "tiko", t=t)

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.fx(img, c, t)
        img = tags(img, c, info, CARD_TAGS(), t)
        tf = word_t("fiveforty", self.T0)
        return sticker(img, (540, 300), "5:40 PM", 72, (255, 255, 255), (50, 50, 60), popk(t, tf - 0.05), -4)


# ---------------------------------------------------------------- V4
class V4(Garden):
    name, dur, T0 = "V4", 2.42, 53.08
    SHAKE = ((0.0, 2.42, 0.12),)
    CAM = cam(("SLOW_ORBIT", 0.0, 2.42, (-4.5, VY + 9.0, -3.0), dict(dist=30.0, fov=40, azim=14.0, elev=4.0, rate=-2.5)),
              floor=VY + 1.0)

    @property
    def t_no(self):
        return word_t("no", self.T0)

    @property
    def acting(self):
        tn = self.t_no
        return dict(bill=dict(moves=[(0.25, "interest", dict(amp=0.6)), pose_seq((tn - 0.05, "recoil", 0.8))],
                              faces=[(0.0, "_wide"), (word_t("ten", self.T0), "_greed", 0.2), (tn, "_aghast", 0.08)]),
                    worker=dict(moves=[(0.1, "talk_open", dict(amp=0.6))], faces=[(0.0, "_flat")]),
                    dad=dict(faces=[(0.0, "_wide")]), tiko=dict(faces=[(0.0, "_wide"), (tn + 0.3, "_flat", 0.3)]))

    life2 = dict(look={"bill": "worker", "worker": "bill", "dad": "worker", "tiko": life2.gaze_keys([(0.0, "worker"), (1.8, "bill", 0.3)])})

    def cast(self, t):
        pw = adult(WORKER, t, [(0.0, "neutral")], *WK, yaw_to(*WK, *BILL_G), y=VY)
        pw.update(ra=95.0, rbend=60.0, lock_r=True)
        return [(BILL, adult(BILL, t, [(0.0, "smug")], *BILL_G, yaw_to(*BILL_G, *WK), y=VY)), (WORKER, pw)] + bearers(t)

    def more(self, sc, t):
        dino_between(sc, self.info, "dad", "tiko", t=t)

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.fx(img, c, t)
        img = tags(img, c, info, CARD_TAGS(), t)
        tr = word_t("removal", self.T0)
        img = label(img, c, (WK[0] + 1.5, VY + 16.0, WK[1]), "VOLCANO REMOVAL\n$10,000", 46, (40, 40, 40), (60, 200, 250),
                    popk(t, tr - 0.05), 3)
        if t >= self.t_no - 0.05:
            img = sticker(img, (540, 980), "NO DISCOUNTS", 64, (255, 255, 255), (40, 40, 220), popk(t, self.t_no - 0.05, 0.12), -9)
        return img


# ---------------------------------------------------------------- V5
class V5(Garden):
    name, dur, T0 = "V5", 1.45, 55.50
    SHAKE = ((0.0, 1.45, 0.1),)

    @property
    def t_lunge(self):
        return word_t("lunged", self.T0) - 0.05

    @property
    def CAM(self):
        tl = self.t_lunge
        return cam(("STATIC", 0.0, tl, (-3.6, VY + 9.0, -5.0), dict(dist=26.0, fov=40, azim=22.0, elev=4.0)),
                   ("COMEDIC_PUNCH_IN", tl, self.dur, (-4.4, VY + 9.4, -3.0), dict(dist=26.0, fov=40, azim=22.0, elev=4.0,
                                                                                  snap_at=0.0, snap=0.08, zoom=0.78)),
                   floor=VY + 1.0)

    @property
    def acting(self):
        tl = self.t_lunge
        lunge = dict(ra=100.0, rbend=10.0, rsplay=-4.0, la=40.0, lbend=40.0, body_lean=-16.0, hpitch=6.0, pelvis_y=-0.05)
        return dict(bill=dict(moves=[pose_seq((tl - 0.2, dict(body_lean=4.0, ra=30.0, rbend=90.0, pelvis_y=-0.08)), (tl + 0.12, lunge, 0.8))],
                              faces=[(0.0, "_aghast"), (tl, "_strain", 0.08)]),
                    worker=dict(moves=[(tl + 0.1, "startle", dict(amp=0.8))], faces=[(0.0, "_flat"), (tl + 0.1, "_wide", 0.1)]),
                    dad=dict(faces=[(0.0, "_wide")]), tiko=dict(faces=[(0.0, "_wide")]))

    life2 = dict(look={"bill": "worker", "worker": "bill", "dad": "bill", "tiko": "bill"})

    def bill_pos(self, t):
        u = ss(self.t_lunge, self.t_lunge + 0.35, t)
        return lerp(BILL_G[0], -4.5, u), lerp(BILL_G[1], -2.6, u)

    def cast(self, t):
        bx, bz = self.bill_pos(t)
        pb = adult(BILL, t, [(0.0, "smug")], bx, bz, yaw_to(bx, bz, *WK), y=VY)
        pb["hold_r"] = kit.hold_world(P_cash, yaw_to(bx, bz, *WK), (0, 0.2, 0.4))
        pw = adult(WORKER, t, [(0.0, "neutral")], *WK, yaw_to(*WK, *BILL_G), y=VY)
        return [(BILL, pb), (WORKER, pw)] + bearers(t)

    def more(self, sc, t):
        dino_between(sc, self.info, "dad", "tiko", t=t)

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.fx(img, c, t, steam=False)
        img = tags(img, c, info, CARD_TAGS(), t)
        tl = self.t_lunge
        if t >= tl:
            (x, y), _ = c.world_to_screen(head_world(info, "bill", up=0.4))
            img = speed_lines(img, (x, y), max(0.0, 1.0 - (t - tl) * 1.2), seed=13)
            img = sticker(img, (x - 170, y + 260), "$10,000", 52, (255, 255, 255), (60, 140, 60), popk(t, tl + 0.1, 0.12), -12)
        return img


# ---------------------------------------------------------------- V6 (review 20.12.: the central confrontation, readable without VO)
# Bill reaches the cash toward the worker's open hand; Dad and Tiko stand at his two sides, each holding one of his arms
# with one hand and the dinosaur over all three heads with the other. He strains, they lean back, the cash never arrives.
WK6 = (-10.5, 1.0)                                     # the worker stepped aside, hand out
BILL_YAW = yaw_to(*BILL_HELD, *WK6)
_f = np.array([math.sin(math.radians(BILL_YAW)), math.cos(math.radians(BILL_YAW))])
_r = np.array([_f[1], -_f[0]])
TIKO_H = tuple(np.array(BILL_HELD) + 2.9 * _r - 1.2 * _f)     # at Bill's right, a step behind (20.12.: 2.0 -> 2.9, bodies touched)
DAD_H = tuple(np.array(BILL_HELD) - 3.2 * _r - 1.3 * _f)      # at Bill's left (20.12.: 2.3 -> 3.2)
REL = 1.4                                                       # how far they step back when released


def holders(t, grip_k=1.0, back=0.0, lean=0.0):
    """Dad and Tiko at Bill's sides. grip_k 1 = one hand on Bill's arm + one under the dino; 0 = both hands up under the dino."""
    out = []
    for fig, pos, up, grab_side, mk in ((DAD, DAD_H, "l", "r", adult), (TIKO, TIKO_H, "r", "l", kid)):
        p_ = np.array(pos) - back * _f * REL + back * (np.array(pos) - np.array(BILL_HELD)) * 0.25
        yaw = yaw_to(*p_, *BILL_HELD)
        p = mk(fig, t, [(0.0, "neutral")], float(p_[0]), float(p_[1]), yaw, y=VY)
        pg = grab(carry_one(dict(p), up), grab_side)
        pg["body_lean"] = 6.0 * lean
        p = blend_pose(carry(dict(p)), pg, grip_k)            # 20.12.: hands let go over a few frames, never in one
        out.append((fig, p))
    return out


class V6(Garden):
    continuity_ok = {("lava", "POP-IN")}                              # the lava tongue starts at the cone foot
    name, dur, T0 = "V6", 3.72, 56.95
    SHAKE = ((0.0, 3.72, 0.06),)

    @property
    def t_order(self):
        return word_t("own", self.T0) - 0.26

    @property
    def CAM(self):
        to = self.t_order
        # over the worker's shoulder (camera stays inside the garden): Bill frontal, a holder at each arm
        return cam(("STATIC", 0.0, 1.5, (BILL_HELD[0], VY + 10.0, BILL_HELD[1]), dict(dist=_V6A[2], fov=40, azim=BILL_YAW + _V6A[0], elev=_V6A[1])),
                   ("STATIC", 1.5, to - 0.05, (-5.9, VY + 8.6, -3.0), dict(dist=14.0, fov=38, azim=BILL_YAW + 70.0, elev=2.0)),  # the gap
                   ("COMEDIC_PUNCH_IN", to - 0.05, self.dur, Face("tiko"), dict(dist=16.0, fov=38, azim=BILL_YAW,
                                                                                                   elev=3.0, snap_at=0.0, snap=0.1,
                                                                                                   zoom=0.85)),
                   floor=VY + 1.0)

    @property
    def acting(self):
        to = self.t_order
        reach = dict(ra=98.0, la=92.0, rbend=8.0, lbend=16.0, body_lean=-17.0, hpitch=7.0)
        return dict(bill=dict(moves=[pose_seq((0.0, reach, 0.0), (0.9, dict(reach, ra=104.0, body_lean=-20.0), 0.3),
                                              (1.7, dict(reach, ra=96.0, body_lean=-15.0), 0.3), (2.3, dict(reach, ra=105.0,
                                              body_lean=-21.0), 0.2), (to + 0.1, dict(reach, body_lean=-4.0, hpitch=-2.0), 0.6))],
                              faces=[(0.0, "_strain"), (to + 0.05, "_wide", 0.12), (to + 0.6, "_hurt", 0.3)]),
                    worker=dict(faces=[(0.0, "_eager"), (to + 0.2, "_flat", 0.3)]),
                    dad=dict(faces=[(0.0, "_strain")]),
                    tiko=dict(moves=[pose_seq((to + 0.05, dict(hroll=6.0), 0.6))],
                              faces=[(0.0, "_strain"), (to + 0.05, "_flat", 0.15)]))

    @property
    def life2(self):
        to = self.t_order
        return dict(look={"bill": life2.gaze_keys([(0.0, "worker"), (to + 0.1, "tiko", 0.2)]), "dad": "bill",
                          "tiko": life2.gaze_keys([(0.0, "bill"), (to, (TIKO_H[0] + 30.0 * _f[0], VY + 10.0, TIKO_H[1] + 30.0 * _f[1]), 0.2)]),
                          "worker": "bill"})

    def cast(self, t):
        strain = 0.5 + 0.5 * math.sin(t * 6.5)
        stop = 1.0 - ss(self.t_order, self.t_order + 0.4, t)
        bx = BILL_HELD[0] + 0.35 * _f[0] * strain * stop
        bz = BILL_HELD[1] + 0.35 * _f[1] * strain * stop
        pb = adult(BILL, t, [(0.0, "smug")], bx, bz, BILL_YAW, y=VY)
        pb["hold_r"] = kit.hold_world(P_cash, BILL_YAW, (0, 0.2, 0.4))
        pw = adult(WORKER, t, [(0.0, "neutral")], *WK6, yaw_to(*WK6, *BILL_HELD), y=VY)
        pw.update(ra=80.0, rbend=12.0, lock_r=True)                    # his open hand, waiting
        return [(BILL, pb), (WORKER, pw)] + holders(t, 1.0, lean=0.6 + 0.4 * strain * stop)

    def more(self, sc, t):
        dino_between(sc, self.info, "dad", "tiko", t=t)

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.fx(img, c, t, steam=False)
        img = tags(img, c, info, CARD_TAGS(), t)
        to = self.t_order
        if 1.5 <= t < to and "bill" in info.get("info", info):         # the gap the money never crosses
            img = sticker(img, (540, 300), "FULL PRICE?", 56, (255, 255, 255), (40, 40, 220), popk(t, 1.55, 0.15), -6)
        if t >= to - 0.05:
            img = sticker(img, (540, 330), "ORDER:\nNEVER LET ME PAY\nFULL PRICE", 50, (40, 30, 10), (60, 200, 250),
                          popk(t, to - 0.05, 0.2), -3)
        return img


# ---------------------------------------------------------------- V7 (lava into the pool, the release: hands open at once)
class V7(Garden):
    name, dur, T0 = "V7", 2.87, 60.67
    SHAKE = ((T_POOL - 60.67 - 0.05, T_POOL - 60.67 + 0.7, 0.5),)

    @property
    def t_free(self):
        return word_t("Youre", self.T0)

    @property
    def CAM(self):
        tf = self.t_free
        return cam(("STATIC", 0.0, tf - 0.08, (POOL[0] + 0.5, VY + 4.5, -21.0), dict(dist=28.0, fov=40, azim=18.0, elev=10.0)),
                   ("STATIC", tf - 0.08, self.dur, (-2.4, VY + 9.0, -6.0), dict(dist=33.0, fov=40, azim=0.0, elev=4.0)),   # 20.12.: 0 (was 10): the three side by side; tested -28 fence, -12 pillar, 30 pillar
                   floor=VY + 1.0)

    @property
    def acting(self):
        tf = self.t_free
        tb = word_t("Both", self.T0)
        give = dict(ra=150.0, la=150.0, rsplay=40.0, lsplay=40.0, rbend=20.0, lbend=20.0, body_lean=6.0, hpitch=-8.0, pelvis_y=-0.25)
        return dict(bill=dict(moves=[pose_seq((tf - 0.2, "deflate", 0.0), (tf + 0.05, give, 0.5), (tb + 0.4, dict(give, ra=120.0,
                                                                                                            la=120.0), 0.5))],
                              faces=[(0.0, "_aghast"), (tf, "_scream", 0.06)]),
                    dad=dict(moves=[(tf + 0.3, "take", dict(amp=0.6))], faces=[(0.0, "_wide"), (tb, "_hope", 0.2)]),
                    tiko=dict(moves=[(tf + 0.35, "take", dict(amp=0.6))], faces=[(0.0, "_wide"), (tb + 0.2, "_beam", 0.2)]))

    life2 = dict(look={"bill": life2.gaze_keys([(0.0, (POOL[0], VY + 2.0, POOL[1])), (1.4, "dad", 0.2), (2.1, "tiko", 0.2)]),
                       "dad": life2.gaze_keys([(0.0, "bill"), (2.2, "tiko", 0.2)]),
                       "tiko": life2.gaze_keys([(0.0, (POOL[0], VY + 2.0, POOL[1])), (1.3, "bill", 0.2), (2.3, "dad", 0.2)])})

    def cast(self, t):
        tf = self.t_free
        rel = t >= tf + 0.25                                          # the order is gone: their hands open at once
        pb = adult(BILL, t, [(0.0, "smug")], *BILL_HELD, BILL_YAW if not rel else lerp(BILL_YAW, 10.0, ss(tf + 0.25, tf + 0.6, t)), y=VY)
        return [(BILL, pb)] + holders(t, 1.0 - ss(tf + 0.25, tf + 0.45, t), back=ss(tf + 0.25, tf + 0.6, t), lean=0.5)

    def more(self, sc, t):
        dino_between(sc, self.info, "dad", "tiko", t=t)

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.fx(img, c, t)
        A = self.T0 + t
        if T_POOL - 0.1 <= A < T_POOL + 1.2:                          # the contact: a hot flash where lava meets water
            (x, y), z = c.world_to_screen(np.array([VOLC[0] + 0.5, VY + 0.6, POOL[1] - 4.3]))
            if z > 0:
                img = vfx.glow(img, (x, y), 130, (120, 220, 255), 0.6 * max(0.0, 1.0 - (A - T_POOL) / 1.2), streak=0.4)
            img = sticker(img, (540, 360), "TSSSSS!", 66, (255, 255, 255), (40, 120, 230), popk(A, T_POOL - 0.05, 0.12), -8)
        tf, tb = self.t_free, word_t("Both", self.T0)
        freed = t >= tf + 0.3
        img = tags(img, c, info, [("bill", BILL_TAG, 0.0, 40), ("tiko", "$0", 0.0 if freed else 1.0, 44),
                                  ("dad", DAD_TAG, 0.0 if freed else 1.0, 44)], t)
        for nm, t0 in (("dad", tf + 0.3), ("tiko", tb + 0.05)):
            if t >= t0 and nm in info.get("info", info):
                (x, y), _ = c.world_to_screen(head_world(info, nm) + np.array([0, 5.2, 0]))
                img = free_stamp(img, (x, y), popk(t, t0, 0.15))
        return img


# ---------------------------------------------------------------- E1 (drop, a look, the run)  +  E1H (home at 5:58)
GATE = (1.0, 16.0)


def runner(t0, start, end, speed, u):
    s = np.array(start, float); e = np.array(end, float)
    d = e - s; L = float(np.hypot(*d))
    return s + d / L * min(L, speed * max(0.0, u - t0))


class E1(Garden):
    name, dur, T0 = "E1", 1.91, 63.54
    SHAKE = ((0.0, 1.91, 0.12),)
    SPEED = 9.0

    @property
    def t_drop(self):
        return word_t("left", self.T0)

    @property
    def t_run(self):
        return word_t("ran", self.T0) - 0.55

    def starts(self):
        return [tuple(np.array(p) - _f * REL + (np.array(p) - np.array(BILL_HELD)) * 0.25) for p in (DAD_H, TIKO_H)]

    @property
    def CAM(self):
        tr = self.t_run
        sd, st = self.starts()

        def subj(t):
            a = runner(tr, sd, GATE, self.SPEED, t); b = runner(tr, st, (GATE[0] + 3.0, GATE[1]), self.SPEED, t)
            m = (a + b) / 2
            return (float(m[0]), VY + 8.0, float(min(m[1], 1.0)))
        return cam(("STATIC", 0.0, tr, (-4.0, VY + 7.5, -7.5), dict(dist=30.0, fov=40, azim=10.0, elev=6.0)),
                   ("DYNAMIC_TRACKING", tr, self.dur, subj, dict(dist=28.0, fov=40, azim=70.0, elev=4.0)), floor=VY + 1.0)

    @property
    def acting(self):
        td = self.t_drop
        return dict(dad=dict(moves=[(td + 0.1, "startle", dict(amp=0.5))], faces=[(0.0, "_wide"), (td + 0.35, "_beam", 0.15)]),
                    tiko=dict(moves=[(td + 0.1, "startle", dict(amp=0.5))], faces=[(0.0, "_wide"), (td + 0.35, "_beam", 0.15)]),
                    bill=dict(moves=[pose_seq((0.0, "deflate", 0.0))], faces=[(0.0, "_hurt")]))

    @property
    def life2(self):
        td = self.t_drop
        return dict(look={"dad": life2.gaze_keys([(0.0, (VOLC[0], VY + 8.0, VOLC[1])), (td + 0.3, "tiko", 0.15)]),
                          "tiko": life2.gaze_keys([(0.0, (VOLC[0], VY + 8.0, VOLC[1])), (td + 0.3, "dad", 0.15)]),
                          "bill": (VOLC[0], VY + 8.0, VOLC[1])})

    def cast(self, t):
        tr = self.t_run
        sd, st = self.starts()
        pb = adult(BILL, t, [(0.0, "_hurt")], *BILL_HELD, 10.0, y=VY, pelvis_y=-0.25)
        if t < self.t_drop:
            return [(BILL, pb)] + [(f, carry(m(f, t, [(0.0, "neutral")], *p, yaw_to(*p, *BILL_HELD), y=VY)))
                                   for f, p, m in ((DAD, sd, adult), (TIKO, st, kid))]
        if t < tr:                                                     # arms come down, they look at each other
            return [(BILL, pb), (DAD, adult(DAD, t, [(0.0, "neutral")], *sd, yaw_to(*sd, *st), y=VY)),
                    (TIKO, kid(TIKO, t, [(0.0, "neutral")], *st, yaw_to(*st, *sd), y=VY))]
        u = t - tr
        return [(BILL, pb), (DAD, walk(DAD, u, kit.route(sd, GATE, [(BILL_HELD[0] - 2.2, BILL_HELD[1] - 2.2, BILL_HELD[0] + 2.2, BILL_HELD[1] + 2.2)]),
                                  self.SPEED, face="_beam", y=VY)),                     # 20.12.: around Bill, not through him
                (TIKO, walk(TIKO, u, kit.route(st, (GATE[0] + 3.0, GATE[1]), [(BILL_HELD[0] - 2.2, BILL_HELD[1] - 2.2, BILL_HELD[0] + 2.2,
                                                                    BILL_HELD[1] + 2.2)]), self.SPEED, face="_beam", y=VY))]

    def more(self, sc, t):
        td = self.t_drop
        sd, st = self.starts()
        if t < td:
            dino_between(sc, self.info, "dad", "tiko", t=t)
            return
        # 20.12.: the fall starts EXACTLY where it was carried at the drop (state taken from the shot itself), then gravity
        if "_drop0" not in self.__dict__:
            keep = self.info
            _, I0 = self.scene(td - 1e-3)
            self.info = keep
            self.__dict__["_drop0"] = dino_carry(I0, "dad", "tiko", td - 1e-3)
        mid, yaw, pitch, sway = self._drop0
        # 21.12.: it tips over BACKWARDS (away from Bill and the two) and lands on its feet behind them - no body overlap
        y0, yr, g = mid[1] + 0.55, VY + 4.75, 45.0
        tg = math.sqrt(max(0.0, y0 - yr) / g) + 0.12                   # time to hit the lawn
        tau = t - td
        k = ss(0.0, tg, tau)
        y = max(yr, y0 - g * tau * tau)
        land = max(0.0, tau - tg)
        rock = 5.0 * math.sin(land * 16) * math.exp(-land * 6) if tau > tg else 0.0
        tgt = np.array(BILL_HELD) - 9.3 * _f
        x = lerp(mid[0], tgt[0], k); z = lerp(mid[2], tgt[1], k)
        yw = yaw + ((BILL_YAW + 180.0 - yaw + 180.0) % 360.0 - 180.0) * k
        P_dino(sc, Mt(x, y, z) @ My(yw) @ Mx(-pitch * (1 - k) + rock) @ Mz(sway * (1 - k)), s=0.62)

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.fx(img, c, t)
        return tags(img, c, info, [("tiko", "$0", 0.0, 44), ("dad", DAD_TAG, 0.0, 44)], t)


# ================================================================ kitchen, night (review: figures first, the lamp hung higher)
TK_E, DAD_E = (2.2, -5.5), (-3.6, -5.4)          # 20.12.: Tiko 0.5 back, his hand was in the table top (E3)
CAKE = (-0.7, -2.4)
DOOR_IN = (-13.0, 6.0)
TABLE_R = (-3.6, -3.2, 3.6, 3.2)                      # kitchen table footprint (x0, z0, x1, z1)


def kitchen_party_set(sc):
    """EP008 kitchen with the pendant lamp hung high (out of the figure shots): same room, same table."""
    w8.kitchen_set(sc)
    drop = {(40, 40, 44), (244, 200, 92), (510, 496, 452)}
    sc.prims = [p for p in sc.prims if not (p[10] is False and tuple(int(v) for v in p[5]) in drop)]
    sc.add("cyl", (0.1, 0.1, 3.0, 8), Mt(0, 22.5, 0), (40, 40, 44), 0.6, shadow=False)
    sc.add("cyl", (0.6, 1.6, 1.2, 20), Mt(0, 20.6, 0), (244, 200, 92), 0.7, shadow=False)


class KitN(Kit):
    set_name = "ep9_kitchen_party_v1"
    night = True
    hour = 6.0
    film = dict(focus="tiko")
    candles = 1.0

    def build_set(self, sc):
        kitchen_party_set(sc)

    def lit(self, t):
        return self.candles

    @property
    def light(self):
        lit = self.lit(getattr(self, "_t", 0.0))
        return w8.with_points(w8.L_KITCHEN_N, [w8.PENDANT, ((CAKE[0], TB["top"] + 4.6, CAKE[1]), (1.0, 0.7, 0.4), 1.6 * lit, 16.0)])

    def more2(self, sc, t):
        self._t = t
        party_hat(sc, self.info, "tiko", t, -1.0)
        P_cake(sc, Mt(CAKE[0], TB["top"], CAKE[1]), lit=self.lit(t), t=t)

    def cast(self, t):
        return [(TIKO, kid(TIKO, t, [(0.0, "neutral")], *TK_E, 8.0, y=FY)),
                (DAD, adult(DAD, t, [(0.0, "smile")], *DAD_E, 30.0, y=FY))]


import os as _os
_V6A = [float(x) for x in _os.environ.get('V6A', '-12,16,26').split(',')]
TWO = dict(dist=22.0, fov=40, azim=0.0, elev=9.0)                    # the two at the table, lamp out of frame


class E1H(KitN):
    """5:58 PM - they burst in, breathless, just in time."""
    name, dur, T0 = "E1H", 1.30, 65.45
    hour = 5.97
    candles = 0.0
    CAM = cam(("STATIC", 0.0, 1.30, (-0.7, FY + 9.4, -3.5), dict(dist=24.0, fov=42, azim=0.0, elev=10.0)), floor=FY + 1.0)
    acting = dict(dad=dict(moves=[pose_seq((0.95, dict(body_lean=-9.0, hpitch=6.0, pelvis_y=-0.08), 0.3))], faces=[(0.0, "_beam")]),
                  tiko=dict(moves=[pose_seq((1.0, dict(body_lean=-8.0, hpitch=5.0, pelvis_y=-0.06), 0.25))], faces=[(0.0, "_beam")]))
    life2 = dict(look={"dad": "tiko", "tiko": life2.gaze_keys([(0.0, None), (1.0, (-11.0, 17.5, -13.6), 0.3)])})   # 20.12.: no gaze while running (head whipped)

    def cast(self, t):
        if t < 0.92:
            # they burst in from the left BEHIND the table; kit.route keeps both clear of table and cake
            return [(DAD, walk(DAD, t, kit.route((DAD_E[0] - 6.0, DAD_E[1]), DAD_E, [TABLE_R]), 9.4, face="_beam", y=FY)),
                    (TIKO, walk(TIKO, t, kit.route((TK_E[0] - 6.0, TK_E[1]), TK_E, [TABLE_R]), 9.4, face="_beam", y=FY))]
        k = ss(0.92, 1.22, t)                                         # they turn from the run into the table (no yaw snap)
        return [(TIKO, kid(TIKO, t, [(0.0, "neutral")], *TK_E, lerp(90.0, 8.0, k), y=FY)),
                (DAD, adult(DAD, t, [(0.0, "smile")], *DAD_E, lerp(90.0, 30.0, k), y=FY))]

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.banner(img, c, t)
        img = tags(img, c, info, [("dad", DAD_TAG, 0.0, 44), ("tiko", "$0", 0.0, 44)], t)
        return sticker(img, (540, 300), "5:58 PM", 76, (255, 255, 255), (40, 40, 220), popk(t, 0.05), 5,
                       1.0 + 0.05 * math.sin(t * 12))


SWAY = [dict(ra=60.0, la=60.0, rsplay=40.0, lsplay=40.0, rbend=50.0, lbend=50.0, body_lean=4.0, hpitch=-6.0, hroll=6.0),
        dict(ra=70.0, la=55.0, rsplay=45.0, lsplay=35.0, rbend=40.0, lbend=60.0, body_lean=5.0, hpitch=-7.0, hroll=-6.0)]


class E2(KitN):
    """Dad sings, off-key. Tiko: annoyed ... then the smile he cannot hide (close reaction)."""
    name, dur, T0 = "E2", 3.67, 66.75
    CAM = cam(("STATIC", 0.0, 2.0, (-0.7, FY + 10.0, -4.8), TWO),
              ("EMOTIONAL_PUSH_IN", 2.0, 3.67, Face("tiko"), dict(dist=16.0, fov=38, azim=22.0, elev=2.0, push=0.08)),
              floor=FY + 1.0)

    @property
    def acting(self):
        s0 = MASTER["sing"][0] - self.T0
        return dict(dad=dict(moves=[pose_seq(*[(s0 + 0.6 * k, SWAY[k % 2], 0.3) for k in range(6)])], faces=[(0.0, "_sing")]),
                    tiko=dict(moves=[pose_seq((0.4, dict(body_lean=1.5, hpitch=-3.0, hroll=4.0), 0.8), (1.4, "unimpressed", 0.5), (2.5, dict(hroll=-5.0, hpitch=2.0, twist=6.0), 0.5))],
                              faces=[(0.0, "_flat"), (1.2, "_cringe", 0.4), (2.3, ("_hide", 0.6), 0.4), (2.9, "_hide", 0.4)]))

    life2 = dict(look={"dad": (0.0, 14.0, 30.0), "tiko": life2.gaze_keys([(0.0, "dad"), (2.4, (9.0, 8.0, 20.0), 0.4)])})

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.banner(img, c, t)
        s0, s1 = MASTER["sing"][0] - self.T0, MASTER["sing"][1] - self.T0
        if s0 <= t <= s1 + 0.6 and t < 2.0:
            (mx, my), _ = c.world_to_screen(head_world(info, "dad", up=0.3))
            img = notes(img, (mx, my), t, s0, n=5, sour=True, seed=4)
        return tags(img, c, info, [("dad", DAD_TAG, 0.0, 44), ("tiko", "$0", 0.0, 44)], t)


class E3(KitN):
    name, dur, T0 = "E3", 2.23, 70.42

    @property
    def t_buy(self):
        return word_t("bought", self.T0) + 0.1

    @property
    def CAM(self):
        tz = word_t("Zero", self.T0)
        return cam(("STATIC", 0.0, tz - 0.05, (-0.7, FY + 10.0, -4.8), TWO),
                   ("EMOTIONAL_PUSH_IN", tz - 0.05, self.dur, Face("tiko"), dict(dist=16.0, fov=38, azim=18.0,
                                                                                                elev=2.0, push=0.12)),
                   floor=FY + 1.0)

    @property
    def acting(self):
        tb = self.t_buy
        tap = dict(ra=150.0, rsplay=-25.0, rbend=25.0, twist=-14.0, body_lean=-4.0, hpitch=-2.0)
        return dict(dad=dict(moves=[pose_seq((tb - 0.35, dict(tap, ra=100.0), 0.0), (tb, tap, 0.25), (tb + 0.6, "rest", 0.6))],
                             faces=[(0.0, "_soft"), (tb + 0.1, "_beam", 0.32)]),
                    tiko=dict(moves=[(tb + 0.05, "take", dict(amp=0.5))],
                              faces=[(0.0, "_flat"), (tb + 0.05, "_wide", 0.18), (tb + 0.6, "_hide", 0.4)]))

    life2 = dict(look={"dad": "tiko", "tiko": life2.gaze_keys([(0.0, "dad"), (0.35, (TK_E[0], 16.0, TK_E[1]), 0.15),
                                                                (1.2, "dad", 0.3)])})

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.banner(img, c, t)
        tb = self.t_buy
        img = tags(img, c, info, [("dad", DAD_TAG, 0.0, 44), ("tiko", "$0", max(0.0, t - tb), 50)], t)
        if t >= tb + 0.2 and "tiko" in info.get("info", info):
            (x, y), _ = c.world_to_screen(head_world(info, "tiko") + np.array([0, 4.4, 0]))
            img = sticker(img, (x + 150, y - 60), "♥", 70, (255, 255, 255), (120, 80, 240), popk(t, tb + 0.2, 0.2), -10)
        return img


class E4(KitN):
    continuity_ok = {("cake", "TELEPORT")}                            # the candle flames go out
    name, dur, T0 = "E4", 4.20, 72.65

    @property
    def t_blow(self):
        return word_t("wish", self.T0) + 0.25

    def lit(self, t):
        return 1.0 - ss(self.t_blow + 0.05, self.t_blow + 0.25, t)

    @property
    def CAM(self):
        tf, tb = word_t("Id", self.T0), self.t_blow
        return cam(("STATIC", 0.0, tb - 0.45, (-0.7, FY + 10.0, -4.8), TWO),                                    # the order
                   ("STATIC", tb - 0.45, tf - 0.1, (0.6 * CAKE[0] + 0.4 * TK_E[0], FY + 8.6, (CAKE[1] + TK_E[1]) / 2),  # the candles
                    dict(dist=19.0, fov=40, azim=42.0, elev=3.0)),
                   ("EMOTIONAL_PUSH_IN", tf - 0.1, self.dur, Face("tiko"), dict(dist=17.5, fov=38, azim=20.0,
                                                                                               elev=2.0, push=0.25)),
                   floor=FY + 1.0)

    @property
    def acting(self):
        to, tb = word_t("order", self.T0), self.t_blow
        offer = dict(ra=70.0, rsplay=30.0, rbend=20.0, twist=-8.0, body_lean=-2.0)
        lean = dict(body_lean=-12.0, hpitch=10.0)
        return dict(dad=dict(moves=[pose_seq((to - 0.2, offer, 0.6), (tb + 0.4, "rest", 0.5))],
                             faces=[(0.0, "_beam"), (tb + 0.3, "_soft", 0.3)]),
                    tiko=dict(moves=[pose_seq((tb - 0.35, lean, 0.4), (tb + 0.5, dict(body_lean=0.0, hpitch=0.0), 0.3))],
                              faces=[(0.0, "_flat"), (tb - 0.1, "_kiss", 0.08), (tb + 0.35, "_flat", 0.15),
                                     (word_t("free", self.T0) - 0.3, "_soft", 0.4)]))

    @property
    def life2(self):
        tf = word_t("Id", self.T0)
        return dict(look={"dad": "tiko", "tiko": life2.gaze_keys([(0.0, "dad"), (1.0, (CAKE[0], TB["top"] + 4.0, CAKE[1]), 0.2),
                                                                  (tf, (TK_E[0] + 3.0, 10.4, 40.0), 0.3)])})

    def overlays(self, img, t, info):
        c = info["cam"]
        img = self.banner(img, c, t)
        tm, tb = word_t("Make", self.T0), self.t_blow
        if tm - 0.05 <= t < tb - 0.45:
            img = sticker(img, (540, 330), "ORDER #1:\nMAKE A WISH", 54, (40, 30, 10), (60, 200, 250), popk(t, tm - 0.05, 0.2), -3)
        if t >= tb + 0.1:
            img = vfx.particles(img, c, t, n=14, seed=41, life=1.8, emit=vfx.emit_sphere((CAKE[0], TB["top"] + 4.2, CAKE[1]), 1.1),
                                vel=(0.2, 2.0, 0.0), spread=0.1, rise=0.4, turb=0.3, size=0.05, size_end=0.18, mode="dark",
                                cols=((0.0, (150, 150, 156)), (1.0, (190, 190, 196))), alpha=0.6, t0=tb + 0.1)
        return tags(img, c, info, [("dad", DAD_TAG, 0.0, 44), ("tiko", "$0", 1.0, 48)], t)


SHOTS = [V3(), V4(), V5(), V6(), V7(), E1(), E1H(), E2(), E3(), E4()]
