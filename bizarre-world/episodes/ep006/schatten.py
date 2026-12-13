"""EP006 Teil 2 - the other side, user version (12.12.): a land of jagged mountains and creatures. A brick dragon flies
through the frame, a rear shot over Tiko's shoulder looks down into a valley full of monsters with glowing red eyes, then
the eyes turn to him and he runs. Everything is built from the engine's primitives (no external assets)."""
import math
import os
import sys

import cv2
import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(os.path.dirname(_HERE), "ep005"))
sys.path.append(os.path.join(os.path.dirname(_HERE), "ep004t5"))
import t10 as T            # noqa: E402
import core                # noqa: E402
import kit                 # noqa: E402
import tiko_anim as TA     # noqa: E402
import motion as M         # noqa: E402
import world4 as W4        # noqa: E402
import ep5u as E           # noqa: E402
from kit import TIKO, stand, lerp, Mt, Mx, My, Mz, Ms   # noqa: E402
from r3d2 import Light, MAT_EMIT, MAT_MATTE             # noqa: E402

ss, _cam, WY = T.ss, T._cam, T.WY
VALLEY = -64.0                       # valley floor height (Tiko's ledge is at WY)
LEDGE_Z = -4.0                       # the ledge ends here; beyond it the drop into the valley
ROCK = (46, 38, 42)
ROCK2 = (66, 52, 54)

L_SHADOW = Light(key=(0.25, 0.45, -0.85), key_col=(1.0, 0.45, 0.28), key_i=2.4, fill=(-0.5, 0.3, 0.8), fill_col=(0.5, 0.35, 0.75),
                 fill_i=0.5, rim=(0.1, 0.4, -0.9), rim_col=(1.0, 0.42, 0.25), rim_i=1.8, sky=(0.5, 0.12, 0.12),
                 ground=(0.2, 0.05, 0.05), amb_i=0.55, env_top=(0.25, 0.04, 0.06), env_hor=(0.9, 0.25, 0.12),
                 env_bot=(0.12, 0.03, 0.03), exposure=0.7, fog=(0.42, 0.1, 0.08), fog_k=0.0022, shadow_extent=60)
SKY_SHADOW = staticmethod(kit._grad_sky((0.05, 0.0, 0.03), (0.8, 0.18, 0.08), (0.3, 0.05, 0.03), sun=(0.12, 0.22, -0.97),
                                        sun_col=(1.0, 0.55, 0.3)))


# ---------------------------------------------------------------- geometry helpers
def _tri_out(a, b, c, ctr):
    """Triangle with its normal pointing away from ctr (outward)."""
    a, b, c = (np.asarray(v, float) for v in (a, b, c))
    n = np.cross(b - a, c - a)
    return [a, b, c] if n @ ((a + b + c) / 3 - ctr) >= 0 else [a, c, b]


def peak(sc, x, z, R, Hh, y0=VALLEY - 4.0, seed=0, col=ROCK, n=9):
    """Jagged mountain: two noisy rings and a crooked apex, faces oriented outward."""
    rng = np.random.default_rng(seed)
    ang = np.sort(rng.uniform(0, 2 * math.pi, n)) if n > 6 else np.linspace(0, 2 * math.pi, n, endpoint=False)
    r0 = R * rng.uniform(0.8, 1.15, n)
    r1 = R * rng.uniform(0.35, 0.6, n)
    h1 = Hh * rng.uniform(0.45, 0.65, n)
    apex = np.array([x + rng.uniform(-0.12, 0.12) * R, y0 + Hh, z + rng.uniform(-0.12, 0.12) * R])
    B = [np.array([x + r0[i] * math.cos(a), y0, z + r0[i] * math.sin(a)]) for i, a in enumerate(ang)]
    Mi = [np.array([x + r1[i] * math.cos(a + 0.2), y0 + h1[i], z + r1[i] * math.sin(a + 0.2)]) for i, a in enumerate(ang)]
    ctr = np.array([x, y0 + Hh * 0.3, z])
    F = []
    for i in range(n):
        j = (i + 1) % n
        F.append(_tri_out(B[i], B[j], Mi[i], ctr))
        F.append(_tri_out(B[j], Mi[j], Mi[i], ctr))
        F.append(_tri_out(Mi[i], Mi[j], apex, ctr))
    sc.faces(F, col, 0.25, mat=MAT_MATTE)


def rock(sc, x, y, z, s, seed=0, col=ROCK2):
    rng = np.random.default_rng(seed)
    sc.add("tbox", (s * 1.4, s * rng.uniform(0.6, 1.0), s, s * 1.1, 0.12 * s), Mt(x, y + s * 0.45, z) @ My(rng.uniform(0, 90)) @
           Mz(rng.uniform(-12, 12)), col, 0.3, mat=MAT_MATTE)


def build_land(sc):
    """Ledge (Tiko), drop, valley with lava cracks, rocks, rows of jagged mountains to the horizon."""
    W4.box(sc, -60.0, WY - 40.0, LEDGE_Z, 60.0, WY, 80.0, (58, 46, 48), 0.3, MAT_MATTE, layer=0)       # the ledge
    for k, x in enumerate(np.linspace(-56, 56, 15)):                                                     # broken edge
        rock(sc, x + (k % 3) * 1.3, WY - 2.0, LEDGE_Z - 0.5, 2.2 + (k % 4) * 0.7, seed=k)
    W4.box(sc, -400.0, VALLEY - 6.0, -600.0, 400.0, VALLEY, LEDGE_Z, (40, 30, 34), 0.25, MAT_MATTE, layer=0)  # valley floor
    rng = np.random.default_rng(7)
    for k in range(16):                                                                                  # lava cracks
        x, z = rng.uniform(-120, 120), rng.uniform(-260, -20)
        sc.add("box", (rng.uniform(8, 26), 0.1, rng.uniform(0.6, 1.4), 0.05), Mt(x, VALLEY + 0.06, z) @ My(rng.uniform(0, 180)),
               (255, 90, 30), 0.3, mat=MAT_EMIT, shadow=False)
    for k in range(40):                                                                                  # boulders
        rock(sc, rng.uniform(-150, 150), VALLEY, rng.uniform(-280, -15), rng.uniform(2.0, 7.0), seed=100 + k)
    for k in range(12):                                                                                  # ledge pebbles
        rock(sc, rng.uniform(-30, 30), WY - 0.3, rng.uniform(LEDGE_Z + 2, 40), rng.uniform(0.5, 1.4), seed=200 + k)
    # mountains: near flanks left/right, middle ridge, far wall
    for k, (x, z, R, Hh) in enumerate([(-150, -90, 60, 150), (-120, -200, 70, 190), (150, -110, 65, 170), (130, -230, 80, 210),
                                       (-40, -330, 90, 230), (60, -360, 110, 290), (-180, -380, 100, 250), (210, -400, 120, 260),
                                       (-10, -520, 160, 360), (230, -560, 150, 330), (-260, -540, 150, 320)]):
        peak(sc, x, z, R, Hh, seed=300 + k, col=ROCK if k % 2 else (52, 40, 46))
    for k in range(10):                                                                                  # small spires in the valley
        peak(sc, rng.uniform(-110, 110), rng.uniform(-300, -120), rng.uniform(6, 12), rng.uniform(25, 55), seed=400 + k, n=6)


# ---------------------------------------------------------------- creatures
MONSTERS = []                                       # (x, z, scale, yaw0, colour, seed)
_r = np.random.default_rng(11)
for _k in range(64):
    _x, _z = _r.uniform(-100, 100), _r.uniform(-250, -40)
    MONSTERS.append((_x, _z, _r.uniform(0.9, 1.5) * (1.0 + (-_z) / 600.0), _r.uniform(-40, 40),
                     [(36, 28, 34), (52, 30, 30), (30, 34, 40), (60, 44, 36)][_k % 4], _k))


def monster(sc, x, y, z, s, yaw, col, seed, t=0.0, turn=0.0, owner="mon"):
    """Brick creature: squat body, big head with horns, long arms, short legs. Returns the two eye positions (world).
    turn 0..1: head and body turn towards the camera side (towards Tiko on the ledge)."""
    rng = np.random.default_rng(seed)
    kind = seed % 3
    sway = math.sin(t * 1.6 + seed) * 4.0
    to_tiko = math.degrees(math.atan2(0.0 - x, LEDGE_Z + 10.0 - z))
    yb = lerp(yaw, to_tiko, turn * 0.8) + sway
    B = Mt(x, y, z) @ My(yb) @ Ms(s)
    dark = tuple(max(0, c - 14) for c in col)
    for side in (-1, 1):                                                    # legs
        sc.add("cyl", (0.9, 1.1, 3.2, 10), B @ Mt(side * 1.4, 1.6, 0), dark, 0.3, owner=owner)
    body_h = [5.0, 6.5, 4.2][kind]
    sc.add("tbox", (5.6, 4.4, body_h, 3.6, 0.5), B @ Mt(0, 3.2 + body_h / 2, 0) @ Mx(8), col, 0.35, owner=owner)
    for side in (-1, 1):                                                    # long arms hanging forward
        a = 18 + 8 * math.sin(t * 1.3 + seed + side)
        sc.add("cyl", (0.7, 0.9, 5.4, 8), B @ Mt(side * 3.2, 3.2 + body_h - 0.6, 0.4) @ Mx(a) @ Mz(side * 10) @ Mt(0, -2.5, 0),
               dark, 0.3, owner=owner)
    hy = 3.2 + body_h + 1.4
    H = B @ Mt(0, hy, 0.9) @ My(lerp(0.0, 0.0, turn) + 6 * math.sin(t * 0.9 + seed)) @ Mx(lerp(14, -6, turn))
    sc.add("box", (4.2, 3.0, 3.6, 0.6), H, col, 0.35, owner=owner)
    sc.add("box", (3.0, 0.8, 1.2, 0.3), H @ Mt(0, -1.1, 1.8), (20, 14, 16), 0.3, owner=owner)                  # jaw
    for side in (-1, 1):                                                                                          # horns
        sc.add("cyl", (0.55, 0.0, 2.6 + (kind == 1) * 1.6, 8), H @ Mt(side * 1.6, 1.4, 0) @ Mz(-side * 28) @ Mt(0, 1.2, 0),
               (200, 180, 160), 0.4, owner=owner)
    eyes = []
    for side in (-1, 1):
        sc.add("sph", (), H @ Mt(side * 0.95, 0.35, 1.82) @ Ms(0.42, 0.3, 0.2), (255, 40, 30), 0.3, mat=MAT_EMIT, owner=owner)
        eyes.append((H @ np.array([side * 0.95, 0.35, 2.0, 1.0]))[:3])
    return eyes


def dragon(sc, P, heading, bank, t, s=1.0, flap_hz=1.3, owner="drag"):
    """Brick dragon at P flying along heading (deg, yaw), banking (deg). Body chain, neck, horned head, tail, membrane
    wings that flap. Returns its eye positions."""
    B = Mt(*P) @ My(heading) @ Mz(bank) @ Ms(s)
    body = (38, 22, 28)
    belly = (150, 50, 40)
    fl = math.sin(t * flap_hz * 2 * math.pi)
    for i in range(10):                                                     # body + tail chain (along -z = backwards)
        zz = -i * 2.3
        yy = 0.8 * math.sin(t * 2.0 - i * 0.7) * (i / 6.0)
        r = max(0.5, 3.0 * (1 - i / 10.5))
        sc.add("sph", (), B @ Mt(0, yy, zz) @ Ms(r * 1.1, r * 0.9, r * 1.4), body, 0.45, owner=owner)
    for i in range(0, 9):                                                   # back spikes
        sc.add("cyl", (0.5, 0.0, 1.8, 6), B @ Mt(0, 2.6 * (1 - i / 10), -i * 2.3) @ Mx(-30), (180, 60, 40), 0.4, owner=owner)
    sc.add("sph", (), B @ Mt(0, -1.2, 0.6) @ Ms(2.6, 1.6, 3.6), belly, 0.4, owner=owner)
    for i in range(4):                                                      # neck up and forward
        sc.add("sph", (), B @ Mt(0, 1.0 + i * 1.1, 3.0 + i * 2.0) @ Ms(1.6 - i * 0.15), body, 0.45, owner=owner)
    Hm = B @ Mt(0, 5.6, 11.2) @ Mx(10)
    sc.add("box", (3.0, 2.2, 4.2, 0.6), Hm, body, 0.45, owner=owner)
    sc.add("box", (2.2, 1.2, 3.2, 0.4), Hm @ Mt(0, -0.6, 3.0), body, 0.45, owner=owner)                       # snout
    sc.add("box", (2.0, 0.5, 3.0, 0.2), Hm @ Mt(0, -1.4, 2.6) @ Mx(12 + 8 * max(0, fl)), (120, 30, 30), 0.4, owner=owner)
    for side in (-1, 1):
        sc.add("cyl", (0.45, 0.0, 3.0, 8), Hm @ Mt(side * 1.0, 1.2, -1.4) @ Mx(-55) @ Mt(0, 1.4, 0), (210, 190, 160), 0.4, owner=owner)
    eyes = [(Hm @ np.array([side * 1.05, 0.45, 1.6, 1.0]))[:3] for side in (-1, 1)]
    for side in (-1, 1):
        sc.add("sph", (), Hm @ Mt(side * 1.05, 0.45, 1.6) @ Ms(0.4, 0.28, 0.2), (255, 200, 60), 0.3, mat=MAT_EMIT, owner=owner)
    # wings: shoulder -> elbow -> tip bones, membrane quads down to the body
    for side in (-1, 1):
        up = 38 * fl
        W = B @ Mt(side * 2.4, 1.6, 0.4) @ Mz(side * up)
        elbow = W @ np.array([side * 12.0, 2.0, 1.0, 1.0])
        W2 = W @ Mt(side * 12.0, 2.0, 1.0) @ Mz(side * 22 * fl)
        tip = W2 @ np.array([side * 15.0, -1.0, -6.0, 1.0])
        f1 = W2 @ np.array([side * 9.0, -1.5, -11.0, 1.0])            # finger tips along the trailing edge
        f2 = W2 @ np.array([side * 2.0, -2.0, -13.0, 1.0])
        root_f = W @ np.array([0.0, 0.0, 2.0, 1.0])
        root_b = W @ np.array([0.0, 0.0, -10.0, 1.0])
        for a_, b_ in ((W[:3, 3], elbow[:3]), (elbow[:3], tip[:3])):     # bones
            d = b_ - a_
            L = float(np.linalg.norm(d))
            yv = d / L
            xv = np.cross(yv, [0, 0, 1.0]); xv /= max(1e-6, np.linalg.norm(xv))
            zv = np.cross(xv, yv)
            R = np.eye(4); R[:3, 0], R[:3, 1], R[:3, 2], R[:3, 3] = xv, yv, zv, (a_ + b_) / 2
            sc.add("cyl", (0.45, 0.35, L, 8), R, body, 0.4, owner=owner)
        mem = (120, 36, 40)
        Q = [[root_f[:3], elbow[:3], f2[:3], root_b[:3]], [elbow[:3], tip[:3], f1[:3], f2[:3]]]
        for fb in (f1, f2):                                            # finger bones
            d = fb[:3] - elbow[:3]
            L = float(np.linalg.norm(d)); yv = d / L
            xv = np.cross(yv, [0, 1.0, 0]); xv /= max(1e-6, np.linalg.norm(xv)); zv = np.cross(xv, yv)
            R = np.eye(4); R[:3, 0], R[:3, 1], R[:3, 2], R[:3, 3] = xv, yv, zv, (elbow[:3] + fb[:3]) / 2
            sc.add("cyl", (0.3, 0.2, L, 6), R, body, 0.4, owner=owner)
        sc.faces(Q, mem, 0.3, owner=owner)
        sc.faces([q[::-1] for q in Q], mem, 0.3, owner=owner)
    return eyes


# ---------------------------------------------------------------- 2D
def _behind_ledge(c, p):
    """True if the ledge block (top y=WY, front face z=LEDGE_Z) hides point p from camera position c."""
    if p[1] >= WY or c[2] <= LEDGE_Z or p[2] >= LEDGE_Z:
        return False
    u = (c[2] - LEDGE_Z) / (c[2] - p[2])
    y = c[1] + (p[1] - c[1]) * u
    return y < WY - 0.3


def red_eyes(img, cam, pts, amt, col=(40, 40, 255), base=520.0, occ=None):
    """Glowing eyes: size shrinks with distance (unlike E.eyes_glow), soft bloom."""
    if amt <= 0:
        return img
    H, W_ = img.shape[:2]
    lay = np.zeros((H, W_), np.float32)
    for p in pts:
        p = np.asarray(p, float)
        if _behind_ledge(cam.pos, p):
            continue
        (x, y), z = cam.world_to_screen(p)
        if occ is not None and occ[0] <= x <= occ[2] and occ[1] <= y <= occ[3] and z > occ[4]:
            continue
        if z <= 0.5 or not (-50 < x < W_ + 50 and -50 < y < H + 50):
            continue
        r = max(2, int(base / z))
        cv2.ellipse(lay, (int(x), int(y)), (r, max(1, int(r * 0.55))), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay, (0, 0), 7)
    a = (lay * 1.0 + g * 2.6)[..., None] * amt
    return np.clip(img.astype(np.float32) + a * np.array(col, np.float32), 0, 255).astype(np.uint8)


def tiko_box(info, cam, name="tiko"):
    """Screen box (x0, y0, x1, y1, depth) of a figure, from its head centre: eyes behind him are hidden."""
    figs = info.get("info", info)
    if name not in figs:
        return None
    h = E.head_c(info, name)
    pts = [h + np.array(d) for d in ((-3.2, 2.2, 0), (3.2, 2.2, 0), (-3.2, -12.5, 0), (3.2, -12.5, 0))]
    xy = [cam.world_to_screen(q)[0] for q in pts]
    xs, ys = [a[0] for a in xy], [a[1] for a in xy]
    return (min(xs), min(ys), max(xs), max(ys), cam.world_to_screen(h)[1])


def sgrade(img):
    f = img.astype(np.float32) / 255.0
    f = np.clip((f - 0.04) / 0.96, 0, 1) ** 1.1
    H, W_ = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W_]
    v = ((xx - W_ / 2) / (W_ * 0.8)) ** 2 + ((yy - H * 0.45) / (H * 0.75)) ** 2
    f *= np.clip(1.0 - 0.5 * v, 0.4, 1.0)[..., None]
    return np.clip(f * 255, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- set + shots
class Shadowland(kit.DShot):
    set_name = "shadowland_v3"
    light = L_SHADOW
    sky = SKY_SHADOW
    shadow_center = (0, 0, -20)
    turn_t = (99.0, 100.0)                               # when the monsters turn to him (shot-local)

    def build_set(self, sc):
        build_land(sc)

    def monsters(self, sc, t):
        k = ss(*self.turn_t, t)
        eyes = []
        for x, z, s, yaw, col, seed in MONSTERS:
            eyes += monster(sc, x, VALLEY, z, s, yaw, col, seed, t=t, turn=k)
        return eyes

    def overlays(self, img, t, info):
        return sgrade(img)


class D01(Shadowland):
    """Wide: the land of mountains; the dragon comes over the camera and flies away into the valley; Tiko small on the ledge."""
    name, dur = "D01", 4.0

    def drag_pos(self, t):
        u = t / self.dur
        return np.array([lerp(-110.0, 110.0, u), 52.0 + 6 * math.sin(u * 4.0), lerp(-90.0, -110.0, u)])

    def cast(self, t):
        p = stand(t, None, [(0.0, "terror")], x=-4.0, y=WY, z=8.0, yaw=200)
        p["look"] = (0.3, 0.6)
        return [(TIKO, p)]

    def props(self, sc, t):
        self.eyes = self.monsters(sc, t)
        P = self.drag_pos(t)
        d = self.drag_pos(t + 0.05) - P
        self.deyes = dragon(sc, P, math.degrees(math.atan2(d[0], d[2])), -8.0, t, s=1.3)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-12.0, -6.0, k), WY + 7.0, 40.0], [lerp(-6.0, 6.0, k), WY + 27.0, -80.0], 62, 0.001)

    def overlays(self, img, t, info):
        img = sgrade(img)
        img = red_eyes(img, info["cam"], self.eyes, 0.55)
        img = red_eyes(img, info["cam"], self.deyes, 1.0, col=(60, 200, 255), base=700)
        return E.lv(img, info, info["cam"], "tiko", "?", "red", size=70, lift=2.4)


class D02(Shadowland):
    """Rear shot over Tiko's shoulder: the valley full of monsters; one pair of eyes after another lights up."""
    name, dur = "D02", 3.6

    def cast(self, t):
        p = stand(t, None, [(0.0, "terror")], x=0.0, y=WY, z=2.0, yaw=180)
        p["hpitch"] = 12.0
        p["ra"], p["la"], p["rbend"], p["lbend"] = 14.0, 20.0, 30.0, 36.0
        return [(TIKO, p)]

    def props(self, sc, t):
        self.eyes = self.monsters(sc, t)
        a = t * 0.35
        P = np.array([60 * math.cos(a) - 10, 26.0, -150 + 40 * math.sin(a)])
        self.deyes = dragon(sc, P, math.degrees(a) + 180, 24.0, t, s=1.6)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(6.0, 4.0, k), WY + lerp(21.0, 19.0, k), lerp(25.0, 21.0, k)], [lerp(-2.0, 0.0, k), VALLEY + 16.0, -120.0], 54, 0.0015)

    def overlays(self, img, t, info):
        img = sgrade(img)
        n = len(self.eyes) // 2
        lit = int(n * ss(0.2, 2.6, t))                  # eyes switch on in pairs, near ones first
        order = sorted(range(n), key=lambda i: -MONSTERS[i][1] * -1)
        pts = [p for i in order[:lit] for p in self.eyes[2 * i:2 * i + 2]]
        img = red_eyes(img, info["cam"], pts, 1.0, occ=tiko_box(info, info["cam"]))
        img = red_eyes(img, info["cam"], self.deyes, 1.0, col=(60, 200, 255), base=700)
        return E.lv(img, info, info["cam"], "tiko", "?", "red", size=70, lift=2.4)


class D03(Shadowland):
    """The heads turn to him; claws and horned heads come up over the edge with red eyes; Tiko spins round and sprints
    towards the camera and past it (static camera, low)."""
    name, dur = "D03", 3.4
    turn_t = (0.0, 0.7)
    T_RUN = 0.8
    CLIMB = [(-16.0, 0.05), (-7.0, 0.5), (7.0, 0.2), (16.0, 0.65), (-1.0, 1.0), (-24.0, 0.8), (24.0, 0.35)]
    _r = None

    def runner(self):
        if D03._r is None:
            D03._r = core.Runner([(0.0, 2.0), (1.5, 16.0), (6.0, 46.0), (12.0, 64.0)], t0=self.T_RUN, speed=12.0, y=WY)
        return D03._r

    def cast(self, t):
        if t < self.T_RUN:
            spin = ss(0.35, self.T_RUN, t)
            p = stand(t, None, [(0.0, "terror")], x=0.0, y=WY, z=2.0, yaw=lerp(180, 0, spin))
            p["ra"], p["la"] = lerp(14, 60, spin), lerp(20, 50, spin)
        else:
            p = TA.sprint_pose(self.runner(), t, face="terror")
        return [(TIKO, p)]

    def props(self, sc, t):
        self.eyes = []
        for k, (x, t0) in enumerate(self.CLIMB):
            u = ss(t0, t0 + 1.4, t)
            if u <= 0:
                continue
            x_, z_, s_, yaw_, col, seed = MONSTERS[k]
            y = lerp(WY - 24.0, WY - 5.5, u) + 0.6 * math.sin(t * 9 + k) * u
            self.eyes += monster(sc, x, y, LEDGE_Z - 7.0, 1.4, 0.0, col, seed, t=t, turn=1.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(5.0, 6.0, k), WY + 6.5, 46.0], [lerp(0.0, 1.5, k), WY + 7.0, -10.0], 44, 0.002)

    def overlays(self, img, t, info):
        img = sgrade(img)
        img = red_eyes(img, info["cam"], self.eyes, 1.0, base=700, occ=tiko_box(info, info["cam"]))
        if t < self.T_RUN + 0.4:
            img = E.lv(img, info, info["cam"], "tiko", "?", "red", size=70, lift=2.4)
        return img


class DX(Shadowland):
    name, dur = "DX", 2.0

    def props(self, sc, t):
        self.deyes = dragon(sc, (0.0, 30.0, -40.0), 150.0, 10.0, t, s=1.6)

    def camera(self, t):
        return _cam([30.0, 40.0, 40.0], [0.0, 30.0, -40.0], 40, 0.001)


SHOTS = [D01(), D02(), D03(), DX()]
