"""EP003 "The Door Next to Your Bed": Sister's bedroom (night / evening / morning), the dream door, her dream world,
Tiko's disco dream. Built on the V10 test sets (former episodes/ep003_test); changed sets have new set_names."""
import math

import numpy as np

import kit
from kit import *  # noqa: F401,F403
from kit import DShot, SE, smooth, lerp
from r3d2 import Light, MAT_BRICK, MAT_TILE, MAT_MATTE, MAT_GLASS, MAT_GRASS, MAT_EMIT
from mfig import C, SISTER
from yard3 import box, window_1x4x3, BR, PL, WHITE

# ================================================================ bedroom (night)
ROOM = dict(x0=-26.0, x1=26.0, z0=-18.0, z1=14.0, h=26.0)
DOOR_Z = (-4.0, 4.0)                    # opening in the left wall (x = x0)
DOOR_H = 14.4
HALL_X0 = -52.0
FLOOR_Y = 0.0
WALLPAPER = (58, 64, 104)               # night-blue wallpaper
WOOD = (150, 100, 64)
WOOD_D = (108, 70, 46)
BED = dict(x0=4.0, x1=21.0, z0=-17.0, z1=-6.0, top=5.2)
PORTAL = np.array([-9.5, 7.0, -6.0])    # centre of the oval ring
PORTAL_N = np.array([-9.9, 0.0, 6.0])    # disc normal: faces the spot where Tiko stops after entering
PORTAL_N = PORTAL_N / np.linalg.norm(PORTAL_N)
PORTAL_R = 6.0
PORTAL_AB = (6.2, 8.2)                   # oval semi-axes (width, height); the bottom sinks 1.2 into the floor (wide where feet pass)
SIS_HEAD = np.array([17.8, 7.2, -11.5])

L_NIGHT = Light(key=(-0.45, 0.6, 0.6), key_col=(0.62, 0.74, 1.0), key_i=1.25,          # moonlight through the window
                fill=(0.55, 0.15, -0.8), fill_col=(0.72, 0.45, 1.0), fill_i=0.85,         # violet spill from the portal side
                rim=(0.7, 0.35, -0.6), rim_col=(0.6, 0.55, 1.0), rim_i=1.2,
                sky=(0.3, 0.32, 0.55), ground=(0.16, 0.13, 0.2), amb_i=0.6,
                env_top=(0.25, 0.28, 0.55), env_hor=(0.4, 0.32, 0.6), env_bot=(0.1, 0.08, 0.14), exposure=0.68,
                shadow_extent=48)
SKY_NIGHT = staticmethod(kit._grad_sky((0.04, 0.05, 0.16), (0.16, 0.14, 0.32), (0.05, 0.05, 0.1)))


def portal_frame():
    """Rotation whose local +z is the disc normal (y stays up)."""
    n = PORTAL_N
    yaw = math.degrees(math.atan2(n[0], n[2]))
    return Mt(*PORTAL) @ My(yaw)


def _star(sc, cx, cy, zf, r, col):
    pts = [(cx + (r if k % 2 == 0 else r * 0.45) * math.sin(k * math.pi / 5), cy + (r if k % 2 == 0 else r * 0.45) * math.cos(k * math.pi / 5)) for k in range(10)]
    sc.faces([[(cx, cy, zf), (x1, y1, zf), (x0, y0, zf)] for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])], col, 0.3, shadow=False, mat=MAT_EMIT)


def bedroom(sc):
    R = ROOM
    # floor (wood) through the doorway into the hall
    box(sc, HALL_X0, -0.8, R["z0"] - 1, R["x1"] + 1, 0.0, R["z1"] + 30, (128, 94, 70), 0.45, MAT_TILE, layer=0)
    # back wall with skirting; right wall; left wall cut away in front of the door (dollhouse cutaway)
    box(sc, R["x0"], 0.0, R["z0"] - 0.8, R["x1"], R["h"], R["z0"], WALLPAPER, 0.3, MAT_BRICK, step=8.0)
    box(sc, R["x1"], 0.0, R["z0"], R["x1"] + 0.8, R["h"], R["z1"], WALLPAPER, 0.3, MAT_BRICK, step=8.0)
    box(sc, R["x0"] - 0.8, 0.0, R["z0"], R["x0"], R["h"], DOOR_Z[0], WALLPAPER, 0.3, MAT_BRICK, step=8.0)
    box(sc, R["x0"] - 0.8, DOOR_H, DOOR_Z[0], R["x0"], R["h"], DOOR_Z[1], WALLPAPER, 0.3, MAT_BRICK, step=8.0)
    box(sc, R["x0"] - 1.0, 0.0, DOOR_Z[0] - 0.6, R["x0"] + 0.2, DOOR_H + 0.6, DOOR_Z[0], WHITE, 0.6)         # door frame
    box(sc, R["x0"] - 1.0, DOOR_H, DOOR_Z[0] - 0.6, R["x0"] + 0.2, DOOR_H + 0.6, DOOR_Z[1] + 0.6, WHITE, 0.6)
    box(sc, R["x0"], 0.0, R["z0"], R["x1"], 1.2, R["z0"] + 0.3, WHITE, 0.6)                                   # skirting
    # open door leaf, swung into the hall
    box(sc, R["x0"] - 8.4, 0.2, DOOR_Z[0] - 0.9, R["x0"] - 0.8, DOOR_H - 0.2, DOOR_Z[0] - 0.4, (236, 232, 222), 0.55)
    sc.add("sph", (), Mt(R["x0"] - 7.4, 7.0, DOOR_Z[0] - 0.2) @ Ms(0.35), (214, 178, 70), 0.9)
    # hall: dim back wall + a warm night light by the floor
    box(sc, HALL_X0, 0.0, -12.0, R["x0"] - 0.8, R["h"], -11.2, (96, 84, 76), 0.3, MAT_BRICK, step=8.0)
    sc.add("sph", (), Mt(-44.0, 1.4, -10.8) @ Ms(0.8, 0.8, 0.4), (520, 380, 200), 0.3, mat=MAT_EMIT, shadow=False)
    # ceiling (no shadow - open studio set)
    sc.add("box", (R["x1"] - HALL_X0 + 2, 0.8, R["z1"] - R["z0"] + 2, 0.1), Mt((R["x1"] + HALL_X0) / 2, R["h"] + 0.4, (R["z0"] + R["z1"]) / 2),
           (60, 62, 96), 0.3, shadow=False)
    # window with moon + curtains on the back wall
    wx = -14.0
    window_1x4x3(sc, wx, 11.0, R["z0"], WHITE, glass=(40, 60, 120))
    sc.add("sph", (), Mt(wx + 1.6, 15.6, R["z0"] - 0.6) @ Ms(1.2, 1.2, 0.2), (520, 520, 470), 0.3, mat=MAT_EMIT, shadow=False)
    for sx in (-1, 1):
        sc.add("box", (1.8, 11.0, 0.6, 0.3), Mt(wx + sx * 5.2, 13.6, R["z0"] + 1.0), (70, 60, 130), 0.35)
    sc.add("cyl", (0.2, 0.2, 13.6, 10), Mt(wx, 19.4, R["z0"] + 1.2) @ Mz(90), (60, 50, 44), 0.7)
    # glow-in-the-dark stars on the walls
    rng = np.random.default_rng(3)
    for k in range(16):
        x, y = rng.uniform(-24, 24), rng.uniform(15.5, 25.0)
        if abs(x - wx) < 6.5 and y < 20.5:
            continue
        _star(sc, x, y, R["z0"] + 0.05, rng.uniform(0.7, 1.1), (300, 290, 170))
    # bed: frame, mattress, duvet (Sister lies under it), pillow, headboard at the right
    B = BED
    box(sc, B["x0"], 0.0, B["z0"], B["x1"], 2.6, B["z1"], WOOD, 0.55)
    box(sc, B["x0"] + 0.3, 2.6, B["z0"] + 0.3, B["x1"] - 0.3, 4.2, B["z1"] - 0.3, (240, 236, 228), 0.35, MAT_MATTE)
    box(sc, B["x1"] - 0.2, 0.0, B["z0"], B["x1"] + 1.0, 11.0, B["z1"], WOOD_D, 0.6)                          # headboard
    box(sc, B["x0"] - 1.0, 0.0, B["z0"], B["x0"] + 0.2, 6.6, B["z1"], WOOD_D, 0.6)                           # footboard
    box(sc, 16.0, 4.2, -15.4, 20.6, 4.9, -7.6, (250, 248, 244), 0.3, MAT_MATTE, r=0.3)                        # pillow
    # nightstand + lamp (dim warm, self-lit shade)
    box(sc, 22.0, 0.0, -17.0, 25.6, 6.0, -12.6, WOOD, 0.55)
    sc.add("cyl", (0.25, 0.25, 2.6, 8), Mt(23.8, 7.3, -14.8), (200, 190, 170), 0.7)
    sc.add("cyl", (1.3, 0.8, 1.8, 18), Mt(23.8, 9.4, -14.8), (340, 250, 150), 0.4, mat=MAT_EMIT, shadow=False)
    # rug, toy blocks, a teddy on the floor (away from Tiko's path and the portal)
    sc.add("cyl", (8.0, 8.0, 0.15, 40), Mt(2.0, 0.08, 4.0) @ Ms(1.0, 1.0, 0.7), (150, 70, 110), 0.2, mat=MAT_MATTE, layer=0)
    for k, (x, z, col) in enumerate(((16.0, 6.0, C("#E63946")), (18.4, 7.4, C("#2A9D8F")), (17.2, 6.6, C("#FFD43B")))):
        y = 1.2 + (2.4 if k == 2 else 0.0)
        box(sc, x - 1.6, y - 1.2, z - 0.8, x + 1.6, y + 1.2, z + 0.8, col, 0.8)
        for sx in (-0.8, 0.8):
            sc.add("cyl", (0.48, 0.48, 0.34, 14), Mt(x + sx, y + 1.37, z), col, 0.8)
    # the moon lamp on the ceiling above the rug (her favourite thing - the staircase in the morning reaches it)
    moon_lamp(sc)
    # shelf with books on the right wall
    box(sc, 24.4, 13.0, -2.0, 26.0, 13.6, 10.0, WOOD, 0.6)
    for k in range(7):
        h = 2.6 + 0.6 * ((k * 5) % 3)
        box(sc, 24.6, 13.6, -1.6 + 1.5 * k, 25.9, 13.6 + h, -0.5 + 1.5 * k, [C("#E76F51"), C("#2A9D8F"), C("#E9C46A"), C("#8E7DBE")][k % 4], 0.6)


def sister_asleep(t):
    """Sister lying on her back under the duvet, head on the pillow, happy closed eyes (dreaming)."""
    p = kit.simple(t, [(0.0, "laugh")], x=11.6, y=5.78, z=-11.5, yaw=-90.0, lean=90.0, ground=False, still=True)
    p.update(ra=0.0, la=0.0, rh=0.0, lh=0.0, hy=0.0)
    p["face_acting"] = {"brows": ((0.0, 0.0), (0.0, 0.0)), "mouth": (0.0, 0.36, 0.7, 0.0)}   # closed, soft smile
    p["hpitch"] = 0.0
    return p


def duvet(sc, t):
    breath = 0.08 * math.sin(t * 2 * math.pi / 3.2)
    B = BED
    box(sc, B["x0"] + 0.1, 4.2, B["z0"] + 0.6, 16.0, 7.7 + breath, B["z1"] - 0.6, (214, 120, 170), 0.35, MAT_MATTE, r=1.0, owner="duvet")
    box(sc, 14.6, 7.0 + breath, B["z0"] + 0.6, 16.3, 8.0 + breath, B["z1"] - 0.6, (246, 232, 240), 0.35, MAT_MATTE, r=0.45, owner="duvet")


# ================================================================ the dream portal
PORTAL_COLS = [(110, 46, 250), (150, 80, 320), (190, 120, 390), (220, 170, 440), (270, 230, 480), (330, 310, 520)]


def portal_local(P):
    """World point -> portal plane coords (u right, v up, w along the normal), u/v normalised to the oval (1 = rim)."""
    n = PORTAL_N
    right = np.array([n[2], 0.0, -n[0]])
    d = np.asarray(P, float) - PORTAL
    return d @ right / PORTAL_AB[0], d[..., 1] / PORTAL_AB[1], d @ n


def portal(sc, t, open_amt=1.0, owner="portal", ripples=(), frame=None, ab=None):
    """Glowing oval ring with a swirling, self-lit disc. open_amt scales the disc (0..1).
    ripples: [(age_s, (u, v))] - light rings spreading from where something touches the surface (u, v in world units)."""
    F = portal_frame() if frame is None else frame
    ab = ab or PORTAL_AB
    M = F @ Ms(ab[0] / PORTAL_R, ab[1] / PORTAL_R, 1.0)
    r = PORTAL_R
    # rim: two self-lit tubes + a thin dark lip so the edge reads
    sc.add("tube", (r + 0.55, r - 0.1, 0.7, 0, 2 * math.pi, 64), M @ Mx(90), (360, 250, 720), 0.4, owner=owner, mat=MAT_EMIT, shadow=False)
    sc.add("tube", (r + 0.95, r + 0.55, 0.35, 0, 2 * math.pi, 64), M @ Mx(90), (150, 80, 230), 0.6, owner=owner, mat=MAT_EMIT, shadow=False)
    # disc: concentric self-lit layers, violet edge -> white core, gently breathing
    if open_amt > 0.01:
        pulse = 1.0 + 0.04 * math.sin(t * 5.1)
        n = len(PORTAL_COLS)
        for k, col in enumerate(PORTAL_COLS):
            rr = (r - 0.1) * open_amt * (1 - k / n) * (pulse if k else 1.0)
            sc.add("cyl", (rr, rr, 0.05, 48), M @ Mt(0, 0, 0.03 + 0.012 * k) @ Mx(90), col, 0.3, owner=owner, mat=MAT_EMIT, shadow=False)
        # three swirl arms of light motes, rotating
        for arm in range(3):
            for j in range(12):
                u = j / 12
                a = -2.2 * t + arm * 2 * math.pi / 3 + u * 4.2
                rr = (r - 0.6) * open_amt * (0.15 + 0.85 * u)
                s = 0.42 * (1 - 0.55 * u)
                sc.add("sph", (), M @ Mt(rr * math.cos(a), rr * math.sin(a), 0.16) @ Ms(s, s, 0.08), (470, 430, 600), 0.3,
                       owner=owner, mat=MAT_EMIT, shadow=False)
    for age, (u, v) in ripples:
        if 0 <= age < 0.9:
            k = age / 0.9
            rr = 0.4 + 4.2 * k
            th = 0.35 * (1 - k) + 0.05
            sc.add("tube", (rr + th, rr, 0.05, 0, 2 * math.pi, 40), F @ Mt(u, v, 0.32) @ Mx(90),
                   (int(560 - 300 * k), int(520 - 300 * k), 640 - 260 * k), 0.3, owner=owner, mat=MAT_EMIT, shadow=False)
    # sparks orbiting the rim
    for k in range(14):
        a = 0.9 * t + k * 2 * math.pi / 14 + 0.3 * math.sin(t * 2 + k)
        rr = r + 1.3 + 0.5 * math.sin(t * 3.1 + k * 1.7)
        dz = 0.6 * math.sin(t * 2.3 + k)
        s = 0.16 + 0.08 * math.sin(t * 6 + k)
        sc.add("sph", (), M @ Mt(rr * math.cos(a), rr * math.sin(a), dz) @ Ms(s), (700, 600, 820), 0.3, owner=owner, mat=MAT_EMIT, shadow=False)


def dream_wisps(sc, t, owner="wisp"):
    """Thin stream of light motes from the sleeping Sister's head into the portal (her dream feeds it)."""
    a, b = SIS_HEAD + np.array([0, 1.2, 0]), PORTAL + PORTAL_N * 0.4
    mid = (a + b) / 2 + np.array([0, 7.0, 0])
    for k in range(22):
        u = ((k / 22) + 0.18 * t) % 1.0
        p = (1 - u) ** 2 * a + 2 * (1 - u) * u * mid + u * u * b
        p = p + np.array([0, 0.35 * math.sin(t * 3 + k), 0.35 * math.cos(t * 2.4 + k)])
        s = 0.14 + 0.1 * math.sin(math.pi * u)
        sc.add("sph", (), Mt(*p) @ Ms(s), (640, 560, 820), 0.3, owner=owner, mat=MAT_EMIT, shadow=False)


def glow_overlay(img, cam, center, radius_world, strength, col=(255, 170, 235)):
    """Soft additive light halo around a world point (screen space) - the portal's light in the air."""
    import cv2
    sx, sy = cam.world_to_screen(np.asarray(center, float))[0][:2]
    d = np.linalg.norm(np.asarray(center) - cam.pos)
    rpx = max(20.0, radius_world * cam.fpx / max(d, 1e-3))
    H_, W_ = img.shape[:2]
    small = np.zeros((H_ // 4, W_ // 4), np.float32)
    cv2.circle(small, (int(sx / 4), int(sy / 4)), max(1, int(rpx / 4)), 1.0, -1, cv2.LINE_AA)
    small = cv2.GaussianBlur(small, (0, 0), max(2.0, rpx / 4 * 0.9))
    g = cv2.resize(small, (W_, H_), interpolation=cv2.INTER_LINEAR)[..., None] * strength
    out = img.astype(np.float32) + g * np.array(col[::-1], np.float32)[None, None, :] * 0.55
    return np.clip(out, 0, 255).astype(np.uint8)


# ================================================================ the dream world
L_DREAM = Light(key=(-0.35, 0.55, -0.75), key_col=(1.0, 0.78, 0.72), key_i=2.1,        # warm moonlight from the giant moon (behind)
                fill=(0.7, 0.3, 0.6), fill_col=(0.55, 0.75, 1.0), fill_i=0.7,             # cool fill from the camera side
                rim=(0.3, 0.4, -0.85), rim_col=(1.0, 0.6, 0.9), rim_i=1.4,
                sky=(0.62, 0.52, 0.85), ground=(0.4, 0.3, 0.45), amb_i=0.8,
                env_top=(0.45, 0.35, 0.8), env_hor=(0.95, 0.65, 0.8), env_bot=(0.4, 0.3, 0.5), exposure=0.72,
                fog=(0.86, 0.66, 0.88), fog_k=0.00045, shadow_extent=40)
MOON = np.array([-330.0, 380.0, -1400.0])
MOON_R = 120.0


def _dream_sky_fn():
    top, hor, low = np.array((0.08, 0.05, 0.3)), np.array((0.95, 0.52, 0.72)), np.array((0.55, 0.36, 0.66))

    def f(cam, freeze=0.0):
        import cv2
        import core
        w, h = core.W // 4, core.H // 4
        yy, xx = np.mgrid[0:h, 0:w]
        rx, ry = (xx + 0.5) * 4 - core.W / 2, -((yy + 0.5) * 4 - core.H / 2)
        d = np.stack([rx / cam.fpx, ry / cam.fpx, np.ones_like(rx)], -1) @ cam.M
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        y = d[..., 1:2]
        c = np.where(y > 0, hor + (top - hor) * np.clip(y * 1.4, 0, 1) ** 0.6, hor + (low - hor) * np.clip(-y * 2.5, 0, 1))
        # aurora ribbons
        az = np.arctan2(d[..., 0], d[..., 2])
        band = np.exp(-((y[..., 0] - 0.32 - 0.06 * np.sin(az * 3.0 + 0.5)) / 0.05) ** 2)
        band2 = np.exp(-((y[..., 0] - 0.48 - 0.05 * np.sin(az * 2.2 + 2.0)) / 0.035) ** 2)
        c = c + band[..., None] * np.array((0.15, 0.45, 0.42)) * 0.8 + band2[..., None] * np.array((0.35, 0.18, 0.5)) * 0.7
        # stars: hashed directions, only where the sky is dark enough
        q = np.floor(d * 260.0)
        hsh = np.sin(q[..., 0] * 12.9898 + q[..., 1] * 78.233 + q[..., 2] * 37.719) * 43758.5453
        hsh = hsh - np.floor(hsh)
        star = ((hsh > 0.9982) * np.clip((y[..., 0] - 0.12) * 4, 0, 1)).astype(np.float32)
        star = cv2.GaussianBlur(star, (0, 0), 0.7) * 3.0
        c = c + star[..., None] * 1.2
        c = cv2.resize(c.astype(np.float32), (core.W, core.H), interpolation=cv2.INTER_CUBIC)
        return c
    return f


SKY_DREAM = staticmethod(_dream_sky_fn())

GRASS = (110, 214, 150)
ROCK = (140, 104, 168)
ROCK_D = (100, 74, 132)


def _island(sc, x, y, z, r, seed, grass=GRASS, tree=True, fall=False, glow_col=(120, 400, 420)):
    """Floating island: grassy top disc, rocky inverted cone with a few ledges, optional tree and upward waterfall."""
    rng = np.random.default_rng(seed)
    sc.add("cyl", (r, r * 0.96, r * 0.12, 40), Mt(x, y - r * 0.06, z), grass, 0.3, mat=MAT_MATTE)
    sc.add("cyl", (r * 0.97, r * 0.18, r * 1.25, 28), Mt(x, y - r * 0.12 - r * 0.62, z), ROCK, 0.3, mat=MAT_MATTE)
    for k in range(5):
        a = rng.uniform(0, 2 * math.pi)
        rr = r * rng.uniform(0.5, 0.8)
        s = r * rng.uniform(0.18, 0.3)
        sc.add("sph", (), Mt(x + rr * math.cos(a), y - r * rng.uniform(0.3, 0.7), z + rr * math.sin(a)) @ Ms(s, s * 0.8, s), ROCK_D, 0.3, mat=MAT_MATTE)
    if tree:
        h = r * rng.uniform(0.8, 1.2)
        tx, tz = x + r * 0.25, z - r * 0.1
        sc.add("cyl", (r * 0.06, r * 0.09, h, 12), Mt(tx, y + h / 2, tz), (120, 80, 110), 0.4)
        for k, col in enumerate(((250, 150, 200), (255, 190, 220), (230, 120, 190))):
            s = r * (0.42 - 0.08 * k)
            sc.add("sph", (), Mt(tx + r * 0.1 * (k - 1), y + h + s * (0.2 + 0.5 * k), tz + r * 0.08 * (k - 1)) @ Ms(s), col, 0.35, mat=MAT_MATTE)
    if fall:   # water that falls UP from the island edge (self-lit, thinning upwards)
        a = rng.uniform(0, 2 * math.pi)
        fx, fz = x + r * 0.9 * math.cos(a), z + r * 0.9 * math.sin(a)
        for k in range(10):
            w0 = r * 0.16 * (1 - k / 12)
            sc.add("cyl", (w0, w0 * 0.92, r * 0.5, 16), Mt(fx, y + r * 0.25 + k * r * 0.5, fz), glow_col, 0.3, mat=MAT_EMIT, shadow=False)


def _giant_brick(sc, x, y, z, s, col, rot=(0, 0, 0)):
    """Toy brick the size of a building (studs on top), tilted, floating."""
    M = Mt(x, y, z) @ My(rot[1]) @ Mx(rot[0]) @ Mz(rot[2])
    sc.add("box", (4 * s, 2.4 * s, 2 * s, 0.12 * s), M, col, 0.8)
    for i in range(4):
        for j in range(2):
            sc.add("cyl", (0.6 * s, 0.6 * s, 0.4 * s, 20), M @ Mt((i - 1.5) * s, 1.4 * s, (j - 0.5) * s), col, 0.8)


def _stairs(sc, x, y, z, n, step, rise, turn, col):
    """Floating spiral staircase winding up into the sky."""
    for k in range(n):
        a = math.radians(turn * k)
        r = step * 3.2
        px, pz = x + r * math.cos(a), z + r * math.sin(a)
        sc.add("box", (step * 2.6, step * 0.35, step * 1.1, step * 0.08), Mt(px, y + rise * k, pz) @ My(-math.degrees(a)), col, 0.6)


def _clock(sc, x, y, z, r, yaw):
    M = Mt(x, y, z) @ My(yaw)
    sc.add("cyl", (r, r, r * 0.12, 48), M @ Mx(90), (250, 236, 200), 0.5)
    sc.add("tube", (r * 1.08, r * 0.98, r * 0.18, 0, 2 * math.pi, 48), M @ Mx(90), (214, 168, 70), 0.8)
    for k in range(12):
        a = k * math.pi / 6
        sc.add("box", (r * 0.05, r * 0.16, r * 0.04, 0.0), M @ Mt(r * 0.82 * math.sin(a), r * 0.82 * math.cos(a), r * 0.08) @ Mz(-math.degrees(a)),
               (70, 50, 80), 0.5)
    sc.add("box", (r * 0.06, r * 0.55, r * 0.04, 0.0), M @ Mz(-35) @ Mt(0, r * 0.27, r * 0.1), (70, 50, 80), 0.5)
    sc.add("box", (r * 0.05, r * 0.75, r * 0.04, 0.0), M @ Mz(110) @ Mt(0, r * 0.37, r * 0.12), (70, 50, 80), 0.5)


def dream(sc):
    """Tiko's island at the origin (top y = 0), the dream world around it - most of it in front of him (-z)."""
    # Tiko's island: grass top r=18 with a few glowing flowers and a pebble path
    sc.add("cyl", (18.0, 17.4, 1.6, 64), Mt(0, -0.8, 0), GRASS, 0.3, mat=MAT_GRASS, layer=0)
    sc.add("cyl", (17.6, 3.0, 26.0, 40), Mt(0, -1.6 - 13.0, 0), ROCK, 0.3, mat=MAT_MATTE)
    rng = np.random.default_rng(7)
    for k in range(9):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(9.0, 15.0)
        x, z = rr * math.cos(a), rr * math.sin(a)
        if z < -6 and abs(x) < 8:
            continue
        col = [(330, 180, 420), (180, 360, 380), (380, 300, 160)][k % 3]
        sc.add("cyl", (0.12, 0.12, 2.0, 8), Mt(x, 1.0, z), (90, 160, 110), 0.5)
        sc.add("sph", (), Mt(x, 2.3, z) @ Ms(0.65, 0.5, 0.65), col, 0.3, mat=MAT_EMIT, shadow=False)
    for k in range(6):
        a = rng.uniform(0, 2 * math.pi)
        s = rng.uniform(1.2, 2.2)
        sc.add("sph", (), Mt(11 * math.cos(a) + 4, -4.0 - 3 * k, 11 * math.sin(a)) @ Ms(s * 2, s * 1.4, s * 2), ROCK_D, 0.3, mat=MAT_MATTE)
    # floating islands at many distances (depth layering)
    specs = [(-70, 18, -120, 16, 1, True, False), (60, 36, -170, 22, 2, True, True), (-150, 70, -300, 34, 3, True, True),
             (170, 10, -320, 30, 4, True, False), (30, 110, -460, 44, 5, True, True), (-280, 30, -520, 50, 6, False, True),
             (300, 90, -620, 60, 8, True, True), (-40, -40, -260, 26, 9, False, False), (120, 160, -760, 70, 10, True, False)]
    for x, y, z, r, seed, tree, fall in specs:
        _island(sc, x, y, z, r, seed, tree=tree, fall=fall)
    # giant floating toy bricks (scale: one stud is bigger than Tiko)
    _giant_brick(sc, -120, 120, -380, 14, (230, 60, 70), rot=(12, 25, -18))
    _giant_brick(sc, 140, 60, -240, 8, (60, 150, 230), rot=(-20, -30, 14))
    _giant_brick(sc, 40, 230, -620, 20, (250, 200, 50), rot=(25, 10, 30))
    # spiral staircase rising from the near island into the sky
    _stairs(sc, -70, 22, -120, 34, 4.0, 3.2, 21, (250, 240, 230))
    # the giant clock hanging in the sky
    _clock(sc, 210, 260, -700, 70, -20)
    # sea of clouds far below
    rng = np.random.default_rng(11)
    for k in range(70):
        x, z = rng.uniform(-900, 900), rng.uniform(-1100, 200)
        s = rng.uniform(40, 110)
        col = [(250, 214, 236), (236, 200, 240), (255, 230, 240)][k % 3]
        sc.add("sph", (), Mt(x, -170 + rng.uniform(-20, 20), z) @ Ms(s * 1.6, s * 0.45, s * 1.6), col, 0.2, mat=MAT_MATTE, shadow=False)
    # the giant moon (self-lit) with soft craters, and its ring
    sc.add("sph", (), Mt(*MOON) @ Ms(MOON_R), (330, 300, 360), 0.3, mat=MAT_EMIT, shadow=False)
    for k, (dx, dy, s) in enumerate(((-60, 50, 40), (70, -30, 55), (10, 110, 28), (-90, -80, 34))):
        sc.add("sph", (), Mt(MOON[0] + dx, MOON[1] + dy, MOON[2] + MOON_R * 0.92) @ Ms(s, s, s * 0.3), (280, 250, 320), 0.3, mat=MAT_EMIT, shadow=False)
    sc.add("tube", (MOON_R * 1.75, MOON_R * 1.55, 2.0, 0, 2 * math.pi, 96), Mt(*MOON) @ Mx(78) @ Mz(-18), (290, 220, 320), 0.3,
           mat=MAT_EMIT, shadow=False)


def dream_motes(sc, t, owner="mote"):
    """Floating light motes and little glowing jellyfish lanterns drifting upwards near Tiko (depth + life)."""
    rng = np.random.default_rng(5)
    for k in range(40):
        x0, y0, z0 = rng.uniform(-40, 40), rng.uniform(-10, 40), rng.uniform(-70, 20)
        sp = rng.uniform(0.6, 1.6)
        y = y0 + ((t * sp * 2.0) % 50) - 10
        x = x0 + 1.5 * math.sin(t * 0.7 + k)
        if abs(x) < 6 and abs(z0) < 6 and y < 14:
            continue
        s = rng.uniform(0.18, 0.4)
        sc.add("sph", (), Mt(x, y, z0) @ Ms(s), (460, 380, 520), 0.3, owner=owner, mat=MAT_EMIT, shadow=False)
    for k, (x, y, z) in enumerate(((-24, 16, -40), (20, 24, -55), (-8, 30, -80), (34, 12, -30))):
        yy = y + 2.0 * math.sin(t * 1.3 + k)
        sc.add("sph", (), Mt(x, yy, z) @ Ms(2.2, 1.6, 2.2), (300, 200, 380), 0.3, owner=owner, mat=MAT_EMIT, shadow=False)
        for j in range(5):
            a = j * 2 * math.pi / 5
            sc.add("cyl", (0.12, 0.05, 3.2, 6), Mt(x + 1.2 * math.cos(a), yy - 2.4 + 0.3 * math.sin(t * 3 + j), z + 1.2 * math.sin(a)),
                   (240, 170, 330), 0.3, owner=owner, mat=MAT_EMIT, shadow=False)


# ================================================================ EP003 additions
LAMP = np.array([2.0, 23.4, 2.0])        # the moon lamp hanging from the ceiling above the rug
LAMP_R = 2.0
LAMP_ON = [True]                         # set builders read this (night/evening sets: lit, morning set: off)


def moon_lamp(sc):
    lit = LAMP_ON[0]
    sc.add("cyl", (0.08, 0.08, ROOM["h"] - LAMP[1] - LAMP_R + 0.2, 6), Mt(LAMP[0], (ROOM["h"] + LAMP[1] + LAMP_R) / 2, LAMP[2]),
           (230, 230, 230), 0.6, shadow=False)
    col = (420, 380, 300) if lit else (236, 228, 196)
    sc.add("sph", (), Mt(*LAMP) @ Ms(LAMP_R), col, 0.35, mat=MAT_EMIT if lit else MAT_MATTE, shadow=not lit)
    for dx, dy, dz, s in ((-0.7, 0.5, 1.75, 0.45), (0.6, -0.6, 1.8, 0.35), (0.2, 0.9, -1.8, 0.4), (-1.6, -0.3, 1.0, 0.3)):
        sc.add("sph", (), Mt(LAMP[0] + dx, LAMP[1] + dy, LAMP[2] + dz) @ Ms(s, s, s * 0.4), (360, 320, 250) if lit else (210, 200, 170), 0.35,
               mat=MAT_EMIT if lit else MAT_MATTE, shadow=False)


def bedroom_lit(sc):
    LAMP_ON[0] = True
    bedroom(sc)


def bedroom_day(sc):
    LAMP_ON[0] = False
    bedroom(sc)
    LAMP_ON[0] = True


L_EVE = Light(key=(0.55, 0.6, 0.45), key_col=(1.0, 0.78, 0.55), key_i=1.35,             # warm bedside lamp + dusk
              fill=(-0.6, 0.3, 0.6), fill_col=(0.6, 0.62, 1.0), fill_i=0.7,
              rim=(-0.5, 0.4, -0.7), rim_col=(0.9, 0.6, 0.9), rim_i=0.9,
              sky=(0.5, 0.45, 0.6), ground=(0.24, 0.18, 0.18), amb_i=0.75,
              env_top=(0.45, 0.4, 0.6), env_hor=(0.7, 0.5, 0.5), env_bot=(0.16, 0.12, 0.12), exposure=0.78, shadow_extent=48)
SKY_EVE = staticmethod(kit._grad_sky((0.2, 0.16, 0.42), (0.95, 0.52, 0.42), (0.1, 0.08, 0.12)))
L_MORN = Light(key=(-0.4, 0.7, 0.55), key_col=(1.0, 0.93, 0.8), key_i=1.7,               # morning sun through the window
               fill=(0.6, 0.3, 0.6), fill_col=(0.75, 0.85, 1.0), fill_i=0.8,
               rim=(0.3, 0.5, -0.8), rim_col=(1.0, 0.9, 0.75), rim_i=0.9,
               sky=(0.6, 0.66, 0.8), ground=(0.32, 0.26, 0.22), amb_i=0.95,
               env_top=(0.6, 0.7, 0.9), env_hor=(0.85, 0.8, 0.7), env_bot=(0.25, 0.2, 0.18), exposure=0.86, shadow_extent=48)
SKY_MORN = staticmethod(kit._grad_sky((0.42, 0.62, 0.95), (0.95, 0.88, 0.75), (0.3, 0.3, 0.3)))

# ---------------------------------------------------------------- the crayon drawing (clue)


def drawing_img(w=600, h=800):
    """Her crayon drawing: two figures (red hoodie + pink) holding hands on a staircase that goes up to a moon."""
    import cv2
    img = np.full((h, w, 3), (236, 244, 250), np.uint8)
    rng = np.random.default_rng(4)

    def crayon(pts, col, th=9):
        pts = np.array(pts, np.float32)
        for k in range(3):
            j = (pts + rng.normal(0, 2.2, pts.shape)).astype(np.int32)
            cv2.polylines(img, [j], False, col, th - 3 * k, cv2.LINE_AA)
    cv2.circle(img, (430, 150), 92, (90, 214, 250), -1, cv2.LINE_AA)                        # moon (yellow, BGR)
    cv2.circle(img, (468, 130), 80, (236, 244, 250), -1, cv2.LINE_AA)                       # crescent bite
    for k in range(7):                                                                       # staircase
        x0, y0 = 70 + 62 * k, 720 - 68 * k
        crayon([(x0, y0), (x0, y0 - 68), (x0 + 62, y0 - 68)], (60, 120, 200), 10)
    for x, y in ((80, 90), (200, 60), (300, 180), (540, 330), (150, 230)):                    # stars
        crayon([(x - 14, y), (x + 14, y)], (60, 190, 240), 6)
        crayon([(x, y - 14), (x, y + 14)], (60, 190, 240), 6)

    def figure(cx, base, body_col, head_col, hair_col, tall):
        hh = 34 if tall else 28
        cv2.circle(img, (cx, base - (150 if tall else 118)), hh, head_col, -1, cv2.LINE_AA)
        cv2.circle(img, (cx, base - (150 if tall else 118)), hh, (40, 40, 40), 3, cv2.LINE_AA)
        top = base - (112 if tall else 86)
        cv2.rectangle(img, (cx - 30, top), (cx + 30, base - 44), body_col, -1)
        crayon([(cx - 14, base - 44), (cx - 16, base)], (40, 40, 40), 8)
        crayon([(cx + 14, base - 44), (cx + 16, base)], (40, 40, 40), 8)
        crayon([(cx - 60, base - 150 - hh + 4) if False else (cx - 34, top + 10), (cx - 58, top + 50)], body_col, 10)
        crayon([(cx + 34, top + 10), (cx + 58, top + 50)], body_col, 10)
        crayon([(cx - 30, base - (150 if tall else 118) - hh + 6), (cx + 30, base - (150 if tall else 118) - hh + 6)], hair_col, 12)
    figure(260, 520, (60, 60, 220), (90, 200, 250), (30, 40, 70), True)                      # Tiko (red hoodie, cap)
    figure(360, 452, (180, 120, 250), (90, 200, 250), (80, 200, 240), False)                  # her (pink, blonde)
    crayon([(318, 436), (300, 440)], (90, 200, 250), 8)                                       # holding hands
    crayon([(500, 610), (520, 590), (540, 610), (520, 640), (500, 610)], (110, 90, 240), 8)   # little heart
    return img


_DRAW = []


def paper_overlay(img, cam, corners_world):
    """Warps the crayon drawing onto a paper quad (world corners: top-left, top-right, bottom-right, bottom-left)."""
    import cv2
    if not _DRAW:
        _DRAW.append(drawing_img())
    src = _DRAW[0]
    pts = []
    for c in corners_world:
        (x, y), z = cam.world_to_screen(np.asarray(c, float))
        if z <= 0.2:
            return img
        pts.append((x, y))
    hs, ws = src.shape[:2]
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [ws, 0], [ws, hs], [0, hs]]), np.float32(pts))
    warped = cv2.warpPerspective(src, Hm, (img.shape[1], img.shape[0]), flags=cv2.INTER_AREA)
    mask = cv2.warpPerspective(np.full((hs, ws), 255, np.uint8), Hm, (img.shape[1], img.shape[0]))
    mask = cv2.erode(mask, np.ones((3, 3), np.uint8))
    # occlusion: draw only where the render actually shows the (white, unsaturated) paper sheet, so anything in front
    # of it - a head, a hand - keeps covering the drawing
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    cand = (hsv[..., 1] < 120) & (hsv[..., 2] > 70) & (mask > 128)
    if cand.sum() < 50:
        return img
    ref = np.median(img[cand].astype(np.float32), axis=0)            # the sheet's own (lit, tinted) colour this frame
    dist = np.abs(img.astype(np.float32) - ref).max(axis=2)
    paper = ((dist < 58) & (hsv[..., 2] > 60)).astype(np.uint8) * 255
    paper = cv2.morphologyEx(paper, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    mask = cv2.GaussianBlur(cv2.bitwise_and(mask, paper), (3, 3), 0)[..., None].astype(np.float32) / 255
    shade = float(np.clip(img[mask[..., 0] > 0.5].mean() / 200.0, 0.55, 1.0)) if (mask > 0.5).any() else 1.0
    return (img * (1 - mask) + warped * mask * shade).astype(np.uint8)


def paper_prop(sc, M, owner, w=3.4, h=4.4):
    """Blank paper sheet (the drawing is warped onto it in the overlay). M: centre, local +z = front."""
    sc.add("box", (w, h, 0.05, 0.0), M, (240, 240, 236), 0.4, MAT_MATTE, owner=owner, shadow=False)


# ---------------------------------------------------------------- her dream: second island, stepping stones, the staircase
ISL_B = np.array([0.0, 0.0, -66.0])
ISL_B_R = 17.0
STONES = [(1.2, -23.5), (-1.4, -29.5), (1.0, -35.5), (-1.0, -41.5), (0.6, -47.5)]
STONE_R = 3.4
STAIR_FOOT = np.array([0.0, 0.0, -72.0])
STEP_RISE, STEP_DEPTH, STEP_W = 2.6, 4.0, 13.0


def stair_steps(n=46):
    """(centre x, top y, centre z, yaw) of each step: straight for the first steps, then curving up towards the moon."""
    out = []
    x, z, yaw = STAIR_FOOT[0], STAIR_FOOT[2] - STEP_DEPTH / 2, 0.0
    for k in range(n):
        out.append((x, STEP_RISE * (k + 1), z, yaw))
        if k >= 7:
            yaw += 2.6
        a = math.radians(yaw)
        z -= STEP_DEPTH * math.cos(a)
        x -= STEP_DEPTH * math.sin(a)
    return out


def dream_b(sc):
    """Her island with the staircase to the moon; the stepping stones from Tiko's landing island."""
    B = ISL_B
    sc.add("cyl", (ISL_B_R, ISL_B_R * 0.97, 1.6, 64), Mt(B[0], -0.8, B[2]), GRASS, 0.3, mat=MAT_GRASS, layer=0)
    sc.add("cyl", (ISL_B_R * 0.98, 3.4, 24.0, 40), Mt(B[0], -1.6 - 12.0, B[2]), ROCK, 0.3, mat=MAT_MATTE)
    for k, (x, z) in enumerate(STONES):
        sc.add("cyl", (STONE_R, STONE_R * 0.95, 0.9, 28), Mt(x, -0.45, z), (150, 222, 170), 0.3, mat=MAT_MATTE, layer=0)
        sc.add("cyl", (STONE_R * 0.92, 0.5, 4.5, 20), Mt(x, -0.9 - 2.25, z), ROCK, 0.3, mat=MAT_MATTE)
    rng = np.random.default_rng(21)
    for k in range(10):                                                         # glowing flowers on her island
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(8.0, 15.0)
        x, z = B[0] + rr * math.cos(a), B[2] + rr * math.sin(a)
        if abs(x) < 9 and z < B[2] + 2:
            continue
        if abs(x) < 4:
            continue
        col = [(420, 220, 330), (200, 360, 420), (420, 360, 180)][k % 3]
        sc.add("cyl", (0.12, 0.12, 2.0, 8), Mt(x, 1.0, z), (90, 160, 110), 0.5)
        sc.add("sph", (), Mt(x, 2.3, z) @ Ms(0.65, 0.5, 0.65), col, 0.3, mat=MAT_EMIT, shadow=False)
    cols = [C("#F4F1EA"), C("#FFD6E8"), C("#F4F1EA"), C("#D6E6FF")]
    for k, (x, ytop, z, yaw) in enumerate(stair_steps()):
        col = cols[k % len(cols)]
        if k < 5:                                                              # the first steps stand on the island
            sc.add("box", (STEP_W, ytop, STEP_DEPTH, 0.15), Mt(x, ytop / 2, z) @ My(yaw), col, 0.5)
        else:                                                                  # then floating slabs into the sky
            sc.add("box", (STEP_W, 1.1, STEP_DEPTH, 0.15), Mt(x, ytop - 0.55, z) @ My(yaw), col, 0.5)
            if k % 3 == 0:
                sc.add("sph", (), Mt(x + STEP_W * 0.55, ytop - 1.4, z) @ Ms(0.5), (460, 380, 520), 0.3, mat=MAT_EMIT, shadow=False)
    # a small rug + toy blocks at the foot of the stairs: she plays here
    sc.add("cyl", (4.2, 4.2, 0.12, 30), Mt(2.0, 0.06, -64.5), (170, 80, 130), 0.25, mat=MAT_MATTE, layer=0)
    for x, z, col in ((5.2, -62.6, C("#E63946")), (6.4, -64.8, C("#2A9D8F"))):
        box(sc, x - 0.8, 0.0, z - 0.6, x + 0.8, 1.2, z + 0.6, col, 0.8)


def dream_full(sc):
    dream(sc)
    dream_b(sc)


# ---------------------------------------------------------------- tiny Tiko (her toy) and the camera prop
def tiny_tiko_prop(scale=0.3, face="grin"):
    import copy
    import mfig
    tiny = copy.copy(mfig.TIKO)
    tiny.scale = scale
    tiny.name = "tinytiko"

    def cb(sc, Hd, owner, hop=0.0, yaw=0.0):
        pos = (Hd @ np.array([0, 0, 0, 1.0]))[:3]
        p = kit.simple(0.0, [(0.0, face)], x=pos[0], y=pos[1] - 3.0 * scale * 0.95 + hop, z=pos[2], yaw=yaw, ground=False, still=True)
        p.update(ra=40.0 + 30 * hop, la=40.0 + 30 * hop, rsplay=20, lsplay=20)
        mfig.build(sc, tiny, p, owner=owner)
    return tiny, cb


def camera_prop(sc, M, owner):
    sc.add("box", (2.4, 1.5, 1.1, 0.2), M, (40, 40, 46), 0.7, owner=owner)
    sc.add("cyl", (0.55, 0.55, 0.6, 16), M @ Mt(0.3, 0, 0.75) @ Mx(90), (20, 20, 24), 0.9, owner=owner)
    sc.add("box", (0.6, 0.35, 0.2, 0.05), M @ Mt(-0.8, 0.55, 0.55), (240, 240, 250), 0.4, owner=owner, mat=MAT_EMIT, shadow=False)


# ---------------------------------------------------------------- Tiko's own dream: the disco stage
L_DISCO = Light(key=(0.2, 0.9, 0.3), key_col=(1.0, 0.85, 1.0), key_i=1.9,
                fill=(-0.7, 0.3, 0.5), fill_col=(0.4, 0.6, 1.0), fill_i=1.0,
                rim=(0.6, 0.4, -0.7), rim_col=(1.0, 0.4, 0.8), rim_i=1.6,
                sky=(0.25, 0.15, 0.4), ground=(0.12, 0.06, 0.16), amb_i=0.55,
                env_top=(0.2, 0.1, 0.35), env_hor=(0.4, 0.15, 0.4), env_bot=(0.08, 0.04, 0.1), exposure=0.8, shadow_extent=40)
SKY_DISCO = staticmethod(kit._grad_sky((0.03, 0.01, 0.08), (0.22, 0.05, 0.28), (0.02, 0.01, 0.04)))
DISCO_PORTAL = np.array([-16.0, 8.2, -6.0])        # her door opens at the side of his stage
DISCO_PORTAL_N = np.array([0.95, 0.0, 0.32]) / np.linalg.norm([0.95, 0.0, 0.32])


def disco_portal_frame():
    n = DISCO_PORTAL_N
    return Mt(*DISCO_PORTAL) @ My(math.degrees(math.atan2(n[0], n[2])))


def disco(sc):
    """A round stage of light-up tiles floating in a starry dark, a mirror ball, speaker stacks, a crowd of plushies."""
    sc.add("cyl", (19.0, 18.0, 2.0, 64), Mt(0, -1.0, 0), (36, 30, 48), 0.6, layer=0)
    sc.add("tube", (19.4, 18.6, 0.6, 0, 2 * math.pi, 64), Mt(0, 0.05, 0) @ Mx(0), (420, 160, 520), 0.3, mat=MAT_EMIT, shadow=False)
    pal = [(420, 120, 300), (120, 300, 460), (440, 360, 120), (180, 420, 220)]
    for i in range(-4, 5):
        for j in range(-4, 5):
            x, z = i * 3.6, j * 3.6
            if x * x + z * z > 16.5 ** 2:
                continue
            col = pal[(i * 3 + j * 5) % 4] if (i + j) % 2 == 0 else (60, 40, 80)
            sc.add("box", (3.3, 0.12, 3.3, 0.05), Mt(x, 0.06, z), col, 0.3, mat=MAT_EMIT if (i + j) % 2 == 0 else MAT_TILE,
                   shadow=False, layer=0)
    # mirror ball
    sc.add("sph", (), Mt(0, 27.0, -4.0) @ Ms(3.2), (200, 200, 220), 0.95)
    for k in range(60):
        a, b = (k * 137.5) % 360, -70 + (k * 29) % 140
        u = np.array([math.cos(math.radians(b)) * math.sin(math.radians(a)), math.sin(math.radians(b)), math.cos(math.radians(b)) * math.cos(math.radians(a))])
        sc.add("box", (0.6, 0.6, 0.1, 0.0), Mt(*(np.array([0, 27.0, -4.0]) + u * 3.25)) @ My(a) @ Mx(-b), (520, 520, 560), 0.3,
               mat=MAT_EMIT, shadow=False)
    sc.add("cyl", (0.06, 0.06, 10.0, 6), Mt(0, 35.0, -4.0), (180, 180, 190), 0.6, shadow=False)
    # speaker stacks
    for sx in (-1, 1):
        for k in range(3):
            y = 2.6 + 5.2 * k
            box(sc, sx * 28 - 3, y - 2.6, -12, sx * 28 + 3, y + 2.4, -6, (30, 28, 34), 0.5)     # clear of her door's ring
            sc.add("cyl", (1.6, 1.6, 0.4, 24), Mt(sx * 28, y, -5.8) @ Mx(90), (70, 66, 80), 0.8)
            sc.add("tube", (1.9, 1.6, 0.3, 0, 2 * math.pi, 24), Mt(sx * 28, y, -5.7) @ Mx(90), (420, 140, 420), 0.3, mat=MAT_EMIT, shadow=False)
    # the crowd: rows of cheering plush bears with glow sticks (his biggest fans)
    rng = np.random.default_rng(12)
    for row in range(3):
        for k in range(11):
            x = -26 + k * 5.2 + (2.6 if row % 2 else 0)
            z = 24 + row * 6
            y = -2.0 + row * 1.4
            col = [(176, 120, 80), (210, 160, 110), (150, 100, 70)][(k + row) % 3]
            sc.add("sph", (), Mt(x, y + 2.4, z) @ Ms(2.0, 2.4, 1.8), col, 0.3, mat=MAT_MATTE)
            sc.add("sph", (), Mt(x, y + 5.6, z) @ Ms(1.6), col, 0.3, mat=MAT_MATTE)
            for sx in (-1, 1):
                sc.add("sph", (), Mt(x + sx * 1.1, y + 7.0, z) @ Ms(0.55), col, 0.3, mat=MAT_MATTE)
            sc.add("cyl", (0.18, 0.18, 2.6, 6), Mt(x + 1.8, y + 6.6, z) @ Mz(-20 + rng.uniform(-15, 15)),
                   [(120, 480, 200), (480, 140, 380), (460, 420, 120)][k % 3], 0.3, mat=MAT_EMIT, shadow=False)
    # stars
    for k in range(120):
        a = rng.uniform(0, 2 * math.pi)
        e = rng.uniform(0.05, 1.3)
        d = 300
        sc.add("sph", (), Mt(d * math.cos(e) * math.sin(a), d * math.sin(e) - 20, d * math.cos(e) * math.cos(a)) @ Ms(rng.uniform(0.5, 1.3)),
               (500, 480, 520), 0.3, mat=MAT_EMIT, shadow=False)
