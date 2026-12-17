"""EP008 world ("The Tree That Talks Too Much"): the rule = at 80 you become a tree. Person trees (trunk + crown, one
object kept in the branches, a brass plate NAME · 80), the park (night with lamps and the midnight party, day), the
town limit road, paper props with real lettering (textures: plates, notes, the drawing, the card, the certificate),
voxel digits for cake candles, new figures. Purple belongs to Grandma only (cardigan, ink, sugar writing, blossoms).
Reuses the EP004-EP007 helpers through w7 (paths). Figure designs (mfig) stay untouched."""
import math
import os
import sys
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
_EPS = os.path.dirname(_HERE)
_p7 = os.path.join(_EPS, "ep007")
if _p7 not in sys.path:
    sys.path.append(_p7)

import w7               # noqa: E402  (adds the ep006/ep005/ep004t5 paths)
import r3d2             # noqa: E402
import core             # noqa: E402
import kit              # noqa: E402
import veg              # noqa: E402
import vfx              # noqa: E402
import motion as M      # noqa: E402
import cast_ext         # noqa: E402
import sets_ep as SE    # noqa: E402
import mfig             # noqa: E402
from h5 import T, CAST  # noqa: E402
from kit import TIKO, SISTER, stand, simple, lerp, Mt, My, Mx, Ms  # noqa: E402
from mfig import C, GRANDMA, DAD  # noqa: E402
from r3d2 import Mz, MAT_EMIT, MAT_GLASS, MAT_MATTE, MAT_TILE, MAT_GRASS  # noqa: E402
from yard3 import box  # noqa: E402

ss, _cam = T.ss, T._cam
act, with_points = w7.act, w7.with_points
L_NIGHT = w7.L_NIGHT
SKY_N = w7._night_sky(0.0)

# ------------------------------------------------------------------ colours (prims: RGB)
PURPLE = (138, 92, 200)                 # Grandma's cardigan = her ink, her sugar writing, her blossoms
INK_P = (112, 52, 178)                  # purple ink on paper
BRASS = (206, 164, 74)
GOLD = (236, 190, 70)
BARK = C("#6B4226")
BARK_OLD = (92, 70, 54)
WARM_L = (1.0, 0.72, 0.42)              # lamp light (linear-ish RGB)

# ------------------------------------------------------------------ pixel font: digits and signs (sets_ep decals and voxel digits)
SE.GLYPHS.update({
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "·": ["00000", "00000", "00000", "00100", "00000", "00000", "00000"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
})


def vox_text(sc, M_, text, px, depth, col, gloss=0.7, owner="env", mat=None, centre=True):
    """Voxel lettering (5x7 font, one little brick per pixel) in the local XY plane of M_, standing on y=0."""
    w = (len(text) * 6 - 1) * px
    x0 = -w / 2 if centre else 0.0
    kw = dict(owner=owner) if mat is None else dict(owner=owner, mat=mat)
    for i, ch in enumerate(text):
        g = SE.GLYPHS[ch]
        for r_ in range(7):
            for c_ in range(5):
                if g[r_][c_] == "1":
                    sc.add("box", (px * 1.02, px * 1.02, depth, px * 0.18),
                           M_ @ Mt(x0 + (i * 6 + c_ + 0.5) * px, (6.5 - r_) * px, 0), col, gloss, **kw)
    return w


# ------------------------------------------------------------------ textures: paper, brass, card, drawing (real lettering)
FONT_DIR = "/usr/share/fonts/truetype"
F_SERIF = os.path.join(FONT_DIR, "dejavu", "DejaVuSerif-Bold.ttf")
F_SANS = os.path.join(FONT_DIR, "dejavu", "DejaVuSans-Bold.ttf")
F_HAND = os.path.join(FONT_DIR, "freefont", "FreeSansBoldOblique.ttf")
F_MONO = os.path.join(FONT_DIR, "liberation", "LiberationMono-Bold.ttf")
F_TYPE = os.path.join(FONT_DIR, "liberation", "LiberationSerif-Bold.ttf")


def _font(path, size):
    return ImageFont.truetype(path, int(size))


def _paper(w, h, bg, seed=0, fibre=5.0, vign=0.10):
    r = np.random.default_rng(seed)
    a = np.ones((h, w, 3), np.float32) * np.array(bg, np.float32)
    n = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2)
    a += n[..., None] * fibre
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = ((xx / w - 0.5) ** 2 + (yy / h - 0.5) ** 2)
    a *= (1 - vign * v * 2.2)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def _txt(img, xy, text, size, col, font=F_SANS, anchor="mm", hand=0.0, seed=0, spacing=0.0):
    """Draw text; hand > 0 jitters every letter (size, angle, baseline) like handwriting."""
    if hand <= 0:
        d = ImageDraw.Draw(img)
        d.text(xy, text, fill=tuple(col), font=_font(font, size), anchor=anchor)
        return
    r = np.random.default_rng(seed)
    f = _font(font, size)
    widths = [f.getlength(ch) + spacing * size for ch in text]
    W_ = sum(widths)
    x = xy[0] - (W_ / 2 if anchor[0] == "m" else 0)
    for ch, wd in zip(text, widths):
        if ch != " ":
            s = size * (1 + r.uniform(-0.1, 0.1) * hand)
            fc = _font(font, s)
            pad = int(s * 1.6)
            layer = Image.new("L", (pad, pad), 0)
            ImageDraw.Draw(layer).text((pad / 2, pad / 2), ch, fill=255, font=fc, anchor="mm")
            layer = layer.rotate(r.uniform(-9, 9) * hand, resample=Image.BICUBIC)
            colimg = Image.new("RGB", (pad, pad), tuple(col))
            img.paste(colimg, (int(x + wd / 2 - pad / 2), int(xy[1] - pad / 2 + r.uniform(-0.06, 0.06) * s * hand)), layer)
        x += wd


def _np(img, blur=0.0):
    if blur > 0:
        img = img.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(img.convert("RGB"), np.float32)


@lru_cache(maxsize=None)
def plate_tex(text, w=640, h=200):
    """Brass plate with engraved letters and four screws."""
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    base = np.array([214, 172, 82], np.float32) * (1.06 - 0.22 * yy)[..., None] * np.ones((1, w, 1), np.float32)
    rr = np.random.default_rng(len(text))
    base += cv2.GaussianBlur(rr.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=4.0, sigmaY=0.6)[..., None] * 7
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle((8, 8, w - 9, h - 9), outline=(120, 86, 30), width=5)
    for sx, sy in ((26, 26), (w - 27, 26), (26, h - 27), (w - 27, h - 27)):
        d.ellipse((sx - 9, sy - 9, sx + 9, sy + 9), fill=(150, 116, 50), outline=(96, 70, 26), width=2)
        d.line((sx - 6, sy, sx + 6, sy), fill=(80, 58, 22), width=2)
    _txt(img, (w / 2 + 2, h / 2 + 3), text, h * 0.46, (250, 224, 150), F_SERIF)    # light lip of the engraving
    _txt(img, (w / 2, h / 2), text, h * 0.46, (58, 38, 12), F_SERIF)
    return _np(img, 0.5)


@lru_cache(maxsize=None)
def sign_tex(lines, w=900, h=420, bg=(250, 250, 246), fg=(24, 24, 28), border=(24, 24, 28), size=0.34):
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((10, 10, w - 11, h - 11), radius=26, outline=border, width=14)
    n = len(lines)
    for i, ln in enumerate(lines):
        _txt(img, (w / 2, h * (i + 0.5) / n + (6 if n > 1 else 0)), ln, h * size * (1.0 if i == 0 else 0.7), fg, F_SANS)
    return _np(img, 0.4)


@lru_cache(maxsize=None)
def note_tex(lines, w=720, h=480, ink=INK_P, seed=3, size=0.17, lined=True, heart=False, bg=(250, 248, 238)):
    """A handwritten note (lined paper)."""
    img = _paper(w, h, bg, seed)
    d = ImageDraw.Draw(img)
    if lined:
        for y in np.arange(h * 0.22, h, h * 0.16):
            d.line((0, int(y), w, int(y)), fill=(170, 196, 226), width=3)
        d.line((int(w * 0.1), 0, int(w * 0.1), h), fill=(230, 150, 150), width=3)
    n = len(lines)
    for i, ln in enumerate(lines):
        _txt(img, (w * 0.54, h * (0.5 + (i - (n - 1) / 2) * 0.3)), ln, h * size, ink, F_HAND, hand=1.0, seed=seed + i)
    if heart:                                                    # a drawn heart in the same ink
        cx, cy, s = w * 0.84, h * 0.87, h * 0.06                 # below the last line, never over the words
        pts = [(cx + s * 16 * math.sin(a) ** 3 / 16, cy - s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16)
               for a in np.linspace(0, 2 * math.pi, 40)]
        d.polygon(pts, fill=tuple(ink))
    return _np(img, 0.5)


@lru_cache(maxsize=None)
def drawing_tex(w=900, h=1200):
    """Tiko's drawing on the fridge, aged 6: Grandma (purple) and a small boy, a tree, crayon letters."""
    img = _paper(w, h, (252, 250, 244), 11, fibre=4.0)
    d = ImageDraw.Draw(img)
    r = np.random.default_rng(5)

    def crayon(pts, col, wd):
        for k in range(3):
            j = [(x + r.uniform(-3, 3), y + r.uniform(-3, 3)) for x, y in pts]
            d.line(j, fill=col, width=wd, joint="curve")
    crayon([(0, h * 0.86), (w, h * 0.84)], (90, 170, 70), 16)                                      # grass
    crayon([(w * 0.8, h * 0.84), (w * 0.8, h * 0.6)], (120, 80, 40), 26)                            # a little tree
    for a in np.linspace(0, 2 * math.pi, 9):
        d.ellipse((w * 0.8 + 80 * math.cos(a) - 60, h * 0.52 + 70 * math.sin(a) - 60, w * 0.8 + 80 * math.cos(a) + 60,
                   h * 0.52 + 70 * math.sin(a) + 60), outline=(60, 150, 60), width=10)
    d.ellipse((w * 0.86, h * 0.06, w * 0.98, h * 0.15), outline=(245, 200, 40), width=12)          # sun
    # Grandma: purple dress triangle, round head, grey bun, glasses
    gx, gy = w * 0.32, h * 0.58
    crayon([(gx, gy - 70), (gx - 110, gy + 170), (gx + 110, gy + 170), (gx, gy - 70)], PURPLE, 14)
    d.ellipse((gx - 62, gy - 200, gx + 62, gy - 76), outline=(240, 190, 40), width=10)
    d.ellipse((gx - 36, gy - 248, gx + 36, gy - 186), outline=(150, 150, 160), width=10)
    for sx in (-24, 24):
        d.ellipse((gx + sx - 20, gy - 160, gx + sx + 20, gy - 124), outline=(40, 40, 40), width=6)
    crayon([(gx - 30, gy - 104), (gx, gy - 92), (gx + 30, gy - 104)], (200, 40, 40), 6)
    # small Tiko: red hoodie, red cap, holding her hand
    tx, ty = w * 0.56, h * 0.66
    crayon([(tx - 50, ty - 30), (tx + 50, ty - 30), (tx + 50, ty + 80), (tx - 50, ty + 80), (tx - 50, ty - 30)], (210, 40, 40), 12)
    d.ellipse((tx - 46, ty - 120, tx + 46, ty - 30), outline=(240, 190, 40), width=9)
    crayon([(tx - 50, ty - 112), (tx + 40, ty - 112)], (210, 40, 40), 18)
    crayon([(tx - 30, ty + 80), (tx - 30, ty + 160)], (40, 40, 50), 12)
    crayon([(tx + 30, ty + 80), (tx + 30, ty + 160)], (40, 40, 50), 12)
    crayon([(gx + 100, gy + 40), (tx - 50, ty)], (240, 190, 40), 10)                               # holding hands
    _txt(img, (w / 2, h * 0.14), "DON'T BE A TREE", h * 0.075, (30, 70, 200), F_SANS, hand=1.6, seed=21, spacing=0.06)
    _txt(img, (w / 2, h * 0.235), "TILL I'M 10", h * 0.085, (220, 40, 40), F_SANS, hand=1.6, seed=22, spacing=0.06)
    _txt(img, (w * 0.62, h * 0.94), "TIKO, 6", h * 0.05, (30, 30, 30), F_SANS, hand=1.4, seed=23, spacing=0.05)
    return _np(img, 0.6)


@lru_cache(maxsize=None)
def card_tex(w=960, h=600):
    """The town's brass-plate card: SUNDAY · MIDNIGHT · NEXT TO HENRY (black and green, never purple)."""
    img = _paper(w, h, (246, 240, 222), 9, fibre=3.0)
    d = ImageDraw.Draw(img)
    d.rectangle((18, 18, w - 19, h - 19), outline=(40, 90, 50), width=8)
    d.rectangle((34, 34, w - 35, h - 35), outline=(40, 90, 50), width=3)
    cx, cy = w / 2, h * 0.2                                                   # little tree emblem
    d.rectangle((cx - 7, cy, cx + 7, cy + 40), fill=(90, 60, 36))
    d.ellipse((cx - 40, cy - 52, cx + 40, cy + 14), fill=(50, 120, 60))
    _txt(img, (w / 2, h * 0.43), "ROSE · 80", h * 0.11, (30, 30, 30), F_SERIF)
    _txt(img, (w / 2, h * 0.62), "SUNDAY · MIDNIGHT", h * 0.085, (30, 30, 30), F_TYPE)
    _txt(img, (w / 2, h * 0.78), "NEXT TO HENRY", h * 0.085, (30, 30, 30), F_TYPE)
    return _np(img, 0.5)


@lru_cache(maxsize=None)
def countdown_tex(n, w=560, h=640):
    """Tiko's home-made countdown block: red header DAYS LEFT, a big number in his handwriting."""
    img = _paper(w, h, (250, 250, 246), 30 + n, fibre=3.0)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, int(h * 0.24)), fill=(206, 46, 56))
    for x in np.linspace(40, w - 40, 6):
        d.ellipse((x - 12, 18, x + 12, 42), fill=(250, 240, 236))
    _txt(img, (w / 2, h * 0.15), "DAYS LEFT", h * 0.085, (255, 255, 255), F_SANS)
    _txt(img, (w / 2, h * 0.62), str(n), h * 0.52, (24, 24, 30), F_SANS, hand=0.8, seed=n)
    return _np(img, 0.5)


@lru_cache(maxsize=None)
def cert_tex(name="ROSE", year="1942", overwrite=True, w=900, h=1200):
    """Certificate of birth. Rose's: BORN 194_ - a black 2 with a purple 6 written over it (overwrite=True)."""
    img = _paper(w, h, (244, 238, 216), 17, fibre=3.5)
    d = ImageDraw.Draw(img)
    d.rectangle((22, 22, w - 23, h - 23), outline=(110, 90, 60), width=10)
    d.rectangle((44, 44, w - 45, h - 45), outline=(110, 90, 60), width=3)
    _txt(img, (w / 2, h * 0.1), "TOWN ARCHIVE", h * 0.035, (70, 60, 50), F_TYPE)
    _txt(img, (w / 2, h * 0.18), "CERTIFICATE", h * 0.06, (30, 28, 26), F_TYPE)
    _txt(img, (w / 2, h * 0.24), "OF BIRTH", h * 0.045, (30, 28, 26), F_TYPE)
    d.line((w * 0.15, h * 0.3, w * 0.85, h * 0.3), fill=(110, 90, 60), width=3)
    _txt(img, (w / 2, h * 0.4), name, h * 0.085, (24, 24, 24), F_TYPE)
    # BORN + year (the last digit drawn apart so that it can be overwritten)
    f = _font(F_MONO, h * 0.1)
    head = "BORN " + year[:3]
    wd = f.getlength(head + "0")
    x0, y0 = w / 2 - wd / 2, h * 0.56
    d.text((x0, y0), head, fill=(24, 24, 24), font=f, anchor="lm")
    xd = x0 + f.getlength(head)
    d.text((xd, y0), year[3], fill=(24, 24, 24), font=f, anchor="lm")
    if overwrite:
        _txt(img, (xd + f.getlength("0") / 2 + 4, y0 - 4), "6", h * 0.12, INK_P, F_HAND, hand=0.6, seed=6)
    for i in range(5):                                                      # small typed lines
        y = h * (0.68 + i * 0.035)
        d.line((w * 0.18, y, w * (0.82 - 0.08 * (i % 2)), y), fill=(150, 140, 120), width=4)
    d.ellipse((w * 0.62, h * 0.82, w * 0.84, h * 0.82 + w * 0.22), outline=(170, 40, 40), width=8)     # red seal stamp
    _txt(img, (w * 0.73, h * 0.82 + w * 0.11), "SEAL", h * 0.03, (170, 40, 40), F_TYPE)
    return _np(img, 0.5)


@lru_cache(maxsize=None)
def label_tex(text, w=320, h=120):
    img = _paper(w, h, (236, 228, 204), len(text), fibre=3.0, vign=0.2)
    _txt(img, (w / 2, h / 2 + 2), text, h * 0.56, (28, 26, 24), F_TYPE)
    return _np(img, 0.4)


@lru_cache(maxsize=None)
def clock_tex(w=512):
    """A clock face (hands are 3D boxes on top): white dial, bold numerals."""
    img = Image.new("RGB", (w, w), (40, 34, 30))
    d = ImageDraw.Draw(img)
    d.ellipse((6, 6, w - 7, w - 7), fill=(248, 246, 236))
    for k in range(60):
        a = k * math.pi / 30
        r0 = w * (0.40 if k % 5 else 0.37)
        d.line((w / 2 + r0 * math.sin(a), w / 2 - r0 * math.cos(a), w / 2 + w * 0.44 * math.sin(a), w / 2 - w * 0.44 * math.cos(a)),
               fill=(30, 30, 30), width=(7 if k % 5 == 0 else 3))
    for k in range(1, 13):
        a = k * math.pi / 6
        _txt(img, (w / 2 + w * 0.3 * math.sin(a), w / 2 - w * 0.3 * math.cos(a)), str(k), w * 0.09, (30, 30, 30), F_SERIF)
    arr = _np(img, 0.6)
    yy, xx = np.mgrid[0:w, 0:w]
    out = ((xx - w / 2) ** 2 + (yy - w / 2) ** 2) > (w / 2 - 6) ** 2
    arr[out] = (40, 34, 30)
    return arr


def tex_quad(sc, M_, w, h, img, z=0.0, owner="env", parent=-1):
    """A textured rectangle w x h centred in the local XY plane of M_ (front = +z local), lifted by z."""
    o = (M_ @ np.array([-w / 2, -h / 2, z, 1.0]))[:3]
    sc.tex(o, M_[:3, 0] * w, M_[:3, 1] * h, img, parent, owner)


def clock_hands(sc, M_, hh, mm, r, owner="env", col=(24, 22, 20)):
    """Hour and minute hands on a dial of radius r (dial plane = local XY of M_, facing +z)."""
    ah = -((hh % 12) + mm / 60.0) * 30.0
    am = -mm * 6.0
    sc.add("box", (r * 0.09, r * 0.55, r * 0.05, r * 0.02), M_ @ Mz(ah) @ Mt(0, r * 0.24, r * 0.05), col, 0.6, owner=owner)
    sc.add("box", (r * 0.06, r * 0.8, r * 0.05, r * 0.02), M_ @ Mz(am) @ Mt(0, r * 0.36, r * 0.1), col, 0.6, owner=owner)
    sc.add("cyl", (r * 0.07, r * 0.07, r * 0.16, 12), M_ @ Mt(0, 0, r * 0.08) @ Mx(90), col, 0.6, owner=owner)


def paper(sc, M_, w, h, img, owner="env", thick=0.04, col=(246, 242, 230)):
    """A sheet of paper/card: a thin box with the texture on its top (+y local), lying in the XZ plane of M_."""
    sc.add("box", (w, thick, h, 0.01), M_ @ Mt(0, thick / 2, 0), col, 0.3, owner=owner, mat=MAT_MATTE)
    tex_quad(sc, M_ @ Mt(0, thick + 0.004, 0) @ Mx(-90), w, h, img, owner=owner)


# ------------------------------------------------------------------ new figures (from existing parts; mfig untouched)
def _acc_walter_hat(sc, d, Hm, owner, head):
    """Walter's brown hat with the red feather (the same hat that lands in his branches)."""
    brown = (92, 66, 48)
    sc.add("cyl", (1.95, 1.95, 0.14, 28), Hm @ Mt(0, 1.05, 0), brown, 0.35, owner=owner, mat=MAT_MATTE, bias=0.16)
    sc.add("cyl", (1.2, 1.3, 1.3, 24), Hm @ Mt(0, 1.75, 0), brown, 0.35, owner=owner, mat=MAT_MATTE, bias=0.16)
    sc.add("cyl", (1.32, 1.32, 0.3, 24), Hm @ Mt(0, 1.3, 0), (40, 34, 30), 0.5, owner=owner, bias=0.16)
    sc.add("sph", (), Hm @ Mt(1.0, 2.05, 0.45) @ Mz(-30) @ Ms(0.16, 1.0, 0.06), (210, 50, 40), 0.6, owner=owner, mat=MAT_MATTE, bias=0.16)


cast_ext.ACC.setdefault("walter_hat", _acc_walter_hat)


def _acc_shades_dark(sc, d, Hm, owner, head):
    """Round black glasses with a thin gold bridge (the richest man; never purple)."""
    for sg in (-1, 1):
        cast_ext._cyl(sc, Hm, owner, (sg * 0.45, 0.16, 1.2), 0.32, 0.32, 0.07, (18, 18, 22), 0.95, rx=90)
    cast_ext._cyl(sc, Hm, owner, (0, 0.22, 1.2), 0.04, 0.04, 0.32, GOLD, 0.9, rz=90)


cast_ext.ACC.setdefault("shades_dark", _acc_shades_dark)

WALTER = cast_ext._fig("walter", "#7A6A48", "#3E4048", "bald", C("#E8E8EC"), acc=("walter_hat",), brows=C("#E8E8EC"),
                       torso_print=("vest",), face_extra=("mustache", "wrinkles"), feet=C("#3A2A1E"))
WIFE = cast_ext._fig("wife", "#2E7F86", "#3A3550", "swept", C("#C9C9D2"), brows=C("#A8A8B2"), torso_print=("plain",),
                     face_extra=("wrinkles", "lashes"), feet=C("#3A2A1E"))
RICH = cast_ext._fig("rich", "#202026", "#1A1A20", "swept", C("#F4F4F6"), acc=("shades_dark",), brows=C("#F4F4F6"),
                     torso_print=("shirt_tie",), face_extra=("wrinkles",), feet=(16, 16, 18))
CLERK = cast_ext._fig("clerk", "#56687E", "#2C3038", "flat", C("#3A2A1E"), brows=C("#3A2A1E"), torso_print=("vest",),
                      face_extra=("glasses",), feet=(28, 26, 26))
FRIEND = kit.KID
POSTMAN = CAST["postman"]
NEIGHBOURS = [CAST["painter"], CAST["hippie"], CAST["chef"], kit.PASSER1, kit.PASSER2]


# ------------------------------------------------------------------ hand props
def P_cane(sc, M_, owner="env", length=6.0):
    """Gold cane (origin = grip), shaft pointing down -y, crook over the hand."""
    sc.add("cyl", (0.16, 0.13, length, 12), M_ @ Mt(0, -length / 2, 0), GOLD, 0.95, owner=owner)
    sc.add("tube", (0.55, 0.38, 0.3, math.pi, 2 * math.pi, 16), M_ @ Mt(0.55, 0.05, 0) @ Mx(90), GOLD, 0.95, owner=owner)
    sc.add("sph", (), M_ @ Mt(0, -length, 0) @ Ms(0.2), (40, 34, 30), 0.6, owner=owner)


def P_suitcase(sc, M_, owner="env", col=(120, 74, 42), open_=0.0):
    """Suitcase (origin = bottom centre)."""
    sc.add("box", (3.0, 2.2, 0.95, 0.12), M_ @ Mt(0, 1.1, 0), col, 0.55, owner=owner)
    sc.add("box", (3.06, 0.22, 1.0, 0.04), M_ @ Mt(0, 1.4, 0), (70, 44, 26), 0.5, owner=owner)
    for x in (-1.0, 1.0):
        sc.add("box", (0.22, 0.3, 1.02, 0.03), M_ @ Mt(x, 1.85, 0), GOLD, 0.9, owner=owner)
    sc.add("tube", (0.5, 0.36, 0.22, math.pi, 2 * math.pi, 12), M_ @ Mt(0, 2.25, 0) @ Mx(90), (60, 38, 22), 0.5, owner=owner)


def P_thermos(sc, M_, owner="env"):
    sc.add("cyl", (0.36, 0.36, 1.8, 14), M_ @ Mt(0, 0.2, 0), (60, 110, 160), 0.8, owner=owner)
    sc.add("cyl", (0.38, 0.38, 0.45, 14), M_ @ Mt(0, 1.3, 0), (200, 200, 206), 0.9, owner=owner)


def P_pen(sc, M_, owner="env"):
    sc.add("cyl", (0.12, 0.1, 1.9, 10), M_ @ Mt(0, 0.4, 0), PURPLE, 0.85, owner=owner)
    sc.add("cyl", (0.13, 0.13, 0.4, 10), M_ @ Mt(0, 1.2, 0), (230, 230, 236), 0.9, owner=owner)


def P_flashlight(sc, M_, owner="env", on=True):
    sc.add("cyl", (0.26, 0.22, 1.7, 12), M_ @ Mx(90) @ Mt(0, 0.4, 0), (40, 40, 46), 0.7, owner=owner)
    sc.add("cyl", (0.38, 0.3, 0.5, 14), M_ @ Mx(90) @ Mt(0, 1.4, 0), (60, 60, 66), 0.8, owner=owner)
    if on:
        sc.add("cyl", (0.3, 0.3, 0.06, 14), M_ @ Mx(90) @ Mt(0, 1.66, 0), (560, 540, 470), 0.5, owner=owner, mat=MAT_EMIT, shadow=False)


# ------------------------------------------------------------------ person trees
ITEM_BRANCH = (0.62, 22.0)               # side branch: height (fraction of the trunk), angle up (deg)


def _crown(s, seed):
    r = np.random.default_rng(seed)
    out = []
    for k in range(9):
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(0.0, 3.4) * s
        rr = r.uniform(2.4, 3.6) * s
        yy = r.uniform(-1.6, 2.6) * s
        out.append((d * math.cos(a), yy, d * math.sin(a), rr, int(r.integers(len(veg.LEAF_COLS)))))
    out.sort(key=lambda c: c[1])                     # lower balls grow first
    return out


def tree_top(x, z, s=1.0, y=0.0):
    """World point at the top of the trunk (where the crown starts)."""
    return np.array([x, y + 9.0 * s, z])


def item_spot(x, z, s=1.0, side=1.0, y=0.0):
    """World point at the end of the item branch (where the kept object rests)."""
    h = 9.0 * s * ITEM_BRANCH[0]
    L = 3.6 * s
    a = math.radians(ITEM_BRANCH[1])
    return np.array([x + side * (0.7 * s + L * math.cos(a)), y + h + L * math.sin(a) + 0.1 * s, z + 0.8 * s])


def ptree(sc, x, z, s=1.0, seed=0, grow=1.0, sway=0.0, t=0.0, item=None, plate=None, side=1.0, y=0.0, owner="env",
          blossom=0.0, gnarl=0.0, bark=None, leaf_tint=1.0, plate_k=1.0):
    """A person tree. grow 0..1 (trunk rises, crown balls pop in from low to high), sway = whisper (crown leans/breathes),
    item = 'hat' | 'suitcase' | 'cane' | 'glasses' | None on a side branch (side +1 right, -1 left), plate = 'NAME · 80'
    (brass plate on the trunk, plate_k 0..1 slides it on), blossom 0..1 purple blossoms (Grandma only), gnarl 0..1 old
    and crooked (the richest man)."""
    g = max(0.0, min(1.0, grow))
    if g <= 0.001:
        return
    gt = ss(0.0, 0.55, g)
    th = 9.0 * s * (0.18 + 0.82 * gt)
    bark = bark or (BARK_OLD if gnarl > 0 else BARK)
    r0 = 0.95 * s * (0.45 + 0.55 * gt) * (1 + 0.25 * gnarl)
    lean = gnarl * 9.0
    T0 = Mt(x, y, z) @ My(seed * 37 % 360 if gnarl else 0) @ Mz(lean)
    sc.add("cyl", (r0, 0.78 * r0, th, 14), T0 @ Mt(0, th / 2, 0), bark, 0.45, owner=owner, mat=MAT_MATTE)
    if gnarl > 0:                                                           # roots and a crooked upper trunk
        for a in (20, 140, 260):
            sc.add("cyl", (0.5 * s, 0.2 * s, 3.2 * s, 8), T0 @ My(a) @ Mt(1.0 * s, 0.4 * s, 0) @ Mz(-70), bark, 0.45, owner=owner, mat=MAT_MATTE)
        sc.add("cyl", (0.7 * r0, 0.55 * r0, th * 0.45, 12), T0 @ Mt(0, th * 0.98, 0) @ Mz(-2 * lean) @ Mt(0, th * 0.2, 0), bark, 0.45,
               owner=owner, mat=MAT_MATTE)
    top = (T0 @ np.array([0, th, 0, 1.0]))[:3]
    if gnarl > 0:
        top = top + np.array([-0.18 * th * math.sin(math.radians(lean)), th * 0.4, 0])
    rr_ = np.random.default_rng(seed)
    for a in (40, 160, 280):                                                # short branches into the crown
        aa = math.radians(a + rr_.uniform(-20, 20))
        sc.add("cyl", (0.35 * s * gt + 0.05, 0.25 * s * gt + 0.04, 3.2 * s * gt + 0.1, 8),
               Mt(top[0] + 1.0 * s * math.cos(aa) * gt, top[1] - 0.6 * s, top[2] + 1.0 * s * math.sin(aa) * gt)
               @ My(-math.degrees(aa)) @ Mz(-50), bark, 0.45, owner=owner, mat=MAT_MATTE)
    # the item branch
    kb = ss(0.35, 0.7, g)
    if item and kb > 0:
        h = th * ITEM_BRANCH[0]
        L = 3.6 * s * kb
        bm = Mt(x + side * 0.6 * s, y + h, z + 0.8 * s) @ Mz(side * -(90 - ITEM_BRANCH[1]))
        sc.add("cyl", (0.32 * s, 0.12 * s, L * 1.35, 8), bm @ Mt(0, L * 1.35 / 2, 0), bark, 0.45, owner=owner, mat=MAT_MATTE)
        if kb > 0.5:                                                        # a leafy tuft at the tip
            tip = (bm @ np.array([0, L * 1.35, 0, 1.0]))[:3]
            sc.add("sph", (), Mt(*tip) @ Ms(1.1 * s * kb, 0.9 * s * kb, 1.1 * s * kb), veg.LEAF_COLS[seed % len(veg.LEAF_COLS)], 0.42,
                   owner=owner, mat=MAT_MATTE)
    # crown
    sw = sway * math.sin(t * 2.1 + seed * 0.7)
    breathe = 1.0 + 0.03 * sway * math.sin(t * 5.3 + seed)
    for k, (dx, dy, dz, rr, ci) in enumerate(_crown(s, seed)):
        kk = ss(0.25 + 0.06 * k, 0.55 + 0.05 * k, g)
        if kk <= 0.01:
            continue
        col = veg.LEAF_COLS[ci]
        col = tuple(int(c * leaf_tint) for c in col)
        hh = (dy + 3.6 * s + 2.6 * s)
        px = top[0] + dx * kk + sw * 0.08 * hh
        sc.add("sph", (), Mt(px, top[1] + 3.6 * s + dy * kk, top[2] + dz * kk) @ Ms(rr * kk * breathe, rr * 0.86 * kk * breathe, rr * kk * breathe),
               col, 0.42, owner=owner, mat=MAT_MATTE)
    if blossom > 0:                                                         # purple blossoms on the crown surface
        rb = np.random.default_rng(seed + 99)
        cr = _crown(s, seed)
        for k in range(46):
            dx, dy, dz, rr, _ = cr[int(rb.integers(len(cr)))]
            u = rb.normal(0, 1, 3)
            u[1] = abs(u[1]) * 0.6 + 0.2
            if u[2] < -0.2:
                u[2] = -u[2]
            u /= np.linalg.norm(u)
            kk = ss(k / 46.0 * 0.6, k / 46.0 * 0.6 + 0.4, blossom)
            if kk <= 0.01:
                continue
            p = np.array([top[0] + dx + sw * 0.08 * 6 * s, top[1] + 3.6 * s + dy, top[2] + dz]) + u * rr * 0.92
            col = PURPLE if k % 3 else (196, 150, 236)
            sc.add("sph", (), Mt(*p) @ Ms(0.5 * s * kk), col, 0.55, owner=owner, mat=MAT_MATTE)
    if item and kb > 0.6:
        P = item_spot(x, z, s, side, y)
        P[1] = y + th * ITEM_BRANCH[0] + 3.6 * s * math.sin(math.radians(ITEM_BRANCH[1])) + 0.1 * s
        ITEMS[item](sc, P, s, side, owner)
    if plate and plate_k > 0.01:
        ph = min(5.2, th * 0.55)
        Mp = Mt(x, y + ph, z) @ Mt(0, 0, r0 * 0.93 + 0.1 + (1 - plate_k) * 3.0)
        sc.add("box", (2.6, 0.86, 0.12, 0.04), Mp, BRASS, 0.9, owner=owner)
        tex_quad(sc, Mp, 2.5, 0.78, plate_tex(plate), z=0.065, owner=owner)


def _i_hat(sc, P, s, side, owner):
    kit.P_hat(sc, Mt(*P) @ Mt(0, 0.12, 0) @ Mz(-side * 8) @ Ms(0.5), owner=owner)


def _i_suitcase(sc, P, s, side, owner):
    P_suitcase(sc, Mt(P[0], P[1] - 2.3, P[2]) @ My(10 * side), owner, col=(46, 118, 186))      # a blue travel case (not bark brown)


def _i_cane(sc, P, s, side, owner):
    P_cane(sc, Mt(P[0] - 0.4 * side, P[1] + 0.15, P[2]) @ Mz(side * 6), owner, length=5.0)


def _i_glasses(sc, P, s, side, owner):
    k = 1.45                                                                      # QC1: bigger, purple frame (hers) so it reads at night
    Mg = Mt(P[0] - side * 1.3 * s / 1.2, P[1] + 0.32 * k, P[2] + 0.1) @ Mz(-side * 5) @ Ms(k)   # sits on the branch, clear of the tuft
    fr = PURPLE
    for sx in (-0.62, 0.62):
        sc.add("tube", (0.5, 0.4, 0.12, 0.0, 2 * math.pi, 18), Mg @ Mt(sx, 0, 0) @ Mx(90), fr, 0.8, owner=owner)
        sc.add("cyl", (0.42, 0.42, 0.03, 18), Mg @ Mt(sx, 0, 0) @ Mx(90), (230, 236, 246), 1.0, owner=owner, mat=MAT_GLASS, shadow=False)
    sc.add("box", (0.3, 0.1, 0.1, 0.03), Mg @ Mt(0, 0.12, 0), fr, 0.8, owner=owner)
    for sx in (-1.08, 1.08):
        sc.add("box", (0.1, 0.1, 1.5, 0.03), Mg @ Mt(sx, 0.05, -0.72), fr, 0.8, owner=owner)


ITEMS = {"hat": _i_hat, "suitcase": _i_suitcase, "cane": _i_cane, "glasses": _i_glasses, "branch": lambda *a: None}


# ------------------------------------------------------------------ park furniture
def bench(sc, x, z, yaw=0.0, L=9.0, wood=(150, 104, 62), owner="env"):
    """Park bench facing +z local (seat top at y = 2.35, like the dining chairs, so sitting figures fit)."""
    Mb = Mt(x, 0, z) @ My(yaw)
    for sx in (-L / 2 + 0.8, L / 2 - 0.8):
        sc.add("box", (0.5, 2.0, 2.8, 0.08), Mb @ Mt(sx, 1.0, 0.0), (44, 46, 50), 0.7, owner=owner)
        sc.add("box", (0.5, 4.4, 0.5, 0.08), Mb @ Mt(sx, 2.6, -1.4), (44, 46, 50), 0.7, owner=owner)
    for k in range(3):
        sc.add("box", (L, 0.28, 0.8, 0.08), Mb @ Mt(0, 2.2, -1.0 + k * 0.9), wood, 0.5, owner=owner)
    for k in range(2):
        sc.add("box", (L, 0.7, 0.22, 0.08), Mb @ Mt(0, 3.6 + k * 1.0, -1.55), wood, 0.5, owner=owner)


BENCH_SEAT_Y = 2.35
SIT_Y = BENCH_SEAT_Y - 1.55              # build(..., y=SIT_Y, sit=True) sits on the bench


def lantern(sc, x, z, h=14.0, owner="env"):
    sc.add("cyl", (0.9, 1.0, 1.2, 14), Mt(x, 0.6, z), (34, 38, 42), 0.7, owner=owner)
    sc.add("cyl", (0.3, 0.38, h, 12), Mt(x, h / 2, z), (34, 38, 42), 0.7, owner=owner)
    sc.add("box", (1.9, 0.3, 1.9, 0.08), Mt(x, h + 0.15, z), (34, 38, 42), 0.7, owner=owner)
    sc.add("box", (1.5, 2.0, 1.5, 0.1), Mt(x, h + 1.3, z), (255 * 2, 206 * 2, 130 * 2), 0.5, mat=MAT_EMIT, shadow=False, owner=owner)
    sc.add("cyl", (0.2, 1.35, 1.0, 4), Mt(x, h + 2.8, z) @ My(45), (34, 38, 42), 0.7, owner=owner)


def lantern_light(x, z, h=14.0, i=2.6, rng=34.0, col=WARM_L):
    return ((x, h + 1.3, z), col, i, rng)


def park_clock(sc, x, z, hh=0, mm=0, owner="env", h=15.0):
    """Clock on a post (dial faces +z); hands from hh:mm."""
    sc.add("cyl", (0.45, 0.55, h, 12), Mt(x, h / 2, z), (30, 60, 46), 0.7, owner=owner)
    sc.add("cyl", (2.4, 2.4, 0.9, 32), Mt(x, h + 2.0, z) @ Mx(90), (30, 60, 46), 0.7, owner=owner)
    Md = Mt(x, h + 2.0, z + 0.47)
    tex_quad(sc, Md, 4.2, 4.2, clock_tex(), z=0.0, owner=owner)
    clock_hands(sc, Md, hh, mm, 2.0, owner=owner)


# ------------------------------------------------------------------ the park
PATH = (-6.0, 2.0)                       # gravel path z0..z1 (along x)
LANTERNS = [(-64.0, -9.0), (-36.0, -9.0), (-4.0, -9.0), (28.0, -9.0), (58.0, -9.0), (90.0, -9.0)]
HENRY = (-28.0, -27.0)                   # Grandpa's tree (hat in the branches, plate HENRY · 80)
ROSE = (-10.0, -27.0)                    # where Grandma's tree will grow (glasses, purple blossoms)
BENCH = (-19.0, -21.0)                   # the bench between the two (faces +z)
WALTER_P = (6.0, -23.0)                  # Walter's spot at the midnight party (right behind the cake table)
TABLE = (6.0, -16.0)                     # the cake table at the party (Walter stands right behind it)
CLOCK_P = (1.0, -32.0)                   # the park clock behind Walter's spot (B02 tilts from it to his trunk)
OTTO = (52.0, -30.0)                     # Otto's tree with a rope swing (branch to the left)
DOG_TREE = (-52.0, -20.0)                # the tree the dog reads (FRANK · 80)
DOG_LAMP = (-45.0, -14.0)                # ... and the lamppost it picks instead
S_HENRY, S_ROSE, S_WALTER = 1.25, 1.2, 1.2

ALLEY = []                               # static person trees: (x, z, s, seed, item, plate, side)
_NAMES = ["MAY", "LEO", "ANNA", "HUGO", "IDA", "PAUL", "ELSA", "BEN", "OLGA", "KARL", "LISA", "TOM", "VERA", "JAN", "NORA", "EMIL",
          "GRETA", "FINN", "MARTA", "OSKAR"]


def _alley():
    out, k = [], 0
    for x in np.arange(-130.0, 131.0, 17.0):
        if any(abs(x - px) < 9 for px in (HENRY[0], ROSE[0], WALTER_P[0], OTTO[0], DOG_TREE[0], CLOCK_P[0])):
            continue
        z = -40.0 - 4.0 * math.sin(x * 0.37)
        out.append((float(x), z, 1.1 + 0.25 * math.sin(x * 1.3), 200 + k, None, _NAMES[k % len(_NAMES)] + " · 80", 1.0))
        k += 1
    for x in np.arange(-136.0, 137.0, 21.0):                                  # second, older row further back
        out.append((float(x) + 6.0, -66.0 - 5.0 * math.cos(x * 0.21), 1.45 + 0.3 * math.cos(x), 400 + k, None, None, 1.0))
        k += 1
    return out


ALLEY = _alley()


def park_set(sc):
    box(sc, -170, -0.8, -150, 170, 0.0, 70, (64, 128, 56), 0.4, MAT_GRASS, layer=0)
    box(sc, -170, -0.8, PATH[0], 170, 0.12, PATH[1], (196, 180, 146), 0.35, MAT_TILE, layer=0)                  # gravel path
    sc.add("cyl", (17.0, 17.0, 0.24, 48), Mt(12.0, 0.0, -20.0), (190, 174, 140), 0.35, mat=MAT_TILE, layer=0)  # party clearing
    sc.add("cyl", (11.0, 11.0, 0.24, 40), Mt(BENCH[0], 0.0, -24.0), (190, 174, 140), 0.35, mat=MAT_TILE, layer=0)
    veg.hedge(sc, -170, -92, 170, -92, h=5.0, seed=8)                                                          # back hedge
    for x, z, s, seed, item, plate, side in ALLEY:
        ptree(sc, x, z, s, seed, item=item, plate=plate, side=side)
    ptree(sc, *DOG_TREE, s=1.15, seed=77, plate="FRANK · 80")
    ptree(sc, *OTTO, s=1.3, seed=91, item=None, plate="OTTO · 80", side=-1)
    park_clock(sc, *CLOCK_P, 0, 0)
    for x, z in LANTERNS:
        lantern(sc, x, z)
    lantern(sc, *DOG_LAMP)
    bench(sc, *BENCH)
    bench(sc, -78.0, -12.0, L=8.0)
    bench(sc, 74.0, -12.0, L=8.0)
    veg.lawn_detail(sc, [(-90.0, -60.0, 90.0, -8.0), (-90.0, 3.0, 90.0, 30.0)], 0.1, 81,
                    avoid_boxes=[(-40, -34, 0, -14), (-6, -40, 32, -4), (40, -40, 64, -20)], flowers=0.04)


def lamp_points(target, n=3, i=2.6, extra=()):
    """The n lanterns nearest to the camera target, as point lights."""
    tx, tz = float(target[0]), float(target[2])
    near = sorted(LANTERNS, key=lambda p: (p[0] - tx) ** 2 + (p[1] - tz) ** 2)[:n]
    return [lantern_light(x, z, i=i) for x, z in near] + list(extra)


# party dress: string lights between four poles, the table with the cake
POLES = [(-10.0, -6.0), (34.0, -6.0), (-10.0, -34.0), (34.0, -34.0)]
BULB_COLS = [(255 * 2, 200 * 2, 110 * 2), (255 * 2, 150 * 2, 90 * 2), (255 * 2, 226 * 2, 150 * 2)]


def party(sc, owner="env", on=1.0):
    for x, z in POLES:
        sc.add("cyl", (0.28, 0.32, 16.0, 10), Mt(x, 8.0, z), (70, 54, 40), 0.5, owner=owner, mat=MAT_MATTE)
    for (xa, za), (xb, zb) in ((POLES[0], POLES[1]), (POLES[2], POLES[3]), (POLES[0], POLES[3]), (POLES[1], POLES[2])):
        n = 15
        for k in range(n + 1):
            u = k / n
            p = np.array([xa + (xb - xa) * u, 16.0 - 3.2 * 4 * u * (1 - u), za + (zb - za) * u])
            if k < n:
                q = np.array([xa + (xb - xa) * (u + 1 / n), 16.0 - 3.2 * 4 * (u + 1 / n) * (1 - u - 1 / n), za + (zb - za) * (u + 1 / n)])
                d = q - p
                L_ = float(np.linalg.norm(d))
                yaw = math.degrees(math.atan2(d[0], d[2]))
                pitch = math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
                sc.add("cyl", (0.04, 0.04, L_, 4), Mt(*((p + q) / 2)) @ My(yaw) @ Mx(90 - pitch), (30, 30, 30), 0.5, owner=owner,
                       shadow=False)
            col = BULB_COLS[k % 3] if on > 0.5 else (200, 200, 190)
            sc.add("sph", (), Mt(p[0], p[1] - 0.45, p[2]) @ Ms(0.34, 0.44, 0.34), col, 0.6, owner=owner,
                   mat=MAT_EMIT if on > 0.5 else r3d2.MAT_PLASTIC, shadow=False)


def party_lights(on=1.0):
    return [((12.0, 13.0, -20.0), (1.0, 0.74, 0.46), 2.4 * on, 40.0)]


def table(sc, x, z, w=10.0, d=5.0, h=5.6, cloth=(244, 240, 232), owner="env"):
    for sx in (-w / 2 + 0.6, w / 2 - 0.6):
        for sz in (-d / 2 + 0.6, d / 2 - 0.6):
            sc.add("box", (0.5, h, 0.5, 0.06), Mt(x + sx, h / 2, z + sz), (110, 80, 52), 0.5, owner=owner)
    sc.add("box", (w + 0.8, 0.3, d + 0.8, 0.06), Mt(x, h, z), cloth, 0.3, owner=owner, mat=MAT_MATTE)
    sc.add("box", (w + 0.82, 1.6, d + 0.82, 0.04), Mt(x, h - 0.7, z), cloth, 0.3, owner=owner, mat=MAT_MATTE)
    return h + 0.15


def cake(sc, M_, text="80", flame=1.0, t=0.0, owner="env", small=0, text_col=(236, 236, 240), sugar=None, r=2.4, tiers=1,
         digit_px=0.2, candle_on=None, body=(250, 236, 222), icing=(245, 222, 230), pearl=(250, 246, 240)):
    """A birthday cake (origin = plate bottom centre). text = number candles (voxel digits with a flame on top), small = a
    ring of small candles (84 for Grandma: she lets Tiko count them all), sugar = (text, RGB) written on the top."""
    sc.add("cyl", (r + 0.5, r + 0.35, 0.16, 28), M_ @ Mt(0, 0.08, 0), (248, 248, 246), 0.85, owner=owner)
    y = 0.16
    for k in range(tiers):
        rk = r * (1 - 0.28 * k)
        hk = 1.5
        sc.add("cyl", (rk, rk, hk, 28), M_ @ Mt(0, y + hk / 2, 0), body, 0.5, owner=owner)
        sc.add("cyl", (rk + 0.06, rk + 0.06, 0.3, 28), M_ @ Mt(0, y + hk - 0.05, 0), icing, 0.6, owner=owner)
        for i in range(12):
            a = i * 30
            sc.add("sph", (), M_ @ My(a) @ Mt(rk * 0.9, y + hk + 0.12, 0) @ Ms(0.2), pearl, 0.7, owner=owner)
        y += hk
    top = y
    if sugar:
        txt, col = sugar
        px = 0.13
        w = SE.text_width(txt, px)
        par = len(sc.prims) - 13 if tiers == 1 else len(sc.prims) - 13
        sc.add("cyl", (r * (1 - 0.28 * (tiers - 1)) - 0.05, r * (1 - 0.28 * (tiers - 1)) - 0.05, 0.02, 28), M_ @ Mt(0, top + 0.01, 0),
               (250, 236, 222), 0.5, owner=owner)
        par = len(sc.prims) - 1
        org = (M_ @ np.array([-w / 2, top + 0.03, 0.6, 1.0]))[:3]
        SE.print_text(sc, par, org, M_[:3, 0], -M_[:3, 2], txt, px, col)
    if text:
        wd = (len(text) * 6 - 1) * digit_px
        vox_text(sc, M_ @ Mt(0, top, -0.4), text, digit_px, 0.36, text_col, 0.6, owner=owner)
        for i in range(len(text)):
            fx = -wd / 2 + (i * 6 + 2.5) * digit_px
            _flame(sc, M_ @ Mt(fx, top + 7 * digit_px + 0.05, -0.4), flame, t, i, owner)
    if small:
        rr = r * (1 - 0.28 * (tiers - 1)) * 0.78
        for i in range(small):
            a = 2 * math.pi * i / small
            ring = 1.0 if i % 2 == 0 else 0.72
            Mc = M_ @ Mt(rr * ring * math.cos(a), top, rr * ring * math.sin(a))
            on = flame if candle_on is None else candle_on(i)
            sc.add("cyl", (0.05, 0.05, 0.6, 6), Mc @ Mt(0, 0.3, 0), ((240, 200, 70), (120, 190, 230), (250, 250, 250))[i % 3], 0.6,
                   owner=owner, shadow=False)
            if on > 0.05:
                _flame(sc, Mc @ Mt(0, 0.62, 0), on * 0.55, t, i, owner)
    return top


def _flame(sc, Mc, flame, t, i, owner):
    if flame <= 0.05:
        return
    fl = 1 + 0.15 * math.sin(t * 31 + i * 1.7)
    sc.add("sph", (), Mc @ Mt(0, 0.22 * flame, 0) @ Ms(0.13 * flame, 0.28 * flame * fl, 0.13 * flame), (255, 214, 90), 1.0,
           owner=owner, shadow=False, mat=MAT_GLASS)
    sc.add("sph", (), Mc @ Mt(0, 0.16 * flame, 0) @ Ms(0.07 * flame, 0.14 * flame, 0.07 * flame), (255, 250, 220), 1.0, owner=owner,
           shadow=False, mat=MAT_GLASS)


def glance(cast, t):
    """Small held head glances for every figure that is not walking (acting poses keep their attitude, the head lives)."""
    out = []
    for f, p in cast:
        if not p.get("_gait") and not p.get("still"):
            sd = kit.fig_seed(f.name)
            p = dict(p, hy=p.get("hy", 0.0) + 6.0 * kit._hold(t, sd, 1.9), hpitch=p.get("hpitch", 0.0) + 2.5 * kit._hold(t, sd + 4, 2.3))
            if not p.get("hold_r"):
                p["ra"] = p.get("ra", 0.0) + 2.2 * math.sin(t * 1.3 + sd)
            if not p.get("hold_l"):
                p["la"] = p.get("la", 0.0) + 2.0 * math.sin(t * 1.07 + sd * 1.7)
        out.append((f, p))
    return out


class Park(kit.DShot):
    """The park. night: moonlight + the nearest lanterns (+ party lights); day: daylight. Shots set cast/camera/more."""
    set_name = "ep8_park_v1"
    night = True
    fest = False
    n_lamps = 3

    def build_set(self, sc):
        park_set(sc)

    def extra_points(self, t):
        return []

    def cam_target(self, t):
        return self.camera(t).target

    @property
    def light(self):
        t = getattr(self, "_t", 0.0)
        if not self.night:
            return kit.L_DAY
        pts = lamp_points(self.cam_target(t), self.n_lamps) + (party_lights() if self.fest else []) + self.extra_points(t)
        return with_points(L_NIGHT, pts)

    @property
    def sky(self):
        return SKY_N if self.night else kit.SKY_DAY

    def actors(self, t):
        self._t = t
        return glance(kit._actors_lively(self, t), t)   # engine life layer (breathing, glances) + small head glances

    walter = "tree"          # 'tree' (grown, hat in the branches) | None (the shot draws him/his tree itself)
    henry_sway = 0.0

    def props(self, sc, t):
        if self.fest:
            party(sc)
        if self.walter == "tree":
            ptree(sc, *WALTER_P, s=S_WALTER, seed=21, item="hat", plate="WALTER · 80", side=1)
        ptree(sc, *HENRY, s=S_HENRY, seed=11, item="hat", plate="HENRY · 80", side=-1, sway=self.henry_sway, t=t)
        self.more(sc, t)

    def more(self, sc, t):
        pass


# ================================================================== the town limit (a country road, a sign, a tree with a suitcase)
SIGN_P = (10.0, -14.0)
GUS = (23.0, -22.0)                      # right of the sign, so the suitcase is not hidden behind it


def limit_set(sc):
    box(sc, -160, -0.8, -170, 160, 0.0, 60, (82, 132, 60), 0.4, MAT_GRASS, layer=0)
    box(sc, -6.5, -0.8, -170, 6.5, 0.14, 60, (70, 72, 78), 0.5, MAT_TILE, layer=0)                        # the road
    for z in np.arange(-166.0, 58.0, 9.0):
        sc.add("box", (0.5, 0.03, 4.0, 0.02), Mt(0, 0.16, z), (236, 232, 210), 0.4, shadow=False)          # centre dashes
    for x in (-7.0, 7.0):
        box(sc, x - 0.5, 0.0, -170, x + 0.5, 0.3, 60, (150, 146, 136), 0.4, MAT_TILE)
    # the sign on two posts
    for dx in (-4.2, 4.2):
        sc.add("cyl", (0.22, 0.22, 9.0, 10), Mt(SIGN_P[0] + dx, 4.5, SIGN_P[1]), (170, 172, 178), 0.8)
    sc.add("box", (10.6, 4.6, 0.3, 0.2), Mt(SIGN_P[0], 7.6, SIGN_P[1]), (240, 240, 236), 0.5)
    tex_quad(sc, Mt(SIGN_P[0], 7.6, SIGN_P[1]), 10.3, 4.3, sign_tex(("TOWN LIMIT", "PLEASE COME AGAIN"), size=0.22), z=0.16)
    # fields, fences, a farm far away, a tree line
    for z in np.arange(-160.0, 40.0, 6.0):
        for x in (-16.0, 16.0):
            if abs(z - SIGN_P[1]) < 8 and x > 0:
                continue
            sc.add("box", (0.35, 2.6, 0.35, 0.05), Mt(x, 1.3, z), (150, 116, 80), 0.5, mat=MAT_MATTE)
        sc.add("box", (0.18, 0.25, 6.0, 0.04), Mt(-16.0, 2.2, z + 3), (150, 116, 80), 0.5, mat=MAT_MATTE)
    for k, x in enumerate(np.arange(-150.0, 151.0, 13.0)):
        if abs(x) < 20:
            continue
        veg.round_tree(sc, float(x), -150.0 - 8 * math.sin(x), 1.3 + 0.3 * math.sin(x * 3), seed=500 + k)
    box(sc, -80, 0.0, -128, -56, 12, -110, (196, 70, 56), 0.5)                                                # red barn
    sc.add("box", (26.0, 3.0, 20.0, 0.2), Mt(-68, 13.5, -119) @ Mz(0), (90, 60, 50), 0.5)
    veg.lawn_detail(sc, [(-60.0, -60.0, -8.0, 30.0), (8.0, -60.0, 60.0, 30.0)], 0.08, 82, flowers=0.08)
    ptree(sc, *GUS, s=1.2, seed=61, item="suitcase", plate="GUS · 80", side=-1)


class Limit(kit.DShot):
    set_name = "ep8_limit_v3"
    light = kit.L_DUSK
    sky = kit.SKY_DUSK

    def build_set(self, sc):
        limit_set(sc)

    def props(self, sc, t):
        self.more(sc, t)

    def more(self, sc, t):
        pass


# ================================================================== the villa of the richest man in town
VILLA_Z = -44.0                          # facade
BALC = dict(x0=-9.0, x1=9.0, y=15.2, z1=VILLA_Z + 6.0)
GATE_Z = 10.0
GATE_X = 7.0                             # gate opening -7..7
TERRACE = (22.0, -30.0)                  # cake table on the terrace (R02)
CREAM_W = (236, 226, 204)


def villa_set(sc):
    box(sc, -170, -0.8, -170, 170, 0.0, 80, (70, 134, 58), 0.4, MAT_GRASS, layer=0)
    box(sc, -GATE_X, -0.8, VILLA_Z, GATE_X, 0.13, 80, (204, 190, 160), 0.35, MAT_TILE, layer=0)            # driveway
    box(sc, -170, -0.8, GATE_Z + 6, 170, 0.14, GATE_Z + 16, (170, 170, 172), 0.4, MAT_TILE, layer=0)      # sidewalk outside
    # the house
    box(sc, -46, 0.0, VILLA_Z - 30, 46, 33.0, VILLA_Z, CREAM_W, 0.45, MAT_MATTE)
    box(sc, -48, 33.0, VILLA_Z - 32, 48, 34.2, VILLA_Z + 1.2, (250, 246, 236), 0.5)
    sc.add("box", (96.0, 12.0, 26.0, 0.3), Mt(0, 39.0, VILLA_Z - 15) @ Mx(0), (96, 52, 46), 0.5)          # roof block
    for k in range(5):
        x = -28.0 + k * 14.0
        sc.add("box", (2.0, 10.0, 1.0, 0.2), Mt(x, 44.0, VILLA_Z - 8), (180, 170, 150), 0.5)              # chimneys + trim
    for row, y in enumerate((7.0, 22.0)):
        for k in range(7):
            x = -36.0 + k * 12.0
            if row == 0 and abs(x) < 7:
                continue
            if row == 1 and abs(x) < 10:
                continue
            box(sc, x - 2.8, y - 4.2, VILLA_Z - 0.2, x + 2.8, y + 4.2, VILLA_Z + 0.35, (250, 248, 240), 0.6)
            box(sc, x - 2.2, y - 3.6, VILLA_Z + 0.3, x + 2.2, y + 3.6, VILLA_Z + 0.45, (60, 90, 130), 0.95, MAT_GLASS)
            box(sc, x - 0.15, y - 3.6, VILLA_Z + 0.4, x + 0.15, y + 3.6, VILLA_Z + 0.55, (250, 248, 240), 0.6)
            box(sc, x - 2.8, y + 4.2, VILLA_Z - 0.2, x + 2.8, y + 5.0, VILLA_Z + 0.9, (250, 248, 240), 0.6)
    # entrance with columns, door, steps; the balcony above it
    box(sc, -4.0, 0.0, VILLA_Z - 0.2, 4.0, 11.0, VILLA_Z + 0.3, (70, 40, 30), 0.6)
    sc.add("sph", (), Mt(2.6, 5.6, VILLA_Z + 0.5) @ Ms(0.35), GOLD, 0.95)
    for k in range(3):
        box(sc, -10.0 - k, 0.0, VILLA_Z + k * 1.4, 10.0 + k, 1.2 * (3 - k), VILLA_Z + 1.4 + k * 1.4, (226, 220, 206), 0.5, MAT_TILE)
    for x in (-8.0, 8.0):
        sc.add("cyl", (0.9, 0.9, BALC["y"], 16), Mt(x, BALC["y"] / 2, BALC["z1"] - 1.0), (250, 248, 240), 0.6)
    box(sc, BALC["x0"], BALC["y"] - 0.9, VILLA_Z, BALC["x1"], BALC["y"], BALC["z1"], (250, 248, 240), 0.6)
    for k in range(17):
        x = BALC["x0"] + 0.5 + k * (BALC["x1"] - BALC["x0"] - 1.0) / 16
        sc.add("cyl", (0.25, 0.32, 2.6, 8), Mt(x, BALC["y"] + 1.3, BALC["z1"] - 0.4), (250, 248, 240), 0.6)
    box(sc, BALC["x0"], BALC["y"] + 2.6, BALC["z1"] - 0.8, BALC["x1"], BALC["y"] + 3.1, BALC["z1"], (250, 248, 240), 0.6)
    box(sc, -3.5, BALC["y"], VILLA_Z - 0.2, 3.5, BALC["y"] + 10.0, VILLA_Z + 0.3, (60, 90, 130), 0.95, MAT_GLASS)   # balcony door
    # the terrace (R02): stone floor, a table
    box(sc, 12.0, 0.0, VILLA_Z, 40.0, 0.5, VILLA_Z + 22.0, (226, 220, 206), 0.5, MAT_TILE)
    # wall with the gate pillars (gold balls), hedges inside, lanterns
    for x0, x1 in ((-170, -GATE_X - 2), (GATE_X + 2, 170)):
        box(sc, x0, 0.0, GATE_Z - 1.0, x1, 4.0, GATE_Z + 1.0, (214, 206, 188), 0.4, MAT_TILE)
        for x in np.arange(x0 + 2.0, x1, 3.2):
            sc.add("box", (0.3, 8.0, 0.3, 0.05), Mt(float(x), 8.0, GATE_Z), (24, 24, 28), 0.7)
            sc.add("sph", (), Mt(float(x), 12.2, GATE_Z) @ Ms(0.32, 0.5, 0.32), GOLD, 0.95)
        box(sc, x0, 11.4, GATE_Z - 0.15, x1, 11.8, GATE_Z + 0.15, (24, 24, 28), 0.7)
    for x in (-GATE_X - 1.0, GATE_X + 1.0):
        box(sc, x - 1.4, 0.0, GATE_Z - 1.4, x + 1.4, 15.0, GATE_Z + 1.4, (214, 206, 188), 0.4, MAT_TILE)
        sc.add("sph", (), Mt(x, 16.4, GATE_Z) @ Ms(1.3), GOLD, 0.95)
    veg.hedge(sc, -60, GATE_Z - 6, -12, GATE_Z - 6, h=4.0, seed=3)
    veg.hedge(sc, 12, GATE_Z - 6, 60, GATE_Z - 6, h=4.0, seed=4)
    for x, z, s in ((-34, -18, 1.5), (34, -12, 1.4), (-58, -30, 1.7), (58, -36, 1.6), (-26, 30, 1.3), (30, 34, 1.3)):
        veg.round_tree(sc, x, z, s, seed=int(abs(x * 3 + z)))
    for x in (-20.0, 20.0):
        sc.add("cyl", (1.2, 1.6, 2.4, 16), Mt(x, 1.2, VILLA_Z + 8), (200, 196, 186), 0.5)               # topiary pots
        sc.add("sph", (), Mt(x, 5.0, VILLA_Z + 8) @ Ms(2.2), (40, 110, 50), 0.4, mat=MAT_MATTE)
    veg.lawn_detail(sc, [(-60.0, -20.0, -8.0, 8.0), (8.0, -8.0, 60.0, 8.0), (-60, 26, 60, 50)], 0.08, 83, flowers=0.06)


def gate(sc, k_open=0.0, owner="env"):
    """The two gate wings (k_open 0 shut .. 1 open inwards)."""
    for sg in (-1, 1):
        hinge = np.array([sg * GATE_X, 0.0, GATE_Z])
        Mw = Mt(*hinge) @ My(sg * 80 * k_open)
        for k in range(9):
            x = -sg * (0.4 + k * 0.8)
            sc.add("box", (0.22, 12.0, 0.22, 0.04), Mw @ Mt(x, 6.4, 0), (24, 24, 28), 0.75, owner=owner)
            sc.add("sph", (), Mw @ Mt(x, 12.6, 0) @ Ms(0.22, 0.42, 0.22), GOLD, 0.95, owner=owner)
        for y in (1.2, 6.0, 11.0):
            sc.add("box", (GATE_X, 0.3, 0.26, 0.04), Mw @ Mt(-sg * GATE_X / 2, y, 0), (24, 24, 28), 0.75, owner=owner)
        sc.add("tube", (1.6, 1.36, 0.2, 0.0, 2 * math.pi, 18), Mw @ Mt(-sg * GATE_X / 2, 8.5, 0) @ Mx(90), GOLD, 0.95, owner=owner)


L_VILLA_EVE = r3d2.Light(key=(-0.7, 0.3, 0.6), key_col=(1.0, 0.64, 0.42), key_i=2.2, fill=(0.6, 0.4, 0.7), fill_col=(0.5, 0.52, 0.9),
                         fill_i=0.42, rim=(0.5, 0.3, -0.8), rim_col=(1.0, 0.6, 0.4), rim_i=1.0, sky=(0.42, 0.36, 0.6),
                         ground=(0.26, 0.2, 0.2), amb_i=0.6, env_top=(0.38, 0.34, 0.66), env_hor=(0.9, 0.56, 0.44),
                         env_bot=(0.18, 0.15, 0.16), exposure=0.66, shadow_extent=50)


class Villa(kit.DShot):
    set_name = "ep8_villa_v1"
    evening = False

    def build_set(self, sc):
        villa_set(sc)

    @property
    def light(self):
        if self.evening:
            return with_points(L_VILLA_EVE, [((TERRACE[0], 10.0, TERRACE[1] + 4), (1.0, 0.76, 0.5), 2.2, 30.0)])
        return kit.L_DAY

    @property
    def sky(self):
        return kit.SKY_DUSK if self.evening else kit.SKY_DAY

    def gate_open(self, t):
        return 0.0

    def actors(self, t):
        self._t = t
        return glance(kit._actors_lively(self, t), t)   # engine life layer (breathing, glances) + small head glances

    def props(self, sc, t):
        gate(sc, self.gate_open(t))
        self.more(sc, t)

    def more(self, sc, t):
        pass


# ================================================================== the transformation: a 3D leaf swirl (lit leaves, no smoke)
LEAF_SW = [(52, 130, 56), (74, 160, 64), (98, 176, 70), (150, 190, 70), (226, 190, 70)]
LEAF_ROSE = [PURPLE, (178, 130, 226), (226, 190, 70), (98, 176, 70), (200, 160, 240)]


def leaf_swirl(sc, c, t, t0, dur=1.6, n=70, r0=4.0, h=14.0, cols=LEAF_SW, seed=1, owner="fx", s=0.42, rise=1.0):
    """Leaves spiral up around the vertical axis through c (feet), from the ground into the crown height h, then settle.
    t0 = start (shot-local), dur = time each leaf flies. Returns the swirl density 0..1 (hide the person when it is high)."""
    u0 = t - t0
    if u0 < 0:
        return 0.0
    rg = np.random.default_rng(seed)
    dens = 0.0
    for i in range(n):
        st = rg.uniform(0.0, 0.55) * dur
        a0 = rg.uniform(0, 2 * math.pi)
        spin = rg.uniform(1.6, 2.6) * (1 if i % 5 else -1)
        hh = rg.uniform(0.25, 1.0) * h
        rr = r0 * rg.uniform(0.6, 1.25)
        tilt = rg.uniform(0, 360)
        u = (u0 - st) / dur
        if u <= 0 or u >= 1.25:
            continue
        uu = min(u, 1.0)
        a = a0 + spin * 2 * math.pi * uu
        y = c[1] + hh * (uu ** 0.8) * rise + 0.6
        r = rr * (1 - 0.45 * uu) * (0.4 + 0.6 * math.sin(math.pi * min(1.0, uu * 1.6 + 0.15)))
        fade = 1.0 if u < 1.0 else max(0.0, 1 - (u - 1.0) / 0.25)
        if fade <= 0.02:
            continue
        p = (c[0] + r * math.cos(a), y, c[2] + r * math.sin(a))
        sc.add("sph", (), Mt(*p) @ My(math.degrees(-a) + tilt) @ Mx(40 + 300 * uu + tilt) @ Ms(s * fade, 0.06 * fade + 0.01, s * 0.62 * fade),
               cols[i % len(cols)], 0.55, owner=owner, mat=MAT_MATTE, shadow=False)
        dens += 1.0 / n
    return min(1.0, dens * 1.6)


def swirl_glow(img, cam, t, c, t0, dur=1.6, h=14.0, cols=((0.0, (150, 255, 190)), (1.0, (60, 200, 120))), amt=1.0, seed=5, n=120):
    """Soft additive sparkles that ride along with the leaves (BGR cols)."""
    if t < t0 or amt <= 0:
        return img
    return vfx.particles(img, cam, t, n=n, seed=seed, life=1.2, t0=t0,
                         emit=vfx.emit_disk(np.array(c, float) + np.array([0, 1.0, 0]), (1, 0, 0), (0, 0, 1), 1.0, 4.5),
                         swirl=(np.array(c, float), np.array([0, 1.0, 0]), 2.4, 0.2), vel=(0, h / 1.4, 0), size=0.11, size_end=0.04,
                         cols=cols, alpha=0.7 * amt, occlude=True, max_px=14)


# ================================================================== the archive under town hall (drawers, the clock, the counter)
AR = dict(x0=-22.0, x1=22.0, z0=-74.0, z1=14.0, h=38.0)
CAB_D = 4.0
CAB_Z = (-66.0, -6.0)
DR_W, DR_H, DR_Y0, DR_ROWS = 3.0, 2.1, 1.2, 8
ROSE_DR = (3, 9)                         # (row, col) of Grandma's drawer in the left cabinet
COUNTER = dict(x0=0.0, x1=16.0, z0=2.0, z1=6.0, h=6.4)
AR_CLOCK = (0.0, 25.0, AR["z0"] + 0.6)   # big wall clock on the back wall (dial faces +z)
WOOD_A = (104, 70, 44)
WOOD_AL = (132, 92, 58)


def drawer_pos(row, col):
    """Centre of a drawer front in the left cabinet (front face at x = x0 + CAB_D, facing +x)."""
    return np.array([AR["x0"] + CAB_D, DR_Y0 + (row + 0.5) * DR_H, CAB_Z[0] + (col + 0.5) * DR_W])


DR_NAMES = {(3, 8): "ROLF", (3, 10): "RUTH", (2, 9): "ROSA", (4, 9): "ROY", (2, 8): "RITA", (4, 10): "RONJA"}


def archive_set(sc):
    A = AR
    box(sc, A["x0"] - 1, -0.8, A["z0"] - 1, A["x1"] + 1, 0.0, A["z1"] + 1, (92, 64, 44), 0.5, MAT_TILE, layer=0)
    sc.add("box", (10.0, 0.04, A["z1"] - A["z0"] - 8, 0.02), Mt(0, 0.03, (A["z0"] + A["z1"]) / 2 - 2), (120, 36, 40), 0.3, mat=MAT_MATTE,
           shadow=False)                                                                                   # the long red runner
    for (x0, z0, x1, z1) in ((A["x0"], A["z0"] - 0.8, A["x1"], A["z0"]), (A["x0"] - 0.8, A["z0"], A["x0"], A["z1"]),
                             (A["x1"], A["z0"], A["x1"] + 0.8, A["z1"]), (A["x0"], A["z1"], A["x1"], A["z1"] + 0.8)):
        box(sc, x0, 0.0, z0, x1, A["h"], z1, (70, 82, 84), 0.35, r3d2.MAT_BRICK, step=8.0)
    sc.add("box", (A["x1"] - A["x0"] + 2, 0.8, A["z1"] - A["z0"] + 2, 0.1), Mt(0, A["h"] + 0.4, (A["z0"] + A["z1"]) / 2), (54, 50, 48), 0.3,
           shadow=False)
    for z in np.arange(A["z0"] + 8, A["z1"], 14.0):                                                          # ceiling beams
        sc.add("box", (A["x1"] - A["x0"], 1.4, 1.2, 0.1), Mt(0, A["h"] - 0.7, float(z)), WOOD_A, 0.5, shadow=False)
    # drawer cabinets left and right (drawer fronts are decals; Grandma's drawer is a real box in the props)
    for side in (-1, 1):
        xf = A["x0"] + CAB_D if side < 0 else A["x1"] - CAB_D
        xc = (A["x0"] + xf) / 2 if side < 0 else (A["x1"] + xf) / 2
        cab = sc.add("box", (CAB_D, DR_Y0 + DR_ROWS * DR_H + 0.6, CAB_Z[1] - CAB_Z[0], 0.1),
                     Mt(xc, (DR_Y0 + DR_ROWS * DR_H + 0.6) / 2, (CAB_Z[0] + CAB_Z[1]) / 2), WOOD_A, 0.5)
        xd = xf + side * -0.012 * -1 if side < 0 else xf - 0.012
        xd = xf + 0.012 if side < 0 else xf - 0.012
        ncol = int((CAB_Z[1] - CAB_Z[0]) / DR_W)
        for row in range(DR_ROWS):
            for col in range(ncol):
                if side < 0 and (row, col) == ROSE_DR:
                    continue
                yc = DR_Y0 + (row + 0.5) * DR_H
                zc = CAB_Z[0] + (col + 0.5) * DR_W

                def q(y0, y1, z0, z1, colr):
                    zz = (z0, z1) if side < 0 else (z1, z0)
                    sc.decal([(xd, y0, zz[0]), (xd, y0, zz[1]), (xd, y1, zz[1]), (xd, y1, zz[0])], colr, cab, 0.5, owner="env")
                q(yc - DR_H / 2 + 0.12, yc + DR_H / 2 - 0.12, zc - DR_W / 2 + 0.12, zc + DR_W / 2 - 0.12, WOOD_AL)
                if not (side < 0 and (row, col) in DR_NAMES):
                    q(yc + 0.15, yc + 0.6, zc - 0.7, zc + 0.7, (226, 216, 190))
                q(yc - 0.45, yc - 0.25, zc - 0.5, zc + 0.5, BRASS)
        for (row, col), nm in DR_NAMES.items():
            if side < 0:
                p = drawer_pos(row, col)
                tex_quad(sc, Mt(p[0] + 0.02, p[1] + 0.38, p[2]) @ My(90), 1.5, 0.5, label_tex(nm), owner="env")
        # shelves with file boxes above the drawers, up to the ceiling
        for k, y in enumerate((19.6, 25.2, 30.8)):
            box(sc, min(xf, A["x0"] if side < 0 else A["x1"]) if side < 0 else xf, y - 0.4, CAB_Z[0], A["x0"] + CAB_D if side < 0 else A["x1"],
                y, CAB_Z[1], WOOD_A, 0.5)
            rg = np.random.default_rng(40 + k + (side > 0) * 10)
            z = CAB_Z[0] + 0.5
            while z < CAB_Z[1] - 2.5:
                w = rg.uniform(1.6, 2.6)
                hgt = rg.uniform(3.2, 4.6)
                colr = [(150, 120, 80), (120, 110, 96), (96, 104, 112), (170, 150, 110), (110, 86, 70)][int(rg.integers(5))]
                xb = (A["x0"] + 2.0) if side < 0 else (A["x1"] - 2.0)
                sc.add("box", (3.0, hgt, w - 0.15, 0.08), Mt(xb, y + hgt / 2, z + w / 2), colr, 0.4, mat=MAT_MATTE)
                z += w
    # rolling ladder on the left
    for dz in (-1.4, 1.4):
        sc.add("box", (0.3, 34.0, 0.3, 0.05), Mt(A["x0"] + CAB_D + 2.2, 17.0, -24.0 + dz) @ Mz(-4), WOOD_AL, 0.5)
    for y in np.arange(2.0, 34.0, 2.6):
        sc.add("cyl", (0.12, 0.12, 2.8, 6), Mt(A["x0"] + CAB_D + 2.2 + 0.07 * (17 - y) * 0.0, float(y), -24.0) @ Mx(90), WOOD_AL, 0.5)
    # back wall: two tall windows (moon) and the big clock between them
    for x in (-12.0, 12.0):
        box(sc, x - 4.0, 8.0, A["z0"] + 0.1, x + 4.0, 30.0, A["z0"] + 0.4, (36, 40, 52), 0.6)
        box(sc, x - 3.4, 8.6, A["z0"] + 0.4, x + 3.4, 29.4, A["z0"] + 0.5, (60, 90, 150), 0.95, MAT_EMIT)
        for xx in (x - 1.1, x + 1.1):
            box(sc, xx - 0.12, 8.6, A["z0"] + 0.5, xx + 0.12, 29.4, A["z0"] + 0.62, (36, 40, 52), 0.6)
        for yy in np.arange(13.0, 29.0, 4.2):
            box(sc, x - 3.4, yy - 0.12, A["z0"] + 0.5, x + 3.4, yy + 0.12, A["z0"] + 0.62, (36, 40, 52), 0.6)
    sc.add("cyl", (5.0, 5.0, 1.0, 36), Mt(AR_CLOCK[0], AR_CLOCK[1], AR["z0"] + 0.5) @ Mx(90), (60, 46, 34), 0.7)
    tex_quad(sc, Mt(AR_CLOCK[0], AR_CLOCK[1], AR["z0"] + 1.02), 8.8, 8.8, clock_tex(), z=0.0)
    # the counter by the entrance: wood, brass bell, an ink pad, a green desk lamp
    C_ = COUNTER
    box(sc, C_["x0"], 0.0, C_["z0"], C_["x1"], C_["h"], C_["z1"], WOOD_A, 0.55)
    box(sc, C_["x0"] - 0.3, C_["h"], C_["z0"] - 0.3, C_["x1"] + 0.3, C_["h"] + 0.4, C_["z1"] + 0.3, WOOD_AL, 0.65)
    sc.add("cyl", (0.7, 0.9, 0.6, 16), Mt(C_["x1"] - 2.0, C_["h"] + 0.7, 4.0), BRASS, 0.95)
    sc.add("box", (1.6, 0.3, 1.2, 0.06), Mt(C_["x0"] + 6.0, C_["h"] + 0.55, 3.2), (40, 40, 60), 0.5)
    sc.add("cyl", (0.6, 0.8, 0.3, 14), Mt(C_["x0"] + 2.0, C_["h"] + 0.55, 3.0), (40, 40, 44), 0.7)
    sc.add("cyl", (0.12, 0.12, 2.4, 8), Mt(C_["x0"] + 2.0, C_["h"] + 1.8, 3.0), BRASS, 0.9)
    sc.add("cyl", (0.4, 1.5, 0.9, 16), Mt(C_["x0"] + 2.0, C_["h"] + 3.0, 3.4) @ Mx(12), (30, 110, 70), 0.9)
    sc.add("cyl", (1.3, 1.3, 0.05, 16), Mt(C_["x0"] + 2.0, C_["h"] + 2.55, 3.48) @ Mx(12), (520, 470, 360), 0.5, mat=MAT_EMIT, shadow=False)
    # sign over the drawers
    sb = sc.add("box", (0.4, 2.4, 14.0, 0.1), Mt(A["x0"] + CAB_D + 0.1, 20.8, -36.0), (40, 34, 30), 0.6)
    tex_quad(sc, Mt(A["x0"] + CAB_D + 0.32, 20.8, -36.0) @ My(90), 13.6, 2.2, sign_tex(("BIRTH RECORDS",), w=1200, h=200, bg=(40, 34, 30),
                                                                                       fg=(226, 196, 120), border=(226, 196, 120), size=0.55))


L_ARCH = r3d2.Light(key=(0.2, 0.8, -0.6), key_col=(0.5, 0.6, 0.95), key_i=0.55, fill=(-0.6, 0.3, 0.7), fill_col=(0.4, 0.42, 0.6),
                    fill_i=0.28, rim=(0.1, 0.4, -0.9), rim_col=(0.55, 0.65, 1.0), rim_i=0.9, sky=(0.12, 0.13, 0.2), ground=(0.08, 0.06, 0.05),
                    amb_i=0.62, env_top=(0.1, 0.1, 0.16), env_hor=(0.24, 0.2, 0.22), env_bot=(0.05, 0.04, 0.04), exposure=0.95,
                    shadow_extent=60)
L_ARCH.shadow_softness = 2.0
DESK_LAMP = ((COUNTER["x0"] + 2.0, COUNTER["h"] + 2.2, 4.2), (1.0, 0.82, 0.55), 2.2, 26.0)
MOON_PTS = [((x, 20.0, AR["z0"] + 6.0), (0.45, 0.6, 1.0), 1.4, 40.0) for x in (-12.0, 12.0)]


def rose_drawer(sc, open_=0.0, cert="1942", overwrite=True, owner="env", show_cert=True):
    """Grandma's drawer (left cabinet), slides out +x by open_ (0..1 = 3.2 units); a folder with her certificate inside."""
    p = drawer_pos(*ROSE_DR)
    dx = 3.2 * open_
    Mf = Mt(p[0] + 0.15 + dx, p[1], p[2])
    sc.add("box", (0.3, DR_H - 0.22, DR_W - 0.22, 0.06), Mf, WOOD_AL, 0.55, owner=owner)
    tex_quad(sc, Mf @ Mt(0.16, 0.38, 0) @ My(90), 1.5, 0.5, label_tex("ROSE"), owner=owner)
    sc.add("box", (0.12, 0.2, 1.0, 0.03), Mf @ Mt(0.2, -0.35, 0), BRASS, 0.95, owner=owner)
    if open_ > 0.02:
        L_ = 3.4
        sc.add("box", (L_, 0.12, DR_W - 0.4, 0.03), Mt(p[0] + 0.15 + dx - L_ / 2, p[1] - DR_H / 2 + 0.25, p[2]), WOOD_A, 0.5, owner=owner)
        for sz in (-1, 1):
            sc.add("box", (L_, DR_H - 0.5, 0.12, 0.03), Mt(p[0] + 0.15 + dx - L_ / 2, p[1] - 0.1, p[2] + sz * (DR_W / 2 - 0.26)), WOOD_A, 0.5,
                   owner=owner)
        if show_cert:
            paper(sc, Mt(p[0] + dx - 1.2, p[1] - DR_H / 2 + 0.33, p[2]) @ My(90) @ Mx(-8), 1.9, 2.5, cert_tex("ROSE", cert, overwrite), owner=owner)


class Archive(kit.DShot):
    set_name = "ep8_archive_v1"

    def build_set(self, sc):
        archive_set(sc)

    def extra_points(self, t):
        return []

    @property
    def light(self):
        t = getattr(self, "_t", 0.0)
        return with_points(L_ARCH, [DESK_LAMP] + MOON_PTS + self.extra_points(t))

    sky = staticmethod(lambda cam, freeze=0.0: np.zeros((core.H, core.W, 3), np.float32) + np.array([0.02, 0.02, 0.03], np.float32))

    def actors(self, t):
        self._t = t
        return glance(kit._actors_lively(self, t), t)   # engine life layer (breathing, glances) + small head glances

    def props(self, sc, t):
        self.more(sc, t)

    def more(self, sc, t):
        pass


def clock_at(sc, hh, mm, owner="env"):
    clock_hands(sc, Mt(AR_CLOCK[0], AR_CLOCK[1], AR["z0"] + 1.05), hh, mm, 4.4, owner=owner)


def flashlight_pt(pos, i=2.0):
    return (tuple(pos), (1.0, 0.94, 0.8), i, 22.0)


# ================================================================== town hall at night (the EP007 square, our own clock, a black limo)
def square8_extras(sc):
    B_ = SE.BANK
    sb = sc.add("box", (19.0, 4.6, 0.5, 0.12), Mt(0, 23.6, B_["zf"] + 0.75), (40, 34, 64), 0.7)
    SE.print_text(sc, sb, (-SE.text_width("TOWN HALL", 0.3) / 2, 23.6 - 3.5 * 0.3, B_["zf"] + 1.01), (1, 0, 0), (0, 1, 0), "TOWN HALL", 0.3,
                  (236, 204, 96))
    for k in range(3):
        w7.E.W4.box(sc, -9.0 - k, w7.WY, B_["zf"] + 0.6 + k * 1.6, 9.0 + k, w7.WY + 1.2 - k * 0.4, B_["zf"] + 2.2 + k * 1.6, (210, 204, 190), 0.5)
    sc.add("cyl", (3.6, 3.6, 0.6, 32), Mt(0, 28.8, B_["zf"] + 0.6) @ Mx(90), (236, 230, 214), 0.6)
    tex_quad(sc, Mt(0, 28.8, B_["zf"] + 0.92), 6.4, 6.4, clock_tex(), z=0.0)
    for x in (-21.5, 21.5):
        sc.add("box", (4.0, 12.0, 0.3, 0.1), Mt(x, 17.0, B_["zf"] + 0.9), (40, 70, 50), 0.5)
        sc.add("box", (2.0, 2.0, 0.1, 0.1), Mt(x, 18.0, B_["zf"] + 1.1), (236, 200, 90), 0.6)
    for x, z in w7.LAMPS:
        sc.add("cyl", (0.35, 0.45, 16.0, 12), Mt(x, 8.0 + w7.WY, z), (30, 32, 36), 0.7)
        sc.add("cyl", (1.3, 0.6, 1.6, 16), Mt(x, 16.6 + w7.WY, z), (30, 32, 36), 0.7)
        sc.add("sph", (), Mt(x, 15.6 + w7.WY, z) @ Ms(1.0), (255 * 2, 214 * 2, 150 * 2), 0.5, mat=MAT_EMIT, shadow=False)


def limo(sc, x, z, yaw=0.0, owner="env"):
    """A long black limousine (origin = ground centre, length along x local)."""
    M_ = Mt(x, 0, z) @ My(yaw)
    blk, chrome = (22, 22, 26), (200, 202, 208)

    def B(cx, cy, cz, sx, sy, sz, c, g=0.9, mat=r3d2.MAT_PLASTIC, r=0.25):
        sc.add("box", (sx, sy, sz, r), M_ @ Mt(cx, cy, cz), c, g, mat=mat, owner=owner)
    for wx in (-8.0, 8.0):
        for wz in (-3.4, 3.4):
            sc.add("cyl", (1.8, 1.8, 1.3, 24), M_ @ Mt(wx, 1.8, wz) @ Mx(90), (20, 20, 22), 0.35, mat=MAT_MATTE, owner=owner)
            sc.add("cyl", (1.0, 1.0, 1.36, 18), M_ @ Mt(wx, 1.8, wz) @ Mx(90), chrome, 0.95, owner=owner)
    B(0, 2.1, 0, 22.0, 1.0, 6.2, (40, 40, 44), 0.6)
    B(0, 3.5, 0, 23.0, 2.0, 7.6, blk)
    B(-1.0, 5.7, 0, 14.0, 2.4, 7.2, blk)
    B(-1.0, 5.8, 0, 14.2, 1.9, 7.0, (20, 26, 34), 0.95, MAT_GLASS, 0.2)
    B(-1.0, 7.0, 0, 13.0, 0.5, 6.8, blk)
    B(11.6, 3.0, 0, 0.4, 1.2, 7.8, chrome, 0.95)
    B(-11.6, 3.0, 0, 0.4, 1.2, 7.8, chrome, 0.95)
    for sz in (-2.6, 2.6):
        B(11.85, 3.6, sz, 0.3, 0.9, 1.4, (255 * 2, 245 * 2, 210 * 2), 0.95, MAT_EMIT)
        B(-11.85, 3.6, sz, 0.3, 0.9, 1.4, (230, 40, 50), 0.95)
    sc.add("sph", (), M_ @ Mt(11.0, 4.7, 0) @ Ms(0.35, 0.5, 0.2), GOLD, 0.95, owner=owner)


class Hall(w7.Square):
    """Town hall at night: the EP007 square with our own clock dial (hands set per shot) and no violet anywhere."""
    set_name = "ep8_square_v1"
    clock = (23, 52)

    def build_set(self, sc):
        w7.E.Town5.build_set(self, sc)
        square8_extras(sc)

    def actors(self, t):
        self._t = t
        return glance(kit._actors_lively(self, t), t)

    def clock_time(self, t):
        return self.clock

    def more(self, sc, t):
        hh, mm = self.clock_time(t)
        clock_hands(sc, Mt(0, 28.8, SE.BANK["zf"] + 0.95), hh, mm, 3.0)
        self.more8(sc, t)

    def more8(self, sc, t):
        pass


# ================================================================== home: the front yard (porch bench, door) and the kitchen (fridge)
PORCH_BENCH = (-13.0, -9.6)


def yard8_set(sc):
    SE.yard(sc)
    bench(sc, *PORCH_BENCH, L=8.0, wood=(160, 110, 66))
    for k, x in enumerate((-20.0, 18.0)):
        sc.add("cyl", (1.0, 1.3, 2.0, 14), Mt(x, 1.0, -10.5), (196, 110, 70), 0.5)
        sc.add("sph", (), Mt(x, 3.0, -10.5) @ Ms(1.6), (222, 92, 120) if k else (250, 200, 60), 0.5, mat=MAT_MATTE)


class Yard(kit.DShot):
    set_name = "ep8_yard_v1"
    evening = False

    def build_set(self, sc):
        yard8_set(sc)

    @property
    def light(self):
        return kit.L_DUSK if self.evening else kit.L_DAY

    @property
    def sky(self):
        return kit.SKY_DUSK if self.evening else kit.SKY_DAY

    def actors(self, t):
        self._t = t
        return glance(kit._actors_lively(self, t), t)   # engine life layer (breathing, glances) + small head glances

    def props(self, sc, t):
        self.more(sc, t)

    def more(self, sc, t):
        pass


FRIDGE = dict(x0=10.6, x1=15.0, z0=-7.6, z1=-1.0, h=15.0)
DRAW_P = (FRIDGE["x0"] - 0.05, 7.4, (FRIDGE["z0"] + FRIDGE["z1"]) / 2)
TBL = SE.TABLE


def kitchen_set(sc):
    """The dining room of EP001-EP005 as the family kitchen: no table setting, a fridge with Tiko's drawing."""
    from yard3 import window_1x4x3, BR, PL, WHITE
    R = SE.ROOM
    box(sc, R["x0"] - 1, -0.8, R["z0"] - 1, R["x1"] + 1, 0.0, R["z1"] + 1, (176, 124, 78), 0.5, MAT_TILE, layer=0)
    for (x0, z0, x1, z1) in ((R["x0"], R["z0"] - 0.8, R["x1"], R["z0"]), (R["x0"] - 0.8, R["z0"], R["x0"], R["z1"]),
                             (R["x1"], R["z0"], R["x1"] + 0.8, R["z1"]), (R["x0"], R["z1"], R["x1"], R["z1"] + 0.8)):
        box(sc, x0, 0.0, z0, x1, R["h"], z1, SE.WALL, 0.35, r3d2.MAT_BRICK, step=8.0)
    box(sc, R["x0"], 0.0, R["z0"], R["x1"], 3 * BR, R["z0"] + 0.25, SE.WAINS, 0.4, r3d2.MAT_BRICK, step=8.0)
    box(sc, R["x0"], 3 * BR, R["z0"], R["x1"], 3 * BR + PL, R["z0"] + 0.5, WHITE, 0.6)
    for xs in (R["x0"], R["x1"] - 0.25):
        box(sc, xs, 0.0, R["z0"], xs + 0.25, 3 * BR, R["z1"], SE.WAINS, 0.4, r3d2.MAT_BRICK, step=8.0)
        box(sc, xs - (0.25 if xs > 0 else 0), 3 * BR, R["z0"], xs + (0.25 if xs < 0 else 0.5), 3 * BR + PL, R["z1"], WHITE, 0.6)
    sc.add("box", (R["x1"] - R["x0"] + 2, 0.8, R["z1"] - R["z0"] + 2, 0.1), Mt(0, R["h"] + 0.4, (R["z0"] + R["z1"]) / 2), (240, 232, 220), 0.3,
           shadow=False)
    window_1x4x3(sc, -8.0, 9.6, R["z0"] + 0.0, WHITE, glass=(168, 206, 236))
    for sx in (-1, 1):
        sc.add("box", (1.6, 10.4, 0.6, 0.3), Mt(-8.0 + sx * 5.0, 12.4, R["z0"] + 1.0), (176, 46, 52), 0.35)
    sc.add("cyl", (0.2, 0.2, 13.0, 10), Mt(-8.0, 17.8, R["z0"] + 1.2) @ Mz(90), (60, 50, 44), 0.7)
    box(sc, 0.0, 0.0, R["z0"], 9.6, 6.4, R["z0"] + 3.4, SE.WOOD_D, 0.6)                       # counter with sink
    box(sc, -0.2, 6.4, R["z0"], 9.8, 7.0, R["z0"] + 3.6, (230, 226, 218), 0.6, MAT_TILE)
    sc.add("cyl", (0.2, 0.2, 2.4, 8), Mt(5.0, 8.4, R["z0"] + 0.8), (200, 202, 208), 0.95)
    sc.add("cyl", (0.16, 0.16, 1.6, 8), Mt(5.0, 9.5, R["z0"] + 1.5) @ Mx(90), (200, 202, 208), 0.95)
    sc.add("cyl", (1.0, 0.8, 1.8, 16), Mt(8.4, 8.0, R["z0"] + 1.6), (60, 110, 170), 0.8)        # the purple pen lives in this cup? no: blue
    # the fridge with the drawing
    F = FRIDGE
    box(sc, F["x0"], 0.0, F["z0"], F["x1"], F["h"], F["z1"], (236, 238, 240), 0.85)
    box(sc, F["x0"] - 0.08, 10.4, F["z0"] + 0.1, F["x0"], 10.6, F["z1"] - 0.1, (190, 194, 200), 0.7)
    for y0, y1 in ((11.4, 14.0), (3.0, 9.6)):
        box(sc, F["x0"] - 0.4, y0, F["z1"] - 0.9, F["x0"] - 0.08, y1, F["z1"] - 0.6, (200, 202, 208), 0.95)
    tex_quad(sc, Mt(*DRAW_P) @ My(-90), 3.6, 4.8, drawing_tex(), z=0.0)
    for (dy, dz), colr in zip(((2.2, -1.6), (2.2, 1.6), (-2.2, -1.6), (-2.2, 1.6)), ((220, 50, 50), (50, 130, 220), (250, 200, 40), (60, 170, 80))):
        sc.add("sph", (), Mt(DRAW_P[0] - 0.12, DRAW_P[1] + dy, DRAW_P[2] + dz) @ Ms(0.22, 0.22, 0.22), colr, 0.8)
    # pendant lamp, table, chairs (as in the dining room)
    sc.add("cyl", (0.12, 0.12, R["h"] - 16.0, 8), Mt(0, (R["h"] + 16.0) / 2, 0), (40, 40, 44), 0.6, shadow=False)
    sc.add("cyl", (1.0, 2.8, 2.0, 24), Mt(0, 15.4, 0), (244, 200, 92), 0.7, shadow=False)
    sc.add("sph", (), Mt(0, 14.5, 0) @ Ms(0.7), (255 * 2, 248 * 2, 226 * 2), 0.95, shadow=False, mat=MAT_EMIT)
    T_ = TBL
    box(sc, T_["x0"], T_["top"] - 0.8, T_["z0"], T_["x1"], T_["top"], T_["z1"], SE.WOOD, 0.7)
    box(sc, T_["x0"] - 0.1, T_["top"] - 0.05, T_["z0"] + 0.6, T_["x1"] + 0.1, T_["top"] + 0.05, T_["z1"] - 0.6, (186, 58, 56), 0.4, MAT_MATTE)
    for lx in (T_["x0"] + 0.9, T_["x1"] - 0.9):
        for lz in (T_["z0"] + 0.9, T_["z1"] - 0.9):
            sc.add("box", (0.8, T_["top"] - 0.8, 0.8, 0.1), Mt(lx, (T_["top"] - 0.8) / 2, lz), SE.WOOD_D, 0.55)
    SE._chair(sc, SE.CHAIR_DAD[0], SE.CHAIR_DAD[1], 0)
    SE._chair(sc, SE.CHAIR_GMA[0], SE.CHAIR_GMA[1], 180)


L_KITCHEN_N = r3d2.Light(key=(0.5, 0.7, 0.5), key_col=(1.0, 0.78, 0.55), key_i=0.7, fill=(-0.6, 0.3, 0.75), fill_col=(0.4, 0.45, 0.75),
                         fill_i=0.3, rim=(0.3, 0.4, -0.9), rim_col=(0.55, 0.65, 1.0), rim_i=0.8, sky=(0.18, 0.16, 0.22), ground=(0.12, 0.09, 0.07),
                         amb_i=0.42, env_top=(0.12, 0.11, 0.17), env_hor=(0.22, 0.18, 0.2), env_bot=(0.06, 0.05, 0.04), exposure=0.84,
                         shadow_extent=40)
PENDANT = ((0.0, 13.6, 0.0), (1.0, 0.78, 0.5), 2.6, 30.0)


class Kitchen(kit.DShot):
    set_name = "ep8_kitchen_v1"
    night = False

    def build_set(self, sc):
        kitchen_set(sc)

    @property
    def light(self):
        if self.night:
            return with_points(L_KITCHEN_N, [PENDANT])
        return kit.L_IN

    @property
    def sky(self):
        return SKY_N if self.night else kit.SKY_DAY

    def actors(self, t):
        self._t = t
        return glance(kit._actors_lively(self, t), t)   # engine life layer (breathing, glances) + small head glances

    def props(self, sc, t):
        self.more(sc, t)

    def more(self, sc, t):
        pass
