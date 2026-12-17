"""EP006 Schattenland look pass (E01-E04, F01-F03), applied on the raw render before the UI overlays.

- creature shadow aura: dark violet smoke that hugs the creatures' outlines and drifts upward (mask from r3d2.render.mask_owners)
- living lava: the orange lava pixels (river, glowing seams) get a flowing hot crust, a soft heat glow and a heat shimmer above
- sparks: embers rise from the lava, flicker and leave short streaks
- moon: a wide soft halo and a faint light shaft, slowly breathing
- a little extra sharpness and contrast so the draft and the final read crisper on a phone

All effects are screen-space and deterministic in t (same frame -> same pixels), so renders can be split across processes.
"""
import math
import os

import cv2
import numpy as np

import r3d2
import land2 as L

CREATURES = {"mon", "giant", "drag"}
r3d2.render.mask_owners = {"mon": CREATURES, "lava": {"lava"}}


def _mask(name, H, W):
    d = getattr(r3d2.render, "last_mask", None)
    m = d.get(name) if isinstance(d, dict) else None
    if m is None:
        return None
    return cv2.resize(m.astype(np.uint8) * 255, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255


_TEX = {}


def _tex(seed):
    """Tileable smooth noise texture 256x256 in [0, 1] (four octaves of upsampled random grids)."""
    if seed not in _TEX:
        rng = np.random.default_rng(int(seed * 1000) + 11)
        acc = np.zeros((256, 256), np.float32)
        for cells, w in ((4, 0.5), (8, 0.27), (16, 0.15), (32, 0.08)):
            g = rng.random((cells, cells)).astype(np.float32)
            g = np.tile(g, (3, 3))
            up = cv2.resize(g, (256 * 3, 256 * 3), interpolation=cv2.INTER_CUBIC)[256:512, 256:512]
            acc += up * w
        acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
        _TEX[seed] = acc
    return _TEX[seed]


def _noise(h, w, t, sx, sy, vy, seed=0.0):
    """Smooth cloudy noise for an h x w grid: texture scaled by sx/sy, scrolling vertically by vy (cells per s), plus a slow
    drifting second layer so it never looks like a plain scroll. Deterministic in t."""
    out = np.zeros((h, w), np.float32)
    for k, (sp, wt) in enumerate(((1.0, 0.62), (-0.55, 0.38))):
        tex = _tex(seed + k)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        u = (xx * sx * 6.0 + t * 3.0 * (k + 1) + k * 37) % 256
        v = (yy * sy * 6.0 + vy * t * sp * 2.0 + k * 91) % 256
        out += cv2.remap(tex, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * wt
    return out


def aura(img, t, amt=1.0):
    H, W = img.shape[:2]
    m = _mask("mon", H, W)
    if os.environ.get("FX6_DEBUG"):
        cv2.imwrite(os.environ["FX6_DEBUG"] + f"_{t:.2f}.png", (m if m is not None else np.zeros((H, W))) * 255)
    if m is None or m.max() < 0.5 or amt <= 0:
        return img
    s = max(1.0, H / 1920)
    h6, w6 = H // 6, W // 6
    n = cv2.resize(_noise(h6, w6, t, 0.25, 0.3, -14.0), (W, H), interpolation=cv2.INTER_CUBIC)
    n2 = cv2.resize(_noise(h6, w6, t * 1.3, 0.5, 0.6, -22.0, 5.0), (W, H), interpolation=cv2.INTER_CUBIC)
    dil = cv2.dilate(m, np.ones((int(10 * s) | 1, int(10 * s) | 1), np.uint8))
    ring = cv2.GaussianBlur(dil, (0, 0), 7 * s) * (1 - m)                     # dark halo hugging the body
    tend = np.zeros_like(m)
    for dy, bl in ((26, 8), (60, 14), (110, 22)):                              # smoke rising in three layers
        sh = cv2.warpAffine(dil, np.float32([[1, 0, 6 * s * math.sin(t * 1.5 + dy)], [0, 1, -dy * s]]), (W, H))
        tend = np.maximum(tend, cv2.GaussianBlur(sh, (0, 0), bl * s) * (1 - dy / 160))
    wisps = np.clip((n * 0.65 + n2 * 0.55 - 0.45) * 2.2, 0, 1)               # broken, curling edges
    smoke = np.clip(ring * 1.25 + tend * wisps * 1.4, 0, 1) * (1 - m) * amt
    out = img.astype(np.float32)
    out *= (1 - 0.85 * smoke)[..., None]
    rim = np.clip(cv2.GaussianBlur(dil, (0, 0), 2.5 * s) - m, 0, 1) * (1 - m) * amt
    out += (rim * (0.55 + 0.45 * n2))[..., None] * np.array((210, 60, 170), np.float32) * 0.9
    out += (smoke * wisps)[..., None] * np.array((70, 12, 55), np.float32) * 0.5
    return np.clip(out, 0, 255).astype(np.uint8)


def lava_mask(img):
    b, g, r = [img[..., k].astype(np.int16) for k in range(3)]
    m = (r > 170) & (g > 55) & (g < 215) & (b < 120) & (r - g > 55)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    return m.astype(np.float32)


def lava(img, t, amt=1.0):
    H, W = img.shape[:2]
    m = _mask("lava", H, W)
    if m is None or m.sum() < 30:
        return img, np.zeros((H, W), np.float32)
    s = max(1.0, H / 1920)
    h4, w4 = H // 4, W // 4
    flow = cv2.resize(_noise(h4, w4, t * 1.6, 0.35, 0.55, 14.0, 3.0), (W, H), interpolation=cv2.INTER_CUBIC)
    crust = cv2.resize(_noise(h4, w4, t * 0.7, 0.9, 1.3, 6.0, 9.0), (W, H), interpolation=cv2.INTER_CUBIC)
    hot = np.clip((flow - 0.45) * 2.6, 0, 1)                               # bright yellow veins moving along
    dark = np.clip((0.42 - crust) * 3.0, 0, 1)                             # cooling dark crust plates
    out = img.astype(np.float32)
    mm = m[..., None] * amt
    lava_col = out * (1 - 0.55 * dark[..., None]) + hot[..., None] * np.array((60, 200, 255), np.float32) * 0.9
    out = out * (1 - mm) + lava_col * mm
    # heat glow that spills over the edges, pulsing slowly
    pulse = 0.85 + 0.15 * math.sin(t * 2.4)
    g1 = cv2.GaussianBlur(m, (0, 0), 6 * s)
    g2 = cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 10)
    g2 = cv2.resize(g2, (W, H), interpolation=cv2.INTER_LINEAR)
    out += ((g1 * 0.5 + g2 * 1.1) * pulse * amt)[..., None] * np.array((20, 70, 255), np.float32) * 0.6
    out = np.clip(out, 0, 255).astype(np.uint8)
    # heat shimmer: air above the lava wobbles
    above = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, -30 * s]]), (W, H)), (0, 0), 16 * s)
    if above.max() > 0.02:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        k = np.clip(above * 3, 0, 1) * amt
        dx = 2.2 * s * k * np.sin(yy * 0.09 / s + t * 11.0 + xx * 0.02 / s)
        dy = 1.4 * s * k * np.sin(xx * 0.07 / s - t * 8.0)
        out = cv2.remap(out, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out, m


def sparks(img, t, m, n=140, amt=1.0, seed=7):
    """Embers rising from the lava: fixed spawn points, each alive only where it starts on lava; flicker + short streak."""
    if amt <= 0 or m.sum() < 30:
        return img
    H, W = img.shape[:2]
    s = max(1.0, H / 1920)
    lay = np.zeros((H, W), np.float32)
    for k in range(n):
        r1, r2, r3, r4 = (math.sin((k + seed) * 12.9898 + q) * 43758.5453 % 1.0 for q in (1.0, 2.0, 3.0, 4.0))
        life = 0.9 + 1.4 * r3
        age = (t + r4 * 7.0) % life
        x0, y0 = int(r1 * (W - 1)), int(r2 * (H - 1))
        if m[y0, x0] < 0.5:
            continue
        vy = -(90 + 160 * r3) * s
        vx = 40 * s * math.sin(t * 1.7 + k)
        x = x0 + vx * age + 10 * s * math.sin(age * 6 + k)
        y = y0 + vy * age
        fade = (1 - age / life) * (0.6 + 0.4 * math.sin(t * 23 + k * 3))
        if fade <= 0 or not (0 <= x < W and 0 <= y < H):
            continue
        rad = max(1, int((1.2 + 2.2 * r3) * s))
        cv2.line(lay, (int(x), int(y)), (int(x - vx * 0.03), int(y - vy * 0.035)), fade, rad, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay, (0, 0), 2.5 * s)
    out = img.astype(np.float32) + ((lay * 0.9 + g * 1.8) * amt)[..., None] * np.array((70, 170, 255), np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)


def moon(img, cam, t, amt=1.0):
    (x, y), z = cam.world_to_screen(L.MOON)
    H, W = img.shape[:2]
    if z <= 0 or not (-W < x < 2 * W and -H < y < 2 * H) or amt <= 0:
        return img
    (xe, ye), _ = cam.world_to_screen(L.MOON + np.array([95.0, 0, 0]))
    r = max(4.0, math.hypot(xe - x, ye - y))
    small = 4
    h4, w4 = H // small, W // small
    yy, xx = np.mgrid[0:h4, 0:w4].astype(np.float32)
    d = np.hypot(xx - x / small, yy - y / small) / (r / small)
    breathe = 0.9 + 0.1 * math.sin(t * 1.1)
    halo = (np.exp(-np.maximum(d - 1, 0) * 1.4) * 0.8 + np.exp(-np.maximum(d - 1, 0) * 0.3) * 0.35) * (d > 0.92)
    disc = np.clip(1.05 - d, 0, 1) ** 0.5 * 0.45                               # the moon itself glows brighter
    rim = np.exp(-((d - 1.0) / 0.08) ** 2) * 0.5                              # bright limb
    lay = cv2.resize((halo + rim) * breathe, (W, H), interpolation=cv2.INTER_LINEAR)
    lay_d = cv2.resize(disc * breathe, (W, H), interpolation=cv2.INTER_LINEAR)
    out = img.astype(np.float32)
    # the halo only shows where the sky is dark (it sits behind mountains and figures)
    lum = out.mean(2) / 255.0
    behind = np.clip(1.4 - lum * 2.2, 0, 1)
    out += (lay * behind * amt)[..., None] * np.array((255, 205, 225), np.float32) * 0.75
    out += (lay_d * amt)[..., None] * np.array((255, 235, 245), np.float32) * 0.6
    return np.clip(out, 0, 255).astype(np.uint8)


def sharpen(img, k=0.45, contrast=1.06):
    H = img.shape[0]
    bl = cv2.GaussianBlur(img, (0, 0), 1.2 * max(1.0, H / 1920))
    out = cv2.addWeighted(img, 1 + k, bl, -k, 0).astype(np.float32)
    out = (out - 128) * contrast + 128
    return np.clip(out, 0, 255).astype(np.uint8)


def look(img, cam, t, aura_amt=1.0, lava_amt=1.0, spark_amt=1.0, moon_amt=1.0):
    img = moon(img, cam, t, moon_amt)
    img, m = lava(img, t, lava_amt)
    img = sparks(img, t, m, amt=spark_amt)
    img = aura(img, t, aura_amt)
    return sharpen(img)


def install(classes, **kw):
    """Run the look pass first in each shot's overlays (UI and badges stay crisp on top)."""
    for cls in classes:
        orig = cls.__dict__.get("overlays") or cls.overlays

        def ov(self, img, t, info, _o=orig):
            return _o(self, look(img, info["cam"], t, **kw), t, info)
        cls.overlays = ov
