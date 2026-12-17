"""EP006 Schattenland V2 (user review 12.12., 7.1/10): a world that makes you ask "what is this place?".
Irregular brick rock formations (stacked, tilted, eroded spires, mesas, an arch), floating rock islands with crystals,
violet crystal fields as light accents, a winding lava river, cracked basalt plates with glowing seams on the ledge,
a ringed moon, layered mist and drifting spores / embers. Creatures in five body plans (brute, stalker, imp, gargoyle,
giant), each with its own size, silhouette and idle rhythm - never in sync."""
import math

import cv2
import numpy as np

import schatten as S
from schatten import WY, VALLEY, LEDGE_Z, lerp, Mt, Mx, My, Mz, Ms, ss
import kit
import world4 as W4
from r3d2 import Light, MAT_EMIT, MAT_MATTE, MAT_PLASTIC

BASALT = [(46, 34, 42), (58, 42, 50), (36, 28, 36), (70, 48, 54)]
CRYSTAL = (176, 92, 255)
CRYSTAL_HI = (220, 170, 255)

L_SHADOW2 = Light(key=(-0.45, 0.5, 0.75), key_col=(1.0, 0.5, 0.3), key_i=2.2, fill=(0.7, 0.25, 0.5), fill_col=(0.55, 0.3, 0.95),
                  fill_i=0.7, rim=(0.2, 0.45, -0.88), rim_col=(1.0, 0.35, 0.3), rim_i=2.0, sky=(0.42, 0.1, 0.16),
                  ground=(0.3, 0.07, 0.05), amb_i=0.5, env_top=(0.18, 0.04, 0.12), env_hor=(0.85, 0.22, 0.1),
                  env_bot=(0.14, 0.03, 0.04), exposure=0.66, fog=(0.3, 0.06, 0.08), fog_k=0.0017, shadow_extent=60)
SKY_SHADOW2 = staticmethod(kit._grad_sky((0.04, 0.0, 0.06), (0.85, 0.2, 0.07), (0.3, 0.05, 0.06), sun=(0.1, 0.18, -0.98),
                                         sun_col=(1.0, 0.5, 0.25)))
MOON = np.array([-330.0, 420.0, -1250.0])


# ---------------------------------------------------------------- formations
def spire(sc, x, y0, z, h, r, seed, lean=8.0, cap=True):
    """Eroded column of stacked, offset, tilted brick blocks (every block different). Returns its top point."""
    rng = np.random.default_rng(seed)
    n = max(3, int(h / (r * 0.9)))
    y, cx, cz = y0, x, z
    a = rng.uniform(0, 360)
    tilt_x, tilt_z = rng.uniform(-lean, lean), rng.uniform(-lean, lean)
    for i in range(n):
        k = i / n
        seg_h = h / n * rng.uniform(0.8, 1.25)
        w0 = r * (1.0 - 0.55 * k) * rng.uniform(0.75, 1.2)
        w1 = w0 * rng.uniform(0.6, 1.05)
        col = BASALT[int(rng.integers(0, len(BASALT)))]
        M = Mt(cx, y + seg_h / 2, cz) @ My(a + rng.uniform(-35, 35)) @ Mx(tilt_x * k + rng.uniform(-4, 4)) @ Mz(tilt_z * k + rng.uniform(-4, 4))
        sc.add("tbox", (w0 * 2, w1 * 2, seg_h * 1.05, w0 * rng.uniform(1.3, 2.0), 0.15 * w0), M, col, 0.3, mat=MAT_MATTE)
        if rng.uniform() < 0.35:                                                   # a chipped-off ledge on the side
            s_ = w0 * 0.5
            sc.add("box", (s_ * 1.6, s_ * 0.5, s_, 0.1), Mt(cx + rng.uniform(-w0, w0), y + seg_h * 0.8, cz + rng.uniform(-w0, w0)),
                   BASALT[3], 0.3, mat=MAT_MATTE)
        y += seg_h * 0.97
        cx += math.sin(math.radians(tilt_z)) * seg_h * 0.5 + rng.uniform(-0.15, 0.15) * r
        cz += math.sin(math.radians(tilt_x)) * seg_h * 0.5 + rng.uniform(-0.15, 0.15) * r
    return np.array([cx, y, cz])


def mesa(sc, x, y0, z, w, h, seed):
    """Wide stepped table mountain: terraces of different widths, darker bands."""
    rng = np.random.default_rng(seed)
    y = y0
    for i in range(int(rng.integers(3, 6))):
        sh = h * rng.uniform(0.18, 0.32)
        ww = w * (1 - 0.16 * i) * rng.uniform(0.85, 1.05)
        dd = ww * rng.uniform(0.5, 0.9)
        sc.add("box", (ww, sh, dd, 0.4), Mt(x + rng.uniform(-3, 3), y + sh / 2, z + rng.uniform(-3, 3)) @ My(rng.uniform(-20, 20)),
               BASALT[i % 4], 0.3, mat=MAT_MATTE)
        y += sh


def crystals(sc, x, y, z, n, size, seed, glow=0.5, out=None):
    """Cluster of hexagonal violet crystals pointing out of the ground at different angles. Tips -> out (for glow)."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        h = size * rng.uniform(0.6, 1.6)
        r = size * rng.uniform(0.12, 0.22)
        ax, az = rng.uniform(-35, 35), rng.uniform(-35, 35)
        B = Mt(x + rng.uniform(-0.6, 0.6) * size, y, z + rng.uniform(-0.6, 0.6) * size) @ My(rng.uniform(0, 60)) @ Mx(ax) @ Mz(az)
        emit = rng.uniform() < glow
        col = CRYSTAL_HI if emit else CRYSTAL
        sc.add("cyl", (r, r * 0.85, h, 6), B @ Mt(0, h / 2, 0), col, 0.9, mat=MAT_EMIT if emit else MAT_PLASTIC)
        sc.add("cyl", (r * 0.85, 0.0, h * 0.35, 6), B @ Mt(0, h + h * 0.175, 0), col, 0.9, mat=MAT_EMIT if emit else MAT_PLASTIC)
        if out is not None and emit:
            out.append((B @ np.array([0, h * 1.1, 0, 1.0]))[:3])


def lava_river(sc):
    """Winding glowing river through the valley, from the foot of the ledge to the far mountains."""
    pts = []
    for i in range(60):
        z = -10.0 - i * 6.0
        x = 30.0 * math.sin(i * 0.17) + 12.0 * math.sin(i * 0.43 + 1.0)
        pts.append((x, z))
    for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        a = math.degrees(math.atan2(x1 - x0, z1 - z0))
        w = 7.0 + 3.0 * math.sin(z0 * 0.05)
        sc.add("box", (w, 0.1, L + 1.0, 0.05), Mt((x0 + x1) / 2, VALLEY + 0.08, (z0 + z1) / 2) @ My(a), (255, 110, 30), 0.3,
               mat=MAT_EMIT, shadow=False, owner="lava")
        sc.add("box", (w + 3.0, 0.08, L + 1.0, 0.05), Mt((x0 + x1) / 2, VALLEY + 0.04, (z0 + z1) / 2) @ My(a), (200, 40, 20), 0.3,
               mat=MAT_EMIT, shadow=False, owner="lava")
    return pts


RIVER = None
CRYS_TIPS = []          # glowing crystal tips (world) for the 2D bloom
SPIRE_TOPS = []         # perches for gargoyles

# floating islands: (x, y, z, radius, seed) - animated (bob) as props
ISLANDS = [(-70.0, 46.0, -120.0, 14.0, 1), (55.0, 70.0, -170.0, 18.0, 2), (-20.0, 95.0, -260.0, 22.0, 3), (120.0, 40.0, -90.0, 10.0, 4),
           (-140.0, 80.0, -220.0, 20.0, 5), (20.0, 34.0, -70.0, 7.0, 6), (90.0, 120.0, -320.0, 26.0, 7)]


def island(sc, x, y, z, r, seed, t=0.0):
    """Floating rock: flat top with crystals, a downward cone of stacked blocks, small rocks orbiting under it."""
    rng = np.random.default_rng(seed)
    y = y + 1.6 * math.sin(t * 0.7 + seed)
    sc.add("tbox", (r * 2.0, r * 2.3, r * 0.5, r * 1.6, 0.2 * r), Mt(x, y, z) @ My(seed * 37.0), BASALT[1], 0.3, mat=MAT_MATTE)
    yy = y - r * 0.25
    for i in range(4):
        w = r * (1.6 - 0.38 * i)
        h = r * 0.4
        sc.add("tbox", (w * 0.7, w, h, w * 0.8, 0.12 * w), Mt(x + rng.uniform(-1, 1), yy - h / 2, z + rng.uniform(-1, 1)) @ My(rng.uniform(0, 90)),
               BASALT[i % 4], 0.3, mat=MAT_MATTE)
        yy -= h * 0.95
    out = []
    crystals(sc, x + r * 0.2, y + r * 0.25, z, 4, r * 0.4, seed + 50, glow=0.6, out=out)
    for i in range(3):                                                             # orbiting pebbles
        a = t * 0.5 + i * 2.1 + seed
        S.rock(sc, x + math.cos(a) * r * 1.3, yy - 2.0 + math.sin(t + i) * 1.0, z + math.sin(a) * r * 1.3, r * 0.12, seed=seed * 10 + i)
    return out


def build_land2(sc):
    global RIVER
    CRYS_TIPS.clear()
    SPIRE_TOPS.clear()
    rng = np.random.default_rng(17)
    # --- ledge: cracked basalt plates over a glowing seam layer
    W4.box(sc, -70.0, WY - 40.0, LEDGE_Z, 70.0, WY - 0.5, 90.0, (40, 30, 38), 0.3, MAT_MATTE, layer=0)
    sc.add("box", (140.0, 0.1, 94.0, 0.05), Mt(0.0, WY - 0.45, LEDGE_Z + 47.0), (190, 54, 22), 0.3, mat=MAT_EMIT, shadow=False, owner="lava")
    for ix in range(-12, 13):
        for iz in range(0, 15):
            x0, z0 = ix * 4.4 + rng.uniform(-0.4, 0.4), LEDGE_Z + 1.2 + iz * 4.4 + rng.uniform(-0.4, 0.4)
            if abs(x0) > 48 and iz > 6:
                continue
            w, d = rng.uniform(3.6, 4.2), rng.uniform(3.6, 4.2)
            hh = rng.uniform(0.5, 0.9)
            sc.add("box", (w, hh, d, 0.12), Mt(x0, WY - 0.5 + hh / 2 + rng.uniform(-0.12, 0.08), z0) @ My(rng.uniform(-6, 6)),
                   BASALT[int(rng.integers(0, 4))], 0.35, mat=MAT_MATTE)
    for k, x in enumerate(np.linspace(-60, 60, 19)):                                  # broken edge, uneven
        S.rock(sc, x + rng.uniform(-1.5, 1.5), WY - 2.5, LEDGE_Z - 0.6, rng.uniform(1.8, 3.6), seed=k + 900, col=BASALT[k % 4])
    # foreground crystal clusters on the ledge (light accents next to Tiko)
    for (x, z, n, s, sd) in [(-13.0, 10.0, 6, 3.2, 1), (15.0, 4.0, 5, 2.6, 2), (-26.0, 24.0, 7, 4.0, 3), (24.0, 30.0, 5, 3.4, 4),
                             (-6.0, -1.5, 3, 1.6, 5), (36.0, 12.0, 6, 3.6, 6)]:
        crystals(sc, x, WY - 0.2, z, n, s, sd, glow=0.45, out=CRYS_TIPS)
    # --- valley
    W4.box(sc, -500.0, VALLEY - 6.0, -700.0, 500.0, VALLEY, LEDGE_Z, (36, 28, 36), 0.25, MAT_MATTE, layer=0)
    RIVER = lava_river(sc)
    for k in range(60):
        S.rock(sc, rng.uniform(-170, 170), VALLEY, rng.uniform(-320, -15), rng.uniform(1.5, 6.0), seed=100 + k, col=BASALT[k % 4])
    for k in range(18):                                                               # crystal fields in the valley
        crystals(sc, rng.uniform(-140, 140), VALLEY, rng.uniform(-300, -30), int(rng.integers(3, 7)), rng.uniform(3, 8), 600 + k,
                 glow=0.6, out=CRYS_TIPS)
    # --- formations: spires (valley + flanks), mesas, an arch
    for k in range(17):
        side = -1 if k % 2 else 1
        x = side * rng.uniform(55, 200) if k < 12 else side * rng.uniform(20, 120)
        z = rng.uniform(-400, -90)
        h = rng.uniform(30, 110) * (1 + (-z) / 500)
        top = S_spire(sc, x, VALLEY, z, h, rng.uniform(4.5, 10.0), 700 + k)
        if h > 55:
            SPIRE_TOPS.append(top)
    for k, (x, z, w, h) in enumerate([(-170, -260, 90, 70), (180, -300, 110, 90), (-40, -420, 140, 110), (110, -460, 160, 140)]):
        mesa(sc, x, VALLEY, z, w, h, 800 + k)
    a1 = spire(sc, -48.0, VALLEY, -150.0, 95.0, 9.0, 950, lean=3.0)                      # natural arch
    a2 = spire(sc, 2.0, VALLEY, -165.0, 90.0, 9.0, 951, lean=3.0)
    for i in range(7):
        u = i / 6
        p = a1 * (1 - u) + a2 * u + np.array([0.0, 10.0 * math.sin(u * math.pi), 0.0])
        sc.add("box", (10.0, 7.0, 11.0, 0.8), Mt(*p) @ My(i * 9.0) @ Mz(8 * (u - 0.5)), BASALT[i % 4], 0.3, mat=MAT_MATTE)
    # far skyline: irregular ridge of tilted blocks of very different heights
    for k in range(40):
        x = -520 + k * 26 + rng.uniform(-8, 8)
        h = rng.uniform(80, 260) * (1.2 if abs(x) < 200 else 1.0)
        sc.add("tbox", (rng.uniform(30, 60), rng.uniform(12, 30), h, rng.uniform(20, 50), 2.0),
               Mt(x, VALLEY + h / 2 - 10, rng.uniform(-620, -560)) @ Mz(rng.uniform(-10, 10)) @ My(rng.uniform(-30, 30)),
               BASALT[k % 4], 0.25, mat=MAT_MATTE)
    # ringed moon (self-lit: it ignores the fog)
    sc.add("sph", (), Mt(*MOON) @ Ms(95.0), (214, 186, 240), 0.2, mat=MAT_EMIT, shadow=False)
    sc.add("sph", (), Mt(*(MOON + np.array([22.0, 18.0, 30.0]))) @ Ms(82.0), (160, 124, 200), 0.2, mat=MAT_EMIT, shadow=False)  # crater shading
    sc.add("tube", (170.0, 140.0, 3.0, 0.0, 2 * math.pi, 60), Mt(*MOON) @ Mx(72) @ Mz(-18), (170, 90, 230), 0.2, mat=MAT_EMIT, shadow=False)


S_spire = spire


# ---------------------------------------------------------------- creatures (five body plans, desynchronised)
def _eyes(sc, H, pts, col=(255, 40, 30), size=(0.42, 0.3, 0.2), owner="mon"):
    out = []
    for p in pts:
        sc.add("sph", (), H @ Mt(*p) @ Ms(*size), col, 0.3, mat=MAT_EMIT, owner=owner)
        out.append((H @ np.array([p[0], p[1], p[2] + 0.2, 1.0]))[:3])
    return out


def brute(sc, B, t, ph, f, col, seed, turn):
    dark = tuple(max(0, c - 14) for c in col)
    br = math.sin(t * f + ph)
    for side in (-1, 1):
        sc.add("cyl", (0.9, 1.2, 3.2, 10), B @ Mt(side * 1.5, 1.6, 0), dark, 0.3, owner="mon")
    sc.add("tbox", (5.8, 4.4, 5.6 + 0.15 * br, 3.8, 0.5), B @ Mt(0, 6.0, 0) @ Mx(10), col, 0.35, owner="mon")
    for side in (-1, 1):
        a = 22 + 10 * math.sin(t * f * 0.8 + ph + side)
        sc.add("cyl", (0.8, 1.0, 6.0, 8), B @ Mt(side * 3.4, 8.0, 0.5) @ Mx(a) @ Mz(side * 12) @ Mt(0, -2.8, 0), dark, 0.3, owner="mon")
    H = B @ Mt(0, 10.4, 1.0) @ My(14 * math.sin(t * f * 0.5 + ph)) @ Mx(lerp(14, -6, turn))
    sc.add("box", (4.4, 3.0, 3.8, 0.6), H, col, 0.35, owner="mon")
    sc.add("box", (3.2, 0.8, 1.2, 0.3), H @ Mt(0, -1.2, 1.9), (20, 14, 16), 0.3, owner="mon")
    for side in (-1, 1):
        sc.add("cyl", (0.6, 0.0, 3.0, 8), H @ Mt(side * 1.8, 1.3, 0) @ Mz(-side * 40) @ Mt(0, 1.4, 0), (214, 196, 170), 0.4, owner="mon")
    return _eyes(sc, H, [(-1.0, 0.35, 1.9), (1.0, 0.35, 1.9)])


def stalker(sc, B, t, ph, f, col, seed, turn, tilt=0.0):
    """Tall and thin: long legs, hunched narrow torso, long neck, small head with four eyes, arms to the ground."""
    sway = math.sin(t * f * 0.6 + ph)
    for side in (-1, 1):
        sc.add("cyl", (0.45, 0.6, 11.0, 8), B @ Mt(side * 1.2, 5.5, 0) @ Mz(side * 4), col, 0.3, owner="mon")
    T_ = B @ Mt(0, 11.0, 0) @ Mx(28 + 4 * sway)
    sc.add("tbox", (3.0, 2.2, 6.0, 1.8, 0.3), T_ @ Mt(0, 3.0, 0), col, 0.35, owner="mon")
    for side in (-1, 1):
        sc.add("cyl", (0.35, 0.3, 11.5, 6), T_ @ Mt(side * 1.8, 5.2, 0) @ Mx(-40 + 6 * math.sin(t * f + side + ph)) @ Mt(0, -5.6, 0),
               col, 0.3, owner="mon")
    N = T_ @ Mt(0, 6.0, 0) @ Mx(-30 + 10 * sway) @ My(25 * math.sin(t * f * 0.4 + ph))
    sc.add("cyl", (0.5, 0.4, 4.0, 8), N @ Mt(0, 2.0, 0), col, 0.3, owner="mon")
    H = N @ Mt(0, 4.4, 0.4) @ Mx(lerp(40, 0, turn)) @ Mz(tilt)                      # tilt: curious head cock (EP006 V4)
    sc.add("box", (2.2, 1.8, 2.6, 0.4), H, col, 0.35, owner="mon")
    sc.add("cyl", (0.25, 0.0, 2.4, 6), H @ Mt(0, 1.0, -0.6) @ Mx(-60) @ Mt(0, 1.1, 0), (190, 160, 220), 0.4, owner="mon")
    return _eyes(sc, H, [(-0.55, 0.3, 1.3), (0.55, 0.3, 1.3), (-0.45, -0.3, 1.3), (0.45, -0.3, 1.3)], size=(0.26, 0.2, 0.15))


def imp(sc, B, t, ph, f, col, seed, turn):
    """Small, low, four legs, big head and big eyes, twitchy (fast, irregular)."""
    jit = math.sin(t * f * 3.1 + ph) * math.sin(t * f * 1.7 + 2 * ph)
    hop = max(0.0, math.sin(t * f * 1.3 + ph)) ** 6 * 1.2
    B = B @ Mt(0, hop, 0)
    for i, (sx, sz) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        sc.add("cyl", (0.35, 0.45, 2.0, 6), B @ Mt(sx * 1.3, 1.0, sz * 1.0) @ Mz(sx * 18), col, 0.3, owner="mon")
    sc.add("sph", (), B @ Mt(0, 2.6, 0) @ Ms(2.0, 1.4, 2.4), col, 0.4, owner="mon")
    H = B @ Mt(0, 3.8, 2.0) @ My(30 * jit) @ Mz(10 * jit) @ Mx(lerp(10, -8, turn))
    sc.add("box", (3.0, 2.4, 2.4, 0.7), H, col, 0.4, owner="mon")
    for side in (-1, 1):
        sc.add("cyl", (0.4, 0.0, 1.8, 6), H @ Mt(side * 1.5, 0.8, 0) @ Mz(-side * 70) @ Mt(0, 0.9, 0), col, 0.4, owner="mon")
    return _eyes(sc, H, [(-0.7, 0.3, 1.25), (0.7, 0.3, 1.25)], col=(255, 150, 40), size=(0.55, 0.5, 0.2))


def gargoyle(sc, B, t, ph, f, col, seed, turn):
    """Perched, hunched, folded wings that twitch now and then, long horns."""
    tw = max(0.0, math.sin(t * f * 0.9 + ph)) ** 8
    for side in (-1, 1):
        sc.add("cyl", (0.6, 0.7, 2.0, 8), B @ Mt(side * 1.2, 1.0, 0.6), col, 0.3, owner="mon")
    T_ = B @ Mt(0, 2.0, 0) @ Mx(35)
    sc.add("tbox", (4.0, 3.0, 5.0, 3.0, 0.4), T_ @ Mt(0, 2.5, 0), col, 0.35, owner="mon")
    for side in (-1, 1):
        W = T_ @ Mt(side * 2.0, 4.4, -0.8) @ Mz(side * (20 + 55 * tw)) @ My(side * -20)
        q = [W @ np.array(v + [1.0]) for v in ([0.0, 0.0, 0.0], [side * 6.0, 3.0, -1.0], [side * 7.0, -3.0, -2.0], [side * 1.0, -4.0, -1.5])]
        Q = [[v[:3] for v in q]]
        sc.faces(Q, tuple(max(0, c - 10) for c in col), 0.3, owner="mon")
        sc.faces([Q[0][::-1]], tuple(max(0, c - 10) for c in col), 0.3, owner="mon")
    H = T_ @ Mt(0, 5.4, 1.2) @ Mx(-30 + lerp(0, -10, turn)) @ My(18 * math.sin(t * f * 0.3 + ph))
    sc.add("box", (2.6, 2.2, 2.6, 0.5), H, col, 0.35, owner="mon")
    for side in (-1, 1):
        sc.add("cyl", (0.4, 0.0, 3.6, 6), H @ Mt(side * 0.9, 1.0, -0.6) @ Mx(-70) @ Mz(-side * 15) @ Mt(0, 1.7, 0), (220, 200, 180), 0.4,
               owner="mon")
    return _eyes(sc, H, [(-0.6, 0.25, 1.3), (0.6, 0.25, 1.3)], size=(0.32, 0.24, 0.16))


PLANS = {"brute": brute, "stalker": stalker, "imp": imp, "gargoyle": gargoyle}
_COLS = [(48, 34, 52), (62, 36, 40), (36, 40, 56), (70, 52, 44), (56, 30, 64), (40, 46, 40)]


def _make_creatures():
    r = np.random.default_rng(23)
    out = []
    kinds = ["brute"] * 14 + ["imp"] * 16 + ["stalker"] * 9
    r.shuffle(kinds)
    for k, kind in enumerate(kinds):
        x, z = r.uniform(-110, 110), r.uniform(-240, -30)
        s = {"brute": r.uniform(1.0, 1.7), "imp": r.uniform(0.9, 1.4), "stalker": r.uniform(1.1, 1.6)}[kind] * (1 + (-z) / 700)
        out.append(dict(kind=kind, x=x, y=VALLEY, z=z, s=s, yaw=r.uniform(-50, 50), col=_COLS[k % 6], seed=k,
                        ph=r.uniform(0, 6.28), f=r.uniform(0.7, 1.9), on=r.uniform(0.0, 1.0)))
    return out


CREATURES = _make_creatures()


def creatures(sc, t, turn=0.0, only=None):
    """Builds all valley creatures (and gargoyles on the spire tops). Returns [(eyes, on_time_fraction, z)]."""
    res = []
    for c in CREATURES:
        if only is not None and c["kind"] not in only:
            continue
        to = math.degrees(math.atan2(0.0 - c["x"], LEDGE_Z + 10.0 - c["z"]))
        yaw = lerp(c["yaw"], to, turn * 0.85) + 5 * math.sin(t * c["f"] * 0.3 + c["ph"])
        B = Mt(c["x"], c["y"], c["z"]) @ My(yaw) @ Ms(c["s"])
        res.append((PLANS[c["kind"]](sc, B, t, c["ph"], c["f"], c["col"], c["seed"], turn), c["on"], c["z"]))
    for k, top in enumerate(SPIRE_TOPS[:6]):                                            # gargoyles on the tall spires
        B = Mt(*top) @ My(180 + 25 * math.sin(k)) @ Ms(1.2)
        res.append((gargoyle(sc, B, t, k * 1.7, 0.8 + 0.2 * k, (44, 38, 52), 500 + k, turn), 0.3 + 0.1 * k, top[2]))
    return res


def giant(sc, t, x=-30.0, z=-520.0, s=9.0):
    """Something enormous behind the far ridge: shoulders, head and eyes only, breathing very slowly."""
    br = math.sin(t * 0.5)
    B = Mt(x, VALLEY + 60 + 2 * br, z) @ My(10) @ Ms(s)
    sc.add("tbox", (12.0, 8.0, 10.0, 6.0, 1.0), B @ Mt(0, 5, 0), (30, 22, 34), 0.3, owner="giant")
    H = B @ Mt(0, 12.5, 1.0) @ Mx(8)
    sc.add("box", (6.0, 4.4, 5.0, 0.8), H, (30, 22, 34), 0.3, owner="giant")
    for side in (-1, 1):
        sc.add("cyl", (0.9, 0.0, 6.0, 8), H @ Mt(side * 2.4, 2.0, 0) @ Mz(-side * 35) @ Mt(0, 3.0, 0), (60, 50, 70), 0.3, owner="giant")
    return _eyes(sc, H, [(-1.4, 0.4, 2.55), (1.4, 0.4, 2.55)], col=(255, 60, 40), size=(0.6, 0.35, 0.2), owner="giant")


# ---------------------------------------------------------------- 2D atmosphere
def glow_pts(img, cam, pts, amt, col, base=420.0, blur=9, occ=None, check_ledge=True):
    if amt <= 0 or not pts:
        return img
    H, W_ = img.shape[:2]
    lay = np.zeros((H, W_), np.float32)
    for p in pts:
        p = np.asarray(p, float)
        if check_ledge and S._behind_ledge(cam.pos, p):
            continue
        (x, y), z = cam.world_to_screen(p)
        if z <= 0.5 or not (-80 < x < W_ + 80 and -80 < y < H + 80):
            continue
        if occ is not None and occ[0] <= x <= occ[2] and occ[1] <= y <= occ[3] and z > occ[4]:
            continue
        r = max(2, int(base / z))
        cv2.circle(lay, (int(x), int(y)), r, 1.0, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay, (0, 0), blur)
    a = (lay * 0.5 + g * 2.2)[..., None] * amt
    return np.clip(img.astype(np.float32) + a * np.array(col, np.float32), 0, 255).astype(np.uint8)


def creature_eyes(img, cam, res, t, t_on=(0.0, 1.0), amt=1.0, occ=None):
    """Eyes light up one creature after another (each has its own on-time) and flicker slightly - never in sync."""
    H, W_ = img.shape[:2]
    lay = np.zeros((H, W_), np.float32)
    for eyes, on, z in res:
        k = ss(lerp(t_on[0], t_on[1], on), lerp(t_on[0], t_on[1], on) + 0.25, t)
        if k <= 0:
            continue
        blink = 0.0 if (math.sin(t * 2.3 + on * 40) > 0.985) else 1.0
        for p in eyes:
            p = np.asarray(p, float)
            if S._behind_ledge(cam.pos, p):
                continue
            (x, y), d = cam.world_to_screen(p)
            if d <= 0.5 or not (-50 < x < W_ + 50 and -50 < y < H + 50):
                continue
            if occ is not None and occ[0] <= x <= occ[2] and occ[1] <= y <= occ[3] and d > occ[4]:
                continue
            r = max(2, int(560 / d))
            cv2.ellipse(lay, (int(x), int(y)), (r, max(1, int(r * 0.6))), 0, 0, 360, k * blink, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay, (0, 0), 7)
    a = (lay * 1.0 + g * 2.8)[..., None] * amt
    return np.clip(img.astype(np.float32) + a * np.array((40, 50, 255), np.float32), 0, 255).astype(np.uint8)


def particles(img, t, n=70, wind=0.0, seed=0, depth=1.0):
    """Drifting violet spores (slow, soft) and rising orange embers, three depth layers (parallax by size/speed)."""
    H, W_ = img.shape[:2]
    lay_v = np.zeros((H, W_), np.float32)
    lay_o = np.zeros((H, W_), np.float32)
    for k in range(n):
        r1, r2, r3, r4 = (math.sin((k + seed) * 12.9898 + s) * 43758.5453 % 1.0 for s in (1.0, 2.0, 3.0, 4.0))
        layer = 0.4 + 1.6 * r3 * depth
        ember = k % 4 == 0
        vy = (-60 - 90 * r2) * layer if ember else (14 + 20 * r2) * layer
        vx = (wind * 900 + 25 * math.sin(t * 0.8 + k)) * layer
        x = (r1 * W_ * 1.2 + vx * t) % (W_ * 1.2) - W_ * 0.1
        y = (r4 * H + vy * t) % H
        rad = max(1, int((2.0 + 4.5 * r3) * layer))
        cv2.circle(lay_o if ember else lay_v, (int(x), int(y)), rad, 0.55 + 0.45 * math.sin(t * 3 + k), -1, cv2.LINE_AA)
    out = img.astype(np.float32)
    for lay, col in ((lay_v, (230, 90, 190)), (lay_o, (60, 150, 255))):
        g = cv2.GaussianBlur(lay, (0, 0), 3)
        out += (lay * 0.6 + g * 1.4)[..., None] * np.array(col, np.float32) * 0.55
    return np.clip(out, 0, 255).astype(np.uint8)


def mist(img, t, y0=0.45, y1=0.8, amt=0.35, col=(70, 26, 96), speed=40.0):
    """Layered ground mist: soft noisy bands drifting sideways (BGR violet-red)."""
    H, W_ = img.shape[:2]
    small = np.zeros((H // 8, W_ // 8), np.float32)
    yy, xx = np.mgrid[0:H // 8, 0:W_ // 8].astype(np.float32)
    n = (np.sin(xx * 0.09 + t * speed * 0.01) + np.sin(xx * 0.043 - t * speed * 0.006 + yy * 0.2) + np.sin(yy * 0.31 + xx * 0.02)) / 3
    band = np.clip((yy / (H / 8) - y0) / max(1e-3, (y1 - y0)), 0, 1)
    band = np.sin(band * math.pi)
    small = np.clip(0.55 + 0.45 * n, 0, 1) * band
    m = cv2.resize(small, (W_, H), interpolation=cv2.INTER_CUBIC)[..., None] * amt
    return np.clip(img.astype(np.float32) * (1 - m) + np.array(col, np.float32) * m, 0, 255).astype(np.uint8)


def grade2(img):
    """Split tone: shadows towards violet, highlights stay warm; gentle vignette; blacks lifted a touch so shapes read."""
    f = img.astype(np.float32) / 255.0
    lum = f.mean(-1, keepdims=True)
    sh = np.clip(1 - lum * 2.2, 0, 1)
    f = f + sh * np.array([0.05, 0.0, 0.03]) * 0.8                    # BGR: a touch of violet in the shadows
    f = np.clip((f - 0.05) / 0.95, 0, 1) ** 1.18
    H, W_ = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W_]
    v = ((xx - W_ / 2) / (W_ * 0.85)) ** 2 + ((yy - H * 0.45) / (H * 0.8)) ** 2
    f *= np.clip(1.0 - 0.45 * v, 0.45, 1.0)[..., None]
    return np.clip(f * 255, 0, 255).astype(np.uint8)


def dust(img, xy, k, size=1.0):
    """Landing dust puff at screen point xy; k 0..1 (expands and fades)."""
    if not 0 < k < 1:
        return img
    H, W_ = img.shape[:2]
    lay = np.zeros((H, W_), np.float32)
    for i in range(9):
        a = i / 9 * math.pi + math.pi
        r = (60 + 220 * k) * size
        x = xy[0] + math.cos(a) * r * (0.6 + 0.4 * (i % 3) / 2)
        y = xy[1] + math.sin(a) * r * 0.25 - 40 * k
        cv2.circle(lay, (int(x), int(y)), int((40 + 70 * k) * size), 1.0, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay, (0, 0), 25)[..., None] * (1 - k) * 0.55
    return np.clip(img.astype(np.float32) * (1 - g) + np.array((90, 80, 110), np.float32) * g, 0, 255).astype(np.uint8)


def shadow_sweep(img, k, amt=0.55):
    """A huge shadow passing over (the dragon above): a dark diagonal band crossing the frame, k 0..1."""
    if not 0 < k < 1:
        return img
    H, W_ = img.shape[:2]
    yy, xx = np.mgrid[0:H // 4, 0:W_ // 4].astype(np.float32)
    c = -0.6 + 2.2 * k
    d = (xx / (W_ / 4) + yy / (H / 4) * 0.5) - c
    m = np.exp(-(d / 0.28) ** 2) * amt
    m = cv2.resize(m, (W_, H))[..., None]
    return np.clip(img.astype(np.float32) * (1 - m), 0, 255).astype(np.uint8)


class _Null:
    """Dry run of the set builder (no geometry): fills CRYS_TIPS / SPIRE_TOPS / RIVER in every render process, even when
    the set itself comes from the cache."""
    def __init__(self):
        self.prims, self.decals, self.texq = [], [], []

    def add(self, *a, **k):
        return 0

    def faces(self, *a, **k):
        return 0

    def decal(self, *a, **k):
        pass

    def tex(self, *a, **k):
        pass


build_land2(_Null())
