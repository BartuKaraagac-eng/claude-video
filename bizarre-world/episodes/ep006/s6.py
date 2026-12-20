"""EP006 Schattenland V2 preview (11 s). User review 12.12.: the first seconds must make you ask "what is this place?",
Tiko must react (face + body), colour accents beyond red, individual creatures, varied camera; keep the final run.

E01 2.3 s  Tiko drops into frame, lands (dust, shake), looks left, right - a huge shadow sweeps over him, he ducks and
           looks up. Close, low, front 3/4: crystals in the foreground, floating island + ringed moon behind him.
E02 2.8 s  Reveal: from over his shoulder the camera cranes up and back - spires, an arch, floating islands, crystal fields,
           the lava river; the dragon (whose shadow it was) flies out over the valley.
E03 2.0 s  (V3) Shoulder shot down the cliff: three creatures come up the cliff, each with its own action, eyes open as
           their heads come up; Tiko flinches, steps back, turns away.
E04 1.0 s  Close-up: his face in red-violet light, he swallows, one step back.
E05 3.0 s  (kept from V1) he spins round and sprints at the camera, creatures climb over the edge behind him."""
import math

import cv2
import numpy as np

import schatten as S
import land2 as L
from schatten import WY, VALLEY, LEDGE_Z, lerp, ss, _cam, TIKO, stand, Mt, Mx, My, Ms
import core
import kit
import motion as M
import tiko_anim as TA
import ep5u as E

TX, TZ = 0.0, 6.0                                     # Tiko's spot on the ledge

# contour light for the creatures (r3d2 Light.edge, opt-in): cool violet against the red rock
L.L_SHADOW2.edge = [(("mon", "giant"), (0.62, 0.36, 1.0), 1.3), (("tiko",), (0.55, 0.36, 1.0), 0.35)]   # V4: Tiko too, subtler

# ------------------------------------------------------------------ acting helpers (V3, 12.12.)
# Diagnosis (why Tiko still looked mechanical although motion.py V12 is a spring/coupling system):
#  1. the shots wrote whole ARM POSES as keys (ra 150, rbend 104 ...): the system can only spring from pose to pose,
#     so big arm targets = visible "pose -> pose" changes, and the arms carried the acting instead of head/eyes/weight
#  2. life() suppresses glances while the arms move (busy), so every big arm key also froze head and eyes
#  3. after sampling, the shots OVERWROTE channels with smoothstep ramps (p["look"] = ..., p["lean"] += ss(..)):
#     eyes without lead or saccades, lean without spring - exactly the ramps the V12 diagnosis removed
#  4. E05 used stand(t, None) (no Act, no life at all) with lerp'd arms and switched to the sprint pose in one
#     frame - a pop; every shot started its arms from the rest pose again (no continuity across cuts)
# Fix (episode level, engine untouched): head / eyes / torso / weight are keyed and sprung (Act channels hy, hpitch,
# hroll, twist, body_lean, body_roll), arms stay near rest and only follow; eyes lead the head by 80 ms with quick
# saccades; extra offsets (landing, swallow, step) go through a damped spring; the sprint is blended in.

_SPR = {}


def spring(keys, t, f=2.4, zeta=0.62, t_end=4.0, v0=0.0):
    """Damped spring response to step targets keys=[(t, value), ...] (starts at keys[0] value). Cached per keys."""
    k = (tuple(keys), f, zeta, v0)
    if k not in _SPR:
        dt = 1 / 240
        ts = np.arange(-0.5, t_end + 0.5, dt)
        w = 2 * math.pi * f
        x, v, out = keys[0][1], v0, []
        for tt in ts:
            g = keys[0][1]
            for tk, val in keys:
                if tt >= tk:
                    g = val
            v += (w * w * (g - x) - 2 * zeta * w * v) * dt
            x += v * dt
            out.append(x)
        _SPR[k] = (ts, np.array(out))
    ts, arr = _SPR[k]
    return float(np.interp(t, ts, arr))


def gaze(keys, t):
    """Eyes: quick saccades (60 ms) to each target, 80 ms before the head key at the same time. keys=[(t, lx, ly)]."""
    lx, ly = keys[0][1], keys[0][2]
    for tk, x, y in keys[1:]:
        u = min(1.0, max(0.0, (t - (tk - 0.08)) / 0.06))
        if u > 0:
            lx, ly = lx + (x - lx) * u, ly + (y - ly) * u
    return lx, ly


def act(keys, t_end, seed, rest=None, breathe=1.0, tremble=None):
    """Act with Tiko's persona, scripted look (no random glances); arms near rest unless a key says otherwise."""
    return M.Act(keys, t_end=t_end, lead="r", seed=seed, persona="tiko", breathe=breathe, glances=False, rest=rest,
                 tremble=tremble)


def tiko(t, A, faces, eyes, yaw, x=TX, z=TZ, dy=0.0):
    p = stand(t, A, faces, x=x, y=WY, z=z, yaw=yaw)
    lx, ly = p.get("look") or (0.0, 0.0)
    ex, ey = gaze(eyes, t)
    p["look"] = (lx + ex, ly + ey)                    # adds to the breathing micro-motion, never replaces it
    p["y"] = p.get("y", WY) + dy
    return p


GLITCH = ["1", "0", "1", "7", "0", "99", "1", "0"]          # V4 hook: the level number breaks, then "?"


def rift(img, cam, P, k, t):
    """V4 hook: a jagged violet tear in the sky he fell out of; closes (k 1 -> 0), sparks fall from it."""
    if k <= 0.01:
        return img
    (x, y), z = cam.world_to_screen(P)
    if z <= 0:
        return img
    H, W_ = img.shape[:2]
    lay = np.zeros((H, W_), np.float32)
    rng = np.random.default_rng(5)
    w, h = 0.62 * W_ * (0.3 + 0.7 * k), 0.03 * H * k
    n = 15
    xs = np.linspace(-w / 2, w / 2, n)
    jag = rng.uniform(-1, 1, n) * h * 0.35
    env = np.sin(np.linspace(0, math.pi, n))
    top = [(int(x + a), int(y + j - h * e)) for a, j, e in zip(xs, jag, env)]
    bot = [(int(x + a), int(y + j + h * e * 0.6)) for a, j, e in zip(xs[::-1], jag[::-1], env[::-1])]
    cv2.fillPoly(lay, [np.array(top + bot, np.int32)], 1.0, cv2.LINE_AA)
    for i in range(14):                                                    # sparks drifting down out of the tear
        sx = x + rng.uniform(-w / 2, w / 2)
        sy = y + (t * rng.uniform(300, 700) + rng.uniform(0, 80)) * (H / 1920)
        cv2.circle(lay, (int(sx), int(sy)), max(1, int(4 * H / 1920)), 0.8 * k, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay, (0, 0), 18 * H / 1920)
    core_ = cv2.GaussianBlur(lay, (0, 0), 2)
    out = img.astype(np.float32) + (g * 1.6 * k)[..., None] * np.array((255, 60, 170), np.float32) \
        + (core_ * 0.55 * k)[..., None] * np.array((255, 170, 235), np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)


class Shadow2(kit.DShot):
    set_name = "shadowland2_v2"
    light = L.L_SHADOW2
    sky = L.SKY_SHADOW2
    shadow_center = (0, 0, -10)
    eyes_on = None                                    # (t0, t1) when the creatures' eyes switch on
    turn_t = (99.0, 100.0)

    def build_set(self, sc):
        L.build_land2(sc)

    def world(self, sc, t):
        """Animated parts of the world: floating islands, creatures, the giant."""
        for x, y, z, r, sd in L.ISLANDS:
            L.island(sc, x, y, z, r, sd, t)
        self.res = L.creatures(sc, t, turn=ss(*self.turn_t, t))
        self.giant_eyes = L.giant(sc, t)

    def props(self, sc, t):
        self.world(sc, t)

    def atmos(self, img, t, info, mist_band=(0.42, 0.78), mist_amt=0.3, wind=0.0, part=70):
        cam = info["cam"]
        img = L.grade2(img)
        img = L.mist(img, t, *mist_band, amt=mist_amt)
        img = L.glow_pts(img, cam, L.CRYS_TIPS, 0.55, (255, 70, 190), base=380)
        occ = S.tiko_box(info, cam)
        if self.eyes_on is not None:
            img = L.creature_eyes(img, cam, self.res, t, self.eyes_on, occ=occ)
        img = L.glow_pts(img, cam, self.giant_eyes, 0.9, (40, 40, 255), base=2600, blur=14, check_ledge=False)
        return L.particles(img, t, n=part, wind=wind)


# ---------------------------------------------------------------- E01: arrival (front, close)
class E01(Shadow2):
    name, dur = "E01", 2.3
    T_LAND = 0.32
    T_SHADOW = (1.35, 2.0)
    # acting lives in head, eyes, torso and weight; the arms only balance the fall and then hang
    A = act([(-0.5, 0.3, dict(ra=30, la=24, rsplay=30, lsplay=27, rbend=34, lbend=30, hpitch=9)),
             (0.33, 0.35, dict(ra=6, la=3, rsplay=22, lsplay=21, body_lean=-7, hpitch=4)),          # landing absorbs
             (0.6, 0.36, dict(body_lean=-1, hy=26, hpitch=-2, twist=5, body_roll=-2, pelvis_x=0.04)),  # who's there? (left)
             (1.0, 0.42, dict(hy=-20, twist=-4, body_roll=2.5, hroll=2, pelvis_x=-0.04)),            # ... right, weight over
             (1.36, 0.16, dict(hy=-4, hpitch=10, body_lean=-6, ra=14, la=12, rsplay=27, lsplay=26, rbend=40)),  # flinch
             (1.66, 0.3, dict(hpitch=-22, hy=12, body_lean=3, hroll=-4, pelvis_x=0.0)),               # looks up after it
             (2.0, 0.3, dict(hpitch=-18, hy=20, hroll=-6))],                                          # ... and follows it
            t_end=2.3, seed=71, tremble=[(1.45, 2.3, 0.8)])
    EYES = [(0.0, 0.0, -0.4), (0.33, 0.0, -0.2), (0.62, 0.75, 0.0), (1.02, -0.7, 0.05), (1.36, 0.0, -0.1), (1.66, 0.3, 0.85)]

    def cast(self, t):
        u = t - self.T_LAND
        land = -0.55 * (u / 0.07) * math.exp(1 - u / 0.07) if u > 0 else 0.0           # knees take the landing
        duck = spring([(0.0, 0.0), (self.T_SHADOW[0], -0.32), (1.75, -0.12)], t, f=3.0, zeta=0.55)
        fall = 6.0 * (1 - ss(0.0, self.T_LAND, t)) ** 1.6 if t < self.T_LAND else 0.0
        back = spring([(0.0, 0.0), (1.72, -0.7)], t, f=2.4, zeta=0.75)                   # a small step back
        p = tiko(t, self.A, [(0.0, "shock"), (0.58, "confused"), (1.38, "scared")], self.EYES, yaw=8, z=TZ + back,
                 dy=fall + land + duck)
        return [(TIKO, p)]

    def camera(self, t):
        sh = math.exp(-((t - self.T_LAND) / 0.12) ** 2) * 0.35
        k = ss(0.0, self.dur, t)
        up = spring([(0.0, 0.0), (1.62, 1.8)], t, f=1.4, zeta=0.9)                     # the frame follows his look up
        return _cam([lerp(8.5, 6.5, k) + sh * math.sin(t * 90), WY + lerp(6.5, 6.0, k) + sh * math.cos(t * 77), TZ + lerp(28.0, 24.0, k)],
                    [TX + 0.6, WY + lerp(10.5, 9.8, k) + up, TZ - 6.0], 44, 0.008)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.atmos(img, t, info, mist_band=(0.5, 0.8), mist_amt=0.22, wind=0.25 * ss(self.T_SHADOW[0], self.T_SHADOW[0] + 0.4, t))
        (fx, fy), _ = cam.world_to_screen(np.array([TX, WY, TZ]))
        img = L.dust(img, (fx, fy), (t - self.T_LAND) / 0.8, size=1.1)
        img = L.shadow_sweep(img, (t - self.T_SHADOW[0]) / (self.T_SHADOW[1] - self.T_SHADOW[0]))
        img = rift(img, cam, np.array([TX, WY + 18.5, TZ]), 1 - ss(0.5, 1.4, t), t)
        lvl = GLITCH[min(len(GLITCH) - 1, int(t / 0.1))] if t < 0.8 else "?"
        return E.lv(img, info, cam, "tiko", lvl, "red", size=92, lift=2.4, shake=2.4 if t < 0.8 else 0.4, t=t)


# ---------------------------------------------------------------- E02: reveal + dragon (3/4 side, not his back)
class E02(Shadow2):
    name, dur = "E02", 2.8
    turn_t = (1.9, 2.8)                               # V4: the valley notices him (bodies turn towards the ledge)
    # he follows the dragon with his head (it crosses from his left to his right), the body turns a little later
    A = act([(-0.5, 0.3, dict(hpitch=-20, hy=34, twist=6, body_lean=3, ra=10, la=8)),
             (0.7, 0.6, dict(hpitch=-14, hy=4, twist=1, hroll=5, pelvis_x=0.03)),
             (1.35, 0.6, dict(hpitch=-6, hy=-30, twist=-6, body_roll=2, ra=16, rbend=44, hroll=-2, pelvis_x=-0.04)),
             (2.1, 0.4, dict(hpitch=6, hy=-18, body_lean=-2))],
            t_end=2.8, seed=72)
    EYES = [(0.0, 0.6, 0.8), (0.7, 0.1, 0.6), (1.35, -0.7, 0.3), (2.1, -0.4, -0.3)]

    def drag(self, t):
        u = t / self.dur
        return np.array([lerp(-70.0, 140.0, u), lerp(34.0, 76.0, u), lerp(20.0, -250.0, u ** 0.9)])

    def cast(self, t):
        return [(TIKO, tiko(t, self.A, [(0.0, "scared"), (1.4, "gasp")], self.EYES, yaw=180))]

    def props(self, sc, t):
        self.world(sc, t)
        P = self.drag(t)
        d = self.drag(t + 0.05) - P
        self.deyes = S.dragon(sc, P, math.degrees(math.atan2(d[0], d[2])), -16.0, t, s=1.7)

    def camera(self, t):
        c = ss(0.0, self.dur, t) ** 0.9
        near = ([10.0, WY + 12.0, TZ + 22.0], [-14.0, WY, -40.0], 46)               # 3/4 behind-side: his head turn reads
        far = ([-22.0, WY + 52.0, TZ + 70.0], [-6.0, VALLEY + 34.0, -230.0], 58)
        pos = [lerp(a, b, c) for a, b in zip(near[0], far[0])]
        tgt = [lerp(a, b, c) for a, b in zip(near[1], far[1])]
        return _cam(pos, tgt, lerp(near[2], far[2], c), 0.001)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.atmos(img, t, info, mist_band=(0.48, 0.85), mist_amt=0.3)
        img = S.red_eyes(img, cam, self.deyes, 1.0, col=(60, 200, 255), base=700)
        return E.lv(img, info, cam, "tiko", "?", "red", size=86, lift=2.4)


# ---------------------------------------------------------------- E03: they come up the cliff (shoulder shot)
class E03(Shadow2):
    name, dur = "E03", 2.0
    eyes_on = (0.1, 1.6)                              # V4: the valley crowd (seen in E02) stays, eyes open one by one
    turn_t = (-1.0, 0.0)
    # V4: three creatures, three ways of moving, each reacting to Tiko:
    #   brute    heavy: two hauls with a pause, then leans in when he steps back (0.95)
    #   stalker  slow and smooth: neck uncoils, head cocks (curious); snaps upright when he turns (1.55)
    #   imp      twitchy: fast hop onto the edge rock, a second hop after him when he turns away
    HEROES = [dict(kind="brute", x=-7.0, z=LEDGE_Z - 3.2, y0=WY - 22.0, y1=WY - 8.5, s=1.1, yaw=-8, k=0),
              dict(kind="stalker", x=-12.5, z=LEDGE_Z - 3.8, y0=WY - 30.0, y1=WY - 14.0, s=0.95, yaw=12, k=1),
              dict(kind="imp", x=-3.8, z=LEDGE_Z - 2.6, y0=WY - 9.0, y1=WY - 2.6, s=1.15, yaw=-20, k=2)]
    A = act([(-0.5, 0.3, dict(hpitch=14, hy=-6, body_lean=-3)),                                     # peers down at the edge
             (0.32, 0.2, dict(hpitch=8, body_lean=4, hroll=-3, pelvis_x=0.03)),                     # flinches back
             (0.95, 0.3, dict(hpitch=12, hy=8, body_lean=6, twist=3, ra=10, la=12, lsplay=26, pelvis_x=-0.03)),
             (1.5, 0.35, dict(hy=40, hpitch=4, twist=8, body_lean=4))],                              # turns away (to camera)
            t_end=2.0, seed=73, tremble=[(0.4, 2.0, 1.0)])
    EYES = [(0.0, 0.0, -0.7), (0.32, 0.2, -0.5), (0.95, -0.3, -0.6), (1.5, 0.8, -0.2)]

    def cast(self, t):
        step = spring([(0.0, 0.0), (0.95, 0.9)], t, f=2.6, zeta=0.7)
        turn = spring([(0.0, 0.0), (1.55, 1.0)], t, f=2.2, zeta=0.75)
        p = tiko(t, self.A, [(0.0, "scared"), (0.95, "terror")], self.EYES, yaw=180 + 38 * turn, z=TZ + step)
        return [(TIKO, p)]

    def hero(self, sc, h, t):
        kind, c = h["kind"], L.CREATURES[h["k"]]
        to = math.degrees(math.atan2(TX - h["x"], TZ - h["z"]))
        lean, tilt, hop = 0.0, 0.0, 0.0
        if kind == "brute":
            rise = spring([(0.0, 0.0), (0.05, 0.55), (0.5, 1.0)], t, f=1.5, zeta=0.7)                # haul - pause - haul
            look = spring([(0.0, 0.0), (0.75, 1.0)], t, f=1.6, zeta=0.8)
            lean = spring([(0.0, 0.0), (1.05, 14.0), (1.6, 6.0)], t, f=1.8, zeta=0.6)                 # leans in after him
        elif kind == "stalker":
            rise = spring([(0.0, 0.0), (0.45, 1.0)], t, f=1.1, zeta=0.9)                              # slow, no overshoot
            look = spring([(0.0, 0.0), (1.0, 1.0)], t, f=1.2, zeta=0.9)
            tilt = spring([(0.0, 0.0), (1.0, 24.0), (1.55, -4.0)], t, f=1.4 if t < 1.55 else 4.0, zeta=0.7)
        else:
            rise = spring([(0.0, 0.0), (0.95, 1.0)], t, f=3.4, zeta=0.55)
            look = spring([(0.0, 0.0), (1.05, 1.0)], t, f=4.0, zeta=0.5)                               # head snaps
            for t0, hgt in ((0.95, 3.0), (1.62, 1.6)):                                                # hop, hop after him
                u = (t - t0) / 0.3
                if 0 < u < 1:
                    hop += hgt * math.sin(math.pi * u)
        if rise <= 0.01:
            return None
        y = lerp(h["y0"], h["y1"], rise) + hop
        z = h["z"] + (0.9 * ss(1.62, 1.92, t) if kind == "imp" else 0.0)
        B = Mt(h["x"], y, z) @ My(lerp(h["yaw"], to, 0.7 * look)) @ Mx(lean) @ Ms(h["s"])
        if kind == "stalker":
            return L.stalker(sc, B, t, c["ph"], c["f"], c["col"], h["k"], look, tilt=tilt), look
        return L.PLANS[kind](sc, B, t, c["ph"], c["f"], c["col"], h["k"], look), look

    def props(self, sc, t):
        self.world(sc, t)                                                              # islands, valley crowd, giant
        self.heroes = []
        for h in self.HEROES:
            r = self.hero(sc, h, t)
            if r is not None:
                self.heroes.append((r[0], r[1], h["z"]))

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        # shoulder shot looking down into the valley: Tiko right in the foreground, the climbers face him (and us)
        return _cam([lerp(-8.0, -7.0, k), WY + lerp(20.0, 18.0, k), TZ + lerp(29.0, 25.0, k)], [9.0, VALLEY + 24.0, -110.0], 48, 0.0015)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.atmos(img, t, info, mist_band=(0.55, 0.95), mist_amt=0.22, part=60)
        for eyes, look, z in self.heroes:                                              # eyes open as each head comes up
            img = L.creature_eyes(img, cam, [(eyes, 0.0, z)], t, (-1.0, -0.5), amt=min(1.0, look * 1.4),
                                  occ=S.tiko_box(info, cam))
        return E.lv(img, info, cam, "tiko", "?", "red", size=66, lift=2.4)


# ---------------------------------------------------------------- E04: close-up -> run, ONE continuous shot (V4)
class E04(Shadow2):
    """7.1-11.1 s. V4: the close-up and the run are one camera move, so the tension never resets:
    close-up (he swallows; behind him, out of focus, a brute's eyes rise over the edge - we see it, he doesn't),
    he glances back, sees it, bolts; the camera pulls back ahead of him, wider, revealing the climbers; he gains on us."""
    name, dur = "E04", 4.0
    T_RUN = 1.6
    Z0 = TZ + 1.7                                     # where E03's step back left him (0.9) + the step in this shot (0.8)
    CLIMB = [(-6.0, 0.45, "brute", 1.25), (-15.0, 1.5, "brute", 1.1), (7.0, 1.2, "stalker", 0.9), (-1.0, 1.75, "imp", 1.2),
             (15.5, 1.9, "imp", 1.3), (-23.0, 2.1, "stalker", 1.0), (23.0, 1.8, "imp", 1.4)]
    A = act([(-0.5, 0.3, dict(hy=-22, hpitch=6, twist=-5, body_lean=3, hroll=-3)),
             (0.42, 0.2, dict(hpitch=12, hroll=-5)),                                                # swallow (nod)
             (0.62, 0.25, dict(hpitch=5, hy=-30, twist=-7, pelvis_x=0.03)),
             (0.92, 0.36, dict(hy=-52, hpitch=2, twist=-11, body_lean=3, pelvis_x=0.05)),              # looks back - sees it
             (1.26, 0.42, dict(hy=0, hpitch=4, twist=0, body_lean=-8, ra=-12, la=16, rbend=40, lbend=40, pelvis_x=0.0))],
            t_end=2.4, seed=74, breathe=1.6, tremble=[(0.0, 1.6, 1.2)])
    EYES = [(0.0, -0.9, -0.1), (0.42, -0.3, -0.4), (0.62, -1.0, 0.0), (1.0, -1.0, 0.1), (1.3, 0.0, 0.0)]
    _r = None

    def runner(self):
        if E04._r is None:
            E04._r = core.Runner([(TX, self.Z0), (1.5, 20.0), (6.0, 48.0), (12.0, 66.0)], t0=self.T_RUN, speed=12.0, y=WY)
        return E04._r

    def tiko_xz(self, t):
        if t < self.T_RUN:
            step = spring([(0.0, 0.0), (0.45, 0.8)], t, f=2.4, zeta=0.75)
            return TX, TZ + 0.9 + step
        r = self.runner()
        x, z, _ = r.at(min(r.dist(t), r.L))
        return x, z

    def cast(self, t):
        sw = spring([(0.0, 0.0), (0.42, -0.18), (0.6, 0.0)], t, f=4.0, zeta=0.6)
        x, z = self.tiko_xz(min(t, self.T_RUN - 1e-3))
        a = tiko(t, self.A, [(0.0, "scared"), (0.45, "terror")], self.EYES, yaw=14 * (1 - ss(1.2, 1.55, t)) + 10 * ss(1.2, 1.55, t),
                 z=z, dy=sw)
        if t < self.T_RUN:
            return [(TIKO, a)]
        p = TA.sprint_pose(self.runner(), t, face="terror")
        w = 1 - ss(self.T_RUN - 0.05, self.T_RUN + 0.4, t)                                       # acting fades into the sprint
        if w > 0:
            M.blend(p, a, w, chans=M.ARMS + ("hy", "hpitch", "hroll", "twist", "body_lean", "body_roll"))
            p["look"] = a["look"]
        st = spring([(0.0, 0.0), (2.95, 1.0), (3.12, 0.0)], t, f=3.2, zeta=0.7)            # trips, catches himself
        p["body_lean"] = p.get("body_lean", 0.0) - 10.0 * st
        p["ra"], p["la"] = p.get("ra", 0.0) + 22.0 * st, p.get("la", 0.0) + 18.0 * st
        p["rsplay"], p["lsplay"] = p.get("rsplay", 20.0) + 18.0 * st, p.get("lsplay", 20.0) + 15.0 * st
        p["y"] = p.get("y", WY) - 0.35 * st
        gb = spring([(0.0, 0.0), (2.3, 1.0), (2.85, 0.0)], t, f=1.35, zeta=1.0)            # one glance back while running
        p["hy"] = p.get("hy", 0.0) - 36.0 * gb
        lx, ly = p.get("look") or (0.0, 0.0)
        p["look"] = (lx - 0.9 * min(1.0, max(0.0, gb * 1.5)), ly)
        return [(TIKO, p)]

    def props(self, sc, t):
        for x, y, z, r, sd in L.ISLANDS:
            L.island(sc, x, y, z, r, sd, t)
        self.giant_eyes = L.giant(sc, t)
        self.res = []
        tx, tz = self.tiko_xz(t)
        for k, (x, t0, kind, s) in enumerate(self.CLIMB):
            if kind == "brute":                                                  # heavy: hauls in two pulls
                u = spring([(0.0, 0.0), (t0, 0.6), (t0 + 0.55, 1.0)], t, f=1.6, zeta=0.75)
            elif kind == "imp":                                                  # scrabbles up fast, jittery
                u = ss(t0, t0 + 0.6, t) + 0.04 * math.sin(t * 31 + k) * ss(t0, t0 + 0.3, t) * (1 - ss(t0 + 0.6, t0 + 0.8, t))
            else:                                                                # stalker: slow, smooth
                u = ss(t0, t0 + 1.6, t) ** 0.8
            if u <= 0.005:
                continue
            top = {"brute": WY - 3.0, "imp": WY + 0.2, "stalker": WY - 9.0}[kind]
            y = lerp(WY - 26.0, top, u)
            z0 = LEDGE_Z - 4.5
            to = math.degrees(math.atan2(tx - x, tz - z0))                       # heads track him as he runs
            look = ss(t0 + 0.3, t0 + 0.9, t)
            lean = 10.0 * ss(self.T_RUN + 0.2, self.T_RUN + 0.8, t) if kind == "brute" else 0.0
            c = L.CREATURES[k]
            B = Mt(x, y, z0) @ My(lerp(4 * math.sin(k), to, 0.8 * look)) @ Mx(lean) @ Ms(s)
            self.res.append((L.PLANS[kind](sc, B, t, c["ph"], c["f"], c["col"], k, 1.0), look, z0))

    def camera(self, t):
        tx, tz = self.tiko_xz(t)
        run = ss(self.T_RUN - 0.2, self.T_RUN + 0.9, t)
        # V5 (user: the frontal sprint read as shuffling): during the run the camera swings to ~40 deg side-front, so
        # stride, lean and arm swing read; it pulls back for the reveal, then he GAINS on it (distance 26 -> 17)
        d = spring([(0.0, 15.0), (0.0, 13.8), (self.T_RUN - 0.25, 27.0), (self.T_RUN + 0.7, 33.0), (self.T_RUN + 1.5, 24.0)], t,
                   f=0.9, zeta=0.95)
        a = math.radians(lerp(8.0, 40.0, run))
        h = lerp(9.2, 11.0, run)
        fov = lerp(36.0, 46.0, run)
        aim = lerp(8.6, 5.5, run)
        pos = [tx + d * math.sin(a), WY + h, tz + d * math.cos(a)]
        tgt = [tx + lerp(0.3, 0.8, run), WY + aim, tz - lerp(0.0, 3.0, run)]          # the climbers stay in frame behind him
        return _cam(pos, tgt, fov, lerp(0.02, 0.003, run))

    def footfalls(self, t):
        """Times of the last sprint footfalls (airborne -> contact), for dust puffs."""
        out, prev = [], None
        for i in range(30, -1, -1):
            tt = t - i / 60
            if tt < self.T_RUN:
                continue
            air = TA.sprint_pose(self.runner(), tt, face="terror").get("airborne", False)
            if prev is True and not air:
                r = self.runner()
                x, z, _ = r.at(min(r.dist(tt), r.L))
                out.append((tt, x, z))
            prev = air
        return out

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = L.grade2(img)
        for tt, x, z in self.footfalls(t):                                          # dust at every footfall
            (fx, fy), dd = cam.world_to_screen(np.array([x, WY, z]))
            if dd > 0:
                img = L.dust(img, (fx, fy), (t - tt) / 0.45, size=0.32 * 20.0 / max(dd, 8.0))
        img = L.mist(img, t, lerp(0.7, 0.35, ss(1.3, 2.3, t)), lerp(1.0, 0.6, ss(1.3, 2.3, t)), amt=0.18)
        img = L.glow_pts(img, cam, L.CRYS_TIPS, 0.55, (255, 70, 190), base=380)
        for eyes, look, z in self.res:
            img = L.creature_eyes(img, cam, [(eyes, 0.0, z)], t, (-1.0, -0.5), amt=min(1.0, 0.3 + look), occ=S.tiko_box(info, cam))
        img = L.glow_pts(img, cam, self.giant_eyes, 0.9, (40, 40, 255), base=2600, blur=14, check_ledge=False)
        img = L.particles(img, t, n=int(lerp(40, 60, ss(1.3, 2.0, t))), wind=0.1)
        img = E.tint(img, 0.12 * (1 - ss(1.3, 2.0, t)), (60, 30, 200))
        if t < self.T_RUN + 0.4:
            img = E.lv(img, info, cam, "tiko", "?", "red", size=lerp(88, 70, ss(1.3, 1.9, t)), lift=2.4,
                       shake=1.5 if t < self.T_RUN else 0.4, t=t)
        return img


SHOTS = [E01(), E02(), E03(), E04()]
