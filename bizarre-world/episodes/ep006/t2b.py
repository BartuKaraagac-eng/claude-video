"""EP006 Teil 2 - beats 6-10 (writers/1_beats.md): the 30-day montage (each day opens with a calendar card), the canteen and the
split screen, Axel alone, the mayor who does not clap (and nobody blesses his sneeze), the control room under town hall,
'65 -> 0', CONFIRM, click, black. Module name t2b (not act*/world*)."""
import math

import cv2
import numpy as np

import s6
import t2a
from t2a import calendar, flash, BLUE_BGR, lying
import mfig
import core
import kit
import sysui
import motion as M
import tiko_anim as TA
import ep5u as E
import h5
import p1w
import p2s
import p3h
import world5
from h5 import T, W, CAST
from kit import TIKO, SISTER, stand, lerp, Mt, My, Mx, Ms

ss, key, _cam = T.ss, T.key, T._cam
spring, gaze = s6.spring, s6.gaze
WYS = h5.WY
AXEL = world5.AXEL
MAYOR = CAST["mayor"]
X0 = p2s.X0
GREEN = (120, 255, 140)                  # BGR-ish screen green
RED = (60, 60, 255)

# the sister's tongue (episode-level face, mfig untouched): her smug face with the tongue out
mfig.FACE.setdefault("tongue_out", dict(mfig.FACE["smug"], tongue=1.0, mo=0.3, mw=0.34))


class FixedCam:
    """Stand-in camera for a badge at a fixed screen point (sysui.badge projects through cam.world_to_screen)."""
    def __init__(self, x, y):
        self.xy = (x, y)

    def world_to_screen(self, p):
        return self.xy, 10.0


def act(keys, t_end, seed, persona="tiko", lead="r"):
    return M.Act(keys, t_end=t_end, lead=lead, seed=seed, persona=persona, glances=False)


def rain(img, t, amt=1.0, seed=3):
    """Rain streaks + a cold grade."""
    H, W_ = img.shape[:2]
    lay = np.zeros((H, W_), np.float32)
    rng = np.random.default_rng(seed)
    n = int(260 * amt)
    xs, ys, sp = rng.uniform(0, W_, n), rng.uniform(0, H, n), rng.uniform(0.8, 1.3, n)
    L_ = 46 * H / 1920
    for x, y, s in zip(xs, ys, sp):
        yy = (y + t * 2600 * s * H / 1920) % H
        xx = (x - t * 300 * s) % W_
        cv2.line(lay, (int(xx), int(yy)), (int(xx - 0.25 * L_ * s), int(yy + L_ * s)), 0.55, 1, cv2.LINE_AA)
    img = E.tint(img, 0.25 * amt, (120, 90, 60))
    out = img.astype(np.float32) + lay[..., None] * np.array((235, 225, 215), np.float32) * 0.55
    return np.clip(out, 0, 255).astype(np.uint8)


# ======================================================================== montage (beat 6)
class Home(t2a.Room):
    pass


class M01(Home):
    """Day 2: push-up forty-one - the arms give, face into the carpet. Clock 23:58, the badge stays 2 (made it at 23:59)."""
    name, dur = "M01", 2.6
    SPOT = (-3.0, 2.0)
    T_FAIL = 1.55

    def cast(self, t):
        if t < self.T_FAIL:
            c = 0.5 - 0.5 * math.cos(t * 2 * math.pi / 0.55)
        else:
            c = 1.0 - ss(self.T_FAIL, self.T_FAIL + 0.2, t)                   # all the way down, stays there
        pitch = lerp(-72.0, -84.0, c)                                            # body angle from vertical (forward)
        a = math.radians(-pitch)
        hip_y = 2.55 * math.cos(a) + 0.35 + 0.02
        shake = 1.5 * math.sin(t * 40) * ss(0.7, self.T_FAIL, t) * (1 - ss(self.T_FAIL, self.T_FAIL + 0.1, t))
        p = kit.simple(t, [(0.0, "determined"), (0.8, "rage"), (self.T_FAIL + 0.05, "ko")], x=self.SPOT[0], y=hip_y,
                       z=self.SPOT[1], yaw=90, lean=pitch, rl=0.0, ll=0.0, ground=False, still=True)
        p.update(ra=-pitch + lerp(-4, 22, c) + shake, la=-pitch + lerp(-4, 22, c) - shake, rbend=lerp(8, 70, c), lbend=lerp(8, 70, c),
                 rsplay=24.0, lsplay=24.0, hpitch=-26 + 16 * ss(self.T_FAIL, self.T_FAIL + 0.2, t))
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([self.SPOT[0] + lerp(24.0, 22.0, k), 5.0, self.SPOT[1] + lerp(17.0, 15.5, k)], [self.SPOT[0] + 6.0, 2.6, self.SPOT[1]],
                    40, 0.004)                                                  # V7 QC: head no longer cut at the right edge

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "tiko", 2, "blue", size=64, lift=1.8)
        img = sysui.window(img, "TODAY", [("Push-ups:  41 / 100", ""), ("23:58", "accent")], (540, 1560), 1.0, width=640, size=52)
        (x, y), _ = cam.world_to_screen(E.head_c(info, "tiko"))
        img = sysui.pop(img, (x, y - 80), "FLOP", (t - self.T_FAIL - 0.12) / 0.8, style="red", size=70)
        return calendar(img, t, 2)


class M02(E.Town5Dusk):
    """Day 3: rain; he runs, slips in a puddle, sits in it - and gets up. Five."""
    name, dur = "M02", 1.7
    T_SLIP = 0.75
    _r = None

    def runner(self):
        if M02._r is None:
            M02._r = core.Runner([(h5.TK[0] - 12.0, h5.TK[1]), (h5.TK[0] + 30.0, h5.TK[1])], t0=0.0, speed=10.0, y=WYS)
        return M02._r

    def cast(self, t):
        if t < self.T_SLIP:
            return [(TIKO, TA.sprint_pose(self.runner(), t, face="determined"))]
        x, z, _ = self.runner().at(self.runner().dist(self.T_SLIP))
        u = ss(self.T_SLIP, self.T_SLIP + 0.25, t)
        up = ss(1.25, 1.6, t)
        L_ = lerp(lerp(0.0, 40.0, u), 0.0, up)
        p = lying(t, [(0.0, "determined"), (self.T_SLIP + 0.05, "shock"), (1.0, "angry")], (x + 1.5 * u, WYS + lerp(0.95, 3.1, up) * 1.0, z), 90,
                  L_, ra=lerp(40, 80, u) * (1 - up), la=lerp(30, 70, u) * (1 - up))
        return [(TIKO, p)]

    def camera(self, t):
        r = self.runner()
        x, z, _ = r.at(r.dist(min(t, self.T_SLIP)))
        return _cam([x + 6.0, WYS + 4.5, z + 17.0], [x + 1.0, WYS + 4.0, z], 42, 0.006)

    def props(self, sc, t):
        x, z, _ = self.runner().at(self.runner().dist(self.T_SLIP))
        sc.add("cyl", (3.4, 3.4, 0.03, 32), Mt(x + 1.0, WYS + 0.02, z), (70, 90, 120), 0.98, owner="puddle")

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = rain(img, t)
        x, z, _ = self.runner().at(self.runner().dist(self.T_SLIP))
        (sx, sy), _ = cam.world_to_screen(np.array([x + 1.0, WYS, z]))
        img = sysui.pop(img, (sx, sy - 160), "SPLASH", (t - self.T_SLIP) / 0.7, style="blue", size=74)
        lvl = 5 if t > 1.3 else 2
        img = E.lv(img, info, cam, "tiko", lvl, "gold" if lvl == 5 else "blue", size=64, lift=2.2)
        return calendar(img, t, 3)


class M03(Home):
    """Day 5: muscle ache - he can't lift the spoon; his sister feeds him... then holds out her hand. A coin."""
    name, dur = "M03", 3.8
    TK_ = (8.0, 5.6, -6.6)                 # sitting on the bed edge, facing +z
    SIS = (12.5, -2.0)
    T_SPOON, T_HAND = 1.5, 2.5

    def cast(self, t):
        root = (self.TK_[0], self.TK_[1] - 1.55, self.TK_[2])
        trem = 2.0 * math.sin(t * 33) * (1 - ss(0.7, 0.9, t))
        p = kit.simple(t, [(0.0, "sob"), (self.T_SPOON + 0.2, "chew"), (self.T_HAND, "shock")], x=root[0], y=root[1], z=root[2],
                       yaw=0, sit=True)
        lift = ss(0.1, 0.45, t) * (1 - ss(0.55, 0.85, t))                        # tries to lift the spoon - gives up
        p.update(ra=lerp(8, 36, lift) + trem, rbend=lerp(10, 50, lift), la=6.0, lbend=10.0, rsplay=12.0, lsplay=12.0,
                 hpitch=6.0, hy=spring([(0.0, 0.0), (self.T_SPOON - 0.2, 18.0), (self.T_HAND, 24.0)], t, f=2.0, zeta=0.8))
        if t < 0.85:
            p["hold_r"] = kit.hold_world(kit.P_spoon, 0)
        feed = ss(self.T_SPOON - 0.35, self.T_SPOON, t) * (1 - ss(self.T_SPOON + 0.5, self.T_SPOON + 0.8, t))
        hand = ss(self.T_HAND - 0.2, self.T_HAND + 0.1, t)
        sy = 180 + math.degrees(math.atan2(self.TK_[0] - self.SIS[0], self.TK_[2] - self.SIS[1])) - 180
        q = stand(t, act([(-0.5, 0.3, dict(hy=-10)), (self.T_HAND, 0.3, dict(hy=8, hpitch=-6, body_lean=2))], 4.0, 52, persona="kid"),
                  [(0.0, "smile"), (self.T_HAND, "smug")], x=self.SIS[0], y=0.0, z=self.SIS[1], yaw=sy)
        q.update(ra=lerp(8, 70, feed) + lerp(0, 62, hand), rbend=lerp(10, 40, feed) + lerp(0, 4, hand), rsplay=8.0)
        if feed > 0.05 and t < self.T_SPOON + 0.8:
            q["hold_r"] = kit.hold_world(kit.P_spoon, sy + 180)
        return [(TIKO, p), (SISTER, q)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(1.0, 2.0, k), 9.5, lerp(16.0, 14.5, k)], [10.5, 7.5, -4.0], 42, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "tiko", 5, "blue", size=56, lift=2.0)
        img = E.lv(img, info, cam, "sister", 27, "blue", size=56, lift=2.0)
        if "sister" in info.get("info", info):
            (x, y), _ = cam.world_to_screen(E.head_c(info, "sister"))
            img = sysui.pop(img, (x - 130, y + 40), "$1", (t - self.T_HAND - 0.15) / 1.0, style="gold", size=96)
        return calendar(img, t, 5)


class M04(p1w.Dog):
    """Day 7: thirteen. The proud dog (12) sits in front of Tiko, sees his 13 - and lies down flat, head turned away."""
    name, dur = "M04", 2.2
    T_SEE, T_DOWN = 0.55, 1.05
    TK_ = (p1w.Dog.POS[0] - 5.0, p1w.Dog.POS[1] + 1.5)

    def cast(self, t):
        yaw = math.degrees(math.atan2(self.POS[0] - self.TK_[0], self.POS[1] - self.TK_[1]))
        p = stand(t, act([(-0.5, 0.3, dict(hpitch=10)), (0.5, 0.35, dict(hy=-6, hpitch=14, body_lean=2))], 3.0, 53),
                  [(0.0, "serious"), (1.3, "smug")], x=self.TK_[0], y=0.0, z=self.TK_[1], yaw=yaw)
        return [(TIKO, p)]

    def props(self, sc, t):
        see = ss(self.T_SEE - 0.1, self.T_SEE + 0.15, t)
        down = ss(self.T_DOWN, self.T_DOWN + 0.35, t)
        hy = lerp(lerp(10 * math.sin(t * 2.0), -55.0, see), 35.0, down)
        Md = kit.Mt(self.POS[0], -0.9 * down, self.POS[1]) @ kit.My(20) @ kit.Mx(10 * down) @ kit.Ms(1.25, lerp(1.0, 0.72, down), 1.25)
        kit.P_dog(sc, Md, tail=lerp(25 * math.sin(t * 14.0), -20.0, see), head_yaw=hy)
        Hm = Md @ kit.Mt(0, 3.4, 0.25) @ kit.My(hy)
        self.dog_head = (Hm @ np.array([0, 0.9, 0, 1.0]))[:3]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return h5.front_cam(self.POS[0] - 2.8, self.POS[1] + 0.5, 25, lerp(28.0, 25.0, k), 6.5, 4.5, 38)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv_at(img, cam, self.dog_head + np.array([0, 1.4, 0]), 12, "blue", size=70)
        g = 1 + 0.3 * math.exp(-((t - self.T_SEE) / 0.15) ** 2)
        img = E.lv(img, info, cam, "tiko", 13, "gold", size=int(76 * g), lift=2.2)
        return calendar(img, t, 7)


class M05(p1w.Sister):
    """Day 12: twenty-eight. The sister sticks her tongue out at him (as in Part 1), reads his 28 - the tongue goes back in."""
    name, dur = "M05", 2.7
    T_READ = 1.5

    def cast(self, t):
        q = stand(t, act([(-0.5, 0.3, dict(hpitch=-4, hroll=4)), (self.T_READ, 0.3, dict(hpitch=6, hy=6, body_lean=-3)),
                          (2.0, 0.4, dict(hpitch=2, hy=-4, hroll=-3))], 4.0, 54, persona="kid"),
                  [(0.0, "tongue_out"), (self.T_READ + 0.2, "neutral"), (2.1, "awkward")], x=self.POS[0], y=0.0, z=self.POS[1], yaw=15)
        q["look"] = gaze([(0.0, 1.2, 0.0), (self.T_READ, 0.6, 0.9), (2.1, -0.6, -0.2)], t)
        return [(SISTER, q)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return h5.front_cam(self.POS[0], self.POS[1], 15, lerp(21.0, 18.0, k), 8.0, 6.5, 32)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "sister", 27, "blue", size=90, lift=2.4)
        g = 1 + 0.3 * math.exp(-((t - self.T_READ + 0.2) / 0.15) ** 2)
        img = sysui.badge(img, FixedCam(870, 530), np.zeros(3), 28, lift=0.0, size=int(96 * g), style="gold")     # his badge, off frame right (V7 QC: off her face)
        return calendar(img, t, 12)


class M06(E.Town5):
    """Day 18: forty. No words - he sprints past; two neighbours stop and turn their heads after him."""
    name, dur = "M06", 1.3
    _r = None
    NB = (("chef", h5.TK[0] + 8.5, h5.TK[1] - 7.0), ("postman", h5.TK[0] + 11.5, h5.TK[1] - 8.0))   # V7 QC: right, deeper

    def runner(self):
        if M06._r is None:
            M06._r = core.Runner([(h5.TK[0] - 4.0, h5.TK[1]), (h5.TK[0] + 40.0, h5.TK[1])], t0=0.0, speed=17.0, y=WYS)
        return M06._r

    def cast(self, t):
        p = TA.sprint_pose(self.runner(), t, face="determined")
        out = [(TIKO, p)]
        for k, (n, x, z) in enumerate(self.NB):
            tx = p["x"]
            to = math.degrees(math.atan2(tx - x, h5.TK[1] - z))
            q = stand(t, None, [(0.0, "neutral"), (0.5 + 0.15 * k, "shock")], x=x, y=WYS, z=z, yaw=lerp(0, to, 0.8),
                      extra=dict(hy=0.0))
            out.append((CAST[n], q))
        return out

    def camera(self, t):
        return _cam([h5.TK[0] + 7.5, WYS + 5.5, h5.TK[1] + 24.0], [h5.TK[0] + 5.5, WYS + 5.0, h5.TK[1] - 3.0], 46, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "tiko", 40, "gold", size=64, lift=2.2)
        r = self.runner()
        tx = r.at(r.dist(t))[0]
        for (n, x, z), lvl in zip(self.NB, (22, 9)):          # their badges step aside while his passes (no badge pile-up)
            img = E.lv(img, info, cam, n, lvl, "blue", size=44, lift=2.2, alpha=ss(1.5, 3.5, abs(tx - x)))
        return calendar(img, t, 18, t0=-0.62)                   # V7 QC: card already small - no big card over the neighbours


class M07(p2s.Hall):
    """Day 24: fifty-two. Axel comes in for the shove, reads 52 over Tiko's head - the shove turns into a pat on the shoulder."""
    name, dur = "M07", 3.0
    T_PUSH, T_PAT = 1.3, 1.9
    AX = (3.9, 1.2)

    def cast(self, t):
        wind = ss(0.8, self.T_PUSH, t) * (1 - ss(self.T_PUSH + 0.1, self.T_PAT, t))
        pat = ss(self.T_PAT - 0.15, self.T_PAT + 0.15, t)
        tap = 4 * max(0.0, math.sin((t - self.T_PAT) * 14)) * pat * (1 - ss(2.6, 2.8, t))
        a = stand(t, act([(-0.5, 0.3, dict(body_lean=-4, hpitch=-4)), (self.T_PUSH, 0.25, dict(hpitch=-12, body_lean=4)),
                          (self.T_PAT, 0.3, dict(hpitch=4, hy=-8, body_lean=-2))], 4.0, 55, persona="adult"),
                  [(0.0, "smug"), (self.T_PUSH, "angry"), (self.T_PUSH + 0.15, "shock"), (self.T_PAT, "awkward")],
                  x=self.AX[0], y=0.0, z=self.AX[1], yaw=-90)
        a.update(ra=lerp(18, 70, wind) + lerp(0, 82, pat) + tap, rbend=lerp(40, 20, wind) + lerp(0, 10, pat),
                 la=lerp(18, 70, wind) * (1 - pat) + 12 * pat, lbend=lerp(40, 20, wind))
        p = stand(t, act([(-0.5, 0.3, dict(hpitch=-2)), (self.T_PAT + 0.2, 0.35, dict(hy=-14, hpitch=-6))], 4.0, 56),
                  [(0.0, "serious"), (self.T_PAT + 0.3, "smug")], x=X0, y=0.0, z=1.2, yaw=90)
        return [(TIKO, p), (AXEL, a)] + p2s.bystanders(t, self.T_PAT, spots=((7.4, -3.0, -30), (-5.2, -2.5, 25)))  # V7 QC: nerd off the gap

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(1.0, 1.8, k), 8.6, lerp(24.0, 21.0, k)], [2.0, 8.4, 1.0], 40, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "axel", 50, "blue", size=62, lift=2.4)
        g = 1 + 0.3 * math.exp(-((t - self.T_PUSH - 0.1) / 0.15) ** 2)
        img = E.lv(img, info, cam, "tiko", 52, "gold", size=int(76 * g), lift=2.4)
        return calendar(img, t, 24)


class M08(E.Town5Dusk):
    """Day 30: sixty-five. Sunrise over the town, the camera circles low around him; the badge flips to 65 with a hit."""
    name, dur = "M08", 3.73
    T_UP = 2.5                                   # V7: on "sixty-five"; the badge counts 52 -> 64 on "I'd somehow reached"

    def cast(self, t):
        p = stand(t, act([(-0.5, 0.3, dict(hpitch=-6, body_lean=-2)), (self.T_UP, 0.3, dict(hpitch=-10, body_lean=-4, pelvis_x=0.03))],
                         3.0, 57), [(0.0, "determined"), (self.T_UP + 0.1, "smug")], x=h5.TK[0], y=WYS, z=h5.TK[1], yaw=20)
        return [(TIKO, p)]

    def camera(self, t):
        a = math.radians(lerp(-10, 30, ss(0.0, self.dur, t)))
        d = 17.0
        return _cam([h5.TK[0] + d * math.sin(a), WYS + 3.0, h5.TK[1] + d * math.cos(a)], [h5.TK[0], WYS + 7.6, h5.TK[1]], 42, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        pulse = math.exp(-((t - self.T_UP) / 0.18) ** 2)
        img = flash(img, 0.3 * pulse, (180, 230, 255))
        up = t >= self.T_UP
        n = 65 if up else 52 + int(12 * ss(0.9, self.T_UP - 0.15, t))
        img = E.lv(img, info, cam, "tiko", n, "gold", size=int(96 * (1 + 0.35 * pulse)), lift=2.4, alpha=ss(0.55, 0.7, t))  # after the DAY card
        return calendar(img, t, 30)


# ======================================================================== society (beat 7)
BENCH = (-6.0, -4.4, 2.6)                 # hallway bench: x centre, z, seat height


def bench(sc):
    sc.add("box", (12.0, 0.5, 2.6, 0.1), Mt(BENCH[0], BENCH[2] - 0.25, BENCH[1]), (190, 130, 70), 0.5)
    for dx in (-5.0, 5.0):
        sc.add("box", (0.6, BENCH[2] - 0.5, 2.0, 0.05), Mt(BENCH[0] + dx, (BENCH[2] - 0.5) / 2, BENCH[1]), (60, 60, 66), 0.5)


class Lunch(p2s.Hall):
    def props(self, sc, t):
        super().props(sc, t)
        bench(sc)


def sitter(t, fig, x, faces, A=None):
    p = kit.simple(t, faces, x=x, y=BENCH[2] - 1.55, z=BENCH[1] + 0.4, yaw=0, sit=True)
    p.update(ra=10.0, la=10.0, rbend=30.0, lbend=30.0)
    if A:
        p.update(A)
    return p


class C01(Lunch):
    """'Kids who laughed at me saved me a seat.' On the bench the kids wave him over, one shoves along and pats the free spot."""
    name, dur = "C01", 1.8
    _w = None

    def walker(self):
        if C01._w is None:
            C01._w = core.Walker([(3.0, 2.0), (-1.5, 0.5)], t0=0.0, speed=5.5, y=0.0)
        return C01._w

    def cast(self, t):
        wave = math.sin(t * 12) * ss(0.2, 0.4, t)
        scoot = ss(0.5, 0.9, t)
        pat = 6 * max(0.0, math.sin((t - 0.9) * 16)) * ss(0.9, 1.0, t)
        return [(TIKO, TA.walk_pose(self.walker(), t, face="smile")),
                (W.KID_A, sitter(t, W.KID_A, BENCH[0] - 3.5, [(0.0, "grin")], dict(ra=120 + 20 * wave, rbend=40, hy=30))),
                (W.KID_C, sitter(t, W.KID_C, BENCH[0] - 1.0 - 2.0 * scoot, [(0.0, "smile")], dict(ra=40 + pat * 3, rbend=20, hy=40))),
                (CAST["nerd"], sitter(t, CAST["nerd"], BENCH[0] - 6.0, [(0.0, "laugh")], dict(la=100 + 15 * wave, lbend=50, hy=25)))]

    def camera(self, t):
        return _cam([-3.0, 8.5, 27.0], [-3.2, 4.5, -2.0], 44, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        for n, l in (("kid_a", 17), ("kid_c", 14), ("nerd", 8)):
            img = E.lv(img, info, cam, n, l, "blue", size=40, lift=1.8)
        return E.lv(img, info, cam, "tiko", 65, "gold", size=64, lift=2.2)


class C02(p2s.Hall):
    """'Same cap and hoodie as day one.' Split screen in one identical set-up: Day 1 (Lv.1) | Day 30 (Lv.65)."""
    name, dur = "C02", 1.6
    door_on = False

    def cast(self, t):
        p = stand(t, act([(-0.5, 0.3, dict(hpitch=-2))], 3.0, 58), [(0.0, "neutral")], x=X0, y=0.0, z=1.2, yaw=0)
        return [(TIKO, p)]

    def camera(self, t):
        return _cam([X0, 8.6, 1.2 + 15.0], [X0, 8.0, 1.2], 30, 0.003)

    def overlays(self, img, t, info):
        cam = info["cam"]
        H, W_ = img.shape[:2]
        k = ss(0.0, 0.25, t)
        a = E.lv(img.copy(), info, cam, "tiko", 1, "red", size=70, lift=1.6)
        b = E.lv(img.copy(), info, cam, "tiko", 65, "gold", size=70, lift=1.6)
        g = cv2.cvtColor(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        a = (0.55 * a + 0.45 * g).astype(np.uint8)
        sh = int(W_ * 0.25 * k)
        left = np.roll(a, -sh, axis=1)[:, :W_ // 2]
        right = np.roll(b, sh, axis=1)[:, W_ // 2:]
        out = np.concatenate([left, right], axis=1)
        out = (img * (1 - k) + out * k).astype(np.uint8)
        cv2.line(out, (W_ // 2, 0), (W_ // 2, H), (255, 255, 255), max(2, int(6 * H / 1920)))
        f = cv2.FONT_HERSHEY_DUPLEX
        s = H / 1920
        cv2.putText(out, "DAY 1", (int(80 * s), int(240 * s)), f, 2.2 * s, (255, 255, 255), int(5 * s), cv2.LINE_AA)
        cv2.putText(out, "DAY 30", (int(600 * s), int(240 * s)), f, 2.2 * s, (255, 255, 255), int(5 * s), cv2.LINE_AA)
        return out


class C03(Lunch):
    """'Axel ate alone.' Axel at the far end of the empty bench, a tray on his knees, head down; laughter off to the side."""
    name, dur = "C03", 1.4

    def cast(self, t):
        p = sitter(t, AXEL, BENCH[0] + 3.5, [(0.0, "sad")], dict(hpitch=10 + 3 * math.sin(t * 2), ra=30, la=30, rbend=60, lbend=60))
        return [(AXEL, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([BENCH[0] + 3.5 + lerp(5.0, 4.0, k), 6.5, BENCH[1] + lerp(33.0, 30.0, k)], [BENCH[0] + 3.0, 5.0, BENCH[1]], 38, 0.004)

    def overlays(self, img, t, info):
        img = E.grade(img, 0.18, (20, 12, 10))
        return E.lv(img, info, info["cam"], "axel", 50, "blue", size=56, lift=2.0)


# ======================================================================== the mayor (beat 8)
POD = p1w.POD


class B01(p1w.Square):
    """'Then I noticed the mayor wasn't clapping.' The square cheers for Tiko (back to us, 65); up on the podium the mayor
    (still 80) stands still, hands folded, and does not clap."""
    name, dur = "B01", 1.9
    TK_ = (3.5, 17.0)

    def cast(self, t):
        crowd = p1w.crowd(t, 0.05)
        for f, p in crowd:                                                     # they cheer for HIM now
            p["yaw"] = math.degrees(math.atan2(self.TK_[0] - p["x"], self.TK_[1] - p["z"]))
        m = stand(t, act([(-0.5, 0.3, dict(hpitch=4, body_lean=1)), (1.0, 0.4, dict(hy=-8, hpitch=6))], 3.0, 59, persona="adult"),
                  [(0.0, "serious"), (1.1, "sus")], x=POD[0], y=WYS + p1w.POD_H, z=POD[1], yaw=20)
        m.update(ra=24.0, la=24.0, rbend=88.0, lbend=88.0, rsplay=-14.0, lsplay=-14.0)
        tk = stand(t, act([(-0.5, 0.3, dict(hpitch=-4))], 3.0, 60), [(0.0, "smile")], x=self.TK_[0], y=WYS, z=self.TK_[1], yaw=180)
        return [(MAYOR, m), (TIKO, tk)] + crowd

    def props(self, sc, t):
        p1w.podium(sc, t)
        E.painting(sc, *p1w.PAINT, yaw=10.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(4.0, 1.0, k), WYS + lerp(11.0, 13.0, k), lerp(34.0, 26.0, k)], [lerp(-1.0, -5.0, k), WYS + 9.0, lerp(4.0, 0.0, k)],
                    42, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = p1w.crowd_badges(img, info, cam, size=40)
        img = E.lv(img, info, cam, "tiko", 65, "gold", size=70, lift=2.2)
        return E.lv(img, info, cam, "mayor", 80, "gold", size=62, lift=2.4)


class B02(p1w.Square):
    """'He sneezed. Nobody said "Bless you."' - a big sneeze; the crowd keeps cheering for Tiko, nobody turns round. The mayor
    looks over to the painting beside him (half a second), then away."""
    name, dur = "B02", 2.0
    T_SNZ = 0.4

    def cast(self, t):
        a = ss(0.05, self.T_SNZ - 0.05, t) * (1 - ss(self.T_SNZ - 0.05, self.T_SNZ + 0.05, t))
        b = ss(self.T_SNZ - 0.05, self.T_SNZ + 0.05, t) * (1 - ss(self.T_SNZ + 0.2, self.T_SNZ + 0.6, t))
        look = ss(1.0, 1.3, t) * (1 - ss(1.6, 1.85, t))
        p = stand(t, None, [(0.0, "serious"), (0.1, "gasp"), (self.T_SNZ, "shock"), (0.9, "sad"), (1.6, "serious")], x=POD[0],
                  y=WYS + p1w.POD_H, z=POD[1], yaw=10,
                  extra=dict(hpitch=-18 * a + 22 * b, ra=lerp(10, 70, a) * (1 - b) + 30 * b, rbend=lerp(30, 110, a), hy=-40 * look))
        p["lean"] = 6 * a - 10 * b
        crowd = p1w.crowd(t + 1.5, 0.05)
        for f, q in crowd:
            q["yaw"] = math.degrees(math.atan2(B01.TK_[0] - q["x"], B01.TK_[1] - q["z"]))
        return [(MAYOR, p)] + crowd

    def props(self, sc, t):
        p1w.podium(sc, t)
        E.painting(sc, *p1w.PAINT, yaw=10.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-2.0, -4.0, k), WYS + 15.0, lerp(26.0, 23.0, k)], [POD[0] - 3.5, WYS + 10.0, POD[1]], 42, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        hc = E.head_c(info, "mayor")
        (x, y), _ = cam.world_to_screen(hc)
        img = sysui.pop(img, (x + 120, y - 60), "ACHOO!", (t - self.T_SNZ) / 0.9, style="blue", size=74)
        return E.lv(img, info, cam, "mayor", 80, "gold", size=70, lift=2.6)


# ======================================================================== the control room (beats 9-10)
WALL_Z = -14.0
WALL = (-16.0, 16.0, 2.0, 22.0)            # x0, x1, y0, y1 of the screen wall
CHAIR = (-7.0, 2.0)
ROWS, COLS = 11, 6
RED_ROW = 6


class Control(kit.DShot):
    set_name = "ep6_control_v1"
    light = kit.L_IN
    sky = kit.SKY_IN
    shadow_center = (0, 0, -6)

    def build_set(self, sc):
        D = (16, 18, 22)
        E.W4.box(sc, -30.0, -0.2, -20.0, 30.0, 0.0, 30.0, (24, 26, 30), 0.4)            # floor
        E.W4.box(sc, -30.0, 0.0, -20.0, 30.0, 30.0, WALL_Z - 0.6, D, 0.3)                  # back wall
        E.W4.box(sc, -30.0, 0.0, -20.0, -26.0, 30.0, 30.0, D, 0.3)
        E.W4.box(sc, 26.0, 0.0, -20.0, 30.0, 30.0, 30.0, D, 0.3)
        x0, x1, y0, y1 = WALL
        cw, ch = (x1 - x0) / COLS, (y1 - y0) / ROWS
        for r in range(ROWS):                                                             # monitor panels, dark green glow
            for c in range(COLS):
                cx, cy = x0 + (c + 0.5) * cw, y0 + (r + 0.5) * ch
                sc.add("box", (cw - 0.3, ch - 0.3, 0.2, 0.05), Mt(cx, cy, WALL_Z - 0.3), (14, 60, 30), 0.3, mat=E.MAT_EMIT)
        sc.add("box", (14.0, 0.6, 5.0, 0.1), Mt(0.0, 4.6, WALL_Z + 4.0), (40, 42, 48), 0.6)      # desk
        sc.add("box", (6.0, 0.25, 2.2, 0.05), Mt(0.0, 4.98, WALL_Z + 4.4), (30, 30, 34), 0.7)     # keyboard
        E.W4.box(sc, -6.5, 0.0, WALL_Z + 2.0, -5.5, 4.3, WALL_Z + 6.0, (30, 30, 34), 0.5)
        E.W4.box(sc, 5.5, 0.0, WALL_Z + 2.0, 6.5, 4.3, WALL_Z + 6.0, (30, 30, 34), 0.5)

    def props(self, sc, t):
        sc.add("box", (3.6, 0.4, 3.4, 0.1), Mt(CHAIR[0], 2.6, CHAIR[1] + WALL_Z + 8.0), (60, 20, 24), 0.5, owner="chair")
        sc.add("box", (3.6, 4.0, 0.4, 0.1), Mt(CHAIR[0], 4.8, CHAIR[1] + WALL_Z + 9.6), (60, 20, 24), 0.5, owner="chair")

    def mayor(self, t, faces, **kw):
        p = kit.simple(t, faces, x=CHAIR[0], y=2.8 - 1.55 + 0.2, z=CHAIR[1] + WALL_Z + 8.0, yaw=180, sit=True)
        p.update(dict(dict(ra=60.0, la=60.0, rbend=40.0, lbend=40.0, rsplay=6.0, lsplay=6.0, hpitch=-6.0), **kw))
        return p

    def screens(self, img, cam, t, hl=1.0, rows=None):
        """Green numbers on every panel; one red line blinks: the anomaly."""
        x0, x1, y0, y1 = WALL
        cw, ch = (x1 - x0) / COLS, (y1 - y0) / ROWS
        rng = np.random.default_rng(11)
        f = cv2.FONT_HERSHEY_SIMPLEX
        H = img.shape[0]
        blink = 0.6 + 0.4 * (math.sin(t * 9) > 0)
        for r in range(ROWS):
            cy = y0 + (r + 0.5) * ch
            for c in range(COLS):
                cx = x0 + (c + 0.5) * cw
                (sx, sy), z = cam.world_to_screen(np.array([cx, cy, WALL_Z - 0.15]))
                if z <= 0.2:
                    continue
                (sx2, _), _ = cam.world_to_screen(np.array([cx + cw * 0.45, cy, WALL_Z - 0.15]))
                sz = max(0.25, (sx2 - sx) / 70.0)
                if r in (RED_ROW, RED_ROW - 1) and c in (2, 3):
                    continue
                txt = f"Lv.{int(rng.integers(3, 80))}"
                cv2.putText(img, txt, (int(sx - 34 * sz), int(sy + 10 * sz)), f, 0.9 * sz, (110, 230, 130), max(1, int(2 * sz)), cv2.LINE_AA)
        cy = y0 + (RED_ROW + 0.5) * ch                                  # the red entry: one panel pair, two lines
        (ax, ay), z = cam.world_to_screen(np.array([-4.6, cy + ch * 0.48, WALL_Z - 0.1]))
        (bx, by), _ = cam.world_to_screen(np.array([4.6, cy - ch * 1.48, WALL_Z - 0.1]))
        if z > 0.2:
            ov = img.copy()
            cv2.rectangle(ov, (int(ax), int(ay)), (int(bx), int(by)), (30, 30, 200), -1)
            img = cv2.addWeighted(ov, 0.6 * blink * hl, img, 1 - 0.6 * blink * hl, 0)
            w = bx - ax
            for txt, row, sc_ in (("ANOMALY", 0.36, 1.0), ("TIKO   1 -> 65", 0.82, 0.72)):
                fs = w / 260.0 * sc_
                (tw, th), _ = cv2.getTextSize(txt, f, fs, max(1, int(fs * 2.2)))
                cv2.putText(img, txt, (int(ax + (w - tw) / 2), int(ay + (by - ay) * row + th / 2)), f, fs, (235, 235, 255),
                            max(1, int(fs * 2.2)), cv2.LINE_AA)
        return img


class K01(Control):
    """'Under town hall: a room full of levels. One red line said "Anomaly." It had my name on it.' Behind the seated mayor,
    a wall of screens with every level in town; the camera pushes in to the blinking red line."""
    name, dur = "K01", 4.1

    def cast(self, t):
        return [(MAYOR, self.mayor(t, [(0.0, "serious"), (2.0, "sus")], hy=lerp(0, -10, ss(1.6, 2.2, t)), hpitch=-4))]

    def camera(self, t):
        k = ss(0.3, self.dur - 0.4, t) ** 1.2
        cy = WALL[2] + (RED_ROW + 0.5) * (WALL[3] - WALL[2]) / ROWS
        return _cam([lerp(3.0, 0.4, k), lerp(10.0, cy - 0.6, k), lerp(WALL_Z + 40.0, WALL_Z + 24.0, k)],
                    [0.0, lerp(10.0, cy - 0.9, k), WALL_Z], lerp(54, 40, k), 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.grade(img, 0.35, (12, 16, 10))
        img = self.screens(img, cam, t, hl=ss(1.3, 1.7, t))
        img = E.tint(img, 0.12, (60, 160, 70))
        return E.lv(img, info, cam, "mayor", 80, "gold", size=54, lift=2.0, alpha=1 - ss(1.0, 1.4, t))


class K02(Control):
    """'He only had to change one number.' Insert on the screen: NOW: 65 -> 0, then CONFIRM?"""
    name, dur = "K02", 1.7

    def cast(self, t):
        return []

    def camera(self, t):
        return _cam([0.0, 9.4, WALL_Z + 9.0], [0.0, 9.4, WALL_Z], 46, 0.002)

    def overlays(self, img, t, info):
        img = E.grade(img, 0.7, (6, 10, 6))
        H, W_ = img.shape[:2]
        s = H / 1920
        num = "65" if t < 0.35 else ("6" if t < 0.5 else ("" if t < 0.65 else "0"))
        lines = [("ANOMALY:  TIKO", "accent"), ("ASSIGNED:  1", ""), (f"NOW:  {num}" + ("_" if (t * 4) % 1 < 0.5 else " "), "")]
        img = sysui.window(img, "LEVEL CONTROL", lines, (540, 500), 1.0, style="red", width=900, size=70)
        img = sysui.window(img, "CONFIRM?", [("65  ->  0", "accent"), ("[ YES ]", "")], (540, 1050), (t - 0.95) / 0.25, style="red",
                           width=700, size=78)
        return img


class K03(Control):
    """Close on the mayor's face in the green screen light; his eyes go down, his finger presses - CLICK - black."""
    name, dur = "K03", 1.3
    T_CLICK = 0.75

    def cast(self, t):
        press = ss(0.35, self.T_CLICK, t)
        return [(MAYOR, self.mayor(t, [(0.0, "serious"), (0.5, "villain")], ra=60 + 20 * press, rbend=40 - 30 * press, hpitch=6 + 6 * press))]

    def camera(self, t):
        z = CHAIR[1] + WALL_Z + 8.0
        k = ss(0.0, self.T_CLICK, t)
        return _cam([CHAIR[0] + lerp(1.6, 1.2, k), 9.4, z - lerp(9.7, 8.4, k)], [CHAIR[0], 9.2, z], 46, 0.002)

    def overlays(self, img, t, info):
        img = E.grade(img, 0.3, (10, 14, 8))
        img = E.tint(img, 0.3, (60, 180, 80))
        if t >= self.T_CLICK:
            return np.zeros_like(img)
        return img


SHOTS = [M01(), M02(), M03(), M04(), M05(), M06(), M07(), M08(), C01(), C02(), C03(), B01(), B02(), K01(), K02(), K03()]
