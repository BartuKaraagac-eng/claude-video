"""EP006 Teil 2 - beats 4-5 (writers/1_beats.md): the trip, the cap, the imp brings it back (silence), the ground tears open;
back in his room by the controller, the blue window again, this time he does it, midnight: level 1 -> 2.
Module name t2a (not act*/world*). Engine files and figure designs untouched: Tiko without his cap is mfig.TIKO_WAVY, the cap
is a prop built from the same primitives as his capsimple hair piece."""
import math

import cv2
import numpy as np

import s6
import schatten as S
import land2 as L
from schatten import WY, lerp, ss, _cam, TIKO, stand, Mt, Mx, My, Ms
import mfig
import core
import kit
import sysui
import motion as M
import tiko_anim as TA
import ep5u as E
import h5                     # noqa: F401  (path setup for ep004t5)
import p1w
import p3h
from h5 import T
from kit import Mz

spring, gaze = s6.spring, s6.gaze
TIKO_NC = mfig.TIKO_WAVY                       # same figure (owner "tiko"), hair without the cap
lying = T.E2.lying
key = T.key
CAP_K = (22, 22, 26)
BLUE_BGR = (255, 170, 60)

# extra badge style for the creatures' dead, cracked zero (episode level, sysui untouched)
sysui.STYLES.setdefault("dead", dict(edge=(120, 118, 128), glow=(40, 40, 46), fill=(22, 22, 26), text=(150, 148, 158),
                                     accent=(150, 150, 160)))


def cap(sc, Mc, owner="cap"):
    """Tiko's black backwards cap as a loose prop. Mc = head frame (as mfig's Hm); the cap sits 0.86..2.1 above it."""
    sc.add("cyl", (1.42, 1.42, 0.46, 44), Mc @ Mt(0, 1.0, 0), CAP_K, 0.92, owner=owner)
    sc.add("sph", (), Mc @ Mt(0, 1.12, 0) @ Ms(1.40, 0.98, 1.40), CAP_K, 0.92, owner=owner)
    sc.add("cyl", (0.2, 0.2, 0.14, 16), Mc @ Mt(0, 2.08, 0), CAP_K, 0.92, owner=owner)
    sc.add("cyl", (0.82, 0.82, 0.42, 36), Mc @ Mt(0, 0.86, -1.38) @ Mx(-5), CAP_K, 0.9, owner=owner)
    sc.add("box", (1.3, 0.28, 0.14, 0.05), Mc @ Mt(0, 1.06, 1.40), (46, 46, 52), 0.85, owner=owner)
    sc.add("sph", (), Mc @ Mt(0, 1.06, 1.49) @ Ms(0.11), (190, 192, 198), 0.98, owner=owner)


def cap_on_ground(x, z, yaw=0.0, tilt=0.0, y=WY):
    return Mt(x, y - 0.86 + 0.02, z) @ My(yaw) @ Mz(tilt)


def dead_zero(img, cam, world, size=46, alpha=0.85):
    """The creatures' badge: grey, dimmed 'Lv.0' with a crack through it (the hint, never explained)."""
    img = sysui.badge(img, cam, np.asarray(world, float), 0, lift=0.0, size=size, style="dead", alpha=alpha)
    (x, y), z = cam.world_to_screen(np.asarray(world, float))
    if z <= 0.2:
        return img
    h = size * 1.45
    pts = np.array([(x - size * 0.9, y - h * 0.85), (x - size * 0.2, y - h * 0.45), (x + size * 0.1, y - h * 0.62),
                    (x + size * 0.95, y - h * 0.12)], np.int32)
    cv2.polylines(img, [pts], False, (16, 16, 20), max(2, int(size / 14)), cv2.LINE_AA)
    return img


def calendar(img, t, day, t0=0.0):
    """Montage card: a tear-off calendar page 'DAY N' pops in big, then shrinks to the top corner (out of the caption zone)."""
    from PIL import Image, ImageDraw
    u = t - t0
    if u < 0:
        return img
    H, W = img.shape[:2]
    s = H / 1920
    big = 1 - ss(0.38, 0.62, u)
    pop = 1.0 + 0.12 * math.sin(min(1.0, u / 0.18) * math.pi)
    sc_ = (lerp(0.42, 1.0, big)) * pop * min(1.0, 0.4 + u / 0.08)
    cx, cy = lerp(880, 540, big) * s, lerp(250, 560, big) * s
    w, h = 420 * sc_ * s, 430 * sc_ * s
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle([x0 + 10 * s, y0 + 12 * s, x0 + w + 10 * s, y0 + h + 12 * s], radius=26 * sc_ * s, fill=(0, 0, 0, 110))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=26 * sc_ * s, fill=(250, 248, 240, 255))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h * 0.27], radius=26 * sc_ * s, fill=(214, 44, 52, 255))
    d.rectangle([x0, y0 + h * 0.16, x0 + w, y0 + h * 0.27], fill=(214, 44, 52, 255))
    for k in range(5):                                                      # rings on top
        rx = x0 + w * (0.18 + 0.16 * k)
        d.ellipse([rx - 9 * sc_ * s, y0 - 12 * sc_ * s, rx + 9 * sc_ * s, y0 + 14 * sc_ * s], fill=(60, 60, 66, 255))
    f1, f2 = sysui.font(max(8, int(70 * sc_ * s))), sysui.font(max(10, int(230 * sc_ * s)))
    tw = d.textlength("DAY", font=f1)
    d.text((cx - tw / 2, y0 + h * 0.03), "DAY", font=f1, fill=(255, 255, 255, 255))
    txt = str(day)
    tw = d.textlength(txt, font=f2)
    d.text((cx - tw / 2, y0 + h * 0.27), txt, font=f2, fill=(30, 30, 36, 255))
    arr = np.asarray(lay).astype(np.float32) / 255
    a = arr[..., 3:4]
    out = img.astype(np.float32) / 255 * (1 - a) + arr[..., 2::-1] * a
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def tear(sc, x, z, r, t, owner="portal"):
    """A flat violet tear in the ground (black hole, glowing rim, drifting sparks) - lies flat, seen from any angle."""
    if r <= 0.05:
        return
    sc.add("cyl", (r + 0.45, r + 0.45, 0.04, 40), Mt(x, WY + 0.02, z), (420, 140, 640), 0.2, owner=owner, mat=E.MAT_EMIT,
           shadow=False)
    sc.add("cyl", (r, r, 0.06, 40), Mt(x, WY + 0.05, z), (4, 2, 8), 0.0, owner=owner, shadow=False)
    for k in range(12):
        a = k * 0.52 + t * 2.4
        rr = r * (0.3 + 0.6 * ((k * 0.37) % 1))
        sc.add("sph", (), Mt(x + rr * math.cos(a), WY + 0.12 + 0.6 * ((t * 1.5 + k * 0.3) % 1), z + rr * math.sin(a)) @ Ms(0.16),
               (300, 120, 480), 0.2, owner=owner, mat=E.MAT_EMIT, shadow=False)


def flash(img, k, col=(255, 255, 255)):
    if k <= 0:
        return img
    return np.clip(img.astype(np.float32) * (1 - k) + np.array(col, np.float32) * k, 0, 255).astype(np.uint8)


# ======================================================================== beat 4: Schattenland
RUN4 = s6.E04()
T4 = 4.0                                     # E04 ends here: the run continues in F01 at runner time T4 + t


def run_xz(t):
    r = RUN4.runner()
    x, z, yaw = r.at(min(r.dist(T4 + t), r.L))
    return x, z, yaw


class F01(s6.Shadow2):
    """'I tripped ...' - side tracking (as E04's end): he runs, his foot catches, he dives; the cap flies off up and back;
    cut on the impact (dust burst, shake)."""
    name, dur = "F01", 1.0
    T_TRIP, T_HIT = 0.32, 0.78

    def dive(self, t):
        x0, z0, yaw = run_xz(self.T_TRIP)
        u = ss(self.T_TRIP, self.T_HIT, t)
        a = math.radians(yaw)
        d = 4.2 * u - 1.2 * u * u
        y = WY + 1.3 * math.sin(math.pi * min(1.0, u * 1.15)) - 0.6 * u
        return x0 + d * math.sin(a), y, z0 + d * math.cos(a), yaw, u

    def cast(self, t):
        if t < self.T_TRIP:
            p = TA.sprint_pose(RUN4.runner(), T4 + t, face="terror")
            return [(TIKO, p)]
        x, y, z, yaw, u = self.dive(t)
        p = stand(t, None, [(0.0, "terror")], x=x, y=y, z=z, yaw=yaw,
                  extra=dict(ra=lerp(40, 150, u), la=lerp(10, 140, u), rbend=lerp(60, 20, u), lbend=lerp(70, 24, u),
                             rsplay=20, lsplay=24, rl=-25 * u, ll=12 - 30 * u, hpitch=-14 * u))
        p["lean"] = -62 * u
        p["still"] = True
        return [(TIKO_NC if t > self.T_TRIP + 0.06 else TIKO, p)]

    def cap_m(self, t):
        x, y, z, yaw, _ = self.dive(self.T_TRIP + 0.06)
        u = t - (self.T_TRIP + 0.06)
        a = math.radians(yaw)
        hx, hz = x - 3.0 * u * math.sin(a), z - 3.0 * u * math.cos(a)
        hy = y + 11.4 + 9.0 * u - 9.8 * u * u
        return Mt(hx, hy, hz) @ My(yaw + 400 * u) @ Mx(-30 - 500 * u)

    def props(self, sc, t):
        self.world(sc, t)
        if t > self.T_TRIP + 0.06:
            cap(sc, self.cap_m(t))

    def camera(self, t):
        if t < self.T_TRIP:
            x, z, _ = run_xz(t)
        else:
            x, _, z, _, _ = self.dive(t)
        a = math.radians(40)
        d = 22.0 + 2.0 * ss(self.T_TRIP, self.T_HIT, t)
        sh = math.exp(-((t - self.T_HIT) / 0.08) ** 2) * 0.5 if t > self.T_HIT - 0.1 else 0.0
        return _cam([x + d * math.sin(a) + sh * math.sin(t * 90), WY + 9.5 + sh, z + d * math.cos(a)],
                    [x + 0.8, WY + lerp(5.0, 3.0, ss(self.T_TRIP, self.T_HIT, t)), z], 46, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = L.grade2(img)
        img = L.mist(img, t, 0.38, 0.62, amt=0.16)
        img = L.particles(img, t + 4.0, n=50, wind=0.1)
        x, y, z, _, _ = self.dive(t)
        (fx, fy), _ = cam.world_to_screen(np.array([x, WY, z]))
        img = L.dust(img, (fx, fy), (t - self.T_HIT) / 0.6, size=1.4)
        return E.shake_img(img, 1.0 - ss(self.T_HIT, self.T_HIT + 0.2, t) if t >= self.T_HIT else 0.0, t)


# the place he lands / sits (from F01's dive end), and where the cap comes down (behind him, towards the cliff)
_x, _y, _z, _yaw, _ = F01().dive(F01.T_HIT)
SIT = (_x, _z)
CAPG = (_x - 0.6, _z - 6.0)
IMP0 = (_x - 9.0, _z - 18.0)                    # where the imp comes from (behind, out of the haze)
IMP1 = (CAPG[0] + 0.4, CAPG[1] - 2.2)          # stops at the cap
IMP2 = (_x - 0.3, _z - 5.2)                    # holds it out to him


def tiko_sit(t, faces, L_=22.0, **kw):
    """Sitting in the dust, legs towards the cliff (yaw 180), leaning back on his hands."""
    return lying(t, faces, (SIT[0], WY + 0.95, SIT[1]), 180, L_, **dict(dict(ra=-20.0, la=-22.0, rbend=10.0, lbend=10.0,
                                                                           rsplay=18.0, lsplay=18.0), **kw))


IMP_C = L.CREATURES[3]


def imp_at(sc, t, x, z, yaw, hop=0.0, tilt=0.0, nod=0.0, s=1.15):
    B = Mt(x, WY + hop, z) @ My(yaw) @ Mz(tilt) @ Mx(nod) @ Ms(s)
    eyes = L.imp(sc, B, t, IMP_C["ph"], 0.0001, IMP_C["col"], 3, 1.0)   # f ~ 0: no idle twitch, the shot drives it
    mouth = B @ Mt(0, 3.0, 3.25)
    return eyes, mouth


class Shadow4(s6.Shadow2):
    """Low side camera at the sit spot: Tiko left, the cliff side (and the imp) right."""

    def side_cam(self, t, d0=27.0, d1=24.0, h=7.0, fov=40, ang=160.0, tk=0.3, aim=3.5):
        k = ss(0.0, self.dur, t)
        a = math.radians(ang)
        d = lerp(d0, d1, k)
        tx, tz = lerp(SIT[0], IMP1[0], tk), lerp(SIT[1], IMP1[1], tk)
        return _cam([SIT[0] + d * math.sin(a), WY + h, SIT[1] + d * math.cos(a)], [tx, WY + aim, tz], fov, 0.006)

    def atm(self, img, t, info):
        img = L.grade2(img)
        img = L.mist(img, t, 0.30, 0.55, amt=0.22)
        img = L.glow_pts(img, info["cam"], self.giant_eyes, 0.9, (40, 40, 255), base=2600, blur=14, check_ledge=False)
        return L.particles(img, t + 6.0, n=45, wind=0.08)


class F02(Shadow4):
    """'... my cap flew off.' The cap lands in the dust. Silence: the small imp scuttles in, sniffs at the cap, picks it up
    in its mouth, comes to him - he flinches back on his hands - and holds it out, head tilted. Nobody moves."""
    name, dur = "F02", 3.4
    T_CAP, T_IMP, T_STOP, T_PICK, T_COME, T_HOLD = 0.0, 0.35, 1.05, 1.35, 1.6, 2.35

    def imp_state(self, t):
        if t < self.T_STOP:
            u = ss(self.T_IMP, self.T_STOP, t)
            x, z = lerp(IMP0[0], IMP1[0], u), lerp(IMP0[1], IMP1[1], u)
            hop = 1.4 * abs(math.sin(u * math.pi * 4)) * (1 - u * 0.5)
        elif t < self.T_COME:
            x, z, hop = IMP1[0], IMP1[1], 0.0
        else:
            u = ss(self.T_COME, self.T_HOLD, t)
            x, z = lerp(IMP1[0], IMP2[0], u), lerp(IMP1[1], IMP2[1], u)
            hop = 0.8 * abs(math.sin(u * math.pi * 2))
        yaw = math.degrees(math.atan2(SIT[0] - x, SIT[1] - z))
        nod = 34 * ss(self.T_STOP + 0.05, self.T_PICK, t) * (1 - ss(self.T_PICK + 0.05, self.T_PICK + 0.3, t))
        tilt = spring([(0.0, 0.0), (self.T_HOLD + 0.15, 22.0), (3.1, 16.0)], t, f=1.6, zeta=0.6)
        return x, z, yaw, hop, nod, tilt

    def cast(self, t):
        back = spring([(0.0, 0.0), (0.6, 1.0), (1.6, 0.6), (self.T_HOLD, 1.0)], t, f=2.2, zeta=0.7)
        breath = 1.2 * math.sin(t * 9.0) * (1 - ss(0.5, 1.5, t))
        p = tiko_sit(t, [(0.0, "terror"), (0.7, "scared"), (self.T_HOLD + 0.2, "confused")], L_=22 + 14 * back + breath,
                     hy=spring([(0.0, 0.0), (0.4, -10.0), (1.4, 8.0), (2.5, 0.0)], t, f=1.8, zeta=0.8),
                     hpitch=spring([(0.0, 4.0), (1.2, 10.0), (2.5, 2.0)], t, f=1.6, zeta=0.8),
                     ra=-20 + 30 * ss(0.55, 0.8, t) * (1 - ss(2.6, 3.0, t)), rbend=10 + 60 * ss(0.55, 0.8, t) * (1 - ss(2.6, 3.0, t)))
        lx, ly = gaze([(0.0, 0.0, -0.3), (0.4, 0.6, -0.2), (1.3, 0.3, -0.5), (2.4, 0.0, -0.2)], t)
        p["look"] = (lx, ly)
        return [(TIKO_NC, p)]

    def props(self, sc, t):
        self.world(sc, t)
        x, z, yaw, hop, nod, tilt = self.imp_state(t)
        eyes, mouth = imp_at(sc, t, x, z, yaw, hop, tilt, nod)
        self.imp_eyes = eyes
        if t < self.T_PICK:
            b = max(0.0, 0.5 * math.sin(min(1.0, t / 0.25) * math.pi)) if t < 0.25 else 0.0
            cap(sc, cap_on_ground(CAPG[0], CAPG[1], yaw=40.0, tilt=8.0, y=WY + b))
        else:
            cap(sc, mouth @ Mt(0, -0.9, 0) @ Mx(70) @ Ms(0.8))
        self.mouth = mouth

    def camera(self, t):
        return self.side_cam(t, 29.0, 26.0, h=7.5, ang=135.0, tk=0.25)    # V7 QC: from the side - Tiko free, cap in the imp's mouth

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.atm(img, t, info)
        img = L.creature_eyes(img, cam, [(self.imp_eyes, 0.0, 0.0)], t, (-1.0, -0.5), amt=1.0)
        img = dead_zero(img, cam, self.mouth[:3, 3] + np.array([0, 3.4, -2.0]), size=40)
        (fx, fy), _ = cam.world_to_screen(np.array([CAPG[0], WY, CAPG[1]]))
        return L.dust(img, (fx, fy), t / 0.5, size=0.6)


class F03(Shadow4):
    """'I said thanks. To a monster.' He takes the cap, puts it on (the imp does a happy little hop); 'Then the ground tore
    open.' - a violet tear right under him, he drops through it."""
    name, dur = "F03", 2.9
    T_TAKE, T_ON, T_TEAR, T_DROP = 0.3, 0.95, 1.55, 1.95

    def cast(self, t):
        reach = ss(0.1, self.T_TAKE, t) * (1 - ss(self.T_TAKE + 0.1, self.T_ON, t))
        put = ss(self.T_TAKE + 0.1, self.T_ON, t) * (1 - ss(self.T_ON + 0.05, self.T_ON + 0.35, t))
        drop = 0.0 if t < self.T_DROP else 30.0 * (t - self.T_DROP) ** 2
        tear = ss(self.T_TEAR, self.T_TEAR + 0.25, t)
        p = tiko_sit(t, [(0.0, "confused"), (0.5, "shy"), (1.0, "smile"), (self.T_TEAR + 0.05, "terror")],
                     L_=24 - 8 * reach + 6 * tear,
                     ra=lerp(-20, 62, reach) + 100 * put + 70 * tear, rbend=lerp(10, 30, reach) + 70 * put,
                     la=-22 + 90 * tear, hy=8 * reach - 6 * put, hpitch=lerp(4, -4, put) + 10 * ss(1.0, 1.3, t) * (1 - tear))
        p["y"] = p.get("y", WY) - drop
        lx, ly = gaze([(0.0, 0.0, -0.2), (0.3, 0.1, -0.4), (1.0, 0.4, -0.1), (self.T_TEAR, 0.0, -0.9)], t)
        p["look"] = (lx, ly)
        return [(TIKO_NC if t < self.T_ON else TIKO, p)] if drop < 16 else []

    def props(self, sc, t):
        self.world(sc, t)
        x, z = IMP2
        yaw = math.degrees(math.atan2(SIT[0] - x, SIT[1] - z))
        hop = 0.9 * max(0.0, math.sin((t - 1.0) * math.pi / 0.3)) if 1.0 < t < 1.3 else 0.0
        jump = ss(self.T_TEAR, self.T_TEAR + 0.3, t)                       # startled back from the tear
        tilt = spring([(0.0, 16.0), (0.9, 0.0), (1.1, 10.0)], t, f=1.8, zeta=0.6)
        eyes, mouth = imp_at(sc, t, x - 1.5 * jump, z - 4.0 * jump, yaw, hop + 1.5 * math.sin(math.pi * jump), tilt)
        self.imp_eyes, self.mouth = eyes, mouth
        if t < self.T_TAKE:
            cap(sc, mouth @ Mt(0, -0.9, 0) @ Mx(70) @ Ms(0.8))
        elif t < self.T_ON and "tiko" in self.info:                    # from his hand up onto his head, already the right way round
            o = self.info["tiko"][0]
            Hm = np.asarray(o["Hm"])
            u = ss(self.T_TAKE + 0.1, self.T_ON, t)
            hand = np.asarray(o["hand_r"]) + np.array([0.0, 0.6, 0.0])
            top = Hm[:3, 3] + np.array([0.0, 0.9, 0.0])
            Mc = Hm.copy()
            Mc[:3, 3] = hand + (top - hand) * u + np.array([0.0, 1.2 * math.sin(math.pi * u), 0.0]) - Hm[:3, :3] @ np.array([0, 0.9 * (1 - u), 0])
            cap(sc, Mc)
        r = 4.2 * ss(self.T_TEAR - 0.05, self.T_TEAR + 0.3, t)
        tear(sc, SIT[0], SIT[1] - 1.0, r, t)

    def camera(self, t):
        return self.side_cam(t, 20.0, 18.5, h=6.0, fov=40, ang=128.0, tk=0.0, aim=3.2)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.atm(img, t, info)
        img = L.creature_eyes(img, cam, [(self.imp_eyes, 0.0, 0.0)], t, (-1.0, -0.5), amt=1.0)
        img = dead_zero(img, cam, self.mouth[:3, 3] + np.array([0, 3.4, -2.0]), size=40)
        img = E.tint(img, 0.25 * ss(self.T_TEAR, self.T_TEAR + 0.3, t), (200, 40, 160))
        img = E.shake_img(img, ss(self.T_TEAR, self.T_TEAR + 0.1, t) * (1 - ss(2.3, 2.7, t)), t)
        return flash(img, ss(2.55, 2.9, t), (230, 120, 255))


# ======================================================================== beat 5: back home
PADBED = p3h.PADBED
BED_HIP = (13.4, 5.35, -10.8)                 # he lands on the mattress next to the controller


class Room(p1w.HomeDay):
    def props(self, sc, t):
        sc.add("box", (2.4, 0.5, 1.2, 0.2), kit.Mt(*PADBED) @ kit.My(-60), (44, 46, 54), 0.6, owner="pad")
        sc.add("box", (2.4, 1.3, 1.0, 0.15), kit.Mt(*p3h.CLOCK), (26, 26, 30), 0.6, owner="clock")
        E.W4.box(sc, 2.4, 0.0, -17.4, 5.6, 4.8, -13.8, T.W.WOOD, 0.6)
        self.more(sc, t)

    def more(self, sc, t):
        pass


class R01(Room):
    """'I landed by my controller.' A violet flash in the ceiling, he drops onto his bed, bounces once, right next to the
    controller from Part 1. Morning sun. The badge goes '?' -> '1'."""
    name, dur = "R01", 2.4
    T_LAND = 0.42

    def cast(self, t):
        u = t - self.T_LAND
        fall = 0.0 if u > 0 else 16.0 * (1 - ss(0.0, self.T_LAND, t)) ** 1.5
        bounce = 0.8 * math.exp(-u / 0.18) * abs(math.sin(u * 14)) if u > 0 else 0.0
        L_ = key(t, [(0.0, 40.0), (self.T_LAND, 60.0), (self.T_LAND + 0.25, 30.0), (1.2, 18.0), (2.4, 14.0)])
        p = lying(t, [(0.0, "terror"), (self.T_LAND + 0.1, "dizzy"), (1.1, "confused")], (BED_HIP[0], BED_HIP[1] + fall + bounce, BED_HIP[2]),
                  -90, L_, ra=lerp(140, 30, ss(self.T_LAND, self.T_LAND + 0.3, t)), la=lerp(130, 26, ss(self.T_LAND, self.T_LAND + 0.3, t)),
                  rbend=30, lbend=30, hy=spring([(0.0, 0.0), (1.0, 34.0), (1.7, 20.0)], t, f=1.6, zeta=0.8),
                  hpitch=spring([(0.0, 0.0), (1.0, 12.0)], t, f=1.6, zeta=0.8))
        p["look"] = gaze([(0.0, 0.0, 0.5), (1.0, 0.9, -0.6), (1.7, 0.5, -0.4)], t)
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        sh = math.exp(-((t - self.T_LAND) / 0.1) ** 2) * 0.4
        return _cam([lerp(-2.0, 0.0, k) + sh * math.sin(t * 80), 14.0 + sh, lerp(10.0, 7.0, k)], [10.6, 6.6, -11.0], 44, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = flash(img, 0.8 * (1 - ss(0.0, 0.25, t)), (230, 120, 255))
        img = E.shake_img(img, 1.0 - ss(self.T_LAND, self.T_LAND + 0.25, t) if t >= self.T_LAND else 0.0, t)
        flip = t >= 1.55
        img = E.lv(img, info, cam, "tiko", 1 if flip else "?", "blue" if flip else "red", size=int(80 * (1 + 0.25 * math.sin(min(1, max(0, (t - 1.55) / 0.25)) * math.pi))),
                   lift=2.2, shake=0.0 if flip else 2.0, t=t)
        return img


TODAY = [("Sit-ups:  0 / 100", ""), ("Push-ups:  0 / 100", ""), ("Run:  0 / 5 km", ""), ("DEADLINE: 00:00", "accent")]


class R02(Room):
    """'Then one blue window came back.' The window pops up in front of him again (no source names on it); he looks at it."""
    name, dur = "R02", 2.6
    T_WIN = 0.1

    def cast(self, t):
        p = lying(t, [(0.0, "confused"), (self.T_WIN + 0.1, "shock"), (1.4, "serious")], BED_HIP, -90, 14.0, ra=30, la=26, rbend=30,
                  lbend=30, hy=spring([(0.0, 20.0), (0.35, 0.0)], t, f=2.4, zeta=0.7),
                  hpitch=spring([(0.0, 10.0), (0.4, -6.0), (1.4, -2.0)], t, f=2.0, zeta=0.7))
        p["look"] = gaze([(0.0, 0.4, -0.3), (0.38, 0.0, 0.5), (1.5, -0.1, 0.4)], t)
        return [(TIKO, p)]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(0.0, 1.0, k), 10.4, lerp(-5.0, -5.8, k)], [BED_HIP[0] + 0.5, 12.6, BED_HIP[2]], 40, 0.003)

    def overlays(self, img, t, info):
        img = E.tint(img, 0.18 * ss(self.T_WIN, self.T_WIN + 0.3, t), BLUE_BGR)
        img = E.lv(img, info, info["cam"], "tiko", 1, "blue", size=70, lift=2.2)
        return sysui.window(img, "TODAY", TODAY, (540, 360), (t - self.T_WIN) / 0.35, width=860, size=56)


class R03(Room):
    """'Skip it, you fall.' His finger hovers over the window's close button - red flicker of the hole from Part 1 -
    'This time, I didn't.' He pulls the hand back; cut inside the shot to sit-ups on the rug, the counter climbing."""
    name, dur = "R03", 2.6
    CUT = 1.05
    SPOT = (-4.0, -3.0)

    def cast(self, t):
        if t < self.CUT:
            back = ss(0.75, 1.0, t)
            p = lying(t, [(0.0, "serious"), (0.75, "determined")], BED_HIP, -90, 14.0, ra=lerp(30, 95, ss(0.0, 0.35, t)) - 60 * back,
                      rbend=30 + 20 * back, la=26, lbend=30, hpitch=-6, hy=-6)
            return [(TIKO, p)]
        u = t - self.CUT
        c = 0.5 - 0.5 * math.cos(u * 2 * math.pi / 0.62)                       # one sit-up every 0.62 s
        p = lying(t, [(0.0, "determined")], (self.SPOT[0], 0.95, self.SPOT[1]), 0, lerp(84, 22, c), ra=150, la=150, rbend=140,
                  lbend=140, rsplay=30, lsplay=30, hpitch=-8 * c)
        return [(TIKO, p)]

    def camera(self, t):
        if t < self.CUT:
            return _cam([1.0, 10.4, -5.4], [BED_HIP[0] + 0.5, 12.6, BED_HIP[2]], 34, 0.002)
        k = ss(self.CUT, self.dur, t)
        return _cam([self.SPOT[0] + lerp(22.0, 20.0, k), 7.0, self.SPOT[1] - 2.0], [self.SPOT[0], 2.6, self.SPOT[1] - 2.2], 40, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        if t < self.CUT:
            img = E.tint(img, 0.2, BLUE_BGR)
            img = sysui.window(img, "TODAY", TODAY, (540, 360), 1.0, width=860, size=56)
            red = ss(0.25, 0.4, t) * (1 - ss(0.6, 0.8, t))                    # the fall from Part 1 flickers through
            img = E.tint(img, 0.35 * red * (0.6 + 0.4 * math.sin(t * 60)), (60, 30, 200))
            sx, sy = img.shape[1] / 1080, img.shape[0] / 1920
            g = 1.0 + 0.25 * ss(0.2, 0.45, t) * (1 - ss(0.75, 1.0, t))          # the close button swells as his hand nears
            cv2.circle(img, (int(940 * sx), int(205 * sy)), int(34 * g * sy), (60, 60, 255), -1, cv2.LINE_AA)
            cv2.putText(img, "X", (int(925 * sx), int(220 * sy)), cv2.FONT_HERSHEY_SIMPLEX, 1.2 * sy, (255, 255, 255),
                        max(1, int(4 * sy)), cv2.LINE_AA)
            return img
        n = min(100, 31 + int((t - self.CUT) / 0.62) * 9)
        img = E.lv(img, info, cam, "tiko", 1, "blue", size=60, lift=2.2)
        return sysui.window(img, "TODAY", [(f"Sit-ups:  {n} / 100", "")], (540, 330), 1.0, width=720, size=58)


class R04(E.Town5Dusk):
    """Evening, the run: he runs past the houses, out of breath, the counter at 4.9 km; 23:57 on the corner."""
    name, dur = "R04", 1.4
    _r = None

    def runner(self):
        if R04._r is None:
            R04._r = core.Runner([(h5.TK[0] - 20.0, h5.TK[1]), (h5.TK[0] + 20.0, h5.TK[1])], t0=0.0, speed=11.0, y=h5.WY)
        return R04._r

    def cast(self, t):
        return [(TIKO, TA.sprint_pose(self.runner(), t, face="determined"))]

    def camera(self, t):
        r = self.runner()
        x, z, _ = r.at(r.dist(t))
        return _cam([x + 14.0, h5.WY + 6.0, z + 14.0], [x - 1.0, h5.WY + 6.0, z], 42, 0.006)

    def overlays(self, img, t, info):
        img = E.lv(img, info, info["cam"], "tiko", 1, "blue", size=60, lift=2.2)
        return sysui.window(img, "TODAY", [("Run:  4.9 / 5 km", ""), ("23:57", "accent")], (540, 1560), 1.0, width=640, size=52)


class R05(p3h.Clock):
    """'Midnight. Level two.' Clock 23:59 -> 00:00, he sits on the bed, sweaty; the badge flips 1 -> 2 with a pulse of light.
    'Levels don't go up here. Mine just did.' close on his face staring at the 2. 'I was done being dead last.' - his jaw
    sets, a small nod (no big arm move)."""
    name, dur = "R05", 4.75
    CUT, T_UP = 0.75, 0.95
    tv_on = False

    def tv(self, t):
        return 0.0

    def cast(self, t):
        nod = spring([(0.0, 0.0), (3.4, 1.0), (3.65, 0.0)], t, f=3.0, zeta=0.6)
        stare = ss(self.T_UP, self.T_UP + 0.4, t)
        p = self.tiko_bed(t, [(0.0, "sad"), (self.T_UP, "shock"), (1.9, "starstruck"), (3.2, "determined")], L=8.0,
                          ra=20, la=18, rbend=60, lbend=60, hpitch=-14 * stare + 8 * nod, hy=10 * stare,
                          rh=2 * math.sin(t * 2.0))
        p["look"] = gaze([(0.0, 0.0, -0.4), (self.T_UP, 0.2, 0.9), (2.0, 0.1, 0.7), (3.2, 0.9, 0.1)], t)
        p["breath_amp"] = 1.0
        return [(TIKO, p)]

    def more(self, sc, t):
        pass

    def camera(self, t):
        if t < self.CUT:
            k = ss(0.0, self.CUT, t)
            return _cam([lerp(5.6, 5.2, k), 8.6, lerp(-6.0, -7.0, k)], [4.2, 7.4, -15.5], 34, 0.003)
        k = ss(self.CUT, self.dur, t)
        return _cam([lerp(1.6, 3.4, k), lerp(12.0, 12.6, k), lerp(-4.6, -6.6, k)], [12.0, 11.0, -12.0], lerp(34, 26, k), 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.grade(img, 0.25, (30, 10, 6))
        if t < self.CUT:
            (x, y), z = cam.world_to_screen(np.array([p3h.CLOCK[0], p3h.CLOCK[1], p3h.CLOCK[2] + 0.6]))
            return E.digits(img, (x, y), "23:59" if t < 0.35 else "00:00", size=210, col=(60, 60, 255) if t < 0.35 else (255, 200, 90))
        up = t >= self.T_UP
        pulse = math.exp(-((t - self.T_UP) / 0.18) ** 2)
        img = E.tint(img, 0.45 * pulse, BLUE_BGR)
        img = flash(img, 0.35 * pulse, (255, 230, 200))
        g = 1 + 0.35 * math.exp(-((t - self.T_UP - 0.1) / 0.2) ** 2)
        img = E.lv(img, info, cam, "tiko", 2 if up else 1, "gold" if up else "blue", size=int(100 * g), lift=1.8)
        hc = E.head_c(info, "tiko")
        (x, y), _ = cam.world_to_screen(hc)
        return sysui.pop(img, (x, y - 330), "LEVEL UP", (t - self.T_UP) / 1.1, style="gold", size=86)


SHOTS = [F01(), F02(), F03(), R01(), R02(), R03(), R04(), R05()]


# ======================================================================== the zeros in the hook (QC D6: plant "65 -> 0")
def _with_zeros(cls, attr, t0, t1, size, lift, most=4):
    """Wrap a hook shot's overlays: each climber that has looked up wears a dimmed, cracked Lv.0 badge (t0..t1)."""
    f = cls.overlays

    def ov(self, img, t, info, _f=f):
        img = _f(self, img, t, info)
        if not (t0 <= t <= t1):
            return img
        cam = info["cam"]
        box = S.tiko_box(info, cam)
        a = ss(t0, t0 + 0.25, t) * (1 - ss(t1 - 0.25, t1, t))
        items = []
        for eyes, look, z in getattr(self, attr, []):
            if look < 0.5 or len(eyes) == 0:
                continue
            c = np.mean(np.array([np.asarray(p, float) for p in eyes]), 0) + np.array([0.0, lift, 0.0])
            (x, y), d = cam.world_to_screen(c)
            if d <= 0.5 or not (60 < x < img.shape[1] - 60 and 60 < y < img.shape[0] * 0.66):
                continue
            if box and box[0] - 40 < x < box[2] + 40 and box[1] - 60 < y < box[3] and d > box[4]:
                continue                                                      # behind Tiko: hidden
            items.append((d, c))
        for d, c in sorted(items)[:most]:
            img = dead_zero(img, cam, c, size=size, alpha=0.85 * a)
        return img

    cls.overlays = ov


_with_zeros(s6.E03, "heroes", 0.9, 2.0, 40, 2.4)
_with_zeros(s6.E04, "res", 0.6, 2.4, 34, 2.8)
