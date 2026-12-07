"""EP003 V10 test animation (15 s): bedroom -> discovery -> cautious approach -> portal transition -> dream reveal.

All of Tiko's acting lives on ONE global timeline (seconds 0..15); every shot samples it at its own offset, so motion runs
on through the cuts (cut on action). Cameras: T01 is the V10 director tracking the walk from the side; the others are
authored, motivated moves (no zooms - the lens stays fixed per shot)."""
import math

import numpy as np

import core
import kit
import gesture as G
import tiko_anim as TA
from kit import TIKO, SISTER, DShot, fig_plan, stand, smooth, lerp
from r3d2 import Cam
import world as Wd

FPS = core.FPS


def ss(a, b, x):
    """smoothstep from a to b"""
    return smooth(min(1.0, max(0.0, (x - a) / (b - a))))


def mix(pa, pb, w):
    """Blend two full poses (numbers and numeric tuples); strings/objects come from pb."""
    if w <= 0:
        return pa
    if w >= 1:
        return pb
    out = dict(pb)
    for k, vb in pb.items():
        va = pa.get(k)
        if isinstance(vb, (int, float)) and not isinstance(vb, bool) and isinstance(va, (int, float)) and not isinstance(va, bool):
            out[k] = va + (vb - va) * w
        elif isinstance(vb, tuple) and isinstance(va, tuple) and len(va) == len(vb) and all(isinstance(q, (int, float)) for q in va + vb):
            out[k] = tuple(a + (b - a) * w for a, b in zip(va, vb))
    if w < 0.5:
        out["face"], out["face2"], out["fw"] = pa.get("face"), pa.get("face2"), pa.get("fw", 0.0)
    return out


def faces_at(p, faces, t):
    p["face"], p["face2"], p["fw"] = G.face_at(faces, t)
    return TA.acting(p, faces, t)


def yaw_to(a, b):
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))


# ================================================================ blocking (top view x, z)
C2 = Wd.PORTAL[[0, 2]]
N2 = Wd.PORTAL_N[[0, 2]]
S1 = np.array([-19.4, 0.0])                       # where the entering walk ends
YAW_P = yaw_to(S1, C2)                            # facing the portal from S1 (about 121 deg)
D_STOP = 3.3                                     # final distance of the root from the disc (reach distance)

W1 = core.Walker([(-31.4, 0.0), tuple(S1)], t0=0.0, speed=5.2, y=0.0)
END1 = TA.walk_pose(W1, W1.t1 + TA.CLOSE_DUR + 0.05)          # exact root after the closing step
P1 = np.array([END1["x"], END1["z"]])
AX = (C2 + N2 * D_STOP) - P1                                   # approach axis (straight at the disc)
AXL = float(np.linalg.norm(AX))
MID = P1 + AX * 0.5
W2A = core.Walker([tuple(P1), tuple(MID)], t0=5.55, speed=3.3, y=0.0)
def _end(wk):
    q = TA.walk_pose(wk, wk.t1 + TA.CLOSE_DUR + 0.05)
    return (q["x"], q["z"])


W2B = core.Walker([_end(W2A), tuple(P1 + AX)], t0=W2A.t1 + TA.CLOSE_DUR + 0.22, speed=3.3, y=0.0)
T_TOUCH = 9.58
T_STEP = 10.05
W3 = core.Walker([_end(W2B), tuple(C2 - N2 * 2.8)], t0=T_STEP, speed=4.4, y=0.0)
T_DREAM = 11.2                                    # first frame of the dream world
T_LAND = 11.95


def walk(wk, g, faces, cautious=0.0):
    p = TA.walk_pose(wk, g)
    p = faces_at(p, faces, g)
    if cautious:                                  # asymmetric, careful arms: right hand half raised forward, left hand near the chest
        c = cautious
        bob = math.sin(g * 2.3)
        p["ra"] = lerp(p["ra"], 30 + 4 * bob, c)
        p["rbend"] = lerp(p["rbend"], 42, c)
        p["rsplay"] = lerp(p["rsplay"], 16, c)
        p["rh"] = lerp(p["rh"], -14, c)
        p["la"] = lerp(p["la"], 34, c)
        p["lbend"] = lerp(p["lbend"], 112, c)
        p["lsplay"] = lerp(p["lsplay"], 26, c)
        p["lh"] = lerp(p["lh"], 24, c)
        p["twist"] *= 1 - 0.6 * c
        p["hpitch"] = p.get("hpitch", 0.0) - 5 * c      # eyes up at the portal
    return p


UPPER = ("hy", "hpitch", "hroll", "twist", "body_lean", "body_roll", "ra", "la", "rsplay", "lsplay", "rroll", "lroll",
         "rbend", "lbend", "rh", "lh")


def compose(lower, upper, faces, g, yaw=None):
    """Legs/feet/root from `lower` (a walk pose - keeps the feet exactly where the walk put them), upper body from a gesture
    sample. Only the upper body ever blends between phases, so no foot slides at the hand-overs."""
    p = dict(lower)
    for k in UPPER:
        if k in upper:
            p[k] = upper[k]
    if "pelvis_y" in upper and "pelvis_y" in lower:
        p["pelvis_y"] = min(lower["pelvis_y"], upper["pelvis_y"])
    if yaw is not None:
        p["yaw"] = yaw
    return faces_at(p, faces, g)


def blend_upper(pa, pb, w):
    if w <= 0:
        return pa
    if w >= 1:
        return pb
    out = dict(pb)
    for k in UPPER:
        if k in pa and k in pb:
            out[k] = pa[k] + (pb[k] - pa[k]) * w
    if w < 0.5:
        out["face"], out["face2"], out["fw"] = pa.get("face"), pa.get("face2"), pa.get("fw", 0.0)
    return out


def walk_hold(wk, g):
    """The walk's own lower body (holds the final closing-step stance after the walk)."""
    return TA.walk_pose(wk, g)


# ---------------------------------------------------------------- phase B: the discovery (standing where the walk ended)
TB0 = W1.t1 + TA.CLOSE_DUR                        # 3.21
DISC = G.Gesture([
    (0.00, 0.30, "smooth", dict(hy=30)),                                            # head snaps toward the light
    (0.12, 0.16, "snap", dict(body_lean=G.FWD(-7), pelvis_y=0.07, ra=52, la=40, rbend=96, lbend=112, rsplay=30, lsplay=36,
                             rh=-18, lh=26, hroll=-4, hpitch=-4)),                  # startle: jolt back, hands up
    (0.65, 0.55, "smooth", dict(body_lean=G.FWD(2), pelvis_y=0.145, ra=26, rbend=58, rsplay=22, la=58, lbend=124, lsplay=30,
                             lh=34, hroll=7, hpitch=-8)),                           # curious: head tilts, left hand to the chin
    (0.80, 0.70, "smooth", dict(hy=4)),                                             # body comes round, head straightens
    (1.60, 0.50, "smooth", dict(ra=36, rbend=34, rh=-8, hroll=-3, hpitch=-6)),      # wonder: right hand drifts forward
    (2.00, 0.30, "smooth", dict(body_lean=G.FWD(4), hroll=0)),                       # leans in - decides to go
], t_end=3.0, rest=dict(hy=18.0, body_lean=G.FWD(2.5)))
FACES_B = [(0.0, "confused"), (0.14, "shock"), (0.95, "confused"), (1.65, "smile"), (2.0, "determined")]


def discovery(g):
    u = g - TB0
    yaw = lerp(90.0, YAW_P, ss(0.7, 1.45, u))
    return compose(walk_hold(W1, g), DISC.sample(u), FACES_B, g, yaw=yaw)


# ---------------------------------------------------------------- phase D: reach, touch, step through
REACH = G.Gesture([
    (0.00, 0.50, "smooth", dict(ra=34, rbend=42, la=30, lbend=112, lh=24, hpitch=-6)),
    (0.20, 0.55, "smooth", dict(ra=84, rbend=30, rsplay=10, rh=-6, body_lean=G.FWD(3), hpitch=-2)),   # arm out to the surface
    (T_TOUCH - 9.0 + 0.02, 0.12, "snap", dict(ra=72, rbend=26, body_lean=G.FWD(-2), hroll=5)),          # tingle - flinch
    (T_TOUCH - 9.0 + 0.20, 0.25, "smooth", dict(ra=88, rbend=24, body_lean=G.FWD(6), hroll=0)),           # ... and reaches in again
], t_end=3.0)
FACES_D = [(0.0, "smile"), (0.3, "determined"), (T_TOUCH - 9.0 + 0.02, "shock"), (T_TOUCH - 9.0 + 0.28, "grin")]
STEP_ARMS = dict(ra=88.0, rbend=6.0, rsplay=10.0, rh=-6.0, la=22.0, lbend=70.0, lsplay=30.0, lh=10.0, hpitch=-2.0,
                 body_lean=G.FWD(4), hroll=0.0, hy=0.0, twist=0.0)


def at_portal(g):
    lower = walk_hold(W2B, g)
    return compose(lower, REACH.sample(g - 9.0), FACES_D, g, yaw=YAW_P)


def step_in(g):
    lower = walk_hold(W3, g)
    return compose(lower, STEP_ARMS, [(0.0, "grin")], g)


# ---------------------------------------------------------------- dream: float down, land, react
FLOAT = G.Gesture([
    (0.00, 0.30, "smooth", dict(ra=150, la=146, rsplay=46, lsplay=50, rbend=20, lbend=24, hpitch=-10)),
    (0.45, 0.35, "smooth", dict(ra=110, la=104, rsplay=58, lsplay=60, hpitch=-4)),
], t_end=1.2, rest=dict(ra=88, la=22, rbend=6, lbend=70, rsplay=10, lsplay=30))
REVEAL = G.Gesture([
    (0.00, 0.20, "smooth", dict(pelvis_y=0.02, body_lean=G.FWD(3), ra=60, la=56, rsplay=50, lsplay=52)),          # landing dip
    (0.22, 0.30, "smooth", dict(pelvis_y=0.145, body_lean=G.FWD(0), ra=24, la=20, rsplay=26, lsplay=26)),
    (0.40, 0.35, "smooth", dict(hpitch=-14, hy=-34, body_lean=G.FWD(-4))),                                       # looks up - to the clock
    (0.75, 0.18, "snap", dict(ra=104, la=98, rbend=30, lbend=34, rsplay=58, lsplay=60, rh=-20, lh=20)),           # arms fly open: wow
    (1.20, 0.65, "smooth", dict(hy=22, hpitch=-20, hroll=6)),                                                    # ... to the stairs and the moon
    (1.95, 0.22, "snap", dict(ra=150, la=146, rbend=18, lbend=20, rsplay=44, lsplay=46, body_lean=G.FWD(-6))),     # joy: arms up
    (2.35, 0.40, "smooth", dict(hy=-40, hpitch=-6, hroll=-5)),                                                   # turns to us, laughing
    (2.55, 0.45, "smooth", dict(ra=118, la=126, rsplay=50, lsplay=48)),
], t_end=3.2, rest=dict(ra=110, la=104, rsplay=58, lsplay=60, rbend=20, lbend=24, hpitch=-4))
FACES_R = [(0.0, "shock"), (0.45, "gasp"), (1.9, "laugh")]


def dream_tiko(g):
    if g < T_LAND:
        u = g - T_DREAM
        k = u / (T_LAND - T_DREAM)
        y = 6.5 * (1 - smooth(min(1.0, k)) ** 0.8)
        return stand(u, FLOAT, [(0.0, "shock"), (0.35, "grin")], x=0.0, z=0.0, yaw=180.0, y=y)
    u = g - T_LAND
    hop = 0.9 * math.sin(math.pi * min(1.0, max(0.0, (u - 1.95) / 0.42)))     # little jump of joy
    return stand(u, REVEAL, FACES_R, x=0.0, z=0.0, yaw=180.0, y=hop)


# ================================================================ Tiko on the global timeline
FACES_A = [(0.0, "smile"), (2.15, "confused")]
FACES_C1 = [(0.0, "determined"), (6.0, "scared"), (6.7, "confused")]
FACES_C2 = [(0.0, "confused"), (8.05, "determined"), (8.6, "smile")]


def walk_in(g):
    p = walk(W1, g, FACES_A)
    p["hy"] = p["hy"] + 18 * ss(2.05, 2.6, g)
    return p


def tiko(g):
    if g < TB0:
        return walk_in(g)
    if g < W2A.t0:
        return blend_upper(walk_in(g), discovery(g), ss(TB0, TB0 + 0.12, g))
    if g < W2B.t0:
        p = walk(W2A, g, FACES_C1, cautious=ss(W2A.t0, W2A.t0 + 0.5, g))
        p = mix(discovery(g), p, ss(W2A.t0, W2A.t0 + 0.5, g))          # legs too: the first step grows out of the stance
        if g > W2A.t1:                             # the pause: looks down at his own hand, then back up
            p["hpitch"] += 10 * ss(W2A.t1, W2A.t1 + 0.3, g) * (1 - ss(W2B.t0 - 0.25, W2B.t0 + 0.1, g))
        return p
    if g < 9.0:
        return mix(walk(W2A, g, FACES_C2, cautious=1.0), walk(W2B, g, FACES_C2, cautious=1.0), ss(W2B.t0, W2B.t0 + 0.5, g))
    if g < T_STEP:
        return blend_upper(walk(W2B, g, FACES_C2, cautious=1.0), at_portal(g), ss(9.0, 9.4, g))
    if g < T_DREAM:
        return mix(at_portal(g), step_in(g), ss(T_STEP, T_STEP + 0.45, g))
    return dream_tiko(g)


# ================================================================ shots
def _cam(pos, tgt, fov, ap=0.012):
    return Cam(np.asarray(pos, float), np.asarray(tgt, float), fov=fov, ap=ap)


class Guarded:
    """Framing guard for authored camera moves: if Tiko's head/hair would leave the frame (V10 safe margins), the aim
    pans/tilts just enough towards his head. Needed amounts are computed for every frame of the shot, widened and
    smoothed over time, so the correction is a calm, continuous pan - never a jump. guard_off(g) disables it."""
    keep = 0.88

    def raw(self, g):
        raise NotImplementedError

    def guard_off(self, g):
        return False

    def _weights(self):
        if getattr(self, "_w", None) is None:
            import cv2
            import cam_director as CD
            n = round(self.dur * FPS) + 1
            w = np.zeros(n)
            for k in range(n):
                g = self.g0 + k / FPS
                if self.guard_off(g):
                    continue
                p = dict(tiko(g)); p.pop("_gait", None)
                parts = CD.figure_parts(TIKO, p)
                Hd = np.vstack([parts["head"], parts["hair"]])
                hc = Hd.mean(0)
                pos, tgt, fov, ap = self.raw(g)
                def ratio(x):
                    return CD.frame_ratio(_cam(pos, lerp(np.asarray(tgt, float), hc, x), fov), Hd)[0]
                if ratio(0.0) <= self.keep:
                    continue
                lo, hi = 0.0, 1.0
                for _ in range(14):
                    mid = (lo + hi) / 2
                    if ratio(mid) <= self.keep:
                        hi = mid
                    else:
                        lo = mid
                w[k] = hi
            w = np.maximum.reduce([np.roll(w, s) for s in range(-6, 7)])          # act a little early / release late
            w = cv2.GaussianBlur(w.reshape(1, -1).astype(np.float32), (0, 0), 4.0).ravel()
            self._w = w
        return self._w

    def camera(self, t):
        g = self.g0 + t
        pos, tgt, fov, ap = self.raw(g)
        w = float(self._weights()[min(len(self._weights()) - 1, round(t * FPS))])
        if w > 0:
            p = dict(tiko(g)); p.pop("_gait", None)
            import cam_director as CD
            parts = CD.figure_parts(TIKO, p)
            hc = np.vstack([parts["head"], parts["hair"]]).mean(0)
            tgt = lerp(np.asarray(tgt, float), hc, w)
        return _cam(pos, tgt, fov, ap)


class Bedroom(DShot):
    set_name = "bedroom_v1"
    light = Wd.L_NIGHT
    sky = Wd.SKY_NIGHT
    shadow_center = (-10, 0, -4)
    g0 = 0.0

    def build_set(self, sc):
        Wd.bedroom(sc)

    def cast(self, t):
        return [(TIKO, tiko(self.g0 + t)), (SISTER, Wd.sister_asleep(self.g0 + t))]

    def props(self, sc, t):
        g = self.g0 + t
        Wd.duvet(sc, g)
        rip = [(g - T_TOUCH, (0.0, 0.0))] if g >= T_TOUCH else []
        if rip:
            u, v, w = Wd.portal_local(self.info["tiko"][0]["hand_r"])
            rip = [(g - T_TOUCH, (u * Wd.PORTAL_AB[0], v * Wd.PORTAL_AB[1]))]
        Wd.portal(sc, g, ripples=rip)
        Wd.dream_wisps(sc, g)

    def overlays(self, img, t, info):
        g = self.g0 + t
        cam = info["cam"]
        _, z = cam.world_to_screen(Wd.PORTAL)
        if z > 0.5:
            img = Wd.glow_overlay(img, cam, Wd.PORTAL, Wd.PORTAL_AB[1] * 1.25, 0.42 + 0.05 * math.sin(g * 5.1))
        return img


class T01(Bedroom):
    """0-3 s: Tiko walks in from the hall; the camera tracks him from the side (V10 director)."""
    name, dur, g0 = "T01", 3.0, 0.0

    def plan(self, t, parts):
        p = parts["tiko"][1]
        lead = np.array([[p["x"] + 4.5, 5.0, p["z"]]])           # room ahead in the walking direction
        return fig_plan(parts, ["tiko"], yaw=90, az=-70, elev=5, fill=0.6, tau=0.45, fov=36, extra=lead)


class T02(Guarded, Bedroom):
    """3-6 s: the discovery. Starts on Tiko's face, then follows his gaze round behind his shoulder to the portal."""
    name, dur, g0 = "T02", 3.0, 3.0

    def raw(self, g):
        k = ss(3.75, 5.75, g)
        phi = math.radians(lerp(46.0, -28.0, k))
        r = lerp(21.0, 16.0, k)
        h = lerp(7.4, 10.2, k)
        head = np.array([P1[0], 7.2, P1[1]])
        pos = head + np.array([r * math.sin(phi), h - 7.2, r * math.cos(phi)])
        tgt = lerp(head + np.array([0, -2.2, 0]), np.array([C2[0] * 0.5 + P1[0] * 0.5, 6.4, C2[1] * 0.5 + P1[1] * 0.5]), k)
        return pos, tgt, 36, 0.012


class T03(Guarded, Bedroom):
    """6-9 s: the cautious approach, seen from in front of him, from the portal's side (its violet light on his face)."""
    name, dur, g0 = "T03", 3.0, 6.0

    def raw(self, g):
        p = tiko(g)
        side = np.array([N2[1], -N2[0]])                         # along the disc, towards the room front
        base = C2 + N2 * 1.2 + side * 20.0                       # beside the portal, ahead of him: his face in its light
        drift = ss(6.0, 9.0, g) * 1.2                            # eases back as he comes closer
        pos = np.array([base[0] + side[0] * drift, 7.0, base[1] + side[1] * drift])
        k = 0.35                                                 # aim a little towards the portal, so it stays in frame
        tgt = np.array([lerp(p["x"], C2[0], k), 5.6, lerp(p["z"], C2[1], k)])
        return pos, tgt, 36, 0.012


class T04(Guarded, Bedroom):
    """9-11.2 s: the touch and the step through. Camera follows behind him into the light; swirl + white-out."""
    name, dur, g0 = "T04", 2.2, 9.0

    LAT = -7.0                                                   # over his reaching shoulder: hand + ripples visible

    def cam_d(self, g):                                          # distance from the portal plane: a slow push with him
        return lerp(lerp(18.0, 16.0, ss(9.0, T_STEP, g)), 9.0, ss(10.2, 11.15, g))

    def guard_off(self, g):
        return g >= 10.95                                         # he is half inside the light: the white-out takes over

    def raw(self, g):
        side = np.array([N2[1], -N2[0]])
        d = self.cam_d(g)
        lat = lerp(self.LAT, self.LAT / 3, ss(10.2, 11.15, g))
        pos2 = C2 + N2 * d + side * lat
        pos = np.array([pos2[0], lerp(8.0, 7.2, ss(10.2, 11.15, g)), pos2[1]])
        p = tiko(g)
        mid = np.array([lerp(p["x"], Wd.PORTAL[0], 0.5), 6.2, lerp(p["z"], Wd.PORTAL[2], 0.5)])
        tgt = lerp(mid, np.array(Wd.PORTAL), ss(10.3, 11.1, g))
        return pos, tgt, 36, 0.012

    def overlays(self, img, t, info):
        img = super().overlays(img, t, info)
        g = self.g0 + t
        cam = info["cam"]
        (cx, cy), _ = cam.world_to_screen(Wd.PORTAL)
        tw = ss(10.7, 11.15, g)
        if tw > 0:
            img = twirl(img, (cx, cy), 2.6 * tw, 900)
        wo = ss(10.85, 11.17, g)
        if wo > 0:
            white = np.full_like(img, (255, 236, 250))
            img = (img * (1 - wo) + white * wo).astype(np.uint8)
        return img


def twirl(img, c, strength, radius):
    import cv2
    H_, W_ = img.shape[:2]
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    dx, dy = xx - c[0], yy - c[1]
    r = np.sqrt(dx * dx + dy * dy)
    a = strength * np.clip(1 - r / radius, 0, 1) ** 2
    ca, sa = np.cos(a), np.sin(a)
    mx = c[0] + dx * ca - dy * sa
    my = c[1] + dx * sa + dy * ca
    return cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class Dream(DShot):
    set_name = "dream_v1"
    light = Wd.L_DREAM
    sky = Wd.SKY_DREAM
    shadow_center = (0, 0, 0)
    g0 = 0.0

    def build_set(self, sc):
        Wd.dream(sc)

    def cast(self, t):
        return [(TIKO, tiko(self.g0 + t))]

    def props(self, sc, t):
        Wd.dream_motes(sc, self.g0 + t)


class T05(Guarded, Dream):
    """11.2-12 s: out of the white - Tiko floats down onto a tiny island in the sky."""
    name, dur, g0 = "T05", 0.8, T_DREAM

    def raw(self, g):
        k = ss(T_DREAM, 12.0, g)
        pos = np.array([9.5, lerp(3.4, 3.0, k), -16.5])
        tgt = np.array([0.0, lerp(9.6, 6.4, k), 0.0])
        return pos, tgt, 40, 0.012

    def overlays(self, img, t, info):
        g = self.g0 + t
        wo = 1 - ss(T_DREAM, T_DREAM + 0.38, g)
        if wo > 0:
            white = np.full_like(img, (255, 236, 250))
            img = (img * (1 - wo) + white * wo).astype(np.uint8)
        return img


class T06(Guarded, Dream):
    """12-15 s: the reveal. Low behind his shoulder, then a crane up and back: a floating world of islands, upside-down
    waterfalls, giant toy bricks, a staircase into the sky and a giant moon - with Tiko small in the foreground."""
    name, dur, g0 = "T06", 3.0, 12.0

    def raw(self, g):
        k = ss(12.3, 15.0, g)
        phi = math.radians(lerp(15.0, 24.0, k))
        r = lerp(13.0, 46.0, k)
        h = lerp(5.6, 20.0, k)
        pos = np.array([r * math.sin(phi), h, r * math.cos(phi)])
        tgt = lerp(np.array([-6.0, 12.0, -40.0]), np.array([-68.0, -16.0, -150.0]), k)
        return pos, tgt, 40, 0.004


SHOTS = [T01(), T02(), T03(), T04(), T05(), T06()]
