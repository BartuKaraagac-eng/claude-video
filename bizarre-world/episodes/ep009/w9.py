"""EP009 world "Everyone Has a Price": price tags over every head (pay it -> SOLD -> they're yours for a day), the city bus,
cash, the juice box, the backpack, the billionaire. Built only for what the story needs (REGELN K14). Reuses the EP005 street
(ep5u.Town5) with the EP008 day film look. Hook previews: H1 (bus U-turn), H5 (sister sells herself for a juice box),
H3 (a million dollars thrown at Tiko), Z (Tiko at the bus stop: "Mine says zero")."""
import math
import os
import sys
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

_EPS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _d in ("ep005", "ep004t5"):
    if os.path.join(_EPS, _d) not in sys.path:
        sys.path.append(os.path.join(_EPS, _d))

import kit                  # noqa: E402
import core                 # noqa: E402
import cast_ext             # noqa: E402
import motion as M          # noqa: E402
import mfig                 # noqa: E402
import ep5u as E            # noqa: E402
import t10 as T             # noqa: E402
from kit import TIKO, SISTER, KID, stand, simple, lerp, Mt, Mx, My, Ms   # noqa: E402
from mfig import C          # noqa: E402
from r3d2 import Mz, MAT_GLASS, MAT_EMIT, MAT_MATTE   # noqa: E402

ss, _cam = T.ss, T._cam
WY = kit.SE.WALK_Y
ROAD_Y = 0.1
FONT = os.path.join(os.path.dirname(kit.__file__), "fonts", "InterDisplay-ExtraBold.otf")


def named(fig, name):
    import copy
    f = copy.copy(fig)
    f.name = name
    return f


LADY = named(mfig.TELLER, "lady")
BILL = cast_ext._fig("bill", "#202026", "#1A1A20", "swept", C("#F4F4F6"), brows=C("#F4F4F6"), torso_print=("shirt_tie",),
                     face_extra=("wrinkles",), feet=(16, 16, 18))
PASSER = named(kit.PASSER1, "passer") if hasattr(kit, "PASSER1") else named(mfig.WORKER, "passer")
GRAN2 = named(cast_ext.CAST.get("hippie", mfig.WORKER), "gran2")

# ================================================================ price tags (UI over the heads)
TAG_PAPER = (244, 248, 250)        # BGR
TAG_INK = (40, 40, 44)
TAG_GREEN = (60, 140, 30)
TAG_RED = (40, 40, 220)


@lru_cache(maxsize=64)
def _tag_sprite(text, size):
    """Hanging price tag (BGRA): card with a punched hole, string loop, bold price."""
    f = ImageFont.truetype(FONT, size)
    tw = f.getbbox(text)[2] - f.getbbox(text)[0]
    w, h = int(tw + size * 1.5), int(size * 1.55)
    pad = 10
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad + size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = pad, pad + size
    d.rounded_rectangle([x0 + 4, y0 + 6, x0 + w + 4, y0 + h + 6], radius=size * 0.28, fill=(0, 0, 0, 90))          # shadow
    d.polygon([(x0, y0 + h * 0.5), (x0 + size * 0.45, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0 + size * 0.45, y0 + h)],
              fill=TAG_PAPER[::-1] + (255,), outline=TAG_INK[::-1] + (255,))
    d.line([(x0, y0 + h * 0.5), (x0 + size * 0.45, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0 + size * 0.45, y0 + h), (x0, y0 + h * 0.5)],
           fill=TAG_INK[::-1] + (255,), width=max(3, size // 14))
    hx, hy, hr = x0 + size * 0.42, y0 + h * 0.5, size * 0.11
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(0, 0, 0, 0), outline=TAG_INK[::-1] + (255,), width=3)
    d.line([(hx, hy - hr), (hx + size * 0.2, pad)], fill=(250, 250, 250, 230), width=3)                         # string
    tx = x0 + size * 0.7
    d.text((tx, y0 + h * 0.5), text, font=f, fill=TAG_GREEN[::-1] + (255,), anchor="lm")
    a = np.asarray(im)
    return np.dstack([a[..., 2], a[..., 1], a[..., 0], a[..., 3]]).copy()


@lru_cache(maxsize=4)
def _sold_sprite(size):
    f = ImageFont.truetype(FONT, size)
    tw = f.getbbox("SOLD")[2] - f.getbbox("SOLD")[0]
    w, h = int(tw + size * 0.8), int(size * 1.35)
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 10 + w, 10 + h], radius=size * 0.12, fill=(255, 255, 255, 150), outline=(220, 30, 30, 255),
                        width=max(7, size // 7))
    d.text((10 + w / 2, 10 + h / 2), "SOLD", font=f, fill=(220, 30, 30, 255), anchor="mm", stroke_width=max(1, size // 30),
           stroke_fill=(220, 30, 30, 255))
    a = np.asarray(im).astype(np.float32)
    rng = np.random.default_rng(9)                                    # worn stamp ink
    a[..., 3] *= (rng.random(a.shape[:2]) > 0.05)
    return np.dstack([a[..., 2], a[..., 1], a[..., 0], a[..., 3]]).astype(np.uint8)


def _blit(img, spr, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    h, w = spr.shape[:2]
    Mx_ = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
    Mx_[:, 2] += np.array([cx - w / 2, cy - h / 2])
    H, W = img.shape[:2]
    out = cv2.warpAffine(spr, Mx_, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = out[..., 3:].astype(np.float32) / 255 * alpha
    return (img.astype(np.float32) * (1 - a) + out[..., :3].astype(np.float32) * a).astype(np.uint8)


def price_tag(img, cam, head_world, text, sold=0.0, size=56, lift=2.2, alpha=1.0, bob=0.0, t=0.0, scale=1.0):
    """Price tag hanging over a head; sold = 0..1 stamps SOLD on it (slams in from 2.2x). Returns the screen centre."""
    (x, y), z = cam.world_to_screen(np.asarray(head_world, float) + np.array([0.0, lift, 0.0]))
    if z <= 0.2 or alpha <= 0 or not (-40 < x < img.shape[1] + 40 and -200 < y < img.shape[0]):
        return img, None
    spr = _tag_sprite(text, size)
    hw = spr.shape[1] * 0.5 * scale + 12
    x = min(max(x, hw), img.shape[1] - hw)                              # keep the tag inside the frame
    sw = math.sin(t * 2.3 + head_world[0]) * 2.5                       # hangs and swings a little
    cy = y - spr.shape[0] * 0.5 * scale + bob
    img = _blit(img, spr, x, cy, scale, sw, alpha)
    if sold > 0:
        s = _sold_sprite(int(size * 1.05))
        k = min(1.0, sold / 0.35)
        img = _blit(img, s, x + spr.shape[1] * 0.18 * scale, cy + spr.shape[0] * 0.62 * scale, scale * (2.2 - 1.2 * (1 - (1 - k) ** 3)),
                    -14, alpha * min(1.0, sold * 4))
    return img, (x, cy)


def head_world(info, name, up=2.15):
    info = info.get("info", info)
    Hm = info[name][0]["Hm"]
    return (Hm @ np.array([0, up, 0, 1.0]))[:3]


# ================================================================ props
BUS_L, BUS_W, BUS_H = 46.0, 15.0, 19.0
BUS_COL = (34, 138, 196)            # RGB: city blue
BUS_WHITE = (242, 242, 238)


def P_bus(sc, x, z, yaw, roll=0.0, slide=0.0, t=0.0, owner="bus", driver_face=0):
    """City bus, forward = local +z. roll leans the body outward in a turn; slide moves the passengers sideways (+x local)."""
    B = Mt(x, ROAD_Y, z) @ My(yaw)
    body = B @ Mt(0, 0, 0) @ Mz(roll)
    L, Wd, H = BUS_L, BUS_W, BUS_H
    y0 = 3.0
    sc.add("box", (Wd, 7.0, L, 0.9), body @ Mt(0, y0 + 3.5, 0), BUS_COL, 0.55, owner=owner)                         # lower body
    sc.add("box", (Wd, 8.0, L, 0.6), body @ Mt(0, y0 + 11.0, 0), BUS_WHITE, 0.5, owner=owner)                       # window band frame
    sc.add("box", (Wd - 0.4, 1.4, L - 0.6, 0.6), body @ Mt(0, y0 + 15.7, 0), BUS_COL, 0.55, owner=owner)            # roof stripe
    sc.add("box", (Wd - 1.6, 0.8, L - 4.0, 0.4), body @ Mt(0, y0 + 16.8, 0), (226, 226, 222), 0.5, owner=owner)     # roof box
    for side in (-1, 1):                                                                                            # side windows
        for k in range(6):
            zc = -L / 2 + 6.0 + k * 6.6
            sc.add("box", (0.3, 5.6, 5.6, 0.2), body @ Mt(side * (Wd / 2 + 0.05), y0 + 11.2, zc), (60, 86, 104), 0.95,
                   MAT_GLASS, owner=owner)
    sc.add("box", (Wd - 1.4, 7.0, 0.3, 0.3), body @ Mt(0, y0 + 11.0, L / 2 + 0.05), (70, 100, 120), 0.95, MAT_GLASS, owner=owner)  # windshield
    sc.add("box", (Wd - 3.0, 1.6, 0.3, 0.2), body @ Mt(0, y0 + 15.6, L / 2 + 0.1), (30, 30, 34), 0.6, owner=owner)  # sign
    sc.add("box", (2.6, 1.0, 0.3, 0.1), body @ Mt(0, y0 + 15.6, L / 2 + 0.3), (255, 190, 60), 0.4, MAT_EMIT, owner=owner, shadow=False)
    for sx in (-1, 1):                                                                                              # lights
        sc.add("sph", (), body @ Mt(sx * (Wd / 2 - 1.6), y0 + 2.6, L / 2 + 0.1) @ Ms(0.9), (255, 250, 220), 0.3, MAT_EMIT, owner=owner, shadow=False)
    sc.add("box", (0.3, 9.6, 4.2, 0.2), body @ Mt(-Wd / 2 - 0.05, y0 + 6.4, L / 2 - 4.6), (50, 70, 86), 0.9, MAT_GLASS, owner=owner)  # door (right side = -x local)
    for wz in (-L / 2 + 8.0, L / 2 - 9.0):                                                                          # wheels
        for sx in (-1, 1):
            sc.add("cyl", (3.1, 3.1, 1.8, 20), B @ Mt(sx * (Wd / 2 - 0.6), 3.1, wz) @ Mz(90), (30, 30, 32), 0.4, owner=owner)
            sc.add("cyl", (1.5, 1.5, 1.9, 14), B @ Mt(sx * (Wd / 2 - 0.55), 3.1, wz) @ Mz(90), (200, 200, 204), 0.6, owner=owner)
    # passengers: heads in the windows, they slide to the outside of the turn
    rng = np.random.default_rng(4)
    hair = [(60, 40, 24), (240, 200, 80), (30, 30, 34), (180, 90, 40), (200, 200, 206), (120, 60, 30)]
    for k in range(10):
        side = -1 if k % 2 else 1
        zc = -L / 2 + 6.0 + (k // 2) * 6.6 + rng.uniform(-1, 1)
        xs = side * (Wd / 2 - 2.4) + slide * (2.0 + rng.uniform(0, 1.6))
        xs = max(-Wd / 2 + 1.6, min(Wd / 2 - 1.6, xs))
        hy = y0 + 10.6 + 0.4 * math.sin(t * 9 + k) * min(1.0, abs(slide))
        sc.add("cyl", (1.25, 1.25, 2.0, 16), body @ Mt(xs, hy, zc), (250, 206, 40), 0.5, owner=owner)
        sc.add("cyl", (1.32, 1.32, 0.7, 16), body @ Mt(xs, hy + 1.2, zc), hair[k % len(hair)], 0.45, owner=owner)
    # driver (front left = +x local)
    dx = Wd / 2 - 3.4 + slide * 0.6
    sc.add("cyl", (1.3, 1.3, 2.1, 16), body @ Mt(dx, y0 + 10.4, L / 2 - 3.6), (250, 206, 40), 0.5, owner=owner)
    sc.add("cyl", (1.45, 1.45, 0.9, 16), body @ Mt(dx, y0 + 11.7, L / 2 - 3.6), (40, 70, 140), 0.5, owner=owner)     # driver cap
    sc.add("box", (2.8, 0.25, 1.2, 0.1), body @ Mt(dx, y0 + 11.8, L / 2 - 2.6), (30, 40, 80), 0.5, owner=owner)
    return body @ Mt(dx, y0 + 12.4, L / 2 - 3.6) @ np.array([0, 0, 0, 1.0])


def P_cash(sc, M_, owner="cash", n=1):
    """A bill (or a small stack): green note with a lighter centre."""
    for k in range(n):
        Mk = M_ @ Mt(0, k * 0.05, 0)
        sc.add("box", (2.2, 0.05, 1.0, 0.02), Mk, (70, 128, 64), 0.5, owner=owner, shadow=False)
        sc.add("box", (0.8, 0.06, 0.62, 0.02), Mk @ Mt(0, 0.01, 0), (170, 206, 150), 0.5, owner=owner, shadow=False)


def P_juicebox(sc, M_, owner="juice"):
    sc.add("box", (1.0, 1.5, 0.7, 0.08), M_, (250, 150, 40), 0.5, owner=owner)
    sc.add("box", (0.7, 0.5, 0.05, 0.05), M_ @ Mt(0, 0.1, 0.36), (250, 236, 120), 0.4, owner=owner)                   # label
    sc.add("cyl", (0.07, 0.07, 1.1, 6), M_ @ Mt(0.25, 1.1, 0) @ Mz(-12), (240, 80, 120), 0.4, owner=owner)             # straw


def P_backpack(sc, M_, owner="bag", col=(40, 120, 220)):
    sc.add("box", (3.4, 4.2, 1.9, 0.5), M_, col, 0.5, owner=owner)
    sc.add("box", (2.6, 1.6, 0.5, 0.3), M_ @ Mt(0, -0.9, 1.1), tuple(int(c * 0.8) for c in col), 0.5, owner=owner)
    sc.add("box", (3.0, 0.4, 2.0, 0.2), M_ @ Mt(0, 2.2, 0), (250, 200, 40), 0.5, owner=owner)


# ================================================================ base shot
class Street9(E.Town5):
    """EP005 street, EP008 day film look. No vivid grade on top of the film look (Town5's Vivid stays in its overlays)."""
    film = dict(focus="tiko")

    def cast(self, t):
        return []

    def camera(self, t):
        raise NotImplementedError


def walker_pose(fig_name, t, path, speed, face="neutral", t0=0.0, y=None):
    import tiko_anim as TA
    w = core.Walker(path, t0=t0, speed=speed, y=WY if y is None else y)   # 20.12.: floor height of the set, not always street
    return TA.walk_pose(w, t, face=face)
