"""EP009 package A - street / bus stop (writers/7_shotplan.md "Paket A", timeline writers/8_schnitt_EP009.md).

Shots (durations include the 0.2 s breath up to the next shot; VO word times from the placeholder lines.json):
  Z0    2.00  V04 "I always thought that meant I'm worth nothing."   close push-in on Tiko, the adults turn away
  R01a  1.00  V05 "Pay someone's price,"                             a woman pays the bus driver at the door
  R01b  1.20  "and they're yours for a day."                         H1 wide: $15 -> SOLD on "yours", the bus U-turns
  S01a  2.10  V06 "My sister sold herself for a juice box."           she snaps the juice box, tag -> SOLD, first sip
  S01b  2.20  V07 "She carried a kid's backpack all afternoon."       b1 close on her bliss / b2 cut on "backpack"
  M1    0.93  V12 "He bought my teacher,"                            over Bill's shoulder: cash -> SOLD -> she fans him
  M2    0.80  "the cops,"                                            low angle: SOLD cop clicks his heels, salutes
  M3    0.55  "and Dad."                                             high angle: Dad stiff behind a lawn mower, SOLD
  E01a  1.40  V21 "The billionaire left that night."                  dusk: the moving van drives out of frame
  E01b  1.70  "His tag? Three dollars."                               close on Bill in the cab: tag snaps to $3

Acting: System 3 (engine/acting.py V2, pose-to-pose: start pose -> anticipation -> main pose -> reaction ->
follow-through -> rest) for every figure the scene is about; life2 only underneath (gaze keys, breath, blinks).
Props for the other packages: P_mower (lawn mower, used again in P08a) and P_van (moving van, B01 / E01)."""
import math
import os
import sys

import numpy as np

import acting
import cast_ext
import cinecam as CC
import kit
import life2
import mfig
import r3d2
import sysui
import w9
from w9 import (TIKO, SISTER, KID, LADY, BILL, PASSER, GRAN2, WY, ROAD_Y, ss, _cam, lerp, Mt, My, Mx, Mz, Ms, stand,
                simple, price_tag, head_world, P_bus, P_cash, P_juicebox, P_backpack)
from r3d2 import MAT_GLASS, MAT_EMIT, MAT_MATTE
from h5 import SMALL
from hk9 import bus_state

TAG, TAG_BG = 60, 44                      # price tags: constant screen size over all set-ups (L7)
_H = acting._hermite

# acting-only expressions (parameter mixes of existing face features, no new artwork; mouths closed - no teeth)
for _k, _v in {
        "_hope": dict(eo=1.1, es=1.06, ba=-9.0, by=0.09, mc=0.35, mo=0.0, mw=0.36, sk=0.0, pup=1.0),
        "_hurt": dict(eo=0.92, ba=-17.0, by=0.07, mc=-0.35, mo=0.0, mw=0.34, sk=0.0, pup=1.0),
        "_beam": dict(eo=0.0, hap=1.0, ba=-6.0, by=0.08, mc=0.95, mo=0.0, mw=0.46, sk=0.0),
        "_eager": dict(eo=1.2, es=1.1, ba=-10.0, by=0.1, mc=0.65, mo=0.0, mw=0.42, sk=0.0, pup=1.0),
        "_forced": dict(eo=0.95, ba=-15.0, by=0.07, mc=0.6, mo=0.0, mw=0.46, sk=0.0, pup=1.0),
        "_empty": dict(eo=0.74, ba=-8.0, by=0.02, mc=-0.45, mo=0.0, mw=0.34, sk=0.0, pup=1.0),
        "_stiff": dict(eo=1.08, ba=8.0, by=0.0, mc=0.05, mo=0.0, mw=0.30, sk=0.0, pup=1.0),
        "_proud": dict(eo=0.8, ba=4.0, by=0.02, mc=0.7, mo=0.0, mw=0.42, sk=0.0, pup=1.0),
        # R2 (19.12.): Z0 'worth nothing' in steps, no smile: blank (waiting) -> lids drop (looks down) -> sad
        "_blank": dict(eo=1.0, ba=-5.0, by=0.05, mc=-0.05, mo=0.0, mw=0.32, sk=0.0, pup=1.0),
        "_low": dict(eo=0.84, ba=-19.0, by=0.08, mc=-0.3, mo=0.0, mw=0.32, sk=0.0, pup=1.0),
        # R2: E01b Bill reads his own tag - a small, hollow surprise (mouth shut)
        "_sip": dict(eo=0.0, hap=1.0, ba=-8.0, by=0.08, mc=0.15, mo=0.0, mw=0.2, sk=0.0),     # R2: S01b sucking, no teeth
        "_hollow": dict(eo=0.98, es=1.04, ba=-10.0, by=0.1, mc=-0.5, mo=0.0, mw=0.32, sk=0.0, pup=1.0)}.items():
    mfig.FACE.setdefault(_k, _v)


# ================================================================ helpers
def K(t, keys):
    """Keyed channels: keys = [(t, {channel: value})] -> {channel: value at t} (monotone Hermite, slow in / slow out)."""
    chans = set()
    for _, d in keys:
        chans |= set(d)
    return {c: _H([(kt, d[c]) for kt, d in keys if c in d], t) for c in chans}


def static_cam(subject, dist, fov, azim, elev, side=0.0, mode="STATIC", t1=10.0, **kw):
    return CC.CineCam([CC.Seg(mode, 0.0, t1, subject, dist=dist, fov=fov, azim=azim, elev=elev, side=side, **kw)],
                      floor=WY + 1.0)


def cam_of(CAM, t):
    pos, tgt, fov = CAM(t)
    return _cam(list(pos), list(tgt), fov, 0.004)


def face_pt(x, z, h=8.9):
    return (x, WY + h, z)


def tag_pop(t, t0, dur=0.22):
    """Scale of a tag that pops in at t0 (0 before, small overshoot, 1)."""
    u = (t - t0) / dur
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return 1.0 + 0.18 * math.sin(math.pi * u) - (1 - u) ** 3


def mix_light(a, b, w):
    """Light between a and b (colours, ambient, exposure; the key direction stays - shadows do not swim)."""
    if w <= 0:
        return a
    import copy
    L = copy.copy(a)
    for k in ("key_c", "fill_c", "rim_c", "sky", "ground", "env_top", "env_hor", "env_bot", "fog"):
        setattr(L, k, getattr(a, k) * (1 - w) + getattr(b, k) * w)
    L.amb_i = a.amb_i * (1 - w) + b.amb_i * w
    L.exposure = a.exposure * (1 - w) + b.exposure * w
    return L


L_GOLD = r3d2.Light(key=(-0.55, 0.66, 0.5), key_col=(1.0, 0.72, 0.42), key_i=2.7, fill=(0.75, 0.25, 0.55),
                    fill_col=(0.75, 0.62, 0.85), fill_i=0.34, rim=(0.55, 0.45, -0.75), rim_col=(1.0, 0.66, 0.36), rim_i=1.3,
                    sky=(0.55, 0.48, 0.5), ground=(0.36, 0.26, 0.18), amb_i=0.66, env_top=(0.5, 0.5, 0.75),
                    env_hor=(0.95, 0.66, 0.45), env_bot=(0.22, 0.17, 0.14), exposure=0.72)


# ================================================================ cast
TEACHER = cast_ext._fig("teacher", "#C8892E", "#3A3F4A", "bun", mfig.C("#4A2C1A"), brows=mfig.C("#4A2C1A"),
                        torso_print=("plain",), face_extra=("glasses",))
COP = w9.named(mfig.COP, "cop")
DAD = kit.DAD
DRIVER = cast_ext._fig("driver", "#3C64A8", "#22283A", "bald", mfig.C("#3A2A1E"), acc=("postcap",),
                       brows=mfig.C("#3A2A1E"), torso_print=("plain",), face_extra=("mustache",))


# ================================================================ props (exported: P_mower for P08a, P_van for B01)
MOWER_GRIP = (0.0, 4.55, -5.2)          # local grip centre (handle bar) of P_mower, deck centre on the ground = origin


def P_mower(sc, M_, owner="mower", run=0.0, t=0.0, col=(206, 46, 40)):
    """Push lawn mower. Origin = ground under the deck centre, forward = local +z, the handle rises backward to the grip
    bar at MOWER_GRIP (width 4.2). run 0..1 = engine on (the body hums a little)."""
    hum = 0.04 * run * math.sin(t * 95.0)
    B = M_ @ Mt(0, hum, 0)
    sc.add("box", (4.4, 1.1, 4.6, 0.45), B @ Mt(0, 1.25, 0.2), col, 0.55, owner=owner)                      # deck
    sc.add("box", (4.6, 0.3, 4.8, 0.12), B @ Mt(0, 0.75, 0.2), (40, 40, 44), 0.5, owner=owner)              # skirt
    sc.add("cyl", (1.15, 1.25, 1.5, 18), B @ Mt(0, 2.45, 0.6), (44, 44, 48), 0.6, owner=owner)             # engine
    sc.add("cyl", (0.9, 0.9, 0.3, 18), B @ Mt(0, 3.3, 0.6), (220, 220, 224), 0.7, owner=owner)             # cap
    sc.add("box", (1.6, 1.8, 1.2, 0.3), B @ Mt(0, 1.9, -2.9), (60, 120, 50), 0.5, owner=owner)             # grass bag
    for sx in (-1, 1):
        for wz in (-1.7, 2.1):
            sc.add("cyl", (0.7, 0.7, 0.45, 16), M_ @ Mt(sx * 2.35, 0.7, wz) @ Mz(90), (30, 30, 32), 0.4, owner=owner)
            sc.add("cyl", (0.32, 0.32, 0.5, 12), M_ @ Mt(sx * 2.38, 0.7, wz) @ Mz(90), (190, 190, 196), 0.7, owner=owner)
    gx, gy, gz = MOWER_GRIP
    dy, dz = gy - 1.5, gz + 1.6                                       # handle bars: from the deck back edge to the grip
    ln = math.hypot(dy, dz)
    ang = math.degrees(math.atan2(-dz, dy))
    for sx in (-1, 1):
        sc.add("cyl", (0.13, 0.13, ln, 8), M_ @ Mt(sx * 2.0, 1.5 + dy / 2, -1.6 + dz / 2) @ Mx(-ang), (36, 36, 40), 0.7,
               owner=owner)
    sc.add("cyl", (0.17, 0.17, 4.3, 10), M_ @ Mt(0, gy, gz) @ Mz(90), (30, 30, 34), 0.5, owner=owner)       # grip bar


VAN_SEAT = (7.4, 0.5, -1.9)              # local driver seat: y = pose y of a seated minifig (hips sit at y + 3.2)
VAN_L, VAN_W = 22.0, 9.0


def P_van(sc, M_, owner="van", light=0.0, t=0.0, col=(244, 244, 238), stripe=(214, 168, 52)):
    """Small moving van (box truck), forward = local +x, origin = ground centre. Cargo box x -11..3, cab x 3..10.5 with
    open side windows (the driver at VAN_SEAT is visible). light 0..1 = pale cab light at night."""
    def B(cx, cy, cz, sx, sy, sz, c, g=0.55, mat=None, r=0.3, sh=True):
        kw = dict(owner=owner, shadow=sh)
        if mat is not None:
            kw["mat"] = mat
        sc.add("box", (sx, sy, sz, r), M_ @ Mt(cx, cy, cz), c, g, **kw)
    W2 = VAN_W / 2
    B(-4.0, 9.3, 0.0, 14.0, 12.6, VAN_W, col, 0.5)                                         # cargo box
    B(-4.0, 6.2, W2 + 0.05, 13.6, 1.0, 0.1, stripe, 0.6, r=0.05, sh=False)                 # gold stripes
    B(-4.0, 6.2, -W2 - 0.05, 13.6, 1.0, 0.1, stripe, 0.6, r=0.05, sh=False)
    B(-4.0, 2.4, 0.0, 15.0, 1.2, VAN_W - 0.4, (40, 40, 44), 0.5)                          # chassis
    B(6.8, 4.1, 0.0, 7.4, 3.4, VAN_W, col, 0.55)                                           # cab lower body
    B(10.4, 3.4, 0.0, 0.5, 1.4, VAN_W - 0.6, (200, 200, 204), 0.9, r=0.1)                  # bumper
    B(6.6, 12.2, 0.0, 7.4, 0.8, VAN_W, col, 0.55)                                          # cab roof
    B(3.4, 8.8, 0.0, 0.8, 6.0, VAN_W, col, 0.55)                                           # back wall of the cab
    for sz in (-1, 1):                                                                     # pillars (windows open)
        B(10.0, 8.8, sz * (W2 - 0.35), 0.6, 6.0, 0.6, col, 0.55, r=0.1)
        B(4.1, 8.8, sz * (W2 - 0.35), 0.5, 6.0, 0.5, col, 0.55, r=0.1)
    B(10.1, 8.8, 0.0, 0.2, 5.8, VAN_W - 1.2, (70, 96, 116), 0.95, MAT_GLASS, r=0.05)       # windshield
    for sx in (-1, 1):                                                                     # head lights
        sc.add("sph", (), M_ @ Mt(10.6, 4.6, sx * (W2 - 1.4)) @ Ms(0.6), (255, 250, 220), 0.3, mat=MAT_EMIT, owner=owner,
               shadow=False)
    for sz in (-1.9, 1.9):                                                                 # seats
        B(7.4, 3.3, sz, 2.6, 0.6, 2.4, (60, 50, 44), 0.4)
        B(6.0, 5.4, sz, 0.5, 4.0, 2.4, (60, 50, 44), 0.4)
    sc.add("cyl", (1.0, 1.0, 0.2, 18), M_ @ Mt(9.5, 6.4, -1.9) @ Mz(60), (30, 30, 34), 0.5, owner=owner)   # wheel
    if light > 0:
        sc.add("box", (1.6, 0.2, 1.2, 0.1), M_ @ Mt(7.0, 11.7, 0.0), tuple(int(c * (0.6 + 1.4 * light)) for c in (250, 236, 190)),
               0.4, mat=MAT_EMIT, owner=owner, shadow=False)
    for wx in (-7.5, 7.0):                                                                 # wheels
        for sz in (-1, 1):
            spin = -math.degrees(t * 6.0)
            sc.add("cyl", (1.9, 1.9, 1.2, 22), M_ @ Mt(wx, 1.9, sz * (W2 - 0.4)) @ Mx(90) @ My(spin), (26, 26, 28), 0.4,
                   owner=owner)
            sc.add("cyl", (0.9, 0.9, 1.26, 14), M_ @ Mt(wx, 1.9, sz * (W2 - 0.4)) @ Mx(90), (196, 196, 200), 0.7, owner=owner)


def van_seat_world(M_):
    return (M_ @ np.array([VAN_SEAT[0], VAN_SEAT[1], VAN_SEAT[2], 1.0]))[:3]


# ================================================================ Z0  Tiko at the bus stop: "I always thought that meant I'm worth nothing."
TK = (4.0, 1.0)
Z_PASS = (3.88, -7.0)


class Z0(w9.Street9):
    """Close push-in on Tiko. Intent: he hopes one of the adults with a price will look at him - they turn away, and it
    lands: 'worth nothing'. Hope -> notices (brows up, holds his breath) -> the gaze sinks on 'worth' -> shoulders and head
    drop on 'nothing', a blink, a moving hold to the cut."""
    name, dur = "Z0", 2.00
    film = dict(focus="tiko")
    CAM = static_cam((TK[0], WY + 7.45, TK[1]), 14.0, 28, -15.0, 3.0, side=0.32, mode="EMOTIONAL_PUSH_IN", push=0.12,
                     rate=0.0)
    life2 = dict(
        look={"tiko": life2.gaze_keys([(0.0, face_pt(*Z_PASS)), (1.12, (1.2, WY + 0.4, 5.0), 0.45)]),
              "passer": life2.gaze_keys([(0.0, face_pt(*TK)), (0.44, (-22.0, WY + 9.0, -2.0), 0.42)])},
        calm={"tiko": [(1.75, 2.0)]})
    acting = dict(
        intensity=0.8,
        tiko=dict(moves=[(-0.3, "pose", dict(drift=0.08, seq=(
            # hope: leans a touch toward the passer, chin up, hands a little forward
            (0.25, dict(body_lean=-1.4, twist=3.0, hpitch=-3.0, hroll=-3.0, pelvis_x=0.04, ra=4.0, la=3.0), 0.6),
            # he notices the turn: straightens, holds his breath (small lift), arms tighten
            (0.98, dict(body_lean=0.6, twist=1.5, hpitch=-2.2, hroll=-1.0, pelvis_y=0.02, ra=5.5, la=4.5, rbend=6.0,
                        lbend=6.0), 0.42),
            # "worth": the gaze sinks, the head starts to follow
            (1.48, dict(body_lean=-1.0, twist=1.0, hpitch=4.5, hroll=-1.5, pelvis_y=0.0, ra=2.0, la=1.5)),
            # "nothing": the air goes out - chest caves, shoulders and head drop, knees give a little
            (1.88, dict(body_lean=-4.8, hpitch=9.0, hroll=-3.0, pelvis_y=-0.08, ra=-3.0, la=-3.0, rbend=-6.0,
                        lbend=-6.0), 0.5))))],
                  # R2: no smile at any point - blank -> notices (brows up, mouth shut) -> lids drop with the gaze
                  # ("worth") -> sad on "nothing"
                  faces=[(0.0, "_blank"), (0.64, ("_wide", 0.45), 0.3), (1.10, "_low", 0.4),
                         (1.47, ("sad", 0.8), 0.45)]),
        passer=dict(intensity=0.8, moves=[(0.40, "pose", dict(seq=(
            (0.10, dict(hpitch=-1.0, body_lean=0.4)),                               # a glance down at him (anticipation)
            (0.55, dict(twist=-11.0, body_roll=1.5, hpitch=-2.5, hroll=2.0, pelvis_x=0.10, body_lean=1.5), 0.8))))],
                    faces=[(0.0, "neutral"), (0.45, ("serious", 0.6), 0.4)]))


    def cast(self, t):
        pt = stand(t, SMALL, [(0.0, "neutral")], x=TK[0], y=WY, z=TK[1], yaw=-6.0)
        pp = simple(t, [(0.0, "neutral")], x=Z_PASS[0], z=Z_PASS[1], yaw=12.0, y=WY)
        return [(TIKO, pt), (PASSER, pp)]

    def props(self, sc, t):                       # the bus stop: pole + sign behind him on the right
        x, z = 7.6, -2.6
        sc.add("cyl", (0.12, 0.12, 9.0, 8), Mt(x, WY + 4.5, z), (90, 96, 104), 0.6)
        sc.add("box", (3.2, 3.2, 0.3, 0.3), Mt(x, WY + 9.4, z), (40, 110, 200), 0.5)
        sc.add("box", (2.2, 0.8, 0.32, 0.1), Mt(x, WY + 9.9, z), (250, 250, 250), 0.5)

    def camera(self, t):
        return cam_of(self.CAM, t)

    def overlays(self, img, t, info):
        cam = info["cam"]
        I = info.get("info", info)
        if "passer" in I:
            img, _ = price_tag(img, cam, head_world(info, "passer"), "$40", size=TAG_BG, lift=0.4, t=t, alpha=0.9)
        img, _ = price_tag(img, cam, head_world(info, "tiko"), "$0", size=TAG, lift=0.05, t=t)   # R2: lower (frame top)
        return img


# ================================================================ R01a  "Pay someone's price,"
LADY_A = (-18.76, 1.95)
LADY_YAW_A = -40.0
DRV_A = (-19.26, 8.98)
DRV_YAW_A = 215.0
T_PAY = 0.58                    # "price"


class R01a(w9.Street9):
    """A woman at the bus door pays the driver. Intent: she wants this bus, now - she pays without a second thought.
    Cash arm pulls back a little (anticipation), reaches on 'price', lets go; she straightens, chin up (done deal).
    The driver (stepped out at the door) leans in to take it, looks at the cash, one nod. Both cheat 3/4 to the lens."""
    name, dur = "R01a", 1.00
    film = dict(focus="lady")
    CAM = static_cam((-19.0, WY + 6.4, 5.5), 27.0, 36, -118.0, 4.0, side=0.0)
    life2 = dict(look={"lady": life2.gaze_keys([(0.0, (DRV_A[0] - 0.6, WY + 5.0, DRV_A[1] - 2.5)),
                                                (0.70, face_pt(DRV_A[0], DRV_A[1]), 0.3)]),
                       "driver": life2.gaze_keys([(0.0, face_pt(*LADY_A)), (0.66, (-19.4, WY + 4.6, 8.0), 0.22),
                                                  (0.90, face_pt(*LADY_A), 0.3)])})
    acting = dict(
        intensity=1.0,
        lady=dict(moves=[(0.0, "pose", dict(seq=(
            (0.18, dict(body_lean=1.4, twist=3.0, hpitch=-1.0)),                    # anticipation: weight back
            (0.52, dict(body_lean=-3.2, twist=-4.0, hpitch=1.5, pelvis_y=-0.02)),   # reaches in on "price"
            (0.86, dict(body_lean=1.8, twist=-1.0, hpitch=-3.5, hroll=-3.0), 0.3))))],  # done deal: chin up
                  faces=[(0.0, ("smile", 0.5)), (0.55, ("determined", 0.4), 0.25), (0.82, "_proud", 0.4)]),
        driver=dict(moves=[(0.0, "pose", dict(seq=(
            (0.30, dict(body_lean=-2.0, hpitch=1.5)),
            (0.62, dict(body_lean=-3.0, hpitch=3.0, twist=3.0)),                   # takes it
            (0.78, dict(body_lean=-0.5, hpitch=5.5)),                                # looks at the cash
            (0.92, dict(body_lean=0.5, hpitch=-1.5), 0.2)))), (0.80, "nod", dict(amp=0.9))],
                    faces=[(0.0, "neutral"), (0.62, ("smile", 0.6), 0.3)]))

    def lady_arm(self, t):
        return K(t, [(0.0, dict(la=30.0, lbend=58.0, lsplay=22.0, lh=10.0)), (0.24, dict(la=24.0, lbend=70.0)),
                     (T_PAY, dict(la=66.0, lbend=10.0, lsplay=16.0, lh=0.0)), (0.66, dict(la=64.0, lbend=12.0)),
                     (0.98, dict(la=14.0, lbend=30.0, lsplay=24.0, lh=8.0))])

    def driver_arm(self, t):
        return K(t, [(0.0, dict(ra=10.0, rbend=26.0, rsplay=24.0)), (0.36, dict(ra=40.0, rbend=30.0)),
                     (T_PAY, dict(ra=66.0, rbend=16.0, rsplay=18.0)), (0.70, dict(ra=58.0, rbend=40.0)),
                     (0.95, dict(ra=42.0, rbend=88.0, rsplay=22.0))])

    def cast(self, t):
        pl = simple(t, [(0.0, "smile")], x=LADY_A[0], z=LADY_A[1], yaw=LADY_YAW_A, y=WY)
        pl.update(self.lady_arm(t))
        pl["lock_l"] = True
        if t < T_PAY + 0.03:
            pl["hold_l"] = kit.hold_world(P_cash, LADY_YAW_A, (0, 0.25, 0.3), n=4)
        pd = simple(t, [(0.0, "neutral")], x=DRV_A[0], z=DRV_A[1], yaw=DRV_YAW_A, y=ROAD_Y)
        pd.update(self.driver_arm(t))
        pd["lock_r"] = True
        if t >= T_PAY + 0.03:
            pd["hold_r"] = kit.hold_world(P_cash, DRV_YAW_A, (0, 0.25, 0.3), n=4)
        return [(LADY, pl), (DRIVER, pd),
                (PASSER, simple(t, [(0.0, "neutral")], x=-4.0, z=-3.0, yaw=-60.0, y=WY)),
                (GRAN2, simple(t, [(0.0, "neutral")], x=0.5, z=-6.5, yaw=-80.0, y=WY))]

    def props(self, sc, t):
        x, z, yaw, roll, slide = bus_state(0.0)
        P_bus(sc, x, z, yaw, roll, slide, t)
        del sc.prims[-3:]                         # the driver stands outside at the door in this set-up
        sc.add("cyl", (0.12, 0.12, 9.0, 8), Mt(-12.0, WY + 4.5, 5.6), (90, 96, 104), 0.6)
        sc.add("box", (3.2, 3.2, 0.3, 0.3), Mt(-12.0, WY + 9.4, 5.6), (40, 110, 200), 0.5)
        sc.add("box", (2.2, 0.8, 0.32, 0.1), Mt(-12.0, WY + 9.9, 5.6), (250, 250, 250), 0.5)

    def camera(self, t):
        return cam_of(self.CAM, t)

    def overlays(self, img, t, info):
        cam = info["cam"]
        I = info.get("info", info)
        for nm, txt in (("passer", "$40"), ("gran2", "$8")):
            if nm in I:
                img, _ = price_tag(img, cam, head_world(info, nm), txt, size=TAG_BG, lift=1.0, t=t, alpha=0.9)
        img, _ = price_tag(img, cam, head_world(info, "lady"), "$22", size=TAG_BG + 4, lift=1.0, t=t)
        img, _ = price_tag(img, cam, head_world(info, "driver"), "$15", size=TAG, lift=1.0, t=t)
        return img


# ================================================================ R01b  "and they're yours for a day."
T_SOLD_B, BUS_DT = 0.36, 0.65               # SOLD on "yours"; bus clock: its U-turn (1.15 in H1) starts at 0.50 here


class R01b(w9.Street9):
    """H1 wide, locked: the driver's $15 is stamped SOLD on 'yours' and the full bus throws a U-turn (it now goes where
    she wants). She laughs and waves her bus around, high and out to the side."""
    name, dur = "R01b", 1.20
    film = dict(focus="lady")
    life2 = dict(look={"lady": life2.gaze_keys([(0.0, (-18.0, WY + 9.0, 14.0)), (0.55, (-6.0, WY + 9.0, 20.0), 0.4)])})
    acting = dict(
        intensity=1.4,
        lady=dict(moves=[(0.30, "pose", dict(seq=(
            (0.10, dict(body_lean=-1.0, hpitch=1.0)),                                # anticipation
            (0.35, dict(body_lean=3.5, hpitch=-5.0, hroll=4.0, twist=5.0), 0.5)))),  # laughs, head back
            (0.42, "wave_high", dict(hand="r", dur=0.75))],
                  faces=[(0.0, "_proud"), (0.40, "laugh", 0.3)]))

    def cast(self, t):
        pl = simple(t, [(0.0, "smile")], x=LADY_A[0], z=LADY_A[1], yaw=lerp(-30.0, 15.0, ss(0.5, 1.1, t)), y=WY)
        return [(LADY, pl), (PASSER, simple(t, [(0.0, "neutral")], x=-4.0, z=-3.0, yaw=-60.0, y=WY)),
                (GRAN2, simple(t, [(0.0, "neutral")], x=0.5, z=-6.5, yaw=-80.0, y=WY))]

    def props(self, sc, t):
        x, z, yaw, roll, slide = bus_state(t + BUS_DT)
        P_bus(sc, x, z, yaw, roll, slide, t)
        sc.add("cyl", (0.12, 0.12, 9.0, 8), Mt(-12.0, WY + 4.5, 5.6), (90, 96, 104), 0.6)
        sc.add("box", (3.2, 3.2, 0.3, 0.3), Mt(-12.0, WY + 9.4, 5.6), (40, 110, 200), 0.5)
        sc.add("box", (2.2, 0.8, 0.32, 0.1), Mt(-12.0, WY + 9.9, 5.6), (250, 250, 250), 0.5)

    def driver_head(self, t):
        x, z, yaw, roll, slide = bus_state(t + BUS_DT)
        return P_bus(_Dummy(), x, z, yaw, roll, slide, t)[:3]

    def camera(self, t):
        return _cam([-72.0, 36.0, 16.0], [-12.0, 6.0, 15.0], 48, 0.002)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img, _ = price_tag(img, cam, self.driver_head(t), "$15", sold=max(0.0, t - T_SOLD_B), size=TAG, lift=6.0, t=t)
        img, _ = price_tag(img, cam, head_world(info, "lady"), "$22", size=TAG_BG + 4, lift=1.3, t=t)
        return img


class _Dummy:
    def add(self, *a, **k):
        pass


# ================================================================ S01a  "My sister sold herself for a juice box."
SIS = (2.6, 2.0)
SIS_YAW = -58.0
KID_A = (-3.68, 0.39)
T_GRAB, T_TAG, T_SOLD_S, T_SIP = 0.50, 0.75, 1.45, 1.62


class S01a(w9.Street9):
    """The sister and a juice box. Intent: she wants that juice box more than anything - the price is a detail.
    Polite smile, eyes on the box; a tiny lift (eyes light up) and she SNAPS it (0.2 s, on 'sold'), pulls it to her
    chest, a proud nod when her tag appears; SOLD; the first sip - shoulders drop, bliss. The kid is only a hand and a
    shoulder at the left edge (his backpack stays out of the picture until S01b)."""
    name, dur = "S01a", 2.10
    film = dict(focus="sister")
    CAM = static_cam((SIS[0] - 1.0, WY + 5.4, SIS[1]), 19.0, 34, -20.0, 2.0, side=0.0)
    life2 = dict(look={"sister": life2.gaze_keys([(0.0, (0.3, WY + 4.6, 3.3)), (0.80, (-1.0, WY + 7.6, 4.5), 0.3),
                                                  (1.30, (0.6, WY + 6.0, 4.0), 0.3)]),
                       "kid": life2.gaze_keys([(0.0, face_pt(SIS[0], SIS[1], 7.2))])},
                 calm={"sister": [(1.85, 2.1)]})
    acting = dict(
        intensity=1.3,
        sister=dict(moves=[(0.0, "pose", dict(drift=0.1, seq=(
            (0.12, dict(body_lean=-1.5, hpitch=3.0, hroll=2.0)),                    # eyes on the box
            (0.38, dict(body_lean=1.0, hpitch=1.0, pelvis_y=0.03, hroll=3.0)),       # lights up (anticipation)
            (0.56, dict(body_lean=-4.0, twist=-6.0, hpitch=2.0, hroll=1.0)),         # the snap
            (0.78, dict(body_lean=2.0, twist=-2.0, hpitch=-2.0, hroll=6.0)),         # pulls it in, proud
            (0.92, dict(body_lean=2.0, twist=-2.0, hpitch=5.0, hroll=5.0)),          # nod
            (1.08, dict(body_lean=2.0, twist=-2.0, hpitch=-1.5, hroll=6.0), 0.3),
            (1.52, dict(body_lean=2.6, hpitch=-3.0, hroll=7.0, pelvis_y=0.03)),      # SOLD: up on the toes
            (1.80, dict(body_lean=-1.0, hpitch=-2.0, hroll=4.0, pelvis_y=-0.03, la=-2.0), 0.3))))],  # sip: bliss
                    faces=[(0.0, ("smile", 0.6)), (0.34, "_eager", 0.25), (0.80, "_beam", 0.3), (1.40, "_proud", 0.3),
                           (1.70, "_beam", 0.35)]),
        kid=dict(intensity=1.0, moves=[(0.55, "pose", dict(seq=((0.35, dict(body_lean=1.5, hpitch=-1.0)),)))],
                 faces=[(0.0, "smile")]))

    def sister_arm(self, t):
        return K(t, [(0.0, dict(ra=4.0, rbend=26.0, rsplay=24.0, rh=10.0)), (0.36, dict(ra=-2.0, rbend=30.0)),
                     (T_GRAB, dict(ra=62.0, rbend=28.0, rsplay=14.0, rh=0.0)),
                     (0.74, dict(ra=40.0, rbend=96.0, rsplay=20.0, rh=-10.0)), (1.40, dict(ra=38.0, rbend=98.0)),
                     (T_SIP + 0.14, dict(ra=85.0, rbend=75.0, rsplay=0.0, rroll=40.0, rh=-10.0)),
                     (2.10, dict(ra=84.0, rbend=76.0))])

    def kid_arm(self, t):
        return K(t, [(0.0, dict(ra=58.0, rbend=18.0, rsplay=14.0)), (T_GRAB, dict(ra=60.0, rbend=16.0)),
                     (0.80, dict(ra=18.0, rbend=30.0, rsplay=22.0)), (1.2, dict(ra=10.0, rbend=26.0))])

    def cast(self, t):
        ps = simple(t, [(0.0, "smile")], x=SIS[0], z=SIS[1], yaw=SIS_YAW, y=WY)
        ps.update(self.sister_arm(t))
        ps["lock_r"] = True
        if t >= T_GRAB:
            ps["hold_r"] = kit.hold_world(P_juicebox, SIS_YAW + 90.0, (0, 0.45, 0.1))
        pk = simple(t, [(0.0, "smile")], x=KID_A[0], z=KID_A[1], yaw=SIS_YAW + 180.0 - 8.0, y=WY)
        pk.update(self.kid_arm(t))
        pk["lock_r"] = True
        if t < T_GRAB:
            pk["hold_r"] = kit.hold_world(P_juicebox, SIS_YAW + 90.0, (0, 0.45, 0.1))
        return [(SISTER, ps), (KID, pk)]

    def camera(self, t):
        return cam_of(self.CAM, t)

    def overlays(self, img, t, info):
        cam = info["cam"]
        s = tag_pop(t, T_TAG)
        if s > 0:
            img, _ = price_tag(img, cam, head_world(info, "sister"), "1 JUICE BOX", sold=max(0.0, t - T_SOLD_S), size=TAG,
                               lift=1.0, t=t, scale=s)
        return img


# ================================================================ S01b  "She carried a kid's backpack all afternoon."
T_CUT_B, T_GOLD, T_SUCK, T_THUMB = 0.86, 1.30, 1.32, 1.70
SIS_B = (2.6, 3.0)
SIS_YAW_B1, SIS_YAW_B2 = 20.0, 168.0          # R2: b2 in profile, the pack reads ON her back
KID_B = (-12.0, 8.0)                   # R2: small on the bench behind her (empty back, carefree)
KID_YAW_B = 62.0


class S01b(w9.Street9):
    """b1 (0-0.86): big close-up of her bliss, sipping, eyes shut - a tiny sway and a strain flicker in the brows are the
    only hint. b2 (cut on 'backpack'): low from behind - the kid's huge backpack, she is under it, knees bent; it wobbles
    on the reveal, settles. 'all afternoon': the light turns gold, she sucks the empty box (gurgle), then turns her head
    over the shoulder and pumps one arm up - still happy. The kid sits on the bench in the back and reads."""
    name, dur = "S01b", 2.20
    film = dict(focus="sister")
    CAM1 = static_cam((SIS_B[0], WY + 6.3, SIS_B[1]), 13.5, 30, 8.0, 4.0, side=0.3)
    CAM2 = static_cam((SIS_B[0] - 0.3, WY + 5.4, SIS_B[1] + 1.8), 24.0, 40, 80.0, 10.0, side=0.0)   # R2: profile
    life2 = dict(look={"sister": life2.gaze_keys([(0.0, (SIS_B[0] + 2.0, WY + 8.0, SIS_B[1] + 12.0)),
                                                  (T_THUMB - 0.25, (20.0, WY + 8.0, 8.0), 0.55)]),   # R2: grins back over the shoulder
                       "kid": life2.gaze_keys([(0.0, (KID_B[0] + 1.0, WY + 3.6, KID_B[1] + 2.4))])},
                 calm={"kid": [(0.0, 2.2)]})

    def light_at(self, t):
        return mix_light(kit.L_DAY, L_GOLD, ss(T_GOLD - 0.05, T_GOLD + 0.55, t))

    def frame(self, t):
        self.light = self.light_at(t)
        return super().frame(t)

    acting = dict(
            intensity=1.4,
            sister=dict(moves=[(0.0, "pose", dict(drift=0.1, seq=(
                (0.20, dict(body_lean=0.8, hpitch=-3.0, hroll=6.0)),
                (0.50, dict(body_lean=-0.4, hpitch=-1.0, hroll=3.0, pelvis_y=-0.02)),   # a sway (the weight)
                (0.70, dict(body_lean=0.8, hpitch=-3.0, hroll=6.5)),
                # b2: under the pack - knees bent, leaning forward
                (T_CUT_B, dict(body_lean=-6.0, hpitch=-4.0, hroll=2.0, pelvis_y=-0.10, twist=-3.0)),
                (1.02, dict(body_lean=-7.5, hpitch=-3.0, hroll=-3.0, pelvis_y=-0.12, twist=3.0)),    # wobble
                (1.20, dict(body_lean=-6.2, hpitch=-4.0, hroll=1.5, pelvis_y=-0.10, twist=-1.0)),
                (1.50, dict(body_lean=-5.0, hpitch=-6.0, hroll=2.0, pelvis_y=-0.09)),                # sucks the box
                (1.90, dict(body_lean=-5.4, hpitch=-3.0, hroll=-4.0, pelvis_y=-0.10, twist=-9.0), 0.3)))),  # look back
                (T_THUMB, "pose", dict(seq=((0.30, dict(la=96.0, lbend=70.0, lsplay=30.0, lh=-10.0), 0.25),)))],
                faces=[(0.0, "_beam"), (0.52, ("_hurt", 0.3), 0.15), (0.66, "_beam", 0.2), (T_SUCK, "_sip", 0.25),
                       (T_THUMB, "_beam", 0.3)]),
            kid=dict(intensity=0.6, moves=[(0.9, "pose", dict(seq=((0.4, dict(hpitch=2.0, hroll=3.0), 0.8),)))],
                     faces=[(0.0, ("smile", 0.4))]))

    def sister_arm(self, t):
        if t < T_CUT_B:                               # b1: the box proudly at her chest
            return dict(ra=40.0, rbend=96.0, rsplay=20.0, rh=-10.0)
        return K(t, [(T_CUT_B, dict(ra=40.0, rbend=96.0, rsplay=20.0, rh=-10.0)), (T_SUCK - 0.06, dict(ra=-6.0, rbend=62.0)),
                     (T_SUCK + 0.2, dict(ra=85.0, rbend=75.0, rsplay=0.0, rroll=40.0, rh=-10.0)), (2.2, dict(ra=84.0, rbend=76.0))])

    def cast(self, t):
        yaw = SIS_YAW_B1 if t < T_CUT_B else SIS_YAW_B2
        ps = simple(t, [(0.0, "smile")], x=SIS_B[0], z=SIS_B[1], yaw=yaw, y=WY)
        ps.update(self.sister_arm(t))
        ps["lock_r"] = True
        ps["hold_r"] = kit.hold_world(P_juicebox, yaw + 90.0, (0, 0.45, 0.1))
        pk = simple(t, [(0.0, "smile")], x=KID_B[0], z=KID_B[1], yaw=KID_YAW_B, y=WY + 3.1, sit=True)
        pk.update(ra=48.0, la=48.0, rbend=60.0, lbend=60.0, lock_r=True, lock_l=True)
        return [(SISTER, ps), (KID, pk)]

    PACK_S = 1.75                                     # R2: the kid's pack, oversized for the gag (sister is small)

    def props(self, sc, t):
        if t >= T_CUT_B:
            u = t - T_CUT_B
            wob = 4.0 * math.exp(-u / 0.35) * math.sin(u * 15.0)          # the reveal wobble, settles
            sway = 1.2 * math.sin(t * 2.1)
            # R2: the pack is strapped to her torso (follows her lean), pocket outward, two shoulder straps over the
            # shoulders and down her front - it reads as a backpack ON her back, not a block beside her
            f, p = [a for a in self.actors(t) if a[0].name == "sister"][0]
            Tm = mfig.build(r3d2.Scene(), f, p)["Tm"]
            s = self.PACK_S
            P_backpack(sc, Tm @ Mt(0, 0.4, -0.95) @ Mz(wob + sway) @ Mt(0, 0.35, -0.95 * s) @ My(180) @ Ms(s), owner="bag")
            strap = (26, 70, 150)
            for sx in (-0.85, 0.85):
                sc.add("box", (0.55, 0.26, 2.3, 0.1), Tm @ Mt(sx, 1.66, -0.1), strap, 0.5, owner="bag")     # over the shoulder
                sc.add("box", (0.55, 2.5, 0.24, 0.1), Tm @ Mt(sx, 0.45, 1.02), strap, 0.5, owner="bag")     # down the front
                sc.add("box", (0.7, 0.3, 0.3, 0.08), Tm @ Mt(sx, -0.65, 1.06), (200, 200, 210), 0.8, owner="bag")  # buckle
            sc.add("cyl", (0.16, 0.16, 1.6, 8), Tm @ Mt(0, 0.4 + 0.35 + 2.1 * s + 0.25, -0.95 - 0.95 * s) @ Mz(90),
                   strap, 0.5, owner="bag")                                                                 # top handle
            kx, kz = KID_B                                                  # bench + the kid's comic
            Bn = Mt(kx, 0, kz) @ My(KID_YAW_B)
            sc.add("box", (6.0, 0.5, 2.2, 0.15), Bn @ Mt(0, WY + 2.6, -0.3), (150, 96, 58), 0.5)
            for sx in (-2.6, 2.6):
                sc.add("box", (0.5, 2.6, 1.8, 0.1), Bn @ Mt(sx, WY + 1.3, -0.3), (50, 50, 56), 0.6)
            sc.add("box", (2.2, 0.08, 1.6, 0.03), Bn @ Mt(0.0, WY + 5.2, 2.2) @ Mx(-55), (240, 200, 60), 0.4)   # comic

    def camera(self, t):
        return cam_of(self.CAM1 if t < T_CUT_B else self.CAM2, t)

    def overlays(self, img, t, info):
        cam = info["cam"]
        if t >= T_CUT_B:
            img, _ = price_tag(img, cam, head_world(info, "sister"), "1 JUICE BOX", sold=1.0, size=TAG, lift=4.2, t=t)
        return img


# ================================================================ M1 / M2 / M3  "He bought my teacher, the cops, and Dad."
BILL_M = (20.57, 2.0)
TEACH = (25.6, 1.6)
TEACH_YAW = -96.0
T_CASH, T_SOLD_M1 = 0.22, 0.35


class M1(w9.Street9):
    """Over Bill's shoulder: he holds out a bundle, the teacher takes it - SOLD - and she switches into service: fans
    him with the bundle itself (three strokes, not alike). Intent: delighted, then eager to please."""
    name, dur = "M1", 0.933                      # R2: 28 frames (was 36) - M2 gets the time, M1+M2+M3 unchanged
    film = dict(focus="teacher")
    CAM = static_cam((TEACH[0] - 0.2, WY + 7.0, TEACH[1]), 15.0, 36, -58.0, 3.0, side=0.4)
    life2 = dict(look={"teacher": life2.gaze_keys([(0.0, (22.5, WY + 4.8, 2.0)), (0.30, face_pt(*BILL_M), 0.25)]),
                       "bill": life2.gaze_keys([(0.0, face_pt(*TEACH))])})
    acting = dict(
        intensity=1.3,
        teacher=dict(moves=[(0.0, "pose", dict(seq=(
            (0.14, dict(body_lean=-2.0, hpitch=3.0, hroll=3.0)),                     # eyes on the bundle
            (0.36, dict(body_lean=1.6, hpitch=-2.5, pelvis_y=0.03)),                 # SOLD: snaps upright
            (0.56, dict(body_lean=-4.5, twist=5.0, hpitch=1.5, hroll=-4.0)),         # servile lean toward him
            (0.933, dict(body_lean=-4.0, twist=4.0, hpitch=1.0, hroll=-3.0)))))],
                     faces=[(0.0, ("_wide", 0.5)), (0.30, "_eager", 0.25), (0.62, ("smile", 0.9), 0.3)]),
        bill=dict(intensity=1.0, moves=[(0.30, "pose", dict(seq=((0.4, dict(body_lean=2.5, hpitch=-3.0, hroll=2.0), 0.5),)))],
                  faces=[(0.0, "smug")]))

    def teacher_arms(self, t):
        # left hand (camera side) takes the bundle - and fans him with it (three strokes, not alike, chest high, below
        # both faces); the right hand stays low at her side
        d = K(t, [(0.0, dict(la=20.0, lbend=40.0, lsplay=24.0, lh=0.0)), (T_CASH, dict(la=62.0, lbend=26.0, lsplay=16.0)),
                  (0.44, dict(la=40.0, lbend=70.0, lsplay=18.0)), (0.56, dict(la=66.0, lbend=34.0, lh=-20.0)),
                  (0.66, dict(la=44.0, lbend=72.0, lh=10.0)), (0.78, dict(la=70.0, lbend=30.0, lh=-24.0)),
                  (0.87, dict(la=48.0, lbend=64.0, lh=8.0)), (0.933, dict(la=58.0, lbend=44.0, lh=-8.0))])   # R2: 0.93 s
        d.update(ra=6.0, rbend=30.0, rsplay=26.0)
        return d

    def cast(self, t):
        pt = simple(t, [(0.0, "smile")], x=TEACH[0], z=TEACH[1], yaw=TEACH_YAW, y=WY)
        pt.update(self.teacher_arms(t))
        pt["lock_l"] = pt["lock_r"] = True
        if t >= T_CASH:
            pt["hold_l"] = kit.hold_world(P_cash, TEACH_YAW, (0, 0.2, 0.3), n=5)
        pb = simple(t, [(0.0, "smug")], x=BILL_M[0], z=BILL_M[1], yaw=90.0, y=WY)
        pb.update(K(t, [(0.0, dict(ra=60.0, rbend=20.0)), (T_CASH, dict(ra=62.0, rbend=18.0)), (0.6, dict(ra=10.0, rbend=24.0))]))
        pb["lock_r"] = True
        if t < T_CASH:
            pb["hold_r"] = kit.hold_world(P_cash, 90.0, (0, 0.2, 0.3), n=5)
        return [(TEACHER, pt), (BILL, pb)]

    def camera(self, t):
        return cam_of(self.CAM, t)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img, _ = price_tag(img, cam, head_world(info, "teacher"), "$300", sold=max(0.0, t - T_SOLD_M1), size=TAG, lift=0.8,
                           t=t)
        return img


COP_P = (-30.0, 6.6)


def _w8():
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ep008")
    if d not in sys.path:
        sys.path.append(d)
    import w8
    return w8


class M2(w9.Street9):
    """Low angle: the cop - SOLD - clicks his heels (a small hop), snaps a salute, stares straight ahead. He holds the
    limo door open with his left hand. Intent: total, stiff obedience."""
    name, dur = "M2", 0.80                       # R2: 24 frames (was 16) - "the cops" readable
    film = dict(focus="cop")
    CAM = static_cam((COP_P[0] + 0.4, WY + 6.6, COP_P[1]), 14.5, 34, 202.0, -6.0, side=0.2)
    life2 = dict(look={"cop": (COP_P[0] + 6.0, WY + 9.5, COP_P[1] - 30.0)}, calm={"cop": [(0.55, 0.8)]})
    acting = dict(intensity=1.2,
                  cop=dict(moves=[(0.0, "pose", dict(seq=(
                      (0.10, dict(pelvis_y=-0.04, body_lean=0.5)),                    # anticipation: knees give
                      (0.24, dict(pelvis_y=0.06, body_lean=2.5, hpitch=-3.0)),        # heels click: up
                      (0.38, dict(pelvis_y=0.0, body_lean=2.0, hpitch=-3.5)),
                      (0.52, dict(pelvis_y=0.0, body_lean=2.4, hpitch=-4.0), 0.3))))],   # R2: retimed to 0.80 s
                           faces=[(0.0, "neutral"), (0.16, "_stiff", 0.2)]))

    def cast(self, t):
        pc = simple(t, [(0.0, "neutral")], x=COP_P[0], z=COP_P[1], yaw=166.0, y=WY)
        pc.update(K(t, [(0.0, dict(ra=6.0, rbend=24.0, rsplay=26.0, rh=0.0)), (0.16, dict(ra=2.0, rbend=30.0)),
                        (0.46, dict(ra=162.0, rbend=18.0, rsplay=12.0, rh=-20.0)),
                        (0.53, dict(ra=158.0, rbend=20.0, rsplay=12.0)), (0.62, dict(ra=159.0, rbend=19.0)),
                        (0.80, dict(ra=159.0, rbend=19.0))]))
        pc.update(la=34.0, lbend=40.0, lsplay=30.0)
        pc["lock_r"] = pc["lock_l"] = True
        return [(COP, pc)]

    def props(self, sc, t):
        _w8().limo(sc, COP_P[0] - 6.0, 13.6, yaw=0.0)
        sc.add("box", (5.2, 4.2, 0.3, 0.2), Mt(COP_P[0] - 2.4, 3.6, 8.6) @ My(-35), (22, 22, 26), 0.9)        # open door

    def camera(self, t):
        return cam_of(self.CAM, t)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img, _ = price_tag(img, cam, head_world(info, "cop"), "$500", sold=max(0.0, t + 0.12), size=TAG, lift=0.3, t=t)
        return img


DAD_P = (8.0, 0.5)
TK_M3 = (13.8, -1.2)
BILL_M3 = (5.6, 1.9)
T_SOLD_M3 = 0.05


class M3(w9.Street9):
    """High angle: Dad stands stiff behind a lawn mower - $49.99, SOLD - a forced smile, soft eyes (he can't help it).
    Tiko small in the mid-ground right: a startled freeze. Bill's shoulder at the left edge."""
    name, dur = "M3", 0.55
    film = dict(focus="dad")
    CAM = static_cam((DAD_P[0] + 1.8, WY + 5.0, DAD_P[1] + 0.85), 24.0, 40, -25.0, 22.0, side=0.0)
    life2 = dict(look={"dad": (DAD_P[0] - 2.0, WY + 9.0, DAD_P[1] + 20.0),
                       "tiko": life2.gaze_keys([(0.0, face_pt(*DAD_P))])})
    acting = dict(
        intensity=1.0,
        dad=dict(moves=[(0.0, "pose", dict(seq=((0.12, dict(body_lean=2.0, hpitch=-2.0, pelvis_y=0.02)),
                                                (0.40, dict(body_lean=1.6, hpitch=-1.0, hroll=-2.0), 0.3))))],
                 faces=[(0.0, ("_forced", 0.6)), (0.10, "_forced", 0.3)]),
        tiko=dict(intensity=0.9, moves=[(0.12, "startle", dict(amp=0.7))],
                  faces=[(0.0, "neutral"), (0.12, ("_wide", 0.9), 0.2)]))

    def dad_pose(self, t):
        p = simple(t, [(0.0, "smile")], x=DAD_P[0], z=DAD_P[1], yaw=6.0, y=WY)
        p.update(ra=38.0, la=38.0, rbend=30.0, lbend=30.0, rsplay=16.0, lsplay=16.0, lock_r=True, lock_l=True)
        return p

    def cast(self, t):
        pt = stand(t, SMALL, [(0.0, "neutral")], x=TK_M3[0], y=WY, z=TK_M3[1], yaw=-55.0)
        pb = simple(t, [(0.0, "smug")], x=BILL_M3[0], z=BILL_M3[1], yaw=70.0, y=WY)
        return [(DAD, self.dad_pose(t)), (TIKO, pt), (BILL, pb)]

    def props(self, sc, t):
        g = mower_for(DAD, self.dad_pose(0.0))
        P_mower(sc, g, run=1.0, t=t)

    def camera(self, t):
        return cam_of(self.CAM, t)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img, _ = price_tag(img, cam, head_world(info, "dad"), "$49.99", sold=max(0.0, t - T_SOLD_M3), size=TAG, lift=0.8, t=t)
        I = info.get("info", info)
        if "tiko" in I:
            img, _ = price_tag(img, cam, head_world(info, "tiko"), "$0", size=TAG_BG, lift=0.6, t=t)
        return img


def mower_for(fig, p):
    """Ground transform of P_mower so that its grip bar sits in the figure's hands (pose p, figure facing p['yaw'])."""
    hr = kit.hand_pos(fig, p, "r")
    hl = kit.hand_pos(fig, p, "l")
    c = 0.5 * (hr + hl)
    yaw = p.get("yaw", 0.0)
    a = math.radians(yaw)
    fwd = np.array([math.sin(a), 0.0, math.cos(a)])
    gx, gy, gz = MOWER_GRIP
    org = c - fwd * gz
    return Mt(org[0], p.get("y", WY), org[2]) @ My(yaw)


# ================================================================ E01a / E01b  "The billionaire left that night. His tag? Three dollars."
class Street9Dusk(w9.Street9):
    set_name = "street5_v4b_dusk"
    light = kit.L_DUSK
    sky = kit.SKY_DUSK


VAN_Z = 17.0
BILL_TAG = "$9,999,999,999"


def van_x_a(t):
    return -6.0 + 6.0 * t + 6.0 * t * t                     # pulls away and speeds up


def van_M(x):
    return Mt(x, ROAD_Y, VAN_Z)


def bill_in_van(t, M_, faces, extra=None):
    s = van_seat_world(M_)
    p = simple(t, faces, x=s[0], z=s[2], yaw=90.0, y=s[1], sit=True)
    p.update(ra=52.0, la=52.0, rbend=48.0, lbend=48.0, rsplay=14.0, lsplay=14.0, lock_r=True, lock_l=True)   # hands on the wheel
    if extra:
        p.update(extra)
    return p


class E01a(Street9Dusk):
    """Dusk, locked wide: the moving van pulls away and leaves the frame to the right; Bill alone in the pale cab light.
    The street is empty. On 'night' he lowers his eyes (small in the wide shot, no extra moves)."""
    name, dur = "E01a", 1.40
    film = dict(focus="bill")
    CAM = static_cam((4.0, WY + 6.0, 9.0), 46.0, 44, 30.0, 4.0)
    life2 = dict(look={"bill": life2.gaze_keys([(0.0, (60.0, WY + 8.0, VAN_Z - 2.0)), (1.10, (40.0, WY + 2.0, VAN_Z), 0.4)])},
                 calm={"bill": [(0.0, 1.4)]})
    acting = dict(intensity=0.6,
                  bill=dict(moves=[(1.0, "pose", dict(seq=((0.4, dict(hpitch=4.0, body_lean=-1.0), 0.3),)))],
                            faces=[(0.0, ("_empty", 0.6)), (1.10, "_empty", 0.4)]))

    def cast(self, t):
        return [(BILL, bill_in_van(t, van_M(van_x_a(t)), [(0.0, "neutral")]))]

    def props(self, sc, t):
        P_van(sc, van_M(van_x_a(t)), light=1.0, t=van_x_a(t) / 1.9 / 6.0)

    def camera(self, t):
        return cam_of(self.CAM, t)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img, _ = price_tag(img, cam, head_world(info, "bill"), BILL_TAG, size=TAG_BG, lift=2.6, t=t)
        return img


T_THREE = 0.45                       # "Three" (V21 w1.848 - 1.40)


def van_x_b(t):
    return 30.0 + 3.0 * t


class E01b(Street9Dusk):
    """Close on Bill in the cab window (the camera rides with the van). He sits alone and looks out of the side window
    at the town he leaves (3/4 to the lens, face readable), mouth corners down. His tag jumps from $9,999,999,999
    straight to $3 on 'Three' with a small punch-in; a beat later his eyes go up to it (a small hollow surprise), then
    nothing moves (0.4 s end hold, R2)."""
    name, dur = "E01b", 1.70
    film = dict(focus="bill")
    life2 = dict(look={"bill": life2.gaze_keys([(0.0, (63.0, WY + 7.0, -4.0)),
                                                (T_THREE + 0.22, (52.0, WY + 17.0, 2.0), 0.3)])},
                 calm={"bill": [(0.0, 1.7)]})
    acting = dict(intensity=0.5,
                  bill=dict(moves=[(0.0, "pose", dict(seq=((0.3, dict(hpitch=2.5, body_lean=-0.8), 0.9),))),
                                   (T_THREE + 0.2, "pose", dict(seq=((0.3, dict(hpitch=-3.0, body_lean=0.4), 0.3),)))],
                            faces=[(0.0, ("_empty", 0.7)), (T_THREE + 0.18, "_hollow", 0.35)]))   # R2: no lid drop on the $3

    def cast(self, t):
        return [(BILL, bill_in_van(t, van_M(van_x_b(t)), [(0.0, "neutral")]))]

    def props(self, sc, t):
        P_van(sc, van_M(van_x_b(t)), light=1.0, t=van_x_b(t) / 1.9 / 6.0)

    def camera(self, t):
        s = van_seat_world(van_M(van_x_b(t)))
        face = np.array([s[0] - 0.35, s[1] + 8.8, s[2] - 0.1])
        pos = face + np.array([6.5, 0.6, -11.6])
        u = (t - T_THREE) / 0.14
        k = ss(0.0, 1.0, u)
        over = 0.06 * math.exp(-((u - 1.35) / 0.45) ** 2) if u > 0.6 else 0.0
        fov = 33.0 * (1 - 0.12 * (k + over))            # R2: a small punch-in - face and tag stay in one picture
        tgt = face + np.array([0.0, -1.3 + 0.55 * (k + over), 0.0])   # R2: aim low (face above the captions); rises with
        #                                                               the punch-in so the $3 stays in the picture
        return _cam(list(pos), list(tgt), fov, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        snap = math.exp(-((t - T_THREE) / 0.12) ** 2) if t >= T_THREE - 0.02 else 0.0
        txt = BILL_TAG if t < T_THREE else "$3"
        img, _ = price_tag(img, cam, head_world(info, "bill"), txt, size=int(TAG * (1 + 0.32 * snap)), lift=0.5, t=t)
        return img


SHOTS = [Z0(), R01a(), R01b(), S01a(), S01b(), M1(), M2(), M3(), E01a(), E01b()]
