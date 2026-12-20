"""EP009 hook H3N (18.12.2026): H3M rebuilt with System 1 (engine/life2.py) and System 2 (engine/cinecam.py), 6.9 s.
VO (placeholder, scratchpad ep9vo/H3N.json): "In this BIZARRE world, everyone has a price tag. A billionaire just threw a
million dollars at me. Mine still says zero."  The line "I always thought that meant I'm worth nothing." moves after the hook.

Five set-ups in one shot (hard cuts inside the camera plan):
  A 0.00-2.30  medium on Tiko in the money storm, $0 tag, signature M at 0.50 (slow orbit, foreground bills)
  B 2.30-3.55  reveal over Tiko's shoulder: the billionaire with a money blower (aim swings from Tiko to him)
  C 3.55-4.72  low two-shot in depth, numbers pop $10,000 / $100,000 / $1,000,000 (slow orbit)
  D 4.72-5.62  punch-in on Tiko's tag: it rolls like a slot machine, snaps back to $0 on "Mine"
  E 5.62-6.90  emotional push-in: the money settles, his shoulders drop, he looks down at the pile"""
import math

import numpy as np

import kit
import signature
import sysui
import cinecam as CC
import w9
from w9 import TIKO, BILL, PASSER, WY, ss, _cam, lerp, Mt, My, Mx, Mz, Ms, stand, simple, price_tag, head_world, P_cash
from h5 import SMALL

DUR = 6.90
T_SIG = 0.50                                     # BIZARRE starts at 0.551 s
TA_, TB, TC, TD, TE = 0.0, 2.30, 3.55, 4.72, 5.62
T_POPS = (3.70, 4.00, 4.22)                      # "...threw a million" (million = 4.17 s)
POPS = ("$10,000", "$100,000", "$1,000,000")
T_ROLL0, T_ROLL1 = 4.78, 5.30                    # the tag rolls, snaps back to $0 on "Mine" (5.305 s)
T_STOP = 5.00                                    # the blower stops
T_SLUMP = 6.05                                   # after "zero." his shoulders drop
PRE = 1.2                                        # the stream already runs at frame 0
BILL_P, BILL_YAW = (-6.0, -4.0), 56.0
TK_P, TK_YAW = (5.0, 3.5), -95.0
PASS_P = (23.0, -8.0)
BILL_TAG, TK_SIZE, BILL_SIZE = "$9,999,999,999", 68, 52


def tiko_head(t=0.0):
    return (TK_P[0], WY + 7.77, TK_P[1])


def bill_head(t=0.0):
    return (BILL_P[0], WY + 7.77, BILL_P[1])


# ---------------------------------------------------------------- money: light paper with drag and flutter
NOZZLE = (BILL_P[0] + 5.6 * math.sin(math.radians(BILL_YAW)), WY + 6.2, BILL_P[1] + 5.6 * math.cos(math.radians(BILL_YAW)))
RATE = 46.0                                      # bills per second out of the blower
G, VT, TAU_V, TAU_H = 98.0, 13.0, 0.14, 0.38     # 1 unit ~ 10 cm: g, terminal fall speed, vertical / horizontal drag times


def _r(k, s):
    return (math.sin(k * 12.9898 + s * 4.1414) * 43758.5453) % 1.0


def _traj(k, u):
    """Position of bill k u seconds after it left the nozzle (closed form, linear drag), plus flutter and spin."""
    aim = np.array([TK_P[0], WY + 5.5, TK_P[1]]) - np.array(NOZZLE)
    aim /= np.linalg.norm(aim)
    side = np.array([-aim[2], 0.0, aim[0]])
    v0 = aim * (52.0 + 18.0 * _r(k, 1)) + side * (_r(k, 2) - 0.5) * 22.0 + np.array([0, 8.0 + 14.0 * _r(k, 3), 0])
    v0[2] += 7.0 * (_r(k, 4) - 0.35)                                   # some fly toward the camera side (foreground)
    eh, ev = 1 - math.exp(-u / TAU_H), 1 - math.exp(-u / TAU_V)
    x = NOZZLE[0] + v0[0] * TAU_H * eh
    z = NOZZLE[2] + v0[2] * TAU_H * eh
    y = NOZZLE[1] - VT * u + (v0[1] + VT) * TAU_V * ev                 # rises a little, then sinks at terminal speed
    slow = eh                                                          # once the push is gone, the paper flutters
    ph = _r(k, 5) * 6.28
    w = 5.5 + 3.0 * _r(k, 6)
    x += 1.3 * slow * math.sin(w * u + ph)
    z += 0.9 * slow * math.cos(0.8 * w * u + ph)
    rock = 38.0 * slow * math.cos(w * u + ph)                          # tilt follows the swing
    spin = (360.0 + 300 * _r(k, 7)) * u * (1 - 0.7 * slow) + 360 * _r(k, 8)
    return np.array([x, y, z]), rock, spin


def bill_state(k, tt):
    """(pos, rock, spin, landed) at scene time tt (shifted by PRE). Landed bills lie flat where they touched down."""
    t0 = k / RATE
    u = tt - t0
    if u < 0:
        return None
    floor = WY + 0.04 + 0.03 * _r(k, 9)
    if u > 0.25:                                                       # find the touchdown (coarse search, then refine)
        lo = None
        for i in range(1, 50):
            uu = 0.25 + i * 0.06
            if uu > u:
                break
            if _traj(k, uu)[0][1] <= floor:
                lo = uu
                break
        if lo is not None:
            a, b = lo - 0.06, lo
            for _ in range(6):
                m = 0.5 * (a + b)
                if _traj(k, m)[0][1] <= floor:
                    b = m
                else:
                    a = m
            p, rock, spin = _traj(k, b)
            p[1] = floor
            return p, 0.0, spin, True
    p, rock, spin = _traj(k, u)
    return p, rock, spin, False


def P_blower(sc, M_, owner="blower"):
    """Leaf blower that shoots money: gold body, black tube along local +z."""
    sc.add("box", (1.7, 1.7, 2.4, 0.4), M_, (230, 180, 40), 0.6, owner=owner)
    sc.add("box", (0.5, 1.0, 0.5, 0.1), M_ @ Mt(0, 1.2, -0.3), (30, 30, 34), 0.5, owner=owner)
    sc.add("cyl", (0.45, 0.6, 4.6, 16), M_ @ Mt(0, -0.2, 3.3) @ Mx(90), (34, 34, 38), 0.5, owner=owner)
    sc.add("cyl", (0.66, 0.66, 0.3, 16), M_ @ Mt(0, -0.2, 5.6) @ Mx(90), (230, 180, 40), 0.6, owner=owner)


# ---------------------------------------------------------------- camera plan (System 2)
def _tk_mid(t):
    return (TK_P[0], WY + 6.4, TK_P[1])


CAM = CC.CineCam([
    CC.Seg("SLOW_ORBIT", TA_, TB, (TK_P[0], WY + 6.1, TK_P[1]), dist=23.0, fov=38, azim=-44.0, elev=7.0, rate=3.0, side=-0.5),
    CC.Seg("DRAMATIC_REVEAL", TB, TC, (BILL_P[0], WY + 6.0, BILL_P[1]), dist=38.0, fov=28, azim=38.0, elev=7.0, rate=12.0,
           side=1.5, move=1.0, rise=2.5, pull=0.08, from_aim=(-1.5, WY + 7.0, -1.0), swing=1.0),
    CC.Seg("SLOW_ORBIT", TC, TD, (-0.5, WY + 6.5, -0.3), dist=31.0, fov=42, azim=32.0, elev=4.0, rate=-3.5),
    CC.Seg("COMEDIC_PUNCH_IN", TD, TE, (TK_P[0], WY + 7.4, TK_P[1]), dist=21.0, fov=40, azim=-38.0, elev=5.0,
           snap_at=0.04, snap=0.14, zoom=0.66, focus=(TK_P[0], WY + 8.0, TK_P[1])),
    CC.Seg("EMOTIONAL_PUSH_IN", TE, DUR, (TK_P[0], WY + 8.4, TK_P[1]), dist=21.0, fov=32, azim=-62.0, elev=4.0, rate=0.3,
           push=0.18),
], floor=WY + 1.2)


class H3N(w9.Street9):
    name, dur = "H3N", DUR
    film = dict(focus="tiko")
    # System 1: gaze, reactions, per-character body language (bill: wide, chest out, chin up - see life2.NAMED)
    life2 = dict(
        look={"tiko": lambda t: bill_head() if t < T_ROLL0 - 0.1 else
              ((TK_P[0] - 0.3, WY + 13.5, TK_P[1] + 0.5) if t < T_SLUMP - 0.1 else (TK_P[0] - 2.0, WY + 0.2, TK_P[1] + 3.0)),
              "bill": lambda t: tiko_head() if t < T_ROLL0 else (TK_P[0], WY + 12.0, TK_P[1]),
              "passer": lambda t: (TK_P[0], WY + 6.0, TK_P[1]) if t > 0.6 else None},
        events=[(TB - 0.05, "flinch", NOZZLE, 0.7, ("tiko",)), (TC + 0.1, "laugh", None, 1.0, ("bill",)),
                (T_ROLL1, "startle", None, 0.8, ("tiko", "bill")), (T_SLUMP, "slump", None, 1.0, ("tiko",)),
                (1.4, "notice", NOZZLE, 0.6, ("passer",))],
        calm={"tiko": [(T_SLUMP + 0.35, DUR)]})

    # ---- the billionaire: wide, proud, laughing; the blower kicks back in his hands
    def bill_pose(self, t):
        face = [(0.0, "smug"), (TC + 0.05, "laugh"), (T_ROLL1 + 0.05, "shock")]
        pb = simple(t, face, x=BILL_P[0], z=BILL_P[1], yaw=BILL_YAW, y=WY)
        blow = 1 - ss(T_STOP, T_STOP + 0.25, t)
        kick = blow * (2.2 * kit.M.noise(t, 71, 9.0) + 1.2 * kit.M.noise(t, 72, 17.0))   # recoil: irregular, not a sine
        pb.update(ra=80.0 + kick, rbend=22.0, rsplay=-6.0, la=76.0 + 0.8 * kick, lbend=32.0, lsplay=-14.0)
        pb["lean"] = pb.get("lean", 0.0) - 1.5 * blow                      # leans into the blast
        if t >= T_ROLL0:                                                    # stares at the tag, the blower sinks
            s = ss(T_ROLL0, T_ROLL1 + 0.35, t)
            pb.update(ra=lerp(pb["ra"], 42.0, s), la=lerp(pb["la"], 38.0, s))
        pb["lock_l"] = True                                                  # left hand on the blower too
        pb["hold_r"] = kit.hold_world(P_blower, BILL_YAW, (0.4, 0.0, -0.4))
        return pb

    # ---- Tiko: shields against the storm, peeks, hopes when the tag rolls, then gives up
    def tiko_pose(self, t):
        face = [(0.0, "scared"), (TC, "shock"), (T_ROLL0, "starstruck"), (T_ROLL1 + 0.06, "shock"), (T_SLUMP - 0.15, "sad")]
        shield = 1 - ss(TC + 0.2, TC + 0.8, t)                     # arms up in the storm, peek at C
        peek = ss(TC + 0.2, TC + 0.8, t) * (1 - ss(T_ROLL0 - 0.15, T_ROLL0 + 0.15, t))
        hope = ss(T_ROLL0 - 0.1, T_ROLL0 + 0.25, t) * (1 - ss(T_ROLL1, T_ROLL1 + 0.3, t))
        pt = stand(t, SMALL, face, x=TK_P[0], y=WY, z=TK_P[1], yaw=lerp(TK_YAW, -70.0, ss(T_STOP, TE + 0.4, t)))
        # flinches when bundles hit him: small irregular head ducks (instead of a fixed-rate wobble)
        hits = sum(math.exp(-((t - (0.15 + 0.37 * i + 0.09 * math.sin(i * 7.1))) / 0.06) ** 2) for i in range(12))
        pt["hpitch"] = pt.get("hpitch", 0.0) + 3.5 * hits * shield
        ra = lerp(8.0, 64.0, shield) + 18.0 * peek + 10.0 * hope
        la = lerp(7.0, 60.0, shield) + 6.0 * peek - 2.0 * hope
        pt.update(ra=ra, rbend=lerp(16.0, 94.0, shield) + 40.0 * peek, la=la, lbend=lerp(14.0, 96.0, shield) + 10.0 * peek,
                  rsplay=-8.0 + 10.0 * hope, lsplay=-8.0 + 8.0 * hope)
        return pt

    def cast(self, t):
        ps = simple(t, [(0.0, "neutral"), (1.5, "shock")], x=PASS_P[0], z=PASS_P[1], yaw=-30.0, y=WY)
        return [(BILL, self.bill_pose(t)), (TIKO, self.tiko_pose(t)), (PASSER, ps)]

    def props(self, sc, t):
        tt = t + PRE
        n = int(min(tt, T_STOP + PRE) * RATE) + 1
        for k in range(n):
            st = bill_state(k, tt)
            if st is None:
                continue
            p, rock, spin, landed = st
            if landed:
                M_ = Mt(*p) @ My(spin)
            else:
                M_ = Mt(*p) @ My(spin) @ Mz(rock) @ Mx(0.5 * rock)
            P_cash(sc, M_, owner="cash")
        for k in range(26):                                     # the pile that was already there at frame 0
            r = [_r(k, s) for s in (11, 12, 13)]
            P_cash(sc, Mt(TK_P[0] - 4.0 + r[0] * 8, WY + 0.05 + 0.05 * r[2], TK_P[1] - 2.0 + r[1] * 5.5) @ My(r[0] * 360)
                   @ Ms(0.85), owner="cash", n=2)

    def camera(self, t):
        pos, tgt, fov = CAM(t)
        return _cam(list(pos), list(tgt), fov, 0.004)

    def tag_text(self, t):
        if T_ROLL0 <= t < T_ROLL1:
            vals = ("$5", "$80", "$1,200", "$7", "$45,000", "$300", "$9", "$2,000,000", "$60", "$1", "$0.50", "$75",
                    "$3", "$0.10", "$20", "$0.01")
            return vals[int((t - T_ROLL0) * 30) % len(vals)]
        return "$0"

    def overlays(self, img, t, info):
        cam = info["cam"]
        I = info.get("info", info)
        rolling = T_ROLL0 <= t < T_ROLL1
        snap = math.exp(-((t - T_ROLL1) / 0.12) ** 2) if t >= T_ROLL1 - 0.05 else 0.0
        shake = 5.0 * kit.M.noise(t, 5, 22.0) if rolling else 0.0
        if "passer" in I and (t < TB or TC <= t < TD):
            img, _ = price_tag(img, cam, head_world(info, "passer"), "$40", size=44, lift=2.3, t=t, alpha=0.95)
        if "bill" in I:
            img, _ = price_tag(img, cam, head_world(info, "bill"), BILL_TAG, size=BILL_SIZE, lift=2.2, t=t)
        img, tag_xy = price_tag(img, cam, head_world(info, "tiko"), self.tag_text(t), size=int(TK_SIZE * (1 + 0.32 * snap)),
                                lift=2.0, t=t, bob=shake)
        if TC <= t < TD:                                          # the numbers climb up the money stream between them
            for i, (tp, txt, xy) in enumerate(zip(T_POPS, POPS, ((640, 1010), (640, 640), (600, 470)))):
                img = sysui.pop(img, xy, txt, (t - tp) / 0.95, style="red" if i == 2 else "gold", size=78 + 26 * i, rise=50)
        (fx, fy), _ = cam.world_to_screen(np.array(tiko_head()))
        return signature.apply(img, t - T_SIG, "M", (fx, fy))


SHOTS = [H3N()]
