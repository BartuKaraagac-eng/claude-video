"""Brick-built miniature sets for the V2 renderer."""
import math
import numpy as np
import cv2
from r3d2 import (Scene, Mx, My, Mz, Mt, Ms, W, H, MAT_STUDS, MAT_BRICK, MAT_GLASS, MAT_MATTE, MAT_GRASS, MAT_PLASTIC)
from mfig import C


# ---------------------------------------------------------------- sky (per camera, parallax-correct)
_RAY = {}


def sky_outdoor(cam, freeze=0.0):
    w, h = W // 6, H // 6
    key = (w, h)
    if key not in _RAY:
        yy, xx = np.mgrid[0:h, 0:w]
        _RAY[key] = ((xx + 0.5) * 6 - W / 2, -((yy + 0.5) * 6 - H / 2))
    rx, ry = _RAY[key]
    d = np.stack([rx / cam.fpx, ry / cam.fpx, np.ones_like(rx)], -1) @ cam.M
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    y = d[..., 1:2]
    top = np.array([0.1, 0.26, 0.78]); hor = np.array([0.62, 0.76, 0.95]); low = np.array([0.5, 0.6, 0.72])
    c = np.where(y > 0, hor + (top - hor) * np.clip(y * 1.6, 0, 1) ** 0.7, low)
    sun = np.array([-0.5, 0.78, 0.42]); sun /= np.linalg.norm(sun)
    c = c + np.clip(d @ sun, 0, 1)[..., None] ** 80 * np.array([0.7, 0.6, 0.45])
    # soft clouds
    for cd, r in (((-0.3, 0.32, -0.9), 0.16), ((0.4, 0.25, -0.88), 0.2), ((0.1, 0.42, -0.9), 0.12), ((-0.75, 0.2, -0.62), 0.18), ((0.85, 0.22, -0.5), 0.15),
                  ((0.2, 0.18, 0.95), 0.2), ((-0.6, 0.3, 0.75), 0.18), ((0.9, 0.3, 0.3), 0.16), ((-0.95, 0.25, 0.1), 0.14)):
        cd = np.array(cd); cd /= np.linalg.norm(cd)
        k = np.clip(d @ cd, -1, 1)
        m = np.clip((k - (1 - r * r)) / (r * r), 0, 1) ** 0.8
        c = c * (1 - 0.85 * m[..., None]) + np.array([1.25, 1.22, 1.2]) * 0.85 * m[..., None]
    if freeze > 0:
        g = (c @ np.array([0.3, 0.59, 0.11]))[..., None]
        c = c * (1 - freeze) + g * np.array([0.82, 0.9, 1.12]) * freeze
    return cv2.resize(c.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)


def sky_indoor(col=(0.5, 0.45, 0.4)):
    def f(cam, freeze=0.0):
        return np.full((H, W, 3), col, np.float32)
    return f


# ---------------------------------------------------------------- primitives
def plate(sc, x0, z0, x1, z1, col, y=0.0, h=0.8, studs=True, layer=1, mat=None, gloss=0.65):
    """Brick/plate spanning [x0,x1]x[z0,z1]; studs procedural (top surface material)."""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    m = mat if mat is not None else (MAT_STUDS if studs else MAT_PLASTIC)
    return sc.add("box", (x1 - x0, h, z1 - z0, 0.12), Mt(cx, y + h / 2, cz), col, gloss, layer=layer, mat=m)


def stud_geo(sc, x, z, y, col, owner="env", n=12):
    sc.add("cyl", (0.62, 0.62, 0.36, n, True, False), Mt(x, y + 0.18, z), col, 0.75, owner=owner)


def brick(sc, x, z, w, d_, h, col, y=0.0, yaw=0.0, studs=True, gloss=0.75, mat=MAT_PLASTIC, owner="env", layer=1):
    """w,d_ in studs; h in world units."""
    M = Mt(x, y, z) @ My(yaw)
    sc.add("box", (w * 2 - 0.04, h, d_ * 2 - 0.04, 0.14), M @ Mt(0, h / 2, 0), col, gloss, mat=mat, owner=owner, layer=layer)
    if studs:
        for i in range(w):
            for j in range(d_):
                sc.add("cyl", (0.62, 0.62, 0.36, 12, True, False), M @ Mt(-w + 1 + 2 * i, h + 0.18, -d_ + 1 + 2 * j), col, gloss, owner=owner)


def tree(sc, x, z, s=1.0, col=C("#3E9B3C")):
    M = Mt(x, 0, z) @ Ms(s)
    sc.add("cyl", (0.7, 0.55, 6.0, 14), M @ Mt(0, 3.0, 0), C("#7A4A28"), 0.5)
    for y, r, hh in ((6.5, 4.6, 2.6), (8.9, 3.7, 2.4), (11.0, 2.7, 2.2), (12.9, 1.6, 1.8)):
        sc.add("cyl", (r, r * 0.55, hh, 22), M @ Mt(0, y, 0), col, 0.7)
    sc.add("sph", (), M @ Mt(0, 14.0, 0) @ Ms(0.7), col, 0.7)


def bush(sc, x, z, s=1.0, col=C("#2F8F3A"), flowers=None):
    M = Mt(x, 0, z) @ Ms(s)
    for dx, dy, dz, r in ((-1.2, 1.3, 0, 1.5), (1.2, 1.2, 0.2, 1.4), (0, 1.9, -0.3, 1.7), (0.2, 1.1, 0.9, 1.2)):
        sc.add("sph", (), M @ Mt(dx, dy, dz) @ Ms(r, r * 0.85, r), col, 0.55)
    if flowers:
        for dx, dy, dz in ((-1.4, 2.4, 0.8), (0.9, 2.6, 0.9), (0.0, 3.4, 0.2), (1.9, 1.6, 0.9), (-0.6, 1.8, 1.6)):
            sc.add("cyl", (0.36, 0.36, 0.25, 10), M @ Mt(dx, dy, dz) @ Mx(-35), flowers, 0.8)


def flower(sc, x, z, col):
    sc.add("cyl", (0.1, 0.1, 1.4, 6), Mt(x, 0.7, z), C("#2F8F3A"), 0.6)
    sc.add("cyl", (0.45, 0.45, 0.2, 10), Mt(x, 1.5, z), col, 0.8)
    sc.add("cyl", (0.18, 0.18, 0.26, 8), Mt(x, 1.56, z), C("#FFD43B"), 0.8)


def fence(sc, x0, x1, z, col=(246, 246, 244)):
    x = x0
    while x <= x1 + 1e-6:
        sc.add("box", (0.5, 3.0, 0.4, 0.12), Mt(x, 1.5, z), col, 0.7)
        sc.add("cyl", (0.25, 0.25, 0.4, 10), Mt(x, 3.0, z) @ Mx(90), col, 0.7)
        x += 1.0
    for y in (1.0, 2.2):
        sc.add("box", (x1 - x0 + 0.6, 0.35, 0.3, 0.1), Mt((x0 + x1) / 2, y, z - 0.3), col, 0.7)


def lamp(sc, x, z, h=13.0):
    sc.add("cyl", (0.45, 0.6, 0.6, 14), Mt(x, 0.3, z), (40, 44, 52), 0.7)
    sc.add("cyl", (0.22, 0.22, h, 10), Mt(x, h / 2, z), (40, 44, 52), 0.7)
    sc.add("cyl", (0.9, 0.5, 1.4, 14), Mt(x, h + 0.4, z), (255, 236, 170), 0.9)
    sc.add("cyl", (1.1, 0.4, 0.4, 14), Mt(x, h + 1.25, z), (40, 44, 52), 0.7)


def window(sc, x, y, z, w, h, frame=(248, 248, 246), glass=(120, 170, 220), yaw=0.0):
    M = Mt(x, y, z) @ My(yaw)
    sc.add("box", (w + 0.6, 0.35, 0.7, 0.1), M @ Mt(0, -h / 2 - 0.15, 0.1), frame, 0.7)
    sc.add("box", (w + 0.6, 0.3, 0.6, 0.1), M @ Mt(0, h / 2 + 0.15, 0.05), frame, 0.7)
    for sg in (-1, 1):
        sc.add("box", (0.3, h, 0.6, 0.08), M @ Mt(sg * (w / 2 + 0.15), 0, 0.05), frame, 0.7)
    sc.add("box", (w, h, 0.12, 0.04), M @ Mt(0, 0, -0.05), glass, 0.95, mat=MAT_GLASS)
    sc.add("box", (0.18, h, 0.3, 0.05), M @ Mt(0, 0, 0.0), frame, 0.7)
    sc.add("box", (w, 0.18, 0.3, 0.05), M @ Mt(0, 0, 0.0), frame, 0.7)


def door(sc, x, z, w=4.0, h=8.6, col=C("#8E3B26"), frame=(248, 248, 246), yaw=0.0, knob=C("#F2C230")):
    M = Mt(x, 0, z) @ My(yaw)
    sc.add("box", (w, h, 0.4, 0.12), M @ Mt(0, h / 2, 0), col, 0.7)
    for sg in (-1, 1):
        sc.add("box", (0.45, h + 0.4, 0.7, 0.1), M @ Mt(sg * (w / 2 + 0.2), (h + 0.4) / 2, 0.1), frame, 0.7)
    sc.add("box", (w + 0.9, 0.45, 0.7, 0.1), M @ Mt(0, h + 0.2, 0.1), frame, 0.7)
    for yy in (2.6, 6.2):
        sc.add("box", (w - 1.2, 2.4, 0.15, 0.08), M @ Mt(0, yy, 0.22), tuple(c * 1.12 for c in col), 0.7)
    sc.add("sph", (), M @ Mt(w / 2 - 0.6, 4.3, 0.35) @ Ms(0.28), knob, 0.95)


def roof(sc, cx, z0, z1, x0, x1, y0, rise, col, over=1.0):
    """Gable roof along x; slopes toward +z/-z."""
    zc = (z0 + z1) / 2
    yt = y0 + rise
    a = [x0 - over, y0 - 0.3, z1 + over]; b = [x1 + over, y0 - 0.3, z1 + over]
    c = [x1 + over, yt, zc]; d = [x0 - over, yt, zc]
    e = [x0 - over, y0 - 0.3, z0 - over]; f = [x1 + over, y0 - 0.3, z0 - over]
    sc.faces([[a, b, c, d], [f, e, d, c]], col, 0.6)
    sc.faces([[ [x0, y0, z1], [x0, yt - 0.4, zc], [x0, y0, z0] ], [[x1, y0, z0], [x1, yt - 0.4, zc], [x1, y0, z1]]], tuple(v * 0.95 for v in col), 0.5, mat=MAT_PLASTIC)
    # ridge + tile rows
    sc.add("box", (x1 - x0 + 2 * over + 0.2, 0.5, 0.9, 0.2), Mt(cx, yt + 0.1, zc), tuple(v * 0.8 for v in col), 0.6)
    n = 5
    for k in range(1, n):
        u = k / n
        for sgn, zz in ((1, z1 + over), (-1, z0 - over)):
            pz = lerp(zz, zc, u)
            py = lerp(y0 - 0.3, yt, u)
            sc.add("box", (x1 - x0 + 2 * over, 0.18, 0.22, 0.06), Mt(cx, py + 0.12, pz), tuple(v * 0.82 for v in col), 0.6)


def lerp(a, b, u):
    return a + (b - a) * u


def house(sc, cx, cz, w=22, d=14, h=12.0, wall=C("#E8D7B5"), roof_c=C("#B4432F"), door_c=C("#8E3B26"), trim=(248, 248, 246)):
    sc.add("box", (w, h, d, 0.1), Mt(cx, h / 2, cz), wall, 0.35, mat=MAT_BRICK)
    sc.add("box", (w + 0.6, 0.8, d + 0.6, 0.12), Mt(cx, 0.4, cz), tuple(v * 0.8 for v in wall), 0.5)
    zf = cz + d / 2 + 0.05
    door(sc, cx, zf, 4.0, 8.6, door_c, trim)
    for sg in (-1, 1):
        window(sc, cx + sg * w * 0.29, 6.2, zf + 0.15, 4.4, 4.6, trim)
        # flower box
        sc.add("box", (5.0, 0.9, 1.0, 0.15), Mt(cx + sg * w * 0.29, 3.2, zf + 0.6), C("#7A4A28"), 0.5)
        for k in range(4):
            sc.add("cyl", (0.4, 0.4, 0.3, 10), Mt(cx + sg * w * 0.29 - 1.6 + k * 1.05, 3.85, zf + 0.6), [C("#FF5D8F"), C("#FFD43B"), (250, 250, 250), C("#A06CD5")][k], 0.8)
    roof(sc, cx, cz - d / 2, cz + d / 2, cx - w / 2, cx + w / 2, h, 7.0, roof_c)
    sc.add("box", (2.4, 5.0, 2.4, 0.15), Mt(cx + w * 0.28, h + 4.0, cz - d * 0.18), C("#9C4A3A"), 0.4, mat=MAT_BRICK)
    # steps
    sc.add("box", (6.0, 0.8, 2.0, 0.12), Mt(cx, 0.4, zf + 1.0), (210, 206, 198), 0.55)


def mailbox(sc, x, z):
    sc.add("box", (0.5, 3.6, 0.5, 0.1), Mt(x, 1.8, z), C("#6B4F3A"), 0.5)
    sc.add("box", (1.6, 1.4, 2.4, 0.6), Mt(x, 4.2, z), C("#2E86DE"), 0.8)
    sc.add("box", (0.12, 1.2, 0.3, 0.05), Mt(x + 0.85, 5.0, z - 0.6), C("#E63946"), 0.8)


# ---------------------------------------------------------------- yard
def yard(sc, detail=True):
    plate(sc, -90, -60, 90, 60, C("#4FA845"), y=-0.8, h=0.8, layer=0, mat=MAT_GRASS, gloss=0.5)
    # sidewalk + road at front
    plate(sc, -90, 16, 90, 22, (196, 196, 200), y=0.0, h=0.35, studs=False, gloss=0.4, layer=0, mat=MAT_MATTE)
    plate(sc, -90, 22, 90, 60, C("#5B5F68"), y=-0.05, h=0.2, studs=False, gloss=0.35, layer=0, mat=MAT_MATTE)
    for i in range(-10, 11):
        sc.add("box", (3.5, 0.06, 0.5, 0.02), Mt(i * 8.0, 0.16, 32), (240, 240, 240), 0.4, layer=0, mat=MAT_MATTE)
    # path
    for k in range(7):
        z = -10 + k * 3.8
        plate(sc, -2.6, z, 2.6, z + 3.4, C("#D8CBB0"), y=0.0, h=0.3, studs=False, gloss=0.55, layer=0)
    house(sc, 0, -22, 26, 14, 13.0, C("#EAD7B0"), C("#B4432F"))
    house(sc, -38, -26, 24, 14, 12.0, C("#BFD7EA"), C("#3D5A80"), C("#2E5EAA"))
    house(sc, 38, -26, 24, 14, 12.0, C("#F3D9D9"), C("#5C4033"), C("#4F6D3A"))
    fence(sc, -30, -5, -6)
    fence(sc, 5, 30, -6)
    tree(sc, -17, -8, 1.0)
    tree(sc, 19, -9, 0.9)
    tree(sc, -52, -6, 1.1)
    tree(sc, 54, -8, 1.0)
    bush(sc, -8, -12, 1.0, flowers=C("#FF5D8F"))
    bush(sc, 8, -12, 1.0, flowers=C("#FFD43B"))
    bush(sc, -26, -10, 1.2)
    bush(sc, 28, -10, 1.2, flowers=(250, 250, 250))
    for i in range(6):
        flower(sc, -5.5, -6 + i * 3.0, [C("#FF5D8F"), C("#FFD43B"), C("#A06CD5")][i % 3])
        flower(sc, 5.5, -5 + i * 3.0, [C("#FFD43B"), C("#FF5D8F"), (250, 250, 250)][i % 3])
    mailbox(sc, 8.5, 14.0)
    lamp(sc, -22, 18.5)
    lamp(sc, 24, 18.5)
