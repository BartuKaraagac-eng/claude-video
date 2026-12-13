"""EP005 Teil 1 - Hook shots (writers/2_hook.md): H01 the man stubs his toe, the number flips 1 -> 0, he dissolves, the beanie
stays; H02 crane up to the whole town full of numbers, Tiko is the next level 1. Reuses EP004T5's street helpers (badge, ring,
flash, look_at). The dissolve is particles that rise from the body in its colours (the figure itself is cut out at the flip)."""
import math
import os
import sys

import numpy as np

sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ep004t5"))
import t10 as T            # noqa: E402  (badge, flash, ring, look_at, ss, lerp, _cam, W, CAST, WY ...)
import core                # noqa: E402
import kit                 # noqa: E402
import stages              # noqa: E402
import sysui               # noqa: E402
import tiko_anim as TA     # noqa: E402
import motion as M         # noqa: E402
import world5              # noqa: E402
import ep5u as E            # noqa: E402
from kit import TIKO, stand, lerp   # noqa: E402

ss, _cam, WY, CAST, W = T.ss, T._cam, T.WY, T.CAST, T.W
MAN = world5.MAN
SPOT = (0.6, 6.0)                                     # where the man stops and goes down (x, z)
STONE_X = 1.7                                         # the kerb stone ahead of his toe


def particles(sc, t0, t, cols, n=70, base=(0.0, 0.0), h=9.0, spread=0.0):
    """Body dissolves into small cubes that rise and spiral up from the feet, in the body colours."""
    u = t - t0
    if u < 0:
        return
    for k in range(n):
        r1, r2, r3 = (math.sin(k * 12.9898 + s) * 43758.5453 % 1.0 for s in (1.0, 2.0, 3.0))
        v = u - (r1 * 0.5)                              # pieces leave one after another
        if v <= 0 or v > 1.4:
            continue
        a = k * 2.4 + v * 3.0
        rad = 0.6 + 1.2 * r2 + v * 0.8
        y = WY + 0.4 + h * r1 * 0.8 + v * (3.0 + 6.0 * r3)
        s = (0.14 + 0.16 * r2) * (1.0 - ss(0.7, 1.4, v))
        col = cols[k % len(cols)]
        bx = base[0] + spread * (2 * r3 - 1)
        sc.add("sph", (), kit.Mt(bx + rad * math.cos(a), y, base[1] + rad * math.sin(a)) @ kit.Ms(s), col, 0.4, shadow=False)


class Hook1(E.Town5):
    """H01+H02: walks in, the toe hits the kerb stone (0.45 s), one hop, he FALLS flat on his face (0.85-1.25 s) and lies there,
    tries to push up; on "down" the number flips 1 -> 0, he flickers and dissolves into rising cubes, the beanie stays."""
    name, dur = "S01", 3.9
    T_STUB, T_FALL, T_DOWN, T_FLIP, T_GONE = 0.45, 0.85, 1.25, 2.72, 3.0
    ARMS = M.Act([(0.4, 0.4, dict(ra=105, rbend=28, rsplay=34, la=70, lbend=38, lsplay=26, hpitch=-10)),
                  (0.9, 0.45, dict(ra=150, rbend=20, la=160, lbend=14, lsplay=30, hpitch=-14))], t_end=3.0, lead="r", seed=21,
                 persona="adult", breathe=0.0)
    _w = None

    def walker(self):
        if Hook1._w is None:
            Hook1._w = core.Walker([(-3.0, SPOT[1]), (SPOT[0], SPOT[1])], t0=0.0, speed=7.0, y=WY)
        return Hook1._w

    def visible(self, t):
        if t >= self.T_GONE:
            return False
        if t >= self.T_FLIP + 0.06:                       # flicker before he is gone
            return int((t - self.T_FLIP) * 30) % 2 == 0
        return True

    def cast(self, t):
        if not self.visible(t):
            return []
        p = TA.walk_pose(self.walker(), t, face="neutral")
        if t >= self.T_STUB:                              # toe hits the stone: pitch forward, one foot up, one hop
            k = T.ss(self.T_STUB, self.T_STUB + 0.25, t)
            h = abs(math.sin((t - self.T_STUB) * 8.0)) * 0.8 * (1 - T.ss(self.T_FALL - 0.1, self.T_FALL, t))
            p["lean"] = p.get("lean", 0.0) + (-15.0) * k
            p["ll"] = lerp(p.get("ll", 0.0), -78.0, k)
            p["rl"] = lerp(p.get("rl", 0.0), 8.0, k)
            p["y"] = p.get("y", 0.0) + h
            p["face"] = "terror" if t > self.T_STUB + 0.1 else p.get("face")
            M.blend(p, self.ARMS.sample(t), k)
        if t >= self.T_FALL:                              # topples forward about the feet and lands flat, a small bounce
            f = T.ss(self.T_FALL, self.T_DOWN, t) ** 1.6
            bounce = 3.0 * math.sin(min(1.0, max(0.0, (t - self.T_DOWN) / 0.25)) * math.pi)
            p["lean"] = lerp(p["lean"], -86.0 + bounce, f)
            p["ll"] = lerp(p["ll"], -10.0, f)
            p["rl"] = lerp(p["rl"], 6.0, f)
            p["y"] = WY + 1.05 * f + p["y"] * 0 if f > 0.98 else lerp(p["y"], WY + 1.05, f)
            p["face"] = "terror" if t < self.T_DOWN + 0.4 else "sad"
            push = T.ss(1.7, 2.2, t) * (1 - T.ss(2.35, 2.6, t))       # tries to push himself up, gives up
            p["ra"] = lerp(p.get("ra", 0.0), 175.0 - 40 * push, f)
            p["la"] = lerp(p.get("la", 0.0), 172.0 - 36 * push, f)
            p["rbend"] = lerp(p.get("rbend", 0.0), 18.0 + 30 * push, f)
            p["lbend"] = lerp(p.get("lbend", 0.0), 12.0 + 26 * push, f)
            p["lean"] -= -6.0 * push
            kick = math.sin(T.ss(1.45, 1.75, t) * math.pi)                # a leg twitches before he tries to get up
            p["rl"] += 18.0 * kick
            p["hpitch"] = lerp(p.get("hpitch", 0.0), -20.0 + 22 * push, f)
            p["still"] = True
        return [(MAN, p)]

    HAT = (SPOT[0] + 10.6, SPOT[1] + 0.6)

    def props(self, sc, t):
        sc.add("box", (2.4, 0.8, 1.4, 0.08), kit.Mt(STONE_X, WY + 0.4, SPOT[1]), (176, 176, 180), 0.5)   # kerb stone
        if t >= self.T_GONE:                              # beanie stays where his head was
            u = min(1.0, (t - self.T_GONE) / 0.22)
            E.beanie(sc, self.HAT[0], lerp(WY + 1.0, WY, u * u), self.HAT[1], tilt=lerp(-70.0, 12.0, u))
        if t >= self.T_FLIP:
            particles(sc, self.T_FLIP, t, [(176, 138, 62), (58, 58, 64), (250, 214, 40), (42, 93, 158)], n=90,
                      base=(SPOT[0] + 5.5, SPOT[1]), h=2.0, spread=5.0)

    def camera(self, t):
        w = T.ss(0.0, 0.6, t)                             # follows the walk ...
        d = T.ss(self.T_FALL - 0.25, self.T_DOWN + 0.1, t)  # ... then rises a little to see him lying full length
        fx = lerp(lerp(-0.4, SPOT[0] + 1.4, w), SPOT[0] + 7.6, d)
        k = T.ss(0.0, self.dur, t)
        # V4: rises less and stays closer (the lower half was empty grey street); the kerb, puddle and hydrant fill it
        return _cam([fx + lerp(3.5, 1.0, k), lerp(WY + 6.0, WY + 8.0, d), lerp(37.0, 34.0, k) + 4.0 * d],
                    [fx, lerp(WY + 6.4, WY + 3.4, d), SPOT[1]], 34, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        if t < self.T_GONE and "man" in info.get("info", info):
            flip = T.ss(self.T_FLIP - 0.02, self.T_FLIP + 0.06, t)
            # V4 hook: the number visibly drops twice in the first 3 s ("It only goes down"): 2 -> 1 when he hits the
            # ground, 1 -> 0 on the flip. The first drop makes the viewer watch the badge before the rule is said.
            lvl, st = (2, "blue") if t < self.T_DOWN else ((1, "red") if flip < 0.5 else (0, "red"))
            shake = 1.0 + (0.1 * math.sin(t * 60.0) if self.T_STUB <= t < self.T_STUB + 0.3 or self.T_DOWN <= t < self.T_DOWN + 0.3 else 0.0)
            Hm = info.get("info", info)["man"][0]["Hm"]
            hc = (Hm @ np.array([0, 0.9, 0, 1.0]))[:3]          # head centre + world up: right above him, standing or lying
            img = sysui.badge(img, cam, hc, lvl, lift=lerp(2.4, 2.4, T.ss(self.T_FALL, self.T_DOWN, t)),
                              size=int(165 * shake * (1.0 + 0.12 * flip)), style=st)
            (bx, by), _ = cam.world_to_screen(hc)
            img = sysui.pop(img, (bx + 250, by - 420), "-1", (t - self.T_DOWN) / 0.9, style="red", size=96)
        img = T.flash(img, 0.35 * (1 - T.ss(self.T_FLIP, self.T_FLIP + 0.18, t)) if t >= self.T_FLIP else 0)
        img = T.ring(img, cam, (SPOT[0] + 5.5, WY + 1.5, SPOT[1]), (t - self.T_FLIP) / 0.6, col=(60, 60, 255))
        return img


class Hook2(E.Town5):
    """H03: 1.8-4.2 s. The camera cranes up to the whole town: numbers over every head, Tiko is the only level 1."""
    name, dur = "S02", 3.0
    _W = None

    def walkers(self):
        if Hook2._W is None:
            Hook2._W = [(CAST["jock"], core.Walker([(24, 18), (-8, 18)], t0=0.0, speed=7, y=WY), "smug"),
                        (CAST["chef"], core.Walker([(-20, 2), (-4, 2)], t0=0.0, speed=5, y=WY), "neutral"),
                        (CAST["mayor"], core.Walker([(22, 10), (8, 10)], t0=0.0, speed=5, y=WY), "smile"),
                        (W.KID_C, core.Walker([(-24, 14), (4, 14)], t0=0.0, speed=7, y=WY), "smile"),
                        (CAST["nerd"], core.Walker([(14, -2), (-12, -2)], t0=0.0, speed=6, y=WY), "neutral"),
                        (W.KID_A, core.Walker([(-14, 8), (10, 8)], t0=0.0, speed=6, y=WY), "neutral"),
                        (CAST["goth"], core.Walker([(12, -3), (-14, -3)], t0=0.0, speed=6, y=WY), "neutral"),
                        (CAST["cheer"], core.Walker([(-18, 26), (14, 26)], t0=0.0, speed=7, y=WY), "grin"),
                        (CAST["punk"], core.Walker([(20, -6), (-6, -6)], t0=0.0, speed=5, y=WY), "smug"),
                        (CAST["scientist"], core.Walker([(-30, 20), (-6, 20)], t0=0.0, speed=5, y=WY), "neutral")]
        return Hook2._W

    LV = {"jock": 35, "chef": 22, "mayor": 80, "kid_c": 17, "nerd": 8, "kid_a": 12, "goth": 28, "cheer": 41, "punk": 19, "scientist": 55}

    def cast(self, t):
        out = []
        for f, w, fc in self.walkers():
            out.append((f, TA.walk_pose(w, t, face=fc)))
        tk = stand(t, M.Act([(0.4, 0.5, dict(ra=18, rbend=60, la=12, lbend=44, hpitch=-8))], t_end=3.0, lead="r", seed=2,
                            persona="tiko", glances=False), [(0.0, "scared")], x=SPOT[0] + 1.9, y=WY, z=SPOT[1] - 6.0, yaw=200)
        out.append((TIKO, tk))
        return out

    def props(self, sc, t):
        sc.add("box", (2.4, 0.8, 1.4, 0.08), kit.Mt(STONE_X, WY + 0.4, SPOT[1]), (176, 176, 180), 0.5)
        E.beanie(sc, Hook1.HAT[0], WY, Hook1.HAT[1], tilt=12.0)

    def camera(self, t):
        k = T.ss(0.0, 2.1, t)                             # crane: from the hat (low, close) up to the whole street
        hx = Hook1.HAT[0]
        # V4: ends lower (62 -> 46) and aims at the bank, so facades and crowd fill the frame instead of empty asphalt
        return _cam([lerp(hx + 2.0, 7.0, k), lerp(WY + 9.0, 46.0, k), lerp(18.0, 74.0, k)], [lerp(hx, 2.0, k), lerp(WY + 0.6, 7.0, k), lerp(SPOT[1] + 2.0, 4.0, k)],
                    lerp(34, 50, k), 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        figs = info.get("info", info)
        tk = cam.world_to_screen(T.head_top(info, "tiko"))[0] if "tiko" in figs else (-9999, -9999)
        for n, l in self.LV.items():                 # crowd badges, except where they would sit on Tiko's (his stays free)
            if n in figs:
                (bx, by), _ = cam.world_to_screen(T.head_top(info, n))
                if abs(bx - tk[0]) < 170 and abs(by - tk[1]) < 120:
                    continue
            img = T.badge(img, info, cam, n, l, "gold" if l >= 50 else "blue", size=56)
        pulse = 1.0 + 0.12 * math.sin(t * 12.0)
        img = T.badge(img, info, cam, "tiko", 1, "red", size=int(96 * pulse), lift=1.1)
        return img


TK = (SPOT[0] + 1.9, SPOT[1] - 6.0)                  # where Tiko stands in the crane shot
# V3: fear = small. Arms hang close to the body, shoulders a little up; the eyes and the head do the acting (no hand hovering).
SMALL = M.Act([(-0.5, 0.4, dict(ra=7, rbend=16, rsplay=-8, la=6, lbend=14, lsplay=-8, hpitch=-5))], t_end=4.0, lead="r", seed=3,
              amp=0.8, persona="tiko", glances=False)


def front_cam(x, z, yaw, dist, h, th, fov, side=0.0, ap=0.006):
    """Camera in front of a figure (yaw = the way it faces), looking back at it."""
    a = math.radians(yaw)
    fx, fz = math.sin(a), math.cos(a)
    return _cam([x + fx * dist + fz * side, h, z + fz * dist - fx * side], [x, th, z], fov, ap)


class TikoClose(E.Town5):
    """H05 'Mine is level one.': close on Tiko, he gulps, shoulders up, rubs his arm; the red Lv.1 trembles."""
    name, dur = "S03", 1.5

    def cast(self, t):
        gulp = math.sin(T.ss(0.5, 0.9, t) * math.pi)
        down = ss(0.2, 0.45, t) * (1 - ss(0.9, 1.2, t))             # eyes drop to his own badge-less hands, come back up
        p = stand(t, SMALL, [(0.0, "scared"), (0.55, "sad")], x=TK[0], y=WY, z=TK[1], yaw=20,
                  extra=dict(hpitch=-5 - 4 * gulp, look=(0.2 * down, -1.0 * down)))
        return [(TIKO, p)]

    def camera(self, t):
        k = T.ss(0.0, self.dur, t)
        # V4: three-quarter and a little from above (small kid, big world) instead of straight-on; S04 swings round to his eyes
        return front_cam(TK[0], TK[1], 20, lerp(26.0, 21.0, k), WY + lerp(12.5, 11.8, k), WY + 8.4, 30, side=lerp(8.0, 5.5, k))

    def overlays(self, img, t, info):
        pulse = 1.0 + 0.08 * math.sin(t * 14.0)
        return E.lv(img, info, info["cam"], "tiko", 1, "red", size=int(150 * pulse), lift=2.4, shake=3.0, t=t)


class TikoKerb(E.Town5):
    """H06 'Guess who's next?': Tiko lifts his foot WAY over a tiny kerb stone, tiptoes across, breathes out."""
    name, dur = "S04", 1.7
    STONE = (TK[0] + 1.2, TK[1])
    _w = None

    def walker(self):
        if TikoKerb._w is None:
            TikoKerb._w = core.Walker([(TK[0] - 5.0, TK[1]), (TK[0] + 6.0, TK[1])], t0=0.0, speed=4.6, y=WY)
        return TikoKerb._w

    def cast(self, t):
        p = TA.walk_pose(self.walker(), t, face="scared")
        x = p.get("x", 0.0)
        over = math.exp(-((x - self.STONE[0]) / 1.4) ** 2)
        p["y"] = p.get("y", WY) + 2.0 * over
        p["lean"] = p.get("lean", 0.0) + 10.0 * over
        p["ll"] = p.get("ll", 0.0) - 70.0 * over
        p["ra"], p["la"] = 40.0 + 40 * over, 30.0 + 50 * over                # arms out for balance
        if t > 1.2:
            p["face"] = "smile"
        return [(TIKO, p)]

    def props(self, sc, t):
        sc.add("box", (2.4, 0.8, 1.6, 0.08), kit.Mt(self.STONE[0], WY + 0.4, self.STONE[1] + 1.0), (176, 176, 180), 0.5)

    def camera(self, t):
        k = T.ss(0.0, self.dur, t)
        x = lerp(TK[0] - 1.5, TK[0] + 3.0, k)
        return _cam([x, WY + 3.2, TK[1] + 30.0], [x, WY + 6.0, TK[1]], 34, 0.006)

    def overlays(self, img, t, info):
        return E.lv(img, info, info["cam"], "tiko", 1, "red", size=90, lift=2.2, shake=2.0, t=t)


class TikoFace(E.Town5):
    """H06 'Guess who's next?' (V3): no stumble. The push-in of S03 carries on into his eyes. He stays still; only the eyes act:
    they slide to the side (where the man vanished), a small gulp, then they come back to the lens. The red Lv.1 trembles."""
    name, dur = "S04", 1.7
    YAW = 20.0

    def cast(self, t):
        side = T.ss(0.1, 0.3, t) * (1 - T.ss(0.95, 1.15, t))
        gulp = math.sin(T.ss(0.6, 0.9, t) * math.pi)
        p = stand(t + 1.5, SMALL, [(0.0, "sad"), (2.5, "scared")], x=TK[0], y=WY, z=TK[1], yaw=self.YAW,   # S03's act goes on
                  extra=dict(hpitch=-5 - 3 * gulp, hroll=-1.0, hy=-7 * side, look=(-2.2 * side, -0.3 * gulp)))
        return [(TIKO, p)]

    def camera(self, t):
        k = T.ss(0.0, self.dur + 0.3, t)                                  # continues S03's push-in (same start), ends on the eyes
        return front_cam(TK[0], TK[1], self.YAW, lerp(21.0, 14.5, k), WY + lerp(11.8, 8.7, k), WY + lerp(8.4, 8.2, k),
                         lerp(30, 27, k), side=lerp(5.5, 0.6, k))          # ends at eye level on the face, not the cap

    def overlays(self, img, t, info):
        pulse = 1.0 + 0.06 * math.sin(t * 16.0)
        k = T.ss(0.0, 0.8, t)                                              # badge from S03's size down, so the face takes over
        return E.lv(img, info, info["cam"], "tiko", 1, "red", size=int(lerp(150, 115, k) * pulse), lift=lerp(2.4, 1.4, k),
                    shake=2.0, t=t)


SHOTS = [Hook1(), Hook2(), TikoClose(), TikoFace()]
