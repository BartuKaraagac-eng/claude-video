"""EP003 act 1: the hook in her dream (S01), the door by her bed (S02), the evening she asked him to play (S03A-S04).

Faces/gestures on V10.1 (kit.stand / kit.simple, gesture.Gesture); cameras authored (no zooms: every lens is fixed per shot,
the camera itself moves) with the Guarded framing safety from act2."""
import math

import numpy as np

import gesture as G
import kit
from kit import TIKO, SISTER, DShot, stand, simple, smooth, lerp, hold_world
from r3d2 import Cam
import world as Wd
from act2 import ss, _cam, Bedroom, Dream, FLOAT

FPS = 30


# ================================================================ S01: hook - Tiko floats down in front of the giant moon
MOON_DIR = Wd.MOON / np.linalg.norm(Wd.MOON)


class S01(Dream):
    """Cold open in the dream (a flash-forward): he drifts down through the sky, silhouetted against the giant moon."""
    name, dur, g0 = "S01", 3.8, 0.0
    set_name = "ep3_dream"

    def tiko_pose(self, t):
        y = lerp(22.0, 15.5, smooth(min(1.0, t / self.dur)) ** 0.85)
        p = stand(t + 0.4, FLOAT, [(0.0, "shock"), (1.2, "grin")], x=0.0, z=0.0, yaw=lerp(24.0, 6.0, t / self.dur), y=y)
        p["ground"] = False
        return p

    def cast(self, t):
        return [(TIKO, self.tiko_pose(t))]

    def props(self, sc, t):
        Wd.dream_motes(sc, 11.0 + t)

    def camera(self, t):
        k = smooth(min(1.0, t / self.dur))
        ty = lerp(22.0, 15.5, k ** 0.85) + 5.0
        tgt = np.array([0.0, ty, 0.0])
        pos = tgt - MOON_DIR * 44.0 + np.array([3.0, lerp(-4.0, -6.5, k), 0.0])
        return _cam(pos, tgt + MOON_DIR * 6.0 + np.array([0, 1.5, 0]), 40, 0.0)


# ================================================================ S02: the door next to her bed (no Tiko)
class S02A(Bedroom):
    """'Fall asleep...': her sleeping, smiling face on the pillow. Slow drift."""
    name, dur, g0 = "S02A", 1.7, 0.0
    HEAD = np.array([18.4, 6.3, -11.5])

    def cast(self, t):
        return [(SISTER, Wd.sister_asleep(t))]

    def camera(self, t):
        k = smooth(min(1.0, t / self.dur))
        pos = self.HEAD + np.array([lerp(-4.8, -4.4, k), lerp(11.8, 11.0, k), lerp(5.0, 4.5, k)])
        return _cam(pos, self.HEAD + np.array([-0.8, 0.0, 0.3]), 40, 0.004)


class S02B(Bedroom):
    """'...and a door opens right next to your bed.' The glowing oval at the foot of her bed, wisps drifting into it."""
    name, dur, g0 = "S02B", 2.6, 1.7

    def cast(self, t):
        return [(SISTER, Wd.sister_asleep(t + 1.7))]

    def camera(self, t):
        k = smooth(min(1.0, t / self.dur))
        pos = np.array([lerp(-22.5, -21.0, k), lerp(12.5, 12.0, k), lerp(27.0, 25.0, k)])
        return _cam(pos, np.array([-3.5, 7.0, -9.0]), 44, 0.004)


# ================================================================ S03: the evening before - "play with me" / "later"
TIKO_SIT = dict(x=-2.6, y=-1.75, z=5.0)
SIS_POS = dict(x=3.4, z=7.2)
T_YAW, S_YAW = 78.0, -58.0
S_FACE = -100.0                          # S03B: she faces him
PAPER_REST = np.array([2.2, 0.2, 10.2])
PAPER_YAW = 208.0                        # on the rug, top edge towards the open front (reads upright in S04)
GAME_ARMS = dict(ra=70.0, la=70.0, rbend=40.0, lbend=40.0, rsplay=0.0, lsplay=0.0, hpitch=16.0)


def game_prop(sc, M, owner):
    """Handheld console (landscape) held at both ends; the screen glows."""
    sc.add("box", (3.4, 1.5, 0.45, 0.2), M, (36, 128, 140), 0.6, owner=owner)
    sc.add("box", (1.6, 1.0, 0.06, 0.02), M @ Mt(0, 0.05, 0.25), (180, 330, 420), 0.3, owner=owner, mat=Wd.MAT_EMIT, shadow=False)
    for sx in (-1.25, 1.25):
        sc.add("cyl", (0.22, 0.22, 0.12, 10), M @ Mt(sx, 0.0, 0.26) @ Mx(90), (230, 80, 90), 0.6, owner=owner)


from kit import Mt, Mx, My  # noqa: E402


def tiko_gaming(t, yaw, faces, wave=None, look=0.0):
    """Sitting on the rug with the console. wave=(t0, t1): left hand flaps 'later' (eyes stay on the game).
    look 0..1 turns the head towards her."""
    p = simple(t, faces, x=TIKO_SIT["x"], y=TIKO_SIT["y"], z=TIKO_SIT["z"], yaw=yaw, sit=True, ground=False)
    p.update(GAME_ARMS)
    thumbs = 2.5 * math.sin(t * 17.0) + 1.5 * math.sin(t * 23.0 + 1)          # busy thumbs
    p["rh"] = thumbs
    p["lh"] = -thumbs
    p["hy"] = p.get("hy", 0.0) * 0.3 + 34.0 * look
    p["hpitch"] = 16.0 - 12.0 * look + 1.6 * math.sin(t * 1.35) + 0.8 * math.sin(t * 3.1 + 0.4)   # absorbed in the game
    p["hroll"] = p.get("hroll", 0.0) + 2.2 * math.sin(t * 0.9 + 1.0)
    if wave:
        a, b = wave
        w = ss(a, a + 0.25, t) * (1 - ss(b - 0.3, b, t))
        flap = math.sin((t - a) * 2 * math.pi * 2.6)
        p["ra"] = lerp(70.0, 112.0 + 14 * flap, w)          # the hand nearer the camera in S03B flaps 'later'
        p["rbend"] = lerp(40.0, 24.0, w)
        p["rsplay"] = lerp(0.0, 26.0, w)
        p["rh"] = lerp(p["rh"], 30.0 * flap, w)
        p["_waving"] = True
    p["still"] = True
    p["_console"] = (t, yaw, faces)
    return p


def console_matrix(p):
    """The console sits between both hands of the non-waving pose (the right arm is identical in the wave, so the console
    stays glued to the right hand while the left one flaps). Screen tilted up towards his face."""
    t, yaw, faces = p["_console"]
    ref = tiko_gaming(t, yaw, faces) if p.get("_waving") else p       # console stays glued to the left hand
    hr, hl = kit.hand_pos(TIKO, ref, "r"), kit.hand_pos(TIKO, ref, "l")
    mid = (hr + hl) * 0.5
    return Mt(*mid) @ My(yaw + 180.0) @ Mx(-38.0) @ Mt(0.0, 0.25, 0.0)


def draw_console(sc, cast):
    for fig, p in cast:
        if "_console" in p:
            game_prop(sc, console_matrix(p), "console")


HOLD = dict(ra=72.0, la=72.0, rbend=26.0, lbend=26.0, rsplay=8.0, lsplay=8.0)


def sister_eve(t, yaw, faces, arms, paper=True, bounce=0.0, x=None, z=None):
    p = simple(t, faces, x=SIS_POS["x"] if x is None else x, z=SIS_POS["z"] if z is None else z, yaw=yaw)
    p.update(arms)
    if bounce:
        p["y"] = p.get("y", 0.0) + bounce
        p["ground"] = False
    if paper:
        p["hold_r"] = hold_world(Wd.paper_prop, yaw, offset=(1.95, 0.9, 0.25), w=2.8, h=3.6)
    p["still"] = True
    return p


def paper_corners(sis_pose, yaw):
    """World corners (TL, TR, BR, BL) of the drawing held by her right hand (matches paper_prop + offset above)."""
    hr = kit.hand_pos(SISTER, sis_pose, "r")
    c = hr + (My(yaw) @ np.array([1.95, 0.9, 0.25 + 0.03, 1.0]))[:3]
    right = (My(yaw) @ np.array([1.0, 0, 0, 0]))[:3]
    up = np.array([0, 1.0, 0])
    w, h = 1.4, 1.8
    return [c - right * w + up * h, c + right * w + up * h, c + right * w - up * h, c - right * w - up * h]


class Evening(Bedroom):
    set_name = "ep3_bedroom_n"
    light = Wd.L_EVE
    sky = Wd.SKY_EVE
    shadow_center = (0, 0, 4)

    def props(self, sc, t):
        Wd.duvet(sc, 0.0)
        draw_console(sc, self.cast(t))

    def overlays(self, img, t, info):
        return img


class S03A(Evening):
    """V03: the evening before. She bounces next to him, the drawing hidden behind her back; he games."""
    name, dur, g0 = "S03A", 4.8, 0.0

    def cast(self, t):
        tk = tiko_gaming(t, T_YAW, [(0.0, "determined")])
        bounce = 0.35 * abs(math.sin(t * 2 * math.pi / 0.75)) * (1 - ss(3.6, 4.2, t))
        behind = dict(ra=-28.0, la=-28.0, rbend=10.0, lbend=10.0, rsplay=6.0, lsplay=6.0)
        sis = sister_eve(t, S_YAW, [(0.0, "grin"), (2.6, "smile")], behind, paper=False, bounce=bounce)
        return [(TIKO, tk), (SISTER, sis)]

    def camera(self, t):
        k = smooth(min(1.0, t / self.dur))
        pos = np.array([lerp(9.5, 8.0, k), lerp(8.5, 7.5, k), lerp(48.0, 44.0, k)])      # wide two-shot, slow push ...
        tgt = np.array([0.4, 10.2, 6.6])                                                  # ... her moon lamp glowing above them
        return _cam(pos, tgt, 38, 0.01)


class S03B(Evening):
    """V04: she holds the drawing out - 'Play with me and I'll tell you'. Eyes on the game, he waves: 'later'. She lowers
    it, her face falls, she lets it drop and walks off."""
    name, dur, g0 = "S03B", 7.0, 0.0
    T_HOLD, T_WAVE, T_DROP, T_TURN = 0.25, 5.15, 6.0, 6.25

    def sis(self, t):
        arms = dict(ra=lerp(20.0, HOLD["ra"], ss(0.0, 0.6, t)), la=lerp(20.0, HOLD["la"], ss(0.0, 0.6, t)),
                    rbend=26.0, lbend=26.0, rsplay=8.0, lsplay=8.0)
        lower = ss(5.6, 6.0, t)
        arms["ra"] = lerp(arms["ra"], 28.0, lower)
        arms["la"] = lerp(arms["la"], 12.0, lower)
        yaw = lerp(S_YAW, S_FACE, ss(0.0, 0.55, t))                   # steps round to face him
        yaw = lerp(yaw, S_FACE - 150.0, ss(self.T_TURN, self.T_TURN + 0.6, t))   # ...and turns away (no walk-off: cut)
        x = None
        faces = [(0.0, "grin"), (2.2, "smile"), (5.45, "sad")]
        lean = 0.12 * math.sin(t * 2 * math.pi / 1.6) * (1 - lower)
        p = sister_eve(t, yaw, faces, arms, paper=t < self.T_DROP, x=x)
        p["hroll"] = p.get("hroll", 0.0) + 6 * lean * 10
        return p

    def cast(self, t):
        tk = tiko_gaming(t, T_YAW, [(0.0, "determined"), (5.3, "neutral")], wave=(self.T_WAVE - 0.1, self.T_WAVE + 0.75))
        return [(TIKO, tk), (SISTER, self.sis(t))]

    def props(self, sc, t):
        super().props(sc, t)
        if t >= self.T_DROP:                       # the drawing flutters down onto the rug
            Wd.paper_prop(sc, self.fall_M(t), "paper", w=2.8, h=3.6)

    def fall_M(self, t):
        k = ss(self.T_DROP, self.T_DROP + 0.5, t)
        sp = self.sis(self.T_DROP - 1e-3)
        p0 = np.mean(paper_corners(sp, sp["yaw"]), axis=0)
        pos = lerp(p0, PAPER_REST, k) + np.array([0.6 * math.sin(k * 6), 0, 0])
        return Mt(*pos) @ My(S_FACE + (PAPER_YAW - S_FACE) * k) @ Mx(-90 * k)

    def camera(self, t):
        k = smooth(min(1.0, t / self.dur))
        pos = np.array([lerp(-18.8, -17.6, k), lerp(7.7, 7.4, k), lerp(10.8, 9.8, k)])   # over HIS shoulder onto her:
        tgt = np.array([1.0, 5.0, 7.0])                    # what he refuses to look at, and the hand that waves it off
        return _cam(pos, tgt, 36, 0.012)

    def overlays(self, img, t, info):
        if t < self.T_DROP:
            sp = self.sis(t)
            img = Wd.paper_overlay(img, info["cam"], paper_corners(sp, sp["yaw"]))
        else:                                      # keep the drawing on the falling sheet while its front faces us
            M = self.fall_M(t)
            cam = info["cam"]
            front = (M @ np.array([0, 0, 1.0, 0]))[:3]
            to_cam = np.asarray(cam.pos, float) - M[:3, 3]
            if front @ to_cam > 0.15 * np.linalg.norm(to_cam):
                loc = [(-1.4, 1.8), (1.4, 1.8), (1.4, -1.8), (-1.4, -1.8)]
                img = Wd.paper_overlay(img, cam, [(M @ np.array([x, y, 0.04, 1.0]))[:3] for x, y in loc])
        return img


class S04(Evening):
    """Insert: the drawing on the rug (two figures on stairs up to a moon). His console glows in the back. Silence."""
    name, dur, g0 = "S04", 2.6, 0.0
    P = PAPER_REST

    def cast(self, t):
        return [(TIKO, tiko_gaming(t + 8.0, T_YAW, [(0.0, "neutral")]))]

    def props(self, sc, t):
        super().props(sc, t)
        Wd.paper_prop(sc, Mt(*self.P) @ My(PAPER_YAW) @ Mx(-90), "paper", w=2.8, h=3.6)

    def corners(self):
        M = Mt(*self.P) @ My(PAPER_YAW) @ Mx(-90)
        loc = [(-1.4, 1.8), (1.4, 1.8), (1.4, -1.8), (-1.4, -1.8)]
        return [(M @ np.array([x, y, 0.04, 1.0]))[:3] for x, y in loc]

    def camera(self, t):
        k = smooth(min(1.0, t / self.dur))
        pos = self.P + np.array([lerp(0.9, 0.6, k), lerp(9.0, 7.8, k), lerp(-4.6, -3.9, k)])   # from her side, him out of shot
        return _cam(pos, self.P + np.array([0.2, 0.0, 0.5]), 38, 0.03)

    def overlays(self, img, t, info):
        return Wd.paper_overlay(img, info["cam"], self.corners())


SHOTS = [S01(), S02A(), S02B(), S03A(), S03B(), S04()]
