"""EP005 Teil 1 - school (beat 3 + quest): Axel (Lv.50) - the shove (Thud), the milk (Splash), the locker (Slam),
'Nice level, loser.', nobody helps; in the dark locker a blue window: the quest, swiped away like an ad."""
import math

import numpy as np

import h5                  # noqa: F401  (path setup)
import core
import kit
import sysui
import tiko_anim as TA
import motion as M
import ep5u as E
import world5
from h5 import T, W, CAST
from kit import TIKO, stand, lerp

ss, key, _cam = T.ss, T.key, T._cam
lying = T.E2.lying
AXEL = world5.AXEL
X0 = E.TIKO_LK
BLUE_BGR = (255, 170, 60)


class Hall(E.Vivid, kit.DShot):
    set_name = "ep5_hall_v2"
    light = kit.L_IN
    sky = kit.SKY_IN
    shadow_center = (0, 0, 0)

    def build_set(self, sc):
        E.hallway(sc)
        E.hall_extras(sc)

    door = 0.0
    door_on = True

    def props(self, sc, t):
        E.tiko_locker(sc, self.door_open(t)) if self.door_on else E.tiko_locker_nodoor(sc)

    def door_open(self, t):
        return self.door


# V2: kids in the background chat, turn to the noise and react each in their own way (not just set dressing)
_BY = {}


def bystanders(t, t_ev, spots=((-11.5, 0.2, 60), (-15.0, 0.6, 120)), who=("nerd", "goth"), extra_z=0.0):
    out = []
    for k, ((x, z, yaw), n) in enumerate(zip(spots, who)):
        f = CAST[n]
        key_ = (k, n, round(t_ev, 2))
        if key_ not in _BY:
            if k == 0:     # shocked: hands up to the mouth, leans back
                keys = [(t_ev + 0.12, 0.3, dict(ra=70, rbend=128, la=64, lbend=124, rsplay=-6, lsplay=-6, body_lean=-6, hy=-30))]
            else:          # smirks, crosses the arms, a small nod
                keys = [(t_ev + 0.3, 0.45, dict(ra=40, rbend=110, la=36, lbend=112, rsplay=-14, lsplay=-14, body_lean=3, hy=-25))]
            _BY[key_] = M.Act(keys, t_end=8.0, lead="r" if k == 0 else "l", seed=41 + k, persona="kid")
        faces = [(0.0, "smile"), (t_ev + 0.1, "shock" if k == 0 else "smug")]
        talk = [(0.0, max(0.0, t_ev - 0.2))] if k == 1 else None
        out.append((f, stand(t, _BY[key_], faces, x=x, y=0.0, z=z + extra_z, yaw=yaw, spans=talk)))
    return out


# ---------------------------------------------------------------- S10 Axel
class Axel(Hall):
    """'Then there's Axel. Level fifty, big grin.' - he swaggers down the hallway, two kids flatten against the lockers."""
    name, dur = "S10", 2.5
    _w = None

    def walker(self):
        if Axel._w is None:
            Axel._w = core.Walker([(-16.0, 3.0), (-1.0, 3.0)], t0=0.0, speed=5.0, y=0.0)
        return Axel._w

    def cast(self, t):
        p = TA.walk_pose(self.walker(), t, face="smug")
        p["lean"] = p.get("lean", 0.0) + 3.0                     # chest out
        p["hy"] = 30.0 * ss(1.2, 1.6, t)                         # turns the grin to the camera
        if t > 1.4:
            p["face"] = "grin"
        out = [(AXEL, p)]
        for k, (f, x) in enumerate(((W.KID_A, 6.0), (W.KID_C, 11.0))):
            back = ss(0.6 + 0.3 * k, 1.0 + 0.3 * k, t)
            q = stand(t, None, [(0.0, "neutral"), (0.7 + 0.3 * k, "scared")], x=x, y=0.0, z=lerp(1.0, -1.6, back), yaw=-60,
                      extra=dict(ra=lerp(6, 14, back), la=lerp(6, 14, back), hpitch=-8 * back))
            q["lean"] = 4 * back
            out.append((f, q))
        return out

    def camera(self, t):
        x = self.cast(t)[0][1]["x"]                              # follow Axel - V2: low angle, he owns the hallway
        return _cam([x + 9.0, 3.6, 30.0], [x + 1.5, 9.0, 1.0], 40, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "kid_a", 17, "blue", size=46, lift=2.2)
        img = E.lv(img, info, cam, "kid_c", 14, "blue", size=46, lift=2.2)
        g = 1.0 + 0.15 * math.sin(ss(0.9, 1.2, t) * math.pi)
        return E.lv(img, info, cam, "axel", 50, "gold", size=int(110 * g), lift=2.6)


# ---------------------------------------------------------------- S11 the shove
TK_SIT = (X0 - 2.8, 1.2)               # where Tiko lands on his bottom (hip x, z)


class Shove(Hall):
    """'That day, he started with a shove. Thud!' - Axel shoves with both hands, Tiko flies back and lands on his bottom."""
    name, dur = "S11", 2.0
    T_PUSH, T_LAND = 1.0, 1.33
    _w = None

    def walker(self):
        if Shove._w is None:
            Shove._w = core.Walker([(9.0, 1.2), (3.6, 1.2)], t0=0.0, speed=6.0, y=0.0)
        return Shove._w

    def cast(self, t):
        if t < 0.85:
            a = TA.walk_pose(self.walker(), t, face="smug")
        else:
            push = ss(self.T_PUSH - 0.15, self.T_PUSH, t) * (1 - ss(self.T_PUSH + 0.35, self.T_PUSH + 0.8, t))
            a = stand(t, None, [(0.0, "smug"), (self.T_PUSH, "angry"), (self.T_PUSH + 0.4, "grin")], x=3.6, y=0.0, z=1.2, yaw=-90,
                      extra=dict(ra=lerp(20, 88, push), la=lerp(20, 88, push), rbend=lerp(40, 8, push), lbend=lerp(40, 8, push)))
            a["lean"] = -12 * push                                 # V2: the whole body goes into the shove
            a["x"] = a["x"] - 0.9 * push
            a["twist"] = a.get("twist", 0.0) + 6 * push
            a["hpitch"] = a.get("hpitch", 0.0) - 6 * push
            if t < 1.0:                                            # V4: the arms come out of the walk swing, no snap
                M.blend(a, TA.walk_pose(self.walker(), t, face="smug"), 1 - ss(0.85, 1.0, t))
        if t < self.T_PUSH:
            p = stand(t, None, [(0.0, "neutral"), (0.7, "scared")], x=X0, y=0.0, z=1.2, yaw=90, extra=dict(hy=-10 * ss(0.5, 0.8, t)))
        elif t < self.T_LAND:
            u = ss(self.T_PUSH, self.T_LAND, t)
            p = stand(t, None, [(0.0, "shock")], x=lerp(X0, TK_SIT[0] + 1.0, u), y=1.0 * math.sin(u * math.pi), z=1.2, yaw=90,
                      extra=dict(ra=lerp(10, 70, u), la=lerp(10, 80, u)))
            p["lean"] = 40 * u
            p["still"] = True
        else:
            L = key(t, [(self.T_LAND, 45.0), (self.T_LAND + 0.12, 12.0), (self.T_LAND + 0.3, 24.0), (self.T_LAND + 0.5, 20.0)])
            u = ss(self.T_LAND, self.T_LAND + 0.14, t)              # V4: the arms fall from the flight pose, no snap
            p = lying(t, [(0.0, "shock"), (self.T_LAND + 0.3, "sad")], (TK_SIT[0], 0.95, TK_SIT[1]), 90, L,
                      ra=lerp(70.0, 30.0, u), la=lerp(80.0, 26.0, u), hpitch=-6.0)
        return [(TIKO, p), (AXEL, a)] + bystanders(t, self.T_LAND, spots=((0.7, -2.3, 20), (-5.2, -2.5, 25)))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(0.0, -1.0, k), 9.5, lerp(31.0, 28.0, k)], [lerp(0.5, -1.0, k), 6.0, 0.5], 40, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "axel", 50, "gold", size=70, lift=2.4)
        img = E.lv(img, info, cam, "tiko", 1, "red", size=80, lift=2.4, shake=3.0 if t > self.T_LAND else 0.0, t=t)
        figs = info.get("info", info)
        main = [cam.world_to_screen(E.head_c(info, n))[0] for n in ("axel", "tiko") if n in figs]
        for n, l in (("nerd", 8), ("goth", 28)):        # V4: a bystander's badge never sits on Axel's or Tiko's (25.9 s)
            if n in figs:
                bx, by = cam.world_to_screen(E.head_c(info, n))[0]
                if any(abs(bx - mx) < 190 and abs(by - my) < 160 for mx, my in main):
                    continue
                img = E.lv(img, info, cam, n, l, "blue", size=40, lift=2.2)
        (x, y), _ = cam.world_to_screen(np.array([TK_SIT[0], 2.0, TK_SIT[1]]))
        img = sysui.pop(img, (x, y - 260), "THUD!", (t - self.T_LAND) / 0.8, style="blue", size=90)
        return E.shake_img(img, 1.0 - ss(self.T_LAND, self.T_LAND + 0.25, t) if t >= self.T_LAND else 0.0, t)


# ---------------------------------------------------------------- S12 the milk
class Milk(Hall):
    """'Then a carton of milk, right over my head. Splash!'"""
    name, dur = "S12", 2.6
    T_POUR, T_SPLASH = 1.0, 1.95
    T_CUT = 0.92
    AX = (TK_SIT[0] + 3.4, TK_SIT[1] + 0.4)

    def cast(self, t):
        lift = ss(0.1, 0.6, t)
        a = stand(t, None, [(0.0, "smug"), (1.2, "grin")], x=self.AX[0], y=0.0, z=self.AX[1], yaw=-90,
                  extra=dict(ra=lerp(20, 124, lift), rbend=lerp(40, 14, lift), rsplay=-4 * lift, la=6, lbend=24, hpitch=-12,
                             look=(0.0, -0.8)))
        L = 18.0 + 3 * math.sin(t * 3.0)
        flinch = ss(self.T_POUR + 0.2, self.T_POUR + 0.5, t)
        p = lying(t, [(0.0, "sad"), (self.T_POUR + 0.2, "scared"), (self.T_SPLASH, "shock"), (self.T_SPLASH + 0.4, "sad")],
                  (TK_SIT[0], 0.95, TK_SIT[1]), 90, L, ra=lerp(6, 12, flinch), la=lerp(4, 10, flinch), rbend=lerp(24, 40, flinch),
                  lbend=lerp(24, 40, flinch), hpitch=-6 - 14 * flinch, look=(0.0, 0.9 * (1 - flinch)))
        return [(TIKO, p), (AXEL, a)]

    def props(self, sc, t):
        super().props(sc, t)
        if "axel" not in self.info:
            return
        hand = np.asarray(self.info["axel"][0]["hand_r"])
        tilt = 125.0 * ss(self.T_POUR - 0.2, self.T_POUR + 0.15, t)
        Mh = kit.Mt(*hand) @ kit.Mt(0, -0.4, 0)
        E.carton(sc, Mh @ kit.Mz(tilt) @ kit.Mt(0, -0.9, 0), tilt=0.0)
        spout = (Mh @ kit.Mz(tilt) @ np.array([0, 1.3, 0, 1.0]))[:3]
        head = E.head_c(self.info, "tiko", up=2.0)
        if self.T_POUR < t < self.T_SPLASH + 0.25:              # the milk stream
            n = 14
            for i in range(n):
                u = (i / n + t * 3.0) % 1.0
                f = min(1.0, (t - self.T_POUR) / 0.4)
                if u > f:
                    continue
                pnt = spout + (head - spout) * u + np.array([0, -1.2 * u * (1 - u), 0])
                sc.add("sph", (), kit.Mt(*pnt) @ kit.Ms(0.32, 0.42, 0.32), (250, 250, 246), 0.5, owner="milk", shadow=False)
        if t > self.T_SPLASH:
            u = min(1.0, (t - self.T_SPLASH) / 0.6)
            sc.add("sph", (), kit.Mt(*head) @ kit.Ms(1.6, 0.35, 1.6), (250, 250, 246), 0.6, owner="milk")          # milk on his head
            for k in range(14):                                                                                  # splash drops
                a = k * 0.45
                r = 1.0 + 3.2 * u
                pnt = head + np.array([r * math.cos(a), 1.6 * math.sin(u * math.pi) * (0.6 + 0.4 * ((k * 0.37) % 1)) - 1.5 * u * u,
                                       r * math.sin(a)])
                sc.add("sph", (), kit.Mt(*pnt) @ kit.Ms(0.24 * (1 - 0.5 * u)), (250, 250, 246), 0.5, owner="milk", shadow=False)
            sc.add("cyl", (2.5 + 2.0 * u, 2.5 + 2.0 * u, 0.06, 28), kit.Mt(TK_SIT[0] - 0.6, 0.04, TK_SIT[1]), (244, 244, 240), 0.8,
                   owner="puddle", shadow=False)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        # V2: over Tiko's shoulder (he sits on the floor), looking UP at Axel - we are down there with him
        if t < self.T_CUT:                      # first over his shoulder, looking up as Axel lifts the carton ...
            u = ss(0.0, self.T_CUT, t)
            return _cam([lerp(-14.5, -13.5, u), 4.0, lerp(8.0, 7.4, u)], [0.8, 11.5, 1.2], 42, 0.004)
        k = ss(self.T_CUT, self.dur, t)          # ... then the side view, so the pour and the splash read clearly
        return _cam([lerp(-0.5, -1.5, k), 10.5, lerp(30.0, 27.0, k)], [lerp(-1.0, -2.0, k), 7.0, 0.8], 40, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "axel", 50, "gold", size=70, lift=2.6)
        img = E.lv(img, info, cam, "tiko", 1, "red", size=80, lift=3.4, shake=2.5, t=t)
        (x, y), _ = cam.world_to_screen(np.array([TK_SIT[0], 6.0, TK_SIT[1]]))
        return sysui.pop(img, (x + 220, y - 120), "SPLASH!", (t - self.T_SPLASH) / 0.8, style="blue", size=90)


# ---------------------------------------------------------------- S13 the locker
TK_IN = (X0, E.LK_Z + 2.2)                 # Tiko standing inside his locker


class Slam(Hall):
    """'Then the locker. Slam!' - Tiko stands squeezed in his locker, Axel slams the red door."""
    name, dur = "S13", 1.3
    T_SLAM = 0.7

    def door_open(self, t):
        return key(t, [(0.0, 110.0), (0.5, 110.0), (self.T_SLAM, 0.0)]) + (4.0 * math.sin((t - self.T_SLAM) * 30) *
                                                                         math.exp(-(t - self.T_SLAM) * 8) if t > self.T_SLAM else 0.0)

    def cast(self, t):
        p = stand(t, None, [(0.0, "scared"), (self.T_SLAM - 0.15, "terror")], x=TK_IN[0], y=0.9, z=TK_IN[1], yaw=0,
                  extra=dict(ra=8, la=8, hpitch=-4))
        sw = ss(0.35, self.T_SLAM, t)
        a = stand(t, None, [(0.0, "smug"), (self.T_SLAM, "laugh")], x=X0 + 4.8, y=0.0, z=E.LK_FRONT + 4.5, yaw=-130,
                  extra=dict(la=lerp(60, 95, sw), lbend=lerp(70, 10, sw), lsplay=lerp(40, -10, sw), ra=14))
        a["lean"] = -6 * sw
        return [(TIKO, p), (AXEL, a)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-2.0, -1.0, k), 9.5, lerp(27.0, 25.0, k)], [lerp(1.0, 1.0, k), 7.5, -3.0], 40, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "axel", 50, "gold", size=70, lift=2.4)
        img = E.lv(img, info, cam, "tiko", 1, "red", size=80, lift=2.2, shake=4.0 if t > self.T_SLAM else 1.0, t=t)
        img = sysui.pop(img, (720, 1060), "SLAM!", (t - self.T_SLAM) / 0.6, style="blue", size=110)
        return E.shake_img(img, 1.0 - ss(self.T_SLAM, self.T_SLAM + 0.3, t) if t >= self.T_SLAM else 0.0, t)


class Loser(Hall):
    """'"Nice level, loser."' - Axel leans on the closed red locker, grins into the camera."""
    name, dur = "S14", 1.2

    def cast(self, t):
        a = stand(t, None, [(0.0, "smug")], x=X0 + 3.4, y=0.0, z=E.LK_FRONT + 2.6, yaw=-25, spans=[(0.08, 1.0)],
                  extra=dict(la=150, lbend=30, lsplay=30, ra=20, rbend=70, hroll=-6))
        a["lean"] = 4.0
        return [(AXEL, a), (TIKO, stand(t, None, [(0.0, "sad")], x=TK_IN[0], y=0.9, z=TK_IN[1], yaw=0))]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([X0 + lerp(-1.0, 0.0, k), 4.5, E.LK_FRONT + lerp(19.0, 16.5, k)], [X0 + 2.6, 10.0, E.LK_FRONT + 2.0], 36, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "tiko", 1, "red", size=70, lift=2.0, shake=3.0, t=t)
        return E.lv(img, info, cam, "axel", 50, "gold", size=110, lift=2.4)


class Nobody(Hall):
    """'Nobody helps a level one.' - wide: kids walk past the closed red locker, nobody looks; the red Lv.1 trembles on it."""
    name, dur = "S15", 1.6
    _w = None

    def walkers(self):
        if Nobody._w is None:
            Nobody._w = [(W.KID_A, core.Walker([(-20.0, 3.0), (20.0, 3.0)], t0=0.0, speed=6.0, y=0.0), "neutral"),
                         (W.KID_C, core.Walker([(14.0, 6.0), (-20.0, 6.0)], t0=0.0, speed=5.0, y=0.0), "smile"),
                         (CAST["cheer"], core.Walker([(-8.0, 8.5), (20.0, 8.5)], t0=0.0, speed=5.5, y=0.0), "grin")]
        return Nobody._w

    def cast(self, t):
        out = []
        for k, (f, w, fc) in enumerate(self.walkers()):        # V2: each one ignores him in their own way
            p = TA.walk_pose(w, t, face=fc)
            near = math.exp(-((p.get("x", 0.0) - X0) / 4.0) ** 2)
            if k == 0:                                         # a quick glance at the locker ... and away
                p["hy"] = p.get("hy", 0.0) - 40 * near
            elif k == 1:                                       # looks the other way on purpose, chin up
                p["hy"] = p.get("hy", 0.0) + 35 * near
                p["hpitch"] = p.get("hpitch", 0.0) - 6 * near
            else:                                              # points at the red locker and laughs
                p["hy"] = p.get("hy", 0.0) - 30 * near
                p["ra"] = lerp(p.get("ra", 0.0), 95.0, near)
                p["rbend"] = lerp(p.get("rbend", 0.0), 10.0, near)
                p["twist"] = p.get("twist", 0.0) - 8 * near
                p["face"] = "laugh" if near > 0.3 else fc
            out.append((f, p))
        out.append((TIKO, stand(t, None, [(0.0, "sad")], x=TK_IN[0], y=0.9, z=TK_IN[1], yaw=0)))
        return out

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([0.0, lerp(13.0, 12.0, k), lerp(46.0, 40.0, k)], [0.0, 7.0, -2.0], 40, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "kid_a", 17, "blue", size=44, lift=2.2)
        img = E.lv(img, info, cam, "kid_c", 14, "blue", size=44, lift=2.2)
        img = E.lv(img, info, cam, "cheer", 41, "blue", size=44, lift=2.2)
        return E.lv(img, info, cam, "tiko", 1, "red", size=74, lift=1.0, shake=3.0, t=t)


# ---------------------------------------------------------------- inside the locker: the blue glow, the quest, the swipe
class Inside(Hall):
    """Tele shot straight into the open locker (door left off), then graded dark with the vent light slits = inside view."""
    door_on = False
    DARK = 0.88

    def tiko(self, t, faces, extra=None):
        return stand(t, None, faces, x=TK_IN[0], y=0.9, z=TK_IN[1], yaw=0, extra=dict(dict(ra=8, la=8), **(extra or {})))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([X0 + 0.4, 10.6, lerp(46.0, 43.0, k)], [X0, 9.6, TK_IN[1]], 15, 0.002)

    def inside(self, img, t, blue):
        img = E.vents(img, self.DARK * (1 - 0.35 * blue), y0=0.18, n=5, gap=0.045, t=t)
        return E.tint(img, 0.55 * blue, BLUE_BGR)


class Glow(Inside):
    """'In the dark, I noticed a blue glow.'"""
    name, dur = "S16", 1.8
    T_GLOW = 0.95

    def camera(self, t):                        # V3: a slow push-in out of the dark (the quest block starts wider)
        k = ss(0.0, self.dur, t)
        return _cam([X0 + 0.4, lerp(12.0, 10.6, k), lerp(64.0, 48.0, k)], [X0, lerp(10.4, 9.8, k), TK_IN[1]], 15, 0.002)

    def cast(self, t):
        return [(TIKO, self.tiko(t, [(0.0, "sad"), (self.T_GLOW + 0.1, "confused")], dict(hpitch=-10 + 14 * ss(self.T_GLOW, self.T_GLOW + 0.4, t))))]

    def overlays(self, img, t, info):
        b = ss(self.T_GLOW, self.T_GLOW + 0.5, t)
        img = self.inside(img, t, b)
        img = T.E1.glow(img, info["cam"], np.array([X0, 12.0, TK_IN[1] + 3.0]), 260, 1.6 * b, col=BLUE_BGR)
        return E.lv(img, info, info["cam"], "tiko", 1, "red", size=80, lift=2.0, alpha=0.6 + 0.4 * b)


QUEST = [("Sit-ups:  0 / 100", "", 0.62), ("Push-ups:  0 / 100", "", 1.56), ("Run:  0 / 5 km", "", 2.12), ("DEADLINE: 00:00", "accent", 2.68)]


def quest_window(img, t, t_open, shown_at, cx=540, cy=560, k=None, width=960, size=64):
    """V2: bigger type (readable on small phones)."""
    lines = [(txt if t >= ta else " ", kind) for txt, kind, ta in shown_at]
    return sysui.window(img, "DAILY QUEST", lines, (cx, cy), (t - t_open) / 0.35 if k is None else k, width=width, size=size)


class Quest(Inside):
    """'"One hundred sit-ups, one hundred push-ups, five kilometers. Deadline: midnight."' - the lines appear as he reads them.
    V2: detail shots - wide (window + Tiko), insert on the window (big type), extreme close-up of his eyes on 'Deadline',
    back to the wide for a beat of disbelief (+0.9 s)."""
    name, dur = "S17", 4.6
    C1, C2, C3 = 1.45, 2.6, 3.55

    def cast(self, t):
        up = ss(self.C3 + 0.1, self.C3 + 0.3, t) * (1 - ss(4.05, 4.25, t))    # V4: eyes go up to the window, back to us
        return [(TIKO, self.tiko(t, [(0.0, "confused"), (2.75, "shock"), (3.9, "confused")],
                                 dict(hpitch=6.0 - 5 * ss(self.C3, self.C3 + 0.4, t), hy=-8 * ss(3.9, 4.3, t),
                                      look=(0.3 * up, 0.9 * up))))]

    def camera(self, t):
        if self.C2 <= t < self.C3:              # extreme close-up of his face (eyes) in the blue light
            k = ss(self.C2, self.C3, t)
            return _cam([X0 + 0.2, 9.0, lerp(42.0, 40.0, k)], [X0, 8.8, TK_IN[1]], lerp(8.0, 7.0, k), 0.001)
        if t >= self.C3:                        # V4: his reaction as a close-up from his left (39.2 s looked like 35.5 s)
            k = ss(self.C3, self.dur, t)
            return _cam([X0 - lerp(5.0, 4.4, k), 8.4, TK_IN[1] + lerp(17.0, 15.0, k)], [X0 + 0.3, 9.6, TK_IN[1]], 24, 0.002)
        return super().camera(t)

    def overlays(self, img, t, info):
        img = self.inside(img, t, 1.0)
        img = T.E1.glow(img, info["cam"], np.array([X0, 12.0, TK_IN[1] + 3.0]), 260, 1.6, col=BLUE_BGR)
        if t < self.C1:
            return quest_window(img, t, -1.0, QUEST, cy=520)
        if t >= self.C3:                        # V4: no window here - only its light on his face; the swipe shows it again
            return img
        if t < self.C2:                         # insert: the window alone fills the frame, he is only a shadow behind it
            img = E.grade(img, 0.88)
            z = 1.0 + 0.05 * ss(self.C1, self.C2, t)
            return quest_window(img, t, -1.0, QUEST[:3], cy=760, k=1.0, width=int(1020 * z), size=int(92 * z))
        img = E.tint(img, 0.25, BLUE_BGR)        # ECU: only the deadline, big, above his eyes (never over the face)
        return sysui.window(img, "DAILY QUEST", [("DEADLINE: 00:00" if t >= 2.68 else " ", "accent")], (540, 250), 1.0, width=980, size=92)


class Swipe(Inside):
    """'I swiped it away like an ad.' - a lazy swipe; the window flies off to the left."""
    name, dur = "S18", 1.5
    T_SW = 0.55

    def camera(self, t):                        # V3: three-quarter angle from his right, the swipe crosses the frame
        k = ss(0.0, self.dur, t)
        return _cam([X0 + lerp(9.0, 8.0, k), 10.4, TK_IN[1] + lerp(32.0, 29.0, k)], [X0 + 0.5, 9.4, TK_IN[1]], 22, 0.002)

    def cast(self, t):
        sw = ss(self.T_SW - 0.2, self.T_SW + 0.1, t)
        up = ss(0.1, self.T_SW - 0.2, t) * (1 - ss(self.T_SW + 0.3, self.T_SW + 0.7, t))
        return [(TIKO, self.tiko(t, [(0.0, "confused"), (0.3, "smug")], dict(ra=lerp(8, 70, up), rbend=lerp(20, 60, up), rsplay=lerp(-24, 30, sw), twist=-6 * sw,
                                                                              hpitch=4.0, hy=-12 * sw)))]

    def overlays(self, img, t, info):
        off = ss(self.T_SW - 0.05, self.T_SW + 0.2, t)
        img = self.inside(img, t, 1.0 - off)
        img = T.E1.glow(img, info["cam"], np.array([X0, 12.0, TK_IN[1] + 3.0]), 260, 1.6 * (1 - off), col=BLUE_BGR)
        img = E.lv(img, info, info["cam"], "tiko", 1, "red", size=70, lift=1.6)
        if off < 1:                             # V4: a motion trail behind the window, so the swipe reads in one glance
            lines = [(a, b, -1.0) for a, b, c in QUEST]
            for g, a in ((0.10, 0.22), (0.05, 0.38)):
                og = ss(self.T_SW - 0.05, self.T_SW + 0.2, t - g)
                if 0.02 < og < 1 and off > 0.02:
                    gh = quest_window(img.copy(), t, -1.0, lines, cx=540 - 1500 * og, cy=300 - 80 * og, k=1.0, width=900, size=56)
                    img = (img.astype(np.float32) * (1 - a) + gh.astype(np.float32) * a).astype(np.uint8)
            img = quest_window(img, t, -1.0, lines, cx=540 - 1500 * off, cy=300 - 80 * off, k=1.0, width=900, size=56)
        return img


# ---------------------------------------------------------------- V2: on the way home - the hat is still there
class HatHome(E.Town5Dusk):
    """'On my way home, his hat was still lying there.' V4 (user: 39-51 s too uniform): two set-ups instead of one wide.
    A) 0-1.35 s an insert at ground level: the blue beanie of the vanished man on the evening pavement, Tiko's sneakers walk
    into frame and stop beside it. B) 1.35-3.3 s a low three-quarter close shot: he looks down at it (eyes, head; arms
    still), a passer-by walks behind without looking, Tiko's eyes slide away - and he decides not to care (sets up 'games')."""
    name, dur = "S18B", 3.3
    HAT = h5.Hook1.HAT
    CUT = 1.35
    STOP = (HAT[0] + 1.9, HAT[1] - 2.0)
    _w = None

    def walkers(self):
        if HatHome._w is None:
            hx, hz = self.HAT
            HatHome._w = (core.Walker([(hx + 9.0, hz - 1.2), (hx + 5.0, hz - 1.4), self.STOP], t0=0.0, speed=7.5, y=h5.WY),
                          core.Walker([(hx + 16.0, hz - 8.0), (hx - 18.0, hz - 8.6)], t0=1.0, speed=5.0, y=h5.WY))
        return HatHome._w

    def cast(self, t):
        tw, cw = self.walkers()
        p = TA.walk_pose(tw, t, face="neutral")
        down = ss(0.9, 1.5, t) * (1 - ss(2.55, 2.95, t))          # looks down at the hat ...
        away = ss(2.55, 2.95, t)                                    # ... then his eyes slide away: not my problem
        p["hy"] = p.get("hy", 0.0) - 18 * down + 14 * away
        p["hpitch"] = p.get("hpitch", 0.0) + 20 * down
        p["look"] = (-0.4 * down + 1.2 * away, -0.9 * down + 0.1 * away)
        p["face"] = "sad" if down > 0.4 else ("serious" if away > 0.5 else "neutral")
        out = [(TIKO, p)]
        if t >= cw.t0:
            c = TA.walk_pose(cw, t, face="neutral")                 # the passer-by never looks down
            c["hy"] = c.get("hy", 0.0) - 15.0
            out.append((CAST["chef"], c))
        return out

    def props(self, sc, t):
        E.beanie(sc, self.HAT[0], h5.WY, self.HAT[1], tilt=12.0)

    def camera(self, t):
        hx, hz = self.HAT
        if t < self.CUT:                                            # A: insert, lens almost on the pavement
            k = ss(0.0, self.CUT, t)
            return _cam([hx - 4.0, h5.WY + 1.4, hz + lerp(9.0, 8.2, k)], [hx + 0.9, h5.WY + 2.4, hz - 0.4], 40, 0.02)
        k = ss(self.CUT, self.dur, t)                               # B: low 3/4 close on him, the hat at the bottom edge
        sx, sz = self.STOP
        return _cam([sx - 9.5, h5.WY + 5.2, sz + lerp(20.0, 18.5, k)], [sx - 1.6, h5.WY + 6.6, sz], 38, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        if t >= self.CUT:
            return E.lv(img, info, cam, "tiko", 1, "red", size=84, lift=2.3, shake=1.5, t=t)   # (no 2nd badge on his cap)
        return img


SHOTS = [Axel(), Shove(), Milk(), Slam(), Loser(), Nobody(), Glow(), Quest(), Swipe(), HatHome()]
