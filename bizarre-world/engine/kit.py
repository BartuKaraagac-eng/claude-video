"""Bizarre World episode kit: shared cast, props, skies/lights, acting helpers (stand/simple/lively), the V9-director
shot base class (DShot) and framing helpers (fig_plan, fixed). Grown with every episode - reuse before you build new.
(Was ep002/e2.py.)"""
import math
import os
import sys
from functools import lru_cache

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)

import core                                  # noqa: E402
import mfig                                  # noqa: E402
import faces_meme                            # noqa: E402,F401  (registers meme faces, see faces_meme.py)
import cast_ext                              # noqa: E402,F401  (12 archetype figures, see cast_ext.py)
import r3d2                                  # noqa: E402
import sets3                                 # noqa: E402
import sets_ep as SE                         # noqa: E402
import gesture as G
import motion as M                          # noqa: E402
import tiko_anim as TA                       # noqa: E402
import cam_director as CD                    # noqa: E402
from core import Shot, Cam, Mt, My, Mx, Mz, Ms, ease, clamp01, key, FPS, W, H  # noqa: E402,F401
from r3d2 import Light, MAT_MATTE, MAT_GLASS, MAT_PLASTIC  # noqa: E402,F401
from mfig import Fig, C  # noqa: E402

# glyphs the EP001 sign font lacks (calendar / mug prints)
SE.GLYPHS.update({
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "V": ["10001", "10001", "10001", "10001", "01010", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
})


def lerp(a, b, u):
    return a + (b - a) * u


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


# ================================================================ cast (existing designs unchanged; only new extras)
TIKO, DAD, SISTER, GRANDMA = mfig.TIKO, mfig.DAD, mfig.SISTER, mfig.GRANDMA
KID = Fig("kid", C("#3FA7D6"), C("#2B59C3"), "flat", C("#6B3A1E"), brows=C("#4A2410"), short=True, torso_print=("tee",))
KID2 = Fig("kid2", C("#3FB950"), C("#30343B"), "pigtails", C("#2B1D14"), brows=C("#2B1D14"), short=True, torso_print=("star",),
           face_extra=("lashes",))
KID3 = Fig("kid3", C("#7B4FD6"), C("#1F3A5F"), "capback", C("#1D3557"), brows=C("#2B1D14"), short=True, torso_print=("plain",))
KID4 = Fig("kid4", C("#E8610F"), C("#3A3A40"), "flat", C("#B22222"), brows=C("#7A1A1A"), short=True, torso_print=("tee",))
PASSER1 = mfig.extra(11)
PASSER2 = mfig.extra(14)
FISHER = Fig("fisher", C("#4F6D3A"), C("#5A4632"), "beanie", C("#B4432F"), brows=C("#3A2414"), torso_print=("vest",),
             face_extra=("mustache",), feet=C("#3A2A1C"))
PILOT = Fig("pilot", C("#6B4226"), C("#3A3A40"), "beanie", C("#5A3A22"), brows=C("#3A2414"), torso_print=("jacket",),
            arms=C("#6B4226"), feet=(30, 30, 32))


# ================================================================ acting helpers
def stand(t, g, faces, x=0.0, z=0.0, yaw=0.0, y=0.0, spans=None, sole=.62, extra=None):
    """Feet-planted acting pose (V8 gesture engine on top)."""
    s = g.sample(t) if g is not None else dict(G.REST)
    face, face2, fw = G.face_at(faces, t)
    ank_r, ank_l = (-1.08, sole, 0.10), (1.08, sole, -0.10)
    p = core.pose(t=t, x=x, y=y, z=z, yaw=yaw, face=face, face2=face2, fw=fw, planted_knees=True, sole_y=-sole,
                  foot_pitch_r=0.0, foot_pitch_l=0.0, ankle_r=ank_r, ankle_l=ank_l, pelvis_z=.015, **s)
    p["pelvis_y"] = min(s["pelvis_y"], TA._pelvis_height(ank_r, ank_l, s["pelvis_x"], .015, target=s["pelvis_y"]))
    p = TA.acting(p, faces, t)
    if spans:
        p["face_acting"] = G.talk_mouth(mfig.face_params(face, face2, fw), t, spans)
    if extra:
        p.update(extra)
    return p


def simple(t, faces, x=0.0, z=0.0, yaw=0.0, y=0.0, **kw):
    """Plain minifig pose (short figures / seated / extras): only real minifig joints."""
    face, face2, fw = G.face_at(faces, t)
    p = core.pose(t=t, x=x, y=y, z=z, yaw=yaw, face=face, face2=face2, fw=fw, **kw)
    # V12: coordinated breathing + weight shift (no sines); glances come from DShot.actors (persona of the figure)
    free = not p.get("sit") and not (p.get("hold_r") or p.get("hold_l"))
    M.life(p, t, "default", seed=int(abs(x * 7 + z * 3)) % 7, amt=0.6, glances=False, whole=True,
           arms=tuple(a for a in ("ra", "la") if free and abs(p.get(a, 0)) < 15), body=not (p.get("hold_r") or p.get("hold_l")))
    p["_idle"] = True
    return p


def hold_world(prop_fn, yaw, offset=(0, 0, 0), **kw):
    """hold callback: prop at the hand position but kept level in world space (rotated by the figure yaw)."""
    def cb(sc, Hd, owner):
        pos = (Hd @ np.array([0, 0, 0, 1.0]))[:3]
        prop_fn(sc, Mt(*pos) @ My(yaw) @ Mt(*offset), owner, **kw)
    return cb


def hand_pos(fig, p, side="r"):
    sc = r3d2.Scene()
    out = mfig.build(sc, fig, dict(p, hold_r=None, hold_l=None))
    return np.asarray(out["hand_" + side])


# ================================================================ props
CREAM = (250, 238, 220)


def P_cone(sc, M, owner="env", scoop=True):
    """Waffle cone: point DOWN, open rim up (V2 fix: it was built upside down)."""
    waf, dark = (214, 160, 92), (170, 116, 60)
    sc.add("cyl", (0.1, 0.62, 2.0, 18), M @ Mt(0, -0.9, 0), waf, 0.4, owner=owner, mat=MAT_MATTE)
    for k in range(4):                                         # waffle rings
        y = -1.55 + 0.42 * k
        r = 0.1 + (0.62 - 0.1) * (y + 1.9) / 2.0 + 0.015
        sc.add("cyl", (r, r, 0.07, 18), M @ Mt(0, y, 0), dark, 0.4, owner=owner, mat=MAT_MATTE, shadow=False)
    for k in range(6):                                         # diagonal waffle ribs
        a = k * 60
        sc.add("box", (0.06, 1.5, 0.06, 0.02), M @ My(a) @ Mt(0, -0.75, 0.4) @ Mx(-14) @ Mz(18), dark, 0.4, owner=owner, mat=MAT_MATTE,
               shadow=False)
    sc.add("cyl", (0.68, 0.66, 0.2, 18), M @ Mt(0, 0.12, 0), (196, 140, 76), 0.45, owner=owner, mat=MAT_MATTE)
    if scoop:
        P_scoop(sc, M @ Mt(0, 0.62, 0), owner)


def P_scoop(sc, M, owner="env"):
    sc.add("sph", (), M @ Ms(0.78, 0.7, 0.78), (246, 160, 190), 0.55, owner=owner)
    sc.add("sph", (), M @ Mt(0.18, 0.62, 0.1) @ Ms(0.16), (200, 30, 44), 0.9, owner=owner)


def P_umbrella(sc, M, owner="env", col=(214, 48, 60), r=4.2, inverted=False, handle=5.2):
    """Umbrella; origin at the handle grip. Not inverted: canopy above. Inverted: canopy below, opening up."""
    s = -1 if inverted else 1
    sc.add("cyl", (0.12, 0.12, handle, 8), M @ Mt(0, s * handle / 2, 0), (60, 60, 66), 0.6, owner=owner)
    sc.add("tube", (0.34, 0.2, 0.2, math.radians(0), math.radians(200), 10), M @ Mt(0.22, -s * 0.1, 0) @ Mx(90), (60, 60, 66), 0.6, owner=owner)
    top = M @ Mt(0, s * handle, 0) @ (Mx(180) if inverted else np.eye(4))
    sc.add("cyl", (r, 0.15, 1.6, 16), top @ Mt(0, -0.8, 0), col, 0.55, owner=owner)
    sc.add("sph", (), top @ Mt(0, 0.05, 0) @ Ms(0.22), (60, 60, 66), 0.6, owner=owner)


def P_bowl(sc, M, owner="env", col=(240, 240, 236), soup=None):
    sc.add("cyl", (0.95, 0.6, 0.7, 20), M @ Mt(0, 0.35, 0), col, 0.8, owner=owner)
    if soup:
        sc.add("cyl", (0.84, 0.84, 0.06, 20), M @ Mt(0, 0.62, 0), soup, 0.7, owner=owner)


def P_cereal_box(sc, M, owner="env"):
    b = sc.add("box", (1.6, 2.4, 0.7, 0.08), M, (236, 182, 40), 0.5, owner=owner)
    sc.add("box", (1.62, 0.5, 0.72, 0.06), M @ Mt(0, 0.7, 0), (214, 48, 60), 0.5, owner=owner)
    sc.add("sph", (), M @ Mt(0, -0.3, 0.36) @ Ms(0.42, 0.42, 0.06), (250, 250, 240), 0.5, owner=owner)


def P_flake(sc, M, owner="env"):
    sc.add("sph", (), M @ Ms(0.24, 0.07, 0.2), (232, 176, 72), 0.4, owner=owner, mat=MAT_MATTE, shadow=False)


def P_sock(sc, M, owner="env", col=(238, 238, 240)):
    sc.add("box", (0.55, 1.4, 0.4, 0.15), M @ Mt(0, 0.4, 0), col, 0.3, owner=owner, mat=MAT_MATTE)
    sc.add("box", (0.55, 0.45, 0.95, 0.15), M @ Mt(0, -0.25, 0.28), col, 0.3, owner=owner, mat=MAT_MATTE)
    sc.add("box", (0.57, 0.25, 0.42, 0.08), M @ Mt(0, 1.0, 0), (214, 48, 60), 0.3, owner=owner, mat=MAT_MATTE)


def P_dog(sc, M, owner="dog", tail=0.0, head_yaw=0.0, col=(196, 140, 84)):
    """Brick-built sitting dog, faces +z, ~4.6 tall."""
    dk = (150, 100, 58)
    sc.add("box", (1.8, 2.4, 1.8, 0.4), M @ Mt(0, 1.9, -0.4) @ Mx(-18), col, 0.55, owner=owner)       # chest/body
    sc.add("box", (2.0, 1.0, 2.4, 0.4), M @ Mt(0, 0.55, -0.7), col, 0.55, owner=owner)                 # haunches
    for sx in (-0.55, 0.55):
        sc.add("cyl", (0.3, 0.3, 1.6, 10), M @ Mt(sx, 0.8, 0.45), col, 0.55, owner=owner)                # front legs
        sc.add("box", (0.55, 0.3, 0.8, 0.12), M @ Mt(sx, 0.15, 0.6), dk, 0.5, owner=owner)
    Hm = M @ Mt(0, 3.4, 0.25) @ My(head_yaw)
    sc.add("box", (1.6, 1.4, 1.5, 0.45), Hm, col, 0.6, owner=owner)
    sc.add("box", (0.9, 0.7, 1.0, 0.3), Hm @ Mt(0, -0.25, 1.0), (226, 190, 140), 0.6, owner=owner)     # snout
    sc.add("sph", (), Hm @ Mt(0, 0.05, 1.5) @ Ms(0.2), (30, 26, 24), 0.9, owner=owner)                 # nose
    for sx in (-0.42, 0.42):
        sc.add("sph", (), Hm @ Mt(sx, 0.25, 0.76) @ Ms(0.14), (24, 20, 20), 0.95, owner=owner)            # eyes
        sc.add("box", (0.4, 1.0, 0.5, 0.18), Hm @ Mt(sx * 1.9, -0.05, -0.1) @ Mz(sx * 25), dk, 0.5, owner=owner)  # ears
    sc.add("cyl", (0.16, 0.2, 1.4, 8), M @ Mt(0, 0.6, -1.9) @ Mz(tail) @ Mx(-60) @ Mt(0, 0.6, 0), col, 0.55, owner=owner)
    sc.add("cyl", (0.95, 0.95, 0.25, 16), M @ Mt(0, 2.75, 0.0) @ Mx(-15), (214, 48, 60), 0.6, owner=owner)  # collar


def P_balloon(sc, M, owner="env", col=(232, 52, 64), r=2.0, squash=1.0):
    """Latex balloon (V2): pear shape, tied neck + knot, two glossy highlights. Centre at M, knot below."""
    c = np.array(col, float)
    dk = tuple(np.clip(c * 0.78, 0, 255))
    sy = r * 1.12 * squash
    S = M @ Ms(1.0 / max(squash, 0.6) ** 0.35, 1.0, 1.0 / max(squash, 0.6) ** 0.35)
    sc.add("sph", (), S @ Ms(r, sy, r), col, 0.97, owner=owner)
    sc.add("sph", (), S @ Mt(0, -sy * 0.45, 0) @ Ms(r * 0.72, sy * 0.62, r * 0.72), col, 0.97, owner=owner)   # pear bottom
    sc.add("cyl", (0.1, 0.34, 0.5, 12), S @ Mt(0, -sy * 1.02 - 0.12, 0), dk, 0.85, owner=owner)                  # tied neck
    sc.add("tube", (0.2, 0.08, 0.16, 0.0, 2 * math.pi, 12), S @ Mt(0, -sy * 1.02 - 0.42, 0), dk, 0.85, owner=owner)  # knot ring
    sc.add("sph", (), S @ Mt(-r * 0.42, sy * 0.5, r * 0.62) @ Ms(r * 0.16, r * 0.26, r * 0.08), (255, 246, 246), 1.0, owner=owner,
           shadow=False)
    sc.add("sph", (), S @ Mt(-r * 0.18, sy * 0.78, r * 0.5) @ Ms(r * 0.07, r * 0.09, r * 0.05), (255, 255, 255), 1.0, owner=owner,
           shadow=False)
    return (S @ np.array([0, -sy * 1.02 - 0.5, 0, 1.0]))[:3]


def P_leash(sc, hand, collar, owner="env", col=(40, 90, 200), sag=0.4):
    """Dog leash: strap from the kid's fist to a collar ring around the balloon's neck, with a hand loop."""
    P_string(sc, hand, collar, owner, col=col, r=0.11, sag=sag, n=8)
    sc.add("tube", (0.42, 0.28, 0.2, 0.0, 2 * math.pi, 12), Mt(*np.asarray(hand, float)) @ Mx(90), col, 0.6, owner=owner)
    sc.add("tube", (0.46, 0.3, 0.28, 0.0, 2 * math.pi, 14), Mt(*np.asarray(collar, float)), col, 0.6, owner=owner)
    sc.add("sph", (), Mt(*np.asarray(collar, float)) @ Mt(0.4, -0.15, 0) @ Ms(0.16), (220, 200, 90), 0.95, owner=owner)   # tag


def P_string(sc, a, b, owner="env", col=(245, 245, 245), r=0.05, sag=0.0, n=6):
    """Thin string from a to b (optional sag)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    pts = [a + (b - a) * (i / n) + np.array([0, -sag * 4 * (i / n) * (1 - i / n), 0]) for i in range(n + 1)]
    for p0, p1 in zip(pts[:-1], pts[1:]):
        d = p1 - p0
        L = np.linalg.norm(d)
        if L < 1e-4:
            continue
        y = d / L
        x = np.cross(y, [0, 0, 1.0]) if abs(y[2]) < 0.9 else np.cross(y, [1.0, 0, 0])
        x /= np.linalg.norm(x)
        z = np.cross(x, y)
        R = np.eye(4); R[:3, 0], R[:3, 1], R[:3, 2], R[:3, 3] = x, y, z, (p0 + p1) / 2
        sc.add("cyl", (r, r, L, 6), R, col, 0.5, owner=owner, shadow=False)


def P_cake(sc, M, owner="env", candles=True, flame=1.0, t=0.0):
    """Round birthday cake on a plate (origin = plate bottom centre)."""
    sc.add("cyl", (1.9, 1.7, 0.16, 24), M @ Mt(0, 0.08, 0), (248, 248, 246), 0.85, owner=owner)
    sc.add("cyl", (1.45, 1.45, 1.1, 24), M @ Mt(0, 0.71, 0), (120, 70, 46), 0.55, owner=owner)
    sc.add("cyl", (1.5, 1.5, 0.3, 24), M @ Mt(0, 1.35, 0), CREAM, 0.7, owner=owner)
    for i in range(10):
        a = i * 36
        sc.add("sph", (), M @ My(a) @ Mt(1.35, 1.52, 0) @ Ms(0.2), (250, 246, 240), 0.7, owner=owner)
    sc.add("sph", (), M @ Mt(0, 1.55, 0) @ Ms(0.32, 0.25, 0.32), (210, 30, 40), 0.9, owner=owner)
    if candles:
        for i, c in enumerate(((60, 140, 230), (240, 200, 40), (90, 190, 90), (230, 90, 170))):
            Mc = M @ My(45 + i * 90) @ Mt(0.8, 1.5, 0)
            sc.add("cyl", (0.09, 0.09, 0.9, 8), Mc @ Mt(0, 0.45, 0), c, 0.7, owner=owner)
            if flame > 0.05:
                fl = 1 + 0.15 * math.sin(t * 31 + i * 1.7)
                sc.add("sph", (), Mc @ Mt(0, 1.08, 0) @ Ms(0.13 * flame, 0.26 * flame * fl, 0.13 * flame), (255, 214, 90), 1.0,
                       owner=owner, shadow=False, mat=MAT_GLASS)
                sc.add("sph", (), Mc @ Mt(0, 1.02, 0) @ Ms(0.07 * flame, 0.13 * flame, 0.07 * flame), (255, 250, 220), 1.0, owner=owner,
                       shadow=False, mat=MAT_GLASS)


def P_present(sc, M, owner="env", length=6.0, col=(46, 120, 214), tape=3):
    """Long thin present (rod-shaped package) along local z, centre at M."""
    sc.add("box", (0.7, 0.7, length, 0.12), M, col, 0.6, owner=owner)
    for i in range(tape):
        z = (i - (tape - 1) / 2) * length / (tape + 0.5)
        sc.add("box", (0.76, 0.76, 0.22, 0.06), M @ Mt(0, 0, z), (250, 214, 60), 0.75, owner=owner)
    for sx in (-1, 1):
        sc.add("sph", (), M @ Mt(sx * 0.28, 0.5, 0) @ Ms(0.32, 0.18, 0.2), (250, 214, 60), 0.8, owner=owner)


def P_skyrod(sc, M, owner="env", line_to=None, length=7.0):
    """Telescopic fishing rod along local +y from the grip; returns the tip position."""
    sc.add("cyl", (0.2, 0.2, 1.4, 10), M @ Mt(0, 0.7, 0), (40, 40, 44), 0.5, owner=owner)
    sc.add("cyl", (0.13, 0.06, length, 10), M @ Mt(0, 1.4 + length / 2, 0), (210, 200, 60), 0.8, owner=owner)
    sc.add("cyl", (0.42, 0.42, 0.3, 14), M @ Mt(0.35, 1.1, 0) @ Mz(90), (190, 190, 196), 0.9, owner=owner)
    tip = (M @ np.array([0, 1.4 + length, 0, 1.0]))[:3]
    if line_to is not None:
        P_string(sc, tip, line_to, owner, col=(240, 240, 240), r=0.03, n=2)
    return tip


def P_hat(sc, M, owner="env"):
    """Grandpa's old hat with a feather (origin = brim centre)."""
    brown = (92, 66, 48)
    sc.add("cyl", (1.9, 1.9, 0.16, 28), M, brown, 0.35, owner=owner, mat=MAT_MATTE)
    sc.add("cyl", (1.15, 1.25, 1.3, 24), M @ Mt(0, 0.7, 0), brown, 0.35, owner=owner, mat=MAT_MATTE)
    sc.add("cyl", (1.27, 1.27, 0.3, 24), M @ Mt(0, 0.28, 0), (40, 34, 30), 0.5, owner=owner)
    sc.add("sph", (), M @ Mt(0.95, 1.05, 0.5) @ Mz(-30) @ Ms(0.16, 1.1, 0.06), (210, 50, 40), 0.6, owner=owner, mat=MAT_MATTE)


def P_mug(sc, M, owner="env", text=True):
    m = sc.add("cyl", (0.75, 0.75, 1.5, 22), M @ Mt(0, 0.75, 0), (250, 250, 248), 0.85, owner=owner)
    sc.add("tube", (0.5, 0.32, 0.24, math.radians(-90), math.radians(90), 10), M @ Mt(0.75, 0.75, 0) @ Mx(90), (250, 250, 248), 0.85, owner=owner)
    sc.add("cyl", (0.68, 0.68, 0.05, 22), M @ Mt(0, 1.5, 0), (120, 70, 46), 0.6, owner=owner)
    if text:
        px = 0.032
        w = SE.text_width("GRANDMA", px)
        org = (M @ np.array([-w / 2, 0.62, 0.765, 1.0]))[:3]
        SE.print_text(sc, m, org, M[:3, 0], M[:3, 1], "GRANDMA", px, (214, 48, 60))


def P_card(sc, M, owner="env"):
    c = sc.add("box", (1.4, 1.0, 0.06, 0.02), M, (250, 236, 200), 0.4, owner=owner, mat=MAT_MATTE)
    sc.add("box", (0.06, 1.0, 0.08, 0.01), M, (214, 48, 60), 0.4, owner=owner, mat=MAT_MATTE)
    sc.add("sph", (), M @ Mt(-0.4, 0.05, 0.05) @ Ms(0.2, 0.2, 0.03), (214, 48, 60), 0.5, owner=owner)


def P_jbox(sc, M, owner="env", lid=0.0):
    sc.add("box", (1.0, 0.6, 0.8, 0.1), M @ Mt(0, 0.3, 0), (40, 70, 140), 0.85, owner=owner)
    sc.add("box", (1.04, 0.2, 0.84, 0.08), M @ Mt(0, 0.6, -0.42) @ Mx(-lid) @ Mt(0, 0.1, 0.42), (40, 70, 140), 0.85, owner=owner)


def P_necklace(sc, M, owner="env", r=1.05):
    for i in range(14):
        a = math.radians(180 + i * (180 / 13))
        sc.add("sph", (), M @ Mt(r * math.cos(a), 0.35 * r * math.sin(a), 0.0) @ Ms(0.12), (240, 240, 250), 1.0, owner=owner)
    sc.add("sph", (), M @ Mt(0, -0.48 * r, 0.05) @ Ms(0.22, 0.26, 0.1), (60, 140, 230), 1.0, owner=owner)


def P_hedgehog(sc, M, owner="env"):
    sc.add("sph", (), M @ Mt(0, 0.55, 0) @ Ms(1.0, 0.65, 1.25), (110, 78, 52), 0.3, owner=owner, mat=MAT_MATTE)
    sc.add("sph", (), M @ Mt(0, 0.45, 1.15) @ Ms(0.45, 0.38, 0.5), (210, 180, 140), 0.4, owner=owner, mat=MAT_MATTE)
    sc.add("sph", (), M @ Mt(0, 0.45, 1.62) @ Ms(0.1), (24, 20, 20), 0.9, owner=owner)
    for sx in (-0.22, 0.22):
        sc.add("sph", (), M @ Mt(sx, 0.62, 1.38) @ Ms(0.07), (16, 14, 14), 1.0, owner=owner)
    rng = np.random.default_rng(5)
    for i in range(46):
        th, ph = rng.uniform(0.15, 1.25), rng.uniform(-math.pi * 0.85, math.pi * 0.85)
        n = np.array([math.sin(th) * math.sin(ph), math.cos(th), math.sin(th) * math.cos(ph) - 0.25])
        base = np.array([n[0] * 0.95, 0.55 + n[1] * 0.6, n[2] * 1.15])
        y = n / np.linalg.norm(n)
        x = np.cross(y, [0, 0, 1.0]) if abs(y[2]) < 0.9 else np.cross(y, [1.0, 0, 0]); x /= np.linalg.norm(x)
        z = np.cross(x, y)
        R = np.eye(4); R[:3, 0], R[:3, 1], R[:3, 2], R[:3, 3] = x, y, z, base + y * 0.25
        sc.add("cyl", (0.09, 0.0, 0.55, 6), M @ R, (70, 50, 36), 0.4, owner=owner, mat=MAT_MATTE, shadow=False)


def P_sofa(sc, M, owner="env", col=(46, 120, 160)):
    sc.add("box", (7.0, 1.6, 3.0, 0.4), M @ Mt(0, 1.6, 0), col, 0.4, owner=owner, mat=MAT_MATTE)
    sc.add("box", (7.0, 3.0, 0.9, 0.4), M @ Mt(0, 2.8, -1.1), col, 0.4, owner=owner, mat=MAT_MATTE)
    for sx in (-1, 1):
        sc.add("box", (0.9, 2.2, 3.0, 0.4), M @ Mt(sx * 3.5, 2.2, 0), col, 0.4, owner=owner, mat=MAT_MATTE)
    for sx in (-1, 1):
        for sz in (-1, 1):
            sc.add("cyl", (0.25, 0.2, 0.8, 8), M @ Mt(sx * 3.0, 0.4, sz * 1.1), (92, 66, 48), 0.5, owner=owner)


def P_cart(sc, M, owner="env"):
    g = (200, 204, 210)
    for (sx, sy, sz, x, y, z) in ((3.6, 0.15, 2.4, 0, 1.6, 0), (3.6, 2.2, 0.15, 0, 2.7, 1.2), (3.6, 2.2, 0.15, 0, 2.7, -1.2),
                                 (0.15, 2.2, 2.4, 1.8, 2.7, 0), (0.15, 2.2, 2.4, -1.8, 2.7, 0)):
        sc.add("box", (sx, sy, sz, 0.05), M @ Mt(x, y, z), g, 0.9, owner=owner)
    sc.add("cyl", (0.1, 0.1, 2.8, 8), M @ Mt(-2.3, 3.6, 0) @ Mx(90), (214, 48, 60), 0.7, owner=owner)
    for sx in (-1.4, 1.4):
        for sz in (-1.0, 1.0):
            sc.add("cyl", (0.35, 0.35, 0.25, 12), M @ Mt(sx, 0.35, sz) @ Mx(90), (40, 40, 44), 0.6, owner=owner)


def P_ladder(sc, M, owner="env", h=10.0):
    wd = (176, 124, 78)
    for sx in (-1, 1):
        sc.add("box", (0.3, h, 0.3, 0.06), M @ Mt(sx * 1.0, h / 2, 0), wd, 0.5, owner=owner)
    for i in range(int(h / 1.4)):
        sc.add("box", (2.0, 0.22, 0.26, 0.05), M @ Mt(0, 1.0 + i * 1.4, 0), wd, 0.5, owner=owner)


def P_net(sc, x0, x1, z0, z1, y, sag=1.2, col=(236, 236, 230), step=1.6, owner="env"):
    """Ceiling net: string grid that sags in the middle (catches everything that 'falls')."""
    def yy(x, z):
        u = (x - x0) / (x1 - x0); v = (z - z0) / (z1 - z0)
        return y - sag * 16 * u * (1 - u) * v * (1 - v)
    nx = int((x1 - x0) / step); nz = int((z1 - z0) / step)
    for i in range(nx + 1):
        x = x0 + i * (x1 - x0) / nx
        pts = [(x, yy(x, z0 + k * (z1 - z0) / 8), z0 + k * (z1 - z0) / 8) for k in range(9)]
        for a, b in zip(pts[:-1], pts[1:]):
            P_string(sc, a, b, owner, col=col, r=0.06, n=1)
    for j in range(nz + 1):
        z = z0 + j * (z1 - z0) / nz
        pts = [(x0 + k * (x1 - x0) / 8, yy(x0 + k * (x1 - x0) / 8, z), z) for k in range(9)]
        for a, b in zip(pts[:-1], pts[1:]):
            P_string(sc, a, b, owner, col=col, r=0.06, n=1)
    return yy


def P_cloud(sc, M, owner="env", s=1.0, seed=0, col=(250, 250, 252)):
    rng = np.random.default_rng(seed)
    for i in range(9):
        dx, dy, dz = rng.uniform(-4, 4), rng.uniform(-0.6, 1.6), rng.uniform(-2, 2)
        r = rng.uniform(1.8, 3.2)
        sc.add("sph", (), M @ Ms(s) @ Mt(dx, dy, dz) @ Ms(r, r * 0.8, r), col, 0.2, owner=owner, mat=MAT_MATTE, shadow=False)


def P_heart_cloud(sc, M, owner="env", col=(255, 236, 226)):
    """Grandma's cloud: a soft heart-shaped cluster (readable silhouette at dusk)."""
    for (dx, dy, r) in ((-2.4, 1.6, 2.4), (2.4, 1.6, 2.4), (-3.4, 0.2, 1.8), (3.4, 0.2, 1.8), (0, 0.0, 2.2), (-1.8, -1.6, 1.8),
                        (1.8, -1.6, 1.8), (0, -2.8, 1.6), (-0.8, -4.0, 1.0), (0.8, -4.0, 1.0), (0, -5.0, 0.7)):
        sc.add("sph", (), M @ Mt(dx, dy, 0) @ Ms(r, r, r * 0.8), col, 0.2, owner=owner, mat=MAT_MATTE, shadow=False)


def P_biplane(sc, M, owner="plane", prop=0.0):
    red, cream = (200, 40, 44), (246, 236, 214)
    sc.add("cyl", (1.2, 0.5, 9.0, 18), M @ Mx(90), red, 0.7, owner=owner)                          # fuselage along z
    sc.add("cyl", (1.25, 1.2, 1.2, 18), M @ Mt(0, 0, 4.9) @ Mx(90), (60, 60, 66), 0.7, owner=owner)
    for y in (-1.0, 2.2):
        sc.add("box", (16.0, 0.3, 2.6, 0.12), M @ Mt(0, y, 2.2), cream, 0.6, owner=owner)
    for sx in (-5.5, 5.5):
        for dz in (1.4, 3.0):
            sc.add("cyl", (0.1, 0.1, 3.2, 6), M @ Mt(sx, 0.6, dz), (90, 70, 50), 0.5, owner=owner)
    sc.add("box", (5.0, 0.25, 1.6, 0.1), M @ Mt(0, 0.3, -4.2), cream, 0.6, owner=owner)
    sc.add("box", (0.25, 2.2, 1.6, 0.1), M @ Mt(0, 1.3, -4.2), red, 0.6, owner=owner)
    Pm = M @ Mt(0, 0, 5.6) @ Mz(prop)
    for a in (0, 90):
        sc.add("box", (0.35, 4.6, 0.12, 0.06), Pm @ Mz(a), (60, 44, 30), 0.5, owner=owner, shadow=False)
    for sx in (-1.6, 1.6):
        sc.add("cyl", (0.6, 0.6, 0.3, 14), M @ Mt(sx, -2.6, 2.6) @ Mz(90), (30, 30, 32), 0.6, owner=owner)
        sc.add("cyl", (0.08, 0.08, 1.8, 6), M @ Mt(sx * 0.7, -1.7, 2.6) @ Mz(-sx * 14), (90, 70, 50), 0.5, owner=owner)


def P_calendar(sc, M, owner="env"):
    pg = sc.add("box", (6.0, 7.0, 0.12, 0.04), M, (250, 250, 246), 0.3, owner=owner, mat=MAT_MATTE)
    sc.add("box", (6.0, 1.6, 0.16, 0.04), M @ Mt(0, 2.7, 0), (214, 48, 60), 0.4, owner=owner, mat=MAT_MATTE)
    for i in range(6):
        for j in range(3):
            sc.add("box", (0.6, 0.5, 0.14, 0.02), M @ Mt(-2.2 + i * 0.88, 1.2 - j * 0.75, 0), (220, 220, 214), 0.3, owner=owner, mat=MAT_MATTE)
    # the circled day
    for k in range(16):
        a = k * 2 * math.pi / 16
        sc.add("sph", (), M @ Mt(0.44 + 0.5 * math.cos(a), -0.3 + 0.4 * math.sin(a), 0.1) @ Ms(0.09), (214, 48, 60), 0.4, owner=owner)
    px = 0.105
    for txt, y in (("GRANDMA", -1.75), ("80!", -3.15)):
        w = SE.text_width(txt, px)
        org = (M @ np.array([-w / 2, y, 0.07, 1.0]))[:3]
        SE.print_text(sc, pg, org, M[:3, 0], M[:3, 1], txt, px, (214, 48, 60))


# ================================================================ skies and lights
L_DAY = SE.L_OUT
L_IN = SE.L_IN
L_DUSK = Light(key=(-0.8, 0.22, -0.5), key_col=(1.0, 0.62, 0.38), key_i=2.3, fill=(0.6, 0.4, 0.7), fill_col=(0.55, 0.5, 0.9), fill_i=0.45,
               rim=(0.5, 0.3, -0.8), rim_col=(1.0, 0.6, 0.4), rim_i=1.1, sky=(0.5, 0.4, 0.62), ground=(0.3, 0.22, 0.2), amb_i=0.62,
               env_top=(0.45, 0.4, 0.7), env_hor=(0.95, 0.6, 0.45), env_bot=(0.2, 0.16, 0.16), exposure=0.74, shadow_extent=40)
L_RAIN = Light(key=(-0.3, 0.85, 0.4), key_col=(0.85, 0.9, 1.0), key_i=1.4, fill=(0.6, 0.4, 0.6), fill_col=(0.8, 0.85, 0.95), fill_i=0.6,
               rim=(0.5, 0.5, -0.7), rim_col=(0.9, 0.95, 1.0), rim_i=0.6, sky=(0.55, 0.6, 0.68), ground=(0.3, 0.3, 0.32), amb_i=1.0,
               env_top=(0.6, 0.65, 0.72), env_hor=(0.7, 0.74, 0.8), env_bot=(0.25, 0.26, 0.28), exposure=0.78, fog=(0.7, 0.74, 0.8),
               fog_k=0.004, shadow_extent=40)
L_FLASH = Light(key=(-0.4, 0.75, 0.5), key_col=(1.0, 0.86, 0.66), key_i=2.6, fill=(0.75, 0.25, 0.55), fill_col=(1.0, 0.85, 0.7), fill_i=0.4,
                exposure=0.74, fog_k=0.0015, shadow_extent=46)
L_HIGH = Light(key=(-0.5, 0.7, 0.5), key_col=(1.0, 0.96, 0.88), key_i=2.8, fill=(0.6, -0.3, 0.6), fill_col=(1.0, 1.0, 1.0), fill_i=0.6,
               exposure=0.72, shadow_extent=60)


def _grad_sky(top, hor, low, sun=None, sun_col=(0.7, 0.6, 0.45)):
    top, hor, low = np.array(top), np.array(hor), np.array(low)

    def f(cam, freeze=0.0):
        w, h = core.W // 6, core.H // 6
        yy, xx = np.mgrid[0:h, 0:w]
        rx, ry = (xx + 0.5) * 6 - core.W / 2, -((yy + 0.5) * 6 - core.H / 2)
        d = np.stack([rx / cam.fpx, ry / cam.fpx, np.ones_like(rx)], -1) @ cam.M
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        y = d[..., 1:2]
        c = np.where(y > 0, hor + (top - hor) * np.clip(y * 1.6, 0, 1) ** 0.7, hor + (low - hor) * np.clip(-y * 3, 0, 1))
        if sun is not None:
            s = np.array(sun, float); s /= np.linalg.norm(s)
            c = c + np.clip(d @ s, 0, 1)[..., None] ** 60 * np.array(sun_col)
        import cv2
        return cv2.resize(c.astype(np.float32), (core.W, core.H), interpolation=cv2.INTER_CUBIC)
    return f


SKY_DAY = staticmethod(sets3.sky_outdoor)
SKY_DUSK = staticmethod(_grad_sky((0.22, 0.2, 0.5), (1.0, 0.58, 0.36), (0.5, 0.36, 0.4), sun=(-0.8, 0.12, -0.6), sun_col=(1.0, 0.6, 0.3)))
SKY_RAIN = staticmethod(_grad_sky((0.42, 0.46, 0.54), (0.66, 0.7, 0.76), (0.5, 0.52, 0.56)))
SKY_HIGH = staticmethod(_grad_sky((0.08, 0.3, 0.85), (0.6, 0.78, 1.0), (0.85, 0.9, 1.0), sun=(-0.5, 0.6, 0.5)))
SKY_IN = staticmethod(sets3.sky_indoor((0.5, 0.45, 0.4)))


# ================================================================ V9 director shot base
class DShot(Shot):
    """Shot whose camera is the V9 director (framing from real posed meshes, 15 deg, 70 %, obstacle avoidance, damped moves).
    Subclasses define: cast(t) -> [(fig, pose)], plan(t, parts) -> director plan dict (or fixed=(pos, tgt)), optional props()."""
    name = "X"
    dur = 3.0
    light = L_DAY
    sky = SKY_DAY
    colored = ()
    look_ahead = 0.5

    def __init__(self):
        self._dir = None

    def cast(self, t):
        return []

    def actors(self, t):
        return self.cast(t)

    @lru_cache(maxsize=None)
    def parts(self, t):
        return {f.name: (CD.figure_parts(f, p), p) for f, p in self.actors(t)}   # V10: frame the posed actors

    def plan(self, t, parts):
        raise NotImplementedError

    def _plan(self, t):
        return self.plan(t, self.parts(round(t, 6)))

    def director(self):
        if self._dir is None:
            env = core.env_scene(self.set_name, self.build_set)
            self.boxes = CD.env_boxes(env)
            self._dir = CD.Director([(0.0, self.dur + 1e-4, self._plan)], self.boxes, fps=FPS, look_ahead=self.look_ahead)
        return self._dir

    def camera(self, t):
        return self.director().camera(t)


def fig_plan(parts, names, yaw, az=CD.ANGLE, elev=CD.ELEV, fill=CD.FILL, fov=CD.FOV, tau=0.35, height=None, dy=0.0,
             fit_width=None, extra=None, close=False):
    """Director plan that frames the named figures (whole body, or head+shoulders with close=True)."""
    P, los = [], []
    for n in names:
        fp = parts[n][0]
        if close:
            P.append(np.vstack([fp["hair"], fp["head"]]) if len(fp["hair"]) else fp["head"])
        else:
            P.append(fp["all"])
        los += [fp["head_c"], fp["hand_c"][0], fp["hand_c"][1]]
        if len(fp["feet"]) and not close:
            f = fp["feet"].mean(0)
            los.append(f)
            for u in (0.3, 0.55, 0.8):
                los.append(f + (fp["head_c"] - f) * u)
    if extra is not None:
        P.append(np.asarray(extra, float).reshape(-1, 3))
    P = np.vstack(P)
    lo, hi = P.min(0), P.max(0)
    c = (lo + hi) / 2 + np.array([0, dy, 0])
    return dict(points=P, center=tuple(c), yaw=yaw, az=az, elev=elev, fill=fill, fov=fov, tau=tau,
                height=height or float(hi[1] - lo[1]), fit_width=fit_width, los=np.array(los))


def fixed(pos, tgt, fov=36.0, P=None):
    P = np.zeros((1, 3)) if P is None else P
    return dict(points=P, center=tuple(tgt), yaw=0.0, fixed=(pos, tgt), fov=fov, los=P[:1])


# ---------------------------------------------------------------- scene assembly with actor info for props
def _dshot_scene(self, t):
    env = core.env_scene(self.set_name, self.build_set)
    sc = r3d2.Scene()
    sc.static_count = len(env.prims)
    sc.prims, sc.decals, sc.texq = list(env.prims), list(env.decals), list(env.texq)
    info = {}
    for fig, p in self.actors(t):
        info[fig.name] = (mfig.build(sc, fig, p), p)
    self.info = info
    self.props(sc, t)
    return sc, info


DShot.scene = _dshot_scene


def rise(u, a=5.0, vmax=8.0):
    """'Falling' upward: accelerate, then terminal speed."""
    if u <= 0:
        return 0.0
    tu = vmax / a
    return 0.5 * a * u * u if u < tu else 0.5 * a * tu * tu + vmax * (u - tu)


def P_rod(sc, a, b, owner="env", col=(60, 60, 66), r=0.12):
    P_string(sc, a, b, owner, col=col, r=r, n=1)


def P_spoon(sc, M, owner="env"):
    sc.add("cyl", (0.08, 0.08, 1.6, 6), M @ Mt(0, 0, 0.6) @ Mx(90), (200, 200, 206), 0.9, owner=owner)
    sc.add("sph", (), M @ Mt(0, 0.05, 1.5) @ Ms(0.28, 0.1, 0.36), (200, 200, 206), 0.9, owner=owner)


def P_cup_umbrella(sc, feet, hand, owner="env", col=(40, 120, 214), r=2.6):
    """Umbrella held upside down at the shoes: canopy cups the feet, handle up to the hand."""
    fx, fy, fz = feet
    sc.add("cyl", (r, 0.2, 2.0, 8), Mt(fx, fy + 1.1, fz), col, 0.55, owner=owner)          # 8 panels read as an umbrella
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        sc.add("sph", (), Mt(fx + r * math.cos(a), fy + 2.1, fz + r * math.sin(a)) @ Ms(0.12), (60, 60, 66), 0.6, owner=owner)
    sc.add("cyl", (0.16, 0.16, 0.1, 8), Mt(fx, fy + 0.12, fz), (60, 60, 66), 0.6, owner=owner)
    P_rod(sc, (fx + 0.9, fy + 0.4, fz + 0.4), hand, owner)


def caption_title(img, text, t, t0, size=92, y=None):
    """Title lines ('|' separates lines), pop-in scale, the episode's caption font."""
    a = clamp01((t - t0) / 0.25)
    if a <= 0:
        return img
    s = int(size * (0.85 + 0.15 * ease(a)))
    y0 = y or core.H * 0.2
    return core.text_layer(img, [dict(text=ln, x=core.W / 2, y=y0 + i * s * 1.15, size=s, stroke_w=max(4, s // 12), font=core.FONT_CAPTION)
                                 for i, ln in enumerate(text.split("|"))])


# ================================================================ V2 (feedback round): tableware, lively extras, cloud sky, airplane, tear
STEEL, STEEL_D = (206, 210, 218), (120, 126, 138)


def P_plate2(sc, M, owner="env", rim=(46, 110, 190)):
    """Dinner plate: white well + coloured rim band (reads clearly on the red runner)."""
    sc.add("cyl", (1.5, 1.2, 0.2, 32), M @ Mt(0, 0.1, 0), (250, 250, 248), 0.85, owner=owner)
    sc.add("tube", (1.5, 1.22, 0.06, 0.0, 2 * math.pi, 32), M @ Mt(0, 0.22, 0), rim, 0.8, owner=owner, shadow=False)
    sc.add("cyl", (0.95, 0.95, 0.03, 28), M @ Mt(0, 0.21, 0), (238, 238, 236), 0.7, owner=owner, shadow=False)


def P_fork(sc, M, owner="env"):
    """Fork lying on the table along local +z (tines towards +z). Minifig scale, high-contrast steel."""
    sc.add("box", (0.26, 0.09, 1.5, 0.04), M @ Mt(0, 0.06, -0.55), STEEL, 0.95, owner=owner)
    sc.add("box", (0.4, 0.09, 0.32, 0.04), M @ Mt(0, 0.06, 0.32), STEEL, 0.95, owner=owner)
    for tx in (-0.15, -0.05, 0.05, 0.15):
        sc.add("box", (0.06, 0.08, 0.6, 0.02), M @ Mt(tx, 0.06, 0.74), STEEL, 0.95, owner=owner)
    sc.add("box", (0.28, 0.11, 0.55, 0.05), M @ Mt(0, 0.07, -1.05), STEEL_D, 0.8, owner=owner)


def P_knife(sc, M, owner="env"):
    """Table knife along local +z: dark handle, bright blade with a rounded tip."""
    sc.add("box", (0.3, 0.16, 1.1, 0.07), M @ Mt(0, 0.08, -0.75), (60, 44, 34), 0.6, owner=owner)
    for rx in (-0.2, 0.2):
        sc.add("sph", (), M @ Mt(0, 0.17, -0.75 + rx * 2) @ Ms(0.05), (220, 200, 120), 0.9, owner=owner, shadow=False)
    sc.add("box", (0.34, 0.06, 1.3, 0.03), M @ Mt(0.03, 0.04, 0.45), STEEL, 0.97, owner=owner)
    sc.add("cyl", (0.17, 0.17, 0.06, 14), M @ Mt(0.03, 0.04, 1.1), STEEL, 0.97, owner=owner)


def P_spoon2(sc, M, owner="env"):
    sc.add("box", (0.2, 0.08, 1.5, 0.04), M @ Mt(0, 0.05, -0.5), STEEL, 0.95, owner=owner)
    sc.add("sph", (), M @ Mt(0, 0.08, 0.6) @ Ms(0.3, 0.08, 0.42), STEEL, 0.97, owner=owner)


def P_mug2(sc, M, owner="env", col=(46, 110, 190), fill=(110, 64, 40)):
    """Coloured mug with handle and a drink inside."""
    sc.add("cyl", (0.55, 0.55, 1.15, 20), M @ Mt(0, 0.58, 0), col, 0.9, owner=owner)
    sc.add("tube", (0.55, 0.47, 0.08, 0.0, 2 * math.pi, 20), M @ Mt(0, 1.17, 0), (250, 250, 248), 0.9, owner=owner, shadow=False)
    sc.add("cyl", (0.48, 0.48, 0.04, 18), M @ Mt(0, 1.02, 0), fill, 0.7, owner=owner, shadow=False)
    sc.add("tube", (0.42, 0.26, 0.2, math.radians(-90), math.radians(90), 10), M @ Mt(0.55, 0.6, 0) @ Mx(90), col, 0.9, owner=owner)


def P_glass(sc, M, owner="env", juice=(250, 170, 40)):
    sc.add("cyl", (0.5, 0.42, 1.3, 18), M @ Mt(0, 0.65, 0), (210, 230, 244), 0.97, owner=owner, mat=MAT_GLASS)
    sc.add("cyl", (0.44, 0.4, 0.85, 18), M @ Mt(0, 0.45, 0), juice, 0.8, owner=owner)


def P_jug(sc, M, owner="env", col=(250, 250, 246), juice=(250, 150, 40)):
    sc.add("cyl", (0.75, 0.62, 1.9, 22), M @ Mt(0, 0.95, 0), col, 0.9, owner=owner)
    sc.add("cyl", (0.7, 0.58, 1.1, 22), M @ Mt(0, 0.6, 0.02), juice, 0.85, owner=owner, shadow=False)
    sc.add("tube", (0.55, 0.36, 0.22, math.radians(-90), math.radians(90), 10), M @ Mt(0.7, 1.05, 0) @ Mx(90), col, 0.9, owner=owner)
    sc.add("box", (0.4, 0.2, 0.3, 0.08), M @ Mt(-0.8, 1.85, 0) @ Mz(20), col, 0.9, owner=owner)                  # spout


def table_setting(sc):
    """Readable table setting for the EP002 kitchen (replaces EP001's plain plates / cups / jug).
    Kept on the back half of the table: the front half and Dad's corner belong to per-shot props
    (S03 cereal bowl, S04 soup, S12B present, S19 cake plate)."""
    top = SE.TABLE["top"] + 0.05
    P_plate2(sc, Mt(0.0, top, -1.7), rim=(46, 110, 190))
    P_fork(sc, Mt(-1.7, top, -1.7))
    P_knife(sc, Mt(1.7, top, -1.7))
    P_spoon2(sc, Mt(2.15, top, -1.7))
    P_jug(sc, Mt(-2.75, top, -2.4) @ My(-120))
    P_mug2(sc, Mt(2.85, top, -2.45) @ My(100), col=(250, 196, 40))


# ---------------------------------------------------------------- lively extras (V2: side characters were too stiff)
def _hold(t, seed, period, amp=1.0):
    """Look-around noise: holds a value, then moves smoothly to the next one (like real glances)."""
    k = math.floor(t / period)
    f = t / period - k

    def val(i):
        return ((math.sin(i * 12.9898 + seed * 78.233) * 43758.5453) % 1.0) * 2 - 1
    a, b = val(k), val(k + 1)
    return amp * (a + (b - a) * smooth((f - 0.72) / 0.28))


def fig_seed(name):
    return sum((i + 1) * ord(ch) for i, ch in enumerate(name)) % 97


def lively(p, t, seed, amt=1.0):
    """Additive life for side characters: glances, nods, weight shifts, free-arm sway, wrist play."""
    p = dict(p)
    p["hy"] = p.get("hy", 0.0) + 16 * amt * _hold(t, seed, 1.7)
    p["hpitch"] = p.get("hpitch", 0.0) + amt * (4 * _hold(t, seed + 3, 2.1) + 1.6 * math.sin(t * 2.4 + seed))
    p["lean"] = p.get("lean", 0.0) + 1.4 * amt * math.sin(t * 1.7 + seed)
    p["roll"] = p.get("roll", 0.0) + 1.8 * amt * math.sin(t * 1.15 + seed * 1.3)
    if p.get("hold_r") is None:
        p["ra"] = p.get("ra", 0.0) + 7 * amt * math.sin(t * 1.9 + seed)
        p["rh"] = p.get("rh", 0.0) + 14 * amt * _hold(t, seed + 5, 2.3)
    if p.get("hold_l") is None:
        p["la"] = p.get("la", 0.0) + 7 * amt * math.sin(t * 1.6 + seed + 1.0)
        p["lh"] = p.get("lh", 0.0) + 14 * amt * _hold(t, seed + 7, 2.6)
    return p


def _actors_lively(self, t):
    out = []
    for f, p in self.cast(t):
        p = dict(p)
        # V12: one coordinated life layer per character (motion.life + motion.PERSONAS) instead of independent head holds
        # and sine arm sway; Act poses bring their own (_life); authored prop contacts, locomotion and frozen poses stay
        # holding a prop: only head and eyes live (the hand stays on the prop); arms sway only when they hang free
        # (standing, not seated / kneeling, legs at rest, arm below 15 deg) - authored and resting arms stay put
        if not p.get("still") and not p.get("_gait") and not p.get("_life"):
            holds = bool(p.get("hold_r") or p.get("hold_l"))
            free = (not holds and not p.get("planted_knees") and not p.get("sit")
                    and abs(p.get("rl", 0)) + abs(p.get("ll", 0)) < 3)
            arms = tuple(a for a in ("ra", "la") if free and abs(p.get(a, 0)) < 15)
            M.life(p, t, M.persona_of(f), seed=fig_seed(f.name), amt=p.get("life", 1.0), breath=not p.get("_idle"),
                   arms=arms, body=not holds)
        out.append((f, p))
    return out


DShot.actors = _actors_lively


# ---------------------------------------------------------------- sky with real cumulus fields (V2: more clouds)
def _fbm(x, z, seed):
    from r3d2 import _vnoise
    v, a, f = 0.0, 0.5, 1.0
    for o in range(5):
        v = v + a * _vnoise(x * f, z * f, seed + o * 17)
        a *= 0.5
        f *= 2.03
    return v


def cloud_sky(base, cover=0.5, scale=1.6, tint=(1.0, 1.0, 1.0), shade=(0.68, 0.72, 0.82)):
    """Wraps a sky fn: adds a layer of procedural cumulus (fixed in world directions, lit from the sun side)."""
    import cv2

    def f(cam, freeze=0.0):
        img = base(cam, freeze)
        w, h = core.W // 4, core.H // 4
        yy, xx = np.mgrid[0:h, 0:w]
        rx, ry = (xx + 0.5) * 4 - core.W / 2, -((yy + 0.5) * 4 - core.H / 2)
        d = np.stack([rx / cam.fpx, ry / cam.fpx, np.ones_like(rx)], -1) @ cam.M
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        y = np.maximum(d[..., 1], 0.02)
        u, v = d[..., 0] / y * scale, d[..., 2] / y * scale
        n = _fbm(u, v, 3)
        n2 = _fbm(u - 0.18, v + 0.12, 3)                      # offset towards the sun: self-shadowing
        th = 1.0 - cover
        dens = np.clip((n - th * 0.62 - 0.2) / 0.16, 0, 1) * np.clip((d[..., 1] - 0.03) / 0.16, 0, 1)
        lit = np.clip(0.55 + 2.2 * (n - n2), 0, 1)
        col = np.array(shade)[None, None] + (np.array(tint)[None, None] * 1.08 - np.array(shade)[None, None]) * lit[..., None]
        dens = cv2.resize(dens.astype(np.float32), (core.W, core.H), interpolation=cv2.INTER_LINEAR)[..., None]
        col = cv2.resize(col.astype(np.float32), (core.W, core.H), interpolation=cv2.INTER_LINEAR)
        if freeze > 0:
            g = (col @ np.array([0.3, 0.59, 0.11]))[..., None]
            col = col * (1 - freeze) + g * freeze
        return img * (1 - 0.92 * dens) + col * 0.92 * dens
    return f


SKY_DAY = staticmethod(cloud_sky(sets3.sky_outdoor, cover=0.5))
SKY_HIGH = staticmethod(cloud_sky(SKY_HIGH.__func__, cover=0.42, scale=1.1))


# ---------------------------------------------------------------- the tear (V2: bullying close-up)
def P_tear(sc, Hm, t, t0, side=1, owner="tear"):
    """A tear wells up on the lower lid, then - this is a falls-up world - runs up over the eye and floats away."""
    u = t - t0
    if u <= 0:
        return
    ph = side * 0.36 / mfig.HEAD_R
    R = mfig.HEAD_R + 0.07
    loc = lambda yy, ex=0.0: (Hm @ np.array([R * math.sin(ph + ex), yy, R * math.cos(ph + ex), 1.0]))[:3]
    blue, hi = (110, 180, 250), (235, 248, 255)

    def drop(p, sx, sy, sz):
        sc.add("sph", (), Mt(*p) @ Ms(sx, sy, sz), blue, 1.0, owner=owner, shadow=False)
        sc.add("sph", (), Mt(*p) @ Mt(-0.3 * sx, 0.35 * sy, 0.6 * sz) @ Ms(0.3 * sx, 0.28 * sy, 0.3 * sz), hi, 1.0, owner=owner, shadow=False)
    if u < 0.8:                                               # welling up on the lower lid
        s = smooth(u / 0.8)
        drop(loc(-0.1), 0.1 + 0.1 * s, 0.08 + 0.09 * s, 0.07 + 0.07 * s)
        return
    v = u - 0.8
    if v < 0.7:                                               # runs over the eye towards the brow (upwards!)
        y = -0.1 + 1.0 * smooth(v / 0.7)
        drop(loc(y, 0.03 * v), 0.19, 0.25, 0.15)
        for k in range(3):                                    # wet trail
            yy = -0.1 + (y + 0.1) * k / 3
            sc.add("sph", (), Mt(*loc(yy)) @ Ms(0.07, 0.12, 0.04), blue, 1.0, owner=owner, shadow=False)
        return
    w = v - 0.7                                               # off the head, drifting up
    base = loc(0.9) + (Hm[:3, :3] @ np.array([0, 0, 1.0])) * 0.25
    pos = base + np.array([0.15 * math.sin(w * 3.0), 1.4 * w + 0.8 * w * w, 0.0])
    drop(pos, 0.19, 0.25, 0.19)


# ---------------------------------------------------------------- V2 airplane: scaled to the minifig, pilot sits IN the front cockpit
def P_airplane(sc, M, owner="plane", prop=0.0, t=0.0):
    """Vintage open-cockpit monoplane. Origin = the pilot's seat point (a seated minifig built at y=0 there has torso + head
    above the cockpit rim). Local +z = nose, +y = up, local -x = the side the camera sees (registration on it)."""
    red, cream, dark, steel = (196, 36, 44), (246, 238, 220), (40, 40, 46), (190, 194, 202)
    YC, RB = 1.2, 3.4                                     # fuselage axis height, body radius (rim at y = 4.6)
    A = lambda *a: sc.add(*a[:5], owner=owner, **(a[5] if len(a) > 5 else {}))

    def seg(z0, z1, r0, r1, col, g=0.8, y=YC):
        A("cyl", (r0, r1, abs(z1 - z0), 28), M @ Mt(0, y, (z0 + z1) / 2) @ Mx(90), col, g)
    # fuselage: tail cone, body, cowling, spinner
    seg(-17.0, -3.0, 0.9, RB, cream)
    seg(-3.0, 5.5, RB, RB, cream)
    seg(5.5, 9.0, RB, 3.0, red, 0.9)
    A("cyl", (3.05, 3.05, 0.35, 28), M @ Mt(0, YC, 9.0) @ Mx(90), dark, 0.7)
    A("cyl", (1.15, 0.12, 1.9, 20), M @ Mt(0, YC, 10.1) @ Mx(90), steel, 0.95)
    for k in range(9):                                     # radial engine cylinder heads peeking out of the cowling ring
        a = k * 2 * math.pi / 9
        A("cyl", (0.42, 0.42, 0.9, 10), M @ Mt(2.6 * math.cos(a), YC + 2.6 * math.sin(a), 8.9) @ Mx(90), (120, 120, 126), 0.8)
    # red cheat line along both sides + nose band
    for s in (-1, 1):
        A("box", (0.12, 0.9, 20.0, 0.05), M @ Mt(s * RB * 0.985, YC + 0.3, -4.5), red, 0.85)
        for k in range(3):                                 # exhaust stubs
            A("cyl", (0.2, 0.2, 1.1, 8), M @ Mt(s * 3.2, YC - 1.2, 6.6 - 0.9 * k) @ Mz(s * 70), (70, 66, 62), 0.6)
    # registration on the camera side
    pan = A("box", (0.06, 1.5, 6.4, 0.02), M @ Mt(-RB * 0.99, YC - 0.9, -7.5), cream, 0.8)
    px = 0.2
    w = SE.text_width("BW-80", px)
    o = (M @ np.array([-RB * 0.99 - 0.04, YC - 0.9 - 3.5 * px, -7.5 - w / 2, 1.0]))[:3]
    SE.print_text(sc, pan, o, M[:3, 2], M[:3, 1], "BW-80", px, (30, 40, 70))
    # cockpit: padded leather rim, dark well, small windscreen in front
    A("tube", (2.75, 2.25, 0.55, 0.0, 2 * math.pi, 28), M @ Mt(0, YC + RB + 0.05, 0.0) @ Ms(1.0, 1.0, 1.25), (92, 54, 34), 0.5)
    A("cyl", (2.3, 2.3, 0.06, 28), M @ Mt(0, YC + RB + 0.02, 0.0) @ Ms(1.0, 1.0, 1.25), (34, 26, 22), 0.3, dict(shadow=False))
    A("box", (3.2, 1.5, 0.08, 0.06), M @ Mt(0, YC + RB + 0.8, 3.7) @ Mx(-28), (200, 222, 240), 0.98, dict(mat=MAT_GLASS, shadow=False))
    A("box", (3.4, 0.16, 0.2, 0.05), M @ Mt(0, YC + RB + 0.15, 3.35), dark, 0.7)
    for s in (-1, 1):
        A("box", (0.14, 1.5, 0.2, 0.04), M @ Mt(s * 1.62, YC + RB + 0.8, 3.7) @ Mx(-28), dark, 0.7)
    A("box", (0.5, 0.5, 1.0, 0.1), M @ Mt(0, YC + RB + 0.2, -2.6), (92, 54, 34), 0.5)      # head rest fairing
    # low wing with tapered tips, ailerons, roundels, nav lights
    WY, WC = YC - 2.2, -0.5
    A("box", (30.0, 0.7, 6.0, 0.3), M @ Mt(0, WY, WC), red, 0.85)
    for s in (-1, 1):
        A("cyl", (3.0, 3.0, 0.7, 24), M @ Mt(s * 15.0, WY, WC) @ Ms(0.55, 1, 1), red, 0.85)
        A("box", (7.0, 0.08, 1.4, 0.02), M @ Mt(s * 9.5, WY + 0.36, WC - 2.2), (150, 26, 34), 0.8, dict(shadow=False))   # aileron
        for (r, c) in ((1.5, (250, 250, 248)), (1.05, (30, 70, 160)), (0.5, (250, 250, 248))):
            A("cyl", (r, r, 0.04, 24), M @ Mt(s * 10.5, WY + 0.37 + 0.01 * (1.5 - r), WC + 0.4), c, 0.6, dict(shadow=False))
        A("sph", (), M @ Mt(s * 16.6, WY, WC) @ Ms(0.28), (250, 40, 40) if s < 0 else (40, 230, 90), 1.0, dict(shadow=False))
        # landing gear: strut + spatted wheel
        A("box", (0.35, 3.2, 0.6, 0.12), M @ Mt(s * 4.2, WY - 1.9, WC + 1.4) @ Mz(s * 8), dark, 0.7)
        A("sph", (), M @ Mt(s * 4.45, WY - 3.6, WC + 1.4) @ Ms(0.75, 0.9, 1.6), red, 0.9)
        A("cyl", (0.75, 0.75, 0.45, 18), M @ Mt(s * 4.45, WY - 3.9, WC + 1.4) @ Mz(90), (30, 30, 32), 0.6)
    # tail: stabiliser, fin with rudder stripes, tail wheel
    A("box", (12.0, 0.4, 3.0, 0.15), M @ Mt(0, YC + 0.3, -15.4), red, 0.85)
    A("tbox", (4.6, 2.4, 4.6, 0.4, 0.1), M @ Mt(0, YC + 3.0, -15.6) @ My(90), cream, 0.85)
    for k in range(3):
        A("box", (0.46, 4.0 - 0.6 * k, 0.4, 0.03), M @ Mt(0, YC + 3.0 - 0.3 * k, -16.2 - 0.45 * k),
          (196, 36, 44) if k % 2 == 0 else (30, 70, 160), 0.8)
    A("cyl", (0.4, 0.4, 0.3, 12), M @ Mt(0, YC - 1.6, -15.5) @ Mz(90), (30, 30, 32), 0.6)
    # propeller: three blades turning (visible speed) + a soft blur disc
    P = M @ Mt(0, YC, 10.4) @ Mz(prop)
    for k in range(3):
        A("box", (0.55, 4.4, 0.16, 0.08), P @ Mz(k * 120) @ Mt(0, 2.4, 0) @ My(18), (96, 70, 46), 0.5, dict(shadow=False))
        A("box", (0.56, 0.5, 0.17, 0.06), P @ Mz(k * 120) @ Mt(0, 4.4, 0) @ My(18), (250, 210, 40), 0.6, dict(shadow=False))
    A("cyl", (4.7, 4.7, 0.04, 32), M @ Mt(0, YC, 10.55) @ Mx(90), (220, 224, 232), 0.9, dict(mat=MAT_GLASS, shadow=False))


def P_aviator(sc, Hm, Tm, t, owner="gear"):
    """Pilot gear: goggles pushed up on the forehead + a white scarf fluttering backwards (along local -z of the head)."""
    R = mfig.HEAD_R
    sc.add("tube", (R + 0.12, R + 0.02, 0.32, 0.0, 2 * math.pi, 30), Hm @ Mt(0, 0.62, 0), (70, 50, 36), 0.5, owner=owner)
    for sx in (-0.48, 0.48):
        G_ = Hm @ Mt(sx, 0.66, R + 0.12) @ Mx(90)
        sc.add("cyl", (0.36, 0.36, 0.3, 18), G_, (150, 120, 70), 0.85, owner=owner)
        sc.add("cyl", (0.27, 0.27, 0.32, 18), G_, (150, 200, 230), 0.98, owner=owner, mat=MAT_GLASS, shadow=False)
    sc.add("tube", (1.35, 0.95, 0.55, 0.0, 2 * math.pi, 24), Tm @ Mt(0, 1.55, 0), (250, 250, 248), 0.4, owner=owner, mat=MAT_MATTE)
    for k in range(4):                                         # scarf tail streaming back, fluttering
        w = math.sin(t * 13 - k * 1.1) * (0.15 + 0.12 * k)
        sc.add("box", (0.7, 0.18, 1.1, 0.08), Tm @ Mt(0.6 + w, 1.5 - 0.12 * k, -1.2 - 1.0 * k) @ My(10 * w) @ Mz(25 * w),
               (250, 250, 248), 0.4, owner=owner, mat=MAT_MATTE)


# ================================================================ attachment points (20.12.2026)
# Accessories sit on MEASURED surfaces of the figure as it is posed in this frame (hair, caps and hairdos included),
# never on fixed offsets from the head centre - that is what made backpacks cut through hair and hats float on caps.
def _owner_local(sc, owner, M):
    """All vertices of `owner`'s prims in the local frame of matrix M (4x4)."""
    P = [pr[3].reshape(-1, 3) for pr in sc.prims if pr[8] == owner]
    if not P:
        return np.zeros((0, 3))
    P = np.vstack(P)
    return (np.c_[P, np.ones(len(P))] @ np.linalg.inv(M).T)[:, :3]


def top_mount(sc, owner, Hm, ring=0.95):
    """Matrix for a hat whose base ring (radius `ring`) rests on the head/cap: the ring sits at the highest
    point of the figure inside the ring's footprint, so it neither floats nor sinks."""
    L = _owner_local(sc, owner, Hm)
    rr = np.hypot(L[:, 0], L[:, 2])
    band = L[(rr > 0.55 * ring) & (rr < ring) & (L[:, 1] > 0)]
    y = band[:, 1].max() if len(band) else 1.9
    return Hm @ Mt(0, y, 0)


def back_mount(sc, owner, Tm, depth, y0, y1, half_w=1.5, gap=0.12):
    """Matrix at the centre of a back-carried prop of full `depth`: its front face touches the furthest-back
    point of torso, hair or hood between local heights y0..y1 (torso frame), plus `gap`."""
    L = _owner_local(sc, owner, Tm)
    sel = L[(L[:, 1] > y0) & (L[:, 1] < y1) & (np.abs(L[:, 0]) < half_w)]
    zb = sel[:, 2].min() if len(sel) else -0.95
    return Tm @ Mt(0, 0.5 * (y0 + y1), zb - gap - 0.5 * depth)


# ================================================================ walk routing around furniture (20.12.2026)
def _seg_hits_rect(a, b, r, eps=1e-6):
    """True if segment a-b passes through the open rectangle r = (x0, z0, x1, z1)."""
    x0, z0, x1, z1 = r[0] + eps, r[1] + eps, r[2] - eps, r[3] - eps
    (ax, az), (bx, bz) = a, b
    t0, t1 = 0.0, 1.0
    for p, q in ((-(bx - ax), ax - x0), (bx - ax, x1 - ax), (-(bz - az), az - z0), (bz - az, z1 - az)):
        if abs(p) < 1e-12:
            if q < 0:
                return False
            continue
        u = q / p
        if p < 0:
            t0 = max(t0, u)
        else:
            t1 = min(t1, u)
        if t0 > t1:
            return False
    return t1 - t0 > 1e-6


def route(a, b, rects, margin=1.6):
    """Waypoints a..b that walk AROUND axis-aligned obstacles (x0, z0, x1, z1) inflated by the figure radius
    `margin` (feet, hands and carried props stay clear). Shortest detour via the rectangle's corners."""
    import itertools
    pts = [tuple(a), tuple(b)]
    for r in rects:
        R = (r[0] - margin, r[1] - margin, r[2] + margin, r[3] + margin)
        C = [(R[0], R[1]), (R[2], R[1]), (R[2], R[3]), (R[0], R[3])]
        out = [pts[0]]
        for p, q in zip(pts, pts[1:]):
            if not _seg_hits_rect(p, q, R):
                out.append(q)
                continue
            best = None
            for n in (1, 2):
                for cs in itertools.permutations(C, n):
                    path = [p, *cs, q]
                    if any(_seg_hits_rect(u, v, R) for u, v in zip(path, path[1:])):
                        continue
                    L = sum(math.dist(u, v) for u, v in zip(path, path[1:]))
                    if best is None or L < best[0]:
                        best = (L, list(cs))
            out += (best[1] if best else []) + [q]
        pts = out
    return pts


# ---------------------------------------------------------------- handovers: both hands meet, the prop never jumps
_ARM = {"r": ("ra", "rsplay", "rbend"), "l": ("la", "lsplay", "lbend")}
_LIM = ((-40.0, 175.0), (-35.0, 85.0), (0.0, 140.0))


def arm_val(fig, p, k):
    """An arm value as mfig.build reads it (splay default depends on the shoulder pitch, bend default 22)."""
    if k in p:
        return float(p[k])
    if k.endswith("splay"):
        a = p.get("ra" if k[0] == "r" else "la", 0.0)
        return float(fig.splay * (1.0 - 0.7 * min(1.0, max(0.0, a) / 80.0)))
    return 22.0 if k.endswith("bend") else 0.0


def reach_pose(fig, p, side, target, iters=16):
    """Numeric arm IK: (shoulder pitch, splay, elbow bend) so the hand reaches `target` (world). Returns the new values."""
    ks = _ARM[side]
    x = np.array([arm_val(fig, p, ks[0]), arm_val(fig, p, ks[1]), arm_val(fig, p, ks[2])], float)
    tgt = np.asarray(target, float)

    def hand(v):
        q = dict(p); q.update(zip(ks, v))
        return hand_pos(fig, q, side)
    for _ in range(iters):
        h = hand(x); e = tgt - h
        if np.linalg.norm(e) < 0.05:
            break
        J = np.zeros((3, 3))
        for i in range(3):
            d = np.zeros(3); d[i] = 2.0
            J[:, i] = (hand(x + d) - h) / 2.0
        dx = np.linalg.lstsq(J.T @ J + 1e-4 * np.eye(3), J.T @ e, rcond=None)[0]
        x = np.array([min(max(v, lo), hi) for v, (lo, hi) in zip(x + np.clip(dx, -25, 25), _LIM)])
    return dict(zip(ks, x))


def apply_handovers(shot, t, actors):
    """shot.handovers() -> [(t_switch, (giver, side), (receiver, side))]. Around t_switch both arms reach to one meeting
    point (midway between the two hands at t_switch), so the prop switches hands where they touch."""
    hos = shot.handovers()
    if not hos:
        return actors
    cache = shot.__dict__.setdefault("_ho_meet", {})
    figs = {f.name: (f, p) for f, p in actors}
    for ts, (g, gs), (r, rs) in hos:
        w = smooth01((t - (ts - 0.5)) / 0.38) * (1.0 - smooth01((t - (ts + 0.12)) / 0.6))
        if w <= 1e-3 or g not in figs or r not in figs:
            continue
        if ts not in cache:
            A = {f.name: (f, p) for f, p in shot._ho_raw(ts)}
            SH = {}
            for who, side in ((g, gs), (r, rs)):            # the meeting point: between the two shoulders, below the lower one
                f, p = A[who]
                o = mfig.build(r3d2.Scene(), f, dict(p, hold_r=None, hold_l=None))
                SH[who] = (o["Tm"] @ np.array([-1.5 if side == "r" else 1.5, 1.05, 0, 1.0]))[:3]
            m = (SH[g] + SH[r]) / 2
            m[1] = min(SH[g][1], SH[r][1]) - 0.9
            steps = {}
            for who, side in ((g, gs), (r, rs)):            # too far for an arm: that figure steps in (horizontal)
                f, p = A[who]
                sh = SH[who]
                v = np.array([m[0] - sh[0], 0.0, m[2] - sh[2]])
                L = float(np.linalg.norm(v)); reach = 2.2 * getattr(f, "scale", 1.0)
                steps[who] = v / L * max(0.0, L - reach) if L > 1e-6 else np.zeros(3)
            (fg_, pg_), (fr_, pr_) = A[g], A[r]                # never step INTO each other: roots keep >= 3.2 apart
            d0 = np.array([pr_["x"] - pg_["x"], 0.0, pr_["z"] - pg_["z"]])
            d1 = d0 + steps[r] - steps[g]
            dmin = getattr(shot, "handover_gap", 3.2) * 0.5 * (getattr(fg_, "scale", 1.0) + getattr(fr_, "scale", 1.0))
            n0, n1 = float(np.linalg.norm(d0)), float(np.linalg.norm(d1))
            if n1 < dmin and n0 > n1:
                k = max(0.0, (n0 - dmin) / (n0 - n1))
                steps = {kk: vv * k for kk, vv in steps.items()}
            cache[ts] = (m, steps)
        m, steps = cache[ts]
        wr = smooth01((t - (ts - 0.5)) / 0.38)
        for who, side in ((g, gs), (r, rs)):
            f, p = figs[who]
            st = steps[who] * w
            p["x"], p["z"] = p["x"] + st[0], p["z"] + st[2]
            want = math.degrees(math.atan2(m[0] - p["x"], m[2] - p["z"]))       # turn to the meeting point
            p["yaw"] = p["yaw"] + ((want - p["yaw"] + 180.0) % 360.0 - 180.0) * w * 0.85
            if np.linalg.norm(steps[who]) > 0.2:             # a small step while moving in / back
                lift = 0.35 * math.sin(math.pi * (wr if t < ts else 1.0 - w))
                p["rlift"] = p.get("rlift", 0.0) + max(0.0, lift)
            key = (ts, who)                                  # solved ONCE at the switch: per-frame solves flipped solutions
            if key not in cache:
                A2 = {f_.name: (f_, p_) for f_, p_ in shot._ho_raw(ts)}
                f2, p2 = A2[who]
                p2 = dict(p2); p2["x"], p2["z"] = p2["x"] + steps[who][0], p2["z"] + steps[who][2]
                p2["yaw"] = p2["yaw"] + ((math.degrees(math.atan2(m[0] - p2["x"], m[2] - p2["z"])) - p2["yaw"] + 180.0) % 360.0 - 180.0) * 0.85
                cache[key] = reach_pose(f2, p2, side, m, iters=24)
            sol = cache[key]
            base = {k: arm_val(f, p, k) for k in sol}       # missing keys = mfig's own defaults (no first-frame snap)
            for k, v in sol.items():
                p[k] = base[k] + (v - base[k]) * w
        if abs(t - ts) < 0.16:                              # what the arms can't close, the prop slides over (6 frames)
            (fg, pg), (fr, pr) = figs[g], figs[r]
            hg, hr = hand_pos(fg, pg, gs), hand_pos(fr, pr, rs)
            u = smooth01((t - (ts - 0.12)) / 0.24)
            tgt = hg + (hr - hg) * u
            for pp, side, hh in ((pg, gs, hg), (pr, rs, hr)):
                cb = pp.get("hold_" + side)
                if cb is not None:
                    d = tgt - hh
                    pp["hold_" + side] = (lambda cb_, d_: (lambda sc, Hd, owner: cb_(sc, Mt(*d_) @ Hd, owner)))(cb, d)
    return actors


def smooth01(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def _dshot_scene2(self, t):
    env = core.env_scene(self.set_name, self.build_set)
    sc = r3d2.Scene()
    sc.static_count = len(env.prims)
    sc.prims, sc.decals, sc.texq = list(env.prims), list(env.decals), list(env.texq)
    acts = list(self.actors(t))
    for _f, _p in acts:                                  # 20.12.: soles were EXACTLY on the floor plane (coplanar = flicker)
        if not _p.get("sit") and "y" in _p:
            _p["y"] = _p["y"] + 0.015
    if getattr(self, "handovers", None):
        acts = apply_handovers(self, t, acts)
    info = {}
    for fig, p in acts:
        info[fig.name] = (mfig.build(sc, fig, p), p)
    self.info = info
    self.props(sc, t)
    return sc, info


def _ho_raw(self, t):
    return list(self.actors(t))


DShot.scene = _dshot_scene2
DShot._ho_raw = _ho_raw
