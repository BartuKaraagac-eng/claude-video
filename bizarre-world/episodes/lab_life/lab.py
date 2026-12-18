"""Five lab scenes x (OLD, NEW). OLD = the engine as it was (kit life layer, authored cameras). NEW = the same action with
life2 (continuous life layer) and cinecam (adaptive camera). Identical action, faces, props and timing in both."""
import math

import numpy as np

import core
import kit
import tiko_anim as TA
import cinecam as CC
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
    CAM = CC.CineCam([CC.Seg("MICRO_DRIFT", 0, DUR, (4.5, WY + 5.4, 1.0), height=9.6, frame=0.62, fov=36, azim=0.0,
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
    life2 = dict(look={"tiko": lambda t: "sister" if 0.7 < t < 1.7 else None,
                       "sister": _tiko_head3, "passer": lambda t: _tiko_head3(t) if t > 1.2 else None})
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
                             rate=0.3, push=0.28, blend=0.0)], floor=WY + 1.0)

    def cast(self, t):
        return [(TIKO, stand(t, SMALL, [(0.0, "neutral"), (1.0, "sad")], x=5.0, y=WY, z=1.5, yaw=10.0))]

    def camera(self, t):
        return cc(self.CAM, t)


# ================================================================ L5: comedy with a group
T_DROP = 1.0
GROUP = ((TIKO, -1.0, 2.5, 20.0, "scared"), (SISTER, -6.5, 0.5, 40.0, "neutral"), (BILL, 7.0, 0.0, -35.0, "smug"),
         (PASSER, 12.5, -2.5, -50.0, "neutral"))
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
        return _cam([3.0, WY + 11.0, 40.0], [3.0, WY + 6.0, 0.5], 42, 0.004)


class L5N(L5):
    name = "L5_new"
    life2 = dict(events=[(T_DROP, "startle", (DROP[0], WY + 1.0, DROP[1]), 1.0, ("tiko", "sister", "passer")),
                         (T_DROP, "laugh", None, 1.0, ("bill",))],
                 look={"bill": lambda t: (DROP[0], WY + 1.0, DROP[1]) if t > T_DROP + 0.6 else None})
    CAM = CC.CineCam([CC.Seg("MICRO_DRIFT", 0, T_DROP + 0.1, (3.0, WY + 6.0, 0.5), dist=34.0, fov=42, azim=0.0, elev=8.0,
                             rate=0.8),
                      CC.Seg("COMEDIC_PUNCH_IN", T_DROP + 0.1, DUR, (3.0, WY + 6.0, 0.5), dist=34.0, fov=42, azim=0.0,
                             elev=8.0, blend=0.12, snap_at=0.08, snap=0.16, zoom=0.85, focus=(2.0, WY + 5.5, 1.5))], floor=WY + 1.0)

    def camera(self, t):
        return cc(self.CAM, t)


SHOTS = [L1(), L1N(), L2(), L2N(), L3(), L3N(), L4(), L4N(), L5(), L5N()]
