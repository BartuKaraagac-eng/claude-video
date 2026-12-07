"""Meme and extreme-comedy faces for every figure (mainly Tiko) - an add-on to mfig, which stays untouched.

Importing this module (kit.py does it) registers new names in mfig.FACE and wraps mfig.face_decals: the original face is
drawn first, then the overlays below on top (decals added later paint over earlier ones on the same head).
Usage exactly like the existing faces: stand(..., face="lol") / pose(face="bruh", face2="shock", fw=w).

Overlay keys (all floats, so face blending with face2/fw keeps working):
  me      replaces the eyes: 1 spiral, 2 X, 3 star, 4 dollar, 5 blank (no pupils), 6 one-eye squint (sus)
  lkx/lky gaze pushed sideways/up (side-eye), only if the shot gives no gaze itself
  tears   1 = drops flying off the eye corners (crying laughing), 2 = streams down the cheeks (sobbing)
  sweat   big sweat drop on the forehead     blush   pink cheeks with hatch lines
  vein    anime anger mark                     tongue  tongue out of the mouth
  gloom   dark vertical lines over the eyes ("dead inside", horror realisation)
  brw     extra brows just above the eyes, tilt in degrees (+ angry, - sad); Tiko's own brows sit under the cap
"""
import math

import numpy as np

import mfig

INK = (28, 22, 20)
WHITE = (252, 252, 250)
TEAR = (120, 200, 255)
PINK = (255, 120, 140)

MEME_FACES = {
    # unimpressed side-eye ("bruh")
    "bruh": dict(eo=0.42, ba=6, by=-0.03, mc=-0.05, mo=0.0, mw=0.28, sk=-0.3, lkx=2.6),
    # suspicious: one eye squinted, one brow up, mouth pulled to one side
    "sus": dict(eo=1.0, ba=0, by=0.02, mc=-0.15, mo=0.0, mw=0.26, sk=-0.8, asym=1.0, me=6, lkx=1.6, brw=-0.01),
    # troll grin from ear to ear
    "troll": dict(eo=0.45, ba=20, by=-0.04, mc=1.0, mo=0.5, mw=0.66, sk=0.15, es=1.05, brw=14),
    # crying laughing
    "lol": dict(eo=0.0, hap=1.0, ba=-14, by=0.14, mc=1.0, mo=0.95, mw=0.54, tears=1.0),
    # loud sobbing, tear waterfalls
    "sob": dict(eo=0.0, hap=0.0, ba=-30, by=0.16, mc=-1.0, mo=0.6, mw=0.42, wob=1.0, tears=2.0, brw=-24),
    # dizzy / mind blown
    "dizzy": dict(eo=1.0, ba=-10, by=0.08, mc=-0.3, mo=0.35, mw=0.34, wob=1.0, me=1),
    # knocked out
    "ko": dict(eo=1.0, ba=-6, by=0.04, mc=0.3, mo=0.25, mw=0.36, me=2, tongue=1.0),
    # star-struck
    "starstruck": dict(eo=1.0, ba=-18, by=0.16, mc=1.0, mo=0.8, mw=0.5, me=3),
    # money eyes
    "money": dict(eo=1.0, ba=-8, by=0.1, mc=1.0, mo=0.6, mw=0.5, me=4),
    # awkward / nervous grin with clenched teeth
    "awkward": dict(eo=1.0, ba=-14, by=0.1, mc=0.55, mo=0.22, mw=0.52, sweat=1.0),
    # dead inside: empty eyes, gloom lines, flat mouth
    "empty": dict(eo=1.0, ba=0, by=0.0, mc=0.0, mo=0.0, mw=0.22, me=5, gloom=1.0),
    # rage with anger mark
    "rage": dict(eo=0.7, ba=32, by=-0.1, mc=-0.7, mo=0.28, mw=0.5, es=0.85, vein=1.0, brw=28),
    # shy, blushing, looking away
    "shy": dict(eo=0.0, hap=1.0, ba=-10, by=0.06, mc=0.6, mo=0.0, mw=0.26, sk=0.2, blush=1.0),
}
for _k, _v in MEME_FACES.items():
    mfig.FACE.setdefault(_k, _v)

_orig_face_decals = mfig.face_decals


def _star(cx, cy, r_out, r_in, n=5, rot=math.pi / 2):
    return [(cx + (r_out if i % 2 == 0 else r_in) * math.cos(rot + i * math.pi / n),
             cy + (r_out if i % 2 == 0 else r_in) * math.sin(rot + i * math.pi / n)) for i in range(2 * n)]


def _stroke(path, w):
    """A polyline as a filled ribbon of width w (2D face coordinates)."""
    path = np.asarray(path, float)
    left, right = [], []
    for i in range(len(path)):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        t = b - a
        t = t / (np.linalg.norm(t) + 1e-9)
        nrm = np.array([-t[1], t[0]]) * w / 2
        left.append(tuple(path[i] + nrm))
        right.append(tuple(path[i] - nrm))
    return left + right[::-1]


def meme_face_decals(sc, d, head, Hm, F, t=0.0, blink=0.0, look=(0.0, 0.0), acting=None):
    me = int(round(F.get("me", 0.0)))
    lkx, lky = F.get("lkx", 0.0), F.get("lky", 0.0)
    if (lkx or lky) and abs(look[0]) < 1e-9 and abs(look[1]) < 1e-9:
        look = (lkx, lky)
    if me in (1, 2, 3, 4, 5):
        blink = 0.0            # custom eyes don't blink
    _orig_face_decals(sc, d, head, Hm, F, t, blink, look, acting)

    R = mfig.HEAD_R + 0.013   # a hair above the original decals
    Rm, T0 = Hm[:3, :3], Hm[:3, 3]

    def poly(pts, col, gloss=0.6):
        sc.decal([T0 + Rm @ np.array([R * math.sin(u / mfig.HEAD_R), y, R * math.cos(u / mfig.HEAD_R)]) for u, y in pts],
                 col, head, gloss)

    def ell(cx, cy, rx, ry, n=28):
        return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]

    ex, ey, my = 0.36, 0.16, -0.42
    es = F.get("es", 1.0)
    spin = t * 4.0

    # ---- eyes
    if me in (1, 2, 3, 4, 5):
        for sg in (-1, 1):
            cx = sg * ex
            poly(ell(cx, ey, 0.25, 0.27), d.skin, 0.5)                       # erase the original eye
            if me == 1:     # spiral
                pts = [(cx + 0.012 * a * math.cos(sg * a + spin), ey + 0.012 * a * math.sin(sg * a + spin))
                       for a in np.linspace(0.6, 17.0, 60)]
                poly(_stroke(pts, 0.035), INK)
            elif me == 2:   # X
                for s2 in (-1, 1):
                    poly(_stroke([(cx - 0.13, ey - 0.13 * s2), (cx + 0.13, ey + 0.13 * s2)], 0.06), INK)
            elif me == 3:   # star
                poly(_star(cx, ey, 0.24 * es, 0.11 * es), INK)
                poly(_star(cx, ey, 0.19 * es, 0.08 * es), (255, 205, 40), 0.85)
                poly(ell(cx + 0.05, ey + 0.07, 0.03, 0.035, 8), (255, 255, 255), 0.9)
            elif me == 4:   # dollar
                poly(ell(cx, ey, 0.2, 0.24), (40, 150, 70), 0.8)
                s_path = [(cx + 0.075 * math.cos(a), ey + 0.06 + 0.055 * math.sin(a)) for a in np.linspace(0.3, 1.5 * math.pi, 12)]
                s_path += [(cx - 0.075 * math.cos(a), ey - 0.055 + 0.055 * math.sin(a)) for a in np.linspace(0.5 * math.pi, -0.7 * math.pi, 12)]
                poly(_stroke(s_path, 0.04), (255, 255, 255), 0.9)
                poly(_stroke([(cx, ey + 0.17), (cx, ey - 0.17)], 0.03), (255, 255, 255), 0.9)
            elif me == 5:   # blank
                poly(ell(cx, ey - 0.02, 0.18 * es, 0.18 * es), INK)
                poly(ell(cx, ey - 0.02, 0.15 * es, 0.15 * es), (250, 250, 250), 0.7)
    elif me == 6:           # sus: squint the viewer's-left eye with a straight heavy lid
        cx = -ex
        poly([(cx - 0.2, ey + 0.32), (cx + 0.2, ey + 0.32), (cx + 0.2, ey - 0.0), (cx - 0.2, ey - 0.0)], d.skin, 0.5)
        poly([(cx - 0.18, ey + 0.02), (cx + 0.18, ey + 0.04), (cx + 0.18, ey - 0.02), (cx - 0.18, ey - 0.04)], INK)

    # ---- extra brows (visible under the cap brim)
    brw = F.get("brw", 0.0)
    if abs(brw) > 0.005:
        for sg in (-1, 1):
            ang = math.radians(brw) * sg
            if me == 6:                          # sus: viewer's-right brow raised high and tilted
                if sg < 0:
                    continue
                ang = math.radians(-12)
            cx, cy = sg * ex, ey + (0.36 if me == 6 else 0.24)
            c_, s_ = math.cos(ang), math.sin(ang)
            poly([(cx + x * c_ - y * s_, cy + x * s_ + y * c_) for x, y in ((-0.18, -0.04), (0.18, -0.04), (0.18, 0.04), (-0.18, 0.04))],
                 d.brows, 0.4)

    # ---- tears
    tears = F.get("tears", 0.0)
    if tears >= 1.5:        # streams
        for sg in (-1, 1):
            x0 = sg * (ex + 0.02)
            path = [(x0 + sg * 0.03 * math.sin(y * 9 + t * 6), y) for y in np.linspace(ey - 0.08, -0.8, 14)]
            poly(_stroke(path, 0.13), TEAR, 0.95)
            poly(_stroke([(p[0] - sg * 0.03, p[1]) for p in path[1:-2]], 0.03), (225, 245, 255), 0.95)
    elif tears > 0.3:       # drops flying off the outer corners
        ph = (t * 2.2) % 1.0
        for sg in (-1, 1):
            for k in range(2):
                q = (ph + k * 0.5) % 1.0
                cx, cy = sg * (ex + 0.24 + 0.32 * q), ey + 0.06 + 0.16 * q - 0.42 * q * q
                poly(ell(cx, cy, 0.075 * tears, 0.1 * tears, 12), TEAR, 0.95)
                poly(ell(cx - 0.015, cy + 0.02, 0.018, 0.022, 6), (235, 250, 255), 0.95)

    # ---- sweat drop (viewer's right side of the forehead)
    if F.get("sweat", 0.0) > 0.3:
        s = F["sweat"] * 1.7
        cx, cy = 0.66, 0.36
        drop =[(cx, cy + 0.22 * s)] + [(cx + 0.1 * s * math.cos(a), cy + 0.1 * s * math.sin(a)) for a in np.linspace(-0.1, -math.pi + 0.1, 14)]
        poly(drop, TEAR, 0.95)
        poly(ell(cx - 0.03 * s, cy + 0.02, 0.022 * s, 0.04 * s, 6), (240, 250, 255), 0.95)

    # ---- blush
    if F.get("blush", 0.0) > 0.3:
        for sg in (-1, 1):
            poly(ell(sg * 0.62, my + 0.2, 0.17, 0.09, 18), PINK, 0.4)
            for k in (-1, 0, 1):
                x = sg * 0.62 + k * 0.07
                poly(_stroke([(x - 0.03, my + 0.14), (x + 0.03, my + 0.26)], 0.022), (210, 70, 90))

    # ---- anger mark
    if F.get("vein", 0.0) > 0.3:
        cx, cy, r = 0.68, 0.3, 0.1
        for qx, qy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            arc = [(cx + qx * (0.04 + r * (1 - math.cos(a))), cy + qy * (0.04 + r * (1 - math.sin(a))))
                   for a in np.linspace(0.05, math.pi / 2 - 0.05, 8)]
            poly(_stroke(arc, 0.055), (215, 30, 40), 0.7)

    # ---- tongue
    if F.get("tongue", 0.0) > 0.3:
        tx = 0.1
        poly([(tx - 0.1, my - 0.05)] + [(tx + 0.1 * math.cos(a), my - 0.18 + 0.12 * math.sin(a))
                                       for a in np.linspace(0, -math.pi, 14)] + [(tx + 0.1, my - 0.05)], (230, 90, 110), 0.7)
        poly(_stroke([(tx, my - 0.07), (tx, my - 0.2)], 0.015), (180, 50, 70))

    # ---- gloom lines
    if F.get("gloom", 0.0) > 0.3:
        for k in range(9):
            x = -0.62 + k * 0.155
            poly(_stroke([(x, 0.44), (x, 0.3 - 0.05 * (k % 2))], 0.04), (80, 70, 130), 0.4)


mfig.face_decals = meme_face_decals
