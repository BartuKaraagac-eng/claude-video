"""Extended cast: 12 instantly recognisable archetypes (nerd, goth, jock, cheerleader, punk, gamer, chef, scientist,
mayor, hippie, postman, painter). Add-on to mfig (mfig.py stays untouched, existing figures unchanged).

Importing registers: hair style "bald" (draws nothing), head accessories (Fig.acc), extra torso prints, face extras.
Figures: CAST = {name: Fig}.  Use like every other Fig:  kit.stand(...) with the Fig, or mfig.build(sc, FIG, mfig.pose(...)).
"""
import math

import numpy as np

import mfig
from mfig import C, Fig, Mt, Mx, My, Mz, Ms
import faces_meme

INK = (28, 22, 20)


# ----------------------------------------------------------------------------------------------- helpers
def _stroke(path, w):
    return faces_meme._stroke(path, w)


def _ell(cx, cy, rx, ry, n=24):
    return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ----------------------------------------------------------------------------------------------- head accessories
def _sph(sc, Hm, owner, ctr, s, col, g=0.6, rz=0.0, rx=0.0, ry=0.0, bias=0.16, mat=None):
    kw = dict(owner=owner, bias=bias)
    if mat is not None:
        kw["mat"] = mat
    sc.add("sph", (), Hm @ Mt(*ctr) @ My(ry) @ Mz(rz) @ Mx(rx) @ Ms(*s), col, g, **kw)


def _cyl(sc, Hm, owner, ctr, r0, r1, h, col, g=0.6, rx=0.0, rz=0.0, bias=0.16):
    sc.add("cyl", (r0, r1, h), Hm @ Mt(*ctr) @ Mz(rz) @ Mx(rx), col, g, owner=owner, bias=bias)


def acc_tophat(sc, d, Hm, owner, head):
    _cyl(sc, Hm, owner, (0, 1.1, 0), 2.0, 2.0, 0.14, (24, 24, 28), 0.8)
    _cyl(sc, Hm, owner, (0, 2.03, 0), 1.2, 1.2, 1.8, (24, 24, 28), 0.8)
    _cyl(sc, Hm, owner, (0, 1.46, 0), 1.24, 1.24, 0.42, (160, 20, 40), 0.7)


def acc_chef(sc, d, Hm, owner, head):
    w = (248, 248, 246)
    _cyl(sc, Hm, owner, (0, 1.0, 0), 1.3, 1.3, 0.55, w, 0.4)
    for ctr, s in (((0, 2.1, 0), (1.55, 1.0, 1.55)), ((-0.85, 1.7, 0.2), (0.85, 0.8, 0.85)),
                   ((0.85, 1.7, 0.2), (0.85, 0.8, 0.85)), ((0, 1.7, -0.9), (0.9, 0.8, 0.8))):
        _sph(sc, Hm, owner, ctr, s, w, 0.4)


def acc_mohawk(sc, d, Hm, owner, head):
    cols = ((255, 40, 160), (255, 40, 160), (255, 40, 160), (255, 40, 160), (255, 40, 160), (255, 40, 160), (255, 40, 160))
    for i, ang in enumerate(np.linspace(-50, 50, 7)):
        h = 2.3 - 0.35 * abs(i - 3) * 0.6
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        base = (1.1 * sa, 1.0 + 0.1 * (1 - ca), -0.1)
        _cyl(sc, Hm, owner, (base[0] + h / 2 * sa, base[1] + h / 2 * ca, base[2]), 0.38, 0.03, h, cols[i], 0.5, rz=-ang)
    _cyl(sc, Hm, owner, (0, 0.95, -0.1), 1.2, 1.2, 0.2, (255, 40, 160), 0.5)


def acc_beret(sc, d, Hm, owner, head):
    _sph(sc, Hm, owner, (0.25, 1.05, 0.0), (1.75, 0.5, 1.6), (200, 25, 40), 0.35, rz=-8, mat=None)
    _cyl(sc, Hm, owner, (0.3, 1.5, 0.0), 0.12, 0.12, 0.28, (200, 25, 40), 0.35)


def acc_headset(sc, d, Hm, owner, head):
    k = (36, 36, 44)
    glow = (60, 230, 255)
    for sg in (-1, 1):
        _cyl(sc, Hm, owner, (sg * 1.42, 0.1, 0.0), 0.62, 0.62, 0.55, k, 0.6, rz=90)
        _cyl(sc, Hm, owner, (sg * 1.7, 0.1, 0.0), 0.4, 0.4, 0.08, glow, 0.9, rz=90)
    for a in np.linspace(-80, 80, 9):                                    # band over the head
        r = 1.5
        _sph(sc, Hm, owner, (r * math.sin(math.radians(a)), 0.15 + r * math.cos(math.radians(a)) * 0.98, 0.0), (0.2, 0.2, 0.34), k, 0.6)
    _cyl(sc, Hm, owner, (-1.2, -0.55, 0.55), 0.1, 0.1, 1.3, k, 0.6, rx=70, rz=-35)      # mic boom
    _sph(sc, Hm, owner, (-0.6, -0.78, 1.0), (0.22, 0.22, 0.22), (230, 40, 60), 0.7)


def acc_goggles(sc, d, Hm, owner, head):
    # big goggles sitting on the forehead: they cover it completely, strap runs around the head
    for sg in (-1, 1):
        _cyl(sc, Hm, owner, (sg * 0.56, 0.74, 1.2), 0.52, 0.52, 0.22, (60, 60, 66), 0.6, rx=90)
        _cyl(sc, Hm, owner, (sg * 0.56, 0.74, 1.33), 0.4, 0.4, 0.08, (120, 230, 190), 0.9, rx=90)
    _cyl(sc, Hm, owner, (0, 0.74, 1.24), 0.1, 0.1, 0.3, (60, 60, 66), 0.6, rz=90)
    _cyl(sc, Hm, owner, (0, 0.74, 0.0), 1.34, 1.34, 0.22, (60, 60, 66), 0.6)


def acc_goth_fringe(sc, d, Hm, owner, head):
    # side-swept fringe high on the forehead, sweeping to the viewer's left: both eyes stay visible
    c = d.hair_c
    _sph(sc, Hm, owner, (-0.35, 0.98, 0.78), (1.15, 0.42, 0.62), c, 0.7, rz=-14)
    _sph(sc, Hm, owner, (-1.0, 0.55, 0.62), (0.4, 0.75, 0.55), c, 0.7, rz=-6)
    for sg in (-1, 1):
        _cyl(sc, Hm, owner, (sg * 1.18, -0.82, 0.3), 0.14, 0.04, 0.3, (200, 200, 210), 0.9)


def acc_wild(sc, d, Hm, owner, head):
    # mad-scientist hair: white cap plus tufts pointing in all directions (not extreme)
    c = d.hair_c
    _sph(sc, Hm, owner, (0, 1.02, -0.5), (1.38, 0.78, 1.3), c, 0.6)
    _sph(sc, Hm, owner, (0, 0.2, -0.55), (1.34, 1.1, 1.0), c, 0.6)
    rng = np.random.default_rng(7)
    dirs = [(-1.0, 0.1, 0.1), (-0.8, 0.7, 0.0), (-0.35, 1.0, 0.1), (0.2, 1.0, 0.15), (0.7, 0.8, 0.0), (1.0, 0.15, 0.05),
            (0.0, 0.9, -0.5), (-0.6, 0.6, -0.6), (0.6, 0.6, -0.6), (-1.0, 0.0, -0.4), (1.0, 0.0, -0.4), (0.0, 0.2, -1.0),
            (-0.4, 0.95, -0.1), (0.45, 0.95, -0.05), (-1.0, -0.3, 0.0), (1.0, -0.3, 0.0), (-0.9, 0.35, -0.7), (0.9, 0.35, -0.7),
            (-0.2, 0.95, 0.2), (0.9, 0.5, 0.0)]
    for v in dirs:
        v = np.array(v, float) + rng.normal(0, 0.12, 3)
        v /= np.linalg.norm(v)
        ln = 0.6 + 0.35 * rng.random()
        base = v * 1.15 + np.array([0, 0.45, -0.1])
        ctr = base + v * ln / 2
        rz = math.degrees(math.atan2(-v[0], v[1])) if abs(v[1]) > 0.2 or abs(v[0]) > 0.2 else 0
        rx = math.degrees(math.atan2(v[2], v[1])) if v[1] > 0.1 else 0
        _cyl(sc, Hm, owner, tuple(ctr), 0.5, 0.2, ln, c, 0.6, rx=rx if abs(v[0]) < 0.6 else 0, rz=rz if abs(v[0]) >= 0.2 else 0)


def acc_ponytail(sc, d, Hm, owner, head):
    c = d.hair_c
    _sph(sc, Hm, owner, (0, 0.55, -1.7), (0.55, 1.15, 0.55), c, 0.7, rx=-25)
    for sg in (-1, 1):                                    # big red bow on top, visible from the front
        _sph(sc, Hm, owner, (sg * 0.75, 1.55, 0.25), (0.8, 0.62, 0.28), (230, 30, 60), 0.7, rz=sg * 20)
    _sph(sc, Hm, owner, (0, 1.5, 0.25), (0.3, 0.3, 0.3), (190, 20, 45), 0.7)


def acc_headband(sc, d, Hm, owner, head):
    for i, col in enumerate(((235, 60, 60), (250, 200, 50), (80, 190, 90), (70, 130, 230))):
        _cyl(sc, Hm, owner, (0, 0.55 + i * 0.1, 0.0), 1.36, 1.36, 0.1, col, 0.5)


def acc_postcap(sc, d, Hm, owner, head):
    navy = (30, 52, 105)
    _cyl(sc, Hm, owner, (0, 0.95, 0), 1.36, 1.36, 0.6, navy, 0.5)
    _cyl(sc, Hm, owner, (0, 1.35, -0.05), 1.42, 1.5, 0.28, navy, 0.5)
    sc.add("box", (2.0, 0.12, 0.95, 0.05), Hm @ Mt(0, 0.7, 1.4) @ Mx(14), (18, 20, 40), 0.9, owner=owner)
    _cyl(sc, Hm, owner, (0, 1.0, 1.36), 0.3, 0.3, 0.1, (250, 200, 40), 0.9, rx=90)


def acc_shades_round(sc, d, Hm, owner, head):
    # round purple-tinted hippie glasses (3D lenses in front of the eyes)
    for sg in (-1, 1):
        _cyl(sc, Hm, owner, (sg * 0.45, 0.16, 1.2), 0.3, 0.3, 0.06, (170, 80, 200), 0.9, rx=90)
    _cyl(sc, Hm, owner, (0, 0.2, 1.2), 0.04, 0.04, 0.3, (60, 50, 64), 0.8, rz=90)


def acc_bowtie_pins(sc, d, Hm, owner, head):
    pass


ACC = {"tophat": acc_tophat, "chef": acc_chef, "mohawk": acc_mohawk, "beret": acc_beret, "headset": acc_headset,
       "goggles": acc_goggles, "goth_fringe": acc_goth_fringe, "wild": acc_wild, "ponytail": acc_ponytail, "headband": acc_headband,
       "postcap": acc_postcap, "shades_round": acc_shades_round}

_orig_hair = mfig.hair


def hair_ext(sc, d, Hm, owner, head=-1):
    _orig_hair(sc, d, Hm, owner, head)          # style "bald" is unknown there -> nothing drawn
    for a in getattr(d, "acc", ()):
        ACC[a](sc, d, Hm, owner, head)


mfig.hair = hair_ext

# ----------------------------------------------------------------------------------------------- face extras (makeup etc.)
_orig_face = mfig.face_decals


def face_ext(sc, d, head, Hm, F, t=0.0, blink=0.0, look=(0.0, 0.0), acting=None):
    _orig_face(sc, d, head, Hm, F, t, blink, look, acting)
    fx = d.face_extra
    R = mfig.HEAD_R + 0.014
    Rm, T0 = Hm[:3, :3], Hm[:3, 3]

    def poly(pts, col, gloss=0.5):
        sc.decal([T0 + Rm @ np.array([R * math.sin(u / mfig.HEAD_R), y, R * math.cos(u / mfig.HEAD_R)]) for u, y in pts], col, head, gloss)
    if "goth" in fx:            # heavy eye shadow and dark-purple lips
        for sg in (-1, 1):
            poly(_ell(sg * 0.36, 0.16, 0.27, 0.3), (60, 30, 90), 0.4)
            poly(_ell(sg * 0.36, 0.16, 0.17, 0.2), (28, 22, 20), 0.7)
            poly(_ell(sg * 0.36 + 0.04, 0.16 + 0.04, 0.045, 0.05, 8), (255, 255, 255), 0.9)
        poly(_stroke([(-0.26, -0.42), (0.0, -0.46), (0.26, -0.42)], 0.1), (70, 20, 90), 0.6)
    if "freckles" in fx:
        for sg in (-1, 1):
            for dx, dy in ((0.0, 0.0), (0.12, 0.05), (0.06, -0.08)):
                poly(_ell(sg * (0.5 + dx), -0.1 + dy, 0.03, 0.03, 6), (170, 90, 40), 0.4)
    if "teeth" in fx:           # buck teeth under the smile
        poly(_rect(-0.1, -0.5, 0.1, -0.36), (252, 252, 250), 0.8)
        poly(_stroke([(0.0, -0.5), (0.0, -0.36)], 0.012), (190, 190, 190))
    if "thin_mustache" in fx:
        poly(_stroke([(-0.4, -0.26), (-0.1, -0.2), (0.0, -0.22), (0.1, -0.2), (0.4, -0.26)], 0.06), (30, 22, 18), 0.4)


mfig.face_decals = face_ext

# ----------------------------------------------------------------------------------------------- torso prints
_orig_torso = mfig.torso_prints


def torso_ext(sc, d, tor, Tm):
    _orig_torso(sc, d, tor, Tm)

    def fp(x, y, z=0.968):
        k = (3.9 + (3.0 - 3.9) * (y / 3.2)) / 3.9
        return (Tm @ np.array([x * k, y - 1.6, z, 1]))[:3]

    def P(pts, col, gl=0.5, z=0.968):
        sc.decal([fp(x, y, z) for x, y in pts], col, tor, gl)

    def PS(path, w, col, gl=0.5):
        P(_stroke(path, w), col, gl)

    for pr in d.torso_print:
        if pr == "nerd":                    # tan sweater vest with diamonds, white collar, red bow tie, pocket pens
            P(_rect(-1.95, 0.0, 1.95, 3.18), (250, 250, 250), 0.45)
            P([(-1.6, 0.0), (-0.45, 3.18), (0.0, 2.2), (0.45, 3.18), (1.6, 0.0)], (214, 170, 100), 0.4)
            for r in range(3):
                for c in range(-1, 2):
                    P(_ell(c * 0.9, 0.55 + r * 0.8, 0.3, 0.3, 4), (170, 120, 60), 0.4)
            P([(-0.55, 2.78), (0.0, 2.55), (0.55, 2.78), (0.55, 3.1), (0.0, 2.9), (-0.55, 3.1)], (214, 30, 50), 0.6)
            P(_ell(0.0, 2.84, 0.1, 0.1, 8), (150, 20, 30), 0.6)
            P(_rect(0.85, 1.9, 1.35, 2.5), (250, 250, 250), 0.5)
            for i, col in enumerate(((30, 90, 200), (210, 40, 40), (30, 30, 30))):
                P(_rect(0.9 + i * 0.15, 2.4, 0.98 + i * 0.15, 2.7), col, 0.6)
        elif pr == "goth":                  # skull tee, studded choker, silver chain
            P(_rect(-0.9, 3.0, 0.9, 3.18), (30, 30, 36), 0.4)
            for x in np.linspace(-0.75, 0.75, 7):
                P(_ell(x, 3.09, 0.07, 0.07, 6), (210, 210, 220), 0.9)
            P(_ell(0.0, 1.75, 0.62, 0.66, 20), (236, 236, 240), 0.6)
            P(_rect(-0.34, 1.0, 0.34, 1.4), (236, 236, 240), 0.6)
            for sg in (-1, 1):
                P(_ell(sg * 0.26, 1.85, 0.17, 0.2, 10), (24, 20, 28), 0.7)
            P([(0.0, 1.62), (-0.08, 1.45), (0.08, 1.45)], (24, 20, 28), 0.7)
            for x in (-0.18, 0.0, 0.18):
                P(_rect(x - 0.025, 1.03, x + 0.025, 1.3), (24, 20, 28), 0.7)
            P(_stroke([(-1.9, 0.12), (1.9, 0.12)], 0.12), (150, 40, 190), 0.5)
        elif pr == "letterman":             # red varsity jacket, white placket, big yellow letter + number
            P([(-0.1, 0.0), (0.1, 0.0), (0.1, 3.18), (-0.1, 3.18)], (250, 250, 250), 0.4)
            P(_rect(-1.95, 0.0, 1.95, 0.3), (250, 250, 250), 0.4)
            PS([(-1.25, 2.6), (-0.95, 1.2), (-0.6, 2.1), (-0.25, 1.2), (0.05, 2.6)], 0.26, (255, 205, 40), 0.7)
        elif pr == "cheer":                 # red top with white C and white trim
            P(_rect(-1.95, 2.9, 1.95, 3.18), (250, 250, 250), 0.4)
            PS([(0.55, 2.3), (0.2, 2.5), (-0.2, 2.3), (-0.4, 1.7), (-0.2, 1.1), (0.2, 0.9), (0.55, 1.1)], 0.3, (250, 250, 250), 0.6)
            P(_rect(-1.95, 0.0, 1.95, 0.22), (250, 250, 250), 0.4)
        elif pr == "punk":                  # black jacket: zip, studs, safety pin, band patch
            P([(-0.04, 0.0), (0.04, 0.0), (0.04, 3.18), (-0.04, 3.18)], (200, 200, 205), 0.9)
            for sg in (-1, 1):
                P([(sg * 0.1, 3.18), (sg * 0.9, 3.18), (sg * 0.55, 2.2)], (50, 50, 56), 0.5)
                for i in range(5):
                    P(_ell(sg * (0.9 - i * 0.14), 3.1 - i * 0.2, 0.06, 0.06, 6), (220, 220, 230), 0.95)
            P(_ell(-1.0, 1.4, 0.45, 0.45, 16), (255, 40, 160), 0.6)
            PS([(-1.25, 1.1), (-1.0, 1.75), (-0.75, 1.1)], 0.1, (24, 24, 28), 0.5)
            PS([(-1.15, 1.35), (-0.85, 1.35)], 0.08, (24, 24, 28), 0.5)
            PS([(0.7, 1.9), (1.2, 1.5)], 0.05, (220, 220, 230), 0.9)
            P(_ell(0.7, 1.9, 0.08, 0.08, 8), (220, 220, 230), 0.9)
            P(_ell(1.2, 1.5, 0.08, 0.08, 8), (220, 220, 230), 0.9)
        elif pr == "gamer":                 # dark hoodie with a glowing controller
            P(_rect(-0.62, 0.0, 0.62, 3.18), (46, 40, 80), 0.4)
            P([(-0.75, 1.6), (-0.4, 1.95), (0.4, 1.95), (0.75, 1.6), (0.9, 1.0), (0.45, 1.0), (0.2, 1.35), (-0.2, 1.35), (-0.45, 1.0), (-0.9, 1.0)], (70, 235, 255), 0.9)
            P(_ell(-0.4, 1.6, 0.14, 0.14, 8), (30, 30, 50), 0.7)
            for dx, dy, col in ((0.55, 1.7, (240, 70, 70)), (0.7, 1.55, (70, 200, 90)), (0.4, 1.55, (70, 110, 240)), (0.55, 1.4, (250, 210, 60))):
                P(_ell(dx, dy, 0.07, 0.07, 8), col, 0.8)
        elif pr == "chef":                  # double-breasted whites, red neckerchief
            P([(-1.95, 0.0), (0.0, 0.0), (0.0, 3.18), (-1.4, 3.18)], (252, 252, 250), 0.4)
            P([(1.95, 0.0), (-0.2, 0.0), (-0.2, 3.18), (1.4, 3.18)], (244, 244, 240), 0.4)
            for sg in (-1, 1):
                for i in range(3):
                    P(_ell(sg * 0.5, 0.55 + i * 0.75, 0.13, 0.13, 8), (150, 150, 156), 0.9)
            P([(-0.7, 3.18), (0.7, 3.18), (0.0, 2.4)], (210, 40, 40), 0.5)
        elif pr == "labcoat":               # open white coat over blue shirt, pocket with pens, badge
            P(_rect(-0.5, 0.0, 0.5, 3.18), (60, 120, 190), 0.4)
            for sg in (-1, 1):
                P([(sg * 0.5, 3.18), (sg * 0.95, 3.18), (sg * 0.7, 2.3), (sg * 0.5, 2.5)], (255, 255, 255), 0.4)
                P([(sg * 0.5, 0.0), (sg * 0.56, 3.0), (sg * 0.46, 3.0), (sg * 0.44, 0.0)], (190, 195, 205), 0.4)
            P(_rect(0.95, 1.2, 1.55, 1.7), (225, 228, 235), 0.4)
            for i, col in enumerate(((220, 50, 50), (50, 120, 220), (40, 160, 90))):
                P(_rect(1.0 + i * 0.16, 1.6, 1.08 + i * 0.16, 1.95), col, 0.7)
            P(_rect(-1.5, 1.4, -1.0, 1.9), (250, 230, 120), 0.6)
        elif pr == "mayor":                 # bordeaux suit, white shirt, gold chain with ruby medallion
            P([(-0.62, 3.18), (0.62, 3.18), (0.3, 1.0), (-0.3, 1.0)], (250, 250, 250), 0.45)
            P([(-0.18, 3.0), (0.18, 3.0), (0.1, 2.5), (-0.1, 2.5)], (212, 36, 60), 0.6)
            for a in np.linspace(0.15, math.pi - 0.15, 11):
                P(_ell(1.15 * math.cos(a), 2.7 - 1.15 * math.sin(a) * 0.9, 0.1, 0.1, 8), (255, 205, 40), 0.95)
            P(_ell(0.0, 1.55, 0.3, 0.3, 14), (255, 205, 40), 0.95)
            P(_ell(0.0, 1.55, 0.16, 0.16, 12), (200, 20, 40), 0.9)
            P(_rect(0.8, 1.3, 1.1, 1.5), (255, 205, 40), 0.9)
        elif pr == "hippie":                # tie-dye spiral of rainbow rings, peace medallion
            for r, col in ((1.55, (240, 90, 90)), (1.25, (250, 190, 50)), (0.95, (110, 200, 90)), (0.65, (70, 140, 235)), (0.35, (170, 90, 220))):
                P(_ell(0.0, 1.7, r * 0.78, r, 24), col, 0.4)
            P(_ell(0.0, 1.3, 0.2, 0.2, 14), (255, 255, 255), 0.8)
            PS([(0.0, 1.5), (0.0, 1.1)], 0.04, (50, 40, 50))
        elif pr == "post":                  # light-blue uniform shirt, diagonal bag strap, name tag
            P(_rect(-0.5, 0.0, 0.5, 3.18), (240, 245, 250), 0.4)
            PS([(-1.6, 3.1), (1.6, 0.3)], 0.34, (110, 70, 40), 0.5)
            P(_rect(-1.5, 1.8, -0.9, 2.2), (250, 200, 40), 0.7)
            P(_ell(1.15, 2.4, 0.2, 0.2, 10), (250, 200, 40), 0.9)
        elif pr == "smock":                 # painter: navy-white striped shirt, tan apron with paint splats, brush in the pocket
            for k in range(6):
                P(_rect(-1.95, 0.0 + k * 0.58, 1.95, 0.28 + k * 0.58), (32, 48, 92), 0.4)
            P([(-1.0, 0.0), (1.0, 0.0), (1.0, 2.0), (0.55, 2.7), (-0.55, 2.7), (-1.0, 2.0)], (176, 134, 84), 0.45)
            PS([(-0.55, 2.7), (-1.5, 3.18)], 0.14, (176, 134, 84), 0.45)
            PS([(0.55, 2.7), (1.5, 3.18)], 0.14, (176, 134, 84), 0.45)
            for x, y, r, col in ((-0.55, 1.9, 0.26, (225, 60, 60)), (0.45, 1.45, 0.22, (60, 130, 225)), (-0.1, 0.65, 0.3, (245, 200, 50)),
                                 (0.65, 0.5, 0.16, (70, 190, 100)), (-0.6, 1.0, 0.15, (170, 80, 210))):
                P(_ell(x, y, r, r * 0.85, 12), col, 0.6)
            PS([(0.62, 1.15), (1.2, 2.2)], 0.09, (110, 70, 40), 0.6)
            PS([(1.2, 2.2), (1.32, 2.45)], 0.12, (225, 60, 60), 0.6)


_t2 = torso_ext


def torso_ext2(sc, d, tor, Tm):
    _t2(sc, d, tor, Tm)
    if "post" in d.torso_print:                     # leather satchel with flap and a letter sticking out
        sc.add("box", (2.1, 1.7, 0.7, 0.12), Tm @ Mt(1.15, 0.3, 1.3) @ Mz(8), (120, 72, 36), 0.6, owner=d.name)
        sc.add("box", (2.1, 0.8, 0.8, 0.1), Tm @ Mt(1.15, 0.75, 1.32) @ Mz(8), (96, 56, 26), 0.6, owner=d.name)
        sc.add("box", (0.9, 0.6, 0.06, 0.02), Tm @ Mt(0.85, 1.05, 1.18) @ Mz(-14), (250, 250, 245), 0.5, owner=d.name)


mfig.torso_prints = torso_ext2

# ----------------------------------------------------------------------------------------------- the cast
GR = C   # shorthand


def _fig(name, top, legs, hair, hair_c, acc=(), **kw):
    f = Fig(name, C(top) if isinstance(top, str) else top, C(legs) if isinstance(legs, str) else legs, hair, hair_c, **kw)
    f.acc = tuple(acc)
    return f


NERD = _fig("nerd", "#F2F2F2", "#8C8C6E", "flat", C("#3A2A1E"), brows=C("#3A2A1E"), torso_print=("nerd",), face_extra=("glasses", "teeth", "freckles"),
            feet=C("#5A3A22"))
GOTH = _fig("goth", "#17141C", "#2B2036", "long", C("#0E0C12"), acc=("goth_fringe",), brows=C("#0E0C12"), torso_print=("goth",), face_extra=("goth",),
            arms=C("#17141C"), feet=(20, 18, 24), mouth_c=(60, 20, 70))
JOCK = _fig("jock", "#C41E2E", "#2B3A67", "flat", C("#E8C25A"), brows=C("#B8923A"), torso_print=("letterman",), arms=(250, 250, 250), feet=(250, 250, 250),
            splay=22.0)
CHEER = _fig("cheer", "#E0243E", "#F4F4F4", "flat", C("#F2C94C"), acc=("ponytail",), brows=C("#C89A30"), torso_print=("cheer",), skirt=C("#E0243E"),
             face_extra=("lashes", "cheeks"), feet=(250, 250, 250))
PUNK = _fig("punk", "#1C1C20", "#B01E32", "bald", C("#FF28A0"), acc=("mohawk",), brows=C("#FF28A0"), torso_print=("punk",), arms=C("#1C1C20"),
            feet=(24, 24, 28))
GAMER = _fig("gamer", "#2E2850", "#24262E", "wavy", C("#2A1A12"), acc=("headset",), brows=C("#2A1A12"), torso_print=("gamer",), arms=C("#2E2850"),
             feet=(240, 240, 240), hood=True)
CHEF = _fig("chef", "#FAFAF8", "#303034", "bald", C("#2A1A12"), acc=("chef",), brows=C("#2A1A12"), torso_print=("chef",), face_extra=("mustache",),
            feet=(30, 30, 34))
SCIENTIST = _fig("scientist", "#FFFFFF", "#3A4A66", "bald", C("#F2F2F4"), acc=("wild", "goggles"), brows=C("#BDBDC4"), torso_print=("labcoat",),
                 skirt=(255, 255, 255), feet=(236, 236, 240))
MAYOR = _fig("mayor", "#7A1530", "#1E1A22", "bald", C("#F2F2F4"), acc=("tophat",), brows=C("#F2F2F4"), torso_print=("mayor",), face_extra=("mustache", "wrinkles"),
             feet=(20, 18, 22))
HIPPIE = _fig("hippie", "#F0F0E8", "#3A74B8", "long", C("#8B5A2B"), acc=("headband", "shades_round"), brows=C("#8B5A2B"), torso_print=("hippie",),
              feet=C("#8B6A44"))
POSTMAN = _fig("postman", "#F0F5FA", "#223468", "bald", C("#3A2A1E"), acc=("postcap",), brows=C("#3A2A1E"), torso_print=("post",), face_extra=("mustache",),
               arms=C("#F0F5FA"), feet=(24, 24, 30))
PAINTER = _fig("painter", "#ECE0C4", "#2E3A58", "bald", C("#2A1A12"), acc=("beret",), brows=C("#2A1A12"), torso_print=("smock",), face_extra=("thin_mustache",),
               arms=C("#ECE0C4"), feet=C("#5A3A22"))

CAST = {"nerd": NERD, "goth": GOTH, "jock": JOCK, "cheer": CHEER, "punk": PUNK, "gamer": GAMER, "chef": CHEF, "scientist": SCIENTIST,
        "mayor": MAYOR, "hippie": HIPPIE, "postman": POSTMAN, "painter": PAINTER}
