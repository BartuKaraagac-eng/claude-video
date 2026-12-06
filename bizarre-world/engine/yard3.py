"""Suburban yard rebuilt in true minifig scale (stud pitch 2.0, brick 2.4, plate 0.8; minifig ~9.3 tall).
Door 1x4x6 (8 x 14.4), windows 1x4x3 (8 x 7.2), fence 1x4x2 (8 x 4.8), 2x2 tiles, slope-brick roof rows."""
import math
import numpy as np
from r3d2 import Mx, My, Mz, Mt, Ms, MAT_STUDS, MAT_BRICK, MAT_GLASS, MAT_MATTE, MAT_GRASS, MAT_PLASTIC, MAT_TILE
from mfig import C

BR, PL, ST = 2.4, 0.8, 2.0
WHITE = (246, 246, 244)
LGREY = (196, 198, 200)
DGREY = (92, 96, 104)


BIAS = [0.0]


def box(sc, x0, y0, z0, x1, y1, z1, col, gloss=0.7, mat=MAT_PLASTIC, r=0.1, layer=1, step=None, owner="env"):
    return sc.add("box", (x1 - x0, y1 - y0, z1 - z0, r), Mt((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), col, gloss, mat=mat, layer=layer, step=step, owner=owner, bias=BIAS[0])


def studs_row(sc, x0, z0, nx, nz, y, col):
    for i in range(nx):
        for j in range(nz):
            sc.add("cyl", (0.62, 0.62, 0.36, 12, True, False), Mt(x0 + 1 + 2 * i, y + 0.18, z0 + 1 + 2 * j), col, 0.75)


# ---------------------------------------------------------------- house parts
def window_1x4x3(sc, cx, y0, zf, frame=WHITE, glass=(150, 196, 230), shutters=None):
    """Window frame 8 wide x 7.2 tall standing on y0, front face at zf (+z outward)."""
    w, h = 8.0, 7.2
    box(sc, cx - w / 2, y0, zf - 0.2, cx + w / 2, y0 + 0.6, zf + 1.4, frame)              # sill
    box(sc, cx - w / 2, y0 + h - 0.6, zf - 0.2, cx + w / 2, y0 + h, zf + 1.0, frame)     # head
    for sg in (-1, 1):
        box(sc, cx + sg * w / 2 - (0.6 if sg > 0 else 0), y0, zf - 0.2, cx + sg * w / 2 + (0.6 if sg < 0 else 0), y0 + h, zf + 1.0, frame)
    box(sc, cx - 3.4, y0 + 0.6, zf + 0.1, cx + 3.4, y0 + h - 0.6, zf + 0.25, glass, 0.95, MAT_GLASS, r=0.03)
    box(sc, cx - 0.2, y0 + 0.6, zf + 0.1, cx + 0.2, y0 + h - 0.6, zf + 0.6, frame, r=0.05)
    box(sc, cx - 3.4, y0 + h / 2 - 0.2, zf + 0.1, cx + 3.4, y0 + h / 2 + 0.2, zf + 0.6, frame, r=0.05)
    if shutters:
        for sg in (-1, 1):
            x0 = cx + sg * (w / 2 + 0.2)
            box(sc, min(x0, x0 + sg * 2.8), y0 + 0.2, zf, max(x0, x0 + sg * 2.8), y0 + h - 0.2, zf + 0.5, shutters, 0.65)
            for k in range(5):
                yy = y0 + 1.0 + k * 1.2
                box(sc, min(x0, x0 + sg * 2.8) + 0.3, yy, zf + 0.5, max(x0, x0 + sg * 2.8) - 0.3, yy + 0.3, zf + 0.62, tuple(c * 0.85 for c in shutters), 0.6, r=0.04)


def door_1x4x6(sc, cx, y0, zf, col=C("#8E2B1E"), frame=WHITE, knob=C("#E8B830")):
    w, h = 8.0, 14.4
    for sg in (-1, 1):
        box(sc, cx + sg * w / 2 - (0.8 if sg > 0 else 0), y0, zf - 0.2, cx + sg * w / 2 + (0.8 if sg < 0 else 0), y0 + h, zf + 1.2, frame)
    box(sc, cx - w / 2, y0 + h - 0.8, zf - 0.2, cx + w / 2, y0 + h, zf + 1.2, frame)
    box(sc, cx - 3.2, y0, zf - 0.3, cx + 3.2, y0 + h - 0.8, zf + 0.2, col, 0.72)
    for yy in (2.4, 4.8, 7.2):
        box(sc, cx - 3.2, y0 + yy - 0.08, zf + 0.18, cx + 3.2, y0 + yy + 0.08, zf + 0.26, tuple(c * 0.7 for c in col), 0.6, r=0.03)
    box(sc, cx - 1.6, y0 + 10.6, zf + 0.18, cx + 1.6, y0 + 12.6, zf + 0.3, (170, 210, 236), 0.95, MAT_GLASS, r=0.05)
    sc.add("sph", (), Mt(cx + 2.4, y0 + 6.6, zf + 0.65) @ Ms(0.42), knob, 0.95)
    sc.add("cyl", (0.3, 0.3, 0.5), Mt(cx + 2.4, y0 + 6.6, zf + 0.4) @ Mx(90), knob, 0.95)


def slope_row(sc, x0, x1, zo, y0, inward, col, run=2.0):
    """One row of 45-degree slope bricks along x: outer lip at z=zo, rising 2.4 over 'run' toward 'inward' (+1/-1 in z)."""
    zi = zo + inward * run
    A0, A1 = [x0, y0, zo], [x1, y0, zo]
    B0, B1 = [x0, y0 + 0.5, zo], [x1, y0 + 0.5, zo]
    C0, C1 = [x0, y0 + BR, zi], [x1, y0 + BR, zi]
    D0, D1 = [x0, y0, zi], [x1, y0, zi]
    q = [[A1, B1, B0, A0], [B1, C1, C0, B0], [A0, B0, C0, D0], [D1, C1, B1, A1], [D0, D1, A1, A0]]
    if inward > 0:
        q = [f[::-1] for f in q]
    sc.faces(q, col, 0.55, mat=MAT_BRICK)


def gable_roof(sc, x0, x1, zf, zb, y_wall, col, over=2.0, rows=8):
    zc = (zf + zb) / 2
    for j in range(rows):
        y0 = y_wall - PL + j * BR
        slope_row(sc, x0 - over, x1 + over, zf + over - 2.0 * j, y0, -1, col)
        slope_row(sc, x0 - over, x1 + over, zb - over + 2.0 * j, y0, +1, col)
    ytop = y_wall - PL + rows * BR
    box(sc, x0 - over, ytop - 0.6, zc - 2.2, x1 + over, ytop + 0.9, zc + 2.2, tuple(c * 0.85 for c in col), 0.6, MAT_PLASTIC, r=0.5)


def house(sc, cx, zf, w=48.0, d=28.0, walls=9, wall_c=C("#E9D8B4"), roof_c=C("#9C2F25"), door_c=C("#8E2B1E"), shutters=C("#2E5E8E"), trim=WHITE,
          base_c=(150, 150, 154)):
    x0, x1 = cx - w / 2, cx + w / 2
    zb = zf - d
    y_floor = PL
    y_wall = y_floor + walls * BR
    box(sc, x0 - 0.8, 0.0, zb - 0.8, x1 + 0.8, y_floor, zf + 0.8, base_c, 0.55)                                    # foundation plate
    box(sc, x0, y_floor, zb, x1, y_floor + BR, zf, tuple(c * 0.86 for c in wall_c), 0.4, MAT_BRICK, step=8.0)       # plinth row
    box(sc, x0, y_floor + BR, zb, x1, y_wall, zf, wall_c, 0.4, MAT_BRICK, step=8.0)
    # gable ends (stepped brick triangles)
    for k in range(8):
        half = d / 2 - 0.5 - 2.0 * k
        if half <= 0:
            break
        yk = y_wall + k * BR
        box(sc, x0, yk, (zf + zb) / 2 - half, x0 + 1.9, yk + BR, (zf + zb) / 2 + half, wall_c, 0.4, MAT_BRICK, step=8.0)
        box(sc, x1 - 1.9, yk, (zf + zb) / 2 - half, x1, yk + BR, (zf + zb) / 2 + half, wall_c, 0.4, MAT_BRICK, step=8.0)
    for k in range(7):
        hk = d / 2 - 1.5 - 2.0 * k
        box(sc, x0 + 1.9, y_wall + k * BR, (zf + zb) / 2 - hk, x1 - 1.9, y_wall + (k + 1) * BR, (zf + zb) / 2 + hk, wall_c, 0.3, MAT_MATTE, step=60.0)
    BIAS[0] = 1.5
    door_1x4x6(sc, cx, y_floor, zf, door_c, trim)
    for sx in (-14.0, 14.0):
        window_1x4x3(sc, cx + sx, y_floor + 2 * BR, zf, trim, shutters=shutters)
        box(sc, cx + sx - 4.0, y_floor + 2 * BR - 2.4, zf, cx + sx + 4.0, y_floor + 2 * BR - 0.2, zf + 2.0, C("#6E4424"), 0.55)  # flower box (mounted on the wall, no gap)
        for k in range(4):
            x = cx + sx - 3.0 + 2.0 * k
            sc.add("cyl", (0.95, 0.95, 0.4, 14), Mt(x, y_floor + 2 * BR - 0.0, zf + 1.1), [C("#FF5D8F"), C("#FFD43B"), WHITE, C("#A06CD5")][k], 0.8)
            sc.add("cyl", (0.35, 0.35, 0.3, 10), Mt(x, y_floor + 2 * BR + 0.3, zf + 1.1), C("#FFD43B") if k != 1 else C("#E8701A"), 0.8)
    # door canopy (slope row) + lamp
    slope_row(sc, cx - 6.0, cx + 6.0, zf + 3.6, y_floor + 15.6, -1, roof_c)
    box(sc, cx - 6.0, y_floor + 15.2, zf, cx + 6.0, y_floor + 15.6, zf + 3.6, trim, 0.6)
    sc.add("cyl", (0.6, 0.6, 1.6, 14), Mt(cx + 5.6, y_floor + 11.0, zf + 0.8), (255, 236, 170), 0.9)
    box(sc, cx + 5.0, y_floor + 11.8, zf, cx + 6.2, y_floor + 12.2, zf + 1.4, (40, 40, 44), 0.7)
    BIAS[0] = 0.0
    gable_roof(sc, x0, x1, zf, zb, y_wall, roof_c)
    # chimney
    box(sc, cx + 12, y_wall + 3 * BR, zb + 6, cx + 16, y_wall + 3 * BR + 8 * BR, zb + 10, C("#A2452F"), 0.4, MAT_BRICK, step=8.0)
    box(sc, cx + 11.6, y_wall + 11 * BR, zb + 5.6, cx + 16.4, y_wall + 11 * BR + PL, zb + 10.4, (60, 60, 64), 0.6)
    # front step (1 plate high, 2x2 tiles)
    box(sc, cx - 6.0, 0.0, zf, cx + 6.0, PL, zf + 4.0, LGREY, 0.6, MAT_TILE)


def fence_1x4x2(sc, x0, x1, z, col=WHITE):
    x = x0
    while x < x1 - 1e-6:
        xe = min(x + 8.0, x1)
        box(sc, x, 0, z - 0.5, x + 1.0, 4.8, z + 0.5, col, 0.72)
        box(sc, x, 3.6, z - 0.45, xe, 4.4, z + 0.45, col, 0.72)
        box(sc, x, 0.6, z - 0.45, xe, 1.2, z + 0.45, col, 0.72)
        for k in (2.6, 4.6, 6.6):
            if x + k < xe:
                box(sc, x + k - 0.35, 1.2, z - 0.3, x + k + 0.35, 3.6, z + 0.3, col, 0.72, r=0.12)
        x = xe
    box(sc, x1 - 1.0, 0, z - 0.5, x1, 4.8, z + 0.5, col, 0.72)


def flower(sc, x, z, col, h=3.2):
    sc.add("cyl", (0.16, 0.16, h, 8), Mt(x, h / 2 + PL, z), C("#2F8F3A"), 0.6)
    sc.add("sph", (), Mt(x + 0.5, h * 0.55 + PL, z) @ Mz(-40) @ Ms(0.55, 0.18, 0.35), C("#2F8F3A"), 0.6)
    sc.add("cyl", (0.97, 0.97, 0.4, 16), Mt(x, h + PL, z), col, 0.8)
    sc.add("cyl", (0.4, 0.4, 0.36, 12), Mt(x, h + PL + 0.38, z), C("#FFD43B"), 0.8)


def flowerbed(sc, x0, z0, x1, z1, cols, seed=1):
    box(sc, x0, 0.0, z0, x1, PL, z1, C("#6E4424"), 0.4, MAT_STUDS)
    r = np.random.default_rng(seed)
    nx = int((x1 - x0) // 3)
    for i in range(nx):
        for j, zz in enumerate((z0 + 1.2, z1 - 1.2) if z1 - z0 > 4 else ((z0 + z1) / 2,)):
            flower(sc, x0 + 1.5 + i * 3.0 + (j % 2) * 1.2, zz, cols[(i + j) % len(cols)], 2.6 + r.random() * 1.6)


def bush(sc, x, z, s=1.0, col=C("#2F8F3A"), flowers=None):
    M = Mt(x, 0, z) @ Ms(s)
    for dx, dy, dz, r in ((-1.6, 1.8, 0, 2.0), (1.6, 1.7, 0.2, 1.9), (0, 2.8, -0.3, 2.2), (0.2, 1.5, 1.3, 1.6)):
        sc.add("sph", (), M @ Mt(dx, dy, dz) @ Ms(r, r * 0.88, r), col, 0.6)
    if flowers:
        # flower discs seated on the bush surface (two of them used to float 0.2 off it / sink 0.38 into it)
        for dx, dy, dz in ((-1.8, 3.16, 1.17), (1.29, 3.39, 1.28), (0.0, 4.59, 0.4), (2.81, 2.33, 1.41), (-0.67, 2.25, 2.26)):
            sc.add("cyl", (0.5, 0.5, 0.3, 12), M @ Mt(dx, dy, dz) @ Mx(-35), flowers, 0.85)


def tree(sc, x, z, s=1.0, col=C("#3E9B3C")):
    M = Mt(x, 0, z) @ Ms(s)
    sc.add("cyl", (1.5, 1.5, PL - 0.04, 22), M @ Mt(0, PL / 2, 0), C("#7A4A28"), 0.55)   # round plate: trunk stands ON the ground (was 0.8 above it)
    for k in range(4):
        sc.add("cyl", (1.5, 1.5, BR - 0.04, 22), M @ Mt(0, PL + BR * k + BR / 2, 0), C("#7A4A28"), 0.55)
    for y, r, hh in ((12.0, 7.0, 3.4), (15.2, 5.8, 3.2), (18.2, 4.4, 3.0), (20.9, 2.9, 2.8), (23.2, 1.5, 2.2)):
        sc.add("cyl", (r, r * 0.62, hh, 28), M @ Mt(0, y, 0), col, 0.65)
    sc.add("cyl", (0.62, 0.62, 0.4, 12), M @ Mt(0, 24.5, 0), col, 0.7)


def lamp(sc, x, z, h=19.2):
    sc.add("cyl", (1.0, 1.0, 1.6, 16), Mt(x, 0.8, z), (40, 44, 52), 0.7)
    sc.add("cyl", (0.4, 0.4, h, 12), Mt(x, h / 2, z), (40, 44, 52), 0.7)
    sc.add("box", (0.5, 0.5, 3.0, 0.15), Mt(x, h, z + 1.2), (40, 44, 52), 0.7)
    sc.add("cyl", (1.1, 0.8, 1.6, 16), Mt(x, h - 1.0, z + 2.6), (255, 236, 170), 0.9)
    sc.add("cyl", (1.4, 0.3, 0.7, 16), Mt(x, h - 0.05, z + 2.6), (40, 44, 52), 0.7)


def mailbox(sc, x, z):
    box(sc, x - 1, 0, z - 1, x + 1, 2 * BR + PL, z + 1, (70, 70, 76), 0.6)
    box(sc, x - 2, 2 * BR + PL, z - 3.0, x + 2, 2 * BR + PL + 3.6, z + 3.0, C("#2E6FC8"), 0.8, r=0.9)
    box(sc, x + 2.0, 7.2, z - 2.0, x + 2.3, 9.4, z - 1.2, C("#E63946"), 0.8, r=0.05)


def car(sc, x, z, col=C("#C8202A"), yaw=0.0):
    M = Mt(x, 0, z) @ My(yaw)
    def B(cx, cy, cz, sx, sy, sz, c, g=0.85, mat=MAT_PLASTIC, r=0.25):
        sc.add("box", (sx, sy, sz, r), M @ Mt(cx, cy, cz), c, g, mat=mat)
    for wx in (-5.0, 5.0):
        for wz in (-3.4, 3.4):
            sc.add("cyl", (1.8, 1.8, 1.3, 24), M @ Mt(wx, 1.8, wz) @ Mx(90), (24, 24, 26), 0.35, mat=MAT_MATTE)
            sc.add("cyl", (0.95, 0.95, 1.36, 18), M @ Mt(wx, 1.8, wz) @ Mx(90), (200, 202, 206), 0.9)
    B(0, 2.0, 0, 15.0, 1.0, 6.0, (60, 60, 64), 0.6)
    B(0, 3.4, 0, 15.6, 2.0, 7.6, col)
    B(-6.6, 2.9, 0, 2.6, 1.2, 7.8, (210, 210, 214), 0.8)
    B(6.6, 2.9, 0, 2.6, 1.2, 7.8, (210, 210, 214), 0.8)
    B(-0.8, 5.6, 0, 8.4, 2.4, 7.2, col)
    B(-0.8, 5.7, 0, 8.6, 1.9, 7.0, (40, 60, 80), 0.95, MAT_GLASS, 0.2)
    B(-0.8, 7.0, 0, 7.0, 0.5, 6.8, col)
    for sz in (-2.6, 2.6):
        B(7.75, 3.5, sz, 0.3, 0.9, 1.4, (255, 245, 210), 0.95)
        B(-7.75, 3.5, sz, 0.3, 0.9, 1.4, C("#E63946"), 0.95)


# ---------------------------------------------------------------- yard
def yard(sc):
    # ground: green baseplate, sidewalk tiles, curb, road
    box(sc, -140, -0.8, -110, 140, 0.0, 18, C("#4FA845"), 0.5, MAT_GRASS, layer=0)
    box(sc, -140, -0.8, 18, 140, PL * 0.5, 26, LGREY, 0.45, MAT_TILE, layer=0)
    box(sc, -140, -0.8, 26, 140, PL * 0.5 + 0.3, 27, (170, 170, 174), 0.45, MAT_MATTE, layer=0)
    box(sc, -140, -0.9, 27, 140, 0.1, 110, (78, 82, 90), 0.35, MAT_MATTE, layer=0)
    for i in range(-14, 15):
        box(sc, i * 10.0 - 3.0, 0.1, 47.5, i * 10.0 + 3.0, 0.16, 48.5, (236, 236, 236), 0.4, MAT_MATTE, layer=0)
    # garden path of 2x2 tiles from the step to the sidewalk
    box(sc, -4.0, -0.4, -12.0, 4.0, PL * 0.5, 18.0, C("#D9CCAE"), 0.55, MAT_TILE, layer=0)
    # houses
    house(sc, 0, -16.0)
    house(sc, -62, -20.0, wall_c=C("#BFD5E8"), roof_c=C("#3B4E6B"), door_c=C("#2E5E9E"), shutters=WHITE)
    house(sc, 62, -20.0, wall_c=C("#F1D3D0"), roof_c=C("#5A3E2E"), door_c=C("#4F6D3A"), shutters=C("#4F6D3A"))
    # front garden
    fence_1x4x2(sc, -30.0, -4.0, -4.0)
    fence_1x4x2(sc, 4.0, 30.0, -4.0)
    flowerbed(sc, -26.0, -12.0, -8.0, -7.0, [C("#FF5D8F"), C("#FFD43B"), WHITE], 2)
    flowerbed(sc, 8.0, -12.0, 26.0, -7.0, [C("#A06CD5"), C("#FF5D8F"), C("#FFD43B")], 3)
    bush(sc, -9.0, -2.0, 0.9, flowers=C("#FF5D8F"))
    bush(sc, 9.0, -2.0, 0.9, flowers=C("#FFD43B"))
    tree(sc, -24.0, 4.0, 1.0)
    tree(sc, 30.0, -32.0, 1.1)
    tree(sc, -36.0, -38.0, 0.9)
    bush(sc, -30.0, 10.0, 1.2)
    bush(sc, 26.0, 12.0, 1.1, flowers=WHITE)
    mailbox(sc, -11.0, 15.0)
    lamp(sc, -20.0, 22.0)
    lamp(sc, 24.0, 22.0)
    car(sc, 34.0, 34.0, C("#C8202A"))
    car(sc, -44.0, 40.0, C("#2E6FC8"), 180)
