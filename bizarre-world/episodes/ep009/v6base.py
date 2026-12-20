"""EP009 V6 "Free to a Good Home" (19.12.2026) - shared base for all V6 shots: cast, faces, props, camera and tag helpers.

Timing comes from the real recording (vo/master.json, built by vo9.py): every shot knows its absolute start T0, so
`w(i)` gives the shot-local time of word i of the episode (0-based over the whole script, see WORDS)."""
import json
import math
import os

import cv2
import numpy as np

import cast_ext
import cinecam as CC
import kit
import mfig
import sysui
import vfx
import w9
from w9 import TIKO, SISTER, KID, BILL, PASSER, LADY, WY, ss, _cam, lerp, Mt, My, Mx, Mz, Ms, stand, simple, price_tag, head_world
from r3d2 import MAT_EMIT, MAT_GLASS, MAT_MATTE
from h5 import SMALL

HERE = os.path.dirname(os.path.abspath(__file__))
MASTER = json.load(open(os.path.join(HERE, "vo", "master.json")))
WORDS = [w for l in MASTER["lines"] for w in l["words"]]          # absolute word times over the episode
DAD = w9.named(kit.DAD, "dad")
CLERK = cast_ext._fig("clerk", "#2E7D4F", "#2A2A30", "bun", mfig.C("#6B3A1E"), brows=mfig.C("#6B3A1E"),
                      torso_print=("plain",))
WORKER = cast_ext._fig("worker", "#E8A020", "#2B3A55", "bald", mfig.C("#3A2A1E"), acc=("postcap",),
                       brows=mfig.C("#3A2A1E"), torso_print=("plain",), face_extra=("mustache",))
BUTLER = cast_ext._fig("butler", "#1C1C22", "#1C1C22", "swept", mfig.C("#2A2A2A"), brows=mfig.C("#2A2A2A"),
                       torso_print=("shirt_tie",))
OWNER = w9.named(KID, "owner")

# acting faces: parameter mixes of existing features, mouths shut (QC rule: no teeth)
for _k, _v in {
        "_hope": dict(eo=1.1, es=1.06, ba=-9.0, by=0.09, mc=0.35, mo=0.0, mw=0.36, sk=0.0, pup=1.0),
        "_beam": dict(eo=0.0, hap=1.0, ba=-6.0, by=0.08, mc=0.95, mo=0.0, mw=0.46, sk=0.0),
        "_soft": dict(eo=0.0, hap=1.0, ba=-10.0, by=0.1, mc=0.55, mo=0.0, mw=0.34, sk=0.0),
        "_eager": dict(eo=1.2, es=1.1, ba=-10.0, by=0.1, mc=0.65, mo=0.0, mw=0.42, sk=0.0, pup=1.0),
        "_flat": dict(eo=0.72, ba=4.0, by=0.0, mc=-0.05, mo=0.0, mw=0.30, sk=0.0, pup=1.0),        # deadpan lids
        "_sly": dict(eo=0.7, ba=8.0, by=0.02, mc=0.45, mo=0.0, mw=0.36, sk=0.35, pup=1.0),         # a plan
        "_wide": dict(eo=1.3, es=1.15, ba=-14.0, by=0.14, mc=0.0, mo=0.0, mw=0.3, pup=1.0),
        "_awe": dict(eo=1.34, es=1.2, ba=-16.0, by=0.18, mc=0.0, mo=0.4, mw=0.28, round=1.0, pup=1.0),
        "_aghast": dict(eo=1.3, es=1.15, ba=-26.0, by=0.2, mc=-0.5, mo=0.0, mw=0.3, pup=1.0),
        "_hurt": dict(eo=0.92, ba=-17.0, by=0.07, mc=-0.35, mo=0.0, mw=0.34, sk=0.0, pup=1.0),
        "_proud": dict(eo=0.8, ba=4.0, by=0.02, mc=0.7, mo=0.0, mw=0.42, sk=0.0, pup=1.0),
        "_sing": dict(eo=0.0, hap=1.0, ba=-12.0, by=0.14, mc=0.3, mo=0.75, mw=0.3, round=1.0),     # Dad, eyes shut, "o"
        "_cringe": dict(eo=0.55, ba=-20.0, by=0.06, mc=-0.25, mo=0.0, mw=0.40, sk=0.5, pup=1.0),
        "_hide": dict(eo=0.75, ba=-8.0, by=0.06, mc=0.6, mo=0.0, mw=0.30, sk=0.4, pup=1.0),         # smile he fights
        "_greed": dict(eo=1.2, es=1.1, ba=-6.0, by=0.1, mc=0.9, mo=0.0, mw=0.5, sk=0.0, pup=1.0),
        "_scream": dict(eo=1.35, es=1.2, ba=-28.0, by=0.22, mc=-0.4, mo=1.0, mw=0.32, round=1.0, pup=1.0),
        "_kiss": dict(eo=0.0, hap=1.0, ba=-8.0, by=0.08, mc=0.2, mo=0.25, mw=0.14, round=1.0),
        "_strain": dict(eo=0.5, ba=12.0, by=-0.02, mc=-0.6, mo=0.0, mw=0.42, sk=0.0, pup=1.0),
}.items():
    mfig.FACE.setdefault(_k, _v)


def w(i, T0):
    """Shot-local start time of episode word i."""
    return WORDS[i]["start"] - T0


def word_t(text, T0, nth=0):
    """Shot-local start of the nth occurrence (after T0 - 0.3) of a word (case/punctuation-insensitive)."""
    key = "".join(c for c in text.lower() if c.isalnum())
    hits = [x["start"] for x in WORDS if "".join(c for c in x["text"].lower() if c.isalnum()) == key and x["start"] >= T0 - 0.3]
    return hits[nth] - T0


# ================================================================ poses
def kid(fig, t, faces, x, z, yaw, y=None, **kw):
    p = stand(t, SMALL, faces, x=x, y=WY if y is None else y, z=z, yaw=yaw)
    p.update(kw)
    return p


def adult(fig, t, faces, x, z, yaw, y=WY, **kw):
    p = simple(t, faces, x=x, z=z, yaw=yaw, y=y)
    p.update(kw)
    return p


def walk(fig, t, path, speed, face="neutral", t0=0.0, y=None, **kw):
    """Walk along path at speed; y = the set's floor height (street WY by default - pass VY/FY indoors and at the villa)."""
    p = w9.walker_pose(fig.name, t, path, speed, face, t0, y=y)
    p.update(kw)
    return p


def blend_pose(p0, p1, k):
    """Pose between two pose dicts (numbers interpolate; flags, callbacks and names switch at the midpoint)."""
    if k <= 0.0:
        return p0
    if k >= 1.0:
        return p1
    out = dict(p0 if k < 0.5 else p1)
    for key in set(p0) & set(p1):
        a, b = p0[key], p1[key]
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
            out[key] = a + (b - a) * k
    for key in set(p0) ^ set(p1):                      # a channel only one pose names: fade it in / out from 0
        v = p0.get(key, p1.get(key))
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            out[key] = v * ((1 - k) if key in p0 else k)
    return out


def lead_in(end, frm, speed, t_arr):
    """Start point on the line frm->end so that a walk at `speed` arrives at `end` exactly at t_arr (no jump when the
    shot switches from walking to standing)."""
    d = math.dist(end, frm)
    k = min(1.0, speed * t_arr / max(d, 1e-6))
    return (end[0] + (frm[0] - end[0]) * k, end[1] + (frm[1] - end[1]) * k)


def yaw_to(x, z, tx, tz):
    return math.degrees(math.atan2(tx - x, tz - z))


def K(t, keys):
    """[(t, value)] -> smooth (Hermite) value at t."""
    import acting
    return acting._hermite(keys, t)


def pose_seq(*keys, t0=0.0):
    """acting 'pose' move from absolute (t, pose-dict, hold) keys."""
    return (t0, "pose", dict(seq=tuple((k[0] - t0, k[1], k[2] if len(k) > 2 else 0.0) for k in keys), drift=0.08))


# ================================================================ camera
class Face:
    """Camera subject = a figure's EYES as posed in this shot (lean, pitch, walk), not a fixed world point and not its
    hat or cap. Sampled every 0.1 s from the shot itself and smoothed over +-0.15 s, so acting moves the frame
    but head bobs do not shake it. thirds=True puts the eyes on the upper third line of the 9:16 frame."""
    def __init__(self, who, thirds=True):
        self.who, self.thirds = who, thirds


def _face_track(F, dist, fov):
    import core
    drop = (math.tan(math.radians(fov) / 2) * dist / 3.0) if F.thirds else 0.0

    def eyes(shot, t):
        cache = shot.__dict__.setdefault("_face_cache", {})
        if F.who not in cache:
            ts = np.arange(0.0, shot.dur + 0.15, 0.1)
            P = []
            for u in ts:
                _, info = shot.scene(float(u))
                P.append((info[F.who][0]["Hm"] @ np.array([0, 0.25, 0.35, 1.0]))[:3] if F.who in info else None)
            good = [p for p in P if p is not None]
            P = [p if p is not None else good[0] for p in P]
            cache[F.who] = (ts, np.array(P))
        ts, P = cache[F.who]
        w = np.exp(-0.5 * ((ts - t) / 0.12) ** 2)                 # gaussian smoothing, stateless (parallel chunks)
        return (P * w[:, None]).sum(0) / w.sum()

    def fn(t):
        shot = core.ACTIVE
        if shot is None:
            return np.zeros(3)
        p = eyes(shot, t).copy()
        p[1] -= drop
        return p
    return fn


def cam(*segs, floor=None):
    """Review 20.12.: no permanent automatic rotation - SLOW_ORBIT becomes a held frame (STATIC) everywhere.
    A subject may be Face(who): the camera then frames that figure's eyes (see Face)."""
    out = []
    for s in segs:
        mode, kw = s[0], dict(s[4])
        if mode == "SLOW_ORBIT":
            mode = "STATIC"
            kw.pop("rate", None)
        subj = s[3]
        if isinstance(subj, Face):
            subj = _face_track(subj, kw.get("dist", 20.0), kw.get("fov", 40.0))
        out.append(CC.Seg(mode, s[1], s[2], subj, **kw))
    return CC.CineCam(out, floor=WY + 1.0 if floor is None else floor)


def cam_at(C, t):
    pos, tgt, fov = C(t)
    return _cam(list(pos), list(tgt), fov, 0.004)


# ================================================================ 2D helpers
FONT = w9.FONT


def label(img, cam_, world, text, size=54, col=(255, 255, 255), bg=(30, 30, 200), k=1.0, rot=0.0, scale=1.0):
    """A sign / sticker anchored to a world point (UI layer, always readable). col/bg are BGR."""
    if k <= 0:
        return img
    (x, y), z = cam_.world_to_screen(np.asarray(world, float))
    if z <= 0.2:
        return img
    return sticker(img, (x, y), text, size, col, bg, k, rot, scale)


def sticker(img, xy, text, size=54, col=(255, 255, 255), bg=(30, 30, 200), k=1.0, rot=0.0, scale=1.0, font=None):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(font or FONT, size)
    lines = text.split("\n")
    tw = max(f.getbbox(l)[2] - f.getbbox(l)[0] for l in lines)
    lh = int(size * 1.15)
    w_, h_ = int(tw + size * 0.9), int(lh * len(lines) + size * 0.5)
    im = Image.new("RGBA", (w_ + 16, h_ + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 10 + w_, 10 + h_], radius=size * 0.25, fill=(0, 0, 0, 80))
    d.rounded_rectangle([4, 4, 4 + w_, 4 + h_], radius=size * 0.25, fill=bg[::-1] + (255,), outline=(255, 255, 255, 255),
                        width=max(3, size // 12))
    for j, l in enumerate(lines):
        d.text((4 + w_ / 2, 4 + size * 0.25 + lh * (j + 0.5)), l, font=f, fill=col[::-1] + (255,), anchor="mm")
    a = np.asarray(im)
    spr = np.dstack([a[..., 2], a[..., 1], a[..., 0], a[..., 3]]).copy()
    pop = 1.0 + 0.2 * math.sin(math.pi * min(1.0, k)) * (k < 1)
    s = scale * (0.4 + 0.6 * min(1.0, k * 1.6)) * pop
    return w9._blit(img, spr, xy[0], xy[1], s, rot, min(1.0, k * 3))


def popk(t, t0, d=0.25):
    """0 before t0, rises to 1 over d (for sticker/label k)."""
    return max(0.0, min(1.0, (t - t0) / d)) if t >= t0 else 0.0


def speed_lines(img, centre, amt, seed=3, n=26, col=(255, 255, 255)):
    """Manga focus lines toward a centre (comedy beats)."""
    if amt <= 0:
        return img
    H, W_ = img.shape[:2]
    lay = np.zeros_like(img)
    rng = np.random.default_rng(seed)
    cx, cy = centre
    for k in range(n):
        a = rng.uniform(0, 2 * math.pi)
        r0 = rng.uniform(0.38, 0.55) * W_
        r1 = W_ * 1.4
        p0 = (int(cx + r0 * math.cos(a)), int(cy + r0 * math.sin(a)))
        p1 = (int(cx + r1 * math.cos(a)), int(cy + r1 * math.sin(a)))
        cv2.line(lay, p0, p1, col, int(rng.uniform(3, 9)), cv2.LINE_AA)
    return cv2.addWeighted(img, 1.0, lay, 0.55 * amt, 0)


def notes(img, xy, t, t0, n=4, sour=True, seed=1):
    """Floating music notes from a mouth; sour = crooked, wobbling, a little green (off-key)."""
    if t < t0:
        return img
    rng = np.random.default_rng(seed)
    for k in range(n):
        u = (t - t0 - k * 0.35) % 1.4
        if t - t0 < k * 0.35:
            continue
        x = xy[0] + 40 + 90 * u + 20 * math.sin(6 * u + k)
        y = xy[1] - 30 - 160 * u
        rot = (25 * math.sin(9 * u + k) if sour else 0) + rng.uniform(-10, 10)
        col = (120, 230, 170) if sour and k % 2 else (255, 255, 255)
        img = sticker(img, (x, y), "♪" if k % 2 else "♫", 64, col, (60, 60, 60), min(1.0, 3 * (1.4 - u)), rot, 0.9,
                      font="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return img


# ================================================================ props
BONE = (238, 230, 206)


def P_cups(sc, M_, n=40, owner="cups", cols=(4, 5), wob=0.0):
    """Paper coffee cups with lids, stacked in a tower: rows of `cols` x rows."""
    k, y = 0, 0.0
    while k < n:
        for i in range(cols[0]):
            for j in range(cols[1]):
                if k >= n:
                    break
                x = (i - (cols[0] - 1) / 2) * 1.25 + wob * math.sin(y * 1.3)
                z = (j - (cols[1] - 1) / 2) * 1.25
                C_ = M_ @ Mt(x, y + 0.85, z)
                sc.add("cyl", (0.5, 0.42, 1.7, 12), C_, (246, 242, 234), 0.5, owner=owner)
                sc.add("cyl", (0.52, 0.52, 0.5, 12), C_ @ Mt(0, -0.05, 0), (150, 92, 52), 0.5, owner=owner)   # sleeve
                sc.add("cyl", (0.56, 0.5, 0.2, 12), C_ @ Mt(0, 0.92, 0), (60, 50, 46), 0.4, owner=owner)       # lid
                k += 1
        y += 1.95


def P_dino(sc, M_, owner="dino", s=1.0):
    """Museum dinosaur skeleton (T-rex style), origin = middle of the spine, forward = +z. About 26 x 13 units."""
    B = M_ @ Ms(s)
    for i in range(17):                                              # spine: neck - back - tail
        u = i / 16.0
        z = 9.5 - 21.0 * u
        y = 2.4 * math.sin(math.pi * min(1.0, u * 1.4)) - 1.6 * max(0, u - 0.6) * 4 + 0.6
        r = 0.55 - 0.35 * u
        sc.add("sph", (), B @ Mt(0, y, z) @ Ms(r * 1.6, r * 1.7, r * 1.3), BONE, 0.45, owner=owner)
        if 3 <= i <= 9:                                              # ribs
            for sx in (-1, 1):
                sc.add("cyl", (0.12, 0.08, 3.2 - 0.18 * abs(i - 6), 6),
                       B @ Mt(sx * 0.9, y - 1.5, z) @ Mz(sx * 28) @ Mx(6), BONE, 0.4, owner=owner)
    sc.add("box", (1.6, 1.7, 3.6, 0.6), B @ Mt(0, 3.8, 11.2) @ Mx(-12), BONE, 0.45, owner=owner)          # skull
    sc.add("box", (1.3, 0.5, 2.8, 0.2), B @ Mt(0, 2.6, 11.6) @ Mx(10), BONE, 0.45, owner=owner)           # jaw
    for k in range(5):                                                                                       # teeth
        sc.add("cyl", (0.12, 0.0, 0.5, 5), B @ Mt(0.35 * (k % 2 * 2 - 1), 3.0, 10.4 + 0.5 * k), (250, 248, 240), 0.4, owner=owner)
    sc.add("sph", (), B @ Mt(0.55, 4.1, 11.6) @ Ms(0.35), (40, 34, 30), 0.4, owner=owner)                    # eye holes
    sc.add("sph", (), B @ Mt(-0.55, 4.1, 11.6) @ Ms(0.35), (40, 34, 30), 0.4, owner=owner)
    for sx in (-1, 1):                                                                                       # legs + tiny arms
        sc.add("cyl", (0.35, 0.25, 4.2, 8), B @ Mt(sx * 1.0, -2.2, -2.5) @ Mx(15), BONE, 0.45, owner=owner)
        sc.add("cyl", (0.25, 0.2, 3.4, 8), B @ Mt(sx * 1.0, -5.4, -2.0) @ Mx(-20), BONE, 0.45, owner=owner)
        sc.add("box", (0.8, 0.3, 1.6, 0.1), B @ Mt(sx * 1.0, -7.0, -1.3), BONE, 0.45, owner=owner)
        sc.add("cyl", (0.12, 0.1, 1.4, 6), B @ Mt(sx * 0.8, 1.2, 6.6) @ Mx(60), BONE, 0.45, owner=owner)


def P_volcano(sc, M_, s=1.0, glow=0.0, owner="volcano", face=0.0):
    """Stylized volcano: stepped cone, snow-free brown rock, a crater with lava (emissive when glow > 0). Height 10*s."""
    B = M_ @ Ms(s)
    rock = [(120, 86, 64), (104, 74, 56), (92, 64, 50), (80, 56, 46)]
    for k in range(4):
        r0, r1 = 7.0 - 1.4 * k, 5.6 - 1.4 * k
        sc.add("cyl", (r0, r1, 2.5, 24), B @ Mt(0, 1.25 + 2.5 * k, 0), rock[k], 0.6, MAT_MATTE, owner=owner)
    lava = tuple(int(c) for c in np.array((255, 120, 30)) * (0.45 + 0.55 * glow))
    sc.add("cyl", (1.45, 1.45, 0.3, 20), B @ Mt(0, 10.05, 0), lava, 0.3, MAT_EMIT if glow > 0.05 else MAT_MATTE, owner=owner,
           shadow=False)
    for a in range(6):                                                # lava streaks down the side (grow with glow)
        if glow <= 0.25:
            break
        ang = math.radians(30 + a * 57)
        L = 0.05 + 6.95 * min(1.0, (glow - 0.25) / 0.6)                 # grows out of the crater (no 1-unit pop)
        # 20.12.: lie ON the cone. Its surface is r(y) = 7 - 0.56 y (the 4 steps share one slope), i.e. 29.2 deg from vertical;
        # the old fixed 35 deg tilt at r = 2 + 0.45 L floated up to 2 units in front of the rock.
        th = math.atan(0.56)
        yc = 10.0 - 0.5 * L * math.cos(th)
        sc.add("box", (0.6, L, 0.25, 0.1), B @ My(math.degrees(ang)) @ Mt(0, yc, 7.0 - 0.56 * yc + 0.1) @ Mx(-math.degrees(th)),
               (255, 110, 24), 0.3, MAT_EMIT, owner=owner, shadow=False)
    if face > 0:                                                     # cartoon sleepy eyes on the cone (a "pet")
        for sx in (-1, 1):
            sc.add("sph", (), B @ Mt(sx * 1.4, 6.6, 3.9) @ Ms(0.55, 0.55 * face + 0.08, 0.3), (20, 20, 22), 0.4, owner=owner)


def P_cake(sc, M_, lit=1.0, owner="cake", t=0.0):
    sc.add("cyl", (2.4, 2.4, 1.6, 28), M_ @ Mt(0, 0.8, 0), (246, 220, 228), 0.5, owner=owner)
    sc.add("cyl", (2.5, 2.5, 0.35, 28), M_ @ Mt(0, 1.6, 0), (230, 90, 120), 0.5, owner=owner)
    sc.add("cyl", (1.7, 1.7, 1.2, 28), M_ @ Mt(0, 2.3, 0), (250, 244, 236), 0.5, owner=owner)
    for k in range(10):
        a = k / 10 * 2 * math.pi
        x, z = 1.3 * math.cos(a), 1.3 * math.sin(a)
        sc.add("cyl", (0.09, 0.09, 1.0, 6), M_ @ Mt(x, 3.4, z), [(80, 160, 240), (250, 200, 60), (120, 210, 120)][k % 3], 0.4,
               owner=owner)
        if lit > 0:
            fl = 0.9 + 0.15 * math.sin(t * 23 + k * 2.1)
            sc.add("sph", (), M_ @ Mt(x, 4.05, z) @ Ms(0.14, 0.3 * fl * lit, 0.14), (255, 200, 90), 0.3, MAT_EMIT, owner=owner,
                   shadow=False)


def P_cash(sc, M_, owner="cash"):
    """A brick of green banknotes with a paper band."""
    sc.add("box", (1.6, 0.9, 0.8, 0.05), M_, (96, 170, 92), 0.4, owner=owner)
    sc.add("box", (0.3, 0.95, 0.85, 0.02), M_, (240, 236, 220), 0.4, owner=owner)


def P_card(sc, M_, owner="card"):
    sc.add("box", (1.6, 0.06, 1.0, 0.05), M_, (226, 186, 60), 0.85, owner=owner)
    sc.add("box", (0.35, 0.07, 0.28, 0.02), M_ @ Mt(-0.45, 0.01, 0.1), (200, 200, 210), 0.9, owner=owner)


def P_table(sc, x, z, w=14.0, d=8.0, h=6.2, col=(206, 150, 96), cloth=(250, 246, 240), owner="env"):
    sc.add("box", (w, 0.5, d, 0.2), Mt(x, h, z), col, 0.4, owner=owner)
    sc.add("box", (w + 0.6, 0.12, d + 0.6, 0.05), Mt(x, h + 0.3, z), cloth, 0.4, MAT_MATTE, owner=owner)
    for sx in (-1, 1):
        for sz in (-1, 1):
            sc.add("box", (0.6, h, 0.6, 0.1), Mt(x + sx * (w / 2 - 0.8), h / 2, z + sz * (d / 2 - 0.8)), col, 0.4, owner=owner)


def tags(img, cam_, info, spec, t):
    """spec: [(name, text, sold, size)] - price tags over the named heads (missing figures are skipped)."""
    I = info.get("info", info)
    placed = []                                       # review 20.12.: tags never overlap - a crowded one is lifted
    for name, text, sold, size in spec:
        if name not in I:
            continue
        hw = np.asarray(head_world(info, name), float)
        spr = w9._tag_sprite(text, size)              # the real sprite size (SOLD hangs below: +60 %)
        w_ = spr.shape[1] + 16
        h_ = spr.shape[0] * (1.6 if sold > 0 else 1.0) + 8
        lift = 2.2                                    # 20.12.: CONTINUOUS push-up (the old 1.5-unit steps jumped = flicker)
        (x, y), z = cam_.world_to_screen(hw + np.array([0.0, lift, 0.0]))
        x = min(max(x, spr.shape[1] * 0.5 + 12), img.shape[1] - spr.shape[1] * 0.5 - 12)   # as price_tag clamps it
        if z > 0.2:
            (_, y1), _ = cam_.world_to_screen(hw + np.array([0.0, lift + 1.0, 0.0]))
            ppu = max(1.0, y - y1)                    # pixels per world unit at the head
            ty = y
            for px, py, pw, ph in placed:
                ox = (w_ + pw) / 2 - abs(x - px)      # horizontal overlap in px
                if ox <= 0:
                    continue
                oy = (h_ + ph) / 2 + 4 - (ty - py)    # only when this tag is not clearly BELOW the other one
                if oy <= 0:
                    continue
                k = min(1.0, ox / 40.0) * min(1.0, oy / 30.0)    # fades in over the overlap: no pop
                need = py - (h_ + ph) / 2 - 4
                if ty > need:
                    ty = ty + (need - ty) * k
            lift += (y - ty) / ppu
            y = ty
        img, _ = price_tag(img, cam_, hw, text, sold=sold, size=size, lift=lift, t=t)
        if z > 0.2:
            placed.append((x, y, w_, h_))
    return img


def free_stamp(img, xy, k):
    """Green FREE stamp (the release) - the counterpart of the red SOLD."""
    return sticker(img, xy, "FREE", 70, (255, 255, 255), (60, 170, 40), k, -10)
