"""Brick-toy minifigure rig: authentic proportions (stud pitch 2.0, brick 2.4), stiff legs on a hip axle,
shoulder-pitch arms, C-clip hands, cylinder head with a continuously morphable printed face."""
import math
import copy
import hairpieces
import numpy as np
from r3d2 import Mx, My, Mz, Mt, Ms, MAT_PLASTIC, MAT_HAIR, MAT_MATTE

YEL = (247, 200, 38)
LEG_L = 2.5           # hip axle -> sole (legs+hips = 3.2 = 12.8 mm)
HIP_TOP = 3.2
SHORT_TOP = 1.6


def C(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lerp(a, b, u):
    return a + (b - a) * u


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ================================================================ characters
class Fig:
    def __init__(self, name, top, legs, hair="tiko", hair_c=(96, 44, 22), skin=YEL, brows=(70, 34, 18), arms=None, hips=None, feet=None,
                 sole=None, short=False, skirt=None, torso_print=(), face_extra=(), hat=None, scale=1.0, hood=False, mouth_c=(70, 22, 24), splay=7.0, leg_print=False, badge=False):
        self.name, self.top, self.legs, self.hair, self.hair_c, self.skin, self.brows = name, top, legs, hair, hair_c, skin, brows
        self.arms = arms or top
        self.hips = hips or legs
        self.feet = feet or legs
        self.sole = sole
        self.short, self.skirt, self.torso_print, self.face_extra, self.hat, self.scale, self.hood = short, skirt, torso_print, face_extra, hat, scale, hood
        self.mouth_c = mouth_c
        self.splay, self.leg_print, self.badge = splay, leg_print, badge


TIKO = Fig("tiko", C("#D11F26"), C("#2A2B30"), "capsimple", C("#3A1D0E"), brows=C("#4A2410"), feet=C("#D11F26"), sole=(246, 246, 246), hood=True,
           torso_print=("hoodie",), hips=C("#202126"), splay=28.0)   # V8: backwards cap over wavy hair, arms clear of the torso
GRANDMA = Fig("grandma", C("#8A5CC8"), C("#5A3F86"), "bun", C("#D9D9E0"), brows=C("#9A9AA4"), skirt=C("#6A4A9E"), torso_print=("cardigan",),
              face_extra=("glasses", "wrinkles"), feet=C("#5A3A24"))
DAD = Fig("dad", C("#1F9E91"), C("#C8B184"), "flat", C("#2E1C12"), brows=C("#2E1C12"), torso_print=("shirt_tie",), face_extra=("mustache",), feet=C("#4A3424"))
SISTER = Fig("sister", C("#FF77B3"), C("#7B4FD6"), "pigtails", C("#F2C34E"), brows=C("#C89A30"), short=True, torso_print=("star",),
             face_extra=("cheeks", "lashes"), feet=(250, 250, 250))
TIKO_WAVY = copy.copy(TIKO)
TIKO_WAVY.hair = "wavy"
TIKO_WAVY.splay = 20.0     # arms stand clearly away from the torso
TIKO_AFRO = copy.copy(TIKO)
TIKO_AFRO.hair = "afro"
TIKO_AFRO.splay = 20.0
MILA = Fig("mila", C("#326D83"), C("#364053"), "loose_waves", C("#673827"),
           brows=C("#573224"), torso_print=("tee",), face_extra=("lashes",), feet=C("#513C36"))   # V9 test: Mila (hairpieces.loose_waves)
WORKER = Fig("worker", C("#E8610F"), C("#E8610F"), "swept", C("#4E2713"), brows=YEL, arms=C("#1457B8"), feet=C("#E8610F"),
             torso_print=("worker",), hips=C("#E8610F"), splay=20.0, leg_print=True, badge=True)
BULLY = Fig("bully", C("#26272D"), C("#4E5B72"), "capback", C("#1A1A1E"), brows=C("#1A1A1E"), torso_print=("jacket",), arms=C("#26272D"), feet=(30, 30, 32), scale=1.0)
ROBBER = Fig("robber", (238, 238, 238), C("#1E1E22"), "beanie", C("#1E1E22"), brows=C("#1E1E22"), torso_print=("stripes",), arms=C("#1E1E22"), face_extra=("mask",), feet=(24, 24, 26))
COP = Fig("cop", C("#22356E"), C("#18264F"), "police", C("#18264F"), brows=C("#3A2414"), torso_print=("police",), face_extra=("mustache",), feet=(22, 22, 24))
# bank teller in the bank's green blazer, ginger hair: never confusable with the black-and-white robber (also in grey)
TELLER = Fig("teller", C("#2F8A5B"), C("#2F3036"), "long", C("#C8642C"), brows=C("#8A4418"), torso_print=("vest",), arms=C("#2F8A5B"), face_extra=("lashes",))

TOPS = ["#F4A261", "#2A9D8F", "#E9C46A", "#90BE6D", "#577590", "#F94144", "#43AA8B", "#B5838D", "#6D597A", "#FFB703", "#219EBC", "#8D99AE"]
LEGS = ["#3A5BA0", "#2B2D42", "#6C584C", "#495057", "#1D3557", "#7F5539"]
HAIRS = [("flat", "#2B1D14"), ("flat", "#5A3A22"), ("long", "#F4C95D"), ("long", "#2B1D14"), ("capback", "#1D3557"), ("beanie", "#2A9D8F"), ("bun", "#5A3A22"), ("flat", "#B22222")]


def extra(i):
    r = np.random.default_rng(300 + i)
    h = HAIRS[r.integers(len(HAIRS))]
    return Fig(f"extra{i}", C(TOPS[r.integers(len(TOPS))]), C(LEGS[r.integers(len(LEGS))]), h[0], C(h[1]), brows=C(h[1]) if h[1] != "#F4C95D" else C("#B08A30"),
               torso_print=(("plain",) if r.random() < 0.5 else ("tee",)), face_extra=(("lashes",) if h[0] in ("long", "bun") else ()))


# ================================================================ face (continuous parameters)
FACE = {
    "neutral": dict(eo=1.0, hap=0.0, ba=0.0, by=0.0, mc=0.15, mo=0.0, mw=0.36, sk=0.0, es=1.0, pup=1.0),
    "smile": dict(eo=1.0, hap=0.0, ba=0.0, by=0.03, mc=0.75, mo=0.0, mw=0.42, sk=0.0, es=1.0),
    "grin": dict(eo=1.0, hap=0.0, ba=-6, by=0.08, mc=0.9, mo=0.55, mw=0.48, sk=0.0, es=1.0),
    "laugh": dict(eo=0.0, hap=1.0, ba=-8, by=0.12, mc=1.0, mo=0.85, mw=0.5, sk=0.0, es=1.0),
    "smug": dict(eo=0.55, hap=0.0, ba=12, by=-0.02, mc=0.6, mo=0.0, mw=0.38, sk=0.7, es=1.0),
    "wink": dict(eo=1.0, hap=0.0, ba=4, by=0.05, mc=0.8, mo=0.15, mw=0.42, sk=0.4, es=1.0, wink=1.0),
    "shock": dict(eo=1.35, hap=0.0, ba=-24, by=0.22, mc=-0.1, mo=1.0, mw=0.3, sk=0.0, es=1.25, round=1.0),
    "angry": dict(eo=0.85, hap=0.0, ba=26, by=-0.08, mc=-0.6, mo=0.35, mw=0.42, sk=0.0, es=0.95),
    "scared": dict(eo=1.3, hap=0.0, ba=-28, by=0.2, mc=-0.7, mo=0.3, mw=0.38, sk=0.0, es=1.15, wob=1.0),
    "serious": dict(eo=0.8, hap=0.0, ba=16, by=-0.06, mc=-0.1, mo=0.0, mw=0.34, sk=0.0, es=1.0),
    "sad": dict(eo=0.9, hap=0.0, ba=-20, by=0.08, mc=-0.8, mo=0.0, mw=0.36, sk=0.0, es=1.0),
    "confused": dict(eo=1.0, hap=0.0, ba=0.0, by=0.06, mc=-0.2, mo=0.0, mw=0.34, sk=-0.6, es=1.0, asym=1.0),
    "chew": dict(eo=0.75, hap=0.0, ba=-4, by=0.04, mc=0.5, mo=0.25, mw=0.34, sk=0.0, es=1.0, chew=1.0),
    "determined": dict(eo=0.75, hap=0.0, ba=22, by=-0.06, mc=0.2, mo=0.0, mw=0.36, sk=0.3, es=1.0),
    # anime-villain grin: heavy lids, steep brows, wide toothy grin pulled to one side
    "villain": dict(eo=0.5, hap=0.0, ba=30, by=-0.05, mc=1.0, mo=0.5, mw=0.56, sk=0.3, es=1.08),
    # wide-eyed gasp (Tiko, frozen when time stops)
    "gasp": dict(eo=1.4, hap=0.0, ba=-26, by=0.24, mc=-0.2, mo=0.9, mw=0.28, sk=0.0, es=1.3, round=1.0),
    # frozen terror: white eyes with pinprick pupils, wobbly grimace
    "terror": dict(eo=1.35, hap=0.0, ba=-30, by=0.24, mc=-0.75, mo=0.35, mw=0.4, sk=0.0, es=1.3, round=1.0, pup=0.55, wob=1.0),
}


def face_params(a, b=None, w=0.0):
    """Resolve a face pose, easing expression changes to avoid mechanical crossfades."""
    pa = dict(FACE["neutral"]); pa.update(FACE[a])
    if b is None or w <= 0:
        return pa
    pb = dict(FACE["neutral"]); pb.update(FACE[b])
    # Smoothstep preserves the authored timing endpoints while making brows,
    # eyelids and mouth arrive together more naturally than a linear blend.
    w = ease(min(1.0, max(0.0, float(w))))
    out = {}
    for k in set(pa) | set(pb):
        out[k] = lerp(pa.get(k, 0.0), pb.get(k, 0.0), w)
    return out


HEAD_R = 1.22


def _blink_envelope(t, name):
    """Deterministic, character-staggered natural blink; frozen scene clocks stay frozen."""
    # Stable per-character phase (do not use Python's randomized hash()).
    seed = sum((i + 1) * ord(ch) for i, ch in enumerate(name))
    period = 3.65 + (seed % 9) * 0.19
    phase_offset = (seed % 31) / 31.0 * period
    phase = (float(t) + phase_offset) % period

    def pulse(x, centre, width):
        q = abs(x - centre) / width
        if q >= 1.0:
            return 0.0
        # Smooth close/open curve; peak closure at the centre.
        return 0.5 * (1.0 + math.cos(math.pi * q))

    # A short blink, with an occasional softer second blink.
    primary = pulse(phase, 0.075, 0.075)
    secondary = pulse(phase, 0.31, 0.055) * (0.32 if seed % 4 == 0 else 0.0)
    return max(primary, secondary)


def face_decals(sc, d, head, Hm, F, t=0.0, blink=0.0, look=(0.0, 0.0), acting=None):
    R = HEAD_R + 0.012
    Rm, T0 = Hm[:3, :3], Hm[:3, 3]

    def W3(u, y):
        ph = u / HEAD_R
        return T0 + Rm @ np.array([R * math.sin(ph), y, R * math.cos(ph)])

    def poly(pts, col, gloss=0.55):
        sc.decal([W3(u, y) for u, y in pts], col, head, gloss)

    def ell(cx, cy, rx, ry, n=36, a0=0.0, a1=2 * math.pi):
        return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(a0, a1, n, endpoint=(a1 - a0 < 6.2))]

    INK = (28, 22, 20)
    ex, ey = 0.36, 0.16
    lx, ly = look
    # Tiny deterministic eye saccades make otherwise-held expressions feel alive.
    # They are deliberately subtle and disappear as soon as a shot supplies an
    # explicit gaze target. Frozen scene clocks keep them frozen too.
    if acting is None and abs(lx) < 1e-9 and abs(ly) < 1e-9:
        phase = (sum(ord(ch) for ch in d.name) % 17) * 0.37
        lx += 0.34 * math.sin(t * 1.65 + phase) + 0.12 * math.sin(t * 3.1 + phase * 0.7)
        ly += 0.18 * math.sin(t * 1.17 + phase * 1.3)
    # Natural blinks are evaluated from the scene clock. A frozen actor receives a
    # frozen clock, so the time-stop effect remains perfectly still.
    if acting is None:
        blink = max(float(blink), _blink_envelope(t, d.name))
    eo = F["eo"] * (1 - blink)
    for sg in (-1, 1):
        cx = sg * ex
        w_ = F.get("wink", 0.0)
        eo_s = eo * (1 - w_) if sg < 0 else eo
        hap = F["hap"]
        es = F["es"]
        if "lashes" in d.face_extra and eo_s > 0.2 and hap < 0.5:
            poly([(cx + sg * 0.1 * es, ey + 0.2 * es), (cx + sg * 0.26 * es, ey + 0.3 * es), (cx + sg * 0.2 * es, ey + 0.16 * es)], INK)
        if hap > 0.5 or eo_s < 0.16:
            # closed / happy arc
            k = 1 if hap > 0.5 else -0.3
            arc = [(cx + 0.17 * math.cos(a), ey - 0.02 + k * 0.12 * math.sin(a)) for a in np.linspace(math.pi, 0, 10)]
            poly(arc + [(p[0], p[1] - 0.075) for p in arc[::-1]], INK)
        else:
            rx, ry = 0.135 * es, 0.205 * es * min(1.25, eo_s)
            if F.get("round", 0) > 0.5:
                poly(ell(cx, ey, rx * 1.55, ry * 1.25), (250, 250, 250), 0.7)
                pu = F.get("pup", 1.0)
                poly(ell(cx + lx * 0.04, ey + ly * 0.04, rx * 0.7 * pu, ry * 0.62 * pu), INK, 0.7)
                if pu > 0.6:
                    poly(ell(cx + lx * 0.04 + 0.04, ey + ly * 0.04 + 0.06, 0.035, 0.045, 8), (255, 255, 255), 0.8)
            else:
                poly(ell(cx + lx * 0.05, ey + ly * 0.04, rx, ry), INK, 0.75)
                poly(ell(cx + lx * 0.05 + 0.045, ey + ly * 0.04 + ry * 0.42, 0.042, 0.05, 8), (255, 255, 255), 0.85)
                if eo_s < 0.75:  # heavy lid
                    top = ey + ry * (1.0 - 1.0)
                    lid = ey + ry * (2 * eo_s - 0.5)
                    poly([(cx - rx - 0.03, ey + ry + 0.06), (cx + rx + 0.03, ey + ry + 0.06), (cx + rx + 0.03, lid), (cx - rx - 0.03, lid)], d.skin, 0.5)
                    poly([(cx - rx - 0.02, lid + 0.02), (cx + rx + 0.02, lid + 0.02), (cx + rx + 0.02, lid - 0.035), (cx - rx - 0.02, lid - 0.035)], INK)
        # brow
        # ba > 0: inner ends DOWN (angry / determined / smug), ba < 0: inner ends UP (sad / scared / surprised)
        ang = math.radians(F["ba"]) * sg
        if F.get("asym", 0) > 0.5:
            ang = math.radians(-14 if sg > 0 else 10) * sg
        by = ey + 0.36 + F["by"] + (0.06 if (F.get("asym", 0) > 0.5 and sg > 0) else 0)
        if acting is not None:
            lift, tilt = acting["brows"][0 if sg < 0 else 1]
            by += lift
            ang += math.radians(tilt)
        hw, th = 0.21, 0.11
        c_, s_ = math.cos(ang), math.sin(ang)
        pts = [(-hw, -th / 2), (hw, -th / 2), (hw, th / 2), (-hw, th / 2)]
        poly([(cx + p[0] * c_ - p[1] * s_, by + p[0] * s_ + p[1] * c_) for p in pts], d.brows, 0.4)
    # mouth
    my, mw, mc, mo, skw = -0.42, F["mw"], F["mc"], F["mo"], F["sk"]
    if acting is not None:
        mo, mw, mc, skw = acting["mouth"]
    if F.get("chew", 0) > 0.5:
        mo = 0.08 + 0.4 * abs(math.sin(t * 12))
    xs = np.linspace(-1, 1, 31)
    wob = F.get("wob", 0.0)
    yc = my + mc * 0.16 * (xs ** 2) - mc * 0.06 + skw * 0.07 * xs + wob * 0.03 * np.sin(xs * 9 + t * 40)
    ux = xs * mw
    if mo < 0.08:
        top = list(zip(ux, yc + 0.034))
        bot = list(zip(ux[::-1], (yc - 0.034)[::-1]))
        poly(top + bot, INK)
        if skw > 0.3:
            poly([(mw - 0.02, my + 0.09 * skw), (mw + 0.06, my + 0.12 * skw), (mw + 0.04, my + 0.07 * skw)], INK)
    else:
        if F.get("round", 0) > 0.5:
            poly(ell(0, my - 0.06, 0.2 * (0.6 + 0.4 * mo), 0.26 * mo + 0.06), d.mouth_c)
            poly(ell(0, my - 0.06 - 0.12 * mo, 0.12, 0.07 * mo + 0.02), (210, 80, 90))
        else:
            depth = mo * 0.42 * (1 - xs ** 2) ** 0.8
            top_y = yc + 0.03
            bot_y = yc - depth - 0.03
            poly(list(zip(ux, top_y)) + list(zip(ux[::-1], bot_y[::-1])), d.mouth_c)
            tw = np.linspace(-0.82, 0.82, 21)
            ty = my + mc * 0.16 * (tw ** 2) - mc * 0.06 + skw * 0.07 * tw + wob * 0.03 * np.sin(tw * 9 + t * 40)
            tth = min(0.1, 0.05 + depth.max() * 0.25)
            poly(list(zip(tw * mw, ty + 0.01)) + list(zip((tw * mw)[::-1], (ty - tth)[::-1])), (252, 252, 250), 0.8)
            if mo > 0.35:
                tg = [(0.22 * mw * math.cos(a) / 0.42 * 0.9, my - mo * 0.3 + 0.07 * math.sin(a) - mc * 0.02) for a in np.linspace(0, math.pi, 9)]
                poly(tg + [(0.2 * mw / 0.42, my - mo * 0.3 - 0.03), (-0.2 * mw / 0.42, my - mo * 0.3 - 0.03)], (214, 86, 96))
    # extras
    if "glasses" in d.face_extra:
        for sg in (-1, 1):
            o = ell(sg * ex, ey, 0.25, 0.25, 40)
            i = ell(sg * ex, ey, 0.205, 0.205, 40)
            for k in range(len(o) - 1):
                poly([o[k], o[k + 1], i[k + 1], i[k]], (60, 50, 64), 0.8)
        poly([(-0.13, ey + 0.05), (0.13, ey + 0.05), (0.13, ey + 0.01), (-0.13, ey + 0.01)], (60, 50, 64), 0.8)
        g = F.get("glint", 0.0)
        if g > 0.01:   # anime glasses glint: lenses flash white, a diagonal sparkle crosses them
            for sg in (-1, 1):
                poly(ell(sg * ex, ey, 0.205, 0.205, 40), (255, 255, 255), 0.95)
                c0 = sg * ex - 0.2 + 0.4 * min(1.0, g * 1.2)
                poly([(c0 - 0.05, ey - 0.16), (c0 + 0.03, ey - 0.16), (c0 + 0.11, ey + 0.16), (c0 + 0.03, ey + 0.16)], (190, 225, 255), 0.95)
    if "wrinkles" in d.face_extra:
        for sg in (-1, 1):
            poly([(sg * 0.62, ey - 0.02), (sg * 0.74, ey + 0.04), (sg * 0.74, ey + 0.015), (sg * 0.62, ey - 0.045)], (200, 150, 40))
    if "mustache" in d.face_extra:
        mu = [(x * 0.48, my + 0.14 + 0.07 * (1 - x * x) - 0.06 * abs(x) ** 3) for x in np.linspace(-1, 1, 13)]
        poly(mu + [(x * 0.44, my + 0.04 + 0.02 * (1 - x * x)) for x in np.linspace(1, -1, 13)], d.brows, 0.4)
    if "cheeks" in d.face_extra:
        for sg in (-1, 1):
            poly(ell(sg * 0.6, my + 0.12, 0.11, 0.07, 12), (255, 140, 150), 0.4)
    if "mask" in d.face_extra:
        band = [(u, ey + 0.27) for u in np.linspace(-1.4, 1.4, 9)] + [(u, ey - 0.25) for u in np.linspace(1.4, -1.4, 9)]
        poly(band, (20, 20, 24), 0.6)
        for sg in (-1, 1):
            if eo > 0.16 and F["hap"] < 0.5:
                poly(ell(sg * ex, ey, 0.17, 0.15 * min(1.2, eo) + 0.02, 14), (250, 250, 250), 0.7)
                poly(ell(sg * ex + lx * 0.04, ey, 0.08, 0.1 * min(1.2, eo), 10), INK, 0.7)


# ================================================================ torso prints
def torso_prints(sc, d, tor, Tm):
    """Decals on the front of the tapered torso (local: y 0..3.2, z = +0.9)."""
    def frontpt(x, y, z=0.968):
        k = (3.9 + (3.0 - 3.9) * (y / 3.2)) / 3.9
        return (Tm @ np.array([x * k, y - 1.6, z, 1]))[:3]

    def P(pts, col, gloss=0.6):
        sc.decal([frontpt(x, y) for x, y in pts], col, tor, gloss)

    for pr in d.torso_print:
        if pr == "hoodie":
            P([(-0.62, 0.0), (0.62, 0.0), (0.5, 3.18), (-0.5, 3.18)], (244, 242, 238), 0.45)
            P([(-0.62, 0.0), (-0.52, 0.0), (-0.42, 3.18), (-0.5, 3.18)], (150, 18, 24))
            P([(0.62, 0.0), (0.52, 0.0), (0.42, 3.18), (0.5, 3.18)], (150, 18, 24))
            for sg in (-1, 1):
                P([(sg * 0.68, 3.05), (sg * 0.76, 3.05), (sg * 0.8, 1.7), (sg * 0.72, 1.7)], (250, 250, 250))
                P([(sg * 0.66, 1.72), (sg * 0.86, 1.72), (sg * 0.86, 1.5), (sg * 0.66, 1.5)], (230, 230, 230))
        elif pr == "worker":
            ST = (236, 232, 226)
            def Pz(pts, col, gloss=0.5, z=0.968):
                sc.decal([frontpt(x, y, z) for x, y in pts], col, tor, gloss)
            def rect(x0, y0, x1, y1):
                return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            for z in (0.968, -0.968):
                sg_ = 1 if z > 0 else -1
                Pz(rect(-1.9, 0.62, 1.9, 0.98), ST, 0.45, z)
                Pz(rect(-1.9, 1.78, 1.9, 2.14), ST, 0.45, z)
                if z < 0:
                    Pz(rect(-1.9, 2.5, 1.9, 2.86), ST, 0.45, z)
                for xs in (-1.32, 1.32):
                    Pz(rect(xs - 0.2, 0.34, xs + 0.2, 3.1), ST, 0.45, z)
            Pz([(-0.78, 3.18), (0.78, 3.18), (0.0, 2.2)], C("#2F57A0"), 0.5)
            Pz(rect(-0.035, 0.34, 0.035, 2.25), (30, 30, 34), 0.5)
            for sg2 in (-1, 1):
                x0, x1 = sorted((sg2 * 0.4, sg2 * 1.05))
                Pz(rect(x0, 1.0, x1, 1.32), (40, 40, 44), 0.5)
                Pz(rect(x0 + 0.04, 1.04, x1 - 0.04, 1.28), (236, 120, 40) if False else d.top, 0.6)
            Pz(rect(-1.95, 0.0, 1.95, 0.34), (30, 30, 34), 0.5)
            Pz(rect(-0.3, 0.04, 0.3, 0.30), (236, 232, 226), 0.5)
        elif pr == "cardigan":
            P([(-0.4, 0.0), (0.4, 0.0), (0.3, 3.18), (-0.3, 3.18)], (250, 246, 236))
            for k in range(4):
                y = 0.5 + k * 0.62
                P([(0.52 + 0.08 * math.cos(a), y + 0.08 * math.sin(a)) for a in np.linspace(0, 6.28, 10)], C("#F2C230"), 0.8)
            P([(-0.3, 3.18), (0.3, 3.18), (0.0, 2.6)], (250, 246, 236))
            P([(-1.3, 1.0), (-0.75, 1.0), (-0.75, 1.5), (-1.3, 1.5)], C("#7A4CB8"))
        elif pr == "shirt_tie":
            P([(-0.55, 3.18), (0.55, 3.18), (0.25, 2.5), (0.0, 2.75), (-0.25, 2.5)], (250, 250, 250))
            P([(-0.12, 2.75), (0.12, 2.75), (0.2, 1.0), (0.0, 0.7), (-0.2, 1.0)], C("#D62839"))
            P([(-1.2, 2.2), (-0.7, 2.2), (-0.7, 2.6), (-1.2, 2.6)], C("#178277"))
        elif pr == "star":
            pts = []
            for i in range(10):
                r = 0.55 if i % 2 == 0 else 0.23
                a = math.pi / 2 + i * math.pi / 5
                pts.append((r * math.cos(a), 1.7 + r * math.sin(a)))
            P(pts, C("#FFE14D"), 0.7)
        elif pr == "jacket":
            P([(-0.6, 0.0), (0.6, 0.0), (0.45, 3.18), (-0.45, 3.18)], (140, 140, 148), 0.4)
            P([(-0.55, 2.9), (-0.35, 2.6), (-0.1, 2.1), (0.1, 2.1), (0.35, 2.6), (0.55, 2.9), (0.38, 2.95), (0.0, 2.3), (-0.38, 2.95)], C("#F2C230"), 0.9)
            P([(-1.7, 0.25), (1.7, 0.25), (1.7, 0.0), (-1.7, 0.0)], (60, 60, 66))
        elif pr == "stripes":
            for k in range(5):
                y0 = 0.15 + k * 0.62
                P([(-1.95, y0), (1.95, y0), (1.95, y0 + 0.3), (-1.95, y0 + 0.3)], (26, 26, 30))
        elif pr == "police":
            P([(-0.5, 3.18), (0.5, 3.18), (0.2, 2.5), (0.0, 2.7), (-0.2, 2.5)], (180, 200, 230))
            P([(-0.1, 2.7), (0.1, 2.7), (0.14, 1.2), (0.0, 1.0), (-0.14, 1.2)], (16, 22, 44))
            pts = [(0.85 + 0.26 * math.cos(math.pi / 2 + i * math.pi / 3), 2.2 + 0.28 * math.sin(math.pi / 2 + i * math.pi / 3)) for i in range(6)]
            P(pts, C("#F2C230"), 0.95)
            P([(-1.7, 0.4), (1.7, 0.4), (1.7, 0.0), (-1.7, 0.0)], (20, 20, 24), 0.7)
            P([(-0.2, 0.38), (0.2, 0.38), (0.2, 0.02), (-0.2, 0.02)], (200, 200, 205), 0.9)
        elif pr == "vest":
            P([(-1.95, 0.0), (-0.3, 0.0), (-0.1, 3.18), (-1.5, 3.18)], C("#2E7D4F"), 0.5)
            P([(1.95, 0.0), (0.3, 0.0), (0.1, 3.18), (1.5, 3.18)], C("#2E7D4F"), 0.5)
            P([(-0.6, 2.3), (-0.25, 2.3), (-0.25, 2.55), (-0.6, 2.55)], (250, 250, 250))
        elif pr == "tee":
            P([(-0.45, 3.18), (0.45, 3.18), (0.0, 2.75)], tuple(c * 0.75 for c in d.top))


# ================================================================ hair / hats
MOLDED_PIECES = ("loose_waves",)    # V9: existing figures keep their hair; only new figures use hairpieces


def hair(sc, d, Hm, owner, head=-1):
    """Molded hair pieces: one smooth glossy shell seated on the head (inside parts trimmed), sculpted lobes."""
    c = d.hair_c
    H = lambda M: Hm @ M
    hs = d.hair
    if hs in MOLDED_PIECES:                                   # V9: hairpieces mesh (only styles listed here)
        hairpieces.draw(sc, hs, Hm, c, owner)
        return
    Hinv = np.linalg.inv(Hm)

    def trim():
        p = sc.prims[-1]
        Pl = p[3] @ Hinv[:3, :3].T + Hinv[:3, 3]
        out = (np.sqrt(Pl[..., 0] ** 2 + Pl[..., 2] ** 2) > HEAD_R + 0.012) | (Pl[..., 1] > 1.07)
        sc.trim_last(out.any(1))

    def S(ctr, s, rz=0.0, rx=0.0, ry=0.0, col=c, g=0.62):
        sc.add("sph", (), H(Mt(*ctr) @ My(ry) @ Mz(rz) @ Mx(rx) @ Ms(*s)), col, g, owner=owner, mat=MAT_HAIR, bias=0.16, parent=head)
        trim()

    def shell(front=0.74, side=0.22, back=-0.75):
        # one continuous molded cap: crown + back piece overlap (no bare band around the back of the head),
        # side pieces stop above the ear line and sit snug on the head
        S((0, 1.0, -0.12), (1.37, 0.78, 1.43))
        S((0, back * 0.5 + 0.345, -0.34), (1.31, 1.15 + (0.75 + back) * -0.3, 1.04))
        for sg in (-1, 1):
            S((sg * 1.1, side + 0.42, 0.0), (0.3, 0.5, 0.7))
    if hs == "tiko":
        shell()
        lobes = [((-0.55, 1.22, 0.95), (0.6, 0.28, 0.5), 22, 32, 0), ((0.5, 1.26, 0.92), (0.58, 0.28, 0.5), -26, 30, 0),
                 ((-0.6, 1.72, 0.25), (0.55, 0.36, 0.78), 32, 0, 10), ((0.58, 1.78, 0.1), (0.55, 0.36, 0.76), -30, 0, -10),
                 ((0.0, 1.9, -0.32), (0.62, 0.4, 0.72), 0, -12, 0), ((0.05, 1.62, 0.62), (0.55, 0.34, 0.6), 0, 26, 0),
                 ((-1.1, 1.0, 0.15), (0.36, 0.4, 0.55), 16, 0, 0), ((1.1, 1.0, 0.15), (0.36, 0.4, 0.55), -16, 0, 0),
                 ((-0.7, 1.32, -0.95), (0.55, 0.48, 0.55), 10, 0, 0), ((0.7, 1.32, -0.95), (0.55, 0.48, 0.55), -10, 0, 0),
                 # filler lobes: close the gaps between the top and back curls (no see-through holes)
                 ((-0.25, 1.62, 0.55), (0.6, 0.42, 0.6), 0, 0, 0), ((0.3, 1.66, 0.45), (0.6, 0.42, 0.6), 0, 0, 0),
                 ((-0.95, 1.5, -0.4), (0.5, 0.42, 0.55), 18, 0, 0), ((0.95, 1.5, -0.4), (0.5, 0.42, 0.55), -18, 0, 0),
                 ((0.0, 1.78, -0.6), (0.7, 0.42, 0.6), 0, 8, 0), ((-0.4, 1.5, -0.8), (0.6, 0.4, 0.6), 0, 0, 0),
                 # temple curls: close the corner between fringe and side piece (face stays clear)
                 ((-0.92, 0.82, 0.72), (0.3, 0.3, 0.3), 0, 0, 0), ((0.92, 0.82, 0.72), (0.3, 0.3, 0.3), 0, 0, 0)]
        for ctr, s_, rz, rx, ry in lobes:
            S(ctr, s_, rz, rx, ry)
    elif hs == "bun":
        shell()
        S((0, 1.5, -0.6), (0.62, 0.56, 0.62))
        S((0, 1.2, 0.85), (0.9, 0.24, 0.5), 0, 28)
    elif hs == "swept":
        # short side-swept cut. Back = ONE continuous full ellipsoid from crown to nape (no tiers / seams),
        # sides and top are filled by overlapping pieces; fringe and quiff lock are attached to the crown.
        S((0, 0.98, -0.12), (1.37, 0.80, 1.43))      # crown cap
        S((0, 0.42, -0.42), (1.34, 1.30, 1.06))      # continuous full back: crown -> nape
        for sg in (-1, 1):
            S((sg * 1.02, 0.55, -0.15), (0.34, 0.95, 0.85))   # side pieces: blend crown, back and temples
        S((-0.30, 1.30, 0.80), (1.00, 0.30, 0.60), 14, 28)   # side-swept fringe
        S((0.55, 1.48, 0.55), (0.60, 0.32, 0.55), -20, 24)   # quiff lock
        S((-0.95, 0.85, 0.30), (0.38, 0.42, 0.55))   # temple, left
        S((0.95, 0.85, 0.30), (0.38, 0.42, 0.55))    # temple, right
    elif hs in ("wavy", "capwavy"):
        # one-piece moulded wig with wavy, swept strand ridges (smooth closed cap underneath, scalloped lower edge)
        S((0, 0.98, -0.10), (1.34, 0.78, 1.36))      # crown cap (pulled back: hairline sits higher, forehead shows)
        S((0, 0.42, -0.42), (1.34, 1.30, 1.06))      # continuous full back: crown -> nape
        for sg in (-1, 1):
            S((sg * 1.02, 0.55, -0.15), (0.34, 0.95, 0.85))
        rng = np.random.default_rng(5)
        NS = 28
        for si in range(NS):
            th0 = -math.pi + (si + 0.5) * 2 * math.pi / NS          # start azimuth around the crown (0 = front)
            front = abs(th0) < 0.9
            ph_end = 0.80 + 0.2 * rng.random() if front else (2.15 + 0.4 * rng.random() if hs == "capwavy" else 1.75 + 0.4 * rng.random())
            swirl = 0.7                                               # all strands sweep the same way -> parallel, no crossing               # strands sweep toward one side
            ph0 = 0.04 + 0.08 * rng.random()
            off = th0 * 1.1 + 0.4 * rng.random()                # neighbouring strands wave almost in phase
            npts = 34
            for k in range(npts):
                t = k / (npts - 1)
                ph = ph0 + t * (ph_end - ph0)
                th = th0 + swirl * t + 0.34 * math.sin(7.0 * t + off)  # strong wave along the strand
                R = 1.27 + 0.07 * math.sin(9 * t + off * 1.7)      # ridges undulate in height too
                dx, dy, dz = math.sin(ph) * math.sin(th), math.cos(ph), math.sin(ph) * math.cos(th)
                ctr = (dx * R, 0.45 + dy * R, -0.1 + dz * R)
                if ctr[2] > 0.35 and ctr[1] < 1.2:                  # keep the forehead free
                    continue
                r_ = 0.32 * (1.0 - 0.3 * t) + 0.03
                if hs == "capwavy" and ctr[1] > 1.15:      # crown is covered by the cap: no strands up there
                    continue
                S(ctr, (r_ * 1.15, r_, r_ * 1.15))
    elif hs == "afro":
        # compact curly afro: closed cap + inner fill (no holes) + ONE dense layer of near-equal soft curls on a
        # round bowl-shaped shell. Every curl is a small cluster (main lobe + 3 flush sub-lobes) -> cauliflower
        # look without anything sticking out. Forehead stays free, volume is the same from every side.
        S((0, 0.98, -0.10), (1.34, 0.78, 1.36))
        S((0, 0.42, -0.42), (1.34, 1.30, 1.06))
        for sg in (-1, 1):
            S((sg * 1.02, 0.55, -0.15), (0.34, 0.95, 0.85))
        rng = np.random.default_rng(31)
        golden = math.pi * (3 - math.sqrt(5))

        def layer(N, R0, r0, rj, flare_k, jit, subs):
            for i in range(N):
                yy_ = 1 - 2 * (i + 0.5) / N
                rr_ = math.sqrt(1 - yy_ * yy_)
                th_ = golden * i
                n = np.array([rr_ * math.cos(th_), yy_, rr_ * math.sin(th_)])
                if n[1] < -0.5:
                    continue
                flare = 1.0 + flare_k * max(0.0, -n[1])
                R = R0 + jit * rng.standard_normal()
                ctr = np.array([n[0] * R * flare, 0.40 + n[1] * R, -0.10 + n[2] * R * flare])
                if ctr[2] > 0.35 and ctr[1] < 1.42:          # keep the forehead clear
                    continue
                r_ = r0 + rj * rng.random()
                S(tuple(ctr), (r_, r_, r_))
                if subs:
                    t1 = np.cross(n, [0.3, 1.0, 0.2]); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1)
                    ph0 = rng.random() * 6.28
                    for k in range(subs):
                        ang = ph0 + k * 2 * math.pi / subs
                        c2 = ctr + (t1 * math.cos(ang) + t2 * math.sin(ang)) * r_ * 0.62 + n * r_ * 0.30
                        if c2[2] > 0.35 and c2[1] < 1.42:
                            continue
                        r2 = r_ * 0.62
                        S(tuple(c2), (r2, r2, r2))
        layer(130, 1.50, 0.52, 0.0, 0.2, 0.02, 0)          # inner fill, hidden
        layer(135, 1.72, 0.44, 0.04, 0.2, 0.02, 3)         # visible curls (clusters)
    elif hs == "capcurls":
        # black glossy cap worn BACKWARDS: brim points to the back, adjuster strap + snap visible at the front,
        # a few short brown curls peek out at the front and sides. Nothing sticks out at the back.
        K = (22, 22, 26)
        sc.add("cyl", (1.34, 1.34, 0.40, 44), H(Mt(0, 1.0, 0)), K, 0.92, owner=owner, bias=0.16)             # band
        sc.add("sph", (), H(Mt(0, 1.08, 0) @ Ms(1.33, 0.95, 1.33)), K, 0.92, owner=owner, bias=0.16, parent=head); trim()   # dome
        sc.add("cyl", (0.2, 0.2, 0.14, 16), H(Mt(0, 2.0, 0)), K, 0.92, owner=owner)                         # top button
        sc.add("box", (2.3, 0.22, 1.55, 0.10), H(Mt(0, 0.96, -1.64) @ Mx(-7)), (14, 14, 18), 0.7, owner=owner, bias=0.16)  # brim to the back
        # closure at the front: strap across the opening, three pin holes and a metal snap
        sc.add("box", (1.35, 0.30, 0.14, 0.05), H(Mt(0, 1.02, 1.36)), (46, 46, 52), 0.85, owner=owner, bias=0.16)
        for px in (-0.42, 0.0, 0.42):
            sc.add("cyl", (0.07, 0.07, 0.05, 12), H(Mt(px, 1.02, 1.45) @ Mx(90)), (150, 152, 158), 0.95, owner=owner)
        sc.add("sph", (), H(Mt(0, 1.02, 1.46) @ Ms(0.11)), (190, 192, 198), 0.98, owner=owner)
        # a few short, subtle curls tucked under the cap edge: front hairline and both sides (small clusters)
        def tuft(ang, yy_, r_):
            a_ = math.radians(ang)
            n = np.array([math.sin(a_), 0.0, math.cos(a_)])
            c0 = n * 1.26 + np.array([0, yy_, 0])
            S(tuple(c0), (r_, r_, r_))
            t = np.array([math.cos(a_), 0.0, -math.sin(a_)])
            for k, (dt, dy_) in enumerate(((0.55, -0.12), (-0.55, -0.1), (0.0, -0.3))):
                c2 = c0 + t * dt * r_ + np.array([0, dy_ * r_ * 1.4, 0]) + n * 0.02
                S(tuple(c2), (r_ * 0.7, r_ * 0.7, r_ * 0.7))
        for ang in (-46, -23, 0, 23, 46):
            tuft(ang, 0.76 + (0.03 if abs(ang) == 23 else 0.0), 0.22)
        for sg in (-1, 1):
            for ang, yy_ in ((72, 0.66), (86, 0.50), (76, 0.34)):
                tuft(sg * ang, yy_, 0.2)
    if hs == "capwavy":
        # longer, tousled hair like the reference: locks hang over the ears and temples, 
        for sg in (-1, 1):
            S((sg * 1.08, 0.18, -0.05), (0.30, 0.78, 0.80), sg * 6)          # long side lock over the ear
            S((sg * 1.0, 0.62, 0.62), (0.30, 0.52, 0.26), -sg * 14, 8)       # temple lock beside the eye
        S((0, -0.2, -0.78), (1.18, 0.95, 0.62))                               # nape: hair reaches the neck
    if hs == "capwavy":
        # black glossy cap worn BACKWARDS over the wavy hair: brim to the back, strap + snap at the front.
        # The hair below the band (full back, sides, short wavy fringe) stays visible and attached.
        K = (22, 22, 26)
        sc.add("cyl", (1.46, 1.46, 0.46, 44), H(Mt(0, 1.18, -0.06)), K, 0.92, owner=owner, bias=0.3)
        sc.add("sph", (), H(Mt(0, 1.28, -0.06) @ Ms(1.45, 1.0, 1.52)), K, 0.92, owner=owner, bias=0.3)
        sc.add("cyl", (0.2, 0.2, 0.14, 16), H(Mt(0, 2.3, -0.06)), K, 0.92, owner=owner)
        sc.add("box", (2.5, 0.22, 1.6, 0.10), H(Mt(0, 1.12, -1.95) @ Mx(-7)), (14, 14, 18), 0.7, owner=owner, bias=0.3)
        sc.add("box", (1.45, 0.30, 0.14, 0.05), H(Mt(0, 1.2, 1.5)), (46, 46, 52), 0.85, owner=owner, bias=0.3)
        for px in (-0.45, 0.0, 0.45):
            sc.add("cyl", (0.07, 0.07, 0.05, 12), H(Mt(px, 1.2, 1.58) @ Mx(90)), (150, 152, 158), 0.95, owner=owner)
        sc.add("sph", (), H(Mt(0, 1.2, 1.6) @ Ms(0.11)), (190, 192, 198), 0.98, owner=owner)
    elif hs == "capsimple":
        # FINAL tiko head: black glossy cap worn backwards, snug on the head, compact moulded brim.
        # Hair = one smooth shell (no strand structures), plus a few larger curls at the sides. Same from all views.
        shell()
        K = (22, 22, 26)
        sc.add("cyl", (1.42, 1.42, 0.46, 44), H(Mt(0, 1.0, 0)), K, 0.92, owner=owner, bias=0.3)                        # band
        sc.add("sph", (), H(Mt(0, 1.12, 0) @ Ms(1.40, 0.98, 1.40)), K, 0.92, owner=owner, bias=0.3)                     # dome
        sc.add("cyl", (0.2, 0.2, 0.14, 16), H(Mt(0, 2.08, 0)), K, 0.92, owner=owner)                                   # top button
        # compact brim to the back: thick half-disc, moulded look (half of the disc is hidden inside the cap)
        sc.add("cyl", (0.82, 0.82, 0.42, 36), H(Mt(0, 0.86, -1.38) @ Mx(-5)), K, 0.9, owner=owner, bias=0.3)
        # closure at the front: strap, three pin marks, metal snap
        sc.add("box", (1.3, 0.28, 0.14, 0.05), H(Mt(0, 1.06, 1.40)), (46, 46, 52), 0.85, owner=owner, bias=0.3)
        for px in (-0.4, 0.0, 0.4):
            sc.add("cyl", (0.07, 0.07, 0.05, 12), H(Mt(px, 1.06, 1.48) @ Mx(90)), (150, 152, 158), 0.95, owner=owner)
        sc.add("sph", (), H(Mt(0, 1.06, 1.49) @ Ms(0.11)), (190, 192, 198), 0.98, owner=owner)
        # few larger curls at the sides (below the band, over the ears and temples)
        for sg in (-1, 1):
            for ang, yy_, rr_ in ((62, 0.46, 0.36), (88, 0.30, 0.38), (114, 0.34, 0.36)):
                a_ = math.radians(sg * ang)
                S((1.14 * math.sin(a_), yy_, 1.14 * math.cos(a_)), (rr_, rr_ * 1.05, rr_))
        # back: two calm rows of evenly spaced medium curls on the smooth shell (slightly curly, nothing sticking out)
        for row, (yy_, rr_, n_, span, off) in enumerate(((0.58, 0.36, 7, 150, 0), (0.14, 0.37, 6, 140, 12), (-0.28, 0.34, 5, 110, 0))):
            for k in range(n_):
                ang = 180 + (k - (n_ - 1) / 2) * span / max(n_ - 1, 1)
                a_ = math.radians(ang)
                rad = 1.16 if row < 2 else 1.04
                S((rad * math.sin(a_), yy_, rad * math.cos(a_)), (rr_, rr_ * 1.02, rr_))
    elif hs == "flat":
        shell()
        S((-0.35, 1.25, 0.82), (0.95, 0.26, 0.55), 12, 26)
    elif hs == "pigtails":
        shell()
        S((0, 1.22, 0.86), (0.95, 0.25, 0.5), 0, 28)
        for sg in (-1, 1):
            S((sg * 1.5, 0.3, -0.15), (0.45, 0.62, 0.45), sg * 20)
            sc.add("sph", (), H(Mt(sg * 1.2, 0.72, -0.12) @ Ms(0.2)), C("#FF5D8F"), 0.8, owner=owner, bias=0.18)
    elif hs == "long":
        shell(back=-1.6)
        S((0, -0.35, -0.62), (1.38, 1.6, 0.82))
        for sg in (-1, 1):
            S((sg * 1.12, -0.15, 0.25), (0.34, 1.2, 0.52))
        S((0.2, 1.22, 0.85), (0.95, 0.25, 0.5), -10, 28)
    elif hs == "capback":
        sc.add("sph", (), H(Mt(0, 0.8, 0) @ Ms(1.36, 0.78, 1.36)), c, 0.7, owner=owner, bias=0.16, parent=head); trim()
        sc.add("box", (2.3, 0.14, 1.4, 0.07), H(Mt(0, 0.92, -1.42) @ Mx(-12)), c, 0.7, owner=owner, bias=0.16)
        sc.add("cyl", (0.2, 0.2, 0.14), H(Mt(0, 1.57, 0)), c, 0.7, owner=owner)
    elif hs == "beanie":
        sc.add("cyl", (1.34, 1.31, 0.6), H(Mt(0, 0.8, 0)), c, 0.3, owner=owner, mat=MAT_MATTE, bias=0.16)
        sc.add("sph", (), H(Mt(0, 1.05, 0) @ Ms(1.31, 0.75, 1.31)), c, 0.3, owner=owner, mat=MAT_MATTE, bias=0.16, parent=head); trim()
    elif hs == "police":
        sc.add("cyl", (1.34, 1.34, 0.55), H(Mt(0, 0.95, 0)), c, 0.6, owner=owner, bias=0.16)
        sc.add("cyl", (1.42, 1.5, 0.4), H(Mt(0, 1.38, -0.05)), c, 0.6, owner=owner)
        sc.add("box", (2.0, 0.12, 0.9, 0.05), H(Mt(0, 0.72, 1.38) @ Mx(14)), (18, 18, 22), 0.95, owner=owner)
        sc.add("box", (0.5, 0.5, 0.1, 0.05), H(Mt(0, 1.25, 1.36)), C("#F2C230"), 0.95, owner=owner)


# ================================================================ pose
def pose(**kw):
    """Only real minifig joints: hips (rl, ll), shoulders (ra, la = pitch), wrists (rh, lh), neck (hy = yaw).
    The whole figure can be moved/rotated by the animator: x, y, z, yaw, lean (pitch about the feet), roll."""
    p = dict(x=0.0, z=0.0, y=0.0, yaw=0.0, lean=0.0, roll=0.0, hy=0.0,
             ra=0.0, la=0.0, rh=0.0, lh=0.0, rl=0.0, ll=0.0, rlift=0.0, llift=0.0, twist=0.0, face="smile", face2=None, fw=0.0,
             hold_r=None, hold_l=None, t=0.0, blink=0.0, look=(0.0, 0.0), sit=False, ground=True)
    p.update(kw)
    return p


def planted_leg(sc, root, hip, ankle, fig, owner, pitch=0.0):
    """Two rigid segments of equal length, with a forward-facing knee."""
    delta = ankle - hip
    distance = np.linalg.norm(delta)
    axis = delta / distance
    forward = np.array([0., 0., 1.])
    bend = forward - axis * (forward @ axis)
    bend /= np.linalg.norm(bend)
    length = 1.08
    knee = (hip + ankle) * .5 + bend * math.sqrt(max(0., length**2 - (distance*.5)**2))
    for start, stop, width in ((hip, knee, 1.65), (knee, ankle, 1.60)):
        down = stop - start
        segment = np.linalg.norm(down)
        up = -down / segment
        right = np.cross(up, forward)
        right /= np.linalg.norm(right)
        matrix = np.eye(4)
        matrix[:3, :3] = np.column_stack((right, up, np.cross(right, up)))
        matrix[:3, 3] = (start + stop) * .5
        sc.add("box", (width, segment + .22, 1.29, .095), root @ matrix, fig.legs, .62, owner=owner)
    sc.add("cyl", (.47, .47, 1.47, 24), root @ Mt(*knee) @ Mz(90), fig.legs, .60, owner=owner)
    foot = root @ Mt(*ankle) @ Mx(pitch)
    sc.add("box", (1.72, .62, 1.90, .14), foot @ Mt(0, -.21, .23), fig.feet, .68, owner=owner)
    if fig.sole:
        sc.add("box", (1.75, .19, 1.94, .08), foot @ Mt(0, -.525, .23), fig.sole, .55, owner=owner)
    return knee


def build(sc, d, p, owner=None):
    owner = owner or d.name
    u = d.scale
    sit = p["sit"]
    short = d.short
    top = SHORT_TOP if short else HIP_TOP
    base_y = p["y"]
    half_stance = 0.97 + p.get("stance_extra", 0.0)
    articulated = p.get("planted_knees", False)
    if p["ground"] and not sit and not short and not articulated:
        # exact ground contact: put the LOWEST sole corner of either foot (incl. body lean/roll) on the
        # ground. A stiff minifig leg rocks onto the heel (front foot) / toe (back foot); compensating only
        # the leg length (cos) let those corners sink up to ~0.6 into the floor mid-stride.
        Rt = Mx(-p["lean"]) @ Mz(p["roll"]) @ Ms(u)
        low = 0.0
        for sg, key in ((-1, "rl"), (1, "ll")):
            Lr = Rt @ Mt(sg * half_stance, LEG_L + p["rlift" if sg < 0 else "llift"], 0) @ Mx(-p[key])
            Cs = np.array([[sx * 0.96, -LEG_L, 0.3 + sz * 1.05, 1.0] for sx in (-1, 1) for sz in (-1, 1)])
            low = min(low, float((Lr @ Cs.T)[1].min()))
        base_y -= low
    R0 = Mt(p["x"], base_y, p["z"]) @ My(p["yaw"]) @ Mx(-p["lean"]) @ Mz(p["roll"]) @ Ms(u)
    out = {}
    lc, fc = d.legs, d.feet
    # ---- legs + hips
    boxers = getattr(d, "boxers", False)
    if short:
        sc.add("box", (3.9, 0.62, 1.6, 0.14), R0 @ Mt(0, top - 0.31, 0), d.hips, 0.6, owner=owner)
        for sg in (-1, 1):
            sc.add("box", (1.88, 0.62, 1.5, 0.16), R0 @ Mt(sg * 0.97, 0.66, 0), lc, 0.6, owner=owner)
            sc.add("box", (1.88, 0.36, 1.9, 0.14), R0 @ Mt(sg * 0.97, 0.18, 0.18), fc, 0.65, owner=owner)
    elif articulated:
        pelvis = np.array([p["pelvis_x"], p["pelvis_y"], p["pelvis_z"]])
        top += pelvis[1]
        for sg, side in ((-1, "r"), (1, "l")):
            hip = pelvis + np.array([sg * .89, LEG_L, 0.])
            ankle = np.array(p.get("ankle_" + side, (sg * half_stance, .62, .18 * sg)))
            knee = planted_leg(sc, R0, hip, ankle, d, owner, p.get("foot_pitch_" + side, 0.0))
            out["foot_" + side] = (R0 @ np.append(ankle, 1.))[:3]
            out["knee_" + side] = (R0 @ np.append(knee, 1.))[:3]
        sc.add("box", (3.53, .76, 1.62, .14),
               R0 @ Mt(pelvis[0], top - .38, pelvis[2]), d.hips, .60, owner=owner)
    else:
        piv = LEG_L
        for sg, key in ((-1, "rl"), (1, "ll")):
            ang = p[key] if not sit else 90
            Lp = R0 @ Mt(sg * half_stance, piv + (p["rlift"] if sg < 0 else p["llift"]), 0) @ Mx(-ang)   # lift: swing leg drawn up into the hip
            if not boxers:
                sc.add("cyl", (0.7, 0.7, 1.88, 28), Lp @ Mz(90), lc, 0.6, owner=owner)
            if boxers:
                lbox = sc.add("box", (1.88, 0.81, 1.4, 0.09), Lp @ Mt(0, -0.40, 0), d.hips, 0.55, owner=owner)
                # The exposed leg begins below the colored cuff.
                sc.add("box", (1.72, 1.08, 1.30, 0.08), Lp @ Mt(0, -1.34, 0), lc, 0.6, owner=owner)
                sc.add("box", (1.89, 0.14, 1.42, 0.04), Lp @ Mt(0, -0.71, 0), (219, 224, 240), 0.45, owner=owner)
            else:
                lbox = sc.add("box", (1.88, 1.85, 1.4, 0.14), Lp @ Mt(0, -0.92, 0), lc, 0.6, owner=owner)
            if d.leg_print:
                for y0, y1 in ((-1.62, -1.38), (-0.78, -0.52)):
                    sc.decal([(Lp @ np.array([x, y, 0.712, 1.0]))[:3] for x, y in ((-0.82, y0), (0.82, y0), (0.82, y1), (-0.82, y1))], (236, 232, 226), lbox, 0.45, owner=owner)
            sc.add("box", (1.88, 0.7, 2.05, 0.18), Lp @ Mt(0, -2.15, 0.3), fc, 0.68, owner=owner)
            if d.sole:
                sc.add("box", (1.92, 0.2, 2.1, 0.08), Lp @ Mt(0, -2.4, 0.3), d.sole, 0.55, owner=owner)
            if d.name == "tiko" and not boxers:
                sc.add("box", (0.75, 0.55, 0.06, 0.03), Lp @ Mt(sg * 0.35, -0.95, 0.72), tuple(c * 0.72 for c in lc), 0.4, owner=owner)
        hbox = sc.add("box", (p.get("hip_width", 3.9), 0.76, 1.62, 0.14), R0 @ Mt(0, top - 0.38, 0), d.hips, 0.6, owner=owner)
        if boxers:
            sc.add("box", (3.92, 0.22, 1.65, 0.06), R0 @ Mt(0, top - 0.16, 0), (219, 224, 240), 0.45, owner=owner)
        if d.badge:   # blank ID card on the hip (no name printed)
            def B_(pts, col, gl=0.5):
                sc.decal([(R0 @ np.array([x, y, 0.822, 1.0]))[:3] for x, y in pts], col, hbox, gl, owner=owner)
            B_([(0.05, 2.46), (1.45, 2.46), (1.45, 3.12), (0.05, 3.12)], (30, 30, 34))
            B_([(0.09, 2.5), (1.41, 2.5), (1.41, 3.08), (0.09, 3.08)], (240, 240, 238))
            B_([(0.09, 2.88), (1.41, 2.88), (1.41, 3.08), (0.09, 3.08)], (30, 30, 34))
            B_([(0.18, 2.56), (0.58, 2.56), (0.58, 2.84), (0.18, 2.84)], (40, 40, 46))
            for yy_ in (2.74, 2.62):
                B_([(0.7, yy_), (1.3, yy_), (1.3, yy_ + 0.07), (0.7, yy_ + 0.07)], (60, 60, 66))
        sc.add("box", (0.7, 0.5, 1.5, 0.12), R0 @ Mt(0, top - 0.95, 0), d.hips, 0.6, owner=owner)
    if d.skirt:
        sc.add("tbox", (4.3, 3.95, 1.7, 2.0, 0.28), R0 @ Mt(0, top - 0.75, 0), d.skirt, 0.6, owner=owner)
    # ---- torso (rigidly on the hips)
    Tm = R0 @ Mt(p.get("pelvis_x", 0.0) + p.get("body_shift", 0.0), top, p.get("pelvis_z", 0.0)) @ My(p["twist"]) @ Mx(-p.get("body_lean", 0.0)) @ Mz(p.get("body_roll", 0.0)) @ Mt(0, 1.6, 0)
    tor = sc.add("tbox", (3.9, 3.0, 3.2, 1.9, 0.2), Tm, d.top, 0.64, owner=owner)
    out["Tm"] = Tm
    torso_prints(sc, d, tor, Tm)
    if d.hood:
        sc.add("box", (2.5, 0.6, 0.95, 0.28), Tm @ Mt(0, 1.72, -0.62), d.top, 0.6, owner=owner)
    sc.add("cyl", (0.55, 0.55, 0.32), Tm @ Mt(0, 1.75, 0), d.skin, 0.8, owner=owner)   # compact neck post
    # ---- arms: shoulder pitch, with optional forearm articulation for sprint shots
    for sg, key, hk, hold in ((-1, "ra", "rh", "hold_r"), (1, "la", "lh", "hold_l")):
        S0 = Tm @ Mt(sg * 1.5, 1.05, 0) @ Mx(-p[key])
        sc.add("sph", (), S0 @ Mt(sg * 0.12, -0.05, 0) @ Ms(0.64, 0.64, 0.62), d.arms, 0.64, owner=owner)
        default_splay = d.splay * (1.0 - 0.7 * min(1.0, max(0.0, p[key]) / 80.0))
        splay = p.get("rsplay" if sg < 0 else "lsplay", default_splay)
        U = S0 @ Mt(sg * 0.12, 0, 0) @ Mz(sg * splay) @ My(-sg * p.get("rroll" if sg < 0 else "lroll", 0.0))   # V8: upper-arm roll
        sc.add("cyl", (0.56, 0.6, 1.25), U @ Mt(0, -0.62, 0), d.arms, 0.64, owner=owner)
        E = U @ Mt(0, -1.2, 0)
        sc.add("sph", (), E @ Ms(0.56), d.arms, 0.64, owner=owner)
        bend = p.get("rbend" if sg < 0 else "lbend", 22.0)
        Fo = E @ Mx(-bend)
        sc.add("cyl", (0.48, 0.56, 1.0), Fo @ Mt(0, -0.5, 0), d.arms, 0.64, owner=owner)
        Wr = Fo @ Mt(0, -1.05, 0)
        sc.add("cyl", (0.29, 0.29, 0.38), Wr @ Mt(0, 0.05, 0), d.skin, 0.8, owner=owner)
        Hd = Wr @ My(p[hk]) @ Mt(0, -0.5, 0.0)
        gap = math.radians(20 if sg < 0 else 160)
        sc.add("tube", (0.5, 0.31, 0.56, gap + math.radians(36), gap + math.radians(324), 22), Hd @ Mx(90), d.skin, 0.82, owner=owner)
        out["hand_r" if sg < 0 else "hand_l"] = (Hd @ np.array([0, 0, 0, 1.0]))[:3]
        out["arm_r" if sg < 0 else "arm_l"] = (U, E, Wr, Hd)          # V8: joint frames for the arm/torso QC
        if p[hold] is not None:
            p[hold](sc, Hd, owner)
    # ---- head: yaw only
    Hm = Tm @ Mt(0, NECK_H, 0) @ My(p["hy"]) @ Mx(p.get("hpitch", 0)) @ Mz(p.get("hroll", 0)) @ Mt(0, 1.07, 0)
    head = sc.add("cyl", (HEAD_R, HEAD_R, 1.7, 40), Hm, d.skin, 0.88, owner=owner)
    sc.add("cyl", (HEAD_R, 1.03, 0.22, 40), Hm @ Mt(0, 0.96, 0), d.skin, 0.88, owner=owner)
    sc.add("cyl", (1.03, HEAD_R, 0.22, 40), Hm @ Mt(0, -0.96, 0), d.skin, 0.88, owner=owner)
    if d.hair not in MOLDED_PIECES:
        sc.add("cyl", (0.6, 0.6, 0.38), Hm @ Mt(0, 1.24, 0), d.skin, 0.85, owner=owner)
    F = face_params(p["face"], p["face2"], p["fw"])
    F["glint"] = p.get("glint", 0.0)
    face_decals(sc, d, head, Hm, F, p["t"], p["blink"], p["look"], p.get("face_acting"))
    hair(sc, d, Hm, owner, head)
    out["head"] = (Hm @ np.array([0, 0, 0, 1.0]))[:3]
    out["Hm"] = Hm
    return out


# ================================================================ motion helpers (no foot sliding)
def walk_legs(dist, stride=2.2, run=False, lo=None, hi=None):
    """Stiff-leg gait driven by distance. Stance foot stays planted: leg angle = asin(offset / L).
    lo / hi: gait distances of a standing start / stop (legs together); the half step after lo and the
    half step before hi start from / settle into that standing pose."""
    Lg = LEG_L
    S = stride
    k = math.floor(dist / S)
    fr = dist / S - k
    th_max = math.degrees(math.asin(min(0.95, (S / 2) / Lg)))
    stance = -math.degrees(math.asin(max(-0.95, min(0.95, (fr - 0.5) * S / Lg))))
    swing = -stance
    # swing leg: quick toe-off (ease-out) so the back toe leaves the floor instead of dragging; a moulded
    # minifig foot reaches 1.35 ahead of the hip axis but only 0.75 behind, so the back toe dips deepest
    sp = 1.0 - (1.0 - fr) ** WALK_SWING_POW if WALK_SWING_POW > 0 else ease(fr)
    swing_e = lerp(-th_max, th_max, sp) if not run else swing
    if not run and lo is not None and dist <= lo + S / 2:      # first half step out of the standing pose
        swing_e = lerp(0.0, th_max, ease((dist - lo) / (S / 2)))
    if not run and hi is not None and dist >= hi - S / 2:      # last half step into the standing pose
        u = min(1.0, max(0.0, (dist - (hi - S / 2)) / (S / 2)))
        swing_e = lerp(-th_max, 0.0, 1.0 - (1.0 - u) ** 3)
    a, b = (stance, swing_e) if k % 2 == 0 else (swing_e, stance)
    return a, b, fr, k


NECK_H = 1.90        # torso centre -> head base (was 2.05: neck read too long)
WALK_ARM_LAG = 0.08   # arms trail the legs by 8 % of a stride (natural follow-through)
WALK_TWIST = 0.17     # torso twist in degrees per degree of leg swing
WALK_ROLL = 2.2      # deg; V8: subtle weight shift over the stance foot (the swing leg still lifts in the hip)
WALK_LIFT = 0.50     # how far the swing leg is drawn up into the hip at mid-swing
WALK_ARM = 0.85      # arm counter-swing relative to the opposite leg
SWING_LIFT_POW = 0.22 # <1: the lift rises quickly after toe-off (back toe must clear first)
WALK_ROCK_IN = 0.1   # fraction of a step used to rock over
WALK_SWING_POW = 3.0  # >0: ease-out swing profile exponent (0 = smoothstep)


def swing_lift(dist, S, fr, lo=None, hi=None):
    """0..1 lift of the swing leg over its swing: rises quickly after toe-off, back to 0 at heel strike.
    The first / last half step (out of / into a standing pose) get their own full lift arc."""
    q = fr
    if lo is not None and dist <= lo + S / 2:
        q = (dist - lo) / (S / 2)
    elif hi is not None and dist >= hi - S / 2:
        q = (dist - (hi - S / 2)) / (S / 2)
    q = min(1.0, max(0.0, q))
    return math.sin(math.pi * q) ** SWING_LIFT_POW


def gait_pose(dist, stride=2.2, face="smile", run=False, short=False, **kw):
    if short:
        ph = dist / 1.2 * math.pi
        p = pose(roll=4.5 * math.sin(ph), y=0.14 * abs(math.sin(ph)), ra=18 * math.sin(ph), la=-18 * math.sin(ph), face=face)
        p.update(kw)
        return p
    lo_, hi_ = kw.pop("lo", None), kw.pop("hi", None)
    rl, ll, fr, k = walk_legs(dist, stride, run, lo_, hi_)
    sgn = 1 if k % 2 == 0 else -1
    swing = math.sin(math.pi * fr) * sgn
    if run:
        ra, la = -50 * swing - 30, 50 * swing - 30
    else:
        # counter-swing in phase with the legs: right arm forward with the left leg (max at heel strike)
        rl_g, ll_g, _, _ = walk_legs(max(0.0, dist - WALK_ARM_LAG * stride), stride, run, lo_, hi_)
        ra, la = WALK_ARM * ll_g, WALK_ARM * rl_g
    if run:
        roll = 1.2 * swing
    else:
        # stiff minifig legs have no knee: the swing foot only clears the floor because the body rocks onto
        # the stance foot. Rock in right after heel strike, hold through the step, rock out before the next.
        e = ease(min(1.0, fr / WALK_ROCK_IN, (1.0 - fr) / WALK_ROCK_IN))
        roll = WALK_ROLL * sgn * e     # positive r3d2 roll lifts the +x (left) foot: rock onto the stance foot
    lift = 0.0 if run else WALK_LIFT * swing_lift(dist, stride, fr, lo_, hi_)
    tw = 0.0 if run else WALK_TWIST * (ll_g - rl_g) / 2.0     # right arm forward (= left leg forward) -> right shoulder forward
    p = pose(rl=rl, ll=ll, ra=ra, la=la, twist=tw, face=face, rlift=(lift if k % 2 else 0.0), llift=(0.0 if k % 2 else lift),
             lean=(6 if run else 1.5 + 0.9 * math.sin(math.pi * fr)), roll=roll, y=(0.45 * math.sin(math.pi * fr) if run else 0.0))
    p.update(kw)
    return p
