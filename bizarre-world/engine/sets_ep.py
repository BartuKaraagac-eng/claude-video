"""Episode 001 sets in true minifig scale (stud 2.0, brick 2.4, plate 0.8, minifig ~9.3 tall).

Every set exposes OBSTACLES: footprints (x0, z0, x1, z1) that figures must never enter (walls, furniture,
cars ...) and, for rooms, the camera volume. Used by qc_blocking.py."""
import math
import numpy as np
from core import Mt, My, Mx, Mz, Ms, MAT_PLASTIC, MAT_MATTE, MAT_GLASS
from r3d2 import MAT_BRICK, MAT_STUDS, MAT_TILE, MAT_GRASS
from mfig import C
import yard3
import veg
from yard3 import box, window_1x4x3, door_1x4x6, fence_1x4x2, bush, tree, lamp, flower, BR, PL, WHITE, LGREY, DGREY

# ---------------------------------------------------------------- pixel font for printed signs (decals)
GLYPHS = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],  # EP007
    "V": ["10001", "10001", "10001", "10001", "01010", "01010", "00100"],  # EP007
    " ": ["00000"] * 7,
}


def print_text(sc, parent, origin, right, up, text, px, col, gloss=0.6):
    """Decal text on a flat face: origin = bottom-left (3D), right/up = unit vectors in the face plane."""
    o, r, u = np.asarray(origin, float), np.asarray(right, float), np.asarray(up, float)
    x = 0
    for ch in text:
        g = GLYPHS[ch]
        for row in range(7):
            for c in range(5):
                if g[row][c] == "1":
                    p0 = o + r * ((x + c) * px) + u * ((6 - row) * px)
                    q = 0.06 * px
                    pts = [p0 + r * q + u * q, p0 + r * (px - q) + u * q, p0 + r * (px - q) + u * (px - q), p0 + r * q + u * (px - q)]
                    sc.decal(pts, col, parent, gloss, owner="env")
        x += 6


def text_width(text, px):
    return (len(text) * 6 - 1) * px


# ================================================================ YARD (existing set, reused)
def yard(sc):
    yard3.yard(sc)
    # V3: real lawn detail - grass tufts, daisies, clover (never on the path, the flower beds or where anyone stands/walks)
    avoid = YARD_OBST + [(-4.6, -12.6, 4.6, 18.0), (-26.0, -12.0, -8.0, -7.0), (8.0, -12.0, 26.0, -7.0), (-13.0, 13.0, -9.0, 17.0)]
    trod = veg.trodden("yard", extra=[(-6.29, 13.57)])                       # + the ball's resting spot before the kick
    veg.lawn_detail(sc, [(-36.0, -3.4, -4.6, 17.6), (4.6, -3.4, 36.0, 17.6)], 0.45, 101, avoid, trod)
    veg.lawn_detail(sc, [(-30.0, -12.0, -4.6, -4.6), (4.6, -12.0, 30.0, -4.6)], 0.2, 102, avoid, trod)
    veg.lawn_detail(sc, [(-70.0, -3.4, -36.0, 17.6), (36.0, -3.4, 70.0, 17.6)], 0.08, 103, avoid, trod)


YARD_FLOOR = {"lawn": 0.0, "path": PL * 0.5}
YARD_OBST = [(-30, -4.4, -4, -3.6), (4, -4.4, 30, -3.6),            # fence (gap for the path x -4..4)
             (-11.5, -4.5, -6.5, 0.5), (6.5, -4.5, 11.5, 0.5),      # bushes by the fence
             (-26, 2, -22, 6), (-32, 8, -28, 12), (24, 10, 28, 14),  # tree, bushes
             (-24, -16, 24, -12.5)]                                 # house front


# ================================================================ DINING ROOM
ROOM = dict(x0=-15.0, x1=15.0, z0=-14.0, z1=27.0, h=28.8)
TABLE = dict(x0=-3.6, x1=3.6, z0=-3.2, z1=3.2, top=5.6)
SEAT_Y = 2.35                      # chair seat top (V5: was 3.2 - seated thighs went into the table top)
SIT_BASE_Y = SEAT_Y - 1.55         # build(..., y=...) for a seated minifig on these chairs (V5: sits ON the seat, was 0.2 inside)
CHAIR_DAD = (-5.68, 0.0)            # seat centre; Dad faces +x
CHAIR_GMA = (5.68, 0.0)             # Grandma faces -x
PLATE_DAD = (-1.3, -1.6)          # back half of the table: Grandma reaches it from behind the table
PLATE_GMA = (1.7, 0.4)
SPARE_CHAIR = (1.2, -5.4)
WOOD = (150, 96, 58)
WOOD_D = (112, 70, 42)
WALL = (232, 214, 186)
WAINS = (126, 154, 132)


def _chair(sc, x, z, yaw):
    M = Mt(x, 0, z) @ My(yaw)
    # V5: deeper seat + backrest further back and lower (the sitter's back and hair bun no longer touch it)
    for lx in (-1.7, 1.2):
        for lz in (-1.2, 1.2):
            sc.add("box", (0.5, SEAT_Y - 0.8, 0.5, 0.08), M @ Mt(lx, (SEAT_Y - 0.8) / 2, lz), WOOD_D, 0.55)
    sc.add("box", (3.6, 0.8, 3.2, 0.12), M @ Mt(-0.2, SEAT_Y - 0.4, 0), WOOD, 0.6)
    sc.add("box", (0.6, 4.0, 3.2, 0.12), M @ Mt(-2.2, SEAT_Y + 2.0, 0), WOOD, 0.6)          # backrest (behind the sitter)
    sc.add("box", (0.7, 0.8, 3.4, 0.12), M @ Mt(-2.2, SEAT_Y + 4.0, 0), WOOD_D, 0.6)


def dining(sc):
    R = ROOM
    # floor: warm wooden tiles
    box(sc, R["x0"] - 1, -0.8, R["z0"] - 1, R["x1"] + 1, 0.0, R["z1"] + 1, (176, 124, 78), 0.5, MAT_TILE, layer=0)
    # walls (brick), wainscot band, skirting
    for (x0, z0, x1, z1) in ((R["x0"], R["z0"] - 0.8, R["x1"], R["z0"]), (R["x0"] - 0.8, R["z0"], R["x0"], R["z1"]),
                             (R["x1"], R["z0"], R["x1"] + 0.8, R["z1"]), (R["x0"], R["z1"], R["x1"], R["z1"] + 0.8)):
        box(sc, x0, 0.0, z0, x1, R["h"], z1, WALL, 0.35, MAT_BRICK, step=8.0)
    box(sc, R["x0"], 0.0, R["z0"], R["x1"], 3 * BR, R["z0"] + 0.25, WAINS, 0.4, MAT_BRICK, step=8.0)
    box(sc, R["x0"], 3 * BR, R["z0"], R["x1"], 3 * BR + PL, R["z0"] + 0.5, WHITE, 0.6)
    for xs in (R["x0"], R["x1"] - 0.25):
        box(sc, xs, 0.0, R["z0"], xs + 0.25, 3 * BR, R["z1"], WAINS, 0.4, MAT_BRICK, step=8.0)
        box(sc, xs - (0.25 if xs > 0 else 0), 3 * BR, R["z0"], xs + (0.25 if xs < 0 else 0.5), 3 * BR + PL, R["z1"], WHITE, 0.6)
    # ceiling (casts no shadow: the sun-like key light comes in "through" it, like an open studio set)
    sc.add("box", (R["x1"] - R["x0"] + 2, 0.8, R["z1"] - R["z0"] + 2, 0.1), Mt(0, R["h"] + 0.4, (R["z0"] + R["z1"]) / 2), (240, 232, 220), 0.3,
           shadow=False)
    # window with curtains on the back wall
    window_1x4x3(sc, -8.0, 9.6, R["z0"] + 0.0, WHITE, glass=(168, 206, 236))
    for sx in (-1, 1):
        sc.add("box", (1.6, 10.4, 0.6, 0.3), Mt(-8.0 + sx * 5.0, 12.4, R["z0"] + 1.0), (176, 46, 52), 0.35)
    sc.add("cyl", (0.2, 0.2, 13.0, 10), Mt(-8.0, 17.8, R["z0"] + 1.2) @ Mz(90), (60, 50, 44), 0.7)
    # picture on the back wall: frame + printed landscape
    fr = sc.add("box", (7.6, 5.6, 0.4, 0.1), Mt(6.5, 15.5, R["z0"] + 0.2), (196, 152, 64), 0.8)
    zf = R["z0"] + 0.42
    def pr(pts, col):
        sc.decal([(6.5 + x, 15.5 + y, zf) for x, y in pts], col, fr, 0.4, owner="env")
    pr([(-3.3, -2.3), (3.3, -2.3), (3.3, 2.3), (-3.3, 2.3)], (150, 200, 236))
    pr([(-3.3, -2.3), (3.3, -2.3), (3.3, -0.4), (1.0, 0.4), (-1.2, -0.2), (-3.3, 0.5)], (96, 168, 82))
    pr([(1.6 + 0.6 * math.cos(a), 1.2 + 0.6 * math.sin(a)) for a in np.linspace(0, 6.2, 14)], (252, 214, 70))
    # sideboard with a vase and a lamp
    box(sc, 3.0, 0.0, R["z0"], 12.0, 6.4, R["z0"] + 3.4, WOOD_D, 0.6)
    box(sc, 2.8, 6.4, R["z0"], 12.2, 7.0, R["z0"] + 3.6, WOOD, 0.65)
    for xd in (5.2, 9.8):
        box(sc, xd - 1.8, 1.0, R["z0"] + 3.4, xd + 1.8, 5.4, R["z0"] + 3.55, WOOD, 0.6)
        sc.add("sph", (), Mt(xd, 3.2, R["z0"] + 3.75) @ Ms(0.3), (214, 178, 70), 0.9)
    sc.add("cyl", (0.8, 1.1, 2.4, 18), Mt(4.6, 8.2, R["z0"] + 1.7), (60, 110, 170), 0.85)
    for k, col in enumerate((C("#FF5D8F"), C("#FFD43B"), WHITE)):
        sc.add("cyl", (0.12, 0.12, 2.0, 8), Mt(4.3 + 0.3 * k, 10.2, R["z0"] + 1.7), C("#2F8F3A"), 0.6)
        sc.add("cyl", (0.6, 0.6, 0.35, 12), Mt(4.3 + 0.3 * k, 11.3, R["z0"] + 1.7), col, 0.8)
    sc.add("cyl", (0.9, 0.9, 0.3, 16), Mt(10.4, 7.15, R["z0"] + 1.7), (60, 50, 44), 0.7)
    sc.add("cyl", (0.2, 0.2, 2.6, 8), Mt(10.4, 8.6, R["z0"] + 1.7), (196, 168, 90), 0.85)
    sc.add("cyl", (1.6, 0.9, 1.8, 18), Mt(10.4, 10.6, R["z0"] + 1.7), (246, 230, 196), 0.5, shadow=False)
    # pendant lamp over the table (no shadow: it would black out the plates)
    sc.add("cyl", (0.12, 0.12, R["h"] - 16.0, 8), Mt(0, (R["h"] + 16.0) / 2, 0), (40, 40, 44), 0.6, shadow=False)
    sc.add("cyl", (1.0, 2.8, 2.0, 24), Mt(0, 15.4, 0), (244, 200, 92), 0.7, shadow=False)
    sc.add("sph", (), Mt(0, 14.5, 0) @ Ms(0.7), (255, 248, 226), 0.95, shadow=False)
    # table
    T = TABLE
    box(sc, T["x0"], T["top"] - 0.8, T["z0"], T["x1"], T["top"], T["z1"], WOOD, 0.7)
    box(sc, T["x0"] - 0.1, T["top"] - 0.05, T["z0"] + 0.6, T["x1"] + 0.1, T["top"] + 0.05, T["z1"] - 0.6, (186, 58, 56), 0.4, MAT_MATTE)  # red runner (white plates read on it)
    for lx in (T["x0"] + 0.9, T["x1"] - 0.9):          # V5: inset 0.9 - clear of Grandma's legs when she swivels off her chair
        for lz in (T["z0"] + 0.9, T["z1"] - 0.9):
            sc.add("box", (0.8, T["top"] - 0.8, 0.8, 0.1), Mt(lx, (T["top"] - 0.8) / 2, lz), WOOD_D, 0.55)
    # chairs (Dad left, Grandma right, a spare one at the back)
    _chair(sc, CHAIR_DAD[0], CHAIR_DAD[1], 0)          # backrest towards -x: Dad sits facing +x
    _chair(sc, CHAIR_GMA[0], CHAIR_GMA[1], 180)        # Grandma faces -x
    # table setting (static): Grandma's plate (empty: no dessert for her), Dad's plate (his cake is a prop), cups, a jug
    from core import P_plate
    P_plate(sc, Mt(PLATE_GMA[0], T["top"] + 0.05, PLATE_GMA[1]))
    P_plate(sc, Mt(PLATE_DAD[0], T["top"] + 0.05, PLATE_DAD[1]))
    for (x, z) in ((-1.4, 2.3), (2.6, -2.3)):
        sc.add("cyl", (0.5, 0.42, 1.1, 16), Mt(x, T["top"] + 0.6, z), (230, 238, 244), 0.9)
    sc.add("cyl", (0.75, 0.6, 1.8, 18), Mt(0.9, T["top"] + 0.9, -2.2), (240, 120, 50), 0.85)


DINING_OBST = [(TABLE["x0"], TABLE["z0"], TABLE["x1"], TABLE["z1"], TABLE["top"]), (3.0, -14.0, 12.0, -10.6, 7.0)]
DINING_CAM_BOX = (ROOM["x0"] + 0.8, ROOM["z0"] + 0.8, ROOM["x1"] - 0.8, ROOM["z1"] - 0.8)


# ================================================================ BANK STREET
BANK = dict(x0=-24.0, x1=24.0, zf=-10.0, h=31.2)
DOOR_X = (-4.0, 4.0)
LOBBY_D = 14.0                      # depth of the hollow lobby behind the door
WALK_Y = PL * 0.5                   # sidewalk top
SIDEWALK = (-10.0, 6.4)             # z range
ROAD_Z0 = 8.0
STONE = (226, 220, 204)
STONE_D = (196, 188, 170)


def _shop(sc, x0, x1, zf, wall, awning, sign=None, sign_col=(250, 250, 248)):
    h = 9 * BR + PL
    box(sc, x0, 0.0, zf - 20, x1, h, zf, wall, 0.4, MAT_BRICK, step=8.0)
    box(sc, x0, h, zf - 20, x1, h + PL, zf + 0.6, WHITE, 0.6)
    w = x1 - x0
    # shop window + door
    box(sc, x0 + 2, 2.4, zf - 0.2, x1 - 9, 12.0, zf + 0.6, WHITE, 0.6)
    box(sc, x0 + 2.6, 3.0, zf + 0.4, x1 - 9.6, 11.4, zf + 0.7, (150, 196, 230), 0.95, MAT_GLASS, r=0.03)
    door_1x4x6(sc, x1 - 5.0, PL * 0.5, zf, col=awning)
    # striped awning (slope)
    for k in range(int(w // 2)):
        c = awning if k % 2 == 0 else (248, 248, 246)
        sc.add("box", (2.0, 0.4, 4.0, 0.08), Mt(x0 + 1 + 2 * k, 13.6, zf + 2.0) @ Mx(-18), c, 0.6)
    if sign:
        b = sc.add("box", (min(w - 4, text_width(sign, 0.42) + 2.4), 2.6, 0.5, 0.1), Mt((x0 + x1) / 2, 17.4, zf + 0.25), (40, 52, 70), 0.6)
        tw = text_width(sign, 0.42)
        print_text(sc, b, ((x0 + x1) / 2 - tw / 2, 17.4 - 3.5 * 0.42, zf + 0.51), (1, 0, 0), (0, 1, 0), sign, 0.42, sign_col)


def bank_door_panels(sc, open_amt, owner="env"):
    """The two glass door leaves (dynamic: swing outward). open_amt 0..1 (can overshoot slightly)."""
    ang = 100 * open_amt
    for side, hx in ((-1, DOOR_X[0]), (1, DOOR_X[1])):
        M = Mt(hx, WALK_Y, BANK["zf"] + 0.1) @ My(-side * ang)     # hinge on the outer edge, swings towards +z
        w = 4.0
        cx = w / 2 if side < 0 else -w / 2               # leaf extends from the hinge towards the middle
        sc.add("box", (w, 13.6, 0.5, 0.1), M @ Mt(cx, 6.8, 0), (60, 64, 70), 0.75, owner=owner)
        sc.add("box", (w - 1.0, 12.0, 0.56, 0.03), M @ Mt(cx, 7.0, 0), (140, 186, 214), 0.95, MAT_GLASS, owner=owner)
        sc.add("box", (0.3, 2.4, 0.9, 0.1), M @ Mt(cx + (1.3 if side < 0 else -1.3), 6.6, 0.3), (210, 180, 70), 0.9, owner=owner)


def bank_street(sc):
    B = BANK
    # ground: road, curb, sidewalk tiles, plaza in front of the bank
    box(sc, -160, -0.9, ROAD_Z0, 160, 0.1, 120, (78, 82, 90), 0.35, MAT_MATTE, layer=0)
    for i in range(-15, 16):
        box(sc, i * 10.0 - 3.0, 0.1, 24.5, i * 10.0 + 3.0, 0.16, 25.5, (236, 236, 236), 0.4, MAT_MATTE, layer=0)
    box(sc, -160, -0.8, SIDEWALK[1], 160, WALK_Y + 0.3, ROAD_Z0, (170, 170, 174), 0.45, MAT_MATTE, layer=0)
    box(sc, -160, -0.8, -40, 160, WALK_Y, SIDEWALK[1], LGREY, 0.45, MAT_TILE, layer=0)
    # bank: stone body built AROUND a real door opening + a hollow lobby (people can come out of it)
    DX0, DX1 = DOOR_X[0] - 1.0, DOOR_X[1] + 1.0
    box(sc, B["x0"], 0.0, B["zf"] - 30, DX0, B["h"], B["zf"], STONE, 0.4, MAT_BRICK, step=8.0)
    box(sc, DX1, 0.0, B["zf"] - 30, B["x1"], B["h"], B["zf"], STONE, 0.4, MAT_BRICK, step=8.0)
    box(sc, DX0, 15.2, B["zf"] - 30, DX1, B["h"], B["zf"], STONE, 0.4, MAT_BRICK, step=8.0)
    box(sc, DX0, 0.0, B["zf"] - 30, DX1, 15.2, B["zf"] - LOBBY_D, (58, 50, 44), 0.3, MAT_MATTE)              # lobby back wall
    box(sc, DX0, 14.4, B["zf"] - LOBBY_D, DX1, 15.2, B["zf"], (70, 62, 54), 0.3, MAT_MATTE)                   # lobby ceiling
    box(sc, B["x0"] - 0.4, 0.0, B["zf"] - 0.4, DX0, BR, B["zf"] + 0.4, STONE_D, 0.45, MAT_BRICK, step=8.0)   # plinth, gap at the door
    box(sc, DX1, 0.0, B["zf"] - 0.4, B["x1"] + 0.4, BR, B["zf"] + 0.4, STONE_D, 0.45, MAT_BRICK, step=8.0)
    box(sc, DX0 + 1.0, WALK_Y - 0.05, B["zf"] - 6.0, DX1 - 1.0, WALK_Y + 0.02, B["zf"] - 1.0, (150, 40, 44), 0.3, MAT_MATTE)  # red carpet
    box(sc, -2.6, 5.4, B["zf"] - LOBBY_D + 0.8, 2.6, 7.0, B["zf"] - LOBBY_D + 2.4, (120, 84, 50), 0.6)                     # counter
    box(sc, -2.6, 0.4, B["zf"] - LOBBY_D + 0.8, 2.6, 5.4, B["zf"] - LOBBY_D + 2.2, (96, 66, 40), 0.55)
    box(sc, B["x0"] - 1.0, B["h"], B["zf"] - 1.0, B["x1"] + 1.0, B["h"] + PL * 2, B["zf"] + 3.4, (240, 236, 224), 0.55)
    for k in range(7):
        half = 22.0 - 3.2 * k
        if half <= 0:
            break
        box(sc, -half, B["h"] + 1.6 + k * BR, B["zf"] - 1.0, half, B["h"] + 1.6 + (k + 1) * BR, B["zf"] + 2.6, STONE, 0.45, MAT_BRICK, step=8.0)
    # columns with bases and capitals (in front of the facade, on the plaza)
    for cx in (-18.0, -11.0, 11.0, 18.0):
        sc.add("cyl", (1.6, 1.6, 0.8, 24), Mt(cx, 0.4 + WALK_Y, B["zf"] + 2.6), (240, 236, 226), 0.6)
        sc.add("cyl", (1.25, 1.25, B["h"] - 2.0, 24), Mt(cx, (B["h"]) / 2 + 0.2, B["zf"] + 2.6), (246, 244, 236), 0.6)
        sc.add("box", (3.6, 1.0, 3.6, 0.12), Mt(cx, B["h"] - 0.5, B["zf"] + 2.6), (240, 236, 226), 0.6)
    # sign board with printed BANK
    sb = sc.add("box", (18.0, 4.2, 0.6, 0.12), Mt(0, 23.6, B["zf"] + 0.3), (34, 84, 62), 0.7)
    print_text(sc, sb, (-text_width("BANK", 0.62) / 2, 23.6 - 3.5 * 0.62, B["zf"] + 0.61), (1, 0, 0), (0, 1, 0), "BANK", 0.62, (232, 196, 82))
    # door frame (the leaves are dynamic, see bank_door_panels)
    box(sc, DOOR_X[0] - 1.0, 0.0, B["zf"] - 0.2, DOOR_X[0], 15.2, B["zf"] + 1.0, (70, 74, 80), 0.7)
    box(sc, DOOR_X[1], 0.0, B["zf"] - 0.2, DOOR_X[1] + 1.0, 15.2, B["zf"] + 1.0, (70, 74, 80), 0.7)
    box(sc, DOOR_X[0] - 1.0, 14.4, B["zf"] - 0.2, DOOR_X[1] + 1.0, 15.2, B["zf"] + 1.0, (70, 74, 80), 0.7)
    # tall windows between the columns
    for wx in (-14.5, 14.5, -21.5, 21.5):
        w = 4.0 if abs(wx) > 20 else 5.0
        box(sc, wx - w / 2 - 0.5, 4.8, B["zf"] - 0.2, wx + w / 2 + 0.5, 19.2, B["zf"] + 0.6, (240, 236, 226), 0.6)
        box(sc, wx - w / 2, 5.3, B["zf"] + 0.4, wx + w / 2, 18.7, B["zf"] + 0.7, (120, 160, 196), 0.95, MAT_GLASS, r=0.03)
        for yb in (9.0, 13.0, 17.0):
            box(sc, wx - w / 2, yb, B["zf"] + 0.5, wx + w / 2, yb + 0.3, B["zf"] + 0.8, (70, 74, 80), 0.7, r=0.05)
    # neighbours
    _shop(sc, -62.0, -26.0, -10.0, C("#C9A27E"), C("#2A9D8F"), "BAKERY")
    _shop(sc, 26.0, 62.0, -10.0, C("#8DA9C4"), C("#E63946"), "BOOKS")
    # street furniture
    for lx in (-58.0, 30.0):                               # V5.2: left lamp at -58 - at -40 its pole cut through the S20 walk-and-talk
        lamp(sc, lx, 7.0)                                  # on the kerb strip (V5: Grandma's walk past the queue keeps clear)
    for tx in (78.0,):
        box(sc, tx - 2.2, 0.0, 0.0, tx + 2.2, 2.4, 4.4, (150, 150, 154), 0.5, MAT_BRICK, step=8.0)
        tree(sc, tx, 2.2, 0.8)
    sc.add("cyl", (0.7, 0.7, 2.6, 16), Mt(36.0, 1.7, 4.5), (214, 40, 40), 0.8)            # hydrant
    sc.add("sph", (), Mt(36.0, 3.1, 4.5) @ Ms(0.75), (214, 40, 40), 0.8)
    box(sc, 40.0, 0.4, 3.0, 45.0, 2.4, 5.0, WOOD_D, 0.55)                                   # bench
    box(sc, 40.0, 2.4, 4.4, 45.0, 5.2, 5.0, WOOD, 0.6)


BANK_OBST = [(-62.0, -40.0, -5.0, -10.0), (5.0, -40.0, 62.0, -10.0),          # buildings left / right of the door
             (-5.0, -40.0, 5.0, -10.0 - LOBBY_D),                            # lobby back wall
             (-2.6, -10.0 - LOBBY_D, 2.6, -10.0 - LOBBY_D + 2.4, 7.0),       # counter
             (-19.8, -9.0, -16.2, -5.4), (-12.8, -9.0, -9.2, -5.4), (9.2, -9.0, 12.8, -5.4), (16.2, -9.0, 19.8, -5.4),  # columns
             (75.8, 0.0, 80.2, 4.4), (35.2, 3.7, 36.8, 5.3), (40.0, 3.0, 45.0, 5.0),
             (-59.0, 6.0, -57.0, 8.0), (29.0, 6.0, 31.0, 8.0)]
BANK_DOOR_GAP = (DOOR_X[0], BANK["zf"] - 4.0, DOOR_X[1], BANK["zf"])    # robber comes out of here


# ---------------------------------------------------------------- police car (open cabin so a seated figure is visible)
CAR_HW = 5.0
CAR_SEAT_Z = 2.6                    # the two front sitters at local z = +-CAR_SEAT_Z


def police_car(sc, x, z, yaw=0.0, lights=0.0, owner="car"):
    HW = CAR_HW                     # body half width: two seated minifigs side by side need ~4.9 between centres
    PZ = HW - 0.15
    IW = 2 * (PZ - 0.25)            # cabin inner width
    M = Mt(x, 0, z) @ My(yaw)
    def B(cx, cy, cz, sx, sy, sz, c, g=0.85, mat=MAT_PLASTIC, r=0.25):
        return sc.add("box", (sx, sy, sz, r), M @ Mt(cx, cy, cz), c, g, mat=mat, owner=owner)
    for wx in (-5.2, 5.8):                                                # front axle clear of the longer cabin floor
        for wz in (-(HW - 0.1), HW - 0.1):
            sc.add("cyl", (1.8, 1.8, 1.3, 24), M @ Mt(wx, 1.8, wz) @ Mx(90), (24, 24, 26), 0.35, mat=MAT_MATTE, owner=owner)
            sc.add("cyl", (0.95, 0.95, 1.36, 18), M @ Mt(wx, 1.8, wz) @ Mx(90), (200, 202, 206), 0.9, owner=owner)
    WHITE_ = (244, 244, 246)
    BLUE = (32, 72, 160)
    B(0, 2.2, 0, 15.6, 1.2, 2 * HW - 1.0, (54, 56, 60), 0.6)                      # chassis
    B(6.475, 3.6, 0, 2.65, 1.8, 2 * HW, WHITE_)                                # hood (short: the cabin is long enough for seated legs)
    B(-5.6, 3.6, 0, 4.4, 1.8, 2 * HW, WHITE_)                                # trunk
    for sz in (-PZ, PZ):                                                   # side panels (hollow cabin, clear of the sitters' hands)
        b = B(0.7, 3.8, sz, 8.8, 2.2, 0.5, BLUE, 0.85, r=0.15)
    B(0.025, 3.0, 0, 9.45, 0.4, IW, (40, 40, 44), 0.5)                    # cabin floor
    B(1.4, 3.8, 0, 2.2, 0.8, IW - 0.4, (40, 40, 44), 0.5)                      # front seat
    # (V5: no front backrest - it went through the cops' backs and the robber's shins)
    B(-2.4, 3.8, 0, 2.6, 0.8, IW - 0.2, (40, 40, 44), 0.5)                     # back seat
    B(-3.95, 5.2, 0, 0.6, 2.4, IW - 0.2, (40, 40, 44), 0.5)      # V5: behind the robber's back
    B(4.95, 6.3, 0, 0.4, 3.0, 2 * HW - 0.4, (40, 40, 44), 0.7)                     # windscreen frame (clear of seated legs, x 4.3, and of an arm swung forward, x 4.6)
    B(5.05, 6.3, 0, 0.3, 2.6, 2 * HW - 1.2, (110, 150, 180), 0.95, MAT_GLASS, 0.05)   # front face 0.05 proud of the frame (no z-fight)
    B(-4.55, 7.2, 0, 0.5, 4.2, 2 * HW - 0.4, (40, 40, 44), 0.7)                     # roll bar
    B(-4.55, 9.4, 0, 1.4, 0.5, 2 * HW - 1.0, (40, 40, 44), 0.7)
    on = lights > 0.5
    B(-4.55, 9.9, -0.45 * HW, 1.0, 0.6, 0.65 * HW, (255, 60, 60) if on else (120, 30, 30), 0.95)
    B(-4.55, 9.9, 0.45 * HW, 1.0, 0.6, 0.65 * HW, (90, 140, 255) if not on else (40, 60, 140), 0.95)
    for sz in (-HW, HW):
        # front lights + a printed POLICE on both doors
        B(7.85, 3.7, sz * 0.7, 0.3, 0.8, 1.2, (255, 245, 210), 0.95)
    # printed POLICE on both side panels (decals read left-to-right from outside)
    R3 = M[:3, :3]
    panels = [i for i, pr in enumerate(sc.prims) if pr[8] == owner and abs(pr[5][2] - BLUE[2]) < 1 and abs(pr[5][0] - BLUE[0]) < 1]
    for b, sgn in zip(panels[-2:], (1, -1)):
        px = 0.19
        tw = text_width("POLICE", px)
        right = R3 @ np.array([sgn * 1.0, 0, 0])
        up = R3 @ np.array([0, 1.0, 0])
        o_local = np.array([0.7 - sgn * tw / 2, 3.8 - 3.5 * px, sgn * (PZ + 0.26), 1.0])
        print_text(sc, b, (M @ o_local)[:3], right, up, "POLICE", px, WHITE_)
    return M


POLICE_CAR = dict(x=14.0, z=15.0, yaw=180.0)       # parked at the kerb in front of the bank (nose towards -x)


def police_car_seat_world(car=POLICE_CAR):
    """World position of the back-seat sitter (build y and x, z) for the parked car."""
    M = Mt(car["x"], 0, car["z"]) @ My(car["yaw"])
    p = (M @ np.array([-2.2, 0, 0, 1.0]))[:3]
    return p[0], 3.8 + 0.4 - 1.8, p[2]


def car_obstacle(car=POLICE_CAR):
    c, s = math.cos(math.radians(car["yaw"])), math.sin(math.radians(car["yaw"]))
    hx, hz = 8.0, CAR_HW + 0.75
    xs = [car["x"] + c * a + s * b for a in (-hx, hx) for b in (-hz, hz)]
    zs = [car["z"] - s * a + c * b for a in (-hx, hx) for b in (-hz, hz)]
    return (min(xs), min(zs), max(xs), max(zs))


# ================================================================ SCHOOL
SCHOOL = dict(x0=-32.0, x1=32.0, zf=-14.0, floor_h=16.8, h=33.6)
YARD_Y = PL * 0.5
ROOF_Y = SCHOOL["h"] + PL          # roof deck top
GATE = (6.0, 16.0)                 # open gate in the fence (x range)
FENCE_Z = 26.0
RED_BRICK = (176, 70, 52)


def school(sc):
    S = SCHOOL
    box(sc, -160, -0.8, -80, 160, 0.0, 160, C("#4FA845"), 0.5, MAT_GRASS, layer=0)
    # paved yard + gate path: depth-tested (layer 1). As layer-0 plates they lost the painter sort against the huge lawn
    # plate (its centre is nearer the camera), so the lawn was painted over them in most shots (V3 fix)
    box(sc, -44, -0.8, S["zf"] - 0.5, 44, YARD_Y, FENCE_Z - 1.0, (150, 152, 158), 0.45, MAT_TILE, layer=1, step=12.0)
    box(sc, GATE[0], -0.8, FENCE_Z - 1.0, GATE[1], YARD_Y, 44, (150, 152, 158), 0.45, MAT_TILE, layer=1, step=12.0)      # path out of the gate
    # building
    box(sc, S["x0"], 0.0, S["zf"] - 26, S["x1"], S["h"], S["zf"], RED_BRICK, 0.4, MAT_BRICK, step=8.0)
    box(sc, S["x0"] - 0.4, 0.0, S["zf"] - 0.4, S["x1"] + 0.4, BR, S["zf"] + 0.4, (120, 52, 40), 0.45, MAT_BRICK, step=8.0)
    box(sc, S["x0"] - 0.3, S["floor_h"], S["zf"] - 0.3, S["x1"] + 0.3, S["floor_h"] + PL, S["zf"] + 0.6, WHITE, 0.6)
    # flat roof deck + parapet (bully stands behind it)
    box(sc, S["x0"], S["h"], S["zf"] - 26, S["x1"], S["h"] + PL, S["zf"], (120, 122, 128), 0.4)
    for (x0, z0, x1, z1) in ((S["x0"], S["zf"] - 1.6, S["x1"], S["zf"]), (S["x0"], S["zf"] - 26, S["x0"] + 1.6, S["zf"]),
                             (S["x1"] - 1.6, S["zf"] - 26, S["x1"], S["zf"])):
        box(sc, x0, S["h"] + PL, z0, x1, S["h"] + PL + BR, z1, RED_BRICK, 0.4, MAT_BRICK, step=8.0)
    box(sc, S["x0"] - 0.3, S["h"] + PL + BR, S["zf"] - 1.9, S["x1"] + 0.3, S["h"] + PL + BR + PL, S["zf"] + 0.3, WHITE, 0.6)
    # roof furniture: vent + water tank
    box(sc, 14, S["h"] + PL, S["zf"] - 12, 20, S["h"] + PL + 4.8, S["zf"] - 6, (170, 172, 178), 0.6)
    sc.add("cyl", (3.0, 3.0, 6.0, 24), Mt(-22, S["h"] + PL + 3.0, S["zf"] - 14), (150, 150, 156), 0.6)
    # windows: two floors
    for fy in (0.0, S["floor_h"]):
        for wx in (-24.0, -14.0, 14.0, 24.0):
            window_1x4x3(sc, wx, fy + 4.8, S["zf"], WHITE, glass=(150, 190, 220))
    # entrance: double door + canopy + steps-free threshold
    door_1x4x6(sc, -4.0, YARD_Y, S["zf"], C("#1F6FB2"))
    door_1x4x6(sc, 4.0, YARD_Y, S["zf"], C("#1F6FB2"))
    box(sc, -9.0, 15.0, S["zf"], 9.0, 15.8, S["zf"] + 4.0, WHITE, 0.6)
    # SCHOOL sign + clock between the floors
    sb = sc.add("box", (text_width("SCHOOL", 0.5) + 2.4, 3.6, 0.5, 0.1), Mt(0, 27.6, S["zf"] + 0.25), (246, 244, 236), 0.6)
    tw = text_width("SCHOOL", 0.5)
    print_text(sc, sb, (-tw / 2, 27.6 - 3.5 * 0.5, S["zf"] + 0.51), (1, 0, 0), (0, 1, 0), "SCHOOL", 0.5, (30, 70, 140))
    ck = sc.add("cyl", (2.4, 2.4, 0.6, 32), Mt(0, 22.4, S["zf"] + 0.3) @ Mx(90), (250, 250, 248), 0.7)
    sc.add("cyl", (2.7, 2.7, 0.5, 32), Mt(0, 22.4, S["zf"] + 0.2) @ Mx(90), (30, 30, 34), 0.7)
    for pts in ([(-0.12, 0), (0.12, 0), (0.12, 1.8), (-0.12, 1.8)], [(0, -0.12), (1.3, -0.12), (1.3, 0.12), (0, 0.12)]):
        sc.decal([(x, 22.4 + y, S["zf"] + 0.62) for x, y in pts], (20, 20, 24), ck, 0.5, owner="env")
    # yard: basketball hoop, bench, tree, hopscotch print
    sc.add("cyl", (0.5, 0.5, 18.0, 12), Mt(-26, 9.0, 4), (60, 60, 66), 0.7)
    sc.add("box", (7.0, 4.6, 0.4, 0.1), Mt(-26, 18.4, 4.6), WHITE, 0.6)
    sc.add("tube", (1.5, 1.3, 0.3, 0.0, 2 * math.pi, 24), Mt(-26, 16.6, 6.2), (232, 96, 40), 0.8)
    box(sc, 20.0, 0.4, 8.0, 27.0, 2.6, 10.0, WOOD_D, 0.55)
    box(sc, 20.0, 2.6, 9.4, 27.0, 5.4, 10.0, WOOD, 0.6)
    tree(sc, 34.0, 14.0, 1.0)
    tree(sc, -38.0, 18.0, 0.9)
    # fence with an open gate
    fence_1x4x2(sc, -44.0, GATE[0], FENCE_Z)
    fence_1x4x2(sc, GATE[1], 44.0, FENCE_Z)
    school_surroundings(sc)


def school_surroundings(sc):
    """V3: the school is no longer standing in an empty field - street, neighbours, trees, hedges, planters, bikes, lawn detail."""
    S = SCHOOL
    G = (150, 152, 158)
    # street beyond the gate (all depth-tested: they sit above the lawn plate)
    box(sc, -160, -0.8, 44, 160, PL * 0.5, 50, LGREY, 0.45, MAT_TILE, layer=1, step=12.0)
    box(sc, -160, -0.8, 50, 160, PL * 0.5 + 0.3, 51, (170, 170, 174), 0.45, MAT_MATTE, layer=1, step=12.0)
    box(sc, -160, -0.9, 51, 160, 0.1, 72, (78, 82, 90), 0.35, MAT_MATTE, layer=1, step=12.0)
    for i in range(-14, 15):
        box(sc, i * 10.0 - 3.0, 0.1, 61.0, i * 10.0 + 3.0, 0.16, 62.0, (236, 236, 236), 0.4, MAT_MATTE, layer=1)
    box(sc, -160, -0.8, 72, 160, PL * 0.5 + 0.3, 73, (170, 170, 174), 0.45, MAT_MATTE, layer=1, step=12.0)
    box(sc, -160, -0.8, 73, 160, PL * 0.5, 79, LGREY, 0.45, MAT_TILE, layer=1, step=12.0)
    for x in (-34.0, 0.0, 34.0):
        lamp(sc, x, 47.0)
    yard3.car(sc, -26.0, 56.0, C("#2E6FC8"), 0.0)
    yard3.car(sc, 44.0, 67.0, C("#F2C230"), 180.0)
    # across the street: hedge, trees, houses (seen from behind, roofs above the hedge)
    veg.hedge(sc, -110.0, 82.0, 110.0, 82.0, h=4.2, seed=11)
    for k, x in enumerate((-86.0, -54.0, -20.0, 22.0, 54.0, 88.0)):
        veg.round_tree(sc, x, 88.0 + 4.0 * (k % 2), s=1.5 + 0.2 * (k % 3), seed=20 + k)
    yard3.house(sc, -40.0, 124.0, wall_c=C("#BFD5E8"), roof_c=C("#3B4E6B"))
    yard3.house(sc, 30.0, 124.0, wall_c=C("#F1D3D0"), roof_c=C("#5A3E2E"))
    # neighbours left/right of the school, a tree line behind it and soft hills on the horizon
    yard3.house(sc, -82.0, -20.0, wall_c=C("#E9D8B4"), roof_c=C("#9C2F25"))
    yard3.house(sc, 82.0, -20.0, wall_c=C("#D7E7C8"), roof_c=C("#3B5E3A"))
    r = np.random.default_rng(5)
    for k, x in enumerate(np.arange(-120.0, 121.0, 15.0)):
        veg.round_tree(sc, x + r.uniform(-3, 3), -60.0 + r.uniform(-5, 5), s=r.uniform(2.1, 2.6), seed=40 + k)
    for (x, z, sx, sy, sz, col) in ((-150.0, -230.0, 120.0, 46.0, 50.0, (92, 150, 84)), (60.0, -250.0, 150.0, 54.0, 60.0, (84, 140, 80)),
                                    (-60.0, 260.0, 140.0, 40.0, 50.0, (92, 150, 84)), (120.0, 240.0, 110.0, 36.0, 50.0, (84, 140, 80))):
        sc.add("sph", (), Mt(x, -8.0, z) @ Ms(sx, sy, sz), col, 0.3, mat=MAT_MATTE)
    # side lawns: trees + bushes
    for k, (x, z, sc_) in enumerate(((54.0, 4.0, 1.4), (58.0, 32.0, 1.6), (-54.0, 0.0, 1.5), (-52.0, 34.0, 1.3), (70.0, 18.0, 1.2), (-72.0, 20.0, 1.3))):
        veg.round_tree(sc, x, z, s=sc_, seed=60 + k)
    for (x, z, s_, fl) in ((47.5, -6.0, 1.0, C("#FF5D8F")), (47.5, 14.0, 1.1, None), (-47.5, -4.0, 1.0, C("#FFD43B")), (-47.5, 12.0, 1.1, None),
                           (24.0, 30.0, 1.0, WHITE), (-12.0, 31.0, 1.1, C("#FF5D8F"))):
        bush(sc, x, z, s_, flowers=fl)
    veg.hedge(sc, 46.0, -13.0, 46.0, 24.0, h=3.6, seed=12)
    veg.hedge(sc, -46.0, -13.0, -46.0, 24.0, h=3.6, seed=13)
    # in the yard: planters along the front wall, round planters under the two trees, bike rack + bikes, hopscotch
    veg.planter(sc, -30.5, -13.9, -18.5, -11.6, y0=YARD_Y, seed=1)
    veg.planter(sc, 18.5, -13.9, 30.5, -11.6, y0=YARD_Y, seed=2)
    veg.round_planter(sc, 34.0, 14.0, R=3.0, y0=YARD_Y)
    veg.round_planter(sc, -38.0, 18.0, R=2.8, y0=YARD_Y)
    veg.bike_rack(sc, 35.6, 42.8, -8.0)
    veg.bike(sc, 36.8, -8.0, 90.0, C("#1F6FB2"))
    veg.bike(sc, 41.6, -8.0, 90.0, C("#E63946"))
    hop = [(0, 0), (0, 1), (-0.5, 2), (0.5, 2), (0, 3), (-0.5, 4), (0.5, 4), (0, 5)]
    cols = [C("#FFD43B"), C("#4FC3F7"), C("#FF5D8F"), C("#81C784")]
    for k, (cx, cz) in enumerate(hop):
        x0, z0 = -10.0 + cx * 3.2 - 1.4, 12.0 + cz * 2.0
        box(sc, x0, YARD_Y, z0, x0 + 2.8, YARD_Y + 0.03, z0 + 1.8, cols[k % 4], 0.35, MAT_MATTE)
    # grass beds in the yard where the cameras look: either side of the entrance (behind Tiko + the bully) and a lawn
    # island at the front of the yard (bottom of the wide school shot), each with a stone kerb, tufts and daisies
    trod0 = veg.trodden("school")
    for (x0, z0, x1, z1, sd) in ((-13.6, -13.9, -6.6, -10.4, 301), (6.6, -13.9, 13.6, -10.4, 302), (-1.0, 17.5, 7.0, 24.4, 303)):
        box(sc, x0 - 0.35, 0.0, z0 - 0.35, x1 + 0.35, YARD_Y + 0.25, z1 + 0.35, (176, 176, 180), 0.45, MAT_MATTE)
        box(sc, x0, 0.0, z0, x1, YARD_Y + 0.32, z1, C("#4FA845"), 0.5, MAT_GRASS)
        veg.lawn_detail(sc, [(x0 + 0.3, z0 + 0.3, x1 - 0.3, z1 - 0.3)], 1.1, sd, (), trod0, y=YARD_Y + 0.32, flowers=0.12)
    bush(sc, -12.0, -12.2, 0.75, flowers=C("#FF5D8F"))
    bush(sc, 12.0, -12.2, 0.75, flowers=C("#FFD43B"))
    # lawn detail everywhere outside the paving
    avoid = SCHOOL_OBST + [(-44.0, S["zf"] - 0.5, 44.0, FENCE_Z - 1.0), (GATE[0], FENCE_Z - 1.0, GATE[1], 44.0), (-160.0, 44.0, 160.0, 90.0),
                           (44.0, -14.0, 48.0, 25.0), (-48.0, -14.0, -44.0, 25.0)]
    trod = veg.trodden("school")
    veg.lawn_detail(sc, [(-60.0, 26.6, 5.2, 43.5), (16.8, 26.6, 60.0, 43.5)], 0.24, 201, avoid, trod)
    veg.lawn_detail(sc, [(-62.0, -14.0, -46.8, 26.6), (46.8, -14.0, 62.0, 26.6)], 0.22, 202, avoid, trod)


SCHOOL_OBST = [(-32.0, -40.0, 32.0, -14.0), (-26.6, 3.4, -25.4, 4.6), (20.0, 8.0, 27.0, 10.0), (31.0, 11.0, 37.0, 17.0),
               (-41.0, 15.0, -35.0, 21.0), (-30.5, -13.9, -18.5, -11.6), (18.5, -13.9, 30.5, -11.6), (35.0, -12.0, 44.0, -4.0),
               (-14.0, -14.3, -6.2, -10.0, 4.0), (6.2, -14.3, 14.0, -10.0, 4.0), (-1.4, 17.1, 7.4, 24.8, 2.6),      # grass beds (low)
               (-44.0, FENCE_Z - 0.4, GATE[0], FENCE_Z + 0.4, 5.6), (GATE[1], FENCE_Z - 0.4, 44.0, FENCE_Z + 0.4, 5.6)]


# ---------------------------------------------------------------- walkable surface heights per set
def yard_floor(x, z):
    return PL * 0.5 if (-4 <= x <= 4 and -12 <= z <= 18) or 18 <= z <= 26 else 0.0


def bank_floor(x, z):
    return WALK_Y if z < SIDEWALK[1] else (WALK_Y + 0.3 if z < ROAD_Z0 else 0.1)


def school_floor(x, z):
    inside_yard = -44 <= x <= 44 and SCHOOL["zf"] - 0.5 <= z <= FENCE_Z - 1.0
    gate_path = GATE[0] <= x <= GATE[1] and z >= FENCE_Z - 1.0
    return YARD_Y if inside_yard or gate_path else 0.0


def dining_floor(x, z):
    for cx, cz in (CHAIR_DAD, CHAIR_GMA):
        if abs(x - cx) < 1.7 and abs(z - cz) < 1.7:
            return SEAT_Y
    return 0.0


FLOOR = {"yard": yard_floor, "bank": bank_floor, "school": school_floor, "dining": dining_floor}


# ---------------------------------------------------------------- lights per set
from r3d2 import Light  # noqa: E402
L_OUT = Light(fog_k=0.0015, shadow_extent=46)
L_IN = Light(key=(-0.45, 0.8, 0.4), key_col=(1.0, 0.92, 0.8), key_i=2.4, fill=(0.7, 0.35, 0.6), fill_col=(1.0, 0.9, 0.8), fill_i=0.55,
             rim=(0.5, 0.5, -0.7), rim_col=(1.0, 0.85, 0.65), rim_i=0.8, sky=(0.55, 0.5, 0.45), ground=(0.4, 0.3, 0.22), amb_i=0.85,
             env_top=(0.75, 0.7, 0.62), env_hor=(0.8, 0.7, 0.6), env_bot=(0.3, 0.24, 0.18), exposure=0.74, shadow_extent=26)
