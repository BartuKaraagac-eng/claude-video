"""EP004 "The Weakest Kid in School": sets, props and system-UI helpers.

Sets (own set_names): ep4_dining (the EP001 dining room + broccoli + Grandma's armchair corner buried in scarves),
ep4_room_* (Tiko's room: day / night / morning), ep4_garage. School yard = stages.SchoolShot."""
import math

import numpy as np

import kit
from kit import *  # noqa: F401,F403
from kit import SE
from r3d2 import Light, MAT_BRICK, MAT_TILE, MAT_MATTE, MAT_GLASS, MAT_EMIT
from mfig import C, Fig
from yard3 import box, window_1x4x3, WHITE
import sysui

sysui.BGR = True

# ================================================================ lights / skies
L_NIGHT = Light(key=(-0.45, 0.6, 0.6), key_col=(0.62, 0.74, 1.0), key_i=1.25,
                fill=(0.6, 0.3, 0.6), fill_col=(0.5, 0.5, 0.9), fill_i=0.55,
                rim=(0.4, 0.5, -0.7), rim_col=(0.7, 0.8, 1.0), rim_i=0.9,
                sky=(0.35, 0.4, 0.6), ground=(0.18, 0.16, 0.2), amb_i=0.7,
                env_top=(0.3, 0.36, 0.6), env_hor=(0.36, 0.38, 0.55), env_bot=(0.12, 0.12, 0.16), exposure=0.8, shadow_extent=48)
SKY_NIGHT = staticmethod(kit._grad_sky((0.04, 0.05, 0.16), (0.16, 0.14, 0.32), (0.05, 0.05, 0.1)))
L_DAYROOM = Light(key=(-0.4, 0.7, 0.55), key_col=(1.0, 0.93, 0.8), key_i=1.8,
                  fill=(0.6, 0.3, 0.6), fill_col=(0.75, 0.85, 1.0), fill_i=0.8,
                  rim=(0.3, 0.5, -0.8), rim_col=(1.0, 0.9, 0.75), rim_i=0.9,
                  sky=(0.6, 0.66, 0.8), ground=(0.32, 0.26, 0.22), amb_i=0.95,
                  env_top=(0.6, 0.7, 0.9), env_hor=(0.85, 0.8, 0.7), env_bot=(0.25, 0.2, 0.18), exposure=0.86, shadow_extent=48)
SKY_DAYROOM = staticmethod(kit._grad_sky((0.42, 0.62, 0.95), (0.95, 0.88, 0.75), (0.3, 0.3, 0.3)))

# ================================================================ extras: school kids (higher levels)
KID_A = Fig("kid_a", C("#F4A261"), C("#264653"), "flat", C("#2B1B10"), brows=C("#2B1B10"), torso_print=("tee",))
KID_B = Fig("kid_b", C("#7B2CBF"), C("#3A3A40"), "beanie", C("#E63946"), brows=C("#3A2414"), torso_print=("jacket",))
KID_C = Fig("kid_c", C("#2A9D8F"), C("#1D3557"), "flat", C("#E9C46A"), brows=C("#8A6A20"), torso_print=("tee",))

# ================================================================ props
GREEN = C("#3E9B3C")


def P_broccoli(sc, M, owner="env", s=1.0):
    sc.add("cyl", (0.28 * s, 0.22 * s, 1.1 * s, 10), M @ Mt(0, 0.55 * s, 0), (150, 200, 110), 0.6, owner=owner)
    for dx, dy, dz, r in ((0, 1.35, 0, 0.62), (0.45, 1.15, 0.1, 0.45), (-0.42, 1.18, -0.08, 0.46), (0.1, 1.2, 0.45, 0.42),
                          (-0.1, 1.15, -0.45, 0.42)):
        sc.add("sph", (), M @ Mt(dx * s, dy * s, dz * s) @ Ms(r * s), GREEN, 0.35, mat=MAT_MATTE, owner=owner)


def P_book(sc, M, owner="env", open_=0.0, col=(46, 110, 190)):
    """Homework book lying on the desk; open_ 1 = open, 0 = closed. M at the spine bottom."""
    sc.add("box", (2.4, 0.18, 3.0, 0.04), M @ Mt(1.2, 0.09, 0), col, 0.5, owner=owner)
    a = 180.0 * open_
    sc.add("box", (2.4, 0.18, 3.0, 0.04), M @ Mz(a) @ Mt(1.2, 0.27, 0), col, 0.5, owner=owner)
    sc.add("box", (2.25, 0.16, 2.85, 0.02), M @ Mt(1.2, 0.2, 0), (250, 248, 240), 0.4, owner=owner)


def P_ball(sc, M, owner="ball"):
    sc.add("sph", (), M @ Ms(0.9), C("#E63946"), 0.75, owner=owner)
    sc.add("tube", (0.92, 0.86, 0.12, 0.0, 2 * math.pi, 18), M @ Mx(90), (250, 250, 250), 0.6, owner=owner)


def P_needles(sc, M, owner="env", t=0.0, scarf=(214, 60, 80)):
    """Two knitting needles crossing over a short piece of scarf; they click (small counter-rotations)."""
    a = 8.0 * math.sin(t * 2 * math.pi * 2.2)
    for s, ang in ((-1, 28 + a), (1, -28 - a)):
        sc.add("cyl", (0.07, 0.07, 3.0, 6), M @ Mz(ang) @ Mt(0, 0.4, 0), (220, 220, 226), 0.9, owner=owner)
        sc.add("sph", (), M @ Mz(ang) @ Mt(0, 1.95, 0) @ Ms(0.16), (214, 178, 70), 0.9, owner=owner)
    sc.add("box", (1.6, 1.2, 0.18, 0.12), M @ Mt(0, -0.9, 0.05), scarf, 0.2, mat=MAT_MATTE, owner=owner)


def P_teddy(sc, M, owner="toy", eyes=0.0, col=(170, 110, 60)):
    """Teddy (toy, not a minifig). M at the feet centre, facing +z. eyes > 0: glowing blue eyes (risen shadow)."""
    sc.add("sph", (), M @ Mt(0, 1.6, 0) @ Ms(1.25, 1.45, 1.1), col, 0.3, mat=MAT_MATTE, owner=owner)        # body
    sc.add("sph", (), M @ Mt(0, 1.6, 0.85) @ Ms(0.75, 0.9, 0.35), (230, 190, 140), 0.3, mat=MAT_MATTE, owner=owner)
    sc.add("sph", (), M @ Mt(0, 3.55, 0) @ Ms(1.0), col, 0.3, mat=MAT_MATTE, owner=owner)                    # head
    sc.add("sph", (), M @ Mt(0, 3.3, 0.85) @ Ms(0.45, 0.35, 0.3), (230, 190, 140), 0.3, mat=MAT_MATTE, owner=owner)
    for s in (-1, 1):
        sc.add("sph", (), M @ Mt(0.75 * s, 4.35, 0) @ Ms(0.4, 0.4, 0.22), col, 0.3, mat=MAT_MATTE, owner=owner)  # ears
        sc.add("sph", (), M @ Mt(0.75 * s, 0.45, 0.2) @ Ms(0.5, 0.45, 0.65), col, 0.3, mat=MAT_MATTE, owner=owner)  # feet
        sc.add("sph", (), M @ Mt(1.25 * s, 2.0, 0.1) @ Ms(0.42, 0.75, 0.42), col, 0.3, mat=MAT_MATTE, owner=owner)  # arms
        _eye(sc, M @ Mt(0.36 * s, 3.75, 0.88), eyes, owner)


def _eye(sc, M, eyes, owner):
    if eyes > 0:
        sc.add("sph", (), M @ Ms(0.2), (int(120 + 200 * eyes), int(260 + 260 * eyes), int(420 + 200 * eyes)), 0.3, mat=MAT_EMIT,
               shadow=False, owner=owner)
    else:
        sc.add("sph", (), M @ Ms(0.14), (24, 22, 26), 0.9, owner=owner)


def P_dino(sc, M, owner="toy", eyes=0.0, col=C("#43AA8B")):
    """Brick-built dinosaur toy. M at the feet centre, facing +z."""
    def B(x0, y0, z0, x1, y1, z1, c=col):
        sc.add("box", (x1 - x0, y1 - y0, z1 - z0, 0.12), M @ Mt((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), c, 0.6, owner=owner)
    B(-0.9, 1.3, -1.8, 0.9, 3.3, 1.2)                       # body
    B(-0.7, 3.0, 0.6, 0.7, 5.0, 1.6)                        # neck
    B(-0.8, 4.6, 0.8, 0.8, 5.8, 3.0)                        # head
    B(-0.75, 4.3, 1.6, 0.75, 4.7, 2.9, (240, 240, 230))     # jaw / teeth line
    B(-0.5, 1.6, -3.6, 0.5, 2.6, -1.8)                      # tail
    B(-0.3, 1.9, -4.8, 0.3, 2.5, -3.6)
    for s in (-1, 1):
        B(0.45 * s - 0.35, 0.0, -0.9, 0.45 * s + 0.35, 1.4, 0.1)     # legs
        B(0.9 * s - 0.15, 2.4, 0.8, 0.9 * s + 0.15, 2.8, 1.5)        # tiny arms
        _eye(sc, M @ Mt(0.82 * s, 5.35, 2.3), eyes, owner)
    for k in range(4):                                       # back spikes
        B(-0.15, 3.3, -1.4 + 0.7 * k, 0.15, 3.8, -1.0 + 0.7 * k, C("#F9C74F"))


def P_robot(sc, M, owner="toy", eyes=0.0, col=(170, 176, 190)):
    def B(x0, y0, z0, x1, y1, z1, c=col):
        sc.add("box", (x1 - x0, y1 - y0, z1 - z0, 0.1), M @ Mt((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), c, 0.8, owner=owner)
    for s in (-1, 1):
        B(0.55 * s - 0.4, 0.0, -0.5, 0.55 * s + 0.4, 1.8, 0.6)                 # legs
        B(1.4 * s - 0.3, 2.0, -0.3, 1.4 * s + 0.3, 3.8, 0.3)                   # arms
        _eye(sc, M @ Mt(0.42 * s, 5.0, 0.86), eyes, owner)
    B(-1.1, 1.8, -0.7, 1.1, 4.0, 0.8, C("#E63946"))                             # chest
    B(-0.9, 4.1, -0.7, 0.9, 5.7, 0.8)                                           # head
    sc.add("cyl", (0.06, 0.06, 0.8, 6), M @ Mt(0, 6.1, 0), (60, 60, 66), 0.7, owner=owner)
    sc.add("sph", (), M @ Mt(0, 6.55, 0) @ Ms(0.22), C("#F9C74F"), 0.6, owner=owner)


TOYS = {"teddy": P_teddy, "dino": P_dino, "robot": P_robot}

# ================================================================ Tiko's room
ROOM = dict(x0=-26.0, x1=26.0, z0=-18.0, z1=14.0, h=26.0)
DOOR_Z = (-4.0, 4.0)
DOOR_H = 14.4
HALL_X0 = -52.0
WALLPAPER = (92, 128, 140)               # his room: teal-grey wallpaper (hers in EP003 was night-blue)
WOOD = (150, 100, 64)
WOOD_D = (108, 70, 46)
BED = dict(x0=6.0, x1=22.0, z0=-17.0, z1=-7.0, top=5.2)
DESK = dict(x0=-23.0, x1=-11.0, z0=-17.4, z1=-12.0, top=7.0)
TOYBOX = dict(x0=-21.0, x1=-13.0, z0=5.0, z1=10.0, h=4.6)
RUG = (2.0, 2.0)                         # rug centre (x, z)
GMA_DOOR_X = HALL_X0 + 0.8               # Grandma's door across the hall


def room(sc, mode="night"):
    R = ROOM
    box(sc, HALL_X0, -0.8, R["z0"] - 1, R["x1"] + 1, 0.0, R["z1"] + 30, (140, 100, 70), 0.45, MAT_TILE, layer=0)
    box(sc, R["x0"], 0.0, R["z0"] - 0.8, R["x1"], R["h"], R["z0"], WALLPAPER, 0.3, MAT_BRICK, step=8.0)
    box(sc, R["x1"], 0.0, R["z0"], R["x1"] + 0.8, R["h"], R["z1"], WALLPAPER, 0.3, MAT_BRICK, step=8.0)
    box(sc, R["x0"] - 0.8, 0.0, R["z0"], R["x0"], R["h"], DOOR_Z[0], WALLPAPER, 0.3, MAT_BRICK, step=8.0)
    box(sc, R["x0"] - 0.8, DOOR_H, DOOR_Z[0], R["x0"], R["h"], DOOR_Z[1], WALLPAPER, 0.3, MAT_BRICK, step=8.0)
    box(sc, R["x0"] - 1.0, 0.0, DOOR_Z[0] - 0.6, R["x0"] + 0.2, DOOR_H + 0.6, DOOR_Z[0], WHITE, 0.6)
    box(sc, R["x0"] - 1.0, DOOR_H, DOOR_Z[0] - 0.6, R["x0"] + 0.2, DOOR_H + 0.6, DOOR_Z[1] + 0.6, WHITE, 0.6)
    box(sc, R["x0"], 0.0, R["z0"], R["x1"], 1.2, R["z0"] + 0.3, WHITE, 0.6)
    box(sc, R["x0"] - 8.4, 0.2, DOOR_Z[0] - 0.9, R["x0"] - 0.8, DOOR_H - 0.2, DOOR_Z[0] - 0.4, (236, 232, 222), 0.55)  # open door leaf
    # hall: far wall with Grandma's (closed) door; the blue light under it is an overlay/prop (penalty shots)
    box(sc, HALL_X0, 0.0, -20.0, HALL_X0 + 0.8, R["h"], 24.0, (150, 128, 110), 0.3, MAT_BRICK, step=8.0)
    box(sc, HALL_X0 + 0.8, 0.0, -3.4, HALL_X0 + 1.3, DOOR_H - 0.4, 3.4, (196, 160, 120), 0.55)
    box(sc, HALL_X0 + 0.8, DOOR_H - 0.4, -4.0, HALL_X0 + 1.4, DOOR_H + 0.2, 4.0, WHITE, 0.6)
    sc.add("sph", (), Mt(HALL_X0 + 1.6, 6.8, 2.4) @ Ms(0.35), (214, 178, 70), 0.9)
    box(sc, HALL_X0, 0.0, -12.0, R["x0"] - 0.8, R["h"], -11.2, (150, 128, 110), 0.3, MAT_BRICK, step=8.0)
    sc.add("box", (R["x1"] - HALL_X0 + 2, 0.8, R["z1"] - R["z0"] + 2, 0.1), Mt((R["x1"] + HALL_X0) / 2, R["h"] + 0.4, (R["z0"] + R["z1"]) / 2),
           (70, 80, 96) if mode != "day" else (226, 226, 220), 0.3, shadow=False)
    # window on the back wall, posters (own shapes, no logos)
    wx = -3.0
    window_1x4x3(sc, wx, 11.0, R["z0"], WHITE, glass=(40, 60, 120) if mode == "night" else (168, 206, 236))
    for sx in (-1, 1):
        sc.add("box", (1.8, 11.0, 0.6, 0.3), Mt(wx + sx * 5.2, 13.6, R["z0"] + 1.0), (196, 52, 52), 0.35)
    sc.add("cyl", (0.2, 0.2, 13.6, 10), Mt(wx, 19.4, R["z0"] + 1.2) @ Mz(90), (60, 50, 44), 0.7)
    zf = R["z0"] + 0.42
    fr = sc.add("box", (5.6, 7.4, 0.4, 0.1), Mt(12.5, 15.4, R["z0"] + 0.2), (30, 34, 44), 0.6)       # rocket poster
    def pr(pts, col, cx=12.5, cy=15.4, f=fr):
        sc.decal([(cx + x, cy + y, zf) for x, y in pts], col, f, 0.4, owner="env")
    pr([(-2.6, -3.5), (2.6, -3.5), (2.6, 3.5), (-2.6, 3.5)], (40, 52, 110))
    pr([(0, 2.8), (0.8, 1.4), (0.8, -1.2), (-0.8, -1.2), (-0.8, 1.4)], (236, 236, 240))
    pr([(0.8, -1.2), (1.6, -2.2), (0.8, -0.4)], (230, 60, 60))
    pr([(-0.8, -1.2), (-1.6, -2.2), (-0.8, -0.4)], (230, 60, 60))
    pr([(-0.5, -1.2), (0.5, -1.2), (0, -2.6)], (250, 190, 40))
    fr2 = sc.add("box", (4.4, 4.4, 0.4, 0.1), Mt(20.0, 16.6, R["z0"] + 0.2), (230, 230, 226), 0.6)     # star poster
    pr([(-2.0, -2.0), (2.0, -2.0), (2.0, 2.0), (-2.0, 2.0)], (250, 200, 40), 20.0, 16.6, fr2)
    pr([(1.4 * math.sin(k * math.pi / 5) * (1 if k % 2 == 0 else 0.45), 1.4 * math.cos(k * math.pi / 5) * (1 if k % 2 == 0 else 0.45))
        for k in range(10)], (230, 60, 60), 20.0, 16.6, fr2)
    # bed (red / white: his colours)
    B = BED
    box(sc, B["x0"], 0.0, B["z0"], B["x1"], 2.6, B["z1"], WOOD, 0.55)
    box(sc, B["x0"] + 0.3, 2.6, B["z0"] + 0.3, B["x1"] - 0.3, 4.2, B["z1"] - 0.3, (240, 236, 228), 0.35, MAT_MATTE)
    box(sc, B["x1"] - 0.2, 0.0, B["z0"], B["x1"] + 1.0, 10.0, B["z1"], WOOD_D, 0.6)
    box(sc, B["x0"] + 0.1, 4.2, B["z0"] + 0.5, 17.4, 5.6, B["z1"] - 0.5, (200, 40, 48), 0.35, MAT_MATTE, r=0.6)      # duvet
    box(sc, 7.4, 5.4, B["z0"] + 0.5, 9.0, 5.9, B["z1"] - 0.5, (250, 250, 250), 0.35, MAT_MATTE, r=0.3)               # white stripe
    box(sc, 17.8, 4.2, -15.6, 21.4, 5.0, -8.4, (250, 248, 244), 0.3, MAT_MATTE, r=0.3)                                 # pillow
    # desk + chair + lamp
    D = DESK
    box(sc, D["x0"], D["top"] - 0.6, D["z0"], D["x1"], D["top"], D["z1"], WOOD, 0.65)
    for lx in (D["x0"] + 0.5, D["x1"] - 0.5):
        for lz in (D["z0"] + 0.5, D["z1"] - 0.5):
            sc.add("box", (0.7, D["top"] - 0.6, 0.7, 0.1), Mt(lx, (D["top"] - 0.6) / 2, lz), WOOD_D, 0.55)
    sc.add("cyl", (1.0, 1.0, 0.3, 16), Mt(-21.0, D["top"] + 0.15, -16.0), (40, 40, 44), 0.6)
    sc.add("cyl", (0.15, 0.15, 3.4, 8), Mt(-21.0, D["top"] + 1.8, -16.0), (40, 40, 44), 0.6)
    lamp_col = (420, 330, 200) if mode != "day" else (250, 230, 190)
    sc.add("cyl", (0.6, 1.3, 1.4, 16), Mt(-20.0, D["top"] + 3.6, -15.4) @ Mx(-30), lamp_col, 0.5,
           mat=MAT_EMIT if mode != "day" else 0, shadow=False)
    box(sc, -19.0, 0.0, -11.2, -15.0, 4.4, -8.2, (46, 110, 190), 0.6)          # stool
    # toy box (open lid leaning against the wall)
    T = TOYBOX
    box(sc, T["x0"], 0.0, T["z0"], T["x1"], T["h"], T["z0"] + 0.5, (230, 170, 40), 0.6)
    box(sc, T["x0"], 0.0, T["z1"] - 0.5, T["x1"], T["h"], T["z1"], (230, 170, 40), 0.6)
    box(sc, T["x0"], 0.0, T["z0"], T["x0"] + 0.5, T["h"], T["z1"], (230, 170, 40), 0.6)
    box(sc, T["x1"] - 0.5, 0.0, T["z0"], T["x1"], T["h"], T["z1"], (230, 170, 40), 0.6)
    box(sc, T["x0"] + 0.5, 0.0, T["z0"] + 0.5, T["x1"] - 0.5, 0.6, T["z1"] - 0.5, (120, 80, 30), 0.6)
    box(sc, T["x0"], T["h"], T["z0"] - 0.3, T["x1"], T["h"] + 4.6, T["z0"] + 0.2, (214, 150, 30), 0.6)               # lid, open
    # rug
    sc.add("cyl", (8.5, 8.5, 0.15, 40), Mt(RUG[0], 0.08, RUG[1]) @ Ms(1.0, 1.0, 0.72), (60, 96, 170), 0.2, mat=MAT_MATTE, layer=0)
    # shelf on the right wall with a few books
    box(sc, 24.4, 13.0, -2.0, 26.0, 13.6, 10.0, WOOD, 0.6)
    for k in range(7):
        h = 2.6 + 0.6 * ((k * 5) % 3)
        box(sc, 24.6, 13.6, -1.6 + 1.5 * k, 25.9, 13.6 + h, -0.5 + 1.5 * k, [C("#E76F51"), C("#2A9D8F"), C("#E9C46A"), C("#8E7DBE")][k % 4], 0.6)


def room_day(sc):
    room(sc, "day")


def room_night(sc):
    room(sc, "night")


# ---------------------------------------------------------------- the penalty: a mountain of toys
_MTN = []
MTN_C = np.array([3.0, 0.0, -2.0])
MTN_R, MTN_H = 17.0, 19.0
MTN_COLS = [C("#E63946"), C("#2A9D8F"), C("#FFD43B"), C("#457B9D"), C("#F4A261"), (240, 240, 236), C("#8E7DBE"), C("#43AA8B")]


def _mtn_items():
    if not _MTN:
        rng = np.random.default_rng(44)
        items = []
        for _ in range(420):
            a = rng.uniform(0, 2 * math.pi)
            r = MTN_R * math.sqrt(rng.uniform(0.0, 1.0))
            x, z = MTN_C[0] + r * math.cos(a), MTN_C[2] + r * math.sin(a) * 0.8
            y = MTN_H * max(0.0, 1.0 - r / MTN_R) ** 1.15 + rng.uniform(-0.3, 0.6)
            kind = rng.choice(["brick", "brick", "brick", "ball", "car", "block"])
            items.append((kind, x, y, z, rng.uniform(0, 360), rng.uniform(-30, 30), MTN_COLS[rng.integers(len(MTN_COLS))],
                          rng.uniform(0.8, 1.5)))
        _MTN.extend(items)
    return _MTN


def toy_mountain(sc, level=1.0, owner="mtn"):
    """The pile filling his room. level 1 = full, 0 = sunk into the floor (the shadow swallows it)."""
    if level <= 0.01:
        return
    drop = (1.0 - level) * (MTN_H + 3.0)
    core = Mt(MTN_C[0], -drop, MTN_C[2]) @ Ms(1.0, 1.0, 0.8)
    sc.add("cyl", (MTN_R * 0.92, 0.8, MTN_H * 0.97, 30), core @ Mt(0, MTN_H * 0.97 / 2, 0), (120, 110, 130), 0.4, mat=MAT_MATTE, owner=owner)
    for kind, x, y, z, yaw, tilt, col, s in _mtn_items():
        yy = y - drop
        if yy < -2.0:
            continue
        M = Mt(x, yy, z) @ My(yaw) @ Mx(tilt) @ Ms(s)
        if kind == "brick":
            sc.add("box", (2.4, 1.2, 1.2, 0.1), M, col, 0.8, owner=owner)
            for sx in (-0.6, 0.6):
                sc.add("cyl", (0.36, 0.36, 0.3, 10), M @ Mt(sx, 0.75, 0), col, 0.8, owner=owner)
        elif kind == "block":
            sc.add("box", (1.6, 1.6, 1.6, 0.1), M, col, 0.7, owner=owner)
        elif kind == "ball":
            sc.add("sph", (), M @ Ms(0.9), col, 0.7, owner=owner)
        else:
            sc.add("box", (2.2, 0.8, 1.2, 0.2), M, col, 0.8, owner=owner)
            for sx in (-0.7, 0.7):
                for sz in (-0.62, 0.62):
                    sc.add("cyl", (0.35, 0.35, 0.2, 10), M @ Mt(sx, -0.3, sz) @ Mx(90), (30, 30, 34), 0.6, owner=owner)


def shadow_pool(sc, c, r, amt, t, owner="shadow"):
    """Purple shadow spreading on the floor + rising wisps (the 'Arise' effect)."""
    if amt <= 0.01:
        return
    sc.add("cyl", (r * amt, r * amt, 0.06, 36), Mt(c[0], 0.2, c[2]), (34, 12, 66), 0.2, mat=MAT_EMIT, shadow=False, owner=owner)
    sc.add("cyl", (r * amt * 0.7, r * amt * 0.7, 0.07, 30), Mt(c[0], 0.23, c[2]), (62, 22, 120), 0.2, mat=MAT_EMIT, shadow=False, owner=owner)
    rng = np.random.default_rng(9)
    for k in range(int(40 * amt)):
        a, rr, ph, sp = rng.uniform(0, 6.283), rng.uniform(0.1, 1.0) * r * amt, rng.uniform(0, 1), rng.uniform(0.6, 1.2)
        u = (t * 0.45 * sp + ph) % 1.0
        y = 0.3 + u * 9.0
        s = 0.28 * (1 - u) + 0.06
        sc.add("sph", (), Mt(c[0] + rr * math.cos(a), y, c[2] + rr * math.sin(a)) @ Ms(s), (int(160 * (1 - u) + 60), 60, int(320 * (1 - u) + 80)),
               0.2, mat=MAT_EMIT, shadow=False, owner=owner)


# ================================================================ dining room additions (ep4_dining)
ARMCHAIR = np.array([8.6, 0.0, 15.0])          # Grandma's armchair corner at the front of the room, facing -x


def P_armchair(sc, M, owner="env", col=(120, 60, 110)):
    sc.add("box", (5.0, 2.8, 5.0, 0.4), M @ Mt(0, 1.4, 0), col, 0.35, mat=MAT_MATTE, owner=owner)        # seat block
    sc.add("box", (1.2, 6.8, 5.0, 0.5), M @ Mt(2.1, 3.4, 0), col, 0.35, mat=MAT_MATTE, owner=owner)      # backrest (+x)
    for s in (-1, 1):
        sc.add("box", (5.0, 1.6, 1.0, 0.4), M @ Mt(0, 3.4, 2.4 * s), col, 0.35, mat=MAT_MATTE, owner=owner)   # arms
    sc.add("box", (3.8, 0.6, 3.9, 0.3), M @ Mt(-0.5, 3.0, 0), (150, 80, 136), 0.3, mat=MAT_MATTE, owner=owner)  # cushion


SCARF_COLS = [C("#E63946"), C("#F4A261"), C("#2A9D8F"), C("#8E7DBE"), C("#E9C46A"), C("#F28482"), (240, 240, 236), C("#457B9D")]


def scarf_mountain(sc):
    """Dozens of knitted scarves heaped around the armchair (clue: far more than one person could ever knit)."""
    rng = np.random.default_rng(12)
    cx, cz = ARMCHAIR[0], ARMCHAIR[2]
    for k in range(70):
        a = rng.uniform(-math.pi * 0.95, math.pi * 0.95)
        r = rng.uniform(3.6, 9.0)
        x, z = cx + r * math.cos(a) * 0.8, cz + r * math.sin(a)
        if abs(x - cx) < 3.2 and abs(z - cz) < 3.2:
            continue
        h = max(0.3, 6.0 * (1 - (r - 3.6) / 5.6) + rng.uniform(-0.6, 0.8))
        col = SCARF_COLS[k % len(SCARF_COLS)]
        M = Mt(x, h * rng.uniform(0.2, 1.0), z) @ My(rng.uniform(0, 360)) @ Mx(rng.uniform(-35, 35)) @ Mz(rng.uniform(-25, 25))
        sc.add("box", (rng.uniform(4, 7), 0.5, 1.3, 0.25), M, col, 0.2, mat=MAT_MATTE)
        sc.add("box", (0.4, 0.55, 1.35, 0.1), M @ Mt(rng.uniform(-1.5, 1.5), 0, 0), (250, 250, 250), 0.2, mat=MAT_MATTE)
    # a basket of yarn balls + a tall standing lamp
    sc.add("cyl", (1.6, 1.3, 1.8, 18), Mt(cx - 4.4, 0.9, cz + 4.6), (170, 120, 70), 0.6)
    for k, col in enumerate((C("#E63946"), C("#2A9D8F"), C("#E9C46A"))):
        sc.add("sph", (), Mt(cx - 4.4 + 0.6 * math.cos(k * 2.1), 2.1, cz + 4.6 + 0.6 * math.sin(k * 2.1)) @ Ms(0.75), col, 0.2, mat=MAT_MATTE)
    sc.add("cyl", (0.18, 0.18, 13.0, 8), Mt(cx + 1.5, 6.5, cz + 5.5), (60, 50, 44), 0.6)
    sc.add("cyl", (1.6, 2.4, 2.6, 18), Mt(cx + 1.5, 13.8, cz + 5.5), (420, 330, 210), 0.5, mat=MAT_EMIT, shadow=False)


BOWL = (-2.5, 1.8)                            # broccoli bowl: front-left corner of the table, out of Tiko's sight line


def dining(sc):
    SE.dining(sc)
    del sc.prims[-5:]
    top = SE.TABLE["top"] + 0.05                 # kit.table_setting, but jug + mug on the back half (out of the 3/4 shots)
    kit.P_plate2(sc, Mt(0.0, top, -1.7), rim=(46, 110, 190))
    kit.P_fork(sc, Mt(-1.7, top, -1.7))
    kit.P_knife(sc, Mt(1.7, top, -1.7))
    kit.P_spoon2(sc, Mt(2.15, top, -1.7))
    kit.P_jug(sc, Mt(2.6, top, 2.2) @ My(-120))
    kit.P_mug2(sc, Mt(2.9, top, 2.6) @ My(100), col=(250, 196, 40))
    bx, bz = BOWL
    sc.add("cyl", (1.5, 1.1, 1.0, 20), Mt(bx, SE.TABLE["top"] + 0.5, bz), (240, 240, 236), 0.8)     # broccoli bowl
    for k in range(5):
        P_broccoli(sc, Mt(bx + 0.55 * math.cos(k * 1.26), SE.TABLE["top"] + 0.6, bz + 0.55 * math.sin(k * 1.26)) @ My(k * 70), s=0.7)
    P_armchair(sc, Mt(*ARMCHAIR))
    scarf_mountain(sc)


# ================================================================ garage (the closing gag)
GAR = dict(x0=-18.0, x1=18.0, z0=-44.0, z1=0.0, h=20.0, door_h=16.0)


def garage(sc):
    G_ = GAR
    box(sc, -120, -0.8, -60, 120, 0.0, 80, (150, 150, 154), 0.5, MAT_TILE, layer=0, step=12.0)          # driveway / ground
    box(sc, -120, -0.8, 20, 120, 0.05, 80, C("#4FA845"), 0.5, layer=0)                                     # lawn in front
    box(sc, G_["x0"] - 1.0, 0.0, G_["z0"], G_["x0"], G_["h"], G_["z1"], (226, 214, 190), 0.4, MAT_BRICK, step=8.0)
    box(sc, G_["x1"], 0.0, G_["z0"], G_["x1"] + 1.0, G_["h"], G_["z1"], (226, 214, 190), 0.4, MAT_BRICK, step=8.0)
    box(sc, G_["x0"], 0.0, G_["z0"] - 1.0, G_["x1"], G_["h"], G_["z0"], (200, 196, 186), 0.4, MAT_BRICK, step=8.0)
    box(sc, G_["x0"] - 1.0, G_["door_h"], G_["z1"] - 1.0, G_["x1"] + 1.0, G_["h"], G_["z1"], (226, 214, 190), 0.4, MAT_BRICK, step=8.0)
    box(sc, G_["x0"] - 2.0, G_["h"], G_["z0"] - 2.0, G_["x1"] + 2.0, G_["h"] + 1.2, G_["z1"] + 1.0, (120, 70, 60), 0.5)    # roof edge
    box(sc, G_["x0"] - 26, 0.0, G_["z0"], G_["x0"] - 1.0, 28.0, G_["z1"] - 2.0, (214, 196, 170), 0.4, MAT_BRICK, step=8.0)  # house beside
    window_1x4x3(sc, G_["x0"] - 13, 9.0, G_["z1"] - 2.0, WHITE)
    for x in (G_["x0"] + 2.5, G_["x1"] - 2.5):                                                          # shelves
        box(sc, x - 1.5, 0.0, G_["z0"] + 1.0, x + 1.5, 15.0, G_["z0"] + 4.0, (90, 90, 96), 0.6)
    sc.add("sph", (), Mt(0, G_["h"] - 1.0, -20) @ Ms(1.0, 0.4, 1.0), (520, 500, 440), 0.3, mat=MAT_EMIT, shadow=False)    # ceiling light
    rng = np.random.default_rng(8)
    cols = [(120, 120, 126), C("#E63946"), C("#457B9D"), (170, 120, 70), C("#F4A261"), (60, 60, 66), C("#2A9D8F"), (236, 230, 214)]
    for k in range(260):                                                                                # the junk mountain
        a = rng.uniform(0, 2 * math.pi)
        r = 16.0 * math.sqrt(rng.uniform(0, 1))
        x, z = r * math.cos(a), -24.0 + r * math.sin(a) * 1.1
        if not (G_["x0"] + 1 < x < G_["x1"] - 1 and G_["z0"] + 1 < z < G_["z1"] - 4):
            continue
        y = 15.5 * max(0.0, 1 - r / 16.0) ** 1.1 + rng.uniform(-0.3, 0.5)
        M = Mt(x, y, z) @ My(rng.uniform(0, 360)) @ Mx(rng.uniform(-30, 30))
        kind = k % 5
        col = cols[rng.integers(len(cols))]
        if kind == 0:
            sc.add("box", (rng.uniform(2, 4), rng.uniform(1.5, 3), rng.uniform(2, 3), 0.1), M, (196, 156, 100), 0.5, mat=MAT_MATTE)   # boxes
        elif kind == 1:
            sc.add("tube", (1.4, 0.9, 0.9, 0.0, 2 * math.pi, 16), M @ Mx(90), (40, 40, 44), 0.5)                                    # tyres
        elif kind == 2:
            sc.add("cyl", (0.8, 0.8, 2.2, 14), M, col, 0.7)                                                                          # paint tins
        elif kind == 3:
            sc.add("cyl", (0.12, 0.12, 6.0, 6), M @ Mz(70), (150, 110, 70), 0.6)                                                     # rakes, brooms
        else:
            sc.add("box", (3.0, 0.6, 1.8, 0.1), M, col, 0.6)
    sc.add("cyl", (1.3, 1.3, 0.3, 18), Mt(-6, 13.6, -20) @ Mx(80), (30, 30, 34), 0.6)                   # a bike wheel on top
    sc.add("tube", (1.6, 1.4, 0.2, 0.0, 2 * math.pi, 18), Mt(-6, 13.6, -20) @ Mx(-10), (40, 40, 44), 0.6)


def garage_door(sc, open_=0.0, owner="door"):
    G_ = GAR
    h = G_["door_h"] * (1 - open_)
    if h < 0.2:
        return
    y0 = G_["door_h"] - h
    sc.add("box", (G_["x1"] - G_["x0"], h, 0.4, 0.05), Mt(0, y0 + h / 2, G_["z1"] - 0.4), (236, 236, 232), 0.5, owner=owner)
    for k in range(int(h // 2.0)):
        sc.add("box", (G_["x1"] - G_["x0"] - 0.4, 0.12, 0.1, 0.02), Mt(0, y0 + 1.0 + 2.0 * k, G_["z1"] - 0.15), (200, 200, 196), 0.5, owner=owner)


# ================================================================ UI helpers (2D, after the render)
def ui_badge(img, cam, head, level, gold=False, alpha=1.0):
    return sysui.badge(img, cam, head, level, gold=gold, alpha=alpha)


def red_grade(img, amt):
    """Penalty light: push the frame towards a red alarm grade."""
    if amt <= 0:
        return img
    f = img.astype(np.float32)
    lum = f.mean(axis=2, keepdims=True)
    red = np.concatenate([lum * 0.42, lum * 0.42, lum * 1.25 + 30], axis=2)   # frames are BGR
    return np.clip(f * (1 - amt) + red * amt, 0, 255).astype(np.uint8)


def flash(img, amt, col=(255, 255, 255)):
    if amt <= 0:
        return img
    return np.clip(img.astype(np.float32) * (1 - amt) + np.array(col, np.float32) * amt, 0, 255).astype(np.uint8)


def menacing(img, x, y, t, alpha, size=150, col=(150, 60, 220)):
    """Manga 'menace' katakana (ゴゴゴ) in a diagonal column starting at screen (x, y). IPAGothic (system font, as EP003):
    the project fonts have no kana."""
    from PIL import Image, ImageDraw, ImageFont
    if alpha <= 0:
        return img
    im = Image.fromarray(img)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    font = ImageFont.truetype("/usr/share/fonts/truetype/fonts-japanese-gothic.ttf", size)
    for k in range(3):
        jx, jy = 4 * math.sin(t * 40 + k * 2), 4 * math.cos(t * 37 + k)
        d.text((x + 0.33 * size * k + jx, y + 1.13 * size * k + jy), "ゴ", font=font, fill=col + (int(255 * alpha),), stroke_width=9,
               stroke_fill=(20, 0, 30, int(255 * alpha)))
    return np.asarray(Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB"))
