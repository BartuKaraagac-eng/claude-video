"""EP007 world: lights (night, vault, violet points), night sky, the vault under town hall, the square at night with the
town hall, shadow creatures that can bow, people, UI (violet system windows, level counter), memory inserts.
Reuses the EP004-EP006 helpers (paths below); figure designs (mfig) stay untouched."""
import copy
import math
import os
import sys
from functools import lru_cache

import cv2
import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EPS = os.path.dirname(_HERE)
for _d in ("ep006", "ep005", "ep004t5"):
    _p = os.path.join(_EPS, _d)
    if _p not in sys.path:
        sys.path.append(_p)

import r3d2            # noqa: E402
import core            # noqa: E402
import kit             # noqa: E402
import sysui           # noqa: E402
import vfx             # noqa: E402
import motion as M     # noqa: E402
import h5              # noqa: E402
import ep5u as E       # noqa: E402
import p1w             # noqa: E402
import p3h             # noqa: E402
import world5          # noqa: E402
import s6              # noqa: E402
import t2a             # noqa: E402
import t2b             # noqa: E402
import land2 as L2     # noqa: E402
import tiko_anim as TA  # noqa: E402
import mfig            # noqa: E402
import sets_ep as SE   # noqa: E402
from h5 import T, CAST  # noqa: E402
from kit import TIKO, SISTER, stand, lerp, Mt, My, Mx, Ms  # noqa: E402
from r3d2 import Mz, MAT_EMIT, MAT_GLASS, MAT_MATTE, MAT_TILE, MAT_BRICK  # noqa: E402

ss, key, _cam = T.ss, T.key, T._cam
spring, gaze = s6.spring, s6.gaze
WY = SE.WALK_Y                          # plaza / sidewalk top
MAYOR = CAST["mayor"]
AXEL = world5.AXEL
TIKO_NC = t2a.TIKO_NC
VIOLET = (255, 90, 210)                 # BGR
VIOLET_L = (0.75, 0.32, 1.0)            # linear-ish RGB for lights
CYAN_L = (0.35, 0.85, 1.0)

sysui.STYLES.setdefault("violet", dict(edge=(205, 120, 255), glow=(170, 60, 255), fill=(24, 6, 40), text=(248, 238, 255),
                                       accent=(235, 170, 255)))


def act(keys, t_end, seed, persona="tiko", lead="r", rest=None, breathe=1.0):
    return M.Act(keys, t_end=t_end, lead=lead, seed=seed, persona=persona, glances=False, rest=rest, breathe=breathe)


def with_points(base, points, **kw):
    """Copy of a Light with dynamic point lights (r3d2 V11) and optional changed attributes."""
    L = copy.copy(base)
    L.points = [p for p in points if p[2] > 1e-3]
    for k, v in kw.items():
        setattr(L, k, v)
    return L


# ------------------------------------------------------------------ lights and sky
L_NIGHT = r3d2.Light(key=(0.42, 0.62, -0.66), key_col=(0.55, 0.66, 1.0), key_i=1.15, fill=(-0.6, 0.3, 0.75), fill_col=(0.32, 0.36, 0.62),
                     fill_i=0.32, rim=(0.3, 0.35, -0.9), rim_col=(0.62, 0.72, 1.0), rim_i=1.25, sky=(0.12, 0.15, 0.3),
                     ground=(0.08, 0.07, 0.1), amb_i=0.62, env_top=(0.06, 0.08, 0.18), env_hor=(0.24, 0.24, 0.42),
                     env_bot=(0.05, 0.05, 0.07), exposure=0.9, shadow_extent=70)
L_VAULT = r3d2.Light(key=(-0.3, 0.9, 0.3), key_col=(0.7, 0.75, 0.9), key_i=0.55, fill=(0.6, 0.3, 0.7), fill_col=(0.3, 0.32, 0.5),
                     fill_i=0.22, rim=(0.2, 0.3, -0.9), rim_col=(0.7, 0.4, 1.0), rim_i=0.9, sky=(0.1, 0.1, 0.16), ground=(0.06, 0.05, 0.08),
                     amb_i=0.5, env_top=(0.1, 0.08, 0.16), env_hor=(0.22, 0.16, 0.32), env_bot=(0.04, 0.04, 0.05), exposure=0.95,
                     shadow_extent=60)
L_VAULT.shadow_softness = 2.2


def _night_sky(portal=0.0):
    top, hor, low = np.array([0.012, 0.016, 0.05]), np.array([0.09, 0.08, 0.2]), np.array([0.03, 0.03, 0.05])

    def f(cam, freeze=0.0):
        w, h = core.W // 4, core.H // 4
        yy, xx = np.mgrid[0:h, 0:w]
        rx, ry = (xx + 0.5) * 4 - core.W / 2, -((yy + 0.5) * 4 - core.H / 2)
        d = np.stack([rx / cam.fpx, ry / cam.fpx, np.ones_like(rx)], -1) @ cam.M
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        y = d[..., 1:2]
        c = np.where(y > 0, hor + (top - hor) * np.clip(y * 1.8, 0, 1) ** 0.6, hor + (low - hor) * np.clip(-y * 3, 0, 1))
        # stars: hash of the direction on a fine grid (fixed in the world, they move with the camera correctly)
        g = np.floor(d * 160.0)
        hsh = np.mod(np.sin(g[..., 0] * 12.9898 + g[..., 1] * 78.233 + g[..., 2] * 37.719) * 43758.5453, 1.0)
        star = (hsh > 0.9965) * (y[..., 0] > 0.05) * (0.5 + 0.5 * np.mod(hsh * 977.0, 1.0))
        c = c + star[..., None] * np.array([0.9, 0.92, 1.0]) * 1.4
        moon = np.array([0.45, 0.62, -0.64]); moon /= np.linalg.norm(moon)
        k = np.clip(d @ moon, 0, 1)[..., None]
        c = c + (k ** 2400) * np.array([2.2, 2.3, 2.6]) + (k ** 40) * np.array([0.05, 0.06, 0.12])
        if portal > 0:                                     # violet sky glow around the portal (centre above town hall)
            pd = np.array([0.0, 0.62, -0.78]); pd /= np.linalg.norm(pd)
            kp = np.clip(d @ pd, 0, 1)[..., None]
            c = c + (kp ** 6) * np.array([0.55, 0.12, 0.6]) * portal
        return cv2.resize(c.astype(np.float32), (core.W, core.H), interpolation=cv2.INTER_CUBIC)
    return f


SKY_NIGHT = staticmethod(_night_sky(0.0))


# ------------------------------------------------------------------ figures: the baker as a shadow, the mayor's statue
def _recolor(fig, name, body, skin, dark=None):
    f = copy.copy(fig)
    f.name = name
    dark = dark or body
    f.top = f.legs = f.arms = f.hips = f.feet = body
    f.hair_c, f.skin, f.brows, f.mouth_c = dark, skin, dark, dark
    f.torso_print, f.sole = (), None
    return f


SHADOW_BAKER = _recolor(CAST["chef"], "chef", (16, 12, 18), (20, 14, 22))       # same owner name: the badge stays on him
STONE = (150, 148, 142)
STATUE = _recolor(MAYOR, "statue", STONE, (158, 156, 150), (118, 116, 110))
STATUE.face_extra = ("mustache",)

# ------------------------------------------------------------------ the vault under town hall
VZ_BACK = -46.0          # back wall
VW = 34.0                # half width
VH = 30.0                # ceiling
TANKS = [(-18.0, -12.0), (18.0, -12.0), (-18.0, -22.0), (18.0, -22.0), (-18.0, -32.0), (18.0, -32.0)]
TANK_R, TANK_H = 3.0, 13.0
TABLET = (0.0, 9.0, VZ_BACK + 1.2)          # the old stone tablet: centre (x, y, z)
CONSOLE = (0.0, VZ_BACK + 8.0)              # the old console in front of the tablet (x, z)
STAIRS_TOP = (-24.0, VH, 20.0)
SCREENS = dict(x0=-30.0, x1=30.0, y0=14.0, y1=27.0, cols=8, rows=3)
TANK_LV = [30, 41, 18, 57, 9, 26]


def vault_set(sc):
    box = E.W4.box
    concrete, metal, dark = (52, 54, 60), (70, 74, 82), (26, 26, 30)
    box(sc, -VW, -0.4, VZ_BACK, VW, 0.0, 26.0, (40, 42, 48), 0.55, MAT_TILE)                      # floor
    box(sc, -VW, 0.0, VZ_BACK - 2.0, VW, VH, VZ_BACK, concrete, 0.3, MAT_BRICK)                  # back wall
    box(sc, -VW - 2.0, 0.0, VZ_BACK, -VW, VH, 26.0, concrete, 0.3, MAT_BRICK)                    # side walls
    box(sc, VW, 0.0, VZ_BACK, VW + 2.0, VH, 26.0, concrete, 0.3, MAT_BRICK)
    box(sc, -VW, VH, VZ_BACK, VW, VH + 1.0, 26.0, (30, 30, 34), 0.3)                              # ceiling
    for z in np.arange(VZ_BACK + 6.0, 26.0, 12.0):                                                 # ceiling beams
        box(sc, -VW, VH - 1.4, z - 0.7, VW, VH, z + 0.7, (44, 44, 50), 0.5)
    for x in (-VW + 1.0, VW - 1.0):                                                                # wall pillars
        for z in np.arange(VZ_BACK + 4.0, 24.0, 12.0):
            box(sc, x - 1.0, 0.0, z - 1.0, x + 1.0, VH, z + 1.0, (60, 62, 70), 0.4)
    # pipes along both side walls (two heights) and cable trays on the floor
    for side in (-1, 1):
        for y, r, col in ((22.0, 0.7, (92, 70, 56)), (24.0, 0.45, (70, 90, 96)), (5.0, 0.55, (80, 80, 86))):
            sc.add("cyl", (r, r, 70.0, 14), Mt(side * (VW - 2.2), y, -10.0) @ Mx(90), col, 0.75)
        for k, z in enumerate(np.arange(VZ_BACK + 3.0, 22.0, 8.0)):
            sc.add("box", (1.6, 1.0, 1.0, 0.1), Mt(side * (VW - 2.2), 22.0, z), (40, 40, 44), 0.6)
    rng = np.random.default_rng(71)
    cable_cols = [(20, 20, 24), (36, 26, 50), (24, 30, 46), (50, 30, 30)]
    for k in range(9):                                                                             # floor cables to the screens
        x = -26.0 + k * 6.5 + rng.uniform(-1, 1)
        for j in range(6):
            z0, z1 = VZ_BACK + 1.0 + j * 7.0, VZ_BACK + 1.0 + (j + 1) * 7.0
            xa = x + math.sin(j * 1.3 + k) * 1.4
            sc.add("cyl", (0.32, 0.32, 7.3, 8), Mt(xa, 0.32, (z0 + z1) / 2) @ Mx(90) @ Mz(8 * math.sin(j + k)),
                   cable_cols[k % 4], 0.55)
    # screen wall on the back wall (dark panels; the light and the text are dynamic)
    S = SCREENS
    cw, ch = (S["x1"] - S["x0"]) / S["cols"], (S["y1"] - S["y0"]) / S["rows"]
    box(sc, S["x0"] - 1.0, S["y0"] - 1.0, VZ_BACK, S["x1"] + 1.0, S["y1"] + 1.0, VZ_BACK + 0.6, dark, 0.6)
    for r in range(S["rows"]):
        for c in range(S["cols"]):
            cx, cy = S["x0"] + (c + 0.5) * cw, S["y0"] + (r + 0.5) * ch
            sc.add("box", (cw - 0.5, ch - 0.5, 0.2, 0.05), Mt(cx, cy, VZ_BACK + 0.75), (10, 40, 30), 0.85, mat=MAT_EMIT)
    # side consoles under the screens (the mayor's desk) and a chair
    for x in (-20.0, 20.0):
        box(sc, x - 7.0, 0.0, VZ_BACK + 2.0, x + 7.0, 4.4, VZ_BACK + 6.0, (50, 52, 58), 0.6)
        sc.add("box", (13.0, 0.3, 3.0, 0.05), Mt(x, 4.6, VZ_BACK + 4.0) @ Mx(-12), (30, 32, 36), 0.7)
        for k in range(7):
            sc.add("box", (0.6, 0.25, 0.4, 0.05), Mt(x - 5.4 + k * 1.8, 4.85, VZ_BACK + 3.6),
                   [(60, 60, 230), (60, 200, 90), (230, 190, 60)][k % 3], 0.6, mat=MAT_EMIT)
    # glass tanks with stored levels
    for k, (x, z) in enumerate(TANKS):
        sc.add("cyl", (TANK_R + 0.6, TANK_R + 0.8, 1.4, 32), Mt(x, 0.7, z), metal, 0.8)                     # base
        sc.add("cyl", (TANK_R + 0.6, TANK_R + 0.6, 1.0, 32), Mt(x, TANK_H + 1.9, z), metal, 0.8)            # cap
        for a in range(4):                                                                                  # metal ribs
            ang = a * math.pi / 2 + math.pi / 4
            sc.add("box", (0.4, TANK_H, 0.4, 0.05), Mt(x + math.cos(ang) * (TANK_R + 0.25), TANK_H / 2 + 1.4, z + math.sin(ang) * (TANK_R + 0.25)),
                   metal, 0.8)
        sc.add("cyl", (0.9, 0.9, 6.0, 12), Mt(x, TANK_H + 5.4, z), (50, 50, 56), 0.7)                      # pipe to the ceiling
        sc.add("box", (2.6, 1.1, 0.2, 0.05), Mt(x - math.copysign(TANK_R + 0.7, x) * 0.0, 3.0, z + TANK_R + 0.7), (24, 24, 28), 0.7)  # label plate
    # stairs down from the hatch (front left)
    n = 14
    for k in range(n):
        y = VH - (k + 1) * (VH / n)
        z0 = 22.0 - k * 2.2
        box(sc, -30.0, y - 0.6, z0 - 2.2, -20.0, y, z0, (66, 66, 72), 0.5)
    for k in range(0, n, 2):                                                                        # railing posts + rail
        y = VH - (k + 1) * (VH / n)
        z0 = 22.0 - k * 2.2 - 1.1
        sc.add("box", (0.3, 3.4, 0.3, 0.05), Mt(-20.0, y + 1.7, z0), (40, 40, 46), 0.6)
    ang = math.degrees(math.atan2(VH, n * 2.2))
    sc.add("box", (0.3, 0.3, math.hypot(VH, n * 2.2), 0.05), Mt(-20.0, VH / 2 + 3.0, 22.0 - n * 1.1) @ Mx(-ang), (60, 60, 66), 0.7)
    # the old part: a stone niche with the tablet and an old console of carved stone
    box(sc, -9.0, 0.0, VZ_BACK - 0.0, 9.0, 1.0, VZ_BACK + 4.0, (88, 80, 70), 0.3, MAT_MATTE)        # step
    box(sc, -6.0, 1.0, VZ_BACK + 0.2, 6.0, 17.0, VZ_BACK + 1.0, (96, 88, 78), 0.25, MAT_MATTE)       # tablet slab
    box(sc, -6.8, 16.6, VZ_BACK + 0.2, 6.8, 18.0, VZ_BACK + 1.6, (82, 74, 66), 0.25, MAT_MATTE)      # slab top
    box(sc, CONSOLE[0] - 3.0, 0.0, CONSOLE[1] - 1.6, CONSOLE[0] + 3.0, 4.2, CONSOLE[1] + 1.6, (90, 82, 72), 0.25, MAT_MATTE)  # pedestal
    sc.add("box", (5.0, 0.4, 2.6, 0.1), Mt(CONSOLE[0], 4.4, CONSOLE[1]) @ Mx(-14), (70, 64, 58), 0.3, mat=MAT_MATTE)


def tank_energy(sc, t, level=1.0, burst=0.0, owner="tank"):
    """Energy columns inside the tanks (dynamic: level 1 full ... 0 empty; burst > 0 the glass is gone)."""
    for k, (x, z) in enumerate(TANKS):
        h = TANK_H * max(0.02, level) * (0.92 + 0.08 * math.sin(t * 2.0 + k))
        pul = 1.0 + 0.25 * math.sin(t * 3.1 + k * 1.7)
        col = tuple(int(min(255 * 3, c * pul * (1 + burst))) for c in (230, 80, 255))
        sc.add("cyl", (TANK_R * 0.62, TANK_R * 0.7, h, 24), Mt(x, 1.4 + h / 2, z), (col[2], col[1], col[0]), 0.9, mat=MAT_EMIT,
               owner=owner, shadow=False)
        if burst < 0.5:
            sc.add("cyl", (TANK_R, TANK_R, TANK_H, 32), Mt(x, 1.4 + TANK_H / 2, z), (150, 120, 190), 0.98, mat=MAT_GLASS, owner="glass",
                   shadow=False)


def tank_lights(t, level=1.0, burst=0.0, amt=1.0):
    out = []
    for k, (x, z) in enumerate(TANKS):
        pul = 1.0 + 0.2 * math.sin(t * 3.1 + k * 1.7)
        out.append(((x, 7.0, z), VIOLET_L, 7.0 * amt * max(level, 0.15) * pul * (1 + 2 * burst), 30.0))
    return out


def screen_lights(on=1.0, col=CYAN_L):
    S = SCREENS
    return [((x, (S["y0"] + S["y1"]) / 2, VZ_BACK + 4.0), col, 4.5 * on, 40.0) for x in (-18.0, 0.0, 18.0)]


class Vault(kit.DShot):
    set_name = "ep7_vault_v1"
    sky = kit.SKY_IN
    shadow_center = (0, 0, -14)
    level, burst, screens_on = 1.0, 0.0, 1.0

    def build_set(self, sc):
        vault_set(sc)

    def state(self, t):
        """(tank level, burst, screens on) at shot time t - shots override for the decision / release."""
        return self.level, self.burst, self.screens_on

    def extra_points(self, t):
        return []

    @property
    def light(self):
        t = getattr(self, "_t", 0.0)
        lv, b, so = self.state(t)
        return with_points(L_VAULT, tank_lights(t, lv, b) + screen_lights(so) + self.extra_points(t))

    def actors(self, t):
        self._t = t
        return self.cast(t)

    def props(self, sc, t):
        lv, b, so = self.state(t)
        tank_energy(sc, t, lv, b)
        self.more(sc, t)

    def more(self, sc, t):
        pass

    def screens(self, img, cam, t, on=1.0, mode="levels", hl=None, red_frac=0.34):
        """Text on the screen wall: names + levels; one red column 'SENT TO SHADOWLAND'."""
        if on <= 0.02:
            return img
        S = SCREENS
        cw, ch = (S["x1"] - S["x0"]) / S["cols"], (S["y1"] - S["y0"]) / S["rows"]
        rng = np.random.default_rng(5)
        pick = np.random.default_rng(6).random(S["rows"] * S["cols"])
        pick[1] = 0.0                                      # the first red entry is always the same one
        f = cv2.FONT_HERSHEY_SIMPLEX
        names = ["M.GRUBER", "A.LOPEZ", "K.WEBB", "J.STONE", "R.MILLS", "T.HALE", "B.NAGY", "S.ORTIZ", "L.PARK", "D.ROSS",
                 "P.KHAN", "E.VOSS", "N.BELL", "O.REED", "C.WOLF", "H.MOSS", "F.LANE", "I.CRUZ", "G.HART", "Y.KIM", "U.COLE",
                 "V.DIAZ", "W.FOX", "Z.ROY"]
        ov = img.copy()
        for r in range(S["rows"]):
            for c in range(S["cols"]):
                cx, cy = S["x0"] + (c + 0.5) * cw, S["y0"] + (r + 0.5) * ch
                pa, zz = vfx.project(cam, np.array([[cx - cw * 0.42, cy + ch * 0.4, VZ_BACK + 0.9], [cx + cw * 0.42, cy - ch * 0.4, VZ_BACK + 0.9]]))
                if (zz <= 0.5).any():
                    continue
                x0, y0, x1, y1 = pa[0, 0], pa[0, 1], pa[1, 0], pa[1, 1]
                w = x1 - x0
                if w < 12:
                    continue
                k = r * S["cols"] + c
                lvl0 = int(rng.integers(8, 60))
                red = pick[k] < red_frac
                colr = (90, 90, 255) if red else (150, 240, 170)
                fs = w / 300.0
                th = max(1, int(fs * 2.2))
                cv2.putText(ov, names[k % len(names)], (int(x0 + w * 0.06), int(y0 + (y1 - y0) * 0.3)), f, fs * 1.05, colr, th, cv2.LINE_AA)
                txt = f"Lv.{lvl0} -> 0" if red else f"Lv.{lvl0}"
                cv2.putText(ov, txt, (int(x0 + w * 0.06), int(y0 + (y1 - y0) * 0.58)), f, fs * 1.2, colr, th, cv2.LINE_AA)
                if red:
                    cv2.putText(ov, "SHADOWLAND", (int(x0 + w * 0.06), int(y0 + (y1 - y0) * 0.86)), f, fs * 0.9, (120, 120, 255), th, cv2.LINE_AA)
        return cv2.addWeighted(ov, on, img, 1 - on, 0)


# ------------------------------------------------------------------ the square at night with the town hall
B = SE.BANK
PORTAL_C = np.array([0.0, 64.0, -16.0])
PORTAL_N = np.array([0.0, -0.18, 1.0])
PORTAL_UP = np.array([0.0, 1.0, 0.18])
PORTAL_R = 24.0
LAMPS = [(-30.0, 3.0), (30.0, 3.0), (-60.0, 3.0), (60.0, 3.0)]
STATUE_P = (17.0, 2.5)                  # the mayor's statue on its plinth (x, z), facing the street (on the sidewalk)
HATCH = (17.0, -3.2)                    # the hidden hatch behind it (x, z)
TC = (0.0, 1.0)                         # Tiko's spot for the climax on the town hall square (x, z)


def floor_y(z):
    """Ground height of the square: sidewalk/plaza (WALK_Y) until the curb, then the road."""
    return WY if z < SE.ROAD_Z0 - 0.8 else 0.0
PLINTH_H = 3.0
STEPS_Z = B["zf"] + 6.0                 # Tiko on the town hall steps


def square_extras(sc):
    """Town hall dress: a TOWN HALL sign over BANK, banners, a clock, steps, street lamps with glowing heads."""
    sb = sc.add("box", (19.0, 4.6, 0.5, 0.12), Mt(0, 23.6, B["zf"] + 0.75), (40, 34, 64), 0.7)
    SE.print_text(sc, sb, (-SE.text_width("TOWN HALL", 0.3) / 2, 23.6 - 3.5 * 0.3, B["zf"] + 1.01), (1, 0, 0), (0, 1, 0), "TOWN HALL", 0.3,
                  (236, 204, 96))
    for k in range(3):                                                                    # steps in front of the door
        E.W4.box(sc, -9.0 - k, WY, B["zf"] + 0.6 + k * 1.6, 9.0 + k, WY + 1.2 - k * 0.4, B["zf"] + 2.2 + k * 1.6, (210, 204, 190), 0.5)
    sc.add("cyl", (3.2, 3.2, 0.6, 32), Mt(0, 28.6, B["zf"] + 0.6) @ Mx(90), (236, 230, 214), 0.6)            # clock
    sc.add("cyl", (2.7, 2.7, 0.2, 32), Mt(0, 28.6, B["zf"] + 0.95) @ Mx(90), (250, 248, 236), 0.4, mat=MAT_EMIT)
    sc.add("box", (0.25, 2.0, 0.1, 0.02), Mt(0, 29.4, B["zf"] + 1.1), (30, 30, 30), 0.4)
    sc.add("box", (1.6, 0.25, 0.1, 0.02), Mt(0.7, 28.6, B["zf"] + 1.1), (30, 30, 30), 0.4)
    for x in (-21.5, 21.5):                                                               # banners
        sc.add("box", (4.0, 12.0, 0.3, 0.1), Mt(x, 17.0, B["zf"] + 0.9), (120, 30, 40), 0.5)
        sc.add("box", (2.0, 2.0, 0.1, 0.1), Mt(x, 18.0, B["zf"] + 1.1), (236, 200, 90), 0.6)
    for x, z in LAMPS:                                                                    # street lamps
        sc.add("cyl", (0.35, 0.45, 16.0, 12), Mt(x, 8.0 + WY, z), (30, 32, 36), 0.7)
        sc.add("cyl", (1.3, 0.6, 1.6, 16), Mt(x, 16.6 + WY, z), (30, 32, 36), 0.7)
        sc.add("sph", (), Mt(x, 15.6 + WY, z) @ Ms(1.0), (255 * 2, 214 * 2, 150 * 2), 0.5, mat=MAT_EMIT, shadow=False)


def statue_actor():
    x, z = STATUE_P
    return (STATUE, core.pose(t=0.0, x=x, y=WY + PLINTH_H + 0.4, z=z, yaw=0, face="smug", ra=150.0, rbend=20.0, rsplay=12.0, la=8.0,
                              lbend=40.0))


def statue(sc):
    """The stone plinth (+ gold plate) of the mayor's statue; the figure itself comes from statue_actor() in cast()."""
    x, z = STATUE_P
    E.W4.box(sc, x - 2.6, WY, z - 2.6, x + 2.6, WY + PLINTH_H, z + 2.6, (176, 172, 164), 0.35, MAT_MATTE)
    E.W4.box(sc, x - 3.0, WY + PLINTH_H, z - 3.0, x + 3.0, WY + PLINTH_H + 0.4, z + 3.0, (186, 182, 174), 0.35, MAT_MATTE)
    E.W4.box(sc, x - 1.6, WY + 1.0, z + 2.6, x + 1.6, WY + 2.0, z + 2.7, (230, 190, 80), 0.8)


def hatch(sc, o):
    """The hidden hatch: a dark opening with three steps going down, the stone plate slides aside (o 0 closed .. 1 open)."""
    x, z = HATCH
    if o > 0.01:
        sc.add("box", (4.6 * o, 0.04, 3.0, 0.02), Mt(x - 2.3 + 2.3 * o, WY + 0.02, z), (6, 4, 10), 0.2, mat=MAT_MATTE, shadow=False)
        for k in range(3):                                           # the top steps, lit violet from below
            w = 4.4 * o
            sc.add("box", (w, 0.05, 0.7, 0.02), Mt(x - 2.2 + w / 2, WY + 0.04, z - 1.0 + k * 0.8), (70 - 18 * k, 40 - 10 * k, 90 - 20 * k),
                   0.3, mat=MAT_EMIT if k == 0 else MAT_MATTE, shadow=False)
    sc.add("box", (4.8, 0.3, 3.2, 0.06), Mt(x + 4.6 * o, WY + 0.15, z), (178, 174, 166), 0.4, mat=MAT_TILE)


def lamp_lights(on=1.0, col=(1.0, 0.72, 0.42)):
    return [((x, 15.0 + WY, z), col, 3.0 * on, 34.0) for x, z in LAMPS]


_SKIES = {}


class Square(E.Town5):
    """The street / plaza at night: moonlight, warm street lamps, the town hall. portal(t) 0..1 opens the sky."""
    set_name = "ep7_square_night_v1"

    def build_set(self, sc):
        super().build_set(sc)
        square_extras(sc)

    def portal_amt(self, t):
        return 0.0

    def lamps_on(self, t):
        return 1.0

    def lamp_violet(self, t):
        """0 warm street lamps .. 1 the lamps burn violet (after the tanks burst)."""
        return 0.0

    def extra_points(self, t):
        return []

    def portal_glow(self, t):
        """How strongly the portal lights the square (default: as open as it is; EP007 scene 7 dims it)."""
        return self.portal_amt(t)

    @property
    def light(self):
        t = getattr(self, "_t", 0.0)
        pa = self.portal_glow(t)
        v = self.lamp_violet(t)
        pts = lamp_lights(self.lamps_on(t) * (1 + 0.6 * v), col=tuple(lerp(a, b, v) for a, b in zip((1.0, 0.72, 0.42), VIOLET_L)))
        if pa > 0:
            pts.append((tuple(PORTAL_C + PORTAL_N * 10.0), VIOLET_L, 9.0 * pa, 150.0))
        return with_points(L_NIGHT, pts + self.extra_points(t))

    @property
    def sky(self):
        pa = round(self.portal_amt(getattr(self, "_t", 0.0)), 2)
        if pa not in _SKIES:
            _SKIES[pa] = _night_sky(pa)
        return _SKIES[pa]

    def actors(self, t):
        self._t = t
        return self.cast(t)

    def props(self, sc, t):
        v = self.lamp_violet(t)
        if v > 0.02:
            for x, z in LAMPS:
                c = tuple(int(lerp(a, b, v)) for a, b in zip((510, 428, 300), (560, 180, 520)))
                sc.add("sph", (), Mt(x, 15.6 + WY, z) @ Ms(1.08), (c[2], c[1], c[0]), 0.5, mat=MAT_EMIT, shadow=False)
        self.more(sc, t)

    def more(self, sc, t):
        pass

    def draw_portal(self, img, cam, t, amt):
        if amt <= 0:
            return img
        img = vfx.portal(img, cam, t, PORTAL_C, PORTAL_N, PORTAL_UP, PORTAL_R, amt=amt, seed=7, void_world=_void_world)
        img = vfx.arcs(img, cam, t, PORTAL_C + PORTAL_N * 0.5, PORTAL_N, PORTAL_UP, PORTAL_R * min(1.0, amt * 1.1), n=6, amt=amt)
        img = vfx.particles(img, cam, t, n=260, seed=9, life=2.6, emit=vfx.emit_disk(PORTAL_C, (1, 0, 0), PORTAL_UP, PORTAL_R * 0.9,
                                                                                         PORTAL_R * 1.5),
                            swirl=(PORTAL_C, PORTAL_N, 1.6, 0.25), vel=tuple(PORTAL_N * 2.0), size=0.5, size_end=0.15,
                            cols=((0.0, (255, 170, 255)), (1.0, (200, 50, 160))), alpha=0.9 * amt, occlude=True)
        return img


def _void_world(dx, dy, r, t):
    """What you see through the portal: the shadow world's red horizon, black spires and many small eyes."""
    out = np.zeros(dx.shape + (3,), np.float32)
    hz = np.exp(-((dy - 0.12) / 0.12) ** 2) * np.clip(0.7 - r, 0, 1) * 2.2
    out += hz[..., None] * np.array([30, 40, 200], np.float32)
    rng = np.random.default_rng(3)
    for _ in range(40):
        ex, ey = rng.uniform(-0.45, 0.45), rng.uniform(-0.05, 0.35)
        on = 0.5 + 0.5 * math.sin(t * rng.uniform(1, 3) + rng.uniform(0, 6))
        d2 = (dx - ex) ** 2 + (dy - ey) ** 2
        out += (np.exp(-d2 / 0.00006) * 600 * on)[..., None] * np.array([60, 60, 255], np.float32)
    return out


# ------------------------------------------------------------------ shadow creatures that can bow
SHADE_COL = [(48, 34, 52), (62, 36, 40), (36, 40, 56), (70, 52, 44), (56, 30, 64), (40, 46, 40)]


def shade(sc, kind, x, y, z, yaw, s, t, bow=0.0, ph=0.0, f=1.0, col=(48, 34, 52), turn=1.0, owner="mon"):
    """A shadow creature at (x, y, z). bow 0..1: legs stay, the torso pivots forward at the hips and the head lowers
    (EP007 choreography). Builds the EP006 body plans, so the creatures look exactly like in Part 2."""
    Bm = Mt(x, y, z) @ My(yaw) @ Ms(s)
    if bow <= 1e-3:
        return L2.PLANS[kind](sc, Bm, t, ph, f, col, 0, turn)
    hip = {"brute": 3.2, "stalker": 10.0, "imp": 2.2, "gargoyle": 2.0}[kind]
    ang = {"brute": 38.0, "stalker": 55.0, "imp": 28.0, "gargoyle": 40.0}[kind] * bow
    n0 = len(sc.prims)
    eyes = L2.PLANS[kind](sc, Bm, t * (1 - 0.8 * bow), ph, f * (1 - 0.7 * bow), col, 0, turn)
    # pivot every primitive of the upper body around the hip axis (local x) - legs (below the hip) stay planted
    P = Bm @ Mt(0, hip, 0) @ Mx(ang) @ Mt(0, -hip, 0) @ np.linalg.inv(Bm)
    hip_w = (Bm @ np.array([0, hip, 0, 1.0]))[1]
    for i in range(n0, len(sc.prims)):
        cy = float(sc.prims[i][3][..., 1].mean())
        if cy < hip_w - 0.3 * s:                               # leg segment (centre below the hip): stays planted
            continue
        sc.prims[i] = _reprim(sc.prims[i], P)
    return [(P @ np.append(e, 1.0))[:3] for e in eyes]


def _reprim(pr, P):
    """Move a stored r3d2 primitive by P (4x4, world space): world faces (index 3) and the inverse model matrix
    (index 2, 3x4) that the shader uses for the analytic normals."""
    pr = list(pr)
    R, tr = P[:3, :3], P[:3, 3]
    pr[3] = pr[3] @ R.T + tr
    Mi4 = np.vstack([pr[2], [0.0, 0.0, 0.0, 1.0]])
    pr[2] = (Mi4 @ np.linalg.inv(P))[:3]
    return tuple(pr)


# ------------------------------------------------------------------ UI
def quest(img, title, lines, k, centre=(540, 560), style="violet", width=880, size=62):
    return sysui.window(img, title, lines, centre, k, style=style, width=width, size=size)


def big_text(img, txt, cy, size, k, fill=(255, 230, 255), stroke=(60, 10, 80), glow=(255, 80, 220), sw=8):
    """Centered big title with an outer glow (BGR in/out); k 0..1 fades/scales in."""
    from PIL import Image, ImageDraw
    if k <= 0:
        return img
    k = min(1.0, k)
    h, w = img.shape[:2]
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    s = 0.85 + 0.15 * (1 - (1 - k) ** 3)
    px = max(8, int(size * s))
    f = sysui.font(px)
    bb = d.textbbox((0, 0), txt, font=f, stroke_width=sw)
    while bb[2] - bb[0] > 0.88 * w and px > 8:                    # always inside the frame (and the safe area)
        px = int(px * 0.94)
        f = sysui.font(px)
        bb = d.textbbox((0, 0), txt, font=f, stroke_width=sw)
    xy = ((w - (bb[2] - bb[0])) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1])
    d.text(xy, txt, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=stroke + (255,))
    a = np.asarray(lay).astype(np.float32) / 255.0
    rgb = a[..., :3][..., ::-1] * 255.0
    al = a[..., 3:4] * k
    g = cv2.GaussianBlur(al, (0, 0), size * 0.25)[..., None] if al.ndim == 2 else cv2.GaussianBlur(al[..., 0], (0, 0), size * 0.25)[..., None]
    out = img.astype(np.float32)
    out = vfx.screen(out, g * np.array(glow, np.float32) * 1.4)
    out = out * (1 - al) + rgb * al
    return np.clip(out, 0, 255).astype(np.uint8)


def sigil(img, centre, size, amt, col=(255, 120, 235)):
    """The old symbol of the quest system (and of the prophecy stone): a crown of three spikes over an open eye.
    Drawn with a soft glow; amt 0..1. BGR colour."""
    if amt <= 0.02:
        return img
    cx, cy = centre
    s = size / 100.0
    lay = np.zeros_like(img)
    th = max(2, int(7 * s))
    crown = np.array([(-52, -6), (-40, -58), (-18, -24), (0, -70), (18, -24), (40, -58), (52, -6)], np.float32) * s
    cv2.polylines(lay, [np.int32(crown + (cx, cy))], False, col, th, cv2.LINE_AA)
    cv2.line(lay, (int(cx - 52 * s), int(cy - 6 * s)), (int(cx + 52 * s), int(cy - 6 * s)), col, th, cv2.LINE_AA)
    cv2.ellipse(lay, (int(cx), int(cy + 30 * s)), (int(50 * s), int(22 * s)), 0, 0, 360, col, th, cv2.LINE_AA)
    cv2.circle(lay, (int(cx), int(cy + 30 * s)), int(11 * s), col, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay.astype(np.float32), (0, 0), 9 * s + 1)
    out = vfx.screen(img.astype(np.float32), g * 1.6 * amt)
    m = (lay.max(-1, keepdims=True) > 0).astype(np.float32) * amt
    out = out * (1 - m) + lay.astype(np.float32) * 0.4 * m + np.array((255, 235, 255), np.float32) * 0.6 * m
    return np.clip(out, 0, 255).astype(np.uint8)


def _arrow_poly(c, d, length, width):
    d = np.asarray(d, np.float32); d /= np.linalg.norm(d) + 1e-6
    n = np.array([-d[1], d[0]], np.float32)
    c = np.asarray(c, np.float32)
    tip = c + d * length * 0.5
    base = c - d * length * 0.5
    neck = tip - d * length * 0.42
    pts = [base + n * width * 0.28, neck + n * width * 0.28, neck + n * width * 0.62, tip, neck - n * width * 0.62,
           neck - n * width * 0.28, base - n * width * 0.28]
    return np.int32(pts)


def arrow(img, centre, d, length, k, t, col=(255, 110, 230)):
    """A big glowing quest arrow (screen space), bobbing along its direction. k 0..1 pops it in."""
    if k <= 0.02:
        return img
    d = np.asarray(d, np.float32); d /= np.linalg.norm(d) + 1e-6
    c = np.asarray(centre, np.float32) + d * 18 * math.sin(t * 6.0)
    s = 0.6 + 0.4 * min(1.0, k)
    poly = _arrow_poly(c, d, length * s, length * 0.5 * s)
    lay = np.zeros_like(img)
    cv2.fillPoly(lay, [poly], col, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay.astype(np.float32), (0, 0), length * 0.08)
    out = vfx.screen(img.astype(np.float32), g * 1.5 * k)
    m = (lay.max(-1, keepdims=True) > 0).astype(np.float32) * min(1.0, k)
    out = out * (1 - m * 0.85) + np.array((255, 225, 255), np.float32) * m * 0.85
    cv2.polylines(lay, [poly], True, (255, 255, 255), 3, cv2.LINE_AA)
    return np.clip(out, 0, 255).astype(np.uint8)


def arrow_world(img, cam, pos, target_xz, t, size_world=3.2, col=(255, 110, 230)):
    """The quest arrow floating in the world at pos, pointing (on screen) toward the target (x, z) on the ground."""
    (x, y), z = cam.world_to_screen(np.asarray(pos, float))
    (tx, ty), tz = cam.world_to_screen(np.array([target_xz[0], pos[1], target_xz[1]]))
    if z <= 0.2:
        return img
    (x2, _), _ = cam.world_to_screen(np.asarray(pos, float) + cam.M[0] * size_world) if hasattr(cam, "M") else ((x + 80, y), 1)
    L_ = max(40.0, abs(x2 - x))
    d = (tx - x, ty - y) if tz > 0.2 else (1.0, 0.0)
    return arrow(img, (x, y), d, L_, 1.0, t, col)


def lv_big(img, xy, level, k, size=120, style="violet", alpha=1.0):
    """Big level badge at a screen point."""
    if k <= 0:
        return img
    return sysui.badge(img, t2b.FixedCam(*xy), np.zeros(3), level, lift=0.0, size=int(size * min(1.0, 0.7 + 0.3 * k)),
                       style=style, alpha=alpha * min(1.0, k * 2))


# ------------------------------------------------------------------ memory inserts (footage of Part 1 / Part 2)
@lru_cache(maxsize=4)
def _clip(path):
    cap = cv2.VideoCapture(path)
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out


class Memory(core.Shot):
    """A memory insert: frames of an already rendered shot of an earlier episode (exact continuity), graded as a memory
    (desaturated, warm-violet, soft vignette, slight blur and a slow push). src = (episode, shot id, start s, speed)."""
    set_name = "memory"
    src = ("ep006", "F02", 0.0, 1.0)

    def frame(self, t):
        ep, sid, t0, sp = self.src
        fr = _clip(os.path.join(_EPS, ep, "out", "shots", sid + ".mp4"))
        i = min(len(fr) - 1, max(0, int(round((t0 + t * sp) * 30))))
        img = fr[i]
        H, W_ = core.H, core.W
        if img.shape[:2] != (H, W_):
            img = cv2.resize(img, (W_, H), interpolation=cv2.INTER_AREA)
        z = 1.0 + 0.05 * t / max(self.dur, 0.1)
        M_ = cv2.getRotationMatrix2D((W_ / 2, H / 2), 0, z)
        img = cv2.warpAffine(img, M_, (W_, H), borderMode=cv2.BORDER_REFLECT)
        x = img.astype(np.float32)
        g = x @ np.array([0.114, 0.587, 0.299], np.float32)
        x = x * 0.35 + g[..., None] * 0.65
        x = x * np.array([1.05, 0.9, 1.0], np.float32) + np.array([18, 4, 14], np.float32)
        x = cv2.GaussianBlur(x, (0, 0), 1.2) * 0.4 + x * 0.6
        yy, xx = np.mgrid[0:H, 0:W_].astype(np.float32)
        v = 1 - 0.55 * np.clip(((xx - W_ / 2) / (W_ * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.55)) ** 2 - 0.3, 0, 1)
        x = x * v[..., None]
        return self.overlays(np.clip(x, 0, 255).astype(np.uint8), t, dict(info={}, cam=None))


# ------------------------------------------------------------------ the prophecy stone (relief + inscription)
SLAB = dict(x0=-6.0, x1=6.0, y0=1.0, y1=17.0, z=VZ_BACK + 1.03)
INSCRIPTION = ["THE WEAKEST", "WILL RULE", "THE FORGOTTEN"]


def _bower(cv, x, y, s, facing, k_bow=1.0):
    """A bowing shadow creature in the relief (filled carved shape): body bent toward `facing` (+1 right, -1 left)."""
    f = facing
    pts = np.array([(0, 0), (0, -46), (10 * f, -62), (34 * f, -58), (46 * f, -40), (40 * f, -30), (24 * f, -40), (12 * f, -30),
                    (12 * f, 0)], np.float32) * s + (x, y)
    cv2.fillPoly(cv, [np.int32(pts)], 255, cv2.LINE_AA)
    cv2.circle(cv, (int(x + 46 * f * s), int(y - 30 * s)), int(9 * s), 255, -1, cv2.LINE_AA)


@lru_cache(maxsize=2)
def tablet_canvas(w=600, h=800):
    """Two layers in slab space (h x w): relief (carved shapes) and inscription glyph masks (one per line)."""
    rel = np.zeros((h, w), np.uint8)
    cx = w // 2
    # crown of shadows over the tiny figure
    crown = np.array([(-70, 0), (-56, -70), (-26, -26), (0, -86), (26, -26), (56, -70), (70, 0)], np.float32) + (cx, 300)
    cv2.polylines(rel, [np.int32(crown)], False, 255, 9, cv2.LINE_AA)
    cv2.line(rel, (cx - 70, 300), (cx + 70, 300), 255, 9, cv2.LINE_AA)
    # the tiny figure (minifig outline) with a '1' over it
    cv2.circle(rel, (cx, 352), 22, 255, 6, cv2.LINE_AA)
    cv2.fillPoly(rel, [np.int32([(cx - 30, 380), (cx + 30, 380), (cx + 36, 440), (cx - 36, 440)])], 255, cv2.LINE_AA)
    cv2.rectangle(rel, (cx - 30, 442), (cx - 4, 490), 255, -1)
    cv2.rectangle(rel, (cx + 4, 442), (cx + 30, 490), 255, -1)
    cv2.putText(rel, "1", (cx - 12, 250), cv2.FONT_HERSHEY_DUPLEX, 1.4, 255, 4, cv2.LINE_AA)
    for k, (dx, s) in enumerate(((120, 1.15), (200, 1.0), (268, 0.85))):          # bowing shadows on both sides
        _bower(rel, cx - dx, 492, s, +1)
        _bower(rel, cx + dx, 492, s, -1)
    cv2.line(rel, (40, 500), (w - 40, 500), 255, 5, cv2.LINE_AA)                     # ground line
    for r in (0.0,):                                                                 # border
        cv2.rectangle(rel, (18, 18), (w - 18, h - 18), 255, 4)
    # the sigil (same as the quest windows) at the top
    sg = np.zeros((h, w, 3), np.uint8)
    sg = sigil(sg, (cx, 130), 95, 1.0, col=(255, 255, 255))
    sig = (sg[..., 0].astype(np.float32) / 255.0 > 0.6).astype(np.float32)
    lines = []
    for i, txt in enumerate(INSCRIPTION):
        m = np.zeros((h, w), np.uint8)
        fs = 1.45
        (tw, th), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_TRIPLEX, fs, 3)
        cv2.putText(m, txt, ((w - tw) // 2, 590 + i * 70), cv2.FONT_HERSHEY_TRIPLEX, fs, 255, 3, cv2.LINE_AA)
        lines.append(m.astype(np.float32) / 255.0)
    return rel.astype(np.float32) / 255.0, sig, lines


def draw_tablet(img, cam, t, relief=1.0, sig_k=0.3, text_k=0.0, glow=0.0, hide=("tiko", "mayor")):
    """Carve the relief + inscription onto the slab (homography), lit lines glow violet. text_k 0..3 lights the
    inscription line by line (letter wipe inside each line); sig_k 0..1 lights the sigil."""
    H, W_ = img.shape[:2]
    S = SLAB
    P = np.array([[S["x0"], S["y1"], S["z"]], [S["x1"], S["y1"], S["z"]], [S["x1"], S["y0"], S["z"]], [S["x0"], S["y0"], S["z"]]])
    xy, z = vfx.project(cam, P)
    if (z <= 0.3).any():
        return img
    rel, sig, lines = tablet_canvas()
    h, w = rel.shape
    Hm = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(xy))
    txt = np.zeros_like(rel)
    lit = np.zeros_like(rel)
    for i, m in enumerate(lines):
        u = np.clip(text_k - i, 0, 1)
        txt += m
        if u > 0:
            cut = int(w * (0.12 + 0.8 * u))
            mm = m.copy()
            mm[:, cut:] = 0
            lit += mm
    carve = np.clip(rel + sig + txt, 0, 1)
    glow_m = np.clip(rel * glow + sig * sig_k + lit, 0, 1)
    wc = cv2.warpPerspective(carve, Hm, (W_, H), flags=cv2.INTER_LINEAR)
    wg = cv2.warpPerspective(glow_m, Hm, (W_, H), flags=cv2.INTER_LINEAR)
    for name in hide:
        m = vfx.mask(name, H, W_)
        if m is not None:
            wc *= 1 - m
            wg *= 1 - m
    out = img.astype(np.float32)
    sh = cv2.GaussianBlur(wc, (0, 0), 1.2)
    out *= (1 - 0.55 * relief * sh)[..., None]                                         # carved grooves are darker
    hi = np.roll(sh, -2, axis=0) - sh                                                   # top-lit edge highlight
    out += (np.clip(hi, 0, 1) * 70 * relief)[..., None]
    if wg.max() > 0.01:
        g1 = cv2.GaussianBlur(wg, (0, 0), 2.0)[..., None]
        g2 = cv2.GaussianBlur(wg, (0, 0), 12.0)[..., None]
        out = vfx.screen(out, g1 * np.array((255, 150, 250), np.float32) * 1.4 + g2 * np.array((255, 70, 220), np.float32) * 0.9)
    return np.clip(out, 0, 255).astype(np.uint8)


def tank_labels(img, cam, burst=0.0):
    """'Lv.30' etc. on each tank's label plate (only plates facing the camera)."""
    if burst > 0.5:
        return img
    f = cv2.FONT_HERSHEY_SIMPLEX
    zs = vfx.scene_depth(*img.shape[:2])
    for k, (x, z) in enumerate(TANKS):
        pz = z + TANK_R + 0.81
        if cam.pos[2] < pz + 0.5:
            continue
        xy, zz = vfx.project(cam, np.array([[x - 1.2, 3.5, pz], [x + 1.2, 2.5, pz]]))
        if (zz <= 0.3).any():
            continue
        w = xy[1, 0] - xy[0, 0]
        if w < 14:
            continue
        txt = f"Lv.{TANK_LV[k]}"
        fs = w / 110.0
        (tw, th), _ = cv2.getTextSize(txt, f, fs, max(1, int(fs * 2)))
        cx, cy = (xy[0, 0] + xy[1, 0]) / 2, (xy[0, 1] + xy[1, 1]) / 2
        H_, W_ = img.shape[:2]
        if zs is not None and 0 <= int(cy) < H_ and 0 <= int(cx) < W_ and zs[int(cy), int(cx)] < float(zz.mean()) - 1.0:
            continue                                           # something (a figure) stands in front of the plate
        cv2.putText(img, txt, (int(cx - tw / 2), int(cy + th / 2)), f, fs, (200, 140, 255), max(1, int(fs * 2)), cv2.LINE_AA)
    return img


# ------------------------------------------------------------------ portraits (file photos on the screens)
class _Portrait(E.Town5):
    name, dur = "portrait", 1.0

    def __init__(self, fig, face, yaw=0.0):
        self.fig, self.face, self.yaw = fig, face, yaw

    def cast(self, t):
        return [(self.fig, core.pose(t=0.0, x=0.0, y=WY, z=40.0, yaw=self.yaw, face=self.face, ra=8.0, la=8.0))]

    def camera(self, t):
        return _cam([0.0, WY + 9.6, 55.0], [0.0, WY + 9.4, 40.0], 34, 0.0)


@lru_cache(maxsize=8)
def portrait(fig_name, face):
    """A head-and-shoulders photo of a cast figure (rendered once per process, then cached), as BGR uint8."""
    fig = {"chef": CAST["chef"], "chef_shadow": SHADOW_BAKER}.get(fig_name) or CAST[fig_name]
    keep = r3d2.render.keep_depth
    img = _Portrait(fig, face).frame(0.0)
    r3d2.render.keep_depth = keep
    h, w = img.shape[:2]
    return img[int(h * 0.20):int(h * 0.81), int(w * 0.05):int(w * 0.95)].copy()


def file_window(img, centre, width, k, photo, lines, title="FILE", style="red", shadow=0.0, t=0.0):
    """A level-control file: photo on the left, lines on the right. shadow 0..1 dissolves the photo into a shadow."""
    if k <= 0:
        return img
    cx, cy = centre
    s = width / 900.0
    ph_w, ph_h = int(300 * s), int(360 * s)
    img = sysui.window(img, title, [(" ", "")] * 5, (cx, cy), k, style=style, width=width, size=int(60 * s))
    if k < 0.6:
        return img
    p = cv2.resize(photo, (ph_w, ph_h), interpolation=cv2.INTER_AREA)
    if shadow > 0:
        sh = portrait("chef_shadow", "neutral")
        sh = cv2.resize(sh, (ph_w, ph_h), interpolation=cv2.INTER_AREA)
        yy = np.linspace(0, 1, ph_h)[:, None]
        gy, gx = np.mgrid[0:ph_h, 0:ph_w].astype(np.float32)
        n = vfx.sample_tex(vfx.noise_tex(4, 128), gx * 0.9, gy * 0.9)
        m = np.clip((shadow * 1.6 - (1 - yy) * 0.6 - n * 0.4) * 4, 0, 1)[..., None]
        edge = np.clip(1 - np.abs(m[..., 0] - 0.5) * 2, 0, 1)[..., None]
        p = (p * (1 - m) + sh * m + edge * np.array((255, 90, 230)) * 0.9).clip(0, 255).astype(np.uint8)
    x0, y0 = int(cx - width / 2 + 40 * s), int(cy - ph_h / 2 + 30 * s)
    H, W_ = img.shape[:2]
    if 0 <= y0 and y0 + ph_h <= H and 0 <= x0 and x0 + ph_w <= W_:
        img[y0:y0 + ph_h, x0:x0 + ph_w] = p
        cv2.rectangle(img, (x0, y0), (x0 + ph_w, y0 + ph_h), (90, 90, 255) if style == "red" else (255, 200, 120), max(1, int(3 * s)))
    from PIL import Image, ImageDraw
    pil = Image.fromarray(img[..., ::-1])
    d = ImageDraw.Draw(pil)
    tx = x0 + ph_w + int(40 * s)
    for i, (txt, kind) in enumerate(lines):
        col = {"accent": (255, 120, 120), "dim": (190, 170, 180), "violet": (240, 150, 255)}.get(kind, (255, 240, 240))
        fs = int((66 if i == 1 else 50) * s)
        f = sysui.font(fs)
        room = cx + width / 2 - 34 * s - tx        # keep every line inside the window frame
        while fs > 10 and d.textlength(txt, font=f) > room:
            fs = int(fs * 0.94)
            f = sysui.font(fs)
        d.text((tx, y0 + int((20 + i * 92) * s)), txt, font=f, fill=col)
    return np.asarray(pil)[..., ::-1].copy()
