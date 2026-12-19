"""EP009 hook H3R (18.12.2026): copy of H3N (hk9n.py, unchanged) with System 3 (engine/acting.py V2, pose-to-pose)
on top of System 1 (life2, now only gaze/breath/blinks) and the same System 2 camera. Plan: writers/5_acting_TEST.md,
notes and measurements: writers/5_acting_H3R.md.

H3N (18.12.2026): H3M rebuilt with System 1 (engine/life2.py) and System 2 (engine/cinecam.py), 6.9 s.
VO (placeholder, scratchpad ep9vo/H3N.json): "In this BIZARRE world, everyone has a price tag. A billionaire just threw a
million dollars at me. Mine still says zero."  The line "I always thought that meant I'm worth nothing." moves after the hook.

Five set-ups in one shot (hard cuts inside the camera plan):
  A 0.00-2.30  medium on Tiko in the money storm, $0 tag, signature M at 0.50 (slow orbit, foreground bills)
  B 2.30-3.55  reveal over Tiko's shoulder: the billionaire with a money blower (aim swings from Tiko to him)
  C 3.55-4.72  low two-shot in depth, numbers pop $10,000 / $100,000 / $1,000,000 (slow orbit)
  D 4.72-5.62  punch-in on Tiko's tag: it rolls like a slot machine, snaps back to $0 on "Mine"
  E 5.62-6.90  emotional push-in: the money settles, his shoulders drop, he looks down at the pile"""
import copy
import math

import numpy as np

import kit
import life2
import signature
import mfig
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
# QC R4 (8_schnitt): staggered (C camera azim 20): small on the stream, the middle one between the two tags, the
# million alone above both tags - no pop over a face or a tag
POP_XY = ((560, 1060), (430, 480), (560, 290))
T_ROLL0, T_ROLL1 = 4.78, 5.30                    # the tag rolls, snaps back to $0 on "Mine" (5.305 s)
T_STOP = 5.00                                    # the blower stops
T_SLUMP = 6.05                                   # after "zero." his shoulders drop
PRE = 1.2                                        # the stream already runs at frame 0
BILL_P, BILL_YAW = (-6.0, -4.0), 56.0
TK_P, TK_YAW = (5.0, 3.5), -95.0
PASS_P = (23.0, -8.0)
C_AZIM, TK_CHEAT = 20.0, 30.0                  # C camera bearing; Tiko's body opens 30 deg to it from the cut
BILL_TAG, TK_SIZE, BILL_SIZE = "$9,999,999,999", 68, 52


def tiko_head(t=0.0):
    return (TK_P[0], WY + 7.77, TK_P[1])


def bill_head(t=0.0):
    return (BILL_P[0], WY + 7.77, BILL_P[1])


# ---------------------------------------------------------------- money: light paper with drag and flutter
# QC R4: the blower is carried at the hip (ra 52 instead of 80) - at shoulder height its grip sat over Bill's eye like an
# eye patch. The nozzle (stream origin) follows the tube down: hand at WY+5.0 -> tube end WY+4.8.
BILL_RA, BILL_LA = 52.0, 48.0
NOZZLE = (BILL_P[0] + 5.6 * math.sin(math.radians(BILL_YAW)), WY + 4.85, BILL_P[1] + 5.6 * math.cos(math.radians(BILL_YAW)))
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
    # QC R4: C moved from azim 32 (Tiko from behind) to -6 (same side of the line, both cheated open: 3/4 faces)
    CC.Seg("SLOW_ORBIT", TC, TD, (-0.2, WY + 6.3, 0.0), dist=34.0, fov=42, azim=C_AZIM, elev=4.0, rate=-3.5),
    CC.Seg("COMEDIC_PUNCH_IN", TD, TE, (TK_P[0], WY + 7.4, TK_P[1]), dist=21.0, fov=40, azim=-38.0, elev=5.0,
           snap_at=0.04, snap=0.14, zoom=0.66, focus=(TK_P[0], WY + 8.0, TK_P[1])),
    CC.Seg("EMOTIONAL_PUSH_IN", TE, DUR, (TK_P[0], WY + 8.4, TK_P[1]), dist=21.0, fov=32, azim=-62.0, elev=4.0, rate=0.3,
           push=0.18),
], floor=WY + 1.2)


# ---------------------------------------------------------------- System 3 (acting, R3 pose-to-pose)
# Tiko's arms are authored as key poses (acting replaces the keyed shield/peek/hope of H3N: perform() would mix keyed
# arms with the rest pose at 35 %). Offsets are relative to his acting rest (measured 18.12.: ra 9.5 / la 4.6,
# rbend 35 / lbend 26, rsplay 22 / lsplay 24, rroll 16 / lroll 14).
_REST = dict(ra=9.5, la=4.6, rbend=35.0, lbend=26.0, rsplay=22.0, lsplay=24.0, rroll=16.0, lroll=14.0, rh=-16.5, lh=10.6)


def _arms(ra, la, rb, lb, rs, ls, rr=None, lr=None, rh=None, lh=None, **body):
    """Absolute arm angles -> offsets on top of the acting rest; body/head channels pass through."""
    d = dict(ra=ra - _REST["ra"], la=la - _REST["la"], rbend=rb - _REST["rbend"], lbend=lb - _REST["lbend"],
             rsplay=rs - _REST["rsplay"], lsplay=ls - _REST["lsplay"])
    for k, v in (("rroll", rr), ("lroll", lr), ("rh", rh), ("lh", lh)):
        if v is not None:
            d[k] = v - _REST[k]
    d.update(body)
    return d


T0_TK = -0.6                                                         # Tiko's pose sequence starts before frame 0


def _k(t, pose, hold=0.0):
    return (t - T0_TK, pose, hold)


SHIELD = dict(rr=2.0, lr=0.0)
_TK_SEQ = (
    # A  "I don't want to get hit, but I have to see what's going on": shield, braced back against the blast
    _k(-0.30, _arms(64, 60, 96, 96, -8, -8, **SHIELD, body_lean=1.6, hroll=2.0, pelvis_x=-0.06, body_roll=0.8), 0.80),
    # the signature hit (0.55): a reflex, no anticipation - he ducks behind his arms, shoulders up
    _k(0.64, _arms(70, 66, 106, 108, -10, -10, **SHIELD, body_lean=4.8, hpitch=3.5, hroll=2.0, pelvis_y=-0.06,
                   pelvis_x=-0.06, body_roll=0.8)),
    _k(0.76, _arms(71, 67, 108, 110, -10, -10, **SHIELD, body_lean=5.2, hpitch=4.0, hroll=2.2, pelvis_y=-0.07,
                   pelvis_x=-0.06, body_roll=0.8)),
    _k(1.30, _arms(65, 61, 98, 98, -8, -8, **SHIELD, body_lean=2.2, hpitch=1.0, hroll=2.0, pelvis_y=-0.02,
                   pelvis_x=-0.06, body_roll=0.8), 0.85),
    # B  the blast gets stronger: weight goes to the back leg (hips first), he leans away, still behind the arms
    _k(2.30, _arms(66, 62, 100, 100, -8, -8, **SHIELD, body_lean=2.0, hpitch=1.2, hroll=2.0, pelvis_x=-0.02,
                   body_roll=0.2)),
    _k(2.62, _arms(67, 63, 102, 102, -8, -8, **SHIELD, body_lean=3.4, hpitch=1.5, hroll=1.0, pelvis_x=-0.16,
                   body_roll=2.2), 0.95),
    # C  "is that ... for me?": tiny tuck (anticipation), the arms open into a peek, the head tilts and comes forward;
    #    on "million" he leans in further and the arms come down more
    _k(3.70, _arms(69, 64, 104, 104, -9, -9, **SHIELD, body_lean=3.0, hpitch=2.0, hroll=1.0, pelvis_x=-0.14,
                   body_roll=2.0)),
    _k(4.00, _arms(46, 52, 70, 84, 0, -6, rr=8.0, lr=4.0, body_lean=-0.6, hpitch=-1.5, hroll=5.0, pelvis_x=-0.08,
                   body_roll=1.0)),
    _k(4.34, _arms(34, 40, 56, 66, 6, 2, rr=10.0, lr=8.0, body_lean=-3.0, hpitch=-2.8, hroll=6.0, pelvis_x=-0.02,
                   body_roll=0.2), 0.30),
    # D  "maybe I AM worth something!": a dip (anticipation), up on the toes, chest out, hands open in front of him
    _k(4.76, _arms(30, 34, 50, 58, 8, 6, rr=10.0, lr=8.0, body_lean=-2.2, hpitch=-1.5, hroll=3.0, pelvis_y=-0.05)),
    _k(4.98, _arms(30, 28, 78, 74, 10, 10, rr=4.0, lr=4.0, rh=-30.0, lh=30.0, body_lean=4.5, hpitch=-6.0, hroll=-4.0,
                   pelvis_y=0.09)),
    _k(5.10, _arms(31, 29, 80, 76, 10, 10, rr=4.0, lr=4.0, rh=-30.0, lh=30.0, body_lean=4.0, hpitch=-5.4, hroll=-4.4,
                   pelvis_y=0.07), 0.20),
    #    the tag snaps to $0 (5.30): a reflex - shoulders jolt, chest back, hands jerk up, knees give a little
    _k(5.41, _arms(40, 38, 92, 90, 8, 8, rr=4.0, lr=4.0, rh=-24.0, lh=24.0, body_lean=7.0, hpitch=-5.0, hroll=-1.0,
                   pelvis_y=-0.07)),
    _k(5.66, _arms(35, 33, 85, 83, 9, 9, rr=6.0, lr=6.0, rh=-20.0, lh=20.0, body_lean=5.2, hpitch=-3.4, hroll=-0.8,
                   pelvis_y=-0.03)),
    # E  "of course. Zero. Like always.": he holds his breath (still) ... then the air goes out, the arms fall,
    #    shoulders and head sink and stay down (moving hold to the end)
    _k(6.05, _arms(33, 31, 82, 80, 9, 9, rr=8.0, lr=8.0, rh=-18.0, lh=18.0, body_lean=5.0, hpitch=-3.0, hroll=-0.6,
                   pelvis_y=0.0)),
    _k(6.80, _arms(11, 9, 26, 20, 12, 14, body_lean=-5.5, hpitch=7.0, hroll=-3.0, pelvis_y=-0.11), 0.6),
)

_cd = np.array(CAM(5.0)[0], float)[[0, 2]] - np.array(TK_P)
_cd /= np.linalg.norm(_cd)
# Tiko's own tag, seen from his eyes: up and a little toward the punch-in camera (straight above the head the gaze yaw
# is undefined - H3N whipped the head 39 deg in 2 frames there)
TAG_PT = (TK_P[0] + 2.0 * _cd[0], WY + 13.5, TK_P[1] + 2.0 * _cd[1])
PILE = (TK_P[0] - 2.0, WY + 0.2, TK_P[1] + 3.0)
# C "is that ... for me?": he looks at the bills flying past his hands (between Bill and the C camera), not at Bill -
# so his face opens to the camera in 3/4
_ma = math.radians(-35.0)
MONEY_PT = (TK_P[0] + 3.0 * math.sin(_ma), WY + 4.6, TK_P[1] + 3.0 * math.cos(_ma))


# R2: acting-only face mixes for the hook (parameters of existing features, no new artwork, mouth never open with teeth)
for _k, _v in {"_aghast": dict(eo=1.3, es=1.15, ba=-26.0, by=0.2, mc=-0.5, mo=0.0, mw=0.3, pup=1.0),
               "_awe": dict(eo=1.34, es=1.2, ba=-16.0, by=0.18, mc=0.0, mo=0.4, mw=0.28, round=1.0, pup=1.0),
               "_hurtwide": dict(eo=1.18, es=1.1, ba=-24.0, by=0.16, mc=-0.45, mo=0.0, mw=0.32, pup=1.0),
               "_sadw": dict(eo=1.02, es=1.0, ba=-24.0, by=0.12, mc=-0.75, mo=0.0, mw=0.34)}.items():
    mfig.FACE.setdefault(_k, _v)


class H3R(w9.Street9):
    """H3N with System 3: pose-to-pose acting for all three figures, life2 only underneath (gaze, breath, blinks)."""
    name, dur = "H3R", DUR
    film = dict(focus="tiko")
    # QC R4: the key light came from almost the camera direction (key az -48, punch-in camera -38, push-in -62), so its
    # Blinn-Phong highlight drew a vertical stripe down the cylinder head - through Tiko's eye in D/E. Same key colour and
    # strength, only steeper (az -49, 67 deg up): the highlight on the vertical head side vanishes, faces stay lit.
    light = copy.deepcopy(w9.Street9.light)
    light.key = np.array((-0.35, 0.92, 0.3)) / np.linalg.norm((-0.35, 0.92, 0.3))
    # System 1: only gaze (soft keyed turns), the one flinch nobody acts and Tiko's calm end; reactions are acted
    life2 = dict(
        look={"tiko": life2.gaze_keys([(0.0, NOZZLE), (2.40, bill_head(), 0.40), (3.62, MONEY_PT, 0.35), (4.74, TAG_PT, 0.22),
                                       (5.95, PILE, 0.55)]),
              "bill": life2.gaze_keys([(0.0, tiko_head()), (4.84, (TK_P[0], WY + 12.0, TK_P[1]), 0.40)]),
              "passer": life2.gaze_keys([(0.0, None), (1.78, (TK_P[0], WY + 6.0, TK_P[1]), 0.16)])},
        events=[(TB - 0.05, "flinch", NOZZLE, 0.7, ("tiko",))],
        calm={"tiko": [(6.40, DUR)]},
        # R2: blink mean 2.7 instead of 2.9 moves the random blinks to 4.38 (orbit, before the punch-in) and 5.40 (on
        # the reflex blink) - no closed eyes at 4.75 on "stunned" and none in the sad beat (was 5.85)
        cfg={"tiko": dict(blink=2.7)})
    # System 3: intent per beat (writers/5_acting_TEST.md, R3 pose-to-pose). Reactions are staggered: passer 1.84 /
    # bill 3.60 laugh / tiko 3.70 peek / passer 4.50; the snap: tiko 5.30 -> bill 5.62.
    acting = dict(
        intensity=1.1,
        tiko=dict(intensity=1.0, moves=[(T0_TK, "pose", dict(seq=_TK_SEQ, drift=0.06))],
                  # R2 (QC M1): no teeth anywhere. 0.55 a stunned face with the mouth shut (was "scared" = teeth);
                  # "stunned ... a million dollars" = eyes wide + small "o" (was star eyes + toothy grin); from "Mine"
                  # (5.31) straight to inner brows up + mouth shut, then sinking into sad without a blink (no lid
                  # half-closed frame that read as angry) - the eye opening changes too little to trigger one
                  faces=[(0.0, ("_wide", 0.8)), (0.55, "_aghast", 0.25), (3.62, ("_wide", 0.6), 0.45),
                         (4.26, ("_wide", 1.0), 0.3), (4.74, "_awe", 0.18),
                         (5.32, "_hurtwide", 0.16), (5.95, "_sadw", 0.4), (6.45, ("_sadw", 1.0), 0.3)]),
        bill=dict(intensity=1.4, moves=[(2.45, "proud", dict(amp=0.8)), (3.60, "belly_laugh", dict(amp=0.8)),
                                        (5.62, "startle", dict(amp=0.5))],
                  faces=[(0.0, "smug"), (3.20, ("grin", 0.5), 0.4), (3.58, ("laugh", 0.5), 0.3), (4.05, "laugh", 0.25),
                         (5.05, ("laugh", 0.4), 0.4), (5.66, ("_wide", 0.8), 0.4)]),
        passer=dict(intensity=0.8, moves=[(0.75, "double_take", dict(amp=0.7)), (4.50, "startle", dict(amp=0.45))],
                    faces=[(0.0, "neutral"), (1.80, "shock", 0.3)]))

    # The star eyes of "starstruck" are a meme overlay (faces_meme key `me`) that the acting face layer does not carry
    # (it rebuilds the eyes from eo/es/hap/...). While the tag rolls Tiko's face comes from stand() instead: in at the
    # punch-in cut (4.72, invisible), out on the reflex to $0 (5.32: the stars pop, a blink rides on it).
    def acting_at(self, t):
        if False and TD <= t < T_ROLL1 + 0.02:            # R2: no star-eye overlay any more, acting draws the face
            spec = dict(self.acting["tiko"])
            spec.pop("faces")
            return {"tiko": spec}
        return None

    # ---- the billionaire: wide, proud, laughing; the blower kicks back in his hands
    def bill_pose(self, t):
        face = [(0.0, "smug"), (TC + 0.05, "laugh"), (T_ROLL1 + 0.05, "shock")]
        pb = simple(t, face, x=BILL_P[0], z=BILL_P[1], yaw=BILL_YAW, y=WY)
        blow = 1 - ss(T_STOP, T_STOP + 0.25, t)
        kick = blow * (2.2 * kit.M.noise(t, 71, 9.0) + 1.2 * kit.M.noise(t, 72, 17.0))   # recoil: irregular, not a sine
        pb.update(ra=BILL_RA + kick, rbend=22.0, rsplay=-6.0, la=BILL_LA + 0.8 * kick, lbend=32.0, lsplay=-14.0)
        pb["lean"] = pb.get("lean", 0.0) - 1.5 * blow                      # leans into the blast
        if t >= T_ROLL0:                                                    # stares at the tag, the blower sinks
            s = ss(T_ROLL0, T_ROLL1 + 0.35, t)
            pb.update(ra=lerp(pb["ra"], 36.0, s), la=lerp(pb["la"], 32.0, s))
        pb["lock_l"] = True                                                  # left hand on the blower too
        pb["hold_r"] = kit.hold_world(P_blower, BILL_YAW, (0.4, 0.0, -0.4))
        return pb

    # ---- Tiko: the arms and the body come from the acting pose sequence (_TK_SEQ); here only the feet, the turn
    #      toward the camera and the small head ducks when bundles hit him while he hides behind his arms
    def tiko_pose(self, t):
        hide = 1 - ss(TC + 0.2, TC + 0.8, t)
        pt = stand(t, SMALL, [(0.0, "_wide")], x=TK_P[0], y=WY, z=TK_P[1],
                   yaw=lerp(TK_YAW + (TK_CHEAT if t >= TC else 0.0), -70.0, ss(T_STOP, TE + 0.4, t)))
        hits = sum(math.exp(-((t - (0.15 + 0.37 * i + 0.09 * math.sin(i * 7.1))) / 0.06) ** 2) for i in range(12))
        pt["hpitch"] = pt.get("hpitch", 0.0) + 3.5 * hits * hide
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
        # Tiko's tag stays "$0" the whole time (VO: "Mine still says zero"); while the money hits it only shakes
        # (no random numbers - a "$20" frame read as a logic error, 8_schnitt_EP009.md). The rattle belongs to V16.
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
            for i, (tp, txt, xy) in enumerate(zip(T_POPS, POPS, POP_XY)):
                img = sysui.pop(img, xy, txt, (t - tp) / 0.95, style="red" if i == 2 else "gold", size=78 + 26 * i, rise=50)
        (fx, fy), _ = cam.world_to_screen(np.array(tiko_head()))
        return signature.apply(img, t - T_SIG, "M", (fx, fy))


SHOTS = [H3R()]
