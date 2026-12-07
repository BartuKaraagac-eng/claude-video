"""EP003 act 3: across the stepping stones (S08), the discovery (S09-S10), it lands (S11), she sees him (S12A-S12B).

One global timeline g (continuing act 2: g = 15 is the end of the crane-up reveal). The walk is elided across the cut: S08
picks him up already on the first stepping stone. Her play: a tiny wind-up Tiko hops up a staircase of toy bricks that she
built at the foot of the giant staircase - the staircase she cannot climb alone. Cameras authored, lens fixed per shot."""
import math

import numpy as np

import core
import kit
import tiko_anim as TA
from kit import TIKO, SISTER, simple, smooth, lerp
from r3d2 import Mt, My, Mx
import world as Wd
from act2 import ss, faces_at, walk, Guarded, Dream, _cam, mix

FPS = core.FPS

# ================================================================ blocking
SIS_D = dict(x=1.4, z=-61.4)                         # on her rug at the foot of the giant stairs
SIS_YAW = 234.0                                      # facing her toy stairs (to her left of the giant ones)
TOY = [(-3.5, 0.9 * (k + 1), -63.0 - 0.95 * k) for k in range(4)]   # toy-brick steps: (x, top y, z)
TOY_COLS = [(230, 60, 70), (250, 200, 50), (60, 150, 230), (90, 200, 120)]
HOPS = [21.3, 22.7, 25.35]                           # tiny Tiko hops up one step at each of these times (0.45 s each)
HOP_DUR = 0.45

W8 = core.Walker([(1.2, -22.0), (-0.9, -30.0), (0.8, -38.0), (-0.4, -45.0), (0.6, -51.0)], t0=15.0, speed=6.0, y=0.0)
T_STOP = W8.t1 + TA.CLOSE_DUR                        # standing on her island
T_SEE = 30.9                                         # she turns round and sees him
T_SHAKE = 32.0
T_WHITE = 34.0
END = 34.4


def tiny_state(g):
    """(position of tiny Tiko's feet, hop amount 0..1) - he hops from the rug onto toy step 1, 2, 3."""
    spots = [np.array([-3.5, 0.0, -62.0])] + [np.array([x, y, z]) for x, y, z in TOY[:3]]
    k = sum(1 for h in HOPS if g >= h + HOP_DUR)
    for i, h in enumerate(HOPS):
        if h <= g < h + HOP_DUR:
            u = (g - h) / HOP_DUR
            a, b = spots[i], spots[i + 1]
            p = a + (b - a) * smooth(u)
            p[1] += 1.3 * math.sin(math.pi * u)
            return p, math.sin(math.pi * u)
    return spots[min(k, 3)], 0.0


def toy_stair(sc, g, lift=0.0):
    for k, (x, top, z) in enumerate(TOY):
        dy = lift * (6.0 + 3.0 * k)
        sc.add("box", (1.6, top, 0.95, 0.06), Mt(x, top / 2 + dy, z) @ My(lift * 40 * (k - 1.5)), TOY_COLS[k], 0.8,
               owner="toy")
        for i in (-0.4, 0.4):
            sc.add("cyl", (0.25, 0.25, 0.18, 12), Mt(x + i, top + 0.09 + dy, z), TOY_COLS[k], 0.8, owner="toy")


_TINY = Wd.tiny_tiko_prop(0.3, "grin")


def draw_tiny(sc, g, lift=0.0):
    pos, hop = tiny_state(g)
    pos = pos + np.array([0.0, lift * 9.0, 0.0])
    tiny, cb = _TINY
    M = Mt(*(pos + np.array([0.0, 3.0 * 0.3 * 0.95, 0.0])))
    cb(sc, M, "tiny", hop=0.6 * hop, yaw=180.0 + 30 * lift)


def rising_bricks(sc, g):
    """The dream breaks: giant toy bricks tear loose around them and fall UP."""
    k = ss(T_SHAKE, T_WHITE, g)
    if k <= 0:
        return
    rng = np.random.default_rng(5)
    cols = [(230, 60, 70), (60, 150, 230), (250, 200, 50), (90, 200, 120), (240, 120, 200)]
    for i in range(14):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(7.0, 18.0)
        x, z = 0.6 + r * math.cos(a), -44.0 + 0.6 * r * math.sin(a)       # mostly behind him (seen from her side)
        d0 = rng.uniform(0.0, 0.5)
        u = max(0.0, (k - d0) / (1 - d0))
        y = -5.0 + 34.0 * u ** 1.6
        s = rng.uniform(0.9, 2.0)
        M = Mt(x, y, z) @ My(rng.uniform(0, 360) + 140 * u) @ Mx(70 * u)
        sc.add("box", (4 * s, 2.4 * s, 2 * s, 0.12 * s), M, cols[i % 5], 0.8, owner="rise")
        for ii in range(4):
            for jj in range(2):
                sc.add("cyl", (0.6 * s, 0.6 * s, 0.4 * s, 12), M @ Mt((ii - 1.5) * s, 1.4 * s, (jj - 0.5) * s), cols[i % 5],
                       0.8, owner="rise")


# ================================================================ the performances
T_FACES = [(15.0, "smile"), (17.4, "grin"), (19.2, "neutral"), (T_STOP - 0.2, "confused"), (24.6, "smile"), (27.6, "sad"),
           (T_SEE + 0.25, "shock"), (T_SHAKE + 0.2, "grin")]


def tiko3(g):
    if g < T_STOP:
        return _tiko_walk(g)
    p = _tiko_stand(g)
    w = ss(T_STOP, T_STOP + 0.35, g)                                      # hand-over from the walk's last frame
    return p if w >= 1 else mix(_tiko_walk(T_STOP - 1e-3), p, w)


def _tiko_walk(g):
    if True:                                                             # walking the stones, looking around in awe
        p = walk(W8, g, T_FACES)
        p["hy"] = p.get("hy", 0.0) + 22.0 * math.sin((g - 15.0) * 1.1) * (1 - ss(19.0, 19.8, g))
        p["hpitch"] = p.get("hpitch", 0.0) - 6.0 * (1 - ss(19.0, 19.8, g))
        return p


def _tiko_stand(g):
    end = TA.walk_pose(W8, T_STOP + 0.05)
    faces = T_FACES
    p = simple(g, faces, x=end["x"], z=end["z"], yaw=180.0)
    lean = ss(T_STOP, T_STOP + 0.8, g) * (1 - ss(27.2, 28.2, g))          # leans in, curious
    p["lean"] = p.get("lean", 0.0) + 5.0 * lean
    p["hpitch"] = p.get("hpitch", 0.0) + 4.0 * lean
    soft = ss(27.4, 28.6, g) * (1 - ss(T_SEE, T_SEE + 0.3, g))           # it lands: shoulders drop, hand to the neck
    p["la"] = lerp(p.get("la", 0.0), 128.0, soft)
    p["lbend"] = lerp(p.get("lbend", 0.0), 118.0, soft)
    p["lsplay"] = lerp(p.get("lsplay", 0.0), 30.0, soft)
    p["hpitch"] += 9.0 * soft
    caught = ss(T_SEE + 0.15, T_SEE + 0.45, g)                            # caught: hands up, frozen
    p["ra"] = lerp(p.get("ra", 0.0), 96.0, caught)
    p["la"] = lerp(p["la"], 96.0, caught)
    p["rbend"] = lerp(p.get("rbend", 0.0), 70.0, caught)
    p["lbend"] = lerp(p["lbend"], 70.0, caught)
    p["rsplay"] = lerp(p.get("rsplay", 0.0), 34.0, caught)
    p["lsplay"] = lerp(p["lsplay"], 34.0, caught)
    p["lean"] -= 4.0 * caught
    if g > T_SHAKE:                                                       # the ground trembles under him
        p["x"] += 0.06 * math.sin(g * 61.0)
        p["roll"] = p.get("roll", 0.0) + 1.2 * math.sin(g * 47.0)
    return faces_at(p, faces, g)


def sister3(g):
    faces = [(0.0, "grin"), (21.3 + HOP_DUR, "laugh"), (22.2, "grin"), (22.7 + HOP_DUR, "laugh"), (23.6, "smile"),
             (25.35 + HOP_DUR, "laugh"), (26.4, "smile"), (T_SEE + 0.2, "gasp"), (T_SHAKE - 0.3, "shock")]
    turn = ss(T_SEE, T_SEE + 0.5, g)
    yaw = lerp(SIS_YAW, 356.0, turn)                                        # turns round towards him (head leads)
    p = simple(g, faces, x=SIS_D["x"], z=SIS_D["z"], yaw=yaw)
    clap = 0.0
    for h in HOPS:
        clap = max(clap, ss(h + HOP_DUR - 0.05, h + HOP_DUR + 0.12, g) * (1 - ss(h + HOP_DUR + 0.45, h + HOP_DUR + 0.75, g)))
    bounce = 0.28 * clap * abs(math.sin((g - 21) * 2 * math.pi / 0.5))
    p["y"] = p.get("y", 0.0) + bounce
    p["ground"] = bounce <= 0.0
    # hands together under her chin while she watches, a clap when he lands
    w = 1 - turn
    p["ra"] = 34.0 + 22 * clap                                             # hands together in front, a clap when he lands
    p["la"] = 34.0 + 22 * clap
    p["rbend"] = p["lbend"] = 62.0
    p["rsplay"] = p["lsplay"] = 4.0 - 4 * clap
    p["hpitch"] = p.get("hpitch", 0.0) + 10.0 * w                         # looking down at the toy
    p["hy"] = p.get("hy", 0.0) + 40.0 * ss(T_SEE - 0.25, T_SEE + 0.1, g) * (1 - turn)   # the head turns first
    gasp = ss(T_SEE + 0.3, T_SEE + 0.6, g)
    p["ra"] = lerp(p["ra"], 24.0, gasp)                                    # gasp: hands drop open at her sides
    p["la"] = lerp(p["la"], 24.0, gasp)
    p["rbend"] = lerp(p["rbend"], 30.0, gasp)
    p["lbend"] = lerp(p["lbend"], 30.0, gasp)
    p["rsplay"] = lerp(p["rsplay"], 26.0, gasp)
    p["lsplay"] = lerp(p["lsplay"], 26.0, gasp)
    p["still"] = True
    return faces_at(p, faces, g)


class Act3(Dream):
    def hero(self, g):
        return tiko3(g)

    def camera(self, t):                     # unguarded shots: the authored move as is
        return _cam(*self.raw(self.g0 + t))

    def cast(self, t):
        g = self.g0 + t
        return [(TIKO, tiko3(g)), (SISTER, sister3(g))]

    def props(self, sc, t):
        g = self.g0 + t
        Wd.dream_motes(sc, g)
        lift = ss(T_SHAKE + 0.3, T_WHITE, g)
        toy_stair(sc, g, lift)
        draw_tiny(sc, g, lift)
        rising_bricks(sc, g)

    def shake(self, g):
        a = ss(T_SHAKE, T_SHAKE + 0.3, g) * 0.35
        return np.array([a * math.sin(g * 43.0), a * math.sin(g * 37.0 + 1.0), 0.0])

    def overlays(self, img, t, info):
        g = self.g0 + t
        wo = ss(T_WHITE - 0.35, T_WHITE, g)
        if wo > 0:
            white = np.full_like(img, (255, 244, 236))
            img = (img * (1 - wo) + white * wo).astype(np.uint8)
        return img


# ================================================================ the shots
class S08(Guarded, Act3):
    """V08 'I was expecting a pony. Maybe a phone.' Side tracking with depth: the stones, the void below, her island ahead."""
    name, dur, g0 = "S08", 5.0, 15.0

    def raw(self, g):
        p = tiko3(g)
        pos = np.array([p["x"] + 27.0, 8.5, p["z"] - 1.0])          # high enough to see the stones and the drop below
        tgt = np.array([p["x"], 2.6, p["z"] - 3.5])
        return pos, tgt, 38, 0.006


class S09(Act3):
    """V09a 'And right in the middle of it... she was playing.' Wide over his shoulder: her, the toy stairs, the giant
    staircase climbing to the moon behind her."""
    name, dur, g0 = "S09", 4.4, 20.0

    def raw(self, g):
        k = ss(20.0, 24.4, g)
        pos = np.array([lerp(9.4, 8.8, k), lerp(9.6, 10.2, k), lerp(-38.6, -39.6, k)])
        tgt = np.array([-2.0, lerp(4.5, 5.6, k), -62.0])
        return pos, tgt, 40, 0.008


class S10(Act3):
    """V09b 'With me. A tiny me.' Close on her and the toy: tiny Tiko hops up one more step; she claps."""
    name, dur, g0 = "S10", 2.6, 24.4

    def raw(self, g):
        k = ss(24.4, 27.0, g)
        pos = np.array([lerp(-17.3, -16.5, k), lerp(6.0, 5.8, k), lerp(-65.6, -65.3, k)])    # wide enough for his next hop
        return pos, np.array([-3.0, 4.8, -63.0]), 40, 0.02


class S11(Guarded, Act3):
    """V10 'Because the real one always says later.' His face: it lands. Slow push-in."""
    name, dur, g0 = "S11", 3.4, 27.0

    def raw(self, g):
        p = tiko3(g)
        k = ss(27.0, 30.4, g)
        head = np.array([p["x"], 7.7, p["z"]])
        pos = head + np.array([lerp(3.4, 2.9, k), lerp(0.4, 0.2, k), lerp(-12.4, -10.6, k)])
        return pos, head + np.array([0.0, 0.3, 0.0]), 32, 0.02


class S12A(Act3):
    """She turns round - and sees him. Over his shoulder onto her face."""
    name, dur, g0 = "S12A", 1.9, 30.4

    def raw(self, g):
        k = ss(30.4, 32.3, g)
        pos = np.array([lerp(14.6, 14.2, k), lerp(10.4, 10.4, k), lerp(-34.0, -35.0, k)])
        return pos, np.array([1.0, 5.2, -61.4]), 30, 0.01


class S12B(Guarded, Act3):
    """V11 'Uh-oh. Rule one.' His face, the dream shaking apart behind him (bricks falling upwards), white."""
    name, dur, g0 = "S12B", 2.1, 32.3

    def guard_off(self, g):
        return g > T_SHAKE + 0.2

    def raw(self, g):
        p = tiko3(32.3)
        k = ss(32.3, 34.4, g)
        head = np.array([p["x"], 7.0, p["z"]])
        pos = head + np.array([lerp(4.0, 5.2, k), lerp(0.2, -1.2, k), lerp(-10.5, -13.5, k)]) + self.shake(g)
        return pos, head + np.array([0.0, lerp(0.0, 3.0, k), 0.0]) + self.shake(g) * 0.5, 38, 0.006


SHOTS = [S08(), S09(), S10(), S11(), S12A(), S12B()]
