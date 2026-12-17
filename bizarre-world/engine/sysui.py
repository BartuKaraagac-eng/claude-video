"""Game-style 'system' UI drawn over a rendered frame (EP004 level system, reusable).

All functions take and return an RGB uint8 frame (H, W, 3). They're 2D overlays applied after the 3D render, like
the paper overlay in EP003. Fonts come from engine/fonts (bundled, licences in engine/fonts/licenses).

    window(img, title, lines, centre, k, style)    blue (or red) system window, k = open progress 0..1 (>1 = fully open)
    badge(img, cam, head_world, level, gold)       level badge floating above a head
    pop(img, xy, text, k, colour)                  "+10 XP" pop-up, k = 0..1 rises and fades
"""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

import paths

_FONTS = {}
BGR = False          # set True when the frames handed to the overlays are BGR (r3d2 frames are)


def _bgr(fn):
    """Run a drawing function in RGB on a BGR frame (colours stay right either way)."""
    import functools

    @functools.wraps(fn)
    def wrap(img, *a, **k):
        if not BGR:
            return fn(img, *a, **k)
        return np.ascontiguousarray(fn(np.ascontiguousarray(img[..., ::-1]), *a, **k)[..., ::-1])
    return wrap
STYLES = {
    "blue": dict(edge=(90, 210, 255), glow=(40, 150, 255), fill=(8, 18, 40), text=(235, 245, 255), accent=(120, 220, 255)),
    "red": dict(edge=(255, 80, 80), glow=(255, 30, 30), fill=(40, 6, 10), text=(255, 235, 235), accent=(255, 120, 120)),
    "gold": dict(edge=(255, 215, 90), glow=(255, 170, 30), fill=(40, 28, 6), text=(255, 248, 225), accent=(255, 225, 120)),
}


def font(size, bold=True):
    key = (size, bold)
    if key not in _FONTS:
        name = "InterDisplay-ExtraBold.otf" if bold else "DejaVuSans-Bold.ttf"
        _FONTS[key] = ImageFont.truetype(os.path.join(paths.FONT_DIR, name), size)
    return _FONTS[key]


def _ease(k):
    k = float(np.clip(k, 0.0, 1.0))
    return k * k * (3 - 2 * k)


def _composite(img, layer):
    """layer: RGBA float image 0..1 the size of img."""
    a = layer[..., 3:4]
    out = img.astype(np.float32) / 255 * (1 - a) + layer[..., :3] * a
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def _glow(rgba, radius, strength):
    """Additive soft glow from the alpha of rgba (premultiplied colour)."""
    g = cv2.GaussianBlur(rgba, (0, 0), radius)
    return g * strength


@_bgr
def window(img, title, lines, centre, k, style="blue", width=820, size=44):
    """System window. lines: list of str or (str, 'accent'|'dim'). k: 0 closed, 0.35 a bright line, 1 fully open.
    A short flicker on opening; nothing is drawn for k <= 0."""
    if k <= 0:
        return img
    S = STYLES[style]
    H, W = img.shape[:2]
    pad, gap = 40, int(size * 0.5)
    tsize = int(size * 0.9)
    body_h = len(lines) * (size + gap)
    h_full = pad * 2 + tsize + 30 + body_h
    open_k = _ease(min(1.0, k / 0.6))                         # height grows from a line to the full window
    h = max(6, int(h_full * open_k))
    w = int(width * (0.55 + 0.45 * _ease(min(1.0, k / 0.25))))
    cx, cy = int(centre[0]), int(centre[1])
    x0, y0 = cx - w // 2, cy - h // 2
    flick = 1.0 if k > 0.7 else (0.75 + 0.25 * np.sin(k * 90))  # brief flicker while it opens

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=S["fill"] + (int(228 * flick),))
    # scanlines
    for yy in range(y0, y0 + h, 6):
        d.line([x0, yy, x0 + w, yy], fill=S["glow"] + (18,))
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=S["edge"] + (255,), width=4)
    c = 34                                                    # corner brackets, outside the frame
    for (px, py, sx, sy) in [(x0, y0, 1, 1), (x0 + w, y0, -1, 1), (x0, y0 + h, 1, -1), (x0 + w, y0 + h, -1, -1)]:
        d.line([px - sx * 10, py - sy * 10, px - sx * 10 + sx * c, py - sy * 10], fill=S["edge"] + (255,), width=6)
        d.line([px - sx * 10, py - sy * 10, px - sx * 10, py - sy * 10 + sy * c], fill=S["edge"] + (255,), width=6)

    if open_k > 0.85:                                         # text once the window is (almost) open
        ta = int(255 * _ease((open_k - 0.85) / 0.15) * flick)
        ft, fb = font(tsize), font(size)
        # title row: "!" in a box + title
        bx, by = x0 + pad, y0 + pad
        d.rectangle([bx, by, bx + tsize, by + tsize], outline=S["edge"] + (ta,), width=4)
        ex = d.textlength("!", font=ft)
        d.text((bx + (tsize - ex) / 2, by - tsize * 0.08), "!", font=ft, fill=S["text"] + (ta,))
        d.text((bx + tsize + 24, by - tsize * 0.08), title, font=ft, fill=S["text"] + (ta,))
        ly = by + tsize + 16
        d.line([x0 + pad, ly, x0 + w - pad, ly], fill=S["edge"] + (int(ta * 0.6),), width=2)
        yy = ly + 14 + gap // 2
        for ln in lines:
            txt, kind = (ln, "") if isinstance(ln, str) else ln
            col = S["accent"] if kind == "accent" else (tuple(int(v * 0.7) for v in S["text"]) if kind == "dim" else S["text"])
            fl, tw = fb, d.textlength(txt, font=fb)
            fs = size
            while tw > width - 2 * pad and fs > 10:          # V2 (EP007 D02): a long line shrinks to fit the frame
                fs = int(fs * 0.94)
                fl = font(fs)
                tw = d.textlength(txt, font=fl)
            d.text((cx - tw / 2, yy + (size - fs) * 0.5), txt, font=fl, fill=col + (ta,))
            yy += size + gap

    arr = np.asarray(layer).astype(np.float32) / 255
    rgb = arr[..., :3] * arr[..., 3:4]
    # outer glow from the frame only (not the fill)
    edge = Image.new("L", (W, H), 0)
    ImageDraw.Draw(edge).rectangle([x0, y0, x0 + w, y0 + h], outline=255, width=8)
    e = np.asarray(edge).astype(np.float32)[..., None] / 255
    glow = cv2.GaussianBlur(e * np.array(S["glow"], np.float32) / 255, (0, 0), 22) * 2.2 * flick
    base = img.astype(np.float32) / 255
    out = base * (1 - arr[..., 3:4]) + rgb + glow
    if k < 0.35:                                              # bright flash line on open
        fl = (0.35 - k) / 0.35
        line = np.zeros((H, W, 1), np.float32)
        line[max(0, cy - 3):cy + 3, max(0, x0):x0 + w] = 1
        out += cv2.GaussianBlur(line, (0, 0), 12)[..., None] * np.array(S["edge"], np.float32) / 255 * 3 * fl
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


@_bgr
def badge(img, cam, head_world, level, gold=False, lift=1.6, size=48, alpha=1.0, style=None):
    """Level badge above a head. head_world: top of the head (world); lift: world units above it."""
    (x, y), z = cam.world_to_screen(np.asarray(head_world, float) + np.array([0.0, lift, 0.0]))
    if z <= 0.2 or alpha <= 0:
        return img
    S = STYLES[style or ("gold" if gold else "blue")]
    H, W = img.shape[:2]
    f = font(size)
    txt = f"Lv.{level}"
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tw = d.textlength(txt, font=f)
    w, h = tw + size * 0.9, size * 1.45
    x0, y0 = x - w / 2, y - h
    a = int(255 * alpha)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=h / 2, fill=S["fill"] + (int(200 * alpha),),
                        outline=S["edge"] + (a,), width=3)
    d.text((x - tw / 2, y0 + h * 0.13), txt, font=f, fill=S["text"] + (a,))
    arr = np.asarray(layer).astype(np.float32) / 255
    edge = arr[..., 3:4] * (arr[..., :3].mean(axis=2, keepdims=True) > 0.4)
    glow = cv2.GaussianBlur(edge * np.array(S["glow"], np.float32) / 255, (0, 0), 10) * 1.2
    out = img.astype(np.float32) / 255 * (1 - arr[..., 3:4]) + arr[..., :3] * arr[..., 3:4] + glow
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


@_bgr
def pop(img, xy, text, k, style="blue", size=64, rise=120):
    """Floating pop-up text ('+10 XP'): pops in, drifts up, fades out over k = 0..1."""
    if k <= 0 or k >= 1:
        return img
    S = STYLES[style]
    H, W = img.shape[:2]
    scale = 0.6 + 0.4 * _ease(k / 0.15) + 0.08 * np.sin(min(1, k / 0.25) * np.pi)
    alpha = _ease(k / 0.1) * (1 - _ease((k - 0.7) / 0.3))
    f = font(int(size * scale))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tw = d.textlength(text, font=f)
    x, y = xy[0] - tw / 2, xy[1] - rise * _ease(k) - size * scale
    d.text((x, y), text, font=f, fill=S["text"] + (int(255 * alpha),), stroke_width=4, stroke_fill=S["fill"] + (int(255 * alpha),))
    arr = np.asarray(layer).astype(np.float32) / 255
    glow = cv2.GaussianBlur(arr[..., 3:4] * np.array(S["glow"], np.float32) / 255, (0, 0), 14) * 1.6
    out = img.astype(np.float32) / 255 * (1 - arr[..., 3:4]) + arr[..., :3] * arr[..., 3:4] + glow * alpha
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)
