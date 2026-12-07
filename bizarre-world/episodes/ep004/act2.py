"""EP004 act 2: the Daily Quest only he gets, three sit-ups, the penalty (a mountain of toys), Grandma, 'Arise',
the shadow toys clean up, the morning push-ups and the garage.

Same conventions as act1: authored cameras per shot, the system UI is a 2D overlay (engine/sysui.py, frames are BGR)."""
import math

import numpy as np

import gesture as G
import kit
from kit import TIKO, GRANDMA, DShot, stand, simple, smooth, lerp, hold_world
import sysui
import world4 as W
from act1 import ss, _cam, key, head_top, badges, xp_pop, level_burst, glow

BLUE_BGR = (255, 170, 60)          # glow colours for act1.glow (frames are BGR)
PURPLE_BGR = (255, 70, 150)


def yaw_to(a, b):
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))


def lying(t, faces, hip, yaw, L, **kw):
    """Minifig on its back / sitting up with the legs flat: the hip axle stays at `hip` (world), the body tilts back by L
    (0 = sitting upright, 90 = flat on the back) and the legs swing by 90 - L so they stay on the floor (or the mattress)."""
    a = math.radians(L)
    fx, fz = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    x, z = hip[0] + fx * 2.5 * math.sin(a), hip[2] + fz * 2.5 * math.sin(a)
    p = simple(t, faces, x=x, y=hip[1] - 2.5 * math.cos(a), z=z, yaw=yaw, lean=L, rl=90.0 - L, ll=90.0 - L, ground=False, still=True)
    p.update(kw)
    return p


# ---------------------------------------------------------------- sets
CRATE = dict(x0=-19.5, x1=-15.5, z0=1.0, z1=5.0, top=4.4)       # a big toy crate by the toy box (Grandma sits on it later)
GM_SEAT = ((CRATE["x0"] + CRATE["x1"]) / 2, (CRATE["z0"] + CRATE["z1"]) / 2)
SPOT = (-17.0, -2.0)                                             # his sit-up spot (hip), on the floor between the door and the rug


def crate(sc):
    C = CRATE
    W.box(sc, C["x0"], 0.0, C["z0"], C["x1"], C["top"] - 0.5, C["z1"], (46, 110, 190), 0.6)
    W.box(sc, C["x0"] - 0.15, C["top"] - 0.5, C["z0"] - 0.15, C["x1"] + 0.15, C["top"], C["z1"] + 0.15, (250, 196, 40), 0.6)


def under_door(sc, amt=1.0):
    """Blue light leaking under Grandma's door (clue 3: she still gets system windows)."""
    x = W.GMA_DOOR_X + 0.75
    sc.add("box", (0.25, 0.22, 6.6, 0.02), kit.Mt(x, 0.11, 0.0), (int(120 * amt), int(300 * amt), int(560 * amt)), 0.2,
           mat=W.MAT_EMIT, shadow=False)
    sc.add("box", (3.2, 0.03, 7.0, 0.01), kit.Mt(x + 1.7, 0.02, 0.0), (int(40 * amt), int(110 * amt), int(230 * amt)), 0.2,
           mat=W.MAT_EMIT, shadow=False)


class RoomNight(DShot):
    set_name = "ep4_room_n"
    light = W.L_NIGHT
    sky = W.SKY_NIGHT
    shadow_center = (-6, 0, -4)

    def build_set(self, sc):
        W.room_night(sc)
        crate(sc)
        under_door(sc)


class RoomPenalty(RoomNight):
    set_name = "ep4_room_mtn"

    def build_set(self, sc):
        super().build_set(sc)
        W.toy_mountain(sc, 1.0)


class RoomMorning(DShot):
    set_name = "ep4_room_m"
    light = W.L_DAYROOM
    sky = W.SKY_DAYROOM
    shadow_center = (2, 0, -2)

    def build_set(self, sc):
        W.room_day(sc)
        crate(sc)


# ---------------------------------------------------------------- S07: the Daily Quest
BED_HIP = (17.0, 4.95, -12.0)


class S07(RoomNight):
    """In bed: a big blue window slams open - DAILY QUEST. He sits up and squints at it."""
    name, dur = "S07", 4.4
    T_WIN = 0.7

    def cast(self, t):
        L = key(t, [(0.0, 34.0), (self.T_WIN + 0.1, 34.0), (self.T_WIN + 0.6, 4.0)])
        p = lying(t, [(0.0, "neutral"), (self.T_WIN + 0.05, "shock"), (2.4, "confused")], BED_HIP, -90, L,
                  ra=key(t, [(0.0, 10), (self.T_WIN + 0.1, 10), (self.T_WIN + 0.6, 34)]), la=12.0, hpitch=-8.0)
        if t < self.T_WIN:
            p["blink"] = 0.75                                       # sleepy
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-6.0, -4.0, k), 10.0, -12.0], [16.0, lerp(10.6, 10.2, k), -12.0], 40)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = badges(img, info, cam, [("tiko", 4, False)])
        k = (t - self.T_WIN) / 0.35
        return sysui.window(img, "DAILY QUEST", [("Push-ups: 0 / 100", ""), ("Sit-ups: 0 / 100", ""), ("Run: 0 / 10 km", ""),
                                                 ("Failure to complete will", "dim"), ("result in a PENALTY.", "accent")],
                            (540, 500), k, width=860, size=46)


# ---------------------------------------------------------------- S08: three sit-ups
REPS = [(0.25, 0.75, 1.15), (1.30, 1.85, 2.30), (2.45, 3.30, 3.75)]     # (start, top, back down)


class S08(RoomNight):
    """Sit-ups on the floor: one, two, thr-ee... flat. Counter 3 / 100."""
    name, dur = "S08", 4.0

    def lean(self, t):
        for a, top, b in REPS:
            if a <= t <= b:
                return lerp(90.0, 32.0, ss(a, top, t)) if t <= top else lerp(32.0, 90.0, ss(top, b, t))
        return 90.0

    def cast(self, t):
        L = self.lean(t)
        up = (90.0 - L) / 58.0
        faces = [(0.0, "determined"), (REPS[1][0], "angry"), (REPS[2][0], "terror"), (3.7, "sad")]
        p = lying(t, faces, (SPOT[0], 0.95, SPOT[1]), 90, L, ra=lerp(30, 80, up), la=lerp(30, 80, up), rbend=20.0, lbend=20.0,
                  hpitch=lerp(-18, 6, up))
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-3.0, -3.8, k), 13.0, lerp(-13.5, -12.5, k)], [SPOT[0] - 1.5, 2.0, SPOT[1]], 44, 0.003)

    def overlays(self, img, t, info):
        n = sum(1 for a, top, b in REPS if t >= top)
        img = sysui.window(img, "SIT-UPS", [(f"{n} / 100", "accent")], (540, 1560), t / 0.3, width=520, size=60)
        for a, top, b in REPS:
            if top <= t < top + 0.8:
                img = sysui.pop(img, (540, 1380), "+1", (t - top) / 0.8, size=70)
        return img


# ---------------------------------------------------------------- S09: midnight - quest failed - PENALTY (and a blue glow under Grandma's door)
class S09(RoomNight):
    """Midnight: the window turns red, the room turns red. Whip past him down the hall: blue light under Grandma's door."""
    name, dur = "S09", 3.6
    T_RED, T_WHIP = 0.35, 2.0

    def cast(self, t):
        L = key(t, [(0.0, 70.0), (0.3, 4.0)])
        p = lying(t, [(0.0, "sad"), (self.T_RED, "terror")], (SPOT[0], 0.95, SPOT[1]), 90, L, ra=lerp(10, 40, ss(0, 0.3, t)),
                  la=lerp(10, 40, ss(0, 0.3, t)), hpitch=-10.0)
        p["hy"] = 30.0 * ss(self.T_WHIP - 0.3, self.T_WHIP + 0.1, t)
        return [(TIKO, p)]

    def camera(self, t):
        w = ss(self.T_WHIP, self.T_WHIP + 0.35, t)
        z = ss(self.T_WHIP + 0.2, self.dur, t)
        tgt = np.array([lerp(SPOT[0], -51.0, w), lerp(6.0, 5.0, w), lerp(SPOT[1], 0.0, w)])
        return _cam([-5.5, 8.5, 3.0], tgt, lerp(44.0, lerp(20.0, 16.0, z), w), 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = W.red_grade(img, 0.55 * ss(self.T_RED, self.T_RED + 0.25, t))
        w = ss(self.T_WHIP, self.T_WHIP + 0.35, t)
        img = glow(img, cam, np.array([W.GMA_DOOR_X + 1.5, 0.3, 0.0]), 90, 1.3 * w, col=BLUE_BGR)
        if t < self.T_WHIP + 0.15:
            img = sysui.window(img, "00:00", [("Daily Quest failed.", ""), ("PENALTY QUEST", "accent")], (540, 380),
                               (t - self.T_RED) / 0.3 if t < self.T_WHIP - 0.2 else (self.T_WHIP + 0.15 - t) / 0.35, style="red",
                               width=780, size=54)
        return img


# ---------------------------------------------------------------- S10: the penalty - a mountain of toys
TK_STAND = (-19.5, -2.0)


class S10(RoomPenalty):
    """Reveal: a mountain of toys fills his room, Tiko tiny at its foot. 'Clean your room.'"""
    name, dur = "S10", 4.2

    def cast(self, t):
        p = stand(t, None, [(0.0, "shock"), (1.6, "terror")], x=TK_STAND[0], z=TK_STAND[1], yaw=90, extra=dict(hpitch=-22.0))
        p["ra"], p["la"] = 18.0, 18.0
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        u = ss(0.4, 3.4, t)
        return _cam([lerp(15.0, 14.0, k), 23.0, lerp(9.0, 8.0, k)], [lerp(3.0, TK_STAND[0] + 2.0, u), lerp(17.0, 3.0, u), lerp(-2.0, TK_STAND[1], u)], 50, 0.003)

    def overlays(self, img, t, info):
        img = W.red_grade(img, 0.22)
        return sysui.window(img, "PENALTY QUEST", [("Clean your room.", "")], (540, 330), (t - 0.9) / 0.35, style="red", width=760, size=56)


# ---------------------------------------------------------------- S11: one brick
TK_SIT = (-19.0, 0.95, -1.5)


def P_brick(sc, M, owner="env", col=(230, 57, 70)):
    sc.add("box", (1.6, 0.8, 0.8, 0.08), M, col, 0.8, owner=owner)
    for sx in (-0.4, 0.4):
        sc.add("cyl", (0.24, 0.24, 0.22, 10), M @ kit.Mt(sx, 0.5, 0), col, 0.8, owner=owner)


def tiko_floor(t, faces, brick=True, **kw):
    p = lying(t, faces, TK_SIT, -90, 0.0, ra=40.0, la=24.0, rbend=40.0, hpitch=10.0)
    p.update(kw)
    if brick:
        p["hold_r"] = hold_world(P_brick, -90, offset=(0, 0.2, 0))
    return p


class S11(RoomPenalty):
    """He sits at the foot of the mountain with one brick in his hand. Sighs."""
    name, dur = "S11", 3.6

    def cast(self, t):
        p = tiko_floor(t, [(0.0, "sad"), (1.4, "confused"), (2.4, "sad")])
        p["hpitch"] = key(t, [(0.0, 16.0), (1.2, 4.0), (2.2, -10.0), (3.0, 12.0)])      # looks at the brick, up the pile, back down
        p["hy"] = key(t, [(0.0, 0.0), (1.2, 0.0), (2.0, 30.0), (3.0, 0.0)])
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-29.5, -27.5, k), 6.2, -1.5], [-18.6, 6.8, -1.0], 42, 0.008)

    def overlays(self, img, t, info):
        img = W.red_grade(img, 0.12)
        return sysui.window(img, "PENALTY QUEST", [("Estimated time:", "dim"), ("97 years", "accent")], (540, 330),
                            (t - 1.4) / 0.35, style="red", width=620, size=50)


# ---------------------------------------------------------------- S12/S13: Grandma
GM_ROOT = (GM_SEAT[0] + 0.82, CRATE["top"] - 1.55, GM_SEAT[1])
GM_NEEDLES = np.array([GM_SEAT[0] - 2.4, CRATE["top"] + 2.9, GM_SEAT[1]])


def grandma_seat(t, faces, settle=1.0, **kw):
    p = simple(t, faces, x=GM_ROOT[0], y=GM_ROOT[1] + 0.6 * (1 - settle), z=GM_ROOT[2], yaw=-90, sit=True)
    p.update(ra=52.0, rbend=60.0, rsplay=24.0, la=52.0, lbend=60.0, lsplay=24.0, hpitch=8.0)
    p["lean"] = -6.0 * (1 - settle)
    p.update(kw)
    return p


class S12(RoomPenalty):
    """Grandma has sat down beside him on the crate, with her knitting. She was level one once, too."""
    name, dur = "S12", 5.4

    def cast(self, t):
        settle = ss(0.0, 0.6, t)
        gm = grandma_seat(t, [(0.0, "smile"), (2.6, "laugh"), (3.4, "smile")], settle, hy=key(t, [(0.0, 0.0), (1.0, -26.0)]))
        tk = tiko_floor(t, [(0.0, "sad"), (1.2, "confused"), (3.0, "smile")], hy=key(t, [(0.0, 0.0), (0.8, 0.0), (1.4, 34.0)]),
                        hpitch=key(t, [(0.0, 10.0), (1.4, -10.0)]))
        return [(TIKO, tk), (GRANDMA, gm)]

    def props(self, sc, t):
        W.P_needles(sc, kit.Mt(*GM_NEEDLES) @ kit.My(-90), t=t if t > 2.0 else 0.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-41.0, -38.5, k), 7.0, 0.8], [-18.0, 6.4, 0.8], 42, 0.006)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = W.red_grade(img, 0.08)
        img = badges(img, info, cam, [("tiko", 4, False), ("grandma", 99 if not (2.4 < t < 3.6) else 1, not (2.4 < t < 3.6))])
        return img


class S13(RoomPenalty):
    """Close on both: she leans in and whispers one word. Her eyes flash blue."""
    name, dur = "S13", 3.0
    T_FLASH = 2.1

    def cast(self, t):
        lean_in = ss(0.2, 0.9, t)
        gm = grandma_seat(t, [(0.0, "smile"), (0.8, "serious"), (self.T_FLASH + 0.3, "smug")], hy=-40.0 * lean_in, hpitch=4.0)
        gm["lean"] = -9.0 * lean_in
        tk = tiko_floor(t, [(0.0, "confused"), (1.2, "shock")], hy=34.0, hpitch=-12.0)
        return [(TIKO, tk), (GRANDMA, gm)]

    def props(self, sc, t):
        W.P_needles(sc, kit.Mt(*GM_NEEDLES) @ kit.My(-90), t=0.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-33.0, -31.5, k), 7.6, 0.8], [-18.0, 7.4, 0.8], 36, 0.008)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = W.red_grade(img, 0.08)
        f = ss(self.T_FLASH, self.T_FLASH + 0.12, t) * (1 - ss(self.T_FLASH + 0.35, self.T_FLASH + 0.8, t))
        if f > 0:
            Hm = info["info"]["grandma"][0]["Hm"]
            for ex in (-0.36, 0.36):
                img = glow(img, cam, (Hm @ np.array([ex, 0.16, 0.92, 1.0]))[:3], 26, 2.2 * f, col=BLUE_BGR)
        return img


# ---------------------------------------------------------------- S14: Arise
ARISE = G.Gesture([
    (0.35, 0.45, "smooth", dict(ra=118, rbend=14, rsplay=8, la=20, hpitch=-4)),
    (1.05, 0.18, "snap", dict(ra=168, rbend=6, rsplay=4, rh=-30, hpitch=-4, la=34, lsplay=30)),
], t_end=8.0)


class S14(RoomPenalty):
    """He stands, raises his hand: 'Arise.' Eyes glow, purple shadow floods the floor (ゴゴゴ)."""
    name, dur = "S14", 4.2
    T_UP = 1.1

    def cast(self, t):
        p = stand(t, ARISE, [(0.0, "determined"), (self.T_UP, "villain")], x=TK_STAND[0], z=TK_STAND[1], yaw=-90)
        gm = grandma_seat(t, [(0.0, "smug")])
        return [(TIKO, p), (GRANDMA, gm)]

    def props(self, sc, t):
        W.shadow_pool(sc, (TK_STAND[0] + 5.0, 0, TK_STAND[1] + 1.0), 12.0, ss(self.T_UP, self.T_UP + 1.6, t), t)
        W.P_needles(sc, kit.Mt(*GM_NEEDLES) @ kit.My(-90), t=0.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-46.0, -42.0, k), lerp(4.4, 5.0, k), lerp(-2.4, -2.0, k)], [TK_STAND[0], lerp(7.8, 8.6, k), TK_STAND[1] + 1.0], 42, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        g = ss(self.T_UP, self.T_UP + 0.3, t)
        img = badges(img, info, cam, [("tiko", 4, False), ("grandma", 99, True)])
        if g > 0:
            Hm = info["info"]["tiko"][0]["Hm"]
            for ex in (-0.36, 0.36):
                img = glow(img, cam, (Hm @ np.array([ex, 0.16, 0.92, 1.0]))[:3], 24, 1.8 * g, col=BLUE_BGR)
            img = W.menacing(img, 690, 420, t, ss(self.T_UP + 0.4, self.T_UP + 0.8, t), size=130, col=(220, 70, 160))
            img = W.menacing(img, 80, 980, t + 0.3, ss(self.T_UP + 0.7, self.T_UP + 1.1, t), size=110, col=(220, 70, 160))
        return img


# ---------------------------------------------------------------- S15: the shadow toys clean up
BOX_IN = [(-19.0, 6.6), (-17.0, 6.6), (-15.0, 6.6), (-19.0, 8.6), (-17.0, 8.6), (-15.0, 8.6)]
MARCH = [  # (toy, colour, scale, start (x, z), rise time)
    ("teddy", (170, 110, 60), 1.0, (-9.0, -1.0), 0.5),
    ("robot", (170, 176, 190), 0.9, (-7.0, 3.0), 0.75),
    ("dino", W.C("#43AA8B"), 0.85, (-10.0, -3.0), 0.95),
    ("teddy", (236, 140, 170), 0.8, (-6.0, -4.0), 1.15),
    ("robot", (90, 130, 210), 0.75, (-12.0, 2.0), 1.35),
    ("dino", W.C("#F4A261"), 0.7, (-7.0, -5.0), 1.55),
]
SPEED = 7.0
T_DONE = 4.2


def toy_state(i, t):
    """(x, y, z, yaw, eyes) of marching toy i at time t, or None before it rises."""
    kind, col, s, (sx, sz), tr = MARCH[i]
    if t < tr:
        return None
    bx, bz = BOX_IN[i]
    rise = ss(tr, tr + 0.6, t)
    y = lerp(-6.0 * s, 0.0, rise)
    tm = tr + 0.75
    d = math.hypot(bx - sx, bz - sz)
    u = min(1.0, max(0.0, (t - tm) * SPEED / d))
    x, z = lerp(sx, bx, u), lerp(sz, bz, u)
    yaw = yaw_to((sx, sz), (bx, bz)) if t >= tm - 0.3 else 0.0
    if 0.0 < u < 1.0:
        y += 0.35 * abs(math.sin((t - tm) * 9.0))                               # marching bob
    if u > 0.72:                                                                # hop into the toy box
        v = (u - 0.72) / 0.28
        y += 6.0 * math.sin(math.pi * v) + lerp(0.0, 0.6, v)
    return x, y, z, yaw, min(1.0, rise * 1.5)


class S15(RoomNight):
    """The toys rise out of the shadow with blue eyes and march into the toy box; the mountain sinks. QUEST COMPLETE."""
    name, dur = "S15", 5.6

    def cast(self, t):
        p = stand(t + 2.0, ARISE, [(0.0, "villain"), (T_DONE, "grin")], x=TK_STAND[0], z=TK_STAND[1], yaw=-90)
        gm = grandma_seat(t, [(0.0, "smug")])
        return [(TIKO, p), (GRANDMA, gm)]

    def props(self, sc, t):
        W.toy_mountain(sc, 1.0 - ss(0.3, 3.6, t))
        W.shadow_pool(sc, (TK_STAND[0] + 5.0, 0, TK_STAND[1] + 1.0), 12.0, 1.0 - 0.6 * ss(T_DONE, self.dur, t), t + 4.2)
        W.P_needles(sc, kit.Mt(*GM_NEEDLES) @ kit.My(-90), t=0.0)
        for i, (kind, col, s, _, _) in enumerate(MARCH):
            st = toy_state(i, t)
            if st is None:
                continue
            x, y, z, yaw, eyes = st
            W.TOYS[kind](sc, kit.Mt(x, y, z) @ kit.My(yaw) @ kit.Ms(s), owner=f"toy{i}", eyes=eyes, col=col)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-23.5, -24.5, k), lerp(20.0, 23.0, k), lerp(-10.5, -11.5, k)], [-10.0, 0.0, 1.5], 62, 0.003)

    def overlays(self, img, t, info):
        cam = info["cam"]
        lvl = 4 if t < T_DONE + 0.4 else 5
        img = badges(img, info, cam, [("tiko", lvl, False), ("grandma", 99, True)])
        img = level_burst(img, cam, head_top(info, "tiko") + np.array([0, 1.5, 0]), t, T_DONE + 0.4)
        return sysui.window(img, "QUEST COMPLETE", [("Clean your room:  DONE", ""), ("+500 XP", "accent")], (540, 360),
                            (t - T_DONE) / 0.35, width=760, size=52)


# ---------------------------------------------------------------- S16: so THAT's who knits the scarves
def shadow_hand(sc, M, t, owner="shadow"):
    for k in range(5):
        a = t * 4.0 + k * 1.3
        sc.add("sph", (), M @ kit.Mt(0.25 * math.sin(a), -0.35 * k, 0.25 * math.cos(a)) @ kit.Ms(0.2 - 0.03 * k), (150, 60, 300), 0.2,
               mat=W.MAT_EMIT, shadow=False, owner=owner)


class S16(RoomNight):
    """Grandma winks. Beside her, her needles knit in mid-air, held by two small purple shadow hands."""
    name, dur = "S16", 4.4
    T_WINK = 1.9
    NEEDLES = np.array([GM_SEAT[0] - 1.1, CRATE["top"] + 5.0, GM_SEAT[1] - 3.0])

    def cast(self, t):
        gm = grandma_seat(t, [(0.0, "smile"), (self.T_WINK, "wink"), (self.T_WINK + 0.7, "smug")], hy=key(t, [(0.0, -10.0), (1.4, -34.0)]))
        gm["la"], gm["lbend"] = 24.0, 30.0
        gm["ra"], gm["rbend"] = 24.0, 30.0           # hands in her lap: the needles knit on their own
        return [(GRANDMA, gm)]

    def props(self, sc, t):
        bob = 0.15 * math.sin(t * 2.4)
        M = kit.Mt(*(self.NEEDLES + np.array([0, bob, 0]))) @ kit.My(-60)
        W.P_needles(sc, M, t=t)
        for s in (-1, 1):
            shadow_hand(sc, M @ kit.Mt(0.9 * s, 1.0, 0.1), t + s)
        W.toy_mountain(sc, 0.0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-31.5, -30.5, k), 9.4, -2.0], [-18.8, 9.0, 1.2], 40, 0.005)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = badges(img, info, cam, [("grandma", 99, True)])
        return glow(img, cam, self.NEEDLES + np.array([0, 0.6, 0]), 90, 0.5)


# ---------------------------------------------------------------- S17: next morning - the shadows do his push-ups
PUSH = [("teddy", (170, 110, 60), 1.0, (1.0, -1.0)), ("dino", W.C("#43AA8B"), 0.85, (4.5, -2.0)), ("robot", (170, 176, 190), 0.9, (8.0, -3.0))]
BED_EDGE = (13.0, 5.6, -7.6)


class S17(RoomMorning):
    """Morning: teddy, dino and robot do push-ups in a row; Tiko eats cereal on the bed. Then: a red window."""
    name, dur = "S17", 4.6
    T_RED = 2.9

    def cast(self, t):
        root = (BED_EDGE[0], BED_EDGE[1] - 1.55, BED_EDGE[2] - 0.82)
        spoon = 0.5 - 0.5 * math.cos(min(t, self.T_RED) * 2 * math.pi / 1.3)
        p = simple(t, [(0.0, "chew"), (1.0, "grin"), (self.T_RED + 0.05, "shock")], x=root[0], y=root[1], z=root[2], yaw=0, sit=True)
        p.update(la=46.0, lbend=70.0, lsplay=14.0, ra=lerp(46, 104, spoon), rbend=lerp(70, 96, spoon), rsplay=lerp(14, 26, spoon))
        p["hold_l"] = hold_world(lambda sc, M, owner: kit.P_bowl(sc, M, owner, soup=(250, 210, 120)), 0, offset=(0, -0.2, 0))
        p["hold_r"] = hold_world(kit.P_spoon, 0, offset=(0, 0.0, 0))
        return [(TIKO, p)]

    def props(self, sc, t):
        for i, (kind, col, s, (x, z)) in enumerate(PUSH):
            ph = (t * 1.6 + i * 0.33) % 1.0
            pitch = lerp(62.0, 44.0, 0.5 - 0.5 * math.cos(ph * 2 * math.pi))
            W.TOYS[kind](sc, kit.Mt(x, 0.0, z) @ kit.Mx(pitch) @ kit.Ms(s), owner=f"toy{i}", eyes=0.6, col=col)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-16.0, -15.0, k), 8.0, lerp(12.5, 12.0, k)], [8.0, 4.5, -5.0], 48, 0.003)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = badges(img, info, cam, [("tiko", 5, False)])
        return sysui.window(img, "WARNING", [("Shadows do not count.", "")], (540, 1180), (t - self.T_RED) / 0.3, style="red",
                            width=780, size=54)


# ---------------------------------------------------------------- S18: the garage
class S18(DShot):
    """'PENALTY: clean the garage.' The door rolls up on a mountain of junk; Tiko tiny in front of it, seen from behind."""
    name, dur = "S18", 5.4
    set_name = "ep4_garage"
    shadow_center = (0, 0, -10)
    T_DOOR = 1.4

    def build_set(self, sc):
        W.garage(sc)

    def cast(self, t):
        p = stand(t, None, [(0.0, "sad")], x=-3.0, z=5.0, yaw=180, extra=dict(hpitch=-14.0 * ss(self.T_DOOR, self.T_DOOR + 2.0, t)))
        p["ra"], p["la"] = 14.0, 14.0
        return [(TIKO, p)]

    def props(self, sc, t):
        W.garage_door(sc, ss(self.T_DOOR, self.T_DOOR + 2.4, t))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(3.0, 2.4, k), lerp(7.0, 8.0, k), lerp(40.0, 36.0, k)], [1.0, lerp(7.0, 8.0, k), -12.0], 40, 0.003)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = badges(img, info, cam, [("tiko", 5, False)])
        return sysui.window(img, "PENALTY QUEST", [("Clean the garage.", "")], (540, 330), (t - 0.3) / 0.35, style="red",
                            width=720, size=56)


SHOTS = [S07(), S08(), S09(), S10(), S11(), S12(), S13(), S14(), S15(), S16(), S17(), S18()]
