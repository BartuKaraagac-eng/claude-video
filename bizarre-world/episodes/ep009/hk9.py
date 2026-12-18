"""EP009 hook previews (REGELN K/S): H1 bus U-turn, H5 sister sold for a juice box, H3 a million thrown at Tiko, and the
closing Z shot (Tiko at the bus stop, "$0"). Shot times follow the placeholder VO in scratchpad ep9vo/*.json.
Every hook carries the signature ("In this BIZARRE world") as an overlay from SIG_T0."""
import math

import numpy as np

import core
import kit
import signature
import sysui
import tiko_anim as TA
import w9
from w9 import (TIKO, SISTER, KID, LADY, BILL, PASSER, GRAN2, WY, ss, _cam, lerp, Mt, My, Mx, Ms, stand, simple, price_tag,
                head_world, P_bus, P_cash, P_juicebox, P_backpack)
from h5 import front_cam, SMALL

SIG_A = 0.50                                   # signature start = BIZARRE start (0.556 s) - 0.06


class _Dummy:
    def add(self, *a, **k):
        pass


def sig(img, t, t0, variant, focus=None):
    return signature.apply(img, t - t0, variant, focus)


# ================================================================ H1: the bus
BUS_Z = 17.0
R_TURN = 8.0
T_PAY, T_SOLD, T_TURN0, T_TURN1 = 0.0, 0.08, 1.15, 3.35
LADY_P = (-18.0, 4.6)


def bus_state(t):
    """(x, z, yaw, roll, slide): stands at the kerb facing -x, then a U-turn to the left (away from the kerb)."""
    u = ss(T_TURN0, T_TURN1, t)
    phi = math.pi * u
    x, z = -R_TURN * math.sin(phi), BUS_Z + R_TURN - R_TURN * math.cos(phi)
    yaw = math.degrees(math.atan2(-math.cos(phi), math.sin(phi)))
    w = math.sin(math.pi * u)                                       # lean and slide peak mid-turn
    after = max(0.0, t - T_TURN1)
    x += 14.0 * after * after + 6.0 * after                        # drives off to +x
    return x, z, yaw, 7.0 * w, -1.0 * w


class H1(w9.Street9):
    """Frame 0: a woman at the bus door pushes cash into the driver's hand; his tag "$15" is stamped SOLD. The full bus throws
    a U-turn in the middle of the street (it now drives where she wants), passengers slide against the windows."""
    name, dur = "H1", 4.30
    film = dict(focus="lady")

    def cast(self, t):
        reach = 1.0 - ss(0.45, 0.8, t)
        p = simple(t, [(0.0, "smile"), (T_TURN0, "laugh")], x=LADY_P[0], z=LADY_P[1], y=WY,
                   yaw=lerp(0.0, 60.0, ss(T_TURN0, T_TURN1, t)))
        p.update(ra=lerp(20.0, 95.0, reach), rbend=lerp(30.0, 10.0, reach), rsplay=4.0)
        if t >= T_TURN0 + 0.4:                                     # waves her bus on
            p.update(la=150.0 + 18 * math.sin(t * 11.0), lbend=20.0, lsplay=20.0)
        if t < 0.42:
            p["hold_r"] = kit.hold_world(P_cash, 0.0, (0, 0.2, 0), n=4)
        return [(LADY, p)]

    def props(self, sc, t):
        x, z, yaw, roll, slide = bus_state(t)
        P_bus(sc, x, z, yaw, roll, slide, t)
        sc.add("cyl", (0.12, 0.12, 9.0, 8), Mt(-12.0, WY + 4.5, 5.6), (90, 96, 104), 0.6)              # bus stop pole + sign
        sc.add("box", (3.2, 3.2, 0.3, 0.3), Mt(-12.0, WY + 9.4, 5.6), (40, 110, 200), 0.5)
        sc.add("box", (2.2, 0.8, 0.32, 0.1), Mt(-12.0, WY + 9.9, 5.6), (250, 250, 250), 0.5)

    def driver_head(self, t):
        x, z, yaw, roll, slide = bus_state(t)
        return P_bus(_Dummy(), x, z, yaw, roll, slide, t)[:3]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-72.0, -68.0, k), lerp(36.0, 38.0, k), lerp(16.0, 18.0, k)],
                    [lerp(-12.0, -4.0, k), lerp(6.0, 6.0, k), lerp(15.0, 19.0, k)], 48, 0.002)

    def overlays(self, img, t, info):
        cam = info["cam"]
        if t < T_TURN1 + 0.3:
            img, _ = price_tag(img, cam, self.driver_head(t), "$15", sold=max(0.0, t - T_SOLD), size=64, lift=6.0, t=t,
                               alpha=1.0 - ss(T_TURN1 - 0.2, T_TURN1 + 0.3, t))
        img, _ = price_tag(img, cam, head_world(info, "lady"), "$22", size=50, lift=1.3, t=t)
        (fx, fy), _ = cam.world_to_screen(np.array([LADY_P[0], WY + 9.0, LADY_P[1] + 6.0]))
        return sig(img, t, SIG_A, "A", (fx, fy))


# ================================================================ Z: Tiko at the bus stop, "$0"
TK = (4.0, 1.0)
EXTRAS = ((PASSER, -4.5, -3.0, -70.0, "$40"), (GRAN2, 12.5, -4.0, 75.0, "$120"))


class Z(w9.Street9):
    """'Mine says zero. I'm free, and still nobody wants me.' Tiko by the bus stop among adults with prices; his tag reads $0.
    Push-in to his face; the others look away from him."""
    name, dur = "Z", 3.3
    film = dict(focus="tiko")

    def cast(self, t):
        out = [(TIKO, stand(t, SMALL, [(0.0, "serious"), (1.2, "sad")], x=TK[0], y=WY, z=TK[1], yaw=12.0,
                            extra=dict(hpitch=-4.0, look=(0.0, -0.2))))]
        for i, (fig, x, z, yaw, _) in enumerate(EXTRAS):
            out.append((w9.named(fig, fig.name + "_z%d" % i), simple(t, [(0.0, "neutral")], x=x, z=z, yaw=yaw, y=WY)))
        return out

    def props(self, sc, t):
        sc.add("cyl", (0.12, 0.12, 9.0, 8), Mt(9.0, WY + 4.5, 4.8), (90, 96, 104), 0.6)
        sc.add("box", (3.2, 3.2, 0.3, 0.3), Mt(9.0, WY + 9.4, 4.8), (40, 110, 200), 0.5)
        sc.add("box", (2.2, 0.8, 0.32, 0.1), Mt(9.0, WY + 9.9, 4.8), (250, 250, 250), 0.5)

    def camera(self, t):
        k = ss(0.0, self.dur, t) ** 0.8
        return front_cam(TK[0], TK[1], 12.0, lerp(46.0, 19.0, k), WY + lerp(13.0, 9.6, k), WY + lerp(8.0, 8.4, k), lerp(40, 30, k),
                         side=lerp(4.0, 2.0, k))

    def overlays(self, img, t, info):
        cam = info["cam"]
        I = info.get("info", info)
        for i, (fig, *_r, tag) in enumerate(EXTRAS):
            nm = fig.name + "_z%d" % i
            if nm in I:
                img, _ = price_tag(img, cam, head_world(info, nm), tag, size=46, lift=2.3, t=t, alpha=0.9)
        pulse = 1.0 + 0.05 * math.sin(t * 9.0)
        img, _ = price_tag(img, cam, head_world(info, "tiko"), "$0", size=int(70 * pulse), lift=2.0, t=t)
        return img


class Z1(Z):
    name, dur = "Z1", 3.15            # H1: 4.30 .. 7.45


class Z5(Z):
    name, dur = "Z5", 3.15            # H5: 4.80 .. 7.95


# ================================================================ H5: sister sold for a juice box
SIS0, KID0 = (2.6, 2.0), (-2.6, 2.0)
T_GIVE, T_SOLD5, T_WALK = 0.30, 0.34, 1.55


class H5(w9.Street9):
    """Frame 0: a kid holds out a juice box, the sister grabs it; her tag "1 JUICE BOX" is stamped SOLD. Then she carries his
    huge backpack behind him, sipping, happy."""
    name, dur = "H5", 4.80
    film = dict(focus="sister")
    _wk = _ws = None

    def walkers(self):
        if H5._wk is None:
            H5._wk = core.Walker([KID0, (KID0[0] - 30.0, KID0[1])], t0=T_WALK, speed=4.2, y=WY)
            H5._ws = core.Walker([SIS0, (SIS0[0] - 30.0, SIS0[1])], t0=T_WALK + 0.25, speed=3.6, y=WY)
        return H5._wk, H5._ws

    def sister_pose(self, t):
        wk, ws = self.walkers()
        if t < T_WALK + 0.25:
            p = simple(t, [(0.0, "neutral"), (T_GIVE, "laugh")], x=SIS0[0], z=SIS0[1], yaw=-90.0, y=WY)
            g = ss(0.05, T_GIVE, t)
            p.update(la=lerp(0.0, 70.0, g), lsplay=6.0)
        else:
            p = TA.walk_pose(ws, t, face="smile")
            p["face"] = "laugh"
        if t >= T_GIVE:                                            # sips: box at her mouth
            s = ss(T_GIVE, T_GIVE + 0.4, t)
            p.update(la=lerp(70.0, 128.0, s), lbend=lerp(0.0, 30.0, s), lsplay=lerp(6.0, -24.0, s))
            p["hold_l"] = kit.hold_world(P_juicebox, p.get("yaw", 0.0), (0, 0.4, 0.2))
        if t >= T_WALK:                                            # both straps: right arm holds the strap
            p.update(ra=-6.0, rbend=60.0)
        return p

    def cast(self, t):
        wk, ws = self.walkers()
        if t < T_WALK:
            k = simple(t, [(0.0, "smile")], x=KID0[0], z=KID0[1], yaw=90.0, y=WY)
            k.update(ra=lerp(75.0, 20.0, ss(T_GIVE, T_GIVE + 0.3, t)), rsplay=4.0)
            if t < T_GIVE:
                k["hold_r"] = kit.hold_world(P_juicebox, 90.0, (0, 0.4, 0))
        else:
            k = TA.walk_pose(wk, t, face="smile")
        return [(KID, k), (SISTER, self.sister_pose(t))]

    def props(self, sc, t):
        p = self.sister_pose(t)
        x, z, yaw = p.get("x", SIS0[0]), p.get("z", SIS0[1]), p.get("yaw", -90.0)
        if t >= T_WALK:                                            # the kid's huge backpack on her back
            P_backpack(sc, Mt(x, WY + 6.4 + 0.25 * abs(math.sin(t * 9.0)), z) @ My(yaw) @ Mt(0, 0, -2.6) @ Ms(1.55), owner="bag")
        else:                                                      # on the kid's back first
            k = (KID0[0], KID0[1])
            P_backpack(sc, Mt(k[0], WY + 6.6, k[1]) @ My(90.0) @ Mt(0, 0, -2.4) @ Ms(1.55), owner="bag")

    def camera(self, t):
        k = ss(T_WALK, self.dur, t)
        return _cam([lerp(1.0, -7.0, k), WY + lerp(9.5, 11.0, k), lerp(34.0, 38.0, k)], [lerp(0.0, -8.0, k), WY + lerp(6.2, 6.0, k), 1.0],
                    lerp(36, 42, k), 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img, _ = price_tag(img, cam, head_world(info, "sister"), "1 JUICE BOX", sold=max(0.0, t - T_SOLD5), size=52, lift=2.0, t=t)
        img, _ = price_tag(img, cam, head_world(info, "kid"), "$9", size=44, lift=2.0, t=t, alpha=0.95)
        (fx, fy), _ = cam.world_to_screen(head_world(info, "sister"))
        return sig(img, t, SIG_A, "A", (fx, fy))


# ================================================================ H3: a million thrown at Tiko
BILL_P, TK3 = (-3.5, 3.0), (5.5, 1.5)
T_POPS = (1.75, 2.55, 3.35)
POPS = ("$100", "$1,000", "$1,000,000")


def flight(k, t, src, dst):
    """Bill k thrown at time k*0.045: arc from the hand to Tiko, then flutters down around him."""
    t0 = 0.05 * k
    u = (t - t0) / 0.55
    if u < 0:
        return None
    r = [(math.sin(k * 12.9898 + s) * 43758.5453) % 1.0 for s in (1.0, 2.0, 3.0, 4.0)]
    end = (dst[0] + (r[0] - 0.5) * 6.0, dst[1] + 4.0 + r[1] * 8.0, dst[2] + (r[2] - 0.5) * 5.0)
    if u <= 1.0:
        p = [lerp(src[i], end[i], u) for i in range(3)]
        p[1] += 4.0 * math.sin(math.pi * u)
    else:
        v = (u - 1.0) * 0.55
        p = [end[0] + 1.2 * math.sin(v * 5 + k), max(WY + 0.05, end[1] - 4.0 * v), end[2] + 1.0 * math.cos(v * 4 + k)]
    rot = (t - t0) * (300 + 200 * r[3])
    return p, rot


class H3(w9.Street9):
    """Frame 0: bills already fly into Tiko's face; the billionaire throws with both hands, popping numbers grow ($100 ->
    $1,000,000). Tiko's tag stays $0."""
    name, dur = "H3", 5.80
    film = dict(focus="tiko")

    def cast(self, t):
        a = math.sin(t * 9.0)
        b = BILL_P
        pb = simple(t, [(0.0, "smile"), (2.6, "laugh")], x=b[0], z=b[1], yaw=70.0, y=WY)
        pb.update(ra=80.0 + 40 * max(0, a), rbend=20.0, la=80.0 + 40 * max(0, -a), lbend=20.0)
        pt = stand(t, SMALL, [(0.0, "scared"), (2.0, "serious")], x=TK3[0], y=WY, z=TK3[1], yaw=-55.0,
                   extra=dict(hpitch=-2.0 + 6.0 * math.sin(t * 13.0) * (1 - ss(3.6, 4.4, t))))
        pt.update(ra=60.0 * (1 - ss(3.6, 4.2, t)), rbend=90.0, la=55.0 * (1 - ss(3.6, 4.2, t)), lbend=95.0)    # shields his face
        return [(BILL, pb), (TIKO, pt)]

    def props(self, sc, t):
        src = (BILL_P[0] + 3.0, WY + 9.0, BILL_P[1] + 1.0)
        dst = (TK3[0], WY, TK3[1])
        n = min(110, int(t / 0.05) + 1)
        for k in range(n):
            f = flight(k, t, src, dst)
            if f:
                (x, y, z), rot = f
                P_cash(sc, Mt(x, y, z) @ My(rot) @ Mx(rot * 0.7) @ Ms(0.8), owner="cash")
        for k in range(14):                                         # a pile already on the ground
            r = [(math.sin(k * 7.7 + s) * 9631.3) % 1.0 for s in (1.0, 2.0)]
            P_cash(sc, Mt(TK3[0] - 3 + r[0] * 7, WY + 0.05, TK3[1] + 1 + r[1] * 4) @ My(r[0] * 360) @ Ms(0.8), owner="cash", n=2)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-9.0, -6.0, k), WY + lerp(10.0, 9.0, k), lerp(38.0, 32.0, k)], [lerp(1.0, 1.3, k), WY + 6.6, 2.0],
                    lerp(46, 42, k), 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img, _ = price_tag(img, cam, head_world(info, "tiko"), "$0", size=int(64 * (1 + 0.06 * math.sin(t * 10))), lift=2.0, t=t)
        (bx, by), _ = cam.world_to_screen(head_world(info, "bill"))
        for i, (tp, txt) in enumerate(zip(T_POPS, POPS)):
            px, py = min(max(bx + 60 + 90 * i, 420), 700), max(by - 220 - 130 * i, 330)
            img = sysui.pop(img, (px, py), txt, (t - tp) / 0.9, style="red" if i == 2 else "gold",
                            size=72 + 18 * i)
        (fx, fy), _ = cam.world_to_screen(head_world(info, "tiko"))
        return sig(img, t, SIG_A, "C", (fx, fy))


# ================================================================ H3M: the final hook (user 18.12.: H3 + the manga BIZARRE of H5)
BILL_M, TK_M = (-7.5, 4.5), (5.0, 1.5)
T_SIG_M = 0.50                                  # BIZARRE starts at 0.554 s
T_POPS_M = (3.35, 3.85, 4.25)                   # "billionaire ... a million dollars"
POPS_M = ("$10,000", "$100,000", "$1,000,000")
T_ROLL0, T_ROLL1 = 4.65, 5.30                   # the tag tries to change, then snaps back to $0 on "Mine"
T_STOP = 5.15                                   # the blower stops
PRE = 1.0                                       # the stream already runs at frame 0
BILL_TAG = "$9,999,999,999"


def P_blower(sc, M_, owner="blower"):
    """A leaf blower that shoots money: gold body, black tube along local +z."""
    sc.add("box", (1.7, 1.7, 2.4, 0.4), M_, (230, 180, 40), 0.6, owner=owner)
    sc.add("box", (0.5, 1.0, 0.5, 0.1), M_ @ Mt(0, 1.2, -0.3), (30, 30, 34), 0.5, owner=owner)
    sc.add("cyl", (0.45, 0.6, 4.6, 16), M_ @ Mt(0, -0.2, 3.3) @ Mx(90), (34, 34, 38), 0.5, owner=owner)
    sc.add("cyl", (0.66, 0.66, 0.3, 16), M_ @ Mt(0, -0.2, 5.6) @ Mx(90), (230, 180, 40), 0.6, owner=owner)


def stream(k, tt, src, dst):
    """Bill k leaves the blower at k*0.035 s, flies flat and fast at Tiko, then flutters down around him."""
    t0 = 0.035 * k
    u = (tt - t0) / 0.42
    if u < 0:
        return None
    r = [(math.sin(k * 12.9898 + s) * 43758.5453) % 1.0 for s in (1.0, 2.0, 3.0, 4.0)]
    end = (dst[0] + (r[0] - 0.55) * 5.0, dst[1] + 3.5 + r[1] * 9.0, dst[2] + (r[2] - 0.5) * 4.0)
    if u <= 1.0:
        p = [lerp(src[i], end[i], u) for i in range(3)]
        p[1] += 1.5 * math.sin(math.pi * u)
    else:
        v = (u - 1.0) * 0.42
        p = [end[0] + 1.4 * math.sin(v * 5 + k), max(WY + 0.05, end[1] - 3.6 * v), end[2] + 1.1 * math.cos(v * 4 + k)]
    return p, (tt - t0) * (320 + 260 * r[3])


class H3M(w9.Street9):
    """Frame 0: Tiko in a storm of bills, his tag "$0"; from the left a billionaire (tag $9,999,999,999) blasts money at him
    with a leaf blower. BIZARRE = the manga signature (variant M). The numbers climb to $1,000,000; Tiko's tag tries to roll
    up and snaps back to $0. The blower stops, the money settles, push-in: Tiko looks down at the pile - "worth nothing"."""
    name, dur = "H3M", 8.90
    film = dict(focus="tiko")

    def bill_pose(self, t):
        pb = simple(t, [(0.0, "laugh"), (T_ROLL1, "serious")], x=BILL_M[0], z=BILL_M[1], yaw=72.0, y=WY)
        jit = 4.0 * math.sin(t * 40.0) * (1 - ss(T_STOP, T_STOP + 0.2, t))          # the blower rattles in his hands
        pb.update(ra=82.0 + jit, rbend=24.0, rsplay=-6.0, la=78.0 + jit, lbend=34.0, lsplay=-14.0)
        if t >= T_ROLL0:                                                            # he stares at the tag, the blower sinks
            s = ss(T_ROLL0, T_ROLL1 + 0.3, t)
            pb.update(ra=lerp(pb["ra"], 40.0, s), la=lerp(pb["la"], 36.0, s))
        pb["hold_r"] = kit.hold_world(P_blower, 72.0, (0.4, 0.0, -0.4))
        return pb

    def cast(self, t):
        shield = 1 - ss(T_STOP - 0.2, T_STOP + 0.4, t)
        down = ss(6.5, 7.2, t)
        up = ss(T_ROLL0 - 0.1, T_ROLL0 + 0.2, t) * (1 - down)
        pt = stand(t, SMALL, [(0.0, "scared"), (T_ROLL0, "serious"), (6.4, "sad")], x=TK_M[0], y=WY, z=TK_M[1],
                   yaw=lerp(-50.0, -25.0, ss(T_STOP, 6.0, t)),
                   extra=dict(hpitch=-2.0 + 5.0 * math.sin(t * 13.0) * shield, look=(0.0, 1.0 * up - 1.0 * down)))
        pt.update(ra=lerp(8.0, 62.0, shield), rbend=lerp(16.0, 92.0, shield), la=lerp(7.0, 58.0, shield),
                  lbend=lerp(14.0, 96.0, shield))
        return [(BILL, self.bill_pose(t)), (TIKO, pt)]

    def props(self, sc, t):
        a = math.radians(72.0)
        src = (BILL_M[0] + 5.6 * math.sin(a), WY + 6.0, BILL_M[1] + 5.6 * math.cos(a))
        dst = (TK_M[0], WY, TK_M[1])
        tt = t + PRE
        n = int(min(tt, T_STOP + PRE) / 0.035) + 1
        for k in range(n):
            f = stream(k, tt, src, dst)
            if f:
                (x, y, z), rot = f
                P_cash(sc, Mt(x, y, z) @ My(rot) @ Mx(rot * 0.7) @ Ms(0.8), owner="cash")
        grow = 14 + int(30 * ss(0.0, T_STOP, t))                                     # the pile grows around his feet
        for k in range(grow):
            r = [(math.sin(k * 7.7 + s) * 9631.3) % 1.0 for s in (1.0, 2.0, 3.0)]
            P_cash(sc, Mt(TK_M[0] - 3.5 + r[0] * 7, WY + 0.05 + 0.06 * r[2], TK_M[1] - 1 + r[1] * 5) @ My(r[0] * 360) @ Ms(0.8),
                   owner="cash", n=2)

    def camera(self, t):
        k = ss(5.6, 8.6, t)                                                          # push-in to his face at the end
        kick = math.exp(-((t - T_ROLL1) / 0.08) ** 2)                                # small jolt when the tag snaps to $0
        return _cam([lerp(-9.0, TK_M[0] - 4.0, k) + 0.4 * kick, WY + lerp(10.5, 10.2, k), lerp(40.0, TK_M[1] + 17.0, k)],
                    [lerp(-1.6, TK_M[0], k), WY + lerp(6.8, 9.6, k), lerp(2.5, TK_M[1], k)], lerp(48, 32, k), 0.004)

    def tag_text(self, t):
        if T_ROLL0 <= t < T_ROLL1:
            r = int((t - T_ROLL0) * 30)
            vals = ("$5", "$80", "$1,200", "$7", "$45,000", "$300", "$9", "$2,000,000", "$60", "$1", "$0.50", "$75", "$3", "$0.10",
                    "$20", "$0.01", "$4", "$0.02", "$0", "$0.01")
            return vals[r % len(vals)]
        return "$0"

    def overlays(self, img, t, info):
        cam = info["cam"]
        I = info.get("info", info)
        rolling = T_ROLL0 <= t < T_ROLL1
        snap = math.exp(-((t - T_ROLL1) / 0.12) ** 2) if t >= T_ROLL1 - 0.05 else 0.0
        shake = 7.0 * math.sin(t * 70.0) if rolling else 0.0
        img, _ = price_tag(img, cam, head_world(info, "tiko"), self.tag_text(t), size=int(66 * (1 + 0.35 * snap)), lift=2.0, t=t,
                           bob=shake)
        if "bill" in I:
            img, _ = price_tag(img, cam, head_world(info, "bill"), BILL_TAG, size=40, lift=2.0, t=t, alpha=1.0 - ss(5.6, 6.4, t))
        for i, (tp, txt, (px, py)) in enumerate(zip(T_POPS_M, POPS_M, ((330, 1060), (420, 820), (540, 470)))):
            img = sysui.pop(img, (px, py), txt, (t - tp) / 0.9, style="red" if i == 2 else "gold", size=80 + 26 * i)
        (fx, fy), _ = cam.world_to_screen(head_world(info, "tiko"))
        return sig(img, t, T_SIG_M, "M", (fx, fy))


SHOTS = [H1(), Z1(), H5(), Z5(), H3(), H3M()]
