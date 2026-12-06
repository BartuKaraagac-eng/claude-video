"""EP002 act 1: hook + the rules (S01-S08)."""
import math

import numpy as np

from kit import *  # noqa: F401,F403
from kit import (DShot, fig_plan, fixed, stand, simple, hold_world, rise, lerp, smooth, caption_title,
                P_cone, P_scoop, P_umbrella, P_bowl, P_cereal_box, P_flake, P_sock, P_dog, P_balloon, P_string, P_sofa, P_cart,
                P_ladder, P_skyrod, P_net, P_spoon, P_cup_umbrella, P_rod, P_present, P_mug, P_card, P_hat)
import kit
from r3d2 import MAT_BRICK  # noqa: E402

WY = SE.WALK_Y


# ================================================================ sets
def city_extras(sc):
    """V2: a busier, more detailed town around the EP001 bank street (upper floors, more shops, skyline, street furniture).
    Everything new stands against the facades (z ~ -9) or outside the action zones, so no blocking changes."""
    B = SE.box
    BR, PL, WY_ = 2.4, 0.8, SE.WALK_Y
    HS = 9 * BR + PL
    rng = np.random.default_rng(21)
    flowers = ((232, 70, 90), (250, 200, 40), (240, 120, 180), (250, 250, 250))

    def upper(x0, x1, wall, floors=2):
        y0 = HS + PL
        for f in range(floors):
            yb = y0 + f * 10.0
            B(sc, x0, yb, -30, x1, yb + 10.0, -10.0, wall, 0.4, MAT_BRICK, step=8.0)
            n = int((x1 - x0) // 7)
            for k in range(n):
                wx = x0 + (x1 - x0) * (k + 0.5) / n
                B(sc, wx - 2.0, yb + 2.4, -10.2, wx + 2.0, yb + 8.2, -9.6, SE.WHITE, 0.6)
                B(sc, wx - 1.6, yb + 2.8, -9.75, wx + 1.6, yb + 7.8, -9.5, (130, 170, 205), 0.95, MAT_GLASS, r=0.03)
                B(sc, wx - 0.12, yb + 2.8, -9.7, wx + 0.12, yb + 7.8, -9.45, SE.WHITE, 0.6)
                B(sc, wx - 2.1, yb + 1.6, -10.0, wx + 2.1, yb + 2.4, -8.8, (150, 96, 58), 0.5)        # flower box
                for j in range(5):
                    sc.add("sph", (), Mt(wx - 1.6 + 0.8 * j, yb + 2.7, -9.4) @ Ms(0.42), flowers[(k + j + f) % 4], 0.6)
        top = HS + PL + floors * 10.0
        B(sc, x0 - 0.6, top, -30, x1 + 0.6, top + 1.2, -9.4, SE.WHITE, 0.6)                            # cornice
        for k in range(int((x1 - x0) // 9)):
            B(sc, x0 + 3 + 9 * k, top + 1.2, -24, x0 + 5 + 9 * k, top + 4.5, -21, (120, 70, 60), 0.5)  # chimneys

    upper(-62.0, -26.0, (214, 170, 130))
    upper(26.0, 62.0, (150, 176, 204))
    SE._shop(sc, -104.0, -62.0, -10.0, C("#E9C46A"), C("#264653"), "CAFE")
    SE._shop(sc, 62.0, 104.0, -10.0, C("#F4A3B5"), C("#6A4C93"), "TOYS")
    upper(-104.0, -62.0, (190, 120, 96), floors=3)
    upper(62.0, 104.0, (226, 214, 190), floors=1)
    # skyline: towers behind the street (gives the town depth when the camera looks up)
    for k, x in enumerate(range(-180, 190, 26)):
        hgt = rng.uniform(45, 95)
        z0 = rng.uniform(-95, -60)
        col = [(196, 204, 214), (214, 200, 180), (170, 186, 204), (226, 222, 214)][k % 4]
        B(sc, x - 10, 0, z0 - 16, x + 10, hgt, z0, col, 0.5, MAT_MATTE)
        for yb in np.arange(8.0, hgt - 4, 6.0):
            B(sc, x - 9, yb, z0 - 0.3, x + 9, yb + 2.6, z0 + 0.2, (120, 150, 186), 0.95, MAT_GLASS, r=0.02)
        B(sc, x - 10.4, hgt, z0 - 16.4, x + 10.4, hgt + 1.0, z0 + 0.4, (120, 124, 132), 0.5, MAT_MATTE)
    # street furniture against the facades (behind every actor)
    for x in (-58.0, -30.0, 30.0, 58.0, -98.0, 98.0):
        sc.add("cyl", (1.0, 0.8, 1.8, 16), Mt(x, WY_ + 0.9, -8.6), (150, 96, 58), 0.5)                    # planter
        sc.add("sph", (), Mt(x, WY_ + 2.6, -8.6) @ Ms(1.3, 1.1, 1.3), C("#3E9B3C"), 0.35, mat=MAT_MATTE)
        for j in range(4):
            a = j * 1.57 + 0.4
            sc.add("sph", (), Mt(x + 0.9 * math.cos(a), WY_ + 3.2, -8.6 + 0.9 * math.sin(a)) @ Ms(0.35), flowers[j], 0.6)
    for x in (-40.0, 44.0):                                                                          # bins
        sc.add("cyl", (0.9, 0.8, 2.6, 16), Mt(x, WY_ + 1.3, -8.8), (40, 120, 80), 0.6)
        sc.add("cyl", (1.0, 1.0, 0.3, 16), Mt(x, WY_ + 2.75, -8.8), (30, 90, 60), 0.6)
    for x in (-48.0, 50.0):                                                                          # A-board menus
        for s_ in (-1, 1):
            sc.add("box", (2.2, 3.4, 0.2, 0.05), Mt(x, WY_ + 1.6, -8.4 + s_ * 0.5) @ Mx(s_ * 12), (40, 40, 44), 0.5)
        sc.add("box", (1.6, 0.18, 0.1, 0.02), Mt(x, WY_ + 2.6, -7.75) @ Mx(12), (250, 250, 248), 0.3, shadow=False)
        sc.add("box", (1.2, 0.18, 0.1, 0.02), Mt(x, WY_ + 2.0, -7.67) @ Mx(12), (250, 250, 248), 0.3, shadow=False)
    for x in (-36.0, -33.0, 36.0 - 0.0):                                                             # bike rack hoops
        sc.add("tube", (1.1, 0.95, 0.15, 0.0, math.pi, 12), Mt(x, WY_, -8.2) @ Mx(90) @ Mz(0), (70, 74, 80), 0.8)
    sc.add("box", (1.6, 3.0, 1.2, 0.2), Mt(-30.0, WY_ + 1.5, 6.6), (214, 48, 60), 0.7)                # post box (kerb, by the bank)
    sc.add("box", (1.7, 0.4, 1.3, 0.1), Mt(-30.0, WY_ + 3.2, 6.6), (180, 36, 46), 0.7)
    for x in (-90.0, -75.0, 88.0):                                                                    # kerb trees far from the action
        B(sc, x - 2.2, 0.0, 4.4, x + 2.2, 2.4, 8.4, (150, 150, 154), 0.5, MAT_BRICK, step=8.0)
        SE.tree(sc, x, 6.4, 0.8)
    # bus stop far left (shelter + sign)
    B(sc, -128, WY_, -8.0, -112, WY_ + 9.0, -7.6, (150, 196, 230), 0.95, MAT_GLASS, r=0.03)
    B(sc, -129, WY_ + 9.0, -9.0, -111, WY_ + 9.6, -3.0, (60, 64, 72), 0.7)
    sc.add("cyl", (0.18, 0.18, 11.0, 8), Mt(-108, WY_ + 5.5, 5.5), (70, 74, 80), 0.7)
    sc.add("cyl", (1.2, 1.2, 0.3, 20), Mt(-108, WY_ + 11.2, 5.5) @ Mx(90), (250, 200, 40), 0.7)


class StreetShot(DShot):
    set_name = "bank2"
    light = kit.L_DAY
    sky = kit.SKY_DAY
    shadow_center = (-20, 0, 0)

    def build_set(self, sc):
        SE.bank_street(sc)
        city_extras(sc)


NET_Y = SE.ROOM["h"] - 1.4
NET = dict(x0=-14.0, x1=14.0, z0=-13.0, z1=26.0, y=NET_Y, sag=2.6)


def net_y(x, z):
    u = (x - NET["x0"]) / (NET["x1"] - NET["x0"]); v = (z - NET["z0"]) / (NET["z1"] - NET["z0"])
    return NET["y"] - NET["sag"] * 16 * u * (1 - u) * v * (1 - v)


def kitchen(sc):
    SE.dining(sc)
    del sc.prims[-5:]                      # V2: drop EP001's plain plates / cups / jug (unreadable white blobs) ...
    kit.table_setting(sc)                   # ... and lay a real table: rimmed plates, fork + knife, mugs, jug, glass
    P_net(sc, NET["x0"], NET["x1"], NET["z0"], NET["z1"], NET["y"], NET["sag"])
    rng = np.random.default_rng(7)
    # what the family has "dropped" over time rests in the net
    for i in range(70):
        x, z = rng.uniform(-11, 11), rng.uniform(-10, 22)
        P_flake(sc, Mt(x, net_y(x, z) + 0.12, z) @ My(rng.uniform(0, 360)))
    items = [(lambda s, M: P_sock(s, M @ Mz(90), col=(120, 180, 230)), (-6, 8)), (lambda s, M: P_spoon(s, M), (3, 1)),
             (lambda s, M: s.add("sph", (), M @ Mt(0, 0.6, 0) @ Ms(0.75), (200, 40, 40), 0.8), (5, 12)),
             (lambda s, M: s.add("box", (2.2, 0.5, 3.0, 0.1), M @ Mt(0, 0.3, 0), (46, 120, 160), 0.6), (-3, 16)),
             (lambda s, M: P_mug(s, M, text=False), (8, 4)), (lambda s, M: P_sock(s, M @ Mz(90)), (-9, -4)),
             (lambda s, M: s.add("box", (1.4, 0.4, 0.9, 0.1), M @ Mt(0, 0.25, 0), (250, 200, 40), 0.7), (1, -6))]
    for fn, (x, z) in items:
        fn(sc, Mt(x, net_y(x, z), z) @ My(rng.uniform(0, 360)))


class KitchenShot(DShot):
    set_name = "kitchen3"
    light = kit.L_IN
    sky = kit.SKY_IN
    shadow_center = (0, 0, 0)

    def build_set(self, sc):
        kitchen(sc)

    def camera(self, t):                   # V2: almost no depth blur indoors - the table props must read
        c = super().camera(t)
        c.ap = 0.008
        return c


class YardShot(DShot):
    set_name = "yard"
    light = kit.L_DAY
    sky = kit.SKY_DAY
    shadow_center = (0, 0, 4)

    def build_set(self, sc):
        SE.yard(sc)


# ================================================================ S01 hook: the scoop leaves the cone
KIDX, KIDZ = -44.0, 2.0
T_POP = 1.0


def kid_pose(t):
    p = simple(t, [(0.0, "smile"), (T_POP + 0.12, "shock"), (2.3, "sad")], x=KIDX, y=WY, z=KIDZ, yaw=8)
    p["ra"] = key(t, [(0.0, 72), (0.5, 80), (0.8, 74), (T_POP + 0.3, 66), (2.6, 58)])
    p["rh"] = 0.0
    p["la"] = key(t, [(0.0, 0), (T_POP + 0.2, 0), (T_POP + 0.6, 40), (2.8, 30)])
    p["hy"] = key(t, [(0.0, 0), (T_POP + 0.3, 6), (3.0, 8)])
    p["hpitch"] = key(t, [(0.0, 4), (T_POP + 0.15, 0), (T_POP + 0.7, -24), (3.4, -30)])
    p["hold_r"] = hold_world(lambda sc, M, owner: P_cone(sc, M, owner, scoop=t < T_POP), 8, offset=(0, 0.55, 0.25))
    return p


def scoop_pos(t, cone_top):
    u = t - T_POP
    return np.asarray(cone_top) + np.array([0.25 * u, 0.9 + rise(u, 4.0, 7.0), -0.12 * u])


class S01(StreetShot):
    name, dur = "S01", 3.4

    def cast(self, t):
        return [(kit.KID, kid_pose(t))]

    def _cone_top(self):
        if not hasattr(self, "_ct"):
            self._ct = kit.hand_pos(kit.KID, dict(kid_pose(T_POP - 0.01)), "r") + np.array([0, 0.55 + 0.72, 0.25])
        return self._ct

    def props(self, sc, t):
        if t >= T_POP:
            P_scoop(sc, Mt(*scoop_pos(t, self._cone_top())) @ My(40 * (t - T_POP)), "scoop")

    def plan(self, t, parts):
        ex = None
        if t >= T_POP:
            s = scoop_pos(min(t, 2.0), self._cone_top())
            ex = s + np.array([[0, 1.2, 0], [0, -0.8, 0]])
        return fig_plan(parts, ["kid"], yaw=8, fill=0.66, tau=0.5, extra=ex, elev=4)


_S01 = S01()


# ================================================================ S02 hook: the sky is full of things
SKY_JUNK = [  # fn, base (x, y, z), drift speed, spin deg/s
    (lambda sc, M: P_sofa(sc, M), (-50, 34, -10), 1.2, 9), (lambda sc, M: P_cart(sc, M), (-36, 27, -4), 1.6, -14),
    (lambda sc, M: P_umbrella(sc, M, col=(250, 200, 40), r=2.6, handle=3.2), (-41, 44, -8), 1.0, 20),
    (lambda sc, M: P_sock(sc, M @ Ms(1.6)), (-47, 22, 0), 2.0, 40), (lambda sc, M: P_mug(sc, M @ Ms(1.5), text=False), (-38, 19, 0), 1.8, 30),
    (lambda sc, M: sc.add("box", (3.0, 0.7, 4.0, 0.1), M, (46, 120, 160), 0.6), (-46, 48, -12), 1.1, 12),
    (lambda sc, M: sc.add("sph", (), M @ Ms(1.2), (232, 72, 52), 0.85), (-34, 38, -2), 1.4, 0),
    (lambda sc, M: P_cart(sc, M @ Ms(0.8)), (-54, 54, -16), 0.9, 8)]


class S02(StreetShot):
    name, dur = "S02", 3.4
    T0 = 3.4

    def cast(self, t):
        return [(kit.KID, kid_pose(self.T0 + t))]

    def props(self, sc, t):
        T = self.T0 + t
        P_scoop(sc, Mt(*scoop_pos(T, _S01._cone_top())) @ My(40 * (T - T_POP)), "scoop")
        for fn, (x, y, z), v, spin in SKY_JUNK:
            fn(sc, Mt(x, y + v * T, z) @ My(spin * T) @ Mz(0.3 * spin * math.sin(T * 0.5)))

    def plan(self, t, parts):
        u = smooth(t / 2.6)
        tgt = (lerp(KIDX, -43.0, u), lerp(6.0, 50.0, u), lerp(KIDZ, -12.0, u))
        pos = (KIDX + 7.0, lerp(5.5, 2.5, u), KIDZ + 15.0)
        return fixed(pos, tgt, fov=lerp(44, 58, u))

    def frame(self, t):
        return caption_title(super().frame(t), "EVERYTHING|FALLS UP", t, 1.05, size=120, y=core.H * 0.16)


# ================================================================ S03 kitchen: cereal goes up into the net
TK3 = (0.0, 5.6)              # Tiko across the table, facing the camera (-z)
BOWL3 = (0.6, 2.4)
FLAKE_T = [0.8 + 0.08 * i for i in range(24)]


def cereal_tiko(t):
    g = TIKO_POUR
    p = stand(t, g, [(0.0, "neutral"), (1.7, "serious")], x=TK3[0], z=TK3[1], yaw=180)
    return p


TIKO_POUR = G.Gesture([
    (0.05, 0.40, "smooth", dict(ra=58, rbend=70, rsplay=24, rroll=-10, hpitch=8)),
    (1.65, 0.50, "smooth", dict(hpitch=-24, body_lean=G.FWD(-3))),
    (3.4, 0.6, "smooth", dict(ra=40, rbend=50, hpitch=-6)),
], t_end=6.0)


def box_tilt(t):
    return 115 * smooth((t - 0.55) / 0.45) * (1 - smooth((t - 3.5) / 0.5))


class S03(KitchenShot):
    name, dur = "S03", 5.1

    def cast(self, t):
        p = cereal_tiko(t)
        p["hold_r"] = hold_world(lambda sc, M, owner: P_cereal_box(sc, M @ Mz(-box_tilt(t)), owner), 180, offset=(0.0, 1.0, 0.0))
        return [(TIKO, p)]

    def mouth(self, t):
        h = np.asarray(self.info["tiko"][0]["hand_r"])
        a = math.radians(box_tilt(t))
        M = Mt(*h) @ My(180) @ Mt(0, 1.0, 0) @ Mz(-box_tilt(t))
        return (M @ np.array([0, 1.2, 0, 1.0]))[:3]

    def props(self, sc, t):
        P_bowl(sc, Mt(BOWL3[0], SE.TABLE["top"], BOWL3[1]), soup=(250, 246, 236))
        m = self.mouth(t)
        rng = np.random.default_rng(3)
        for i, t0 in enumerate(FLAKE_T):
            jx, jz = rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6)
            if t < t0:
                continue
            u = t - t0
            y = m[1] - 2.6 * u + rise(u, 13.0, 15.0)
            top = net_y(m[0] + jx * u, m[2] + jz * u) + 0.15
            y = min(y, top)
            P_flake(sc, Mt(m[0] + jx * min(u, 1.6), y, m[2] + jz * min(u, 1.6)) @ My(200 * u) @ Mx(90 * u))

    def plan(self, t, parts):
        u = smooth((t - 1.55) / 1.6)
        tgt = (lerp(0.6, 6.0, u), lerp(7.0, 21.0, u), lerp(TK3[1], 6.0, u))
        pos = (lerp(4.2, 3.0, u), lerp(10.2, 7.0, u), lerp(-6.4, -8.6, u))
        return fixed(pos, tgt, fov=lerp(48, 62, u))


# ================================================================ S04 Dad under the umbrella
DADX = SE.CHAIR_DAD[0] - 0.82
SOUP = (DADX + 4.1, SE.TABLE["top"], 0.0)
CANOPY_Y = 14.8
T_SPILL = 1.55


def dad_pose(t):
    p = simple(t, [(0.0, "neutral"), (T_SPILL + 0.4, "shock"), (2.45, "serious")], x=DADX, y=SE.SIT_BASE_Y, z=0.0, yaw=90, sit=True)
    cyc = [(0.0, 30), (0.6, 62), (0.9, 62), (1.3, 30), (T_SPILL, 50), (T_SPILL + 0.3, 58), (2.4, 58), (3.0, 30), (3.6, 30)]
    p["ra"] = key(t, cyc)
    p["la"] = 22.0
    p["hpitch"] = key(t, [(0.0, 6), (T_SPILL + 0.35, 4), (T_SPILL + 0.6, -26), (2.6, -26), (3.2, 2)])
    p["hold_r"] = hold_world(lambda sc, M, owner: P_spoon(sc, M), 90, offset=(0, 0.0, 0.0))
    return p


class S04(KitchenShot):
    name, dur = "S04", 4.1

    def cast(self, t):
        return [(DAD, dad_pose(t))]

    def props(self, sc, t):
        P_bowl(sc, Mt(*SOUP), soup=(224, 150, 60))
        grip = (DADX - 1.7, SE.SIT_BASE_Y + 3.6, -1.2)
        P_umbrella(sc, Mt(*grip) @ Mz(-6), col=(250, 200, 40), r=4.6, handle=CANOPY_Y - grip[1])
        h = np.asarray(self.info["dad"][0]["hand_r"])
        tip = h + np.array([1.4, 0.1, 0])
        if t >= T_SPILL:
            u = t - T_SPILL
            if u < 0.42:
                y = tip[1] + rise(u, 40.0, 30.0)
                y = min(y, CANOPY_Y - 1.75)
                sc.add("sph", (), Mt(tip[0] - 3.0 * u, y, tip[2] - 1.5 * u) @ Ms(0.26, 0.34, 0.26), (224, 150, 60), 0.8, owner="soup")
            sp = min(1.0, max(0.0, (u - 0.38) / 0.12))
            if sp > 0:                                     # splat on the underside of the canopy
                c = (tip[0] - 1.2, CANOPY_Y - 1.72, tip[2] - 0.6)
                sc.add("sph", (), Mt(*c) @ Ms(0.75 * sp, 0.07, 0.6 * sp), (224, 150, 60), 0.8, owner="soup", shadow=False)
        elif 0.5 < t < 1.3:
            sc.add("sph", (), Mt(*(tip + np.array([0, 0.1, 0]))) @ Ms(0.22, 0.08, 0.22), (224, 150, 60), 0.8, owner="soup")

    def plan(self, t, parts):
        u = smooth(t / self.dur)
        return fixed((lerp(9.0, 8.2, u), 9.6, lerp(6.4, 5.6, u)), (DADX + 0.8, 9.2, -0.3), fov=56)


# ================================================================ S05 people stay down, dogs too, socks don't
TK5 = (2.6, 4.2)
DOG5 = (-3.2, 5.0)
T_JUMP, T_LAND = 0.55, 1.35
T_SOCK = 4.6


def jump_y(t):
    if T_JUMP <= t <= T_LAND:
        u = (t - T_JUMP) / (T_LAND - T_JUMP)
        return 3.4 * 4 * u * (1 - u)
    return 0.0


TIKO_JUMP = G.Gesture([
    (0.25, 0.28, "smooth", dict(pelvis_y=-0.45, body_lean=G.FWD(8), ra=-20, la=-20, hpitch=6)),      # crouch, arms back
    (T_JUMP, 0.14, "snap", dict(pelvis_y=0.145, body_lean=G.FWD(-2), ra=150, la=150, rsplay=34, lsplay=34, hpitch=-8)),
    (T_LAND - 0.05, 0.16, "snap", dict(pelvis_y=-0.38, ra=30, la=30, body_lean=G.FWD(6), hpitch=4)),  # landing absorbs
    (T_LAND + 0.3, 0.4, "smooth", dict(pelvis_y=0.145, ra=0, la=0, body_lean=0, hpitch=0, rsplay=20, lsplay=20)),
    (2.9, 0.4, "smooth", dict(la=62, lbend=70, lsplay=26, lroll=-12)),                                 # shows the sock
    (T_SOCK - 0.25, 0.18, "smooth", dict(la=70, lbend=40, lh=-30)),
    (T_SOCK, 0.12, "snap", dict(lh=40, la=74)),                                                         # grip opens
    (T_SOCK + 0.5, 0.5, "smooth", dict(hpitch=-28, la=30, lbend=30, lh=0, body_lean=G.FWD(-3))),
    (7.2, 0.6, "smooth", dict(hpitch=-6, la=0)),
], t_end=9.0)


def sock_pos(t, hand):
    if t < T_SOCK:
        return np.asarray(hand) + np.array([0, -0.6, 0.5])
    u = t - T_SOCK
    p = np.asarray(hand) + np.array([0, -0.6, 0.5]) + np.array([0.3 * math.sin(u * 2.4), rise(u, 3.0, 5.5), -0.2 * u])
    p[1] = min(p[1], net_y(p[0], p[2]) + 0.4)
    return p


class S05(KitchenShot):
    name, dur = "S05", 8.2

    def cast(self, t):
        p = stand(t, TIKO_JUMP, [(0.0, "grin"), (T_LAND + 0.3, "smile"), (T_SOCK + 0.3, "confused"), (6.4, "serious")],
                  x=TK5[0], z=TK5[1], yaw=0)
        p["y"] = jump_y(t)
        return [(TIKO, p)]

    def props(self, sc, t):
        jump_t = max(0.0, t - T_JUMP)
        P_dog(sc, Mt(DOG5[0], 0.0, DOG5[1]) @ My(10), tail=25 * math.sin(t * 9), head_yaw=key(t, [(0, 0), (0.6, 25), (1.4, 10), (T_SOCK, 0), (T_SOCK + 0.6, 15)]))
        hand = self.info["tiko"][0]["hand_l"]
        if t >= 2.9 or t >= T_SOCK:
            if t < 2.9 + 0.35 and t < T_SOCK:
                pass
            P_sock(sc, Mt(*sock_pos(t, hand)) @ My(30 + 90 * max(0, t - T_SOCK)) @ Mz(25 * math.sin(3 * max(0, t - T_SOCK))) @ Ms(1.7), "sock",
                   col=(250, 250, 250))

    def plan(self, t, parts):
        k = smooth((t - (T_SOCK + 0.5)) / 2.0) * (1 - smooth((t - 7.3) / 0.8))
        tgt = (lerp(0.6, 2.4, k), lerp(5.4, 15.5, k), lerp(4.6, 4.0, k))
        pos = (0.4, lerp(6.6, 4.8, k), 25.4)
        return fixed(pos, tgt, fov=lerp(48, 56, k))


# ================================================================ S06 rain goes up, out of the puddles
class RainShot(StreetShot):
    set_name = "bank_rain2"
    light = kit.L_RAIN
    sky = kit.SKY_RAIN

    def build_set(self, sc):
        SE.bank_street(sc)
        city_extras(sc)
        rng = np.random.default_rng(11)
        for (x, z, r) in PUDDLES:
            sc.add("cyl", (r, r, 0.06, 26), Mt(x, WY + 0.02, z) @ Ms(1, 1, 0.6 + 0.4 * rng.random()), (70, 90, 120), 1.0, layer=0, mat=MAT_GLASS)

    def rain(self, sc, t, cups=(), n=260, area=(22, 62, -6, 7)):
        rng = np.random.default_rng(5)
        x0, x1, z0, z1 = area
        for i in range(n):
            x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
            ph, sp = rng.random(), rng.uniform(16, 24)
            y = WY + ((t * sp / 26.0 + ph) % 1.0) * 26.0
            stop = None
            for (cx, cy, cz, cr) in cups:
                if (x - cx) ** 2 + (z - cz) ** 2 < cr * cr:
                    stop = cy
            if stop is not None and y > stop:
                continue
            sc.add("cyl", (0.04, 0.04, 1.3, 5), Mt(x, y, z), (214, 226, 240), 0.9, owner="rain", shadow=False, mat=MAT_GLASS)
        for (x, z, r) in PUDDLES:                                       # little jets where the drops leave the puddles
            for k in range(4):
                a = rng.uniform(0, 6.28); rr = rng.uniform(0, r * 0.8)
                h = 0.3 + 0.25 * math.sin(t * 17 + k * 2.1 + x)
                sc.add("sph", (), Mt(x + rr * math.cos(a), WY + h, z + rr * math.sin(a) * 0.7) @ Ms(0.09, 0.2, 0.09), (220, 232, 244), 0.9,
                       owner="rain", shadow=False, mat=MAT_GLASS)


PUDDLES = [(47, -2.0, 2.6), (54.5, -3.0, 2.2), (61, 4.4, 2.4), (66, -1.0, 2.4), (43, -4.5, 1.8), (58, 5.6, 1.6), (50, 5.0, 1.4)]
STOP = [(49.5, 1.6, -8), (56.0, 2.0, 0), (62.5, 1.4, 10)]


def cup_pose(fig, x, z, yaw, t, faces, seed=0):
    p = simple(t + seed, faces, x=x, y=WY, z=z, yaw=yaw)
    p["ra"] = 12.0
    p["rsplay"] = 26.0
    return p


class S06A(RainShot):
    name, dur = "S06A", 4.8

    def cast(self, t):
        return [(kit.PASSER1, cup_pose(kit.PASSER1, 49.5, 1.6, -8, t, [(0, "serious")], 0.3)),
                (TIKO, cup_pose(TIKO, 56.0, 2.0, 0, t, [(0, "neutral"), (3.2, "serious")])),
                (kit.PASSER2, cup_pose(kit.PASSER2, 62.5, 1.4, 10, t, [(0, "smile")], 0.7))]

    def props(self, sc, t):
        cups = []
        for name, col in (("extra11", (214, 48, 60)), ("tiko", (40, 120, 214)), ("extra14", (250, 200, 40))):
            out, p = self.info[name]
            feet = (p["x"], WY, p["z"])
            P_cup_umbrella(sc, feet, out["hand_r"], col=col)
            cups.append((p["x"], WY + 1.8, p["z"], 2.2))
        self.rain(sc, t, cups, area=(38, 72, -7, 8))

    def plan(self, t, parts):
        return fig_plan(parts, ["extra11", "tiko", "extra14"], yaw=0, az=12, elev=8, fill=0.6, tau=0.8,
                        fit_width=17.0, fov=40)


class S06B(RainShot):
    name, dur = "S06B", 3.0

    def cast(self, t):
        p = cup_pose(TIKO, 56.0, 2.0, 0, t + 4.8, [(0, "serious"), (0.4, "confused"), (1.6, "angry")])
        p["blink"] = 1.0 if (0.5 < t < 0.62 or 1.25 < t < 1.35 or 2.1 < t < 2.2) else 0.0
        p["hpitch"] = key(t, [(0, 0), (0.5, 8), (2.0, 10)])
        return [(TIKO, p)]

    def props(self, sc, t):
        out, p = self.info["tiko"]
        P_cup_umbrella(sc, (p["x"], WY, p["z"]), out["hand_r"], col=(40, 120, 214))
        self.rain(sc, t + 4.8, [(p["x"], WY + 1.8, p["z"], 2.2)], n=200, area=(49, 63, -3, 8))
        rng = np.random.default_rng(9)                                  # drops hitting him from below: chin / nose
        for i in range(10):
            ph = (t * 1.7 + i / 10) % 1.0
            x = p["x"] + rng.uniform(-1.2, 1.2); z = p["z"] + 1.5 + rng.uniform(0, 0.5)
            y = WY + 2.5 + ph * 7.5
            sc.add("cyl", (0.05, 0.05, 0.9, 5), Mt(x, y, z), (220, 232, 244), 0.9, owner="rain", shadow=False, mat=MAT_GLASS)
        for k in range(3):
            u = (t * 2.2 + k / 3) % 1.0
            sc.add("sph", (), Mt(p["x"] + (k - 1) * 0.5, 7.6 + 0.6 * u, p["z"] + 1.25) @ Ms(0.12 * (1 - u) + 0.04), (226, 238, 250), 1.0,
                   owner="rain", shadow=False, mat=MAT_GLASS)

    def plan(self, t, parts):
        return fig_plan(parts, ["tiko"], yaw=0, az=-14, elev=-6, fill=0.74, tau=0.6)


# ================================================================ S07 balloons sink: kids walk them like dogs (V2: real leashes)
K7A = core.Walker([(14, -2.0), (-20, -2.0)], t0=0.0, speed=4.2, y=WY, short=True)     # V2: in front of the bank - no street
K7B = core.Walker([(19.5, 1.8), (-14.5, 1.8)], t0=0.2, speed=4.2, y=WY, short=True)      # furniture between camera and kids
SNIFF = (3.4, 4.6)                       # balloon B stops to "sniff" the lamp post, then trots to catch up


def balloon_lead(walker, t, ahead=6.0, r=1.6, side=-0.9, seed=0.0, lag=False):
    """Balloon trotting ahead on its leash like a small dog: bouncy hops with squash, nosing left/right."""
    x, z, yaw = walker.at(walker.dist(t))
    a = ahead
    if lag:                                                     # sniffing: falls back to the kid's side, then catches up
        k = smooth((t - SNIFF[0]) / 0.35) * (1 - smooth((t - SNIFF[1]) / 0.6))
        a = ahead - 4.6 * k
    ph = t * 6.2 + seed
    hop = abs(math.sin(ph))
    squash = 1.0 - 0.16 * max(0.0, 1 - hop / 0.25)            # flattens a little when it touches down
    sy = r * 1.12 * squash
    c = np.array([x - a, WY + 1.07 * sy + 0.55 + 1.0 * hop, z + side + 0.35 * math.sin(t * 1.7 + seed)])
    return c, r, squash


class S07(StreetShot):
    name, dur = "S07", 6.3

    def cast(self, t):
        out = []
        for fig, w, face, sd, lag in ((kit.KID2, K7A, "laugh", 0.0, False), (kit.KID3, K7B, "smile", 1.3, True)):
            p = w.pose(t, face=face)
            tug = abs(math.sin(t * 6.2 + sd))
            p["la"] = 46.0 + 8.0 * tug                          # leash hand (camera side) out front, jerked by every hop
            if lag:
                k = smooth((t - SNIFF[0]) / 0.35) * (1 - smooth((t - SNIFF[1]) / 0.6))
                p["la"] -= 24 * k                               # balloon falls back: arm pulled down/back
                p["hy"] = p.get("hy", 0.0) + 40 * k             # looks back at it
                p["face"] = "confused" if k > 0.5 else face
            p["lh"] = 0.0
            p["hpitch"] = 10.0
            out.append((fig, p))
        return out

    def props(self, sc, t):
        for name, w, col, lc, sd, lag, side in (("kid2", K7A, (232, 52, 64), (40, 90, 200), 0.0, False, 1.6),
                                                ("kid3", K7B, (60, 140, 230), (232, 60, 70), 1.3, True, 1.6)):
            c, r, sq = balloon_lead(w, t, side=side, seed=sd, lag=lag)
            M = Mt(*c) @ Mz(12 * math.sin(t * 6.2 + sd)) @ Mx(6 * math.sin(t * 3.1 + sd))
            neck = P_balloon(sc, M, col=col, r=r, squash=sq)
            kit.P_leash(sc, self.info[name][0]["hand_l"], neck, col=lc, sag=0.25)

    def plan(self, t, parts):
        ex = np.vstack([balloon_lead(K7A, t, side=1.6)[0], balloon_lead(K7B, t, side=1.6, seed=1.3, lag=True)[0]])
        ex = np.vstack([ex + np.array([0, 2.0, 0]), ex - np.array([0, 2.2, 0])])
        return fig_plan(parts, ["kid2", "kid3"], yaw=-90, az=48, elev=6, fill=0.78, tau=0.5, extra=ex, fov=40)


# ================================================================ S08 outside: no net
class S08A(YardShot):
    name, dur = "S08A", 3.9

    def props(self, sc, t):
        T = 6.0 + t
        P_sofa(sc, Mt(-5, 20 + 1.4 * T, -4) @ My(14 * T) @ Mx(8 * math.sin(T * 0.4)))
        P_cart(sc, Mt(6, 15 + 1.8 * T, 0) @ My(-22 * T) @ Mz(18))
        P_sock(sc, Mt(1, 14 + 2.5 * T, 4) @ Ms(1.6) @ Mz(40 * T))
        sc.add("box", (2.6, 0.6, 3.6, 0.1), Mt(-2, 30 + 1.1 * T, -8) @ My(30 * T) @ Mx(20), (214, 48, 60), 0.6)

    def plan(self, t, parts):
        u = smooth(t / self.dur)
        return fixed((lerp(-2, 1, u), 3.0, 16.0), (lerp(-1, 1, u), lerp(32, 38, u), -2.0), fov=60)


FISHX, FISHZ, LADDER_H = -40.0, 4.0, 7.2
LINE_END = (-34.0, 140.0, -30.0)


def fisher_pose(t):
    p = simple(t, [(0, "determined"), (2.2, "smug")], x=FISHX, y=LADDER_H, z=FISHZ, yaw=20)
    p["ra"] = 150 + 4 * math.sin(t * 3)
    p["rsplay"] = 8.0
    p["la"] = 70 + 18 * math.sin(t * 7)                 # reeling
    p["hpitch"] = -20
    return p


class S08B(YardShot):
    name, dur = "S08B", 3.9

    def cast(self, t):
        p = fisher_pose(t)
        p["hold_r"] = hold_world(lambda sc, M, owner: P_skyrod(sc, M @ Mz(-6) @ Mt(0, -0.8, 0), owner, line_to=LINE_END, length=8.0),
                                 20)
        return [(kit.FISHER, p)]

    def build_set(self, sc):
        SE.yard(sc)

    def props(self, sc, t):
        for s in (-1, 1):                                       # stepladder (A-frame)
            P_ladder(sc, Mt(FISHX, 0, FISHZ + s * 1.6) @ Mx(s * 12), h=LADDER_H / math.cos(math.radians(12)))
        sc.add("box", (2.4, 0.3, 1.4, 0.06), Mt(FISHX, LADDER_H - 0.15, FISHZ), (176, 124, 78), 0.5)

    def plan(self, t, parts):
        u = smooth(t / self.dur)
        return fixed((FISHX + lerp(9, 7.5, u), 2.4, FISHZ + lerp(17, 15, u)), (FISHX, lerp(9.5, 11.5, u), FISHZ), fov=56)


SHOTS = [S01(), S02(), S03(), S04(), S05(), S06A(), S06B(), S07(), S08A(), S08B()]
