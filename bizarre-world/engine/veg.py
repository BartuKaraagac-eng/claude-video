"""Vegetation + small outdoor details (V3): grass tufts, daisies, clover, round (deciduous) trees, hedges, planters, bikes.

Grass tufts are thin flattened 3-sided blades (cheap: 3 faces each). They are scattered over lawn regions, never on
paths/obstacles and never where a figure stands or walks in that set (sampled from the shots), so no blade pokes
through a foot ("trodden" grass)."""
import math
import numpy as np
from core import Mt, My, Mx, Mz, Ms, MAT_PLASTIC, MAT_MATTE
from r3d2 import MAT_BRICK, MAT_STUDS
from mfig import C
from yard3 import box, PL, BR

GRASS_COLS = [(52, 120, 40), (64, 138, 46), (78, 152, 54), (92, 164, 60), (108, 158, 56), (124, 166, 70), (70, 128, 44)]
LEAF_COLS = [C("#2F7D32"), C("#3E9B3C"), C("#4CAF50"), C("#5DA03A"), C("#2E6B30")]


def _q(v, s=0.1):
    return round(round(v / s) * s, 3)


def grass_tuft(sc, x, z, y, r, s=1.0, owner="env"):
    """A clump of fine blades (thin + short at minifig scale, leaning outwards) - reads as grass, not as spikes."""
    n = int(r.integers(7, 12))
    base = np.array(GRASS_COLS[int(r.integers(len(GRASS_COLS)))], float)
    for _ in range(n):
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(0, 0.32) * s
        h = _q(r.uniform(0.35, 0.95) * s, 0.05)
        col = tuple(int(c) for c in np.clip(base * r.uniform(0.82, 1.15), 0, 255))
        M = Mt(x + d * math.cos(a), y - 0.04, z + d * math.sin(a)) @ My(math.degrees(a)) @ Mz(r.uniform(12, 42)) @ Mt(0, h / 2, 0) @ Ms(1, 1, 0.3)
        sc.add("cyl", (_q(0.085 * s, 0.005), 0.0, h, 3, False, False), M, col, 0.3, mat=MAT_MATTE, owner=owner)


def daisy(sc, x, z, y, r, owner="env"):
    h = _q(r.uniform(0.45, 0.9), 0.05)
    sc.add("cyl", (0.05, 0.05, h, 4, False, False), Mt(x, y + h / 2, z), (70, 140, 50), 0.3, mat=MAT_MATTE, owner=owner)
    col = [(250, 250, 246), (250, 250, 246), (255, 220, 60), (240, 120, 170)][int(r.integers(4))]
    sc.add("sph", (), Mt(x, y + h, z) @ Ms(0.32, 0.06, 0.32), col, 0.5, owner=owner)
    sc.add("sph", (), Mt(x, y + h + 0.05, z) @ Ms(0.12, 0.06, 0.12), (255, 200, 40), 0.6, owner=owner)


def clover(sc, x, z, y, r, owner="env"):
    for k in range(3):
        a = k * 2.094 + r.uniform(-0.3, 0.3)
        sc.add("sph", (), Mt(x + 0.22 * math.cos(a), y + 0.12, z + 0.22 * math.sin(a)) @ Ms(0.22, 0.05, 0.22), (60, 130, 48), 0.4,
               mat=MAT_MATTE, owner=owner)


def _inside(px, pz, boxes, pad):
    for b in boxes:
        if b[0] - pad <= px <= b[2] + pad and b[1] - pad <= pz <= b[3] + pad:
            return True
    return False


def lawn_detail(sc, regions, density, seed, avoid_boxes=(), avoid_pts=None, avoid_r=2.4, y=0.0, flowers=0.05, clovers=0.04):
    """Scatter tufts (+ a few daisies / clover) over regions [(x0, z0, x1, z1), ...] at `density` tufts per unit^2."""
    r = np.random.default_rng(seed)
    P = np.asarray(avoid_pts, float).reshape(-1, 2) if avoid_pts is not None and len(avoid_pts) else np.zeros((0, 2))
    n_out = 0
    for (x0, z0, x1, z1) in regions:
        n = int((x1 - x0) * (z1 - z0) * density)
        xs = r.uniform(x0, x1, n)
        zs = r.uniform(z0, z1, n)
        for px, pz in zip(xs, zs):
            if _inside(px, pz, avoid_boxes, 0.8):
                continue
            if len(P) and np.min(np.hypot(P[:, 0] - px, P[:, 1] - pz)) < avoid_r:
                continue
            u = r.random()
            if u < flowers:
                daisy(sc, px, pz, y, r)
            elif u < flowers + clovers:
                clover(sc, px, pz, y, r)
            else:
                grass_tuft(sc, px, pz, y, r, s=r.uniform(0.8, 1.2))
            n_out += 1
    return n_out


def trodden(set_name, extra=()):
    """Ground points where figures stand / walk in any shot of this set (sampled every 0.1 s)."""
    import shots
    pts = list(extra)
    for sh in shots.SHOTS.values():
        if getattr(sh, "set_name", None) != set_name:
            continue
        for t in np.arange(0.0, sh.dur + 1e-6, 0.1):
            try:
                acts = sh.actors(t)
            except Exception:
                continue
            for _fig, p in acts:
                if p.get("ground", True) and not p.get("carried", False):
                    pts.append((p["x"], p["z"]))
    return np.array(pts, float)


def round_tree(sc, x, z, s=1.0, seed=0, y=0.0):
    """Deciduous tree: brown trunk + a cluster of leaf balls in several greens (LEGO 'round tree' look, fuller)."""
    r = np.random.default_rng(seed)
    trunk_h = 9.0 * s
    sc.add("cyl", (0.95 * s, 0.75 * s, trunk_h, 14), Mt(x, y + trunk_h / 2, z), C("#6B4226"), 0.45)
    for a in (40, 160, 280):                                   # two short branches into the crown
        aa = math.radians(a + r.uniform(-20, 20))
        sc.add("cyl", (0.35 * s, 0.25 * s, 3.2 * s, 8), Mt(x + 1.0 * s * math.cos(aa), y + trunk_h - 0.6 * s, z + 1.0 * s * math.sin(aa))
               @ My(-math.degrees(aa)) @ Mz(-50), C("#6B4226"), 0.45)
    cy = y + trunk_h + 3.6 * s
    for k in range(9):
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(0.0, 3.4) * s
        rr = r.uniform(2.4, 3.6) * s
        yy = cy + r.uniform(-1.6, 2.6) * s
        sc.add("sph", (), Mt(x + d * math.cos(a), yy, z + d * math.sin(a)) @ Ms(rr, rr * 0.86, rr), LEAF_COLS[int(r.integers(len(LEAF_COLS)))], 0.42,
               mat=MAT_MATTE)


def hedge(sc, x0, z0, x1, z1, h=3.4, seed=0, col=C("#2E7A34")):
    """Row of overlapping leaf balls (reads as a trimmed hedge)."""
    r = np.random.default_rng(seed)
    L = math.hypot(x1 - x0, z1 - z0)
    n = max(2, int(L / 1.6))
    for i in range(n + 1):
        u = i / n
        x, z = x0 + (x1 - x0) * u, z0 + (z1 - z0) * u
        rr = r.uniform(1.4, 1.8)
        c = tuple(int(v * r.uniform(0.88, 1.1)) for v in col)
        sc.add("sph", (), Mt(x, h * 0.5 + r.uniform(-0.2, 0.3), z) @ Ms(rr, h * 0.55, rr), c, 0.4, mat=MAT_MATTE)


def planter(sc, x0, z0, x1, z1, y0=0.0, h=2.4, seed=0, flowers=True):
    """Brick planter box with soil, small bushes and flowers."""
    box(sc, x0, y0, z0, x1, y0 + h, z1, C("#A2452F"), 0.4, MAT_BRICK, step=8.0)
    box(sc, x0 + 0.5, y0 + h, z0 + 0.5, x1 - 0.5, y0 + h + 0.15, z1 - 0.5, C("#5A3A22"), 0.3, MAT_STUDS)
    r = np.random.default_rng(seed)
    n = max(1, int((x1 - x0) / 3.2))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        z = (z0 + z1) / 2 + r.uniform(-0.3, 0.3)
        rr = r.uniform(1.2, 1.6)
        sc.add("sph", (), Mt(x, y0 + h + rr * 0.7, z) @ Ms(rr, rr * 0.85, rr), LEAF_COLS[int(r.integers(len(LEAF_COLS)))], 0.42, mat=MAT_MATTE)
        if flowers:
            for k in range(3):
                a = r.uniform(0, 2 * math.pi)
                fc = [C("#FF5D8F"), C("#FFD43B"), (250, 250, 246), C("#A06CD5")][int(r.integers(4))]
                sc.add("sph", (), Mt(x + rr * 0.8 * math.cos(a), y0 + h + rr * 0.9 + r.uniform(-0.3, 0.4), z + rr * 0.8 * math.sin(a)) @ Ms(0.42, 0.3, 0.42),
                       fc, 0.6)


def round_planter(sc, x, z, R=3.0, y0=0.0, h=1.6):
    sc.add("cyl", (R, R, h, 28), Mt(x, y0 + h / 2, z), (150, 150, 156), 0.45)
    sc.add("cyl", (R - 0.4, R - 0.4, 0.12, 28), Mt(x, y0 + h + 0.03, z), C("#5A3A22"), 0.3, mat=MAT_MATTE)


def bike(sc, x, z, yaw=0.0, col=C("#1F6FB2")):
    M = Mt(x, 0, z) @ My(yaw)
    for wx in (-2.2, 2.2):                                       # wheels (tyre ring + hub)
        sc.add("tube", (1.5, 1.15, 0.36, 0.0, 2 * math.pi, 24), M @ Mt(wx, 1.5, 0) @ Mx(90), (28, 28, 30), 0.35)
        sc.add("cyl", (0.3, 0.3, 0.5, 10), M @ Mt(wx, 1.5, 0) @ Mx(90), (190, 190, 196), 0.8)
    for (ax, ay, bx, by) in ((-2.2, 1.5, 0.0, 1.6), (0.0, 1.6, 1.6, 3.4), (-2.2, 1.5, -0.6, 3.5), (0.0, 1.6, -0.6, 3.5), (-0.6, 3.5, 1.6, 3.4),
                             (1.6, 3.4, 2.2, 1.5)):
        L = math.hypot(bx - ax, by - ay)
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        sc.add("cyl", (0.16, 0.16, L, 8), M @ Mt((ax + bx) / 2, (ay + by) / 2, 0) @ Mz(ang - 90), col, 0.8)
    sc.add("box", (1.2, 0.3, 0.6, 0.12), M @ Mt(-0.7, 3.8, 0), (30, 30, 34), 0.6)              # saddle
    sc.add("cyl", (0.12, 0.12, 0.9, 8), M @ Mt(1.7, 4.0, 0), (60, 60, 66), 0.8)
    sc.add("cyl", (0.14, 0.14, 2.2, 8), M @ Mt(1.7, 4.45, 0) @ Mx(90), (60, 60, 66), 0.8)       # handlebar


def bike_rack(sc, x0, x1, z):
    for xx in np.arange(x0, x1 + 0.01, 2.4):
        sc.add("tube", (1.6, 1.35, 0.3, 0.0, math.pi, 16), Mt(xx, 0.0, z) @ Mx(-90), (170, 172, 178), 0.8)     # inverted-U stand
