"""EP009 package C - the park (writers/7_shotplan.md "Paket C", timeline writers/8_schnitt_EP009.md): P01, P02a-c, P03,
P04a, P04b, P06, P07a, P07b, P08a-c. Studio 05 (acting), 18.12.2026. Notes, intent per beat and measurements:
writers/5_acting_C.md.

Set: the EP008 park in daylight (w8.Park, night = False) with a new set_name, without the EP008 person-tree plates
(other world), plus a swing frame, the "PARKING - PRIVATE" sign and a sand patch. New props here: P_swing, P_dozer,
park_sign. P_mower (act9a.py) and P_musicbox (act9b.py) are built by the other packages: they are imported lazily
inside the functions and fall back to a simple placeholder while the file / function is missing.

Acting (System 3, acting.py V2): pose-to-pose sequences per figure and beat, faces feature by feature, gaze via
life2.gaze_keys; life2 only underneath. Tiko's hands on the swing chains are authored (lock), the chains run through
his hands (built after the figures, see scene()). Purple belongs to Grandma only (memory insert in P04b)."""
import math
import os
import sys

import numpy as np

import looks8_ref                       # noqa: F401  (adds the ep008 path, EP008 day look)
import looks8                           # noqa: E402
import core                             # noqa: E402
import film                             # noqa: E402
import kit                              # noqa: E402
import life2                            # noqa: E402
import acting                           # noqa: E402
import mfig                             # noqa: E402
import cast_ext                         # noqa: E402
import veg                              # noqa: E402
import cinecam as CC                    # noqa: E402
import w8                               # noqa: E402
import w9                               # noqa: E402
from w9 import TIKO, BILL, ss, _cam, lerp, Mt, My, Mx, Mz, Ms, simple, price_tag, head_world, P_cash, named   # noqa: E402
from mfig import DAD, GRANDMA           # noqa: E402
from r3d2 import MAT_GRASS, MAT_TILE, MAT_MATTE, MAT_EMIT   # noqa: E402
from yard3 import box                   # noqa: E402
from hk9r import P_blower, BILL_TAG, TK_SIZE, BILL_SIZE     # noqa: E402

SET_NAME = "ep9_park_day_v1"
MEM_SET = "ep9_park_day_v1"             # the memory nook (P04b) lives far away inside the same set
film.LOOK[SET_NAME] = looks8._DAY

# ================================================================ layout (park ground y = 0)
SW_X, SW_Z = 0.0, 10.0                  # swing frame centre; the top bar runs along x
BAR_Y = 14.5
SEAT_TOP = 1.5
TK_X = SW_X - 2.6                       # Tiko's seat (the other seat at +2.8 stays empty)
CH_HALF = 1.7                           # chains +-1.7 from the seat centre
CH_LEN = BAR_Y - SEAT_TOP
TK_SIT_Y = SEAT_TOP - 1.55
TK_YAW = 180.0                          # Tiko faces -z (toward the street, the dozer, the billionaire)
BILL_P = (-14.0, -2.0)
BILL_YAW = math.degrees(math.atan2(TK_X - BILL_P[0], SW_Z - BILL_P[1]))     # faces Tiko (~43 deg)
DOZ_X = TK_X
DOZ_STOP = -14.5                        # dozer origin when the blade stops ~1 m (10 units) before Tiko's feet
SIGN_P = (8.0, -44.0)
DAD_P = (22.0, 6.0)
DAD_YAW = math.degrees(math.atan2(TK_X - DAD_P[0], SW_Z - DAD_P[1]))
MEM = np.array([600.0, 0.0, 600.0])     # Grandma's memory nook (P04b insert), far outside the park
TAG_MAIN = TK_SIZE                      # Tiko's tag 68 px, the others 52 / 44 px in every shot (L7)
TAG_SMALL = 44

# acting-only face mixes for round 2 (parameters of existing face features, mouth shut = no teeth)
for _k, _v in {"_skeptic9": dict(eo=0.80, es=1.0, ba=6.0, by=0.0, mc=-0.05, mo=0.0, mw=0.32, sk=-0.35, asym=1.0),
               "_wide9": dict(eo=1.40, es=1.26, ba=-20.0, by=0.20, mc=-0.10, mo=0.0, mw=0.32, sk=0.0, pup=1.0),
               "_relief": dict(eo=1.26, es=1.16, ba=-17.0, by=0.13, mc=0.40, mo=0.0, mw=0.38, sk=0.0)}.items():
    mfig.FACE.setdefault(_k, _v)


def tiko_face(t=0.0, y=TK_SIT_Y, z=SW_Z):
    return (TK_X, y + 7.8, z)                  # mfig head matrix origin = eye line (measured 18.12.)


def bill_face():
    return (BILL_P[0], 7.8, BILL_P[1])


# ================================================================ lazy imports from the other packages
_FALLBACK = set()


def _lazy(mod, fn):
    """Function `fn` from act9a / act9b if it exists, else None (the caller draws a placeholder)."""
    try:
        if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), mod + ".py")):
            return None
        m = sys.modules.get(mod) or __import__(mod)
        return getattr(m, fn, None)
    except Exception:
        return None


def mower(sc, M_, owner="mower", run=0.0, t=0.0):
    f = _lazy("act9a", "P_mower")
    if f is not None:
        try:
            return f(sc, M_, owner=owner, run=run, t=t)
        except TypeError:
            return f(sc, M_)
    _FALLBACK.add("P_mower")             # placeholder: red deck, four wheels, black handle back toward -z local
    sc.add("box", (3.6, 1.4, 4.2, 0.4), M_ @ Mt(0, 1.4, 0), (200, 46, 40), 0.55, owner=owner)
    sc.add("box", (2.0, 1.0, 1.8, 0.3), M_ @ Mt(0, 2.5, 0.2), (40, 40, 44), 0.5, owner=owner)
    for sx in (-1.6, 1.6):
        for sz in (-1.6, 1.6):
            sc.add("cyl", (0.6, 0.6, 0.4, 12), M_ @ Mt(sx, 0.6, sz) @ Mz(90), (24, 24, 26), 0.4, owner=owner)
    for sx in (-1.3, 1.3):
        sc.add("cyl", (0.12, 0.12, 4.6, 6), M_ @ Mt(sx, 3.3, -3.4) @ Mx(-55), (30, 30, 34), 0.5, owner=owner)
    sc.add("cyl", (0.14, 0.14, 2.8, 6), M_ @ Mt(0, 4.6, -4.3) @ Mz(90), (30, 30, 34), 0.5, owner=owner)


def musicbox(sc, M_, glow=0.0, owner="musicbox"):
    f = _lazy("act9b", "P_musicbox")
    if f is not None:
        for kw in (dict(glow=glow, owner=owner), dict(owner=owner), {}):
            try:
                return f(sc, M_, **kw)
            except TypeError:
                continue
    _FALLBACK.add("P_musicbox")          # placeholder: wooden box, open lid, a little gold dancer on top
    sc.add("box", (4.0, 2.4, 3.0, 0.3), M_ @ Mt(0, 1.2, 0), (120, 70, 40), 0.5, owner=owner)
    sc.add("box", (4.0, 0.25, 3.0, 0.1), M_ @ Mt(0, 3.6, -1.6) @ Mx(-70), (140, 84, 48), 0.5, owner=owner)
    sc.add("cyl", (0.9, 0.9, 0.2, 18), M_ @ Mt(0, 2.5, 0), (210, 170, 70), 0.7, owner=owner)
    sc.add("cyl", (0.15, 0.3, 1.4, 8), M_ @ Mt(0, 3.3, 0), (230, 190, 90), 0.7, owner=owner)
    sc.add("sph", (), M_ @ Mt(0, 4.2, 0) @ Ms(0.35), (230, 190, 90), 0.7, owner=owner)


# ================================================================ props of this package
def P_swing(sc, owner="env"):
    """Swing frame (static part): A-frame legs at both ends, the top bar along x, a second (empty) seat."""
    steel, red = (60, 96, 150), (200, 60, 46)
    for sx in (-7.6, 7.6):
        for sz in (-3.4, 3.4):
            top, bot = np.array([SW_X + sx, BAR_Y, SW_Z]), np.array([SW_X + sx * 1.04, 0.0, SW_Z + sz])
            d = top - bot
            L = float(np.linalg.norm(d))
            pitch = math.degrees(math.atan2(d[2], d[1]))
            roll = math.degrees(math.atan2(d[0], math.hypot(d[1], d[2])))
            sc.add("cyl", (0.34, 0.34, L, 10), Mt(*((top + bot) / 2)) @ Mx(pitch) @ Mz(-roll), steel, 0.55, owner=owner)
        sc.add("cyl", (0.2, 0.2, 5.0, 8), Mt(SW_X + sx * 1.02, 4.0, SW_Z) @ Mx(90), steel, 0.55, owner=owner)
    sc.add("cyl", (0.42, 0.42, 16.4, 12), Mt(SW_X, BAR_Y, SW_Z) @ Mz(90), red, 0.5, owner=owner)
    xs = SW_X + 2.8                                                   # the empty seat, hanging still
    for s in (-1, 1):
        chain(sc, (xs + s * CH_HALF, BAR_Y, SW_Z), (xs + s * CH_HALF, SEAT_TOP + 0.1, SW_Z), owner=owner)
    sc.add("box", (3.8, 0.24, 1.5, 0.08), Mt(xs, SEAT_TOP - 0.12, SW_Z), (40, 40, 44), 0.6, owner=owner)


def chain(sc, a, b, owner="env", r=0.09):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = float(np.linalg.norm(d))
    if L < 1e-3:
        return
    yaw = math.degrees(math.atan2(d[0], d[2]))
    pitch = math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
    sc.add("cyl", (r, r, L, 6), Mt(*((a + b) / 2)) @ My(yaw) @ Mx(90 - pitch), (150, 150, 156), 0.8, owner=owner,
           shadow=False)


def seat_pos(ang):
    """Tiko's seat centre for a swing angle (deg, + = forward toward -z)."""
    a = math.radians(ang)
    return np.array([TK_X, BAR_Y - CH_LEN * math.cos(a), SW_Z - CH_LEN * math.sin(a)])


def P_seat(sc, ang, hands=None, owner="swing"):
    """Tiko's seat and its two chains; hands = (hand_r, hand_l) world points the chains run through (grip)."""
    s = seat_pos(ang)
    M_ = Mt(*s) @ Mx(-ang)
    sc.add("box", (3.8, 0.24, 1.5, 0.08), M_ @ Mt(0, -0.12, 0), (40, 40, 44), 0.6, owner=owner)
    for sg in (-1, 1):
        top = np.array([TK_X + sg * CH_HALF, BAR_Y, SW_Z])
        bot = (M_ @ np.array([sg * CH_HALF, 0.1, 0, 1.0]))[:3]
        h = None
        if hands is not None:
            h = hands[0] if (sg > 0) == (hands[0][0] > TK_X) else hands[1]   # the hand on this side
        if h is not None and np.linalg.norm(np.asarray(h)[[0, 2]] - top[[0, 2]]) < 3.6:
            chain(sc, top, h, owner)
            chain(sc, h, bot, owner)
        else:
            chain(sc, top, bot, owner)


def P_dozer(sc, x, z, yaw=0.0, blade=0.0, owner="dozer", driver_cab=True):
    """Bulldozer, forward = local +z, origin on the ground at the body centre. blade: nod of the blade (deg, + = up).
    Open cab (roof on four posts) so the driver is visible. Driver seat top at local y = 10.2 (figure y = 8.65)."""
    B = Mt(x, 0, z) @ My(yaw)
    yel, dark, steel = (238, 186, 30), (38, 38, 42), (90, 90, 96)
    for sx in (-5.3, 5.3):                                            # tracks
        sc.add("box", (3.2, 3.4, 19.0, 1.2), B @ Mt(sx, 1.7, -1.0), dark, 0.45, owner=owner)
        for wz in (-8.0, -3.5, 1.0, 5.5):
            sc.add("cyl", (1.25, 1.25, 3.3, 14), B @ Mt(sx, 1.7, wz) @ Mz(90), steel, 0.55, owner=owner)
    sc.add("box", (10.6, 4.6, 15.0, 0.6), B @ Mt(0, 5.6, -1.5), yel, 0.55, owner=owner)                 # body
    sc.add("box", (9.0, 3.4, 6.5, 0.5), B @ Mt(0, 9.4, -5.6), yel, 0.55, owner=owner)                   # engine hood
    sc.add("cyl", (0.45, 0.45, 4.2, 10), B @ Mt(3.0, 12.6, -6.8), dark, 0.5, owner=owner)               # exhaust
    sc.add("box", (7.4, 0.4, 7.0, 0.1), B @ Mt(0, 8.1, 2.0), (52, 52, 56), 0.5, owner=owner)            # cab floor
    sc.add("box", (3.2, 1.9, 2.6, 0.3), B @ Mt(0, 9.25, 1.0), dark, 0.5, owner=owner)                   # seat
    sc.add("box", (3.2, 3.2, 0.5, 0.2), B @ Mt(0, 11.6, -0.4), dark, 0.5, owner=owner)                  # backrest
    sc.add("box", (3.6, 2.0, 0.6, 0.2), B @ Mt(0, 9.5, 5.0), steel, 0.5, owner=owner)                   # dash
    for sx in (-3.5, 3.5):
        for sz in (-1.3, 5.3):
            sc.add("box", (0.4, 9.0, 0.4, 0.1), B @ Mt(sx, 12.7, sz), dark, 0.5, owner=owner)            # cab posts
    sc.add("box", (8.0, 0.5, 7.6, 0.2), B @ Mt(0, 17.4, 2.0), yel, 0.55, owner=owner)                   # cab roof
    sc.add("box", (2.2, 0.5, 0.5, 0.2), B @ Mt(-2.6, 17.9, 5.7), (250, 150, 30), 0.4, MAT_EMIT, owner=owner,
           shadow=False)                                                                                # beacon
    P = B @ Mt(0, 4.6, 6.0) @ Mx(-blade)                                                                # blade pivot
    for sx in (-5.6, 5.6):
        sc.add("box", (0.8, 0.9, 6.6, 0.2), P @ Mt(sx, 0.0, 2.6), steel, 0.5, owner=owner)              # push arms
    sc.add("box", (14.4, 5.0, 0.8, 0.4), P @ Mt(0, -1.6, 6.0) @ Mx(12), yel, 0.55, owner=owner)        # the blade
    sc.add("box", (14.6, 0.5, 1.2, 0.1), P @ Mt(0, -4.0, 6.4), (70, 70, 74), 0.6, owner=owner)          # cutting edge
    return B


def park_sign(sc, owner="env"):
    """'PARKING - PRIVATE' on a post, facing the swing (+z) and a little toward the playground."""
    x, z = SIGN_P
    sc.add("cyl", (0.3, 0.3, 11.0, 10), Mt(x, 5.5, z), (60, 60, 66), 0.6, owner=owner)
    Mb = Mt(x, 12.0, z) @ My(-12.0)
    sc.add("box", (9.4, 4.6, 0.3, 0.1), Mb, (24, 24, 28), 0.5, owner=owner)
    w8.tex_quad(sc, Mb, 9.0, 4.2, w8.sign_tex(("PARKING", "PRIVATE"), w=900, h=420, bg=(250, 250, 246), fg=(30, 60, 170),
                                             border=(30, 60, 170)), z=0.17, owner=owner)


def park9_set(sc):
    """EP008 park geometry (grass, path, hedge, lanterns, benches, lawn), its trees without plates (another world),
    a free lane in the middle (the dozer comes down it), the swing frame, a sand patch, the sign, the memory nook."""
    box(sc, -170, -0.8, -150, 170, 0.0, 70, (64, 128, 56), 0.4, MAT_GRASS, layer=0)
    box(sc, -170, -0.8, w8.PATH[0], 170, 0.12, w8.PATH[1], (196, 180, 146), 0.35, MAT_TILE, layer=0)
    sc.add("cyl", (13.0, 13.0, 0.22, 44), Mt(SW_X, 0.0, SW_Z), (214, 196, 150), 0.3, mat=MAT_TILE, layer=0)  # sand
    veg.hedge(sc, -170, -92, 170, -92, h=5.0, seed=8)
    for x, z, s, seed, _item, _plate, side in w8.ALLEY:
        if abs(x - DOZ_X) < 15 and z > -70:
            continue
        w8.ptree(sc, x, z, s, seed, side=side)
    for x, z in w8.LANTERNS:
        if abs(x - DOZ_X) > 12:
            w8.lantern(sc, x, z)
    w8.bench(sc, -30.0, 16.0, yaw=90.0, L=8.0)
    w8.bench(sc, 74.0, -12.0, L=8.0)
    veg.lawn_detail(sc, [(-90.0, -60.0, 90.0, -8.0), (-90.0, 3.0, 90.0, 30.0)], 0.1, 81,
                    avoid_boxes=[(-14, -4, 14, 24), (-12, -60, 8, -6)], flowers=0.04)
    P_swing(sc)
    park_sign(sc)
    # memory nook (P04b): warm wall, shelf, a window with lilac curtain light (Grandma's room) - closed box
    mx, my, mz = MEM
    sc.add("box", (40, 30, 1.0, 0.2), Mt(mx, 15, mz - 8), (196, 150, 110), 0.3, mat=MAT_MATTE)
    sc.add("box", (1.0, 30, 30, 0.2), Mt(mx - 18, 15, mz + 6), (190, 146, 108), 0.3, mat=MAT_MATTE)
    sc.add("box", (1.0, 30, 30, 0.2), Mt(mx + 18, 15, mz + 6), (190, 146, 108), 0.3, mat=MAT_MATTE)
    sc.add("box", (40, 1.0, 30, 0.2), Mt(mx, 0.0, mz + 6), (120, 80, 56), 0.4, mat=MAT_MATTE)
    sc.add("box", (40, 1.0, 30, 0.2), Mt(mx, 30.0, mz + 6), (200, 170, 140), 0.3, mat=MAT_MATTE)
    sc.add("box", (14, 1.0, 5.0, 0.2), Mt(mx, 5.0, mz - 2.0), (130, 84, 50), 0.5)                    # shelf / dresser
    sc.add("box", (14, 5.0, 4.6, 0.2), Mt(mx, 2.5, mz - 2.0), (110, 70, 42), 0.5)


# ================================================================ money
def _r(k, s):
    return (math.sin(k * 12.9898 + s * 4.1414) * 43758.5453) % 1.0


def falling_bills(sc, t, c, n=14, spread=(16.0, 10.0), top=20.0, speed=2.6, seed=0, owner="cash"):
    """Bills sinking slowly around c (x, z): they flutter down and wrap around (background money in the air)."""
    for k in range(n):
        r = [_r(k + 31 * seed, s) for s in range(1, 7)]
        x = c[0] + (r[0] - 0.5) * spread[0]
        z = c[1] + (r[1] - 0.5) * spread[1]
        y = top - ((speed * (0.7 + 0.6 * r[2]) * t + r[3] * top) % top)
        ph = r[4] * 6.28
        x += 1.2 * math.sin(3.0 * t + ph)
        rock = 35.0 * math.cos(3.0 * t + ph)
        P_cash(sc, Mt(x, y, z) @ My(r[5] * 360 + 40 * t) @ Mz(rock) @ Mx(0.5 * rock), owner=owner)


# ================================================================ base shot
class Park9(w8.Park):
    """The park in daylight with the swing (EP009). Shots define cast(t), CAM, more(sc, t), overlays."""
    set_name = SET_NAME
    night = False
    walter = None
    film = dict(focus="tiko")
    CAM = None
    tk_grip = True                       # the chains run through Tiko's hands

    def build_set(self, sc):
        park9_set(sc)

    def actors(self, t):
        self._t = t
        return kit._actors_lively(self, t)          # no EP008 head glances: gaze comes from life2.gaze_keys

    def scene(self, t):
        """core.Shot.scene, plus: the figures' hand positions are known before the props (chains through the hands)."""
        env = core.env_scene(self.set_name, self.build_set)
        sc = core.Scene()
        sc.static_count = len(env.prims)
        sc.prims, sc.decals, sc.texq = list(env.prims), list(env.decals), list(env.texq)
        info = {}
        for fig, p in self.actors(t):
            info[fig.name] = (core.build(sc, fig, p), p)
        self._info = info
        self.props(sc, t)
        return sc, info

    def props(self, sc, t):
        self.swing_props(sc, t)
        self.more(sc, t)

    def swing_ang(self, t):
        return 0.0

    def swing_props(self, sc, t):
        hands = None
        if self.tk_grip and "tiko" in getattr(self, "_info", {}):
            o = self._info["tiko"][0]
            hands = (np.asarray(o["hand_r"]), np.asarray(o["hand_l"]))
        P_seat(sc, self.swing_ang(t), hands)

    def camera(self, t):
        pos, tgt, fov = self.CAM(t)
        return _cam(list(pos), list(tgt), fov, 0.004)

    def tags(self, img, cam, info, t):
        return img

    def overlays(self, img, t, info):
        return self.tags(img, info["cam"], info.get("info", info), t)


def tk_sit(t, faces=(("neutral",),), ang=0.0, grip=True, **kw):
    """Tiko seated on his swing (faces -z). grip: both hands on the chains (authored arm angles, lock = acting keeps
    them; body, head and face come from acting)."""
    s = seat_pos(ang)
    p = simple(t, [(0.0, "neutral")], x=TK_X, y=s[1] - 1.55, z=s[2], yaw=TK_YAW, sit=True)
    p["lean"] = p.get("lean", 0.0) + 0.8 * ang
    if grip:
        p.update(ra=50.0, la=48.0, rbend=62.0, lbend=66.0, rsplay=4.0, lsplay=6.0, rh=-10.0, lh=10.0, lock_r=True,
                 lock_l=True)
    p.update(kw)
    return p


# folded arms for a minifig (arm test 18.12., c9_arms2 variant 2): forearms overlap low in front of the chest
# round 2 (QC M6): forearms horizontal and stacked, the hands tucked under the opposite upper arm (arm test r2c/arms2 #2)
CROSS = dict(ra=54.0, la=48.0, rbend=104.0, lbend=104.0, rsplay=-16.0, lsplay=-16.0, rroll=95.0, lroll=95.0, rh=-60.0,
             lh=60.0)


def tk_stand(t, u, x=TK_X, z=SW_Z, **kw):
    """Tiko between sitting (u = 0) and standing (u = 1): legs swing down, hips rise and move off the seat."""
    p = simple(t, [(0.0, "neutral")], x=x, y=lerp(TK_SIT_Y, 0.0, u), z=lerp(z, z - 1.6, u), yaw=TK_YAW,
               ground=False, rl=90.0 * (1 - u), ll=90.0 * (1 - u))
    p.update(kw)
    return p


def R(prof, **absolute):
    """Absolute arm angles -> offsets over the acting rest of a profile (body/head channels pass through)."""
    pr = acting.PROFILE[prof]
    rest = dict(pr["rest"])
    rest.setdefault("ra", 0.0)
    rest.setdefault("la", 0.0)
    rest["rbend"] = rest.get("rbend", 0.0) + 0.35 * 22.0
    rest["lbend"] = rest.get("lbend", 0.0) + 0.35 * 22.0
    rest["rsplay"], rest["lsplay"] = pr["splay"]
    out = {}
    for k, v in absolute.items():
        out[k] = v - rest.get(k, 0.0) if k in rest or k in ("rh", "lh", "rroll", "lroll") else v
    return out


def seq(t0, *keys):
    """[(t, pose, hold)] in shot time -> acting pose move starting at t0."""
    return (t0, "pose", dict(seq=tuple((k[0] - t0, k[1], k[2] if len(k) > 2 else 0.0) for k in keys), drift=0.06))


class Fix:
    """Hand-set camera: pos/tgt (optionally a second pos/tgt reached with smootherstep over the shot = slow drift)."""
    def __init__(self, pos, tgt, fov, t1=1.0, pos1=None, tgt1=None):
        self.p0, self.t0_, self.fov, self.t1 = np.array(pos, float), np.array(tgt, float), fov, t1
        self.p1 = np.array(pos1 if pos1 is not None else pos, float)
        self.q1 = np.array(tgt1 if tgt1 is not None else tgt, float)

    def __call__(self, t):
        u = ss(0.0, self.t1, t)
        return self.p0 + (self.p1 - self.p0) * u, self.t0_ + (self.q1 - self.t0_) * u, self.fov


def close(face, azim, elev, hvis, fov, frac=0.42, push=0.0, t1=1.0):
    """Close-up on a face: hvis = visible height (units), the face at `frac` of the frame height from the top;
    push = share of the distance the camera dollies in over the shot (slow-in/out)."""
    face = np.asarray(face, float)
    d = hvis / (2.0 * math.tan(math.radians(fov) / 2.0))
    a, e = math.radians(azim), math.radians(elev)
    back = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    up = np.array([-math.sin(a) * math.sin(e), math.cos(e), -math.cos(a) * math.sin(e)])
    tgt = face - up * (0.5 - frac) * hvis
    tgt1 = face - up * (0.5 - frac) * hvis * (1.0 - push)
    return Fix(tgt + back * d, tgt, fov, t1, pos1=tgt1 + back * d * (1.0 - push), tgt1=tgt1)


def cam_static(subject, dist, fov, azim, elev, t1, side=0.0, **kw):
    return CC.CineCam([CC.Seg("STATIC", 0.0, t1, subject, dist=dist, fov=fov, azim=azim, elev=elev, side=side, **kw)],
                      floor=0.6)


# ================================================================ P01  "Our park was going to be his parking lot."
class P01(Park9):
    """Wide from behind the swing: the frame big in the foreground, Tiko on his swing (back to us, left), the dozer
    comes down the lane toward the playground, the sign on the right. One small kick of the swing when he sees it.
    Tiko: 'what is that doing here?' - he straightens up, the swing gives one small kick (no anticipation), he stays."""
    name, dur = "P01", 1.80
    T_SEE = 0.45
    CAM = Fix((3.3, 7.0, 50.0), (-1.2, 9.5, -30.0), 36, 1.80, pos1=(3.3, 7.0, 50.0))      # R2: sign in frame (QC/Schnitt P01), static (a drift pushes the post onto the sign)
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, (DOZ_X, 8.0, -60.0))])})
    acting = dict(tiko=dict(moves=[seq(0.0, (0.30, dict(body_lean=-1.0)), (0.55, dict(body_lean=2.4, hpitch=-3.0,
                                                                                         pelvis_y=0.0)),
                                       (0.80, dict(body_lean=1.6, hpitch=-2.0), 0.9))],
                            faces=[(0.0, "neutral"), (0.5, ("_wide", 0.5), 0.4)]))

    def swing_ang(self, t):
        u = t - self.T_SEE
        return 0.0 if u < 0 else -3.2 * math.exp(-u / 0.55) * math.sin(u * 5.2)

    def cast(self, t):
        return [(TIKO, tk_sit(t, ang=self.swing_ang(t)))]

    def doz_z(self, t):
        return -64.0 + 6.0 * t

    def more(self, sc, t):
        P_dozer(sc, DOZ_X - 6.0, self.doz_z(t), 0.0, blade=2.0 * math.sin(t * 7.0))

    def tags(self, img, cam, I, t):
        if "tiko" in I:
            img, _ = price_tag(img, cam, head_world(I, "tiko"), "$0", size=TAG_MAIN, lift=2.0, t=t)
        return img


# ================================================================ P02  "Then he saw my tag. 'Zero? A freebie!'"
def bill_stand(t, faces=(("smug",),), **kw):
    p = simple(t, [(0.0, "smug")], x=BILL_P[0], z=BILL_P[1], yaw=BILL_YAW)
    p.update(kw)
    return p


class P02a(Park9):
    """Over Bill's shoulder (left foreground, back to us) onto Tiko on the swing. Bill: 'who is that?' - his head turns
    to the swing, finds the tag on 'tag' (0.70), the brows go up, he leans in a touch. Tiko: still, watching him."""
    name, dur = "P02a", 0.90
    CAM = Fix((-28.5, 11.0, -9.5), (-1.5, 7.5, 10.0), 30)
    life2 = dict(look={"tiko": "bill",
                       "bill": life2.gaze_keys([(0.0, (TK_X + 4.0, 7.0, SW_Z - 6.0)), (0.36, (TK_X, 12.5, SW_Z), 0.30)])},
                 cheat=False)                     # we see Bill's back: no cheat toward the lens (it flipped his head)
    acting = dict(bill=dict(moves=[seq(0.0, (0.34, dict(twist=-4.0, hroll=-2.0)),
                                       (0.66, dict(body_lean=-3.0, twist=-6.0, hpitch=-1.0, hroll=3.0)),
                                       (0.80, dict(body_lean=-3.6, twist=-6.0, hpitch=-1.2, hroll=3.5), 0.3))],
                            faces=[(0.0, "smug"), (0.66, ("_wide", 0.5), 0.25)]),
                  tiko=dict(intensity=0.6, moves=[seq(0.0, (0.5, dict(hroll=2.0, body_lean=0.6), 0.5))],
                            faces=[(0.0, "neutral"), (0.55, ("confused", 0.3), 0.4)]))

    def cast(self, t):
        return [(BILL, bill_stand(t)), (TIKO, tk_sit(t))]

    def tags(self, img, cam, I, t):
        img, _ = price_tag(img, cam, head_world(I, "tiko"), "$0", size=TAG_MAIN, lift=2.0, t=t)
        return img


class P02b(Park9):
    """Close on Bill: 'Zero?' - brows up, a little 'oh', then the eyes narrow (greed): the head tilts, chin down."""
    name, dur = "P02b", 0.50
    CAM = close(bill_face(), BILL_YAW - 22.0, 1.0, 7.5, 28, 0.40)
    life2 = dict(look={"bill": (TK_X, 12.0, SW_Z)})
    acting = dict(bill=dict(intensity=1.3, moves=[seq(-0.10, (0.06, dict(body_lean=1.5, hpitch=-3.0, hroll=-2.0)),
                                                      (0.30, dict(body_lean=-2.5, hpitch=2.0, hroll=5.0, twist=-3.0)),
                                                      (0.42, dict(body_lean=-3.0, hpitch=2.4, hroll=5.5, twist=-3.0), 0.2))],
                            faces=[(0.0, ("_wide", 0.8)), (0.24, "smug", 0.22)]))

    def cast(self, t):
        return [(BILL, bill_stand(t)), (TIKO, tk_sit(t))]

    def tags(self, img, cam, I, t):
        return img                       # his tag is above the frame in this close-up


class P02c(Park9):
    """The punchline from behind Tiko (back of his head in the foreground, the swing dead still): Bill throws his head
    back and laughs, one hand on the belly, the other points at the tag - out to the side, never in front of a face.
    Tiko does not move (contrast)."""
    name, dur = "P02c", 0.80
    CAM = Fix((15.0, 12.0, 19.0), (-10.0, 7.0, 2.0), 30)
    life2 = dict(look={"tiko": "bill", "bill": (TK_X, 12.5, SW_Z)}, calm={"tiko": [(0.0, 0.8)]}, cheat=False)
    acting = dict(bill=dict(intensity=1.5, moves=[seq(
        0.0,
        (0.10, R("bill", ra=6.0, la=10.0, rbend=30.0, lbend=40.0, body_lean=-2.0, hpitch=2.0)),          # inhale (antic.)
        (0.30, R("bill", la=72.0, ra=34.0, lbend=8.0, rbend=96.0, lsplay=34.0, rsplay=12.0, lh=10.0, rh=-20.0,
                 body_lean=7.0, hpitch=-9.0, hroll=4.0, twist=4.0)),                                      # head back, point
        (0.46, R("bill", la=70.0, ra=30.0, lbend=10.0, rbend=100.0, lsplay=34.0, rsplay=12.0, lh=10.0, rh=-20.0,
                 body_lean=4.5, hpitch=-5.0, hroll=3.0, twist=4.0)),
        (0.60, R("bill", la=71.0, ra=32.0, lbend=9.0, rbend=98.0, lsplay=34.0, rsplay=12.0, lh=10.0, rh=-20.0,
                 body_lean=6.5, hpitch=-8.0, hroll=4.0, twist=4.0), 0.2))],
        faces=[(0.0, "smug"), (0.12, ("laugh", 0.6), 0.12), (0.26, "laugh", 0.12)]),
        tiko=dict(intensity=0.4, moves=[], faces=[(0.0, "neutral")]))

    def cast(self, t):
        return [(BILL, bill_stand(t)), (TIKO, tk_sit(t))]

    def tags(self, img, cam, I, t):
        img, _ = price_tag(img, cam, head_world(I, "bill"), BILL_TAG, size=BILL_SIZE, lift=2.2, t=t)
        img, _ = price_tag(img, cam, head_world(I, "tiko"), "$0", size=TAG_MAIN, lift=2.0, t=t)
        return img


# ================================================================ P03  "So he got the money blower."
class P03(Park9):
    """Low behind Bill's hip, along the blower tube to Tiko small on his swing (depth). Bill hoists the blower from his
    side into both hands (0.0-0.5), a crooked grin in profile at the top of the frame; 'blower' (0.78): he braces, the
    nozzle kicks, the first bills spray. No hook repeat (no storm, no shot over Tiko's shoulder)."""
    name, dur = "P03", 1.40
    T_ON = 0.78
    CAM = close(bill_face(), BILL_YAW - 55.0, -8.0, 11.0, 30, 0.26, push=0.02, t1=1.40)     # low, nearly locked
    life2 = dict(look={"bill": (TK_X, 6.0, SW_Z), "tiko": "bill"})
    acting = dict(bill=dict(intensity=1.2, moves=[seq(0.0, (0.30, dict(body_lean=1.5, hpitch=-1.0)),
                                                      (0.56, dict(body_lean=-2.5, hpitch=1.5, hroll=3.0)),
                                                      (0.74, dict(body_lean=-1.0, hpitch=0.5, hroll=2.0)),
                                                      (0.86, dict(body_lean=-4.0, hpitch=2.0, hroll=3.0, pelvis_y=-0.04)),
                                                      (1.10, dict(body_lean=-3.0, hpitch=1.5, hroll=3.0), 0.3))],
                            faces=[(0.0, "smug"), (0.40, ("grin", 0.45), 0.35), (0.82, ("villain", 0.5), 0.3)]))

    def lift(self, t):
        return ss(0.05, 0.55, t)

    def cast(self, t):
        u = self.lift(t)
        on = ss(self.T_ON, self.T_ON + 0.08, t)
        kick = on * (2.4 * kit.M.noise(t, 71, 9.0) + 1.3 * kit.M.noise(t, 72, 17.0)) + 6.0 * math.exp(-((t - self.T_ON - 0.05) / 0.06) ** 2)
        pb = bill_stand(t)
        pb.update(ra=lerp(10.0, 56.0, u) + kick, rbend=lerp(20.0, 22.0, u), rsplay=lerp(14.0, -6.0, u),
                  la=lerp(4.0, 52.0, ss(0.2, 0.6, t)) + 0.8 * kick, lbend=lerp(20.0, 32.0, ss(0.2, 0.6, t)),
                  lsplay=lerp(22.0, -14.0, ss(0.2, 0.6, t)), lock_r=True, lock_l=True)
        pb["hold_r"] = kit.hold_world(P_blower, BILL_YAW + lerp(30.0, 0.0, u), (0.4, lerp(-1.5, 0.0, u), -0.4))
        return [(BILL, pb), (TIKO, tk_sit(t))]

    def more(self, sc, t):
        if t > self.T_ON:
            yaw = math.radians(BILL_YAW)
            noz = np.array([BILL_P[0] + 5.6 * math.sin(yaw), 6.2, BILL_P[1] + 5.6 * math.cos(yaw)])
            aim = np.array([TK_X, 5.5, SW_Z]) - noz
            aim /= np.linalg.norm(aim)
            for k in range(int((t - self.T_ON) * 40) + 1):
                u = t - self.T_ON - k / 40.0
                if u < 0:
                    continue
                p = noz + aim * (40.0 * u) + np.array([(_r(k, 1) - 0.5) * 6 * u, 4 * u - 6 * u * u, (_r(k, 2) - 0.5) * 6 * u])
                P_cash(sc, Mt(*p) @ My(_r(k, 3) * 360 + 500 * u) @ Mz(30 * math.sin(9 * u + k)), owner="cash")

    def tags(self, img, cam, I, t):
        img, _ = price_tag(img, cam, head_world(I, "tiko"), "$0", size=TAG_MAIN, lift=2.0, t=t)
        return img


# ================================================================ P04a  "The zero didn't move."
HIT_T = [0.0 + 0.045 * k for k in range(15)]


class P04a(Park9):
    """Close on Tiko with his $0 in the same picture. Bundles hit him and bounce off (chest, shoulder); he grips the
    chains, shoulders up, eyes shut (reflex, no anticipation). The tag rattles: ghost digits $1 / $5 (alpha 0.35)
    try to jump and fall back - the last frame before 'move' (0.75) is $0. 0.35 a blink, eyes up to the tag;
    0.75 'move': eyes back to Bill, mouth stays a small 'o'."""
    name, dur = "P04a", 1.20
    CAM = close(tiko_face(), 180.0 + 6.0, 4.0, 8.6, 30, 0.45)
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, (BILL_P[0], 7.0, BILL_P[1])), (0.40, (TK_X - 0.6, 16.0, SW_Z - 3.0), 0.22),
                                                (0.80, (BILL_P[0], 8.0, BILL_P[1]), 0.25)])})
    acting = dict(tiko=dict(moves=[seq(0.0, (0.06, dict(body_lean=4.0, hpitch=4.0, hroll=-3.0, pelvis_y=-0.05)),
                                       (0.14, dict(body_lean=5.0, hpitch=5.5, hroll=-3.5, pelvis_y=-0.06)),
                                       (0.40, dict(body_lean=3.5, hpitch=0.0, hroll=-2.0), 0.15),
                                       (0.80, dict(body_lean=1.0, hpitch=-1.0, hroll=1.5), 0.3))],
                            faces=[(0.0, ("sad", 0.5)), (0.36, ("_wide", 0.8), 0.25), (0.78, ("_wide", 0.5), 0.35)]))

    def cast(self, t):
        p = tk_sit(t)
        hits = sum(math.exp(-((t - h - 0.18) / 0.04) ** 2) for h in HIT_T)
        p["hpitch"] = p.get("hpitch", 0.0) + 2.0 * hits * (1 - ss(0.5, 0.8, t))
        if t < 0.34:                                                     # eyes shut while the money hits
            p["blink"] = 1.0
        return [(TIKO, p)]

    def more(self, sc, t):
        src = np.array([TK_X - 11.0, 6.5, SW_Z - 5.0])
        for k, h in enumerate(HIT_T):
            hit = np.array([TK_X + (_r(k, 1) - 0.5) * 4.4, 3.6 + _r(k, 2) * 2.2, SW_Z - 1.2])
            u = t - h
            if u < 0:
                continue
            if u < 0.18:
                p = src + (hit - src) * (u / 0.18) + np.array([0.0, 0.0, -1.5 * math.sin(math.pi * u / 0.18)])
                rock = 20.0
            else:
                v = u - 0.18
                vb = np.array([(_r(k, 3) - 0.5) * 14.0, 3.0 + 4.0 * _r(k, 4), 4.0 + 4.0 * _r(k, 5)])
                p = hit + vb * v + np.array([0.0, -18.0 * v * v, 0.0])
                p[1] = max(p[1], 0.1)
                rock = 40.0 * math.cos(8.0 * v + k)
            P_cash(sc, Mt(*p) @ My(_r(k, 6) * 360 + 300 * u) @ Mz(rock) @ Mx(0.6 * rock) @ Ms(0.8), owner="cash", n=3)
        falling_bills(sc, t, (TK_X, SW_Z + 9.0), n=8, spread=(18.0, 8.0), top=18.0, seed=1)

    def tags(self, img, cam, I, t):
        base = head_world(I, "tiko")
        shake = 4.0 * kit.M.noise(t, 5, 26.0) * (1 - ss(0.62, 0.72, t))
        for t0, txt in ((0.16, "$1"), (0.40, "$5")):                     # the digits try to jump ... and fall back
            u = (t - t0) / 0.24
            if 0 <= u < 1:
                img, _ = price_tag(img, cam, base, txt, size=TAG_MAIN, lift=0.5, t=t, alpha=0.35 * math.sin(math.pi * u),
                                   bob=-34.0 * math.sin(math.pi * u))
        img, _ = price_tag(img, cam, base, "$0", size=TAG_MAIN, lift=0.5, t=t, bob=shake)
        return img


# ================================================================ P04b  "Then it clicked. Grandma's music box."
class P04b(Park9):
    """Close-up, slow push-in. Round 2 (QC M5): the realization in four readable stages, then the memory.
    0.00 blank stare down (sad, the head low); 0.22 STUTZEN - a tiny head pull back, the eyes narrow for a beat, a blink;
    0.33 'clicked': eyes wide, brows up (_wide), the head lifts ~5 deg; 0.48 the gaze goes up and away (inside);
    0.64 a small breath out: shoulders sink, the brows relax, the mouth softens (_relief).
    'Grandma's' (0.76): dissolve 0.84-1.14 to the memory = the G02a shot itself replayed (Grandma holding the music box,
    its $0 glowing, the closed-mouth wink), slow push-in toward the box, a warm memory tint."""
    name, dur = "P04b", 1.90
    T_X, T_XD = 0.84, 0.30
    CAM = close(tiko_face(), 180.0 - 12.0, 3.0, 9.0, 26, 0.44, push=0.10, t1=1.90)
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, (TK_X + 1.5, 3.0, SW_Z - 18.0)),
                                                (0.30, (TK_X + 0.3, 8.0, SW_Z - 22.0), 0.08),
                                                (0.46, (TK_X - 9.0, 16.0, SW_Z - 14.0), 0.16)])},
                 calm={"tiko": [(1.00, 1.9)]})
    acting = dict(tiko=dict(intensity=1.0, moves=[seq(0.0,
                                                      (0.12, dict(body_lean=-1.0, hpitch=5.0, hroll=-1.0)),      # blank, head low
                                                      (0.24, dict(body_lean=-2.6, hpitch=3.0, hroll=-0.5)),      # stutzen: pull back
                                                      (0.40, dict(body_lean=-2.0, hpitch=-2.0, hroll=0.8, pelvis_y=0.03)),  # head lifts
                                                      (0.56, dict(body_lean=-1.8, hpitch=-3.0, hroll=1.5, pelvis_y=0.04)),  # up and away
                                                      (0.74, dict(body_lean=0.2, hpitch=-1.8, hroll=1.2, pelvis_y=0.0), 1.0))],  # breath out
                            # the blink of the take lands on the 'stutzen' (0.16-0.30), the eyes are wide by 'clicked' (0.33)
                            faces=[(0.0, ("sad", 0.35)), (0.14, ("_wide9", 1.0), 0.16), (0.64, ("_relief", 1.0), 0.24)]))

    def cast(self, t):
        return [(TIKO, tk_sit(t))]

    def more(self, sc, t):
        falling_bills(sc, t + 1.2, (TK_X, SW_Z + 12.0), n=12, spread=(26.0, 10.0), top=20.0, speed=1.8, seed=2)

    def memory(self, shape, t):
        """The memory insert: the G02a shot replayed (Grandma, the music box with its $0, the closed-mouth wink), a slow
        push-in toward the box and a warm memory tint (same images the viewer saw at 21.7 s = a readable match)."""
        import cv2
        import shots as _S
        g = _S.SHOTS.get("G02a")
        if g is None:
            return np.zeros(shape, np.uint8)
        u = min(1.0, max(0.0, (t - self.T_X) / (self.dur - self.T_X)))
        tm = 0.50 + 0.80 * u                                   # 0.50 -> 1.30: lid glows ("priceless" 0.62), looks up, winks 1.02
        img = g.frame(min(tm, g.dur - 1e-3))
        H, W = img.shape[:2]
        z = 1.0 + 0.10 * (u * u * (3 - 2 * u))                 # slow push toward the box / face line
        cx, cy = W * 0.5, H * 0.56
        M = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]])
        img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        f = img.astype(np.float32)                              # memory tint: warm, a soft vignette
        f = f * np.array([0.90, 0.98, 1.06], np.float32) + np.array([4, 8, 14], np.float32)
        yy, xx = np.ogrid[0:H, 0:W]
        v = 1.0 - 0.30 * np.clip((((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2), 0, 1)
        return np.clip(f * v[..., None], 0, 255).astype(np.uint8)

    def tags(self, img, cam, I, t):
        img, _ = price_tag(img, cam, head_world(I, "tiko"), "$0", size=TAG_MAIN, lift=0.5, t=t)
        k = ss(self.T_X, self.T_X + self.T_XD, t)
        if k > 0:
            m = self.memory(img.shape, t)
            if m.shape != img.shape:
                import cv2
                m = cv2.resize(m, (img.shape[1], img.shape[0]))
            img = (img.astype(np.float32) * (1 - k) + m.astype(np.float32) * k).astype(np.uint8)
        return img


def glow(img, xy, amt, r=120, col=(90, 190, 255)):
    """Soft warm glow around a screen point (BGR), additive."""
    import cv2
    if amt <= 0:
        return img
    H, W = img.shape[:2]
    yy, xx = np.ogrid[0:H, 0:W]
    d2 = ((xx - xy[0]) ** 2 + (yy - xy[1]) ** 2) / float(r * r)
    g = np.exp(-d2)[..., None] * amt
    out = img.astype(np.float32) + g * np.array(col, np.float32) * 0.9
    return np.clip(out, 0, 255).astype(np.uint8)


# ================================================================ P06  "Zero doesn't mean worthless. It means no number is big enough."
class P06(Park9):
    """One take, close and from below, warm: Tiko stands up from the swing with dignity. 0.0 head down, breath;
    0.3 chin up, the eyes set (decision); 0.35-1.0 he rises (forward lean first, then up, a small settle);
    1.05 a short head shake on 'worthless'; 1.6 'no number': the eyes go left to Bill (off frame), the head follows;
    2.3 'big': jaw set; 2.47 'enough': nothing moves, the tag pulses warm once."""
    name, dur = "P06", 3.10
    T_UP0, T_UP1 = 0.38, 1.00
    T_GLOW = 2.47
    tk_grip = False
    CAM = close(tiko_face(y=0.0, z=SW_Z - 1.6), 180.0 + 10.0, -12.0, 10.5, 26, 0.40, push=0.2, t1=3.10)
    film = dict(focus="tiko", lift=(0.03, 0.012, 0.0), gain=(0.97, 1.02, 1.10))
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, (TK_X, 2.0, SW_Z - 10.0)), (0.30, (TK_X + 1.0, 8.5, SW_Z - 25.0), 0.30),
                                                (1.60, (BILL_P[0], 9.0, BILL_P[1]), 0.40)])},
                 calm={"tiko": [(2.30, 3.10)]})
    acting = dict(tiko=dict(moves=[
        seq(0.0,
            (0.20, dict(body_lean=-4.0, hpitch=8.0, hroll=-2.0)),                                   # head down
            (0.34, dict(body_lean=-3.0, hpitch=1.0, hroll=-1.0)),                                   # chin up
            (0.55, dict(body_lean=-7.0, hpitch=-1.0, hroll=0.0)),                                   # lean forward (antic.)
            (0.95, dict(body_lean=3.0, hpitch=-3.5, hroll=1.0)),                                    # up, chest out
            (1.15, dict(body_lean=2.0, hpitch=-2.5, hroll=1.0)),                                    # settle
            (1.60, dict(body_lean=2.4, hpitch=-3.0, hroll=0.5, twist=4.0)),                         # toward Bill
            (2.30, dict(body_lean=2.6, hpitch=-4.0, hroll=0.0, twist=5.0), 0.8)),
        (1.02, "shake", dict(amp=0.6))],
        faces=[(0.0, ("sad", 0.35)), (0.30, ("determined", 0.4), 0.4), (1.10, ("determined", 0.55), 0.5),
               (2.25, ("determined", 0.7), 0.3)]))

    def up(self, t):
        return ss(self.T_UP0, self.T_UP1, t)

    def cast(self, t):
        u = self.up(t)
        p = tk_sit(t, grip=False) if u <= 0 else tk_stand(t, u)
        # the hands leave the chains as he rises and settle at his sides (authored, locked: acting does body + head)
        a = ss(self.T_UP0 + 0.05, self.T_UP1 + 0.15, t)
        grip = dict(ra=30.0, la=28.0, rbend=50.0, lbend=52.0, rsplay=6.0, lsplay=8.0, rroll=10.0, lroll=10.0, rh=-10.0,
                    lh=10.0)
        rest = dict(ra=7.0, la=3.0, rbend=34.0, lbend=24.0, rsplay=22.0, lsplay=24.0, rroll=16.0, lroll=14.0, rh=-14.0,
                    lh=8.0)
        p.update({k: lerp(grip[k], rest[k], a) for k in grip})
        p.update(lock_r=True, lock_l=True)
        return [(TIKO, p)]

    def swing_props(self, sc, t):
        u = self.up(t)
        back = -4.0 * ss(self.T_UP0 + 0.2, self.T_UP1, t) * math.exp(-max(0.0, t - self.T_UP1) / 0.6) * math.cos(
            max(0.0, t - self.T_UP1) * 4.5)
        hands = None
        if u < 0.35 and "tiko" in self._info:
            o = self._info["tiko"][0]
            hands = (np.asarray(o["hand_r"]), np.asarray(o["hand_l"]))
        P_seat(sc, back, hands)

    def more(self, sc, t):
        falling_bills(sc, t + 2.0, (TK_X, SW_Z + 12.0), n=10, spread=(24.0, 10.0), top=22.0, speed=1.4, seed=3)

    def tags(self, img, cam, I, t):
        pulse = math.exp(-((t - self.T_GLOW - 0.12) / 0.16) ** 2)
        img, xy = price_tag(img, cam, head_world(I, "tiko"), "$0", size=TAG_MAIN, lift=0.5, t=t,
                            scale=1.0 + 0.06 * pulse)
        if xy is not None:
            img = glow(img, xy, 0.25 + 0.75 * pulse, r=130)
        return img


# ================================================================ P07  "So I sat on my swing and said no."
class P07a(Park9):
    """Round 2 (QC M6): three-quarter front, full figure, the face readable. Tiko stands in front of his swing, a glance
    down/back at the seat (antic.), a small hop back onto it (hips up, legs swing forward, a little landing squash), the
    swing kicks back once; 0.50-0.74 the arms cross and stop hard (no fiddling), chin up toward the dozer."""
    name, dur = "P07a", 1.00
    T_SIT0, T_SIT1 = 0.16, 0.44
    tk_grip = False
    CAM = close(tiko_face(), 180.0 - 24.0, 6.0, 16.0, 30, 0.34)  # three-quarter front: the hop, the legs, the face
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, (TK_X - 4.0, 8.5, SW_Z - 30.0)), (0.04, (TK_X + 0.8, 1.0, SW_Z - 3.0), 0.16),
                                                (0.40, (DOZ_X + 1.0, 10.0, SW_Z - 34.0), 0.2)])},
                 calm={"tiko": [(0.85, 1.0)]}, cheat=False)
    acting = dict(tiko=dict(intensity=1.2, moves=[seq(
        0.0,
        (0.10, dict(body_lean=-1.0, hpitch=5.0, twist=-8.0, hroll=-3.0)),                               # look down at the seat
        (0.30, dict(body_lean=-6.0, hpitch=2.0)),                                                       # hop
        (0.48, dict(body_lean=2.0, hpitch=-1.0)),                                                       # lands
        (0.74, dict(body_lean=3.4, hpitch=-4.0, hroll=-2.0)),                                          # arms crossed, hard
        (0.80, dict(body_lean=3.0, hpitch=-3.6, hroll=-2.0), 0.4))],
        faces=[(0.0, ("determined", 0.5)), (0.55, ("determined", 0.85), 0.2)]))

    def sit(self, t):
        return ss(self.T_SIT0, self.T_SIT1, t)

    def swing_ang(self, t):
        u = t - self.T_SIT1
        return 0.0 if u < 0 else -5.0 * math.exp(-u / 0.45) * math.sin(u * 5.5)

    def cast(self, t):
        s = self.sit(t)
        if s >= 1:
            p = tk_sit(t, ang=self.swing_ang(t), grip=False)
        else:
            p = tk_stand(t, 1.0 - s)
        p["y"] = p["y"] + 0.9 * math.sin(math.pi * s) - 0.22 * math.exp(-((t - self.T_SIT1 - 0.06) / 0.06) ** 2)
        # the arms: hang (0.0), swing back a little as he drops (0.3-0.5), then fold - a fast move that stops hard
        a = ss(0.50, 0.74, t)
        k = a + 0.06 * math.exp(-((t - 0.78) / 0.05) ** 2)           # tiny overshoot = the hard stop
        drop = math.sin(math.pi * ss(0.20, 0.55, t))
        hang = dict(ra=6.0 - 10.0 * drop, la=4.0 - 8.0 * drop, rbend=30.0, lbend=24.0, rsplay=22.0, lsplay=24.0,
                    rroll=16.0, lroll=14.0, rh=-14.0, lh=8.0)
        kb = ss(0.48, 0.64, t) + 0.06 * math.exp(-((t - 0.78) / 0.05) ** 2)   # elbows/roll lead: forearms come forward
        for kk in hang:                                                         # first, then cross (hands stay out of the torso)
            kx = kb if kk in ("rbend", "lbend", "rroll", "lroll", "rh", "lh") else k
            p[kk] = lerp(hang[kk], CROSS[kk], min(1.0, kx)) + (CROSS[kk] - hang[kk]) * max(0.0, kx - 1.0)
        p.update(lock_r=True, lock_l=True)
        return [(TIKO, p)]

    def more(self, sc, t):
        P_dozer(sc, DOZ_X, -44.0 + 8.0 * t, 0.0, blade=1.5 * math.sin(t * 7.0))

    def tags(self, img, cam, I, t):
        img, _ = price_tag(img, cam, head_world(I, "tiko"), "$0", size=TAG_MAIN, lift=2.0, t=t)
        return img


def crossed(t):
    """Tiko seated with his arms crossed (P07b / P08c)."""
    p = tk_sit(t, grip=False)
    p.update(CROSS, lock_r=True, lock_l=True)
    return p


class P07b(Park9):
    """Round 2 (QC M6): the camera rides low on the front of the dozer, just behind the blade: the blade's top edge in
    the foreground (bottom of frame), Tiko frontal on his swing, arms crossed, looking up at the driver. The dozer brakes
    (the camera slows down, nods with the brake, dust rises at the blade) and stops; on 'no' (0.44) one slow head shake."""
    name, dur = "P07b", 0.80
    T_STOP = 0.42
    tk_grip = False

    def camera(self, t):
        z, nod = self.doz(t)
        pos = np.array([DOZ_X, 7.3 + 0.02 * nod, z + 7.2])     # centred: the chains pass beside the head
        tgt = np.array(tiko_face()) + np.array([0.0, -2.4 - 0.04 * nod, 0.0])
        return _cam(list(pos), list(tgt), 32, 0.004)
    life2 = dict(look={"tiko": (DOZ_X + 1.0, 14.0, DOZ_STOP + 1.0)}, calm={"tiko": [(0.0, 0.8)]})
    acting = dict(tiko=dict(moves=[seq(0.0, (0.28, dict(hy=0.0, hpitch=-2.0)), (0.46, dict(hy=-17.0, hroll=-1.5, hpitch=-2.0)),
                                       (0.64, dict(hy=15.0, hroll=1.5, hpitch=-2.0)), (0.80, dict(hy=-1.0, hpitch=-2.0)))],
                            faces=[(0.0, ("serious", 0.7))]))

    def cast(self, t):
        return [(TIKO, crossed(t))]

    def doz(self, t):
        u = min(t, self.T_STOP) / self.T_STOP
        z = DOZ_STOP - 6.0 * (1 - u) ** 2
        nod = 9.0 * math.exp(-max(0.0, t - self.T_STOP) / 0.18) * math.sin(max(0.0, t - self.T_STOP) * 16.0)
        return z, nod

    def more(self, sc, t):
        z, nod = self.doz(t)
        P_dozer(sc, DOZ_X, z, 0.0, blade=4.5 - 0.3 * nod)     # blade a little raised: its edge covers the soles
        u = t - self.T_STOP + 0.05
        if u > 0:                                                         # dust puff at the blade
            for k in range(14):
                r = [_r(k, s) for s in range(1, 5)]
                side = -1.0 if k % 2 else 1.0                              # beside the blade ends, not in front of the face
                c = np.array([DOZ_X + side * (3.5 + 4.0 * r[0]), 4.4 + 2.2 * r[1] * min(1.0, u * 3), DOZ_STOP + 14.5 + r[2] * 3.0])
                s_ = (0.3 + 0.6 * r[3]) * min(1.0, u * 3.0)
                sc.add("sph", (), Mt(*c) @ Ms(s_), (196, 182, 150), 0.2, owner="fx", shadow=False)

    def tags(self, img, cam, I, t):
        img, _ = price_tag(img, cam, head_world(I, "tiko"), "$0", size=TAG_MAIN, lift=0.5, t=t)
        return img


# ================================================================ P08  "Then Dad's tag dropped to zero. Then the bulldozer guy's. Then everyone's."
def falling_tag(img, cam, head, t, t_drop, before, sold=True, size=52, lift=2.2, dur=0.5):
    """A sold tag whose price runs down to $0 while the SOLD stamp comes off and falls (from t_drop over dur)."""
    u = (t - t_drop) / dur
    if u < 0:
        txt = before
    elif u < 1:
        try:
            v = float(before.replace("$", "").replace(",", ""))
        except ValueError:
            v = 50.0
        v *= (1 - u) ** 2.2
        txt = "$0" if v < 0.5 else (f"${v:,.2f}" if "." in before else f"${int(round(v)):,}")
    else:
        txt = "$0"
    img, xy = price_tag(img, cam, head, txt, size=size, lift=lift, t=t, scale=1.0 + 0.18 * math.exp(-((u - 1.0) / 0.12) ** 2))
    if sold and xy is not None:
        spr = w9._sold_sprite(int(size * 1.05))
        k = max(0.0, u + 0.25)
        fall = 0.0 if u < -0.25 else 260.0 * k * k
        a = 1.0 if u < 0.2 else max(0.0, 1.0 - (u - 0.2) / 0.6)
        if a > 0:
            sx = xy[0] + spr.shape[1] * 0.22 + 30.0 * k
            img = w9._blit(img, spr, sx, xy[1] + size * 0.95 + fall, 1.0, -14 - 60.0 * k, a)
    return img


class P08a(Park9):
    """Dad at the edge of the park with the mower (bought, '$49.99 SOLD'). 0.0 tense, fixed smile; 'dropped' (0.68)
    the price runs down, SOLD peels off and falls - he blinks, the shoulders let go; 'zero' (1.19) his hands leave the
    mower (the motor dies), he looks at Tiko (out left); 1.38 one quiet nod."""
    name, dur = "P08a", 1.45
    T_DROP = 0.68
    CAM = cam_static((DAD_P[0], 7.4, DAD_P[1]), 22.0, 36, DAD_YAW + 18.0, -3.0, 1.45, side=0.0)
    life2 = dict(look={"dad": life2.gaze_keys([(0.0, (DAD_P[0] - 2.0, 1.0, DAD_P[1] + 6.0)), (1.15, tiko_face(), 0.30)])})
    acting = dict(dad=dict(moves=[seq(0.0,
                                      (0.30, R("adult", ra=34.0, la=34.0, rbend=30.0, lbend=30.0, body_lean=-1.0,
                                               hpitch=2.0, pelvis_y=0.02), 0.3),
                                      (0.85, R("adult", ra=32.0, la=32.0, rbend=28.0, lbend=28.0, body_lean=-3.5,
                                               hpitch=3.5, hroll=-2.0, pelvis_y=-0.04)),                 # shoulders drop
                                      (1.25, R("adult", ra=8.0, la=6.0, body_lean=-2.0, hpitch=1.0, hroll=-1.0, twist=4.0)),
                                      (1.45, R("adult", ra=6.0, la=5.0, body_lean=-2.0, hpitch=1.0, twist=4.0))),
                                  (1.34, "nod", dict(amp=0.7))],
                           faces=[(0.0, ("smile", 0.8)), (0.78, ("_wide", 0.4), 0.2), (1.0, ("neutral", 0.8), 0.3),
                                  (1.28, ("smile", 0.35), 0.4)]))

    def cast(self, t):
        return [(DAD, simple(t, [(0.0, "smile")], x=DAD_P[0], z=DAD_P[1], yaw=DAD_YAW))]

    def more(self, sc, t):
        yaw = math.radians(DAD_YAW)
        mower(sc, Mt(DAD_P[0] + 6.6 * math.sin(yaw), 0.0, DAD_P[1] + 6.6 * math.cos(yaw)) @ My(DAD_YAW),
              run=1.0 - ss(1.15, 1.30, t), t=t)

    def tags(self, img, cam, I, t):
        return falling_tag(img, cam, head_world(I, "dad"), t, self.T_DROP, "$49.99", size=52)


DRIVER = named(mfig.WORKER, "driver")


class P08b(Park9):
    """The driver in the open cab ('$80 SOLD'). He reaches for the key and pulls it (the roar breaks off), 'guy's'
    (0.94) SOLD falls, $0; he sinks back in the seat, lets the air out and looks down at the kid on the swing."""
    name, dur = "P08b", 1.25
    T_DROP = 0.80
    CAM = close((DOZ_X, 8.65 + 7.8, DOZ_STOP + 1.0), 14.0, -6.0, 12.0, 34, 0.46)
    life2 = dict(look={"driver": life2.gaze_keys([(0.0, (DOZ_X + 0.6, 9.0, DOZ_STOP + 6.0)), (1.0, tiko_face(), 0.3)])})
    acting = dict(driver=dict(moves=[seq(0.0,
                                         (0.25, R("adult", ra=48.0, la=40.0, rbend=60.0, lbend=50.0, rsplay=10.0,
                                                  body_lean=-3.0, hpitch=4.0, twist=-3.0)),             # reach for the key
                                         (0.48, R("adult", ra=46.0, la=40.0, rbend=72.0, lbend=50.0, rsplay=10.0,
                                                  rh=-40.0, body_lean=-3.4, hpitch=4.5, twist=-3.0)),   # turn
                                         (0.66, R("adult", ra=30.0, la=36.0, rbend=86.0, lbend=50.0, rsplay=12.0,
                                                  body_lean=-1.0, hpitch=2.0)),                         # pull it
                                         (1.05, R("adult", ra=14.0, la=30.0, rbend=60.0, lbend=46.0, body_lean=7.5,
                                                  hpitch=5.0, hroll=3.0, pelvis_y=-0.05), 0.2))],       # sinks back
                              faces=[(0.0, ("serious", 0.7)), (0.90, ("_wide", 0.4), 0.2), (1.05, ("neutral", 0.8), 0.3)]))

    def cast(self, t):
        p = simple(t, [(0.0, "serious")], x=DOZ_X, y=8.65, z=DOZ_STOP + 1.0, yaw=0.0, sit=True)
        return [(DRIVER, p), (TIKO, crossed(t))]

    def more(self, sc, t):
        rum = 0.25 * kit.M.noise(t, 9, 30.0) * (1 - ss(0.55, 0.7, t))
        P_dozer(sc, DOZ_X, DOZ_STOP + rum * 0.2, 0.0)

    def tags(self, img, cam, I, t):
        return falling_tag(img, cam, head_world(I, "driver"), t, self.T_DROP, "$80", size=52, lift=0.8, dur=0.3)


# P08c: the crowd. (figure, name, x, z, price, sold, react delay)
TEACHER = named(mfig.TELLER, "teacher")
COP = named(mfig.COP, "cop")
MAYOR = named(cast_ext.CAST["mayor"], "mayor")
PASS1 = named(kit.PASSER1, "pass1")
PASS2 = named(kit.PASSER2, "pass2")
SIS = named(kit.SISTER, "sister")
KID = named(kit.KID, "kid")
CROWD = [(MAYOR, -12.0, 30.0, "$5,000", True), (COP, -6.0, 36.0, "$300", True), (TEACHER, 6.0, 34.0, "$120", True),
         (PASS1, 12.0, 27.0, "$40", False), (PASS2, -14.0, 22.0, "$65", False), (DAD, 9.0, 16.0, "$0", False),
         (SIS, 3.0, 23.0, "$0", False), (KID, 6.0, 25.0, "$7", False)]
BILL_C = (-14.0, -6.0)                     # Bill alone in the foreground of the wide (P08c)


class P08c(Park9):
    """High wide: the park full of people, the tags tip to $0 as a wave from the back (street side) toward Tiko's
    swing like dominoes; Tiko calm in the middle on his swing, arms crossed; Bill alone in the foreground with his
    blower, his tag unchanged. Each figure gives one small reaction, staggered (no sync)."""
    name, dur = "P08c", 1.10
    T_WAVE = 0.12
    CAM = Fix((-15.3, 44.2, -43.7), (TK_X, 6.0, 16.0), 42)
    life2 = dict(look={f.name: life2.gaze_keys([(0.0, None), (0.25 + 0.06 * i, tiko_face(), 0.35)])
                       for i, (f, *_r_) in enumerate(CROWD)} | {"bill": tiko_face()})
    acting = dict(intensity=0.8, **{f.name: dict(moves=[(0.30 + 0.07 * ((i * 3) % 8), "exhale", dict(amp=0.6))])
                                    for i, (f, *_r_) in enumerate(CROWD)},
                  bill=dict(moves=[(0.5, "startle", dict(amp=0.3))], faces=[(0.0, "smug"), (0.6, ("_wide", 0.5), 0.3)]))

    def cast(self, t):
        out = [(TIKO, crossed(t)), (DRIVER, simple(t, [(0.0, "neutral")], x=DOZ_X, y=8.65, z=DOZ_STOP + 1.0, yaw=0.0,
                                                   sit=True))]
        for f, x, z, *_ in CROWD:
            yaw = math.degrees(math.atan2(TK_X - x, SW_Z - z))
            out.append((f, simple(t, [(0.0, "neutral")], x=x, z=z, yaw=yaw)))
        by = math.degrees(math.atan2(TK_X - BILL_C[0], SW_Z - BILL_C[1]))
        pb = simple(t, [(0.0, "smug")], x=BILL_C[0], z=BILL_C[1], yaw=by)
        pb.update(ra=42.0, la=38.0, rbend=22.0, lbend=32.0, rsplay=-6.0, lsplay=-14.0, lock_l=True)
        pb["hold_r"] = kit.hold_world(P_blower, by, (0.4, 0.0, -0.4))
        out.append((BILL, pb))
        return out

    def more(self, sc, t):
        P_dozer(sc, DOZ_X, DOZ_STOP, 0.0)
        mower(sc, Mt(9.0 + 3.5, 0.0, 16.0 - 3.0) @ My(-130.0))

    def tags(self, img, cam, I, t):
        far = max(math.hypot(x - TK_X, z - SW_Z) for _, x, z, *_ in CROWD)
        for f, x, z, price, sold in CROWD:
            if f.name not in I:
                continue
            d = math.hypot(x - TK_X, z - SW_Z)
            td = self.T_WAVE + 0.40 * (1 - d / far)                     # back first, then toward the swing
            if price == "$0":
                img, _ = price_tag(img, cam, head_world(I, f.name), "$0", size=TAG_SMALL, lift=2.2, t=t)
            else:
                img = falling_tag(img, cam, head_world(I, f.name), t, td, price, sold=sold, size=TAG_SMALL, dur=0.22)
        if "driver" in I:
            img, _ = price_tag(img, cam, head_world(I, "driver"), "$0", size=TAG_SMALL, lift=2.2, t=t)
        img, _ = price_tag(img, cam, head_world(I, "bill"), BILL_TAG, size=BILL_SIZE, lift=2.2, t=t)
        img, _ = price_tag(img, cam, head_world(I, "tiko"), "$0", size=TAG_MAIN, lift=2.0, t=t)
        return img


SHOTS = [P01(), P02a(), P02b(), P02c(), P03(), P04a(), P04b(), P06(), P07a(), P07b(), P08a(), P08b(), P08c()]
