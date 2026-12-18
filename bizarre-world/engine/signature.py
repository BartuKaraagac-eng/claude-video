"""BIZARRE signature (REGELN S1-S6, since 18.12.2026): the over-the-top "BIZARRE" moment of every episode's first line
"In this BIZARRE world, ...". A 2D effect on top of the rendered frame (no extra 3D, no intro, no logo, no break):

    import signature as SIG
    def overlays(self, img, t, info):
        return SIG.apply(img, t - SIG_T0, variant="A", focus=(540, 760))

t is the time since the signature starts (about 0.06 s before the spoken "BIZARRE"); outside 0 ... DUR the frame is
returned unchanged. Same lettering and the same sound (`signature_sting` in audio2.sfx_v2) in every variant, so the moment is
recognisable; the variant picks the picture treatment:

  A  "panel slam"   the frame turns into a manga panel for a beat: ink + halftone, radial speed lines, tilted panel border,
                    the letters slam in one by one, the screen shakes, then the colour comes back.
  B  "reality rip"  the world itself warps: a swirl around the focus, RGB split, glitch slices, one inverted frame;
                    the letters wobble like they are made of jelly; the world snaps back with a rubber-band overshoot.
  C  "shock aura"   the story keeps running: punch-in zoom with a dutch tilt, warm vignette, own jagged shock bursts
                    pulse around the frame edge, the letters rise with a burning outline and vibrate.

Colours: yellow / orange / red / teal and black ink. No violet (violet belongs to Grandma). All drawings are our own
(no third-party panels, glyphs or fonts besides the licensed Inter Display used for the captions).
Deterministic: noise is seeded from the frame time, so chunked/resumed renders match.
"""
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DUR = 1.05                          # whole moment, s (REGELN S3: <= 1.2 s)
WORD = "BIZARRE"
FONT = os.path.join(os.path.dirname(__file__), "fonts", "InterDisplay-ExtraBold.otf")
TOP_Y = 470                         # letter baseline centre: upper third (REGELN J7: titles at y <= 600, captions 1230-1360 stay free)
MAX_W = 0.88                        # REGELN J11: a title never exceeds 88 % of the frame width

YELLOW = (64, 232, 255)             # BGR
ORANGE = (24, 120, 255)
RED = (30, 40, 230)
TEAL = (184, 194, 0)
INK = (18, 14, 12)
PAPER = (205, 238, 250)


# ------------------------------------------------------------------ helpers
def _ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def _back(x, s=2.2):                # overshoot ease (slam / snap)
    x = min(max(x, 0.0), 1.0)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def _env(t, a=0.04, h=0.72, r=0.26):
    """0 -> 1 in a, hold until h, back to 0 over r (t in s since start)."""
    if t < 0 or t > h + r:
        return 0.0
    if t < a:
        return _ease_out(t / a)
    if t < h:
        return 1.0
    return 1.0 - _ease_out((t - h) / r)


def _rng(t, salt=0):
    return np.random.default_rng(int(round(t * 1000)) * 7919 + salt)


# ------------------------------------------------------------------ lettering (cached per size)
_GLYPHS = {}


def _letter_sprites(H):
    """RGBA sprites (BGRA uint8) of every letter: gradient fill, 3D extrusion, thick ink outline. Size adapts to MAX_W."""
    key = H
    if key in _GLYPHS:
        return _GLYPHS[key]
    W = int(H * 9 / 16)
    size = int(H * 0.125)
    while True:
        font = ImageFont.truetype(FONT, size)
        widths = [font.getbbox(c)[2] - font.getbbox(c)[0] for c in WORD]
        total = sum(widths) + size * 0.06 * (len(WORD) - 1) + size * 0.35
        if total <= W * MAX_W or size < 40:
            break
        size = int(size * 0.94)
    out = []
    stroke = max(4, size // 11)
    ext = max(3, size // 18)
    for c in WORD:
        bb = font.getbbox(c)
        w, h = bb[2] - bb[0] + 2 * stroke + ext + 8, bb[3] - bb[1] + 2 * stroke + ext + 8
        ox, oy = stroke + 4 - bb[0], stroke + 4 - bb[1]
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).text((ox, oy), c, font=font, fill=255)
        outl = Image.new("L", (w, h), 0)
        ImageDraw.Draw(outl).text((ox, oy), c, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
        m = np.asarray(mask, np.float32) / 255
        o = np.asarray(outl, np.float32) / 255
        rgba = np.zeros((h, w, 4), np.float32)
        # extrusion: the outline shape pushed down-right in dark red, then the ink outline, then the gradient face
        for k in range(ext, 0, -1):
            sh = np.roll(np.roll(o, k, 0), k, 1)
            a = sh * (1 - rgba[..., 3])
            rgba[..., :3] += a[..., None] * np.array([20, 20, 120], np.float32)
            rgba[..., 3] += a
        a = o * (1 - rgba[..., 3])
        rgba[..., :3] += a[..., None] * np.array(INK, np.float32)
        rgba[..., 3] += a
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        grad = (np.array(YELLOW, np.float32) * (1 - yy[..., None]) + np.array(ORANGE, np.float32) * yy[..., None])
        grad = np.broadcast_to(grad, (h, w, 3)).copy()
        hi = np.clip(1 - np.abs(yy - 0.22) * 9, 0, 1)[..., None] * 0.55          # glossy highlight band
        grad = grad * (1 - hi) + 255 * hi
        rgba[..., :3] = rgba[..., :3] * (1 - m[..., None]) + grad * m[..., None]
        rgba[..., 3] = np.maximum(rgba[..., 3], m)
        spr = np.dstack([rgba[..., :3], rgba[..., 3:] * 255]).clip(0, 255).astype(np.uint8)
        out.append(spr)
    _GLYPHS[key] = (out, size)
    return _GLYPHS[key]


def _blit(img, spr, cx, cy, scale=1.0, rot=0.0, alpha=1.0, sx=1.0, sy=1.0):
    """Alpha-blend a BGRA sprite centred at (cx, cy) with scale/rotation (deg)/stretch."""
    h, w = spr.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, 1.0)
    M[:, :2] = M[:, :2] @ np.diag([scale * sx, scale * sy])
    M[:, 2] += np.array([cx, cy]) - M[:, :2] @ np.array([w / 2, h / 2])
    H, W = img.shape[:2]
    warped = cv2.warpAffine(spr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:].astype(np.float32) / 255 * alpha
    img[:] = (img.astype(np.float32) * (1 - a) + warped[..., :3].astype(np.float32) * a).astype(np.uint8)
    return img


def _letters(img, t, mode, rng, fill=0.84, sy=1.0, fade_t=0.80):
    """Draw BIZARRE. mode: 'slam' (A, M), 'jelly' (B), 'rise' (C). fill = share of the frame width, sy = vertical stretch."""
    H, W = img.shape[:2]
    sprites, size = _letter_sprites(H)
    gap = size * 0.04
    widths = [s.shape[1] - size // 9 for s in sprites]
    total = sum(widths) + gap * (len(sprites) - 1)
    base = W * fill / total if fill > 0.84 else min(1.0, W * fill / total)   # J11: never wider than 88 %                             # J11: always fits, with room for tilt and shake
    widths = [w_ * base for w_ in widths]
    gap *= base
    size = size * base
    total *= base
    x = W / 2 - total / 2
    fade = 1.0 - _ease_out((t - fade_t) / 0.22) if t > fade_t else 1.0
    cy0 = TOP_Y * H / 1920
    for i, spr in enumerate(sprites):
        cx = x + widths[i] / 2
        x += widths[i] + gap
        tilt = ((i * 37) % 9 - 4) * 1.6                          # hand-lettered unevenness, fixed per letter
        dy = ((i * 53) % 5 - 2) * size * 0.03
        if mode == "slam":
            u = (t - 0.03 - i * 0.032) / 0.16
            if u <= 0:
                continue
            sc = 2.6 - 1.6 * _back(u)
            shake = (1 - min(1, (t - 0.03) / 0.5)) * size * 0.04
            _blit(img, spr, cx + rng.normal() * shake, cy0 + dy + rng.normal() * shake, sc * base, tilt, min(1, u * 3) * fade, 1.0, sy)
        elif mode == "jelly":
            u = (t - 0.02 - i * 0.02) / 0.22
            if u <= 0:
                continue
            wob = math.sin(t * 34 + i * 1.3) * (1 - min(1, t / 0.9)) * 0.22
            sc = 0.4 + 0.6 * _back(u, 3.0)
            off = 10 * (1 - min(1, t / 0.6))                       # RGB split on the letters themselves
            for ch_col, ox in ((0, -off), (2, off)):
                ghost = spr.copy()
                ghost[..., [c for c in range(3) if c != ch_col]] = 0
                _blit(img, ghost, cx + ox, cy0 + dy, sc * base, tilt, 0.35 * fade, 1 + wob, 1 - wob)
            _blit(img, spr, cx, cy0 + dy + math.sin(t * 22 + i) * size * 0.05, sc * base, tilt + wob * 20, fade, 1 + wob, 1 - wob)
        else:                                                      # rise
            u = (t - i * 0.025) / 0.3
            if u <= 0:
                continue
            rise = (1 - _back(u, 1.6)) * size * 1.3
            vib = size * 0.018
            # burning outline: a blurred, enlarged orange/red copy behind the letter
            glow = spr.copy()
            glow[..., :3] = np.array(RED, np.uint8)
            glow[..., 3] = cv2.GaussianBlur(glow[..., 3], (0, 0), size * 0.07)
            flick = 1.12 + 0.05 * math.sin(t * 50 + i * 2)
            _blit(img, glow, cx, cy0 + dy + rise, flick * base, tilt, 0.85 * fade)
            _blit(img, spr, cx + rng.normal() * vib, cy0 + dy + rise + rng.normal() * vib, base, tilt, min(1, u * 2.5) * fade)
    return img


# ------------------------------------------------------------------ picture treatments
def _halftone(img, amt, focus):
    """Ink + halftone dots on warm paper (manga panel look)."""
    H, W = img.shape[:2]
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    lo, hi = np.percentile(g[::8, ::8], (4, 97))                  # auto-level: dark sets still read as a panel
    g = np.clip((g - lo) / max(hi - lo, 1e-3), 0, 1)
    g = np.clip((g - 0.5) * 1.5 + 0.6, 0, 1)
    cell = max(6, W // 130)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # rotated dot grid (45 deg), dot radius grows with darkness
    u = (xx + yy) / (cell * 1.414)
    v = (xx - yy) / (cell * 1.414)
    d = np.sqrt((u - np.round(u)) ** 2 + (v - np.round(v)) ** 2)
    dots = (d < (1 - g) * 0.62).astype(np.float32)
    ink = np.clip((0.22 - g) * 6, 0, 1)                          # deep shadows become solid ink
    k = np.clip(np.maximum(dots * 0.85, ink), 0, 1)[..., None]
    panel = np.array(PAPER, np.float32) * (1 - k) + np.array(INK, np.float32) * k
    out = img.astype(np.float32) * (1 - amt) + panel * amt
    return out.clip(0, 255).astype(np.uint8)


def _speed_lines(img, focus, amt, rng, color=INK, n=130, inner=0.15):
    H, W = img.shape[:2]
    ov = img.copy()
    R = math.hypot(W, H)
    for j in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r0 = R * rng.uniform(inner, inner + 0.15)
        w = rng.uniform(0.004, 0.016)
        p = [(focus[0] + math.cos(a) * r0, focus[1] + math.sin(a) * r0),
             (focus[0] + math.cos(a - w) * R, focus[1] + math.sin(a - w) * R),
             (focus[0] + math.cos(a + w) * R, focus[1] + math.sin(a + w) * R)]
        cv2.fillConvexPoly(ov, np.array(p, np.int32), color, cv2.LINE_AA)
    return cv2.addWeighted(ov, amt, img, 1 - amt, 0)


def _panel(img, amt, tilt):
    """Slightly tilted panel with a white gutter and a thick ink border."""
    H, W = img.shape[:2]
    m = 0.05 * amt
    M = cv2.getRotationMatrix2D((W / 2, H / 2), tilt * amt, 1 - m)
    inner = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(250, 250, 250))
    corners = np.array([[0, 0], [W, 0], [W, H], [0, H]], np.float32)
    pts = (np.hstack([corners, np.ones((4, 1), np.float32)]) @ M.T).astype(np.int32)
    cv2.polylines(inner, [pts], True, INK, max(4, int(W * 0.012 * amt)), cv2.LINE_AA)
    return cv2.addWeighted(inner, amt, img, 1 - amt, 0) if amt < 1 else inner


def _shift(img, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), borderMode=cv2.BORDER_REFLECT)


def _swirl(img, focus, strength):
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - focus[0], yy - focus[1]
    r = np.sqrt(dx * dx + dy * dy)
    R = 0.75 * max(W, H)
    a = strength * np.clip(1 - r / R, 0, 1) ** 2
    ca, sa = np.cos(a), np.sin(a)
    mx = focus[0] + dx * ca - dy * sa
    my = focus[1] + dx * sa + dy * ca
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def _rgb_split(img, px):
    b, g, r = cv2.split(img)
    return cv2.merge([_shift(b, -px, 0), g, _shift(r, px, px * 0.3)])


def _glitch(img, rng, amt):
    out = img.copy()
    H, W = img.shape[:2]
    for _ in range(int(10 * amt) + 1):
        y0 = int(rng.uniform(0, H - 20))
        h = int(rng.uniform(8, 60) * H / 1920)
        out[y0:y0 + h] = np.roll(out[y0:y0 + h], int(rng.normal() * 60 * amt), axis=1)
    return out


def _zoom(img, focus, s, rot=0.0):
    M = cv2.getRotationMatrix2D((float(focus[0]), float(focus[1])), rot, s)
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def _bursts(img, t, amt, rng):
    """Own jagged shock bursts (spiky stars and stacked chevrons) around the frame edge, pulsing."""
    H, W = img.shape[:2]
    ov = img.copy()
    spots = [(0.12, 0.16), (0.86, 0.12), (0.1, 0.48), (0.9, 0.44), (0.16, 0.84), (0.84, 0.86)]
    for j, (fx, fy) in enumerate(spots):
        cx, cy = fx * W, fy * H
        pulse = 1 + 0.12 * math.sin(t * 30 + j * 1.7)
        R = W * 0.11 * pulse * amt
        pts = []
        for k in range(18):
            a = k / 18 * 2 * math.pi + j
            rr = R * (1.0 if k % 2 == 0 else 0.45 + 0.1 * ((j + k) % 3))
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 1.1))
        p = np.array(pts, np.int32)
        cv2.fillPoly(ov, [p], ORANGE if j % 2 else YELLOW, cv2.LINE_AA)
        cv2.polylines(ov, [p], True, INK, max(3, W // 220), cv2.LINE_AA)
        for c in range(3):                                         # stacked chevrons inside the burst
            s = R * (0.32 - 0.08 * c)
            q = np.array([(cx - s, cy - s * 0.7 + c * R * 0.18), (cx, cy - s * 1.2 + c * R * 0.18), (cx + s, cy - s * 0.7 + c * R * 0.18)], np.int32)
            cv2.polylines(ov, [q], False, INK, max(3, W // 260), cv2.LINE_AA)
    return cv2.addWeighted(ov, 0.92 * amt, img, 1 - 0.92 * amt, 0)


def _vignette(img, amt, color=ORANGE):
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    k = (np.clip((d - 0.55) / 0.75, 0, 1) ** 1.6 * amt)[..., None]
    tint = img.astype(np.float32) * 0.35 + np.array(color, np.float32) * 0.25
    return (img.astype(np.float32) * (1 - k) + tint * k).clip(0, 255).astype(np.uint8)


# ------------------------------------------------------------------ public
KANA_FONT = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"      # system font (IPA), only for the manga sound word
_KANA = {}


def _kana_sprite(text, size):
    """Manga sound word (katakana) as a BGRA sprite: solid ink with a thick paper outline. None if the font is missing."""
    key = (text, size)
    if key not in _KANA:
        if not os.path.exists(KANA_FONT):
            _KANA[key] = None
        else:
            f = ImageFont.truetype(KANA_FONT, size)
            st = max(6, size // 9)
            bb = f.getbbox(text, stroke_width=st)
            im = Image.new("RGBA", (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.text((10 - bb[0], 10 - bb[1]), text, font=f, fill=INK[::-1] + (255,), stroke_width=st, stroke_fill=PAPER[::-1] + (255,))
            d.text((10 - bb[0], 10 - bb[1]), text, font=f, fill=INK[::-1] + (255,), stroke_width=max(2, st // 3),
                   stroke_fill=INK[::-1] + (255,))                     # second pass: heavier ink strokes
            a = np.asarray(im)
            _KANA[key] = np.dstack([a[..., 2], a[..., 1], a[..., 0], a[..., 3]]).copy()
    return _KANA[key]


def _kana(img, t, t0=0.06, text="\u30c9\u30f3!", fade_t=0.66):
    """'DON!' slams in at the lower left, tilted (own placement; a generic manga impact word)."""
    H, W = img.shape[:2]
    spr = _kana_sprite(text, int(H * 0.11))
    u = (t - t0) / 0.14
    if spr is None or u <= 0:
        return img
    fade = 1.0 - _ease_out((t - fade_t) / 0.15) if t > fade_t else 1.0
    return _blit(img, spr, W * 0.30, H * 0.86, 1.8 - 0.9 * _back(u), -12, min(1, u * 3) * fade)   # below the caption zone (~0.69 H)


def apply(img, t, variant="M", focus=None):
    """Signature effect on a finished frame. t: seconds since the signature start. Returns a new image."""
    if t < 0 or t > DUR:
        return img
    H, W = img.shape[:2]
    focus = focus or (W / 2, H * 0.42)
    rng = _rng(t, ord(variant[0]))
    if variant == "M":                                            # SIGNATURE V2 (REGELN S7): black-and-white manga moment
        e = _env(t, 0.02, 0.60, 0.12)                             # short way back to colour (no long white fade)
        kick = 1 - _ease_out(t / 0.22)                            # camera impulse: punch-in + roll kick, then a snap back
        snap = math.sin(math.pi * min(1, max(0, (t - 0.60) / 0.12)))
        out = _zoom(img, focus, 1 + 0.16 * kick + 0.05 * snap, 4.0 * kick - 2.0 * snap)
        out = _halftone(out, e, focus)
        out = _speed_lines(out, focus, 0.95 * e, rng, n=150)
        out = _panel(out, e * 0.6, -3.0)
        if t < 0.034:                                             # one short flash frame only
            out = cv2.addWeighted(out, 0.65, np.full_like(out, 255), 0.35, 0)
        shake = (1 - min(1, t / 0.35)) * W * 0.018 * e
        out = _shift(out, rng.normal() * shake, rng.normal() * shake)
        out = _kana(out, t)
        return _letters(out, t, "slam", rng, fill=0.88, sy=1.45, fade_t=0.62)
    if variant == "A":
        e = _env(t, 0.03, 0.70, 0.22)
        out = _halftone(img, e, focus)
        out = _speed_lines(out, focus, 0.9 * e, rng)
        out = _panel(out, e, -3.5)
        if t < 0.06:                                              # impact flash
            out = cv2.addWeighted(out, 0.4, np.full_like(out, 255), 0.6, 0)
        shake = (1 - min(1, t / 0.45)) * W * 0.02 * e
        out = _shift(out, rng.normal() * shake, rng.normal() * shake)
        return _letters(out, t, "slam", rng)
    if variant == "B":
        e = _env(t, 0.06, 0.62, 0.3)
        snap = 1 - _back(max(0, (t - 0.62) / 0.3), 2.6) if t > 0.62 else 1.0   # rubber-band return
        out = _swirl(img, focus, 0.9 * e * snap)
        out = _rgb_split(out, int(22 * e))
        if t < 0.35:
            out = _glitch(out, rng, e * (1 - t / 0.35))
        if 0.0 <= t < 0.04:                                        # one inverted frame
            out = 255 - out
        return _letters(out, t, "jelly", rng)
    # C
    e = _env(t, 0.08, 0.66, 0.3)
    out = _zoom(img, focus, 1 + 0.14 * _ease_out(t / 0.18) * e, 3.0 * e)
    out = _vignette(out, e)
    out = _bursts(out, t, e, rng)
    return _letters(out, t, "rise", rng)


def demo(path_in, path_out, variant, t0=0.3, fps=30, length=2.4):
    """Apply the signature to an existing clip (for previews / the playbook): starts at t0 s."""
    cap = cv2.VideoCapture(path_in)
    W, H = int(cap.get(3)), int(cap.get(4))
    import subprocess
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", path_out], stdin=subprocess.PIPE)
    k = 0
    while k < length * fps:
        ok, fr = cap.read()
        if not ok:
            break
        p.stdin.write(apply(fr, k / fps - t0, variant).tobytes())
        k += 1
    p.stdin.close()
    p.wait()
