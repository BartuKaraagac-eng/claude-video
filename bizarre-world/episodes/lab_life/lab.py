"""Five lab scenes x (OLD, NEW). OLD = the engine as it was (kit life layer, authored cameras). NEW = the same action with
life2 (continuous life layer) and cinecam (adaptive camera). Identical action, faces, props and timing in both."""
import math

import numpy as np

import core
import kit
import tiko_anim as TA
import cinecam as CC
import life2
import w9
from w9 import TIKO, SISTER, BILL, PASSER, WY, ss, _cam, lerp, Mt, My, Mx, Ms, stand, simple, P_cash
from h5 import SMALL, front_cam

DUR = 3.0


def cc(cam, t, ap=0.004):
    pos, tgt, fov = cam(t)
    return _cam(list(pos), list(tgt), fov, ap)


# ================================================================ L1: Tiko standing
class L1(w9.Street9):
    """Tiko waits on the pavement. A car horn somewhere on the left at 1.3 s (only NEW reacts with a glance)."""
    name, dur = "L1_old", DUR

    def cast(self, t):
        return [(TIKO, stand(t, SMALL, [(0.0, "neutral")], x=5.0, y=WY, z=1.5, yaw=12.0))]

    def camera(self, t):
        return front_cam(5.0, 1.5, 12.0, 30.0, WY + 9.0, WY + 6.6, 36)


class L1N(L1):
    name = "L1_new"
    life2 = dict(events=[(1.3, "notice", (-30.0, WY + 6.0, 8.0), 1.0)])
    CAM = CC.CineCam([CC.Seg("MICRO_DRIFT", 0, DUR, (5.0, WY + 5.4, 1.5), height=9.6, frame=0.70, fov=36, azim=12.0,
                             elev=6.0, rate=1.2, seed=3)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


# ================================================================ L2: dialogue Tiko - sister
TK2, SI2 = (2.2, 1.0), (6.8, 1.0)


class L2(w9.Street9):
    """Tiko tells his sister something; she laughs at 1.5 s, he is pleased (smile at 1.9 s)."""
    name, dur = "L2_old", DUR
    film = dict(focus="tiko")

    def cast(self, t):
        tk = stand(t, SMALL, [(0.0, "neutral"), (1.9, "smile")], x=TK2[0], y=WY, z=TK2[1], yaw=42.0,
                   spans=[(0.2, 1.3)])
        si = simple(t, [(0.0, "neutral"), (1.5, "laugh")], x=SI2[0], z=SI2[1], yaw=-42.0, y=WY)
        return [(TIKO, tk), (SISTER, si)]

    def camera(self, t):
        return _cam([4.5, WY + 9.0, 30.0], [4.5, WY + 6.0, 1.0], 36, 0.004)


class L2N(L2):
    name = "L2_new"
    life2 = dict(look={"tiko": "sister", "sister": "tiko"},
                 events=[(1.5, "laugh", None, 1.0, ("sister",)), (1.6, "lift", None, 0.8, ("tiko",))])
    CAM = CC.CineCam([CC.Seg("MICRO_DRIFT", 0, DUR, (4.5, WY + 5.4, 1.0), height=9.6, frame=0.54, fov=36, azim=0.0,
                             elev=7.0, rate=1.0, side=0.0, seed=5)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


# ================================================================ L3: walk with tracking
PATH3 = [(-16.0, 2.0), (14.0, 2.0)]
SI3, PA3 = (-2.0, -3.5), (9.0, -4.0)


def walker3():
    return core.Walker(PATH3, t0=0.0, speed=8.0, y=WY)


def tiko3(t):
    return TA.walk_pose(walker3(), t, face="smile")


class L3(w9.Street9):
    """Tiko walks along the pavement past his sister and a passer-by."""
    name, dur = "L3_old", DUR
    film = dict(focus="tiko")

    def cast(self, t):
        return [(TIKO, tiko3(t)),
                (SISTER, simple(t, [(0.0, "neutral")], x=SI3[0], z=SI3[1], yaw=10.0, y=WY)),
                (PASSER, simple(t, [(0.0, "neutral")], x=PA3[0], z=PA3[1], yaw=-15.0, y=WY))]

    def camera(self, t):
        x = lerp(-12.0, 10.0, t / DUR)
        return _cam([x, WY + 10.0, 34.0], [x, WY + 6.0, 1.0], 40, 0.004)


_W3 = walker3()


def tiko3_pos(t):
    x, z, _ = _W3.at(_W3.dist(t))
    return (x, WY + 6.2, z)


def _tiko_head3(t):
    x, _, z = tiko3_pos(t)
    return (x, WY + 8.0, z)


class L3N(L3):
    name = "L3_new"
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, None), (0.7, "sister", 0.35), (1.7, None, 0.45)]),
                       "sister": _tiko_head3,
                       "passer": life2.gaze_keys([(0.0, None), (1.2, "tiko", 0.45)])})
    CAM = CC.CineCam([CC.Seg("DYNAMIC_TRACKING", 0, DUR, tiko3_pos, height=13.0, frame=0.62, fov=38, azim=-14.0, elev=7.0,
                             lag=0.30, lead=0.40)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


# ================================================================ L4: emotional close-up
class L4(w9.Street9):
    """Tiko hears bad news: neutral, then sad at 1.0 s, looks down."""
    name, dur = "L4_old", DUR

    def cast(self, t):
        return [(TIKO, stand(t, SMALL, [(0.0, "neutral"), (1.0, "sad")], x=5.0, y=WY, z=1.5, yaw=10.0,
                             extra=dict(hpitch=-2.0 + 8.0 * ss(1.0, 1.6, t))))]

    def camera(self, t):
        return front_cam(5.0, 1.5, 10.0, 14.0, WY + 9.6, WY + 9.0, 30)


class L4N(L4):
    name = "L4_new"
    life2 = dict(events=[(1.0, "slump", None, 1.0)],
                 look={"tiko": lambda t: (5.0 + 2.0, WY + 0.5, 1.5 + 5.0) if t > 1.25 else None},
                 calm={"tiko": [(1.9, 3.0)]})
    CAM = CC.CineCam([CC.Seg("EMOTIONAL_LOCK", 0, 1.0, (5.0, WY + 9.0, 1.5), dist=14.0, fov=30, azim=10.0, elev=2.5),
                      CC.Seg("EMOTIONAL_PUSH_IN", 1.0, DUR, (5.0, WY + 9.0, 1.5), dist=14.0, fov=30, azim=10.0, elev=2.5,
                             rate=0.3, push=0.12, blend=0.0)], floor=WY + 1.0)

    def cast(self, t):
        return [(TIKO, stand(t, SMALL, [(0.0, "neutral"), (1.0, "sad")], x=5.0, y=WY, z=1.5, yaw=10.0))]

    def camera(self, t):
        return cc(self.CAM, t)


# ================================================================ L5: comedy with a group
T_DROP = 1.0
GROUP = ((TIKO, -1.0, 2.5, 20.0, "scared"), (SISTER, -5.0, 0.5, 40.0, "neutral"), (BILL, 7.0, 0.0, -35.0, "smug"),
         (PASSER, 10.8, -2.5, -50.0, "neutral"))
DROP = (3.0, 2.0)


class L5(w9.Street9):
    """A bundle of cash drops from the sky between them at 1.0 s; the billionaire laughs, the others jump."""
    name, dur = "L5_old", DUR
    film = dict(focus="tiko")

    def cast(self, t):
        out = []
        for f, x, z, yaw, face in GROUP:
            faces = [(0.0, "neutral"), (T_DROP + 0.15, face if f is not BILL else "laugh")]
            if f is TIKO:
                out.append((f, stand(t, SMALL, faces, x=x, y=WY, z=z, yaw=yaw)))
            else:
                out.append((f, simple(t, faces, x=x, z=z, yaw=yaw, y=WY)))
        return out

    def props(self, sc, t):
        u = t - (T_DROP - 0.55)
        if u < 0:
            return
        y = max(WY + 0.3, WY + 26.0 - 0.5 * 90.0 * u * u)
        land = y <= WY + 0.31
        for k in range(6):
            P_cash(sc, Mt(DROP[0] + 0.3 * (k % 3) - 0.3, y + 0.22 * k, DROP[1] + 0.2 * (k // 3)) @ My(20 * k if not land else 15 * k),
                   owner="cash", n=1)

    def camera(self, t):
        return _cam([3.0, WY + 11.0, 40.0], [3.0, WY + 6.0, 0.5], 52, 0.004)


class L5N(L5):
    name = "L5_new"
    life2 = dict(events=[(T_DROP, "startle", (DROP[0], WY + 1.0, DROP[1]), 1.0, ("tiko", "sister", "passer")),
                         (T_DROP, "laugh", None, 1.0, ("bill",))],
                 look={"bill": lambda t: (DROP[0], WY + 1.0, DROP[1]) if t > T_DROP + 0.6 else None})
    CAM = CC.CineCam([CC.Seg("MICRO_DRIFT", 0, T_DROP + 0.1, (3.0, WY + 6.0, 0.5), dist=34.0, fov=52, azim=0.0, elev=8.0,
                             rate=0.8),
                      CC.Seg("COMEDIC_PUNCH_IN", T_DROP + 0.1, DUR, (3.0, WY + 6.0, 0.5), dist=34.0, fov=52, azim=0.0,
                             elev=8.0, blend=0.12, snap_at=0.08, snap=0.16, zoom=0.94, focus=(2.6, WY + 6.0, 1.0))], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)



# ================================================================ System 3: character acting (acting.py)
# *A = acting with the OLD camera (clean A/B against *_old: same camera, light and set - only the animation differs)
# *C = acting with the NEW camera (camera test: *A against *C - same animation, only the camera differs)
STREET_R = (34.0, WY + 6.2, 5.0)        # down the street (Tiko waits for someone)
HORN = (-30.0, WY + 6.0, 8.0)


# R3 (18.12.): pose-to-pose. Tiko waits for a friend who is late: he shifts his weight and peers down the street (he
# wants him to come), the horn makes him flinch (reflex, no anticipation), "not him" - a sigh, then he settles into an
# impatient head tilt and keeps watching the street. Micro life (life2) only runs under these key poses.
_l1_look = life2.gaze_keys([(0.0, STREET_R), (1.40, HORN, 0.36), (2.22, (20.0, WY + 2.0, 6.0), 0.45),
                            (2.62, STREET_R, 0.50)])
_L1_SEQ = (
    (0.18, dict(pelvis_x=0.05, body_roll=-0.6)),                                                     # hips dip first
    (0.58, dict(pelvis_x=-0.42, body_roll=4.2, hroll=-1.5, body_lean=-3.0, twist=6.0, hpitch=-3.0,
                pelvis_y=0.02)),                                                                     # shift + peer
    (0.76, dict(pelvis_x=-0.38, body_roll=3.8, hroll=-1.2, body_lean=-3.4, twist=6.5, hpitch=-3.3,
                pelvis_y=0.02), 0.56),                                                               # settle, hold
    (1.45, dict(pelvis_x=-0.38, body_roll=3.6, body_lean=5.5, twist=-5.0, hpitch=-3.5, hroll=1.0, pelvis_y=-0.05,
                ra=6.0, la=7.0, rbend=18.0, lbend=20.0)),                                            # horn: flinch
    (1.60, dict(pelvis_x=-0.36, body_roll=3.4, body_lean=6.2, twist=-5.5, hpitch=-4.0, hroll=1.2, pelvis_y=-0.06,
                ra=7.0, la=8.0, rbend=20.0, lbend=22.0)),
    (1.98, dict(pelvis_x=-0.34, body_roll=3.2, body_lean=2.0, twist=-2.5, hpitch=-1.5, hroll=0.5, pelvis_y=-0.02,
                ra=2.0, la=3.0, rbend=6.0, lbend=7.0)),                                              # lets go
    (2.30, dict(pelvis_x=-0.12, body_roll=1.2, body_lean=-2.4, twist=1.0, hpitch=4.5, hroll=-3.0, pelvis_y=-0.05,
                ra=-2.0, la=-2.0)),                                                                  # sigh: not him
    (2.70, dict(pelvis_x=0.0, body_roll=0.0, body_lean=0.8, twist=3.0, hpitch=1.0, hroll=-6.0, pelvis_y=0.0), 0.3),
)                                                                                                    # impatient tilt


class L1A(L1):
    name = "L1_act"
    life2 = dict(look={"tiko": _l1_look})
    acting = dict(intensity=1.0, tiko=dict(
        moves=[(0.0, "pose", dict(seq=_L1_SEQ))],
        faces=[(0.0, ("serious", 0.25)), (0.45, ("serious", 0.55), 0.6), (1.40, ("_wide", 1.0), 0.2),
               (2.0, ("serious", 0.4), 0.5), (2.65, ("serious", 0.7), 0.5)]))


SPEAKER4 = (8.5, WY + 8.6, 12.0)       # the one who tells Tiko the news (off screen, camera right)


GROUND4 = (6.3, WY + 0.5, 6.5)
# R3: three stages, the body tells it, not only the face. 1 confusion (0.3-1.0): "what?" - head tilts, brows go
# uneven, the eyes drop away for a moment and come back. 2 realization (1.0-1.45): everything stops, he straightens a
# little and holds his breath, eyes wide. 3 disappointment (1.5-3.0): the air goes out, shoulders drop, head sinks and
# stays down (no look back at the speaker - that was the jerk at 2.57 s in R2).
_l4_look = life2.gaze_keys([(0.0, SPEAKER4), (0.55, (7.5, WY + 6.0, 10.0), 0.30), (0.82, SPEAKER4, 0.35),
                            (1.55, GROUND4, 0.85)])
_L4_SEQ = (
    (0.30, dict(hroll=0.0, hpitch=-0.5)),
    (0.62, dict(hroll=7.0, hpitch=-1.5, body_lean=0.8, twist=-2.0)),                                 # puzzled
    (0.85, dict(hroll=6.2, hpitch=-1.2, body_lean=0.7, twist=-1.8), 0.15),
    (1.15, dict(hroll=1.0, hpitch=-2.8, body_lean=1.8, twist=-0.5, pelvis_y=0.03)),                  # freeze, breath in
    (1.45, dict(hroll=0.8, hpitch=-2.6, body_lean=1.9, twist=-0.4, pelvis_y=0.035)),                 # held
    (2.25, dict(hroll=-3.0, hpitch=9.0, body_lean=-6.0, twist=0.0, pelvis_y=-0.11, ra=-3.0, la=-3.0, rbend=-6.0,
                lbend=-6.0)),                                                                        # deflate
    (3.0, dict(hroll=-3.4, hpitch=10.0, body_lean=-6.5, twist=0.0, pelvis_y=-0.12, ra=-3.0, la=-3.0, rbend=-6.0,
               lbend=-6.0)),                                                                         # keeps sinking
)


class L4A(L4):
    name = "L4_act"
    life2 = dict(look={"tiko": _l4_look}, calm={"tiko": [(1.0, 1.45)]})
    acting = dict(intensity=0.85, tiko=dict(
        moves=[(0.0, "pose", dict(seq=_L4_SEQ, drift=0.0))],
        faces=[(0.0, "neutral"), (0.40, ("confused", 0.45), 0.4), (1.0, ("_wide", 0.9), 0.3),
               (1.55, ("sad", 0.55), 0.5), (2.10, ("sad", 0.95), 0.6)]))

    def cast(self, t):
        return [(TIKO, stand(t, SMALL, [(0.0, "neutral")], x=5.0, y=WY, z=1.5, yaw=10.0))]


# R3: Tiko tells his sister a joke - the hips and torso turn into it first, the arm follows; he glances up while he sets
# it up and comes back to her for the punchline. She listens actively: tilts her head, leans in before the punchline
# (she wants to hear it), laughs, then gives him a little "you!" point. He enjoys it: chest out, chin up, smug.
_L2_TK = (
    (0.10, dict(body_lean=0.6, ra=-4.0, rbend=8.0)),                                                  # anticipation
    (0.40, dict(body_lean=-2.5, twist=4.0, hroll=-2.0, ra=28.0, rsplay=12.0, rbend=48.0, rroll=-14.0, rh=-35.0)),  # hips lead
    (0.62, dict(body_lean=-3.0, twist=4.5, hroll=-2.0, hpitch=1.5, ra=20.0, rsplay=12.0, rbend=56.0, rroll=-14.0, rh=-35.0)),
    (0.80, dict(body_lean=-2.8, twist=5.0, hroll=-2.5, ra=28.0, rsplay=12.0, rbend=48.0, rroll=-14.0, rh=-35.0)),
    (1.00, dict(body_lean=-4.5, twist=8.0, hroll=-3.0, hpitch=2.5, ra=20.0, rsplay=10.0, rbend=60.0, rroll=-14.0, rh=-40.0)),
    (1.18, dict(body_lean=-4.2, twist=7.5, hroll=-3.0, hpitch=2.0, ra=21.0, rsplay=10.0, rbend=58.0, rroll=-14.0, rh=-38.0), 0.12),
    (1.62, dict(body_lean=-1.5, twist=4.0, hroll=-1.0, ra=8.0, rsplay=3.0, rbend=22.0, rh=-10.0)),   # watches her
    (1.85, dict(body_lean=-1.0, twist=3.5, hpitch=1.2, pelvis_y=-0.04)),                             # dip
    (2.08, dict(body_lean=5.5, twist=3.0, hpitch=-6.0, hroll=-5.0, pelvis_y=0.06, ra=-6.0, la=-6.0, rsplay=4.0,
                lsplay=4.0)),                                                                        # chest out
    (2.30, dict(body_lean=4.6, twist=3.0, hpitch=-5.0, hroll=-5.5, pelvis_y=0.02, ra=-5.0, la=-5.0, rsplay=3.0,
                lsplay=3.0), 0.6),
)
_L2_SI = (
    (0.45, dict(hroll=-5.0, hpitch=-1.0, body_lean=-1.5)),                                           # interest
    (0.85, dict(hroll=-4.0, hpitch=-0.5, body_lean=-4.5, twist=-5.0)),                               # leans in
    (1.05, dict(hroll=-4.5, hpitch=-0.8, body_lean=-4.8, twist=-5.5), 0.2),
)
_L2_SI_POINT = (                                                                                     # "you!"
    (0.18, dict(ra=-4.0, rbend=10.0)),
    (0.38, dict(ra=55.0, rsplay=-4.0, rbend=18.0, rh=-10.0, twist=-4.0)),
    (0.50, dict(ra=50.0, rsplay=-4.0, rbend=24.0, rh=-10.0, twist=-3.5)),
    (0.62, dict(ra=56.0, rsplay=-4.0, rbend=16.0, rh=-10.0, twist=-4.0)),
    (0.95, dict(ra=10.0, rsplay=0.0, rbend=6.0, rh=0.0, twist=-2.0)),
)


class L2A(L2):
    name = "L2_act"
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, "sister"), (0.36, (1.0, WY + 10.0, 9.0), 0.4),
                                                (0.76, "sister", 0.4), (2.06, (3.0, WY + 9.0, 20.0), 0.35),
                                                (2.62, "sister", 0.4)]),
                       "sister": life2.gaze_keys([(0.0, "tiko"), (1.40, (6.0, WY + 3.0, 6.0), 0.3),
                                                  (1.95, "tiko", 0.3)])})
    acting = dict(intensity=1.0,
                  tiko=dict(talk=[(0.2, 1.3)], brow_beats=(0.58, 0.95),
                            moves=[(0.0, "pose", dict(seq=_L2_TK))],
                            faces=[(0.0, "smile"), (0.2, ("grin", 0.35), 0.4), (0.98, ("grin", 0.6), 0.3),
                                   (1.40, "smile", 0.4), (2.0, ("smug", 0.75), 0.4)]),
                  sister=dict(brow_beats=(0.5, 0.9),
                              moves=[(0.0, "pose", dict(seq=_L2_SI)), (1.30, "laugh", dict(hand="l", amp=0.9, pumps=3, bend=62.0)),
                                     (1.80, "pose", dict(seq=_L2_SI_POINT))],
                              faces=[(0.0, "neutral"), (0.45, ("smile", 0.35), 0.5), (0.90, ("smile", 0.55), 0.4),
                                     (1.36, "laugh", 0.28), (2.35, ("grin", 0.85), 0.5)]))


# R3: Tiko walks with his whole body (lean into the walk, shoulders against the stride, torso rolls over the standing
# leg); he sees his sister and waves up and out to the side (outside every face); she waves back the same way, a beat
# later; the passer-by gives a real nod.
class L3A(L3):
    name = "L3_act"
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, None), (0.20, "sister", 0.35), (1.70, None, 0.45)]),
                       "sister": _tiko_head3,
                       "passer": life2.gaze_keys([(0.0, None), (1.2, "tiko", 0.45)])})
    acting = dict(intensity=1.0,
                  tiko=dict(moves=[(0.0, "gait_body", dict(fade=0.25)), (0.24, "wave_high", dict(hand="r", dur=0.68))],
                            faces=[(0.0, "smile"), (0.55, "grin", 0.3), (1.6, "smile", 0.5)]),
                  sister=dict(moves=[(0.80, "pose", dict(seq=((0.25, dict(hroll=-5.0, body_lean=-2.0, twist=-4.0)),
                                                              (0.45, dict(hroll=-4.0, body_lean=-1.6, twist=-3.5), 0.8),
                                                              (1.6, dict(hroll=-1.0, body_lean=-0.5, twist=-1.0))))),
                                     (0.92, "wave_high", dict(hand="r", dur=0.95))],
                              faces=[(0.0, "neutral"), (0.85, "smile", 0.4), (1.15, "grin", 0.3)]),
                  passer=dict(moves=[(1.75, "pose", dict(seq=((0.10, dict(hpitch=-1.5)),
                                                              (0.32, dict(hpitch=10.0, body_lean=-2.5)),
                                                              (0.48, dict(hpitch=7.0, body_lean=-2.0)),
                                                              (0.85, dict(hpitch=1.0, body_lean=-0.5)))))],
                              faces=[(0.0, "neutral"), (1.7, ("smile", 0.5), 0.6)]))


def _cash(t):
    return (DROP[0], WY + 1.0, DROP[1])


# R3: one gag, not four. The cash lands next to Tiko: he jumps back, hands to his chest, and freezes staring at it.
# Each one reacts in character, one after the other: the passer-by does a double take, the little sister does NOT
# jump - she leans toward the money with a greedy grin; the billionaire only glances at it, unimpressed, and chuckles.
# From 2.3 s everyone holds the pose (the punchline).
_L5_TK = (
    (0.13, dict(y=0.38, z=-0.25, pelvis_y=0.02, body_lean=4.5, hpitch=-4.0, ra=40.0, la=42.0, rbend=68.0, lbend=70.0,
                rroll=-16.0, lroll=-14.0, rh=-30.0, lh=30.0, rsplay=16.0, lsplay=16.0)),                                       # reflex hop
    (0.25, dict(y=0.0, z=-0.45, pelvis_y=-0.15, body_lean=2.0, hpitch=-1.0, ra=36.0, la=38.0, rbend=74.0,
                lbend=76.0, rroll=-16.0, lroll=-14.0, rh=-30.0, lh=30.0, rsplay=15.0, lsplay=15.0)),                           # lands, knees
    (0.45, dict(y=0.0, z=-0.45, pelvis_y=-0.06, body_lean=3.8, hpitch=-2.5, ra=34.0, la=36.0, rbend=70.0,
                lbend=72.0, rroll=-16.0, lroll=-14.0, rh=-28.0, lh=28.0, rsplay=14.0, lsplay=14.0), 1.2),                      # frozen stare
)
_L5_SI = (                                                                                           # "money!"
    (0.14, dict(body_lean=1.2, hpitch=-2.0)),                                                        # eyes wide
    (0.30, dict(body_lean=2.0, hpitch=-2.5, pelvis_y=-0.04, ra=10.0, la=10.0, rbend=20.0, lbend=20.0)),  # crouch
    (0.44, dict(y=0.30, body_lean=-2.0, hpitch=-4.0, hroll=4.0, twist=8.0, ra=42.0, la=46.0, rbend=78.0,
                lbend=64.0, rh=-20.0, lh=20.0)),                                                     # bounces up
    (0.58, dict(y=0.0, body_lean=-3.0, hpitch=1.0, hroll=4.0, twist=8.0, ra=38.0, la=42.0, rbend=76.0,
                lbend=62.0, rh=-20.0, lh=20.0)),
    (0.70, dict(y=0.16, body_lean=-2.5, hpitch=-2.5, hroll=5.0, twist=9.0, ra=40.0, la=44.0, rbend=78.0,
                lbend=64.0, rh=-20.0, lh=20.0)),                                                     # and again
    (0.84, dict(y=0.0, body_lean=-3.0, hpitch=0.5, hroll=5.0, twist=9.0, ra=36.0, la=40.0, rbend=74.0,
                lbend=60.0, rh=-20.0, lh=20.0), 0.7),
)
_L5_BI = (
    (0.45, dict(body_lean=1.4, hpitch=-2.0, hroll=3.0)),                                             # unimpressed
)


class L5A(L5):
    name = "L5_act"
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, None), (1.18, (DROP[0], WY + 1.0, DROP[1]), 0.16)]),
                       "sister": life2.gaze_keys([(0.0, "tiko"), (1.36, (DROP[0], WY + 1.0, DROP[1]), 0.25)]),
                       "bill": life2.gaze_keys([(0.0, None), (1.45, (DROP[0], WY + 1.0, DROP[1]), 0.5),
                                                (2.15, "tiko", 0.45)])})
    acting = dict(intensity=1.4,
                  tiko=dict(moves=[(1.22, "pose", dict(seq=_L5_TK, amp=0.8))],
                            faces=[(0.0, ("scared", 0.3)), (1.24, ("gasp", 0.9), 0.16), (1.70, ("shock", 0.8), 0.4)]),
                  sister=dict(moves=[(1.42, "pose", dict(seq=_L5_SI, amp=0.7))],
                              faces=[(0.0, "neutral"), (1.44, ("gasp", 0.5), 0.2), (1.72, ("smile", 1.0), 0.35)]),
                  bill=dict(moves=[(1.50, "pose", dict(seq=_L5_BI, amp=0.8)), (1.95, "belly_laugh", dict(amp=0.45))],
                            faces=[(0.0, "smug"), (1.55, ("smug", 1.0), 0.4), (2.05, "laugh", 0.3),
                                   (2.75, ("smug", 0.9), 0.3)]),
                  passer=dict(moves=[(1.30, "double_take", dict(amp=0.9))],
                              faces=[(0.0, "neutral"), (2.30, ("shock", 0.7), 0.18)]))


# ---- R3 cameras (bw-director, CAMERA_R3.md): composition of the whole action
# ---------------------------------------------------------------- CAMERA R3 (compose-based, situation-specific)
# L1: waiting, lead room to the right (he looks down the street), slow push-in, feet in (waiting = standing on the pavement)
class L1C(L1A):
    name = "L1_actcam"
    CAM = CC.CineCam([CC.Seg("EMOTIONAL_PUSH_IN", 0, DUR, (5.68, WY + 4.34, 1.49), dist=25.55, fov=36, azim=8.0, elev=5.0,
                             rate=0.3, push=0.08)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


# L2: two-shot, camera 14 deg on the sister's side: both faces 3/4 (a bigger angle turns her away), eyeline Tiko -> sister, slow push on her laugh
class L2C(L2A):
    name = "L2_actcam"
    CAM = CC.CineCam([CC.Seg("EMOTIONAL_PUSH_IN", 0, DUR, (4.46, WY + 5.60, 1.10), dist=23.00, fov=36, azim=14.0, elev=5.0,
                             rate=0.4, push=0.12)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


# L3: cut 1 = Tiko walks in (tracking, lead room right, sister enters from the right); cut 2 (1.2 s) = both faces, tracking
# on the midpoint Tiko-sister, afterwards the aim slides back onto Tiko (he walks on towards the passer)
def _l3_tiko(t):
    x, _, z = tiko3_pos(t)
    return (x, WY + 5.0, z)


def _l3_mid(t, wm=0.45, t1=2.0, t2=3.0):
    x, _, z = tiko3_pos(t)
    w = wm * (1.0 - CC.ss((t - t1) / (t2 - t1)))
    return (x + (SI3[0] - x) * w, WY + 5.0, z + (SI3[1] - z) * w)


class L3C(L3A):
    name = "L3_actcam"
    CAM = CC.CineCam([CC.Seg("DYNAMIC_TRACKING", 0, 1.2, _l3_tiko, dist=21.8, fov=38, azim=10.0, elev=6.0, side=0.8,
                             lag=0.30, lead=0.40),
                      CC.Seg("DYNAMIC_TRACKING", 1.2, DUR, _l3_mid, dist=25.4, fov=38, azim=14.0, elev=6.0,
                             lag=0.20, lead=0.10)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


# L4: close-up, mouth ~45-55 % of the height (above the subtitle zone), lead room right (he looks at the speaker / ground)
class L4C(L4A):
    name = "L4_actcam"
    CAM = CC.CineCam([CC.Seg("EMOTIONAL_LOCK", 0, 1.0, (5.31, WY + 6.95, 1.48), dist=17.17, fov=30, azim=12.0, elev=3.0),
                      CC.Seg("EMOTIONAL_PUSH_IN", 1.0, DUR, (5.31, WY + 6.95, 1.48), dist=17.17, fov=30, azim=12.0,
                             elev=3.0, rate=0.3, push=0.10)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


# L5: three cuts on the beats. A (0-1.55): Tiko + sister + the cash landing, from the right (az +22: both nearly frontal, off the hydrant at x=-9, headroom for the cash and the jump), the cash falls into the frame at
# 1.0 s. B (1.55-2.35): Bill laughs + passer double take, almost frontal, Bill looks screen-left (to Tiko). C (2.35-3.0):
# punch-in on Tiko's shocked face (eyeline match to B).
class L5C(L5A):
    name = "L5_actcam"
    CAM = CC.CineCam([CC.Seg("EMOTIONAL_LOCK", 0, 1.55, (-1.71, WY + 5.86, 1.10), dist=27.34, fov=40, azim=22.0, elev=5.0),
                      CC.Seg("EMOTIONAL_LOCK", 1.55, 2.35, (8.35, WY + 5.71, -1.33), dist=18.73, fov=40, azim=-14.0,
                             elev=5.0, rate=-0.2),
                      CC.Seg("COMEDIC_PUNCH_IN", 2.35, DUR, (-0.74, WY + 6.87, 2.66), dist=14.06, fov=36, azim=-28.0,
                             elev=4.0, snap_at=0.12, snap=0.16, zoom=0.9)], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


SHOTS = [L1(), L1N(), L2(), L2N(), L3(), L3N(), L4(), L4N(), L5(), L5N(),
         L1A(), L2A(), L3A(), L4A(), L5A(), L1C(), L2C(), L3C(), L4C(), L5C()]
