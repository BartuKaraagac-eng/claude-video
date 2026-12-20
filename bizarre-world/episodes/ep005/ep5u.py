"""EP005 shared helpers: 2D effects (hearts, dark locker with vent light, clock digits, glitch), the shadow painting, the
school hallway with lockers, the portal. Module name ep5u (not act*/world*: those names belong to EP003/EP004)."""
import math
import os
import sys

import cv2
import numpy as np

sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ep004t5"))
import t10 as T            # noqa: E402
import kit                 # noqa: E402
import sysui               # noqa: E402
import world4 as W4        # noqa: E402
from kit import Mt, Mx, My, Mz, Ms, lerp   # noqa: E402
from r3d2 import MAT_EMIT, MAT_TILE, MAT_BRICK, MAT_MATTE   # noqa: E402

ss, key = T.ss, T.key


def head_c(info, name, up=0.9):
    """Head centre (world) of a built figure."""
    Hm = info.get("info", info)[name][0]["Hm"]
    return (Hm @ np.array([0, up, 0, 1.0]))[:3]


def lv(img, info, cam, name, level, style="blue", size=60, lift=2.6, shake=0.0, t=0.0, alpha=1.0):
    """Level badge right above a head (works standing, sitting or lying). shake: tremble amount (px-ish)."""
    figs = info.get("info", info)
    if name not in figs:
        return img
    p = head_c(info, name)
    if shake > 0:
        p = p + np.array([math.sin(t * 71.0) * 0.06 * shake, math.sin(t * 53.0 + 1.0) * 0.04 * shake, 0.0])
    return sysui.badge(img, cam, p, level, lift=lift, size=size, style=style, alpha=alpha)


def lv_at(img, cam, world, level, style="blue", size=60, alpha=1.0):
    return sysui.badge(img, cam, np.asarray(world, float), level, lift=0.0, size=size, style=style, alpha=alpha)


def heart(img, xy, size, alpha, col=(120, 90, 255)):
    """Small glowing heart (BGR)."""
    if alpha <= 0:
        return img
    H, W_ = img.shape[:2]
    lay = np.zeros((H, W_), np.float32)
    x, y, s = int(xy[0]), int(xy[1]), max(4, int(size))
    cv2.circle(lay, (x - s // 2, y - s // 3), s // 2, 1.0, -1, cv2.LINE_AA)
    cv2.circle(lay, (x + s // 2, y - s // 3), s // 2, 1.0, -1, cv2.LINE_AA)
    pts = np.array([[x - s, y - s // 5], [x + s, y - s // 5], [x, y + s]], np.int32)
    cv2.fillConvexPoly(lay, pts, 1.0, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay, (0, 0), s * 0.35)
    a = (lay * 0.95 + g * 0.6)[..., None] * alpha
    out = img.astype(np.float32) * (1 - np.clip(lay[..., None] * alpha, 0, 1)) + a * np.array(col, np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)


def hearts(img, cam, world, t, t0, n=7, seed=0, size=34, spread=260):
    """Hearts rising from a world point (the crowd loves the mayor)."""
    (x, y), z = cam.world_to_screen(np.asarray(world, float))
    if z <= 0.2:
        return img
    for k in range(n):
        r1, r2 = (math.sin((k + seed) * 12.9898 + s) * 43758.5453 % 1.0 for s in (1.0, 2.0))
        u = (t - t0 - k * 0.18) / 1.3
        if not 0 < u < 1:
            continue
        img = heart(img, (x + (r1 - 0.5) * spread + math.sin(u * 7 + k) * 20, y - u * 380), size * (0.7 + 0.6 * r2),
                    math.sin(u * math.pi) * 0.95)
    return img


def grade(img, amt, col=(0, 0, 0)):
    if amt <= 0:
        return img
    return np.clip(img.astype(np.float32) * (1 - amt) + np.array(col, np.float32) * amt, 0, 255).astype(np.uint8)


def tint(img, amt, col_bgr):
    """Colour cast (multiplicative + a bit of lift), e.g. the blue light of the system window on his face."""
    if amt <= 0:
        return img
    c = np.array(col_bgr, np.float32) / 255.0
    f = img.astype(np.float32)
    out = f * (1 - amt) + f * c * amt * 1.3 + c * 40 * amt
    return np.clip(out, 0, 255).astype(np.uint8)


def vents(img, amt, y0=0.30, n=4, gap=0.055, h=0.016, light=0.55, t=0.0):
    """Inside the locker: everything dark except thin horizontal slits of hallway light (the door vents)."""
    if amt <= 0:
        return img
    H, W_ = img.shape[:2]
    mask = np.zeros((H, W_), np.float32)
    for k in range(n):
        yc = int((y0 + k * gap) * H)
        cv2.rectangle(mask, (int(0.12 * W_), yc), (int(0.88 * W_), yc + int(h * H)), 1.0, -1)
    mask = cv2.GaussianBlur(mask, (0, 0), 6)
    keep = (1 - amt) + amt * (0.10 + light * mask)
    return np.clip(img.astype(np.float32) * keep[..., None], 0, 255).astype(np.uint8)


def digits(img, xy, text, size=120, col=(60, 60, 255), alpha=1.0, box=True):
    """Glowing LED clock digits (BGR colour), centred on xy."""
    if alpha <= 0:
        return img
    from PIL import Image, ImageDraw
    H, W_ = img.shape[:2]
    f = sysui.font(size)
    lay = Image.new("L", (W_, H), 0)
    d = ImageDraw.Draw(lay)
    tw = d.textlength(text, font=f)
    x, y = xy[0] - tw / 2, xy[1] - size * 0.62
    if box:
        bg = img.copy()
        cv2.rectangle(bg, (int(x - 30), int(y - 14)), (int(x + tw + 30), int(y + size * 1.2)), (16, 14, 14), -1)
        img = cv2.addWeighted(bg, 0.85 * alpha, img, 1 - 0.85 * alpha, 0)
    d.text((x, y), text, font=f, fill=255)
    m = np.asarray(lay).astype(np.float32)[..., None] / 255
    g = cv2.GaussianBlur(m, (0, 0), size * 0.12)[..., None] if m.ndim == 2 else cv2.GaussianBlur(m[..., 0], (0, 0), size * 0.12)[..., None]
    out = img.astype(np.float32) * (1 - m * alpha) + (m * 1.0 + g * 1.4) * np.array(col, np.float32) * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


def shake_img(img, amt, t):
    """Camera shake on impact (pixel offset)."""
    if amt <= 0:
        return img
    dx, dy = int(math.sin(t * 91.0) * 18 * amt), int(math.sin(t * 77.0 + 2.0) * 14 * amt)
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), borderMode=cv2.BORDER_REFLECT)


def eyes_glow(img, cam, pts, amt, col=(255, 70, 170)):
    """Two glowing eyes (the painting), BGR purple."""
    if amt <= 0:
        return img
    H, W_ = img.shape[:2]
    lay = np.zeros((H, W_), np.float32)
    for p in pts:
        (x, y), z = cam.world_to_screen(np.asarray(p, float))
        if z > 0.2:
            cv2.ellipse(lay, (int(x), int(y)), (16, 7), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay, (0, 0), 18)
    a = (lay * 1.2 + g * 3.0)[..., None] * amt
    return np.clip(img.astype(np.float32) + a * np.array(col, np.float32), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the shadow painting (seed for parts 2 and 3)
def painting(sc, x, y, z, yaw=0.0, s=1.0, owner="env"):
    """Framed painting on an easel: a tall shadow figure with a spiky crown on a dark purple ground; eyes dark (they glow
    only in the last insert, as an overlay). Faces +z (rotated by yaw). Returns the world points of the two eyes."""
    M = Mt(x, y, z) @ My(yaw) @ Ms(s)
    dk = (60, 40, 26)
    sc.add("box", (7.2, 9.6, 0.5, 0.1), M @ Mt(0, 0, 0), (176, 132, 52), 0.6, owner=owner)            # gold frame
    cv = sc.add("box", (6.4, 8.8, 0.3, 0.04), M @ Mt(0, 0, 0.12), (40, 26, 60), 0.2, owner=owner)       # canvas
    zf = 0.30

    def P(pts, col):
        sc.decal([tuple((M @ np.array([px, py, zf, 1.0]))[:3]) for px, py in pts], col, cv, 0.3, owner=owner)
    P([(-3.1, -4.3), (3.1, -4.3), (3.1, 4.3), (-3.1, 4.3)], (34, 22, 58))
    P([(-3.1, -4.3), (3.1, -4.3), (3.1, -1.0), (-3.1, -2.2)], (52, 30, 80))                       # misty ground
    body = [(-1.9, -4.3), (1.9, -4.3), (1.4, 0.6), (1.0, 1.4), (0.9, 2.2), (-0.9, 2.2), (-1.0, 1.4), (-1.4, 0.6)]
    P(body, (10, 8, 14))                                                                            # robed silhouette
    P([(-0.8, 2.1), (0.8, 2.1), (0.75, 3.1), (-0.75, 3.1)], (10, 8, 14))                            # head
    P([(-0.8, 3.0), (-0.6, 3.75), (-0.35, 3.2), (0.0, 3.9), (0.35, 3.2), (0.6, 3.75), (0.8, 3.0)], (14, 10, 20))   # crown
    P([(-3.0, -0.2), (-1.4, 0.6), (-1.4, 1.0), (-3.0, 0.6)], (10, 8, 14))                           # cape spikes
    P([(3.0, -0.2), (1.4, 0.6), (1.4, 1.0), (3.0, 0.6)], (10, 8, 14))
    eyes = [(-0.32, 2.62), (0.32, 2.62)]
    for ex, ey in eyes:
        P([(ex - 0.16, ey - 0.05), (ex + 0.16, ey - 0.05), (ex + 0.16, ey + 0.05), (ex - 0.16, ey + 0.05)], (60, 20, 70))
    for sx in (-1, 1):                                                                              # easel legs
        sc.add("box", (0.4, 14.0, 0.4, 0.05), M @ Mt(sx * 2.6, -4.6, -0.8) @ Mz(-sx * 8), dk, 0.5, owner=owner)
    sc.add("box", (0.4, 13.0, 0.4, 0.05), M @ Mt(0, -4.6, -2.6) @ Mx(18), dk, 0.5, owner=owner)
    return [tuple((M @ np.array([ex, ey, zf + 0.05, 1.0]))[:3]) for ex, ey in eyes]


# ---------------------------------------------------------------- school hallway with lockers
LK_W, LK_H, LK_D = 4.6, 15.0, 4.2          # one locker
LK_Z = -8.0                                 # back of the lockers; fronts at LK_Z + LK_D
LK_FRONT = LK_Z + LK_D
LK_COLS = [(58, 110, 170), (46, 130, 140)]
TIKO_LK = 0.0                               # Tiko's locker centre x (drawn per shot, with its moving door)


def locker_front(sc, x, col, owner="env", door_open=0.0):
    """Door with three vents and a handle; door_open = degrees (hinge on the left edge)."""
    hinge = Mt(x - LK_W / 2 + 0.1, LK_H / 2 + 0.3, LK_FRONT + 0.12) @ My(-door_open)
    D = hinge @ Mt(LK_W / 2 - 0.1, 0, 0)
    door = sc.add("box", (LK_W - 0.3, LK_H - 0.4, 0.22, 0.05), D, col, 0.5, owner=owner)
    for k in range(4):
        y = LK_H / 2 - 1.6 - k * 0.55
        sc.decal([tuple((D @ np.array([px, py - LK_H / 2 + 0.0, 0.13, 1.0]))[:3]) for px, py in
                  [(-1.3, y), (1.3, y), (1.3, y + 0.22), (-1.3, y + 0.22)]], (24, 30, 40), door, 0.3, owner=owner)
    sc.add("box", (0.3, 1.4, 0.3, 0.06), D @ Mt(LK_W / 2 - 0.8, -0.6, 0.2), (200, 204, 210), 0.9, owner=owner)


def hallway(sc):
    """Floor, back wall, a long row of lockers (gap at TIKO_LK for the animated one), posters, a clock-less wall."""
    W4.box(sc, -60, -0.8, -12, 60, 0.0, 40, (196, 190, 176), 0.4, MAT_TILE, layer=0)
    W4.box(sc, -60, 0.0, -10.0, 60, 30.0, LK_Z, (226, 214, 176), 0.3, MAT_BRICK, step=8.0)
    W4.box(sc, -60, 0.0, LK_Z, 60, 0.9, LK_Z + LK_D + 0.3, (60, 64, 72), 0.5)                     # kick plate
    for k in range(-9, 10):
        x = k * (LK_W + 0.2)
        if abs(x - TIKO_LK) < 0.1:
            continue
        col = LK_COLS[k % 2]
        W4.box(sc, x - LK_W / 2, 0.9, LK_Z, x + LK_W / 2, LK_H + 0.9, LK_FRONT, tuple(int(c * 0.8) for c in col), 0.5)
        locker_front(sc, x, col)
    W4.box(sc, -60, LK_H + 0.9, LK_Z, 60, LK_H + 1.5, LK_FRONT + 0.2, (60, 64, 72), 0.5)
    for x, c in ((-22.0, (230, 80, 70)), (9.0, (250, 196, 40)), (31.0, (80, 170, 110))):             # posters above
        W4.box(sc, x - 3, 19.0, -8.2, x + 3, 25.0, -7.9, c, 0.4)
        W4.box(sc, x - 2.2, 20.6, -7.9, x + 2.2, 21.2, -7.8, (250, 250, 246), 0.3)
        W4.box(sc, x - 1.6, 22.2, -7.9, x + 1.6, 22.8, -7.8, (250, 250, 246), 0.3)


def tiko_locker(sc, door_open=0.0, owner="lk", door=True):
    x = TIKO_LK
    W4.box(sc, x - LK_W / 2, 0.9, LK_Z, x + LK_W / 2, LK_H + 0.9, LK_Z + 0.3, (24, 28, 34), 0.4)    # dark inside
    W4.box(sc, x - LK_W / 2, 0.9, LK_Z, x - LK_W / 2 + 0.2, LK_H + 0.9, LK_FRONT, (40, 70, 110), 0.5)
    W4.box(sc, x + LK_W / 2 - 0.2, 0.9, LK_Z, x + LK_W / 2, LK_H + 0.9, LK_FRONT, (40, 70, 110), 0.5)
    W4.box(sc, x - LK_W / 2, LK_H + 0.7, LK_Z, x + LK_W / 2, LK_H + 0.9, LK_FRONT, (40, 70, 110), 0.5)
    W4.box(sc, x - LK_W / 2, 0.9, LK_Z, x + LK_W / 2, 1.1, LK_FRONT, (40, 70, 110), 0.5)
    if door:
        locker_front(sc, x, (230, 70, 60), owner=owner, door_open=door_open)  # his locker: red door


def tiko_locker_nodoor(sc, owner="lk"):
    """His locker body only (the inside view is shot through where the door would be)."""
    tiko_locker(sc, owner=owner, door=False)


# ---------------------------------------------------------------- props
def carton(sc, M, owner="carton", tilt=0.0):
    """Milk carton (white/blue, gable top). M = hand frame (world)."""
    C = M @ Mx(tilt)
    sc.add("box", (1.1, 1.8, 1.1, 0.06), C @ Mt(0, 0.9, 0), (246, 246, 244), 0.4, owner=owner)
    sc.add("box", (1.12, 0.7, 1.12, 0.04), C @ Mt(0, 0.7, 0), (60, 120, 210), 0.4, owner=owner)
    sc.add("box", (1.1, 0.5, 0.8, 0.04), C @ Mt(0, 2.0, 0) @ Mx(45) @ Ms(1, 0.7, 0.7), (246, 246, 244), 0.4, owner=owner)


def controller(sc, M, owner="pad"):
    """Game pad (own shape): dark body, two grips, two coloured buttons."""
    sc.add("box", (2.4, 0.5, 1.2, 0.2), M, (44, 46, 54), 0.6, owner=owner)
    for sx in (-1, 1):
        sc.add("box", (0.8, 0.5, 1.3, 0.25), M @ Mt(sx * 1.1, -0.05, -0.45) @ My(sx * 12), (44, 46, 54), 0.6, owner=owner)
    sc.add("sph", (), M @ Mt(0.6, 0.3, 0.1) @ Ms(0.16), (220, 60, 60), 0.9, owner=owner)
    sc.add("sph", (), M @ Mt(0.85, 0.3, -0.15) @ Ms(0.16), (60, 200, 90), 0.9, owner=owner)
    sc.add("cyl", (0.2, 0.2, 0.2, 10), M @ Mt(-0.6, 0.3, 0.0), (20, 20, 24), 0.6, owner=owner)


def tv(sc, x, y, z, yaw, glow=1.0, col=(90, 160, 255), owner="tv"):
    M = Mt(x, y, z) @ My(yaw)
    sc.add("box", (9.0, 5.6, 0.6, 0.1), M, (24, 24, 28), 0.6, owner=owner)
    c = tuple(int(v * glow) for v in col)
    sc.add("box", (8.2, 4.8, 0.1, 0.02), M @ Mt(0, 0, 0.32), c, 0.2, owner=owner, mat=MAT_EMIT if glow > 0.05 else 0, shadow=False)
    sc.add("box", (6.0, 0.6, 2.4, 0.1), M @ Mt(0, -3.2, -0.4), (40, 40, 44), 0.6, owner=owner)


def portal(sc, x, z, r, y=0.02, t=0.0, owner="portal"):
    """A hole in the floor: black centre, purple glowing rim, slow spin of light bits."""
    if r <= 0.05:
        return
    sc.add("cyl", (r, r, 0.05, 40), Mt(x, y + 0.03, z), (4, 2, 8), 0.0, owner=owner, shadow=False)
    sc.add("tube", (r + 0.35, r, 0.12, 0.0, 2 * math.pi, 40), Mt(x, y + 0.06, z) @ Mx(90), (360, 120, 560), 0.2,
           owner=owner, mat=MAT_EMIT, shadow=False)
    for k in range(10):
        a = k * 0.63 + t * 2.4
        rr = r * (0.35 + 0.5 * ((k * 0.37) % 1))
        sc.add("sph", (), Mt(x + rr * math.cos(a), y + 0.1, z + rr * math.sin(a)) @ Ms(0.18), (300, 120, 480), 0.2, owner=owner,
               mat=MAT_EMIT, shadow=False)


# ---------------------------------------------------------------- V2 (11.12.): a livelier, warmer world
def vivid(img, sat=1.2, warm=0.04):
    """Warmer, more saturated look for the day scenes (the world read 'bleak' in V1). Applied to the 3D image only,
    before badges / windows / captions are drawn."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * sat + 6, 0, 255)
    out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    out[..., 2] *= 1 + warm                      # a touch more red
    out[..., 0] *= 1 - warm * 0.8                # a touch less blue
    return np.clip(out, 0, 255).astype(np.uint8)


class Vivid:
    """Mixin: every overlays() of a subclass gets the vivid grade on the rendered image first."""
    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        f = cls.__dict__.get("overlays")
        if f is not None and not getattr(f, "_viv", False):
            def ov(self, img, t, info, _f=f):
                return _f(self, vivid(img), t, info)
            ov._viv = True
            cls.overlays = ov

    def overlays(self, img, t, info):
        return vivid(img)
    overlays._viv = True


FLAG_COLS = [(232, 70, 90), (250, 200, 40), (60, 160, 230), (90, 190, 110), (240, 120, 180), (250, 140, 50)]


def bunting(sc, a, b, sag=1.6, n=14, size=0.9):
    """A string of little triangular flags from a to b (world points), sagging in the middle."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    yaw = math.degrees(math.atan2(d[0], d[2]))
    for i in range(n + 1):
        u = i / n
        p = a + d * u + np.array([0, -sag * 4 * u * (1 - u), 0])
        if i < n:
            q = a + d * (u + 1 / n) + np.array([0, -sag * 4 * (u + 1 / n) * (1 - u - 1 / n), 0])
            m = (p + q) / 2
            ln = float(np.linalg.norm(q - p))
            sc.add("cyl", (0.05, 0.05, ln, 4), Mt(*m) @ My(yaw) @ Mx(90), (240, 240, 236), 0.3, shadow=False)
        if 0 < i < n:
            sc.add("box", (size, size, 0.06, 0.02), Mt(*p) @ My(yaw + 90) @ Mt(0, -size * 0.55, 0) @ Mz(45) @ Ms(1.0, 1.0, 1.0),
                   FLAG_COLS[i % len(FLAG_COLS)], 0.4, shadow=False)


def balloons(sc, x, y, z, n=5, seed=0, t=0.0):
    rng = np.random.default_rng(seed)
    for k in range(n):
        dx, dz = rng.uniform(-1.4, 1.4), rng.uniform(-1.0, 1.0)
        h = 5.0 + rng.uniform(0, 2.5)
        sw = 0.25 * math.sin(t * 1.3 + k)
        top = (x + dx + sw, y + h, z + dz)
        sc.add("cyl", (0.03, 0.03, h, 4), Mt((x + top[0]) / 2, y + h / 2, (z + top[2]) / 2) @ Mz(-math.degrees(math.atan2(dx + sw, h)))
               @ Mx(math.degrees(math.atan2(dz, h))), (230, 230, 230), 0.3, shadow=False)
        sc.add("sph", (), Mt(*top) @ Mt(0, 0.9, 0) @ Ms(0.9, 1.1, 0.9), FLAG_COLS[(k + seed) % len(FLAG_COLS)], 0.85)


def town_extras(sc):
    """Kerb trees with flower beds near the action, flags over the street."""
    WY_ = T.WY
    import sets3 as S3
    for x in (-34.0, 30.0):
        W4.box(sc, x - 2.4, 0.0, 4.2, x + 2.4, WY_ + 0.5, 8.6, (176, 120, 80), 0.5)
        S3.tree(sc, x, 6.4, 0.85, col=(70, 170, 70))
        for j in range(6):
            a = j * 1.05
            sc.add("sph", (), Mt(x + 1.8 * math.cos(a), WY_ + 0.8, 6.4 + 1.6 * math.sin(a)) @ Ms(0.5), FLAG_COLS[j], 0.6)
    for x in (-44.0, -16.0, 14.0, 42.0):
        bunting(sc, (x, WY_ + 24.0, -9.4), (x + 6.0, WY_ + 24.0, 32.0), sag=2.4, n=18)
    for x0, x1 in ((-60.0, -26.0), (26.0, 60.0)):
        bunting(sc, (x0, WY_ + 20.5, -9.3), (x1, WY_ + 20.5, -9.3), sag=1.2, n=16, size=0.8)


import stages as _ST   # noqa: E402


def street_details(sc):
    """V4: the street was a flat grey plane (user: 'graue Strasse am Anfang', 'zu steril'). Worn asphalt patches, a
    zebra crossing, kerb drains, fallen leaves, darker/cracked pavement slabs, a hydrant and a
    bollard pair as foreground depth. Everything flat stays a few hundredths above the ground (no z-fighting)."""
    rng = np.random.default_rng(41)
    for k in range(9):                                                              # asphalt repairs, darker and lighter
        x, z = rng.uniform(-40, 40), rng.uniform(10, 46)
        w, d = rng.uniform(3, 8), rng.uniform(1.5, 4)
        c = (66, 70, 78) if k % 2 else (92, 95, 102)
        W4.box(sc, x, 0.1, z, x + w, 0.13, z + d, c, 0.3, MAT_MATTE, layer=0)
    for i in range(7):                                                              # zebra crossing left of the bank door
        x = -30.0 + i * 2.4
        W4.box(sc, x, 0.1, 9.5, x + 1.3, 0.15, 21.5, (232, 232, 226), 0.35, MAT_MATTE, layer=0)
    for x in (-22.0, 3.5, 22.0):                                                    # kerb drains
        W4.box(sc, x, 0.1, 8.0, x + 2.6, 0.16, 9.2, (40, 42, 46), 0.6, layer=0)
        for j in range(5):
            W4.box(sc, x + 0.2 + j * 0.5, 0.16, 8.1, x + 0.45 + j * 0.5, 0.19, 9.1, (90, 92, 96), 0.6, layer=0)
    # (V4 test: puddles read as flat pale discs in the render -> removed)
    for k in range(40):                                                             # leaves near the trees and the kerb
        x = rng.choice([-34.0, 30.0, -12.0, 14.0]) + rng.uniform(-6, 6)
        z = rng.uniform(3.0, 11.0)
        y = (T.WY + 0.06) if z < 6.4 else 0.15
        col = [(196, 120, 40), (210, 160, 50), (170, 80, 40), (120, 140, 50)][k % 4]
        sc.add("box", (0.5, 0.05, 0.35, 0.02), Mt(x, y, z) @ My(rng.uniform(0, 180)), col, 0.3, shadow=False)
    WY_ = T.WY
    for k in range(14):                                                             # worn / cracked pavement slabs
        x, z = rng.uniform(-40, 40), rng.uniform(-6, 5.5)
        W4.box(sc, x, WY_, z, x + 2.0, WY_ + 0.04, z + 2.0, (150, 150, 152) if k % 2 else (186, 184, 178), 0.4, MAT_MATTE, layer=0)
    sc.add("cyl", (0.75, 0.75, 2.6, 14), Mt(-9.0, WY_ + 1.3, 5.6), (200, 40, 40), 0.6)               # hydrant
    sc.add("sph", (), Mt(-9.0, WY_ + 2.7, 5.6) @ Ms(0.8, 0.55, 0.8), (210, 48, 48), 0.6)
    sc.add("cyl", (0.3, 0.3, 1.6, 8), Mt(-9.0, WY_ + 1.9, 5.6) @ Mz(90), (220, 200, 60), 0.6)
    for x in (16.0, 19.0):                                                          # bollards
        sc.add("cyl", (0.6, 0.6, 3.0, 12), Mt(x, WY_ + 1.5, 6.0), (60, 64, 72), 0.5)
        sc.add("cyl", (0.65, 0.65, 0.4, 12), Mt(x, WY_ + 2.4, 6.0), (230, 200, 60), 0.5)


class Town5(Vivid, _ST.StreetShot):
    """The EP005 town: the street set plus trees, flowers and flags near the action, in the vivid grade."""
    set_name = "street5_v4b"

    def build_set(self, sc):
        super().build_set(sc)
        town_extras(sc)
        bank_extras(sc)
        street_details(sc)


def hall_extras(sc):
    """V2 hallway: pennants over the lockers, a bulletin board with notes, a team banner, stickers, a plant, bags."""
    for x0 in (-56.0, -18.0, 20.0):
        bunting(sc, (x0, 27.5, -8.6), (x0 + 36.0, 27.5, -8.6), sag=1.0, n=20, size=0.9)
    W4.box(sc, 14.0, 18.2, -8.5, 26.0, 25.8, -8.2, (176, 130, 84), 0.4, MAT_MATTE)            # cork board
    rng = np.random.default_rng(5)
    for k in range(9):
        x, y = 14.8 + (k % 3) * 3.7 + rng.uniform(0, 0.8), 19.0 + (k // 3) * 2.3 + rng.uniform(0, 0.4)
        W4.box(sc, x, y, -8.2, x + 2.4, y + 1.8, -8.1, [(250, 240, 120), (250, 250, 246), (140, 210, 240), (250, 170, 190)][k % 4], 0.3)
    W4.box(sc, -34.0, 18.6, -8.5, -12.0, 24.6, -8.2, (40, 70, 160), 0.5)                       # team banner
    W4.box(sc, -33.0, 19.4, -8.2, -13.0, 20.0, -8.1, (250, 200, 40), 0.5)
    W4.box(sc, -33.0, 23.2, -8.2, -13.0, 23.8, -8.1, (250, 200, 40), 0.5)
    for k, (x, y) in enumerate(((-9.4, 11.0), (-4.6, 7.0), (5.0, 12.4), (9.6, 9.0), (14.0, 12.0), (-14.2, 6.0))):   # stickers
        sc.add("cyl", (0.6, 0.6, 0.06, 14), Mt(x, y, LK_FRONT + 0.16) @ Mx(90), FLAG_COLS[k], 0.4, shadow=False)
    sc.add("cyl", (1.3, 1.0, 2.4, 16), Mt(-26.0, 1.2, -1.6), (200, 110, 70), 0.5)                # plant
    for j in range(7):
        a = j * 0.9
        sc.add("sph", (), Mt(-26.0 + 1.1 * math.cos(a), 3.6 + 0.8 * (j % 3), -1.6 + 1.0 * math.sin(a)) @ Ms(1.0, 1.4, 1.0),
               (60, 160, 70), 0.4)
    for x, col in ((-14.0, (230, 120, 40)), (12.5, (120, 80, 200))):                            # bags by the lockers
        sc.add("box", (2.2, 2.6, 1.4, 0.4), Mt(x, 1.3, LK_FRONT + 1.0) @ My(12), col, 0.5)
        sc.add("box", (1.6, 1.0, 0.3, 0.2), Mt(x, 1.0, LK_FRONT + 1.8) @ My(12), tuple(int(c * 0.8) for c in col), 0.5)


def beanie(sc, x, y, z, tilt=12.0, yaw=0.0, owner="hat"):
    """V2: the man's blue beanie as a readable hat (dome, folded cuff, pom-pom) - V1's squashed sphere read as a blob.
    (x, y, z) = centre of the bottom of the cuff on the ground."""
    B = Mt(x, y, z) @ My(yaw) @ Mz(tilt)
    sc.add("cyl", (1.32, 1.32, 0.62, 24), B @ Mt(0, 0.31, 0), (30, 70, 128), 0.5, owner=owner)            # folded cuff
    for k in range(10):                                                                                     # knit ribs
        a = k * 0.628
        sc.add("box", (0.12, 0.6, 0.08, 0.02), B @ Mt(1.33 * math.cos(a), 0.31, 1.33 * math.sin(a)) @ My(-math.degrees(a)),
               (22, 56, 104), 0.4, owner=owner, shadow=False)
    sc.add("sph", (), B @ Mt(0, 0.62, 0) @ Ms(1.22, 1.15, 1.22), (42, 93, 158), 0.5, owner=owner)          # dome
    sc.add("sph", (), B @ Mt(0, 1.95, 0) @ Ms(0.5), (236, 236, 240), 0.4, owner=owner)                    # pom-pom


# ---------------------------------------------------------------- V3: lived-in details (reference comparison, ANALYSE.md 5.1-5.3)
def bank_extras(sc):
    """The bank front was a bare stone wall behind Tiko: a level leaderboard and a poster right beside the door, glowing wall
    lanterns, potted trees, a bench further out. Door x -4..4, front z -10."""
    WY_ = T.WY
    zf = -10.0
    for sx in (-1, 1):
        x = sx * 6.3                                                                                              # lantern
        W4.box(sc, x - 0.25, WY_ + 14.4, zf, x + 0.25, WY_ + 14.8, zf + 1.4, (40, 36, 34), 0.6)
        W4.box(sc, x - 0.8, WY_ + 14.8, zf + 0.6, x + 0.8, WY_ + 15.3, zf + 2.2, (40, 36, 34), 0.6)
        sc.add("sph", (), Mt(x, WY_ + 14.0, zf + 1.4) @ Ms(0.7, 0.9, 0.7), (440, 350, 200), 0.5, mat=MAT_EMIT, shadow=False)
        x2 = sx * 18.0                                                                                            # potted tree
        sc.add("cyl", (1.3, 1.0, 2.6, 16), Mt(x2, WY_ + 1.3, zf + 2.2), (120, 70, 50), 0.5)
        sc.add("cyl", (0.18, 0.18, 2.6, 8), Mt(x2, WY_ + 3.9, zf + 2.2), (90, 60, 40), 0.6)
        sc.add("sph", (), Mt(x2, WY_ + 6.0, zf + 2.2) @ Ms(1.7), (60, 150, 70), 0.4)
    # leaderboard left of the door (the rule in the world): dark green, gold frame, coloured bars, the last one red and short
    x0, x1 = -13.6, -6.4
    W4.box(sc, x0, WY_ + 4.0, zf, x1, WY_ + 12.6, zf + 0.5, (40, 64, 54), 0.5, MAT_MATTE)
    W4.box(sc, x0 - 0.3, WY_ + 12.6, zf, x1 + 0.3, WY_ + 13.3, zf + 0.7, (196, 156, 60), 0.6)
    W4.box(sc, x0 - 0.3, WY_ + 3.4, zf, x1 + 0.3, WY_ + 4.0, zf + 0.7, (196, 156, 60), 0.6)
    for r, (w, col) in enumerate(((6.2, (250, 200, 40)), (5.4, (230, 230, 230)), (4.6, (210, 150, 90)),
                                  (3.8, (120, 190, 240)), (3.0, (120, 190, 240)), (1.0, (230, 70, 70)))):
        y = WY_ + 11.6 - r * 1.3
        W4.box(sc, x0 + 0.5, y - 0.4, zf + 0.5, x0 + 0.5 + w, y + 0.4, zf + 0.7, col, 0.5)
    # poster right of the door: blue with a gold star and a white band
    x0, x1 = 6.4, 12.6
    W4.box(sc, x0, WY_ + 4.0, zf, x1, WY_ + 12.6, zf + 0.35, (40, 80, 170), 0.5, MAT_MATTE)
    cx, cy = (x0 + x1) / 2, WY_ + 9.4
    for k in range(5):
        a = math.radians(90 + k * 72)
        sc.add("sph", (), Mt(cx + 1.5 * math.cos(a), cy + 1.5 * math.sin(a), zf + 0.45) @ Ms(0.75, 0.75, 0.2), (250, 200, 40), 0.6)
    sc.add("sph", (), Mt(cx, cy, zf + 0.45) @ Ms(1.2, 1.2, 0.2), (250, 200, 40), 0.6)
    W4.box(sc, x0 + 0.8, WY_ + 5.0, zf + 0.35, x1 - 0.8, WY_ + 6.0, zf + 0.5, (250, 250, 250), 0.6)
    # bench
    W4.box(sc, 15.0, WY_ + 2.6, zf + 1.4, 21.0, WY_ + 3.1, zf + 3.6, (150, 96, 58), 0.5)
    W4.box(sc, 15.0, WY_ + 3.1, zf + 1.2, 21.0, WY_ + 5.4, zf + 1.6, (150, 96, 58), 0.5)
    for x in (15.5, 20.5):
        W4.box(sc, x - 0.3, WY_, zf + 1.6, x + 0.3, WY_ + 2.6, zf + 3.4, (50, 50, 56), 0.6)


def room_extras(sc, night=True):
    """His room: wainscot (second material), fairy lights over the bed (warm points at night), two photo frames, a plant,
    a backpack by the bed. Room: x -26..26, z -18..14, h 26; bed x 6..22, z -17..-7."""
    R0, X1 = -18.0, 26.0
    W4.box(sc, -26.0, 0.0, R0, X1, 7.0, R0 + 0.35, (236, 226, 204), 0.5)                                       # wainscot
    W4.box(sc, -26.0, 7.0, R0, X1, 7.5, R0 + 0.6, (170, 120, 80), 0.6)                                         # rail
    W4.box(sc, X1 - 0.35, 0.0, -18.0, X1, 7.0, 14.0, (236, 226, 204), 0.5)
    W4.box(sc, X1 - 0.6, 7.0, -18.0, X1, 7.5, 14.0, (170, 120, 80), 0.6)
    cols = [(420, 300, 160), (420, 220, 200), (300, 380, 220), (220, 300, 420)] if night else \
           [(250, 210, 140), (250, 170, 160), (200, 240, 170), (170, 200, 250)]
    for k in range(17):                                                                                         # fairy lights
        u = k / 16
        x = lerp(4.0, 25.0, u)
        y = 22.5 - 1.6 * math.sin(math.pi * (u * 3 % 1.0))
        sc.add("sph", (), Mt(x, y, R0 + 0.8) @ Ms(0.32), cols[k % 4], 0.5, mat=MAT_EMIT if night else 0, shadow=False)
        if k < 16:
            sc.add("cyl", (0.05, 0.05, 1.35, 4), Mt(x + 0.65, y - 0.1, R0 + 0.75) @ Mz(90), (40, 40, 40), 0.6, shadow=False)
    for fx, fy, col in ((-14.0, 15.5, (230, 120, 90)), (-8.5, 17.0, (90, 170, 210))):                          # photo frames
        W4.box(sc, fx - 2.0, fy - 1.6, R0, fx + 2.0, fy + 1.6, R0 + 0.4, (60, 44, 34), 0.6)
        W4.box(sc, fx - 1.6, fy - 1.2, R0 + 0.4, fx + 1.6, fy + 1.2, R0 + 0.5, col, 0.5, MAT_MATTE)
    sc.add("cyl", (1.2, 0.9, 2.4, 16), Mt(-8.6, 1.2, -15.8), (210, 110, 70), 0.5)                              # plant
    for k in range(6):
        a = k * 1.05
        sc.add("sph", (), Mt(-8.6 + 0.9 * math.cos(a), 3.6 + 0.5 * (k % 2), -15.8 + 0.9 * math.sin(a)) @ Ms(1.0, 0.6, 1.0),
               (60, 150, 70), 0.4)
    W4.box(sc, 3.2, 0.0, -10.5, 5.6, 3.8, -8.4, (40, 110, 180), 0.5, MAT_MATTE)                                 # backpack
    W4.box(sc, 3.0, 0.8, -8.6, 5.8, 2.6, -8.0, (30, 90, 150), 0.5, MAT_MATTE)


class Town5Dusk(Town5):
    """V3: the walk home is in the evening (light tells the time: day rule -> evening -> night threat)."""
    set_name = "street5_v4b_dusk"
    light = kit.L_DUSK
    sky = kit.SKY_DUSK


# ---------------------------------------------------------------- V3: end card (user request: monster fades into "PART 2")
@sysui._bgr
def part2_card(img, k, t=0.0, title="THE WEAKEST HUMAN"):
    """k 0..1: the monster image stays visible under a dark veil (transparent cross-fade), the card scales in.
    Small yellow title, big white PART, huge red-gold 2 with a glow. Kept out of the caption zone (y < 1280)."""
    from PIL import Image, ImageDraw
    k = float(np.clip(k, 0.0, 1.0))
    if k <= 0:
        return img
    h, w = img.shape[:2]
    out = (img.astype(np.float32) * (1 - 0.45 * k)).astype(np.uint8)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    s = 0.86 + 0.14 * (1 - (1 - k) ** 3)
    pulse = 1.0 + 0.025 * math.sin(t * 6.0) * k

    def text(cy, txt, size, fill, stroke, sw):
        f = sysui.font(max(8, int(size * s)))
        bb = d.textbbox((0, 0), txt, font=f, stroke_width=sw)
        d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f, fill=fill,
               stroke_width=sw, stroke_fill=stroke)
    text(250, title, 62, (255, 214, 60, 255), (20, 14, 30, 255), 6)
    text(420, "PART", 210, (255, 255, 255, 255), (20, 14, 30, 255), 12)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow)
    gd = ImageDraw.Draw(glow)
    f2 = sysui.font(int(400 * s * pulse))
    bb = gd.textbbox((0, 0), "2", font=f2, stroke_width=16)
    xy = ((w - (bb[2] - bb[0])) / 2 - bb[0], 700 - (bb[3] - bb[1]) / 2 - bb[1])
    gd.text(xy, "2", font=f2, fill=(255, 40, 70, 255), stroke_width=16, stroke_fill=(255, 200, 50, 255))
    g = np.asarray(glow).astype(np.float32) / 255
    halo = cv2.GaussianBlur(g, (0, 0), 28) * np.array([1.0, 0.3, 0.4, 1.0], np.float32) * 1.6
    L = np.asarray(lay).astype(np.float32) / 255
    a2 = g[..., 3:4]
    comb = np.concatenate([L[..., :3] * L[..., 3:4] * (1 - a2) + g[..., :3] * a2, np.clip(L[..., 3:4] + a2, 0, 1)], 2)
    comb[..., :3] /= np.maximum(comb[..., 3:4], 1e-4)
    base = out.astype(np.float32) / 255
    base = np.clip(base + halo[..., :3] * halo[..., 3:4] * 0.55 * k, 0, 1)
    a = comb[..., 3:4] * k
    res = base * (1 - a) + comb[..., :3] * a
    return (np.clip(res, 0, 1) * 255).astype(np.uint8)
