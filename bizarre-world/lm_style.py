"""LM-STYLE LAYER for the EP001 minifig pipeline ("In this bizarre world" series reboot).

Drop-in extension of the existing rig (mfig.py / r3d2.py). Nothing in the locked rig is edited:
this module only *adds* on import.

  1. FACES  - 30 printed-face expressions modelled on the reference sheet (gritted teeth, heart eyes,
              X eyes, tongue-out, pout, wavy mouth, sweat drop, blush hatching, squint lines, tears).
              Implemented as overlay decals: the base face is drawn first, then the LM extras paint
              over it (decals are rasterised in order, later = on top).
  2. PRINTS - permanent face prints per character (freckles, stubble, eye bags, dimples, braces).
  3. CAST   - the new locked cast (CAST dict). Never change these after approval.
  4. TIMING - stop-motion helpers: on_twos()/on_threes() quantise the *animation* clock while the camera
              keeps running on ones (exactly what the film did: stepped characters, no motion blur).
  5. CAMERA - handheld(): deterministic micro-shake for a physical-camera feel, and SHOT_GRAMMAR, the
              lens/angle table used by the storyboard.

Usage (from the project root that holds mfig.py and r3d2.py):
    import lm_style            # patches mfig.face_decals + extends mfig.FACE
    from lm_style import CAST, on_twos
    p = pose(..., face="grit_nervous", t=on_twos(t))
"""
import math
import numpy as np

import mfig
import lm_hair  # noqa: F401  (moulded hair pieces, patches mfig.hair)

_C = mfig.C
INK = (28, 22, 20)
WHITE = (252, 252, 250)
TONGUE = (214, 86, 96)
BLUSH = (236, 92, 104)
SWEAT = (150, 205, 245)

# ============================================================ 1. expressions
# Base keys are the rig's continuous face parameters (eo, hap, ba, by, mc, mo, mw, sk, es, round, pup, wink, wob).
# LM keys (handled by the overlay):
#   eyes:   "hearts" | "x" | "squint" (>< ) | "white" (big white eyes with pinprick pupils)
#   mouth:  "grit" | "grit_wide" | "pout" | "wavy" | "tongue_side" | "tongue_out" | "lick" | "o_small" | "smirk_teeth"
#   lines:  1 -> expression dashes beside the eyes   sweat: 1   blush: 1   tear: 1
LM_FACE = {
    # --- gritted-teeth family (sheet, left column top)
    "grit_awkward":  dict(base="neutral", ba=-10, by=0.06, mouth="grit"),
    "grit_nervous":  dict(base="neutral", ba=-22, by=0.12, mouth="grit", sweat=1),
    "grit_gleeful":  dict(base="smile", eyes="squint", mouth="grit_wide", lines=1),
    "grit_disgust":  dict(base="serious", ba=10, mouth="grit", sk=0.5),
    "grit_angry":    dict(base="angry", ba=30, mouth="grit_wide"),
    "grit_scared":   dict(base="scared", mouth="grit", sweat=1),
    # --- open mouth family (sheet, right column top)
    "yay_lines":     dict(base="grin", lines=1),
    "shock_open":    dict(base="shock", lines=1),
    "worry_open":    dict(base="scared", mo=0.6, round=0.0),
    "yell":          dict(base="angry", mo=0.9, mc=-0.5, mw=0.46),
    "tiny_gasp":     dict(base="neutral", eo=1.2, ba=-18, by=0.15, mouth="o_small"),
    "horror_white":  dict(base="terror", eyes="white", mouth="grit", sweat=1),
    # --- laughs (sheet, left column bottom)
    "big_laugh":     dict(base="grin", mo=0.95, mw=0.52),
    "joy_lines":     dict(base="grin", mo=0.9, lines=1),
    "laugh_wink":    dict(base="laugh", wink=1.0, eyes=None),
    "cheeky_laugh":  dict(base="grin", ba=10, mo=0.85, sk=0.3),
    "mischief":      dict(base="villain", mo=0.75),
    "heart_eyes":    dict(base="grin", eyes="hearts", mo=0.7),
    "knocked_out":   dict(base="neutral", eyes="x", mouth="grit_wide", mc=0.4),
    # --- small mouths / tongue (sheet, right column bottom)
    "embarrassed":   dict(base="neutral", eyes="squint", mouth="pout", blush=1, lines=1),
    "unimpressed":   dict(base="serious", eo=0.6, mouth="wavy", lines=1),
    "skeptical":     dict(base="confused", mouth="wavy"),
    "lip_lick":      dict(base="smile", ba=8, mouth="lick"),
    "tongue_smirk":  dict(base="smug", ba=20, mouth="tongue_side"),
    "raspberry":     dict(base="smug", ba=20, eo=0.7, mouth="tongue_out"),
    "smirk_teeth":   dict(base="smug", ba=18, mouth="smirk_teeth"),
    # --- from the head-collection photo
    "sweat_worry":   dict(base="sad", ba=-26, sweat=1, mc=-0.6),
    "teary":         dict(base="sad", tear=1, mo=0.25),
    "braces_grin":   dict(base="grin", mouth="braces"),
    "dreamy":        dict(base="smile", eo=0.12, hap=0.0, ba=-6),
}

_LM_KEYS = ("eyes", "mouth", "lines", "sweat", "blush", "tear")


def _register():
    for name, spec in LM_FACE.items():
        d = dict(mfig.FACE[spec.get("base", "neutral")])
        for k, v in spec.items():
            if k == "base":
                continue
            if k in _LM_KEYS:
                d["lm_" + k] = v
            else:
                d[k] = v
        # hide rig eyes / mouth that the overlay replaces (sizes -> ~0, highlights suppressed)
        if spec.get("eyes") in ("hearts", "x", "squint", "white"):
            d.update(es=1e-4, round=1.0, pup=0.5, wink=0.0, hap=0.0, eo=1.0)
        if spec.get("mouth"):
            d.update(mo=0.0, mw=1e-4, sk=0.0 if spec.get("mouth") != "smirk_teeth" else 0.0)
        mfig.FACE[name] = d


# ============================================================ 2. overlay painter
_base_face_decals = mfig.face_decals


def _numeric_only(F):
    return {k: v for k, v in F.items() if not (isinstance(v, str) or v is None)}


def face_decals(sc, d, head, Hm, F, t=0.0, blink=0.0, look=(0.0, 0.0)):
    """Rig face first, then LM prints + expression overlay on top."""
    # face_params() lerps every key -> string keys would break blending, so LM keys are carried
    # numerically: they are looked up by name from whichever expression dominates the blend.
    _base_face_decals(sc, d, head, Hm, F, t, blink, look)
    R = mfig.HEAD_R + 0.014
    Rm, T0 = Hm[:3, :3], Hm[:3, 3]

    def W3(u, y):
        ph = u / mfig.HEAD_R
        return T0 + Rm @ np.array([R * math.sin(ph), y, R * math.cos(ph)])

    def poly(pts, col, gloss=0.55):
        sc.decal([W3(u, y) for u, y in pts], col, head, gloss)

    def ell(cx, cy, rx, ry, n=28):
        return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]

    def stroke(pts, w, col=INK):
        """Thick polyline as a chain of quads (printed line)."""
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / L * w / 2, dx / L * w / 2
            poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], col)

    ex, ey, my = 0.36, 0.16, -0.42
    skin = d.skin

    # ---------- permanent character prints (drawn under the expression extras)
    pr = getattr(d, "lm_prints", ())
    if "freckles" in pr:
        for sg in (-1, 1):
            for (fx, fy) in ((0.52, -0.1), (0.64, -0.04), (0.6, -0.18), (0.72, -0.13)):
                poly(ell(sg * fx, fy, 0.028, 0.028, 8), (196, 120, 48))
    if "stubble" in pr:
        rng = np.random.default_rng(7)
        for _ in range(70):
            a = rng.uniform(-0.85, 0.85)
            b = rng.uniform(-0.78, -0.2) - 0.25 * (abs(a) > 0.6)
            if abs(a) < 0.35 and b > -0.56:
                continue                      # keep the mouth readable
            poly(ell(a, b, 0.016, 0.016, 6), (120, 92, 60))
    if "bags" in pr:
        for sg in (-1, 1):
            stroke([(sg * ex - 0.13, ey - 0.27), (sg * ex, ey - 0.31), (sg * ex + 0.13, ey - 0.27)], 0.025, (176, 132, 40))
    if "dimples" in pr:
        for sg in (-1, 1):
            stroke([(sg * 0.6, my + 0.12), (sg * 0.64, my + 0.02)], 0.03, (176, 132, 40))
    if "scar" in pr:
        stroke([(0.5, ey + 0.38), (0.66, ey - 0.12)], 0.035, (190, 110, 60))
        for k in range(3):
            yy = ey + 0.28 - k * 0.16
            stroke([(0.52, yy - 0.04), (0.66, yy + 0.02)], 0.025, (190, 110, 60))

    eyes, mouth = F.get("lm_eyes"), F.get("lm_mouth")
    # ---------- eyes
    if eyes == "hearts":
        for sg in (-1, 1):
            cx = sg * ex
            ht = [(cx + 0.16 * (16 * math.sin(a) ** 3) / 16, ey - 0.02 + 0.16 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16)
                  for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
            poly(ht, (226, 36, 52), 0.8)
            poly(ell(cx - 0.06, ey + 0.06, 0.03, 0.03, 8), (255, 220, 220), 0.9)
    elif eyes == "x":
        for sg in (-1, 1):
            cx = sg * ex
            stroke([(cx - 0.13, ey - 0.13), (cx + 0.13, ey + 0.13)], 0.06)
            stroke([(cx - 0.13, ey + 0.13), (cx + 0.13, ey - 0.13)], 0.06)
    elif eyes == "squint":
        for sg in (-1, 1):
            cx = sg * ex
            # ">" on the left eye, "<" on the right eye (points toward the nose)
            stroke([(cx - sg * 0.12, ey + 0.11), (cx + sg * 0.1, ey), (cx - sg * 0.12, ey - 0.11)], 0.055)
    elif eyes == "white":
        for sg in (-1, 1):
            cx = sg * ex
            poly(ell(cx, ey, 0.23, 0.27, 32), INK)
            poly(ell(cx, ey, 0.19, 0.23, 32), WHITE, 0.75)
            poly(ell(cx + look[0] * 0.04, ey + look[1] * 0.04, 0.035, 0.035, 10), INK)
    # ---------- mouths
    if mouth in ("grit", "grit_wide", "braces", "smirk_teeth"):
        w = {"grit": 0.34, "grit_wide": 0.44, "braces": 0.44, "smirk_teeth": 0.32}[mouth]
        h = {"grit": 0.17, "grit_wide": 0.2, "braces": 0.18, "smirk_teeth": 0.14}[mouth]
        off = 0.12 if mouth == "smirk_teeth" else 0.0
        tilt = 0.08 if mouth == "smirk_teeth" else 0.0
        cy = my - 0.04
        smile = 0.05 if mouth in ("grit_wide", "braces") else 0.0

        def edge(x, top):
            yy = cy + (h / 2 if top else -h / 2) + smile * (x / w) ** 2 * (1 if top else 2) + tilt * x / w
            return (x + off, yy)
        xs = np.linspace(-w, w, 15)
        outer = [edge(x * 1.08, True) for x in xs * 1.0] + [edge(x * 1.08, False) for x in xs[::-1]]
        outer = [(x, y + (0.035 if i < 15 else -0.035)) for i, (x, y) in enumerate(outer)]
        poly(outer, INK)
        poly([edge(x, True) for x in xs] + [edge(x, False) for x in xs[::-1]], WHITE, 0.8)
        # tooth line + tooth gaps
        stroke([(x + off, cy + 1.5 * smile * (x / w) ** 2 + tilt * x / w) for x in np.linspace(-w, w, 9)], 0.025)
        if mouth == "braces":
            stroke([(x, cy + 0.04 + 1.5 * smile * (x / w) ** 2) for x in np.linspace(-w * 0.9, w * 0.9, 9)], 0.03, (150, 156, 168))
            for x in np.linspace(-w * 0.8, w * 0.8, 6):
                poly(ell(x, cy + 0.04 + 1.5 * smile * (x / w) ** 2, 0.03, 0.03, 8), (190, 196, 206), 0.9)
        else:
            for x in np.linspace(-w * 0.66, w * 0.66, 5):
                stroke([(x + off, cy + h / 2 + smile * (x / w) ** 2 + tilt * x / w), (x + off, cy - h / 2 + 2 * smile * (x / w) ** 2 + tilt * x / w)], 0.02)
    elif mouth == "pout":
        stroke([(0.05, my + 0.08), (-0.06, my + 0.02), (0.05, my - 0.04), (-0.06, my - 0.1), (0.05, my - 0.16)], 0.04)
    elif mouth == "wavy":
        stroke([(x, my - 0.03 + 0.04 * math.sin(x * 14)) for x in np.linspace(-0.3, 0.3, 14)], 0.05)
    elif mouth == "o_small":
        poly(ell(0, my - 0.04, 0.09, 0.11, 18), (70, 22, 24))
    elif mouth in ("tongue_side", "tongue_out", "lick"):
        if mouth == "tongue_out":
            xs = np.linspace(-0.3, 0.3, 12)
            stroke([(x, my + 0.02 * (x / 0.3) ** 2) for x in xs], 0.05)
            poly([(-0.12, my - 0.01)] + [(0.13 * math.cos(a), my - 0.03 + 0.2 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 12)] + [(0.12, my - 0.01)], TONGUE)
            stroke([(0.0, my - 0.05), (0.0, my - 0.16)], 0.02, (170, 50, 62))
        elif mouth == "lick":
            stroke([(x, my + 0.05 * ((x / 0.32) ** 2) - 0.03) for x in np.linspace(-0.32, 0.32, 14)], 0.05)
            poly([(0.12 + 0.1 * math.cos(a), my - 0.02 + 0.11 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], TONGUE)
        else:   # cheeky smirk, tongue poking out of the corner (sheet bottom right)
            stroke([(x, my - 0.06 + 0.12 * ((x + 0.3) / 0.6) ** 2) for x in np.linspace(-0.3, 0.3, 14)], 0.05)
            poly([(0.12, my - 0.02), (0.26, my + 0.0)] + [(0.2 + 0.1 * math.cos(a), my - 0.12 + 0.1 * math.sin(a)) for a in np.linspace(0.3, -math.pi - 0.6, 12)], TONGUE)
    # ---------- extras
    if F.get("lm_lines", 0) > 0.5:
        for sg in (-1, 1):
            for k, dy in enumerate((0.09, 0.0, -0.09)):
                x0 = sg * (ex + 0.27)
                stroke([(x0, ey + dy), (x0 + sg * 0.11, ey + dy * 1.4)], 0.028)
    if F.get("lm_blush", 0) > 0.5:
        for sg in (-1, 1):
            poly(ell(sg * 0.58, my + 0.16, 0.15, 0.09, 16), BLUSH, 0.4)
            for k in range(3):
                x0 = sg * 0.5 + k * 0.07
                stroke([(x0, my + 0.1), (x0 + 0.05, my + 0.22)], 0.018, (190, 50, 70))
    if F.get("lm_sweat", 0) > 0.5:
        sx, sy = 0.7, ey + 0.32
        drop = [(sx + 0.075 * math.cos(a), sy - 0.06 + 0.085 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 12)] + [(sx, sy + 0.16)]
        poly([(x, y) for x, y in drop], (60, 110, 160))
        poly([(sx + 0.8 * (x - sx), sy + 0.8 * (y - sy) - 0.005) for x, y in drop], SWEAT, 0.95)
    if F.get("lm_tear", 0) > 0.5:
        for sg in (-1, 1):
            poly([(sg * ex + sg * 0.05, ey - 0.18), (sg * ex + sg * 0.11, ey - 0.18), (sg * ex + sg * 0.1, ey - 0.46), (sg * ex + sg * 0.06, ey - 0.46)], SWEAT, 0.95)


def _blend_safe_face_params(a, b=None, w=0.0):
    """face_params that tolerates string-valued LM keys: they snap at w = 0.5 (printed faces swap, like a
    real head being changed between stop-motion frames - this is the LM look, not a bug)."""
    pa = dict(mfig.FACE["neutral"]); pa.update(mfig.FACE[a])
    if b is None or w <= 0:
        return pa
    pb = dict(mfig.FACE["neutral"]); pb.update(mfig.FACE[b])
    w = mfig.ease(min(1.0, max(0.0, float(w))))
    out = {}
    for k in set(pa) | set(pb):
        va, vb = pa.get(k, 0.0), pb.get(k, 0.0)
        if isinstance(va, (str, type(None))) or isinstance(vb, (str, type(None))):
            out[k] = vb if w >= 0.5 else va
        else:
            out[k] = mfig.lerp(va, vb, w)
    return out


# ============================================================ 3. cast (locked after approval)
def _fig(*a, prints=(), **kw):
    f = mfig.Fig(*a, **kw)
    f.lm_prints = tuple(prints)
    return f


CAST = {
    # narrator, 11: mustard hoodie, messy brown hair, freckles. Silhouette: wavy hair + hood.
    "tiko": _fig("tiko", _C("#F2A20C"), _C("#2D4C8C"), "lm_tousled", _C("#6B3A1E"), brows=_C("#4A2410"),
                 hood=True, torso_print=("hoodie",), hips=_C("#2D4C8C"), feet=_C("#2D4C8C"), splay=20.0, prints=("freckles",)),
    # the time-stopper: teal cardigan, white bun, round glasses, eye bags. Silhouette: bun + skirt.
    "grandma": _fig("grandma", _C("#1E8C8A"), _C("#3A3F58"), "lm_updo", _C("#E6E6EC"), brows=_C("#A0A0AA"), skirt=_C("#2E6E73"),
                    torso_print=("cardigan",), face_extra=("glasses", "wrinkles"), feet=_C("#5A3A24"), prints=("bags",)),
    # dad: tired office worker, stubble, shirt + tie. Silhouette: flat hair, square.
    "dad": _fig("dad", _C("#E9E4D8"), _C("#2F3644"), "lm_swept", _C("#3B2416"), brows=_C("#2E1C12"), torso_print=("shirt_tie",),
                feet=_C("#2A2A2E"), prints=("stubble", "bags")),
    # sister, 6: short legs, pigtails, braces. Silhouette: pigtails + short legs.
    "sister": _fig("sister", _C("#C7354F"), _C("#F2F0EA"), "lm_bob", _C("#1E1A18"), brows=_C("#2B1D14"), short=True,
                   torso_print=("star",), face_extra=("cheeks", "lashes"), feet=_C("#C7354F"), prints=("dimples",)),
    # recurring antagonist pool (same rig, own prints)
    "bully": _fig("bully", _C("#3B3F48"), _C("#4E5B72"), "capback", _C("#1A1A1E"), brows=_C("#1A1A1E"), torso_print=("jacket",),
                  arms=_C("#3B3F48"), feet=(30, 30, 32), prints=("scar",)),
}


# ============================================================ 4. stop-motion timing
FPS = 30


def stepped(t, step=2, fps=FPS):
    """Quantise an animation clock to holds of `step` frames (2 = on twos, 3/4 = fast action like the film)."""
    f = math.floor(t * fps + 1e-6)
    return (f - f % step) / fps


def on_twos(t):
    return stepped(t, 2)


def on_threes(t):
    return stepped(t, 3)


# ============================================================ 5. camera
def handheld(t, amp=0.06, seed=0):
    """Deterministic, low-frequency camera wobble (world units) - physical camera on a table, never random per frame."""
    s = seed * 1.7
    return np.array([amp * (math.sin(t * 1.3 + s) + 0.4 * math.sin(t * 3.7 + 2 * s)),
                     amp * 0.6 * (math.sin(t * 1.9 + 0.5 + s) + 0.3 * math.sin(t * 4.3 + s)),
                     0.0])


# lens/angle grammar distilled from the film + the two TikTok references (see PLAN.md, section 3)
SHOT_GRAMMAR = {
    "macro_eye":    dict(fov=14, height="eye", ap=0.9, use="reaction, the face is the punchline"),
    "hero_low":     dict(fov=32, height="ankle", ap=0.5, use="power moment, the clap"),
    "pov":          dict(fov=60, height="eye", ap=0.3, use="what the narrator sees, hands in frame"),
    "ots":          dict(fov=28, height="shoulder", ap=0.6, use="dialogue / confrontation"),
    "top_down":     dict(fov=40, height="overhead", ap=0.2, use="reveal, geography, 'everyone frozen'"),
    "dolly_in":     dict(fov=24, height="eye", ap=0.6, use="build tension 0.8-1.5 s before a twist"),
    "whip_pan":     dict(fov=35, height="eye", ap=0.4, use="transition between beats (3-4 frames)"),
    "wide_tiny":    dict(fov=50, height="eye", ap=0.1, use="establish, figure < 25 % of frame height"),
}


_register()
mfig.face_decals = face_decals
mfig.face_params = _blend_safe_face_params
