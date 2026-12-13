"""EP005 Teil 1 - the world (beat 2): the mayor (Lv.80) on the square with the shadow painting beside him, he sneezes and
the whole square cheers; the sister (27) sticks out her tongue; the dog (12) knows it; 'Me? Dead last.'"""
import math

import numpy as np

import h5                  # noqa: F401  (path setup for ep004t5 / ep004 modules)
import core
import kit
import stages
import sysui
import tiko_anim as TA
import motion as M
import ep5u as E
from h5 import T, WY, CAST, W, front_cam, TK
from kit import TIKO, SISTER, stand, lerp

ss, _cam = T.ss, T._cam
MAYOR = CAST["mayor"]
POD = (-6.0, -1.0)                     # mayor's podium (x, z)
POD_H = 2.0
PAINT = (-14.5, WY + 10.0, -2.5)       # painting centre on its easel
CROWD = [(CAST["chef"], -12.0, 8.0, 22), (W.KID_C, -8.5, 10.5, 17), (CAST["nerd"], -4.0, 9.0, 8), (CAST["cheer"], 0.0, 11.0, 41),
         (CAST["punk"], -15.0, 12.0, 19), (W.KID_A, -1.5, 14.0, 12), (CAST["goth"], -10.5, 14.5, 28)]


# V2: every person in the crowd reacts in their own way (clap, fist pump, both arms up, hands to cheeks, a late slow clap ...)
# through motion.Act, so the torso and head answer the arms (V1: one shared raise with sines on the arms)
REACT = [("adult", 0.00, [(0.0, 0.3, dict(ra=46, rbend=100, rsplay=-14, la=46, lbend=100, lsplay=-14, body_lean=-3))], "clap"),
         ("kid", 0.05, [(0.0, 0.35, dict(ra=104, rbend=60, la=20, lbend=40, body_lean=3))], "jump"),
         ("kid", 0.12, [(0.0, 0.25, dict(ra=108, rbend=96, rsplay=6, twist=-8, body_lean=-3)), (0.45, 0.2, dict(ra=132, rbend=70)),
                        (0.8, 0.2, dict(ra=108, rbend=96))], ""),
         ("kid", 0.0, [(0.0, 0.3, dict(ra=40, rbend=100, la=40, lbend=100, rsplay=-12, lsplay=-12, body_lean=2))], "clap"),
         ("adult", 0.35, [(0.0, 0.5, dict(la=92, lbend=64, lsplay=8, twist=7))], ""),
         ("kid", 0.1, [(0.0, 0.3, dict(ra=70, rbend=124, la=70, lbend=124, rsplay=-8, lsplay=-8, body_lean=-5, hpitch=-6))], ""),
         ("kid", 0.55, [(0.0, 0.5, dict(ra=40, rbend=96, la=40, lbend=96, rsplay=-12, lsplay=-12)), (0.5, 0.3, dict(hy=-35))], "clap")]
_ACTS = {}


def crowd(t, t_cheer, faces=("smile", "grin")):
    out = []
    for k, (f, x, z, _) in enumerate(CROWD):
        per, dl, keys, extra = REACT[k]
        d = t_cheer + dl
        ka = (k, round(t_cheer, 3))
        if ka not in _ACTS:
            ks = [(d + a, b, c) for a, b, c in keys]
            if t_cheer > 1.0:                   # S06: everyone flinches at the ACHOO first, each a little differently
                fl = [dict(body_lean=-5, hpitch=-6, ra=16, la=10), dict(body_lean=-3, hy=12, ra=8, la=18, lbend=40),
                      dict(body_lean=-6, hpitch=-8, ra=30, rbend=80), dict(body_lean=-2, hy=-10, ra=12, la=12)][k % 4]
                ks.insert(0, (t_cheer - 1.12 + 0.05 * k, 0.25, fl))
            _ACTS[ka] = M.Act(ks, t_end=6.0, lead="r" if k != 4 else "l", seed=31 + k, persona=per)
        yaw = 180 + (POD[0] - x) * 1.6
        late = faces[1] if k != 6 else "neutral"
        p = stand(t, _ACTS[ka], [(0.0, faces[0]), (d, late), (d + 0.6, faces[1])], x=x, y=WY, z=z, yaw=yaw)
        up = ss(d - 0.05, d + 0.3, t)
        if extra == "clap":                                     # hands meet and part (from the shoulders, small)
            c = max(0.0, math.sin((t - d) * 15.0)) * up
            p["rsplay"] -= 7 * c
            p["lsplay"] -= 7 * c
        if extra.startswith("jump"):
            p["y"] = WY + (0.45 if extra == "jump" else 0.7) * abs(math.sin((t - d) * (7.5 if extra == "jump" else 9.0) + k)) * up
        out.append((f, p))
    return out


def crowd_badges(img, info, cam, size=52, lift=1.4, gap=120):
    """V4 (QC MUSS, 10-11.5 s): with lift 3.2 the badge of a person nearer the camera rose onto the head of the one behind
    (the chef showed the goth's Lv.28; Lv.22 floated over the poster). Now: just above the own head, nearest first, and a
    badge that would touch one already drawn is left out - every number sits on its owner."""
    figs = info.get("info", info)
    placed, items = [], []
    for f, x, z, l in CROWD:
        if f.name in ("goth", "nerd"):          # V4 QC: these heads sit behind/in front of chef and mayor from this angle
            continue
        if f.name in figs:
            hc = E.head_c(info, f.name)
            (bx, by), d = cam.world_to_screen(hc + np.array([0.0, lift + 1.2, 0.0]))
            items.append((d, bx, by, f.name, l))
    for d, bx, by, n, l in sorted(items):
        if d <= 0.2 or any(abs(bx - px) < gap and abs(by - py) < 0.6 * gap for px, py in placed):
            continue
        placed.append((bx, by))
        img = E.lv(img, info, cam, n, l, "blue", size=size, lift=lift)
    return img


def podium(sc, t=0.0):
    E.balloons(sc, POD[0] + 4.6, WY + POD_H, POD[1] + 1.8, n=5, seed=2, t=t)
    E.balloons(sc, POD[0] - 4.6, WY + POD_H, POD[1] + 1.8, n=4, seed=5, t=t + 1.0)
    sc.add("box", (8.0, POD_H, 5.0, 0.2), kit.Mt(POD[0], WY + POD_H / 2, POD[1]), (150, 40, 50), 0.5)
    sc.add("box", (8.4, 0.3, 5.4, 0.1), kit.Mt(POD[0], WY + POD_H, POD[1]), (240, 196, 60), 0.7)


class Square(E.Town5):
    pass


class Mayor(Square):
    """'The higher your level, the more people love you. Our mayor is level eighty.' Push in over the cheering crowd to the
    mayor; the painting stands sharp beside him for ~1.5 s (no comment)."""
    name, dur = "S05", 3.6
    T_CUT = 1.75
    _wave = None

    def wave(self):
        if Mayor._wave is None:              # V2: torso turns and opens with the wave, the other hand rests on the belly
            Mayor._wave = M.Act([(0.0, 0.3, dict(la=24, lbend=84, lsplay=-10)),
                                 (0.3, 0.5, dict(ra=88, rbend=72, rsplay=4, twist=5, body_lean=2, hpitch=-4)),
                                 (2.6, 0.5, dict(ra=36, rbend=92, rsplay=-4, twist=2, body_lean=2))], t_end=4.0, lead="r", seed=5,
                                persona="adult")
        return Mayor._wave

    def cast(self, t):
        p = stand(t, self.wave(), [(0.0, "smile"), (1.0, "grin")], x=POD[0], y=WY + POD_H, z=POD[1], yaw=0)
        w = ss(0.7, 0.9, t) * (1 - ss(2.3, 2.6, t))
        p["rbend"] += 9.0 * math.sin((t - 0.7) * 9.0) * w           # the wave comes from the elbow, the body stays proud
        return [(MAYOR, p)] + crowd(t, 0.25)

    def props(self, sc, t):
        podium(sc, t)
        self.eyes = E.painting(sc, *PAINT, yaw=10.0)

    def camera(self, t):
        if t >= self.T_CUT:                  # V2: cut to a low angle in front of the podium - he towers over the square
            k = ss(self.T_CUT, self.dur, t)
            return _cam([-4.5, WY + 3.6, lerp(7.2, 6.6, k)], [-6.0, WY + 11.6, -1.0], lerp(58, 54, k), 0.006)
        k = ss(0.0, 2.4, t)
        return _cam([lerp(-4.0, -10.0, k), lerp(WY + 22.0, WY + 18.0, k), lerp(44.0, 32.0, k)],
                    [lerp(-6.0, -10.0, k), lerp(WY + 9.0, WY + 10.5, k), lerp(0.0, -2.0, k)], 40, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.hearts(img, cam, E.head_c(info, "mayor"), t, 0.4, n=9)
        img = crowd_badges(img, info, cam)
        g = ss(2.2, 2.5, t)
        return E.lv(img, info, cam, "mayor", 80, "gold", size=int(lerp(70, 110, g)), lift=2.6)


class Sneeze(Square):
    """'When he sneezes, the whole square cheers, "Bless you!"' - a big sneeze, then the crowd throws up its arms."""
    name, dur = "S06", 2.8
    T_SNZ, T_BLESS = 0.62, 1.78

    def cast(self, t):
        a = ss(0.25, self.T_SNZ - 0.05, t) * (1 - ss(self.T_SNZ - 0.05, self.T_SNZ + 0.05, t))   # breathes in, head back
        b = ss(self.T_SNZ - 0.05, self.T_SNZ + 0.05, t) * (1 - ss(self.T_SNZ + 0.2, self.T_SNZ + 0.6, t))   # ACHOO forward
        face = [(0.0, "smile"), (0.25, "gasp"), (self.T_SNZ, "shock"), (self.T_SNZ + 0.5, "smile"), (self.T_BLESS + 0.2, "laugh")]
        p = stand(t, None, face, x=POD[0], y=WY + POD_H, z=POD[1], yaw=10,
                  extra=dict(hpitch=-18 * a + 22 * b, ra=lerp(10, 70, a) * (1 - b) + 30 * b, rbend=lerp(30, 110, a), rh=-30 * a))
        p["lean"] = 6 * a - 10 * b
        if b > 0.3:
            p["blink"] = 1.0
        return [(MAYOR, p)] + crowd(t, self.T_BLESS, faces=("smile", "laugh"))

    def props(self, sc, t):
        podium(sc, t)
        E.painting(sc, *PAINT, yaw=10.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-3.0, -5.0, k), WY + 17.0, lerp(30.0, 27.0, k)], [POD[0] - 0.5, WY + 10.0, POD[1]], 40, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        hc = E.head_c(info, "mayor")
        (x, y), _ = cam.world_to_screen(hc)
        img = sysui.pop(img, (x + 120, y - 60), "ACHOO!", (t - self.T_SNZ) / 0.9, style="blue", size=74)
        img = sysui.pop(img, (540, 460), "BLESS YOU!", (t - self.T_BLESS) / 1.0, style="red", size=112)
        img = E.hearts(img, cam, hc, t, self.T_BLESS, n=10, seed=3)
        return E.lv(img, info, cam, "mayor", 80, "gold", size=80, lift=2.6)


class HomeDay(kit.DShot):
    set_name = "ep4_room_m5"
    light = T.W.L_DAYROOM
    sky = T.W.SKY_DAYROOM
    shadow_center = (2, 0, -2)

    def build_set(self, sc):
        T.W.room_day(sc)
        T.E2.crate(sc)
        E.room_extras(sc, night=False)


class Sister(HomeDay):
    """'My sister is level twenty-seven.' V3: no tongue. Hand on the hip, chin up, her eyes slide over to Tiko (off right),
    a wink and a smug little smile. Small body, the face and the eyes do it."""
    name, dur = "S07", 1.8
    POS = (-4.0, 4.0)

    def cast(self, t):
        lean = ss(0.3, 0.6, t)
        side = ss(0.25, 0.5, t)
        p = stand(t, M.Act([(0.1, 0.45, dict(la=26, lbend=96, lsplay=34, ra=8, rbend=20))], t_end=3.0, lead="l", seed=8,
                           persona="kid"), [(0.0, "smile"), (0.5, "smug"), (0.95, "wink")], x=self.POS[0], y=0.0, z=self.POS[1], yaw=15,
                  extra=dict(hpitch=5 * lean, hroll=-5 * lean, hy=10 * side, look=(1.5 * side, 0.1)))
        p["lean"] = -4 * lean
        return [(SISTER, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return front_cam(self.POS[0], self.POS[1], 15, lerp(24.0, 20.0, k), 9.5, 7.0, 32)

    def overlays(self, img, t, info):
        return E.lv(img, info, info["cam"], "sister", 27, "blue", size=110, lift=2.4)


class Dog(HomeDay):
    """'Even my dog is level twelve. He knows it.' - the dog sits proud; on 'He knows it' a pair of shades drops on his nose."""
    name, dur = "S08", 2.6
    POS = (2.0, 3.0)
    T_SHADES = 1.75

    def props(self, sc, t):
        hy = 10 * math.sin(t * 2.0) if t < self.T_SHADES else lerp(10 * math.sin(self.T_SHADES * 2.0), -28.0, ss(self.T_SHADES, self.T_SHADES + 0.3, t))
        Md = kit.Mt(self.POS[0], 0.0, self.POS[1]) @ kit.My(20) @ kit.Ms(1.25)
        kit.P_dog(sc, Md, tail=25 * math.sin(t * 14.0), head_yaw=hy)
        Hm = Md @ kit.Mt(0, 3.4, 0.25) @ kit.My(hy)
        if t > self.T_SHADES - 0.25:
            u = ss(self.T_SHADES - 0.25, self.T_SHADES, t)
            G = Hm @ kit.Mt(0, 0.25 + 3.0 * (1 - u), 0.82)
            for sx in (-0.42, 0.42):
                sc.add("box", (0.7, 0.42, 0.12, 0.08), G @ kit.Mt(sx, 0, 0), (16, 16, 20), 0.95, owner="shades")
            sc.add("box", (1.6, 0.1, 0.1, 0.03), G @ kit.Mt(0, 0.15, 0), (16, 16, 20), 0.95, owner="shades")
        self.dog_head = (Hm @ np.array([0, 0.9, 0, 1.0]))[:3]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return front_cam(self.POS[0], self.POS[1], 20, lerp(19.0, 15.0, k), 5.5, 4.0, 34)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv_at(img, cam, self.dog_head + np.array([0, 1.4, 0]), 12, "blue", size=100)
        (x, y), _ = cam.world_to_screen(self.dog_head)
        return sysui.pop(img, (x + 160, y - 40), "*smug*", (t - self.T_SHADES) / 0.9, style="gold", size=96)


class DeadLast(E.Town5):
    """'Me? Dead last.' - Tiko walks on the pavement; two people coming the other way swerve wide around him."""
    name, dur = "S09", 1.5
    _w = None

    def walkers(self):
        if DeadLast._w is None:
            DeadLast._w = [core.Walker([(TK[0] - 4.0, TK[1]), (TK[0] + 4.0, TK[1])], t0=0.0, speed=4.0, y=WY),
                           core.Walker([(TK[0] + 16.0, TK[1] + 0.5), (TK[0] + 9.0, TK[1] + 0.5), (TK[0] + 3.0, TK[1] + 6.0),
                                        (TK[0] - 8.0, TK[1] + 6.0)], t0=0.0, speed=7.0, y=WY),
                           core.Walker([(TK[0] + 20.0, TK[1] - 0.5), (TK[0] + 12.0, TK[1] - 0.5), (TK[0] + 6.0, TK[1] - 5.0),
                                        (TK[0] - 6.0, TK[1] - 5.0)], t0=0.0, speed=7.0, y=WY)]
        return DeadLast._w

    def cast(self, t):
        a, b, c = self.walkers()
        p = TA.walk_pose(a, t, face="sad")
        return [(TIKO, p), (CAST["chef"], TA.walk_pose(b, t, face="serious")), (CAST["scientist"], TA.walk_pose(c, t, face="confused"))]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        x = lerp(TK[0] + 1.0, TK[0] + 3.5, k)
        return _cam([x + 18.0, WY + 9.0, TK[1] + 15.0], [x, WY + 6.0, TK[1]], 40, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.lv(img, info, cam, "chef", 22, "blue", size=50, lift=2.2)
        img = E.lv(img, info, cam, "scientist", 55, "gold", size=50, lift=2.2)
        return E.lv(img, info, cam, "tiko", 1, "red", size=100, lift=2.4, shake=1.5, t=t)


SHOTS = [Mayor(), Sneeze(), Sister(), Dog(), DeadLast()]
