"""EP009 V6 act 1 - street: hook, the rule, the sister, Tiko's zero (0.00-17.18 s of the episode).

H1  0.00-2.62  "In this BIZARRE world,"            Tiko on the busy sidewalk, signature M on BIZARRE, slow orbit
H2  2.62-4.62  "everyone has a price tag."         crane up and back: a tag over every head, they bump on "price tag"
R1  4.62-6.76  "Pay it, and they obey you until midnight."  a lady slaps cash on a jock's tag -> SOLD, he snaps to attention
                and lifts her shopping; "until midnight" sticker
S1  6.76-9.05  "My sister sold herself for a juice box."    she trades her tag for a juice box, SOLD, first sip
S2  9.05-11.45 "Her owner said, 'Never put my backpack down.'"  the kid's giant backpack lands on her (bubble = the order)
S3 11.45-15.84 "Then he changed his mind. Orders can't be undone. He had to say 'you're free.'"
                he tugs to get it back, she cannot let go (tug of war, she is dragged), he gives up: "You're free!" -> the bag
                drops, FREE stamp, she sips on (visual punchline: she kept the juice)
Z1 15.84-17.18 "Mine says zero."                    Tiko close, comedic punch-in on his $0 tag, deadpan"""
import math

import numpy as np

import cast_ext
import life2
import signature
import kit
import w9
from v6base import *   # noqa: F401,F403
from v6base import WY, TIKO, SISTER, OWNER, LADY, Mt, My, Ms, Mx, ss, lerp

JOCK = w9.named(cast_ext.CAST["jock"], "jock")
CROWD = [w9.named(cast_ext.CAST[k], "c" + k) for k in ("nerd", "cheer", "postman", "hippie", "painter", "goth")]
CROWD_TAGS = ["$12", "$350", "$75", "$8", "$1,200", "$40"]
TK = (2.0, 2.0)                       # Tiko's mark on the sidewalk


FACADE_Z = -9.0           # front-most solid of the street facades (door frames / pillars), measured by `bw.py continuity`
LANE_CLEAR = 2.2          # body + swinging hands + carried bag stay this far in front of it


def crowd(t, n=6, z0=-7.0, speed=3.6, seed=0, avoid=()):
    """Passers-by: one walking direction and one speed for all, so nobody ever walks through anybody.
    Arms reach ~2.7 sideways, so the back lane keeps 3 units off the facade; x spacing 10 > body length."""
    out = []
    for k in range(n):
        zz = FACADE_Z + 3.4 + 1.6 * (k % 3)          # -5.6 / -4.0 / -2.4 (door pillars stick out to -8.9)
        x0 = -34.0 + 10.0 * k + seed
        path = [(x0, zz), (x0 + 70.0, zz)]
        if avoid:                                     # 20.12.: around people standing on the pavement
            path = kit.route(path[0], path[1], [(ax - 2.9, az - 2.9, ax + 2.9, az + 30.0) for ax, az in avoid], margin=1.2)   # body half-width + depth; open toward the camera, so passers go BEHIND people, never in front
        out.append((CROWD[k], walk(CROWD[k], t + 0.37 * k, path, speed)))
    return out


def crowd_tags(img, cam_, info, t, bump=0.0):
    I = info.get("info", info)
    for k, f in enumerate(CROWD):
        if f.name in I:
            img, _ = w9.price_tag(img, cam_, head_world(info, f.name), CROWD_TAGS[k], size=48, lift=2.2, t=t, scale=1 + bump)
    return img


class Street(w9.Street9):
    T0 = 0.0
    film = dict(focus="tiko")

    def camera(self, t):
        return cam_at(self.CAM, t)


# ---------------------------------------------------------------- H1
class H1(Street):
    name, dur, T0 = "H1", 2.62, 0.0
    T_SIG = MASTER["bizarre"][0] - 0.05
    CAM = cam(("SLOW_ORBIT", 0.0, 2.62, (TK[0], WY + 6.6, TK[1]), dict(dist=24.0, fov=36, azim=-30.0, elev=6.0, rate=-4.0, side=0.3)))
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, (-8.0, WY + 11.0, -6.0)), (1.1, (9.0, WY + 11.0, -7.0), 0.5),
                                                (2.1, (TK[0], WY + 8.0, 30.0), 0.4)])})
    acting = dict(tiko=dict(moves=[(0.0, "pose", dict(seq=((0.0, "peer", 0.6), (1.1, "peer_r", 0.5), (2.0, "puzzled", 0.5))))],
                            faces=[(0.0, "_hope"), (0.9, ("_wide", 0.7), 0.2), (1.9, "_flat", 0.3)]))

    def cast(self, t):
        return [(TIKO, kid(TIKO, t, [(0.0, "neutral")], TK[0], TK[1], 10.0))] + crowd(t, avoid=[TK])

    def overlays(self, img, t, info):
        c = info["cam"]
        img = crowd_tags(img, c, info, t)
        img = tags(img, c, info, [("tiko", "$0", 0.0, 56)], t)
        (fx, fy), _ = c.world_to_screen(np.array((TK[0], WY + 7.8, TK[1])))
        return signature.apply(img, t - self.T_SIG, "M", (fx, fy))


# ---------------------------------------------------------------- H2
class H2(Street):
    name, dur, T0 = "H2", 2.00, 2.62
    CAM = cam(("DRAMATIC_REVEAL", 0.0, 2.0, (TK[0], WY + 6.0, TK[1] - 5.0),
               dict(dist=40.0, fov=42, azim=-14.0, elev=12.0, rate=6.0, move=1.0, rise=4.0, pull=0.0)))
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, (-6.0, WY + 11.0, -8.0)), (0.9, (8.0, WY + 11.0, -9.0), 0.5)])})
    acting = dict(tiko=dict(faces=[(0.0, "_flat")]))
    EXTRA = [w9.named(f, "x" + str(i)) for i, f in enumerate((w9.PASSER, w9.LADY, w9.GRAN2, cast_ext.CAST["chef"]))]
    EXTRA_TAGS = ["$90", "$2,500", "$15", "$300"]
    EXTRA_POS = [(-14.0, 6.0, 40.0), (16.0, 5.0, -50.0), (-22.0, -2.0, 70.0), (22.0, -1.0, -80.0)]

    def cast(self, t):
        out = [(TIKO, kid(TIKO, t, [(0.0, "neutral")], TK[0], TK[1], 10.0))] + crowd(t + self.T0, avoid=[TK] + [(x, z) for x, z, _ in self.EXTRA_POS])
        for f, (x, z, y) in zip(self.EXTRA, self.EXTRA_POS):
            out.append((f, adult(f, t, [(0.0, "neutral")], x, z, y)))
        return out

    def overlays(self, img, t, info):
        c = info["cam"]
        t_pt = word_t("price", self.T0)
        bump = 0.22 * math.exp(-((t - t_pt - 0.1) / 0.12) ** 2)
        img = crowd_tags(img, c, info, t, bump)
        for k, f in enumerate(self.EXTRA):
            if f.name in info.get("info", info):
                img, _ = w9.price_tag(img, c, head_world(info, f.name), self.EXTRA_TAGS[k], size=48, lift=2.2, t=t,
                                      scale=1 + bump)
        return tags(img, c, info, [("tiko", "$0", 0.0, 52)], t)


# ---------------------------------------------------------------- R1
class R1(Street):
    name, dur, T0 = "R1", 2.14, 4.62
    JK, LD = (-3.0, -1.0), (4.5, 0.5)
    CAM = cam(("STATIC", 0.0, 0.62, (0.6, WY + 7.0, -0.3), dict(dist=34.0, fov=36, azim=8.0, elev=6.0)),
              ("COMEDIC_PUNCH_IN", 0.62, 2.14, (-3.0, WY + 9.0, -1.0), dict(dist=30.0, fov=36, azim=-6.0, elev=6.0, snap_at=0.0,
                                                                            snap=0.12, zoom=0.92)))

    @property
    def t_pay(self):
        return word_t("Pay", self.T0) + 0.05

    @property
    def t_obey(self):
        return word_t("obey", self.T0)

    @property
    def acting(self):
        tp, to = self.t_pay, self.t_obey
        return dict(
            lady=dict(moves=[pose_seq((tp - 0.35, dict(ra=40.0, rbend=60.0, body_lean=-3.0, twist=-6.0)),
                                      (tp, dict(ra=70.0, rbend=30.0, body_lean=-5.0, twist=-8.0)),
                                      (tp + 0.35, dict(ra=20.0, rbend=40.0, body_lean=-1.0), 0.4),
                                      (to + 0.2, "chest_out", 0.6))],
                      faces=[(0.0, "smug"), (to, "_proud", 0.3)]),
            jock=dict(moves=[(tp + 0.05, "startle", dict(amp=0.8)),
                             pose_seq((to - 0.15, dict(body_lean=6.0, hpitch=-4.0, pelvis_y=0.05)),
                                      (to + 0.1, dict(body_lean=4.5, hpitch=-3.0, ra=-4.0, la=-4.0), 0.5), t0=0.0)],
                      faces=[(0.0, "neutral"), (tp + 0.05, ("_wide", 0.9), 0.15), (to, "_flat", 0.2)]))

    life2 = dict(look={"lady": "jock", "jock": life2.gaze_keys([(0.0, "lady"), (1.0, (0.0, WY + 9.0, 30.0), 0.3)])})

    def cast(self, t):
        jy = yaw_to(*self.JK, *self.LD)
        lady = adult(LADY, t, [(0.0, "neutral")], self.LD[0], self.LD[1], yaw_to(*self.LD, *self.JK))
        jock = adult(JOCK, t, [(0.0, "neutral")], self.JK[0], self.JK[1], jy)
        if t > self.t_obey + 0.3:                                   # he lifts her bags (obeys)
            jock["hold_r"] = kit.hold_world(P_bags, jy, (0, -0.6, 0.6))
            jock["ra"], jock["rbend"] = 30.0, 70.0
        else:
            lady["hold_l"] = kit.hold_world(P_bags, 0.0, (0, -0.6, 0.0))
        lady["hold_r"] = kit.hold_world(w9.P_cash, 0.0, (0, 0.0, 0.0), n=3) if t < self.t_pay + 0.1 else None
        return [(LADY, lady), (JOCK, jock)] + crowd(t + self.T0, n=3, z0=-12.0, avoid=[(lady["x"], lady["z"]), (jock["x"], jock["z"])])

    def overlays(self, img, t, info):
        c = info["cam"]
        sold = max(0.0, t - self.t_pay)
        img = tags(img, c, info, [("jock", "$15", sold, 54), ("lady", "$600", 0.0, 46)], t)
        img = crowd_tags(img, c, info, t)
        tm = word_t("midnight", self.T0) - 0.25
        return label(img, c, (self.LD[0] + 2.0, WY + 10.0, self.LD[1]), "until 12:00 AM", 46, (255, 255, 255), (60, 40, 30),
                     popk(t, tm), -6)


def P_bags(sc, M_, owner="bags"):
    for k, (dx, col) in enumerate(((-0.6, (230, 80, 90)), (0.6, (80, 150, 230)))):
        sc.add("box", (1.3, 1.8, 0.8, 0.2), M_ @ Mt(dx, -0.9, 0), col, 0.5, owner=owner)
        sc.add("cyl", (0.08, 0.08, 0.9, 6), M_ @ Mt(dx, 0.2, 0) @ Mx(90), (40, 40, 40), 0.4, owner=owner)


# ---------------------------------------------------------------- the sister
SIS, OWN = (-1.5, 0.5), (3.6, -0.6)


class Sister(Street):
    film = dict(focus="sister")

    def sis_base(self, t, **kw):
        return kid(SISTER, t, [(0.0, "neutral")], SIS[0], SIS[1], yaw_to(*SIS, *OWN) - 25.0, **kw)

    def own_base(self, t, **kw):
        return kid(OWNER, t, [(0.0, "neutral")], OWN[0], OWN[1], yaw_to(*OWN, *SIS) + 20.0, **kw)


class S1(Sister):
    name, dur, T0 = "S1", 2.29, 6.76
    CAM = cam(("SLOW_ORBIT", 0.0, 2.29, (1.0, WY + 6.4, 0.0), dict(dist=26.0, fov=36, azim=10.0, elev=6.0, rate=3.0, side=0.2)))

    @property
    def t_sold(self):
        return word_t("sold", self.T0)

    @property
    def t_juice(self):
        return word_t("juice", self.T0)

    @property
    def acting(self):
        ts, tj = self.t_sold, self.t_juice
        return dict(
            sister=dict(moves=[pose_seq((0.0, "tell_set", 0.3), (ts - 0.1, "greedy", 0.2), (tj, dict(ra=30.0, rbend=95.0,
                        body_lean=2.0, hpitch=-3.0, hroll=-6.0), 0.6))],
                        faces=[(0.0, "_eager"), (tj + 0.25, "_beam", 0.25)]),
            owner=dict(moves=[pose_seq((0.0, dict(ra=50.0, rbend=60.0, body_lean=-2.0), 0.5), (ts + 0.2, "chest_out", 0.5))],
                       faces=[(0.0, "smug"), (ts + 0.2, "_proud", 0.2)]))

    life2 = dict(look={"sister": "owner", "owner": "sister"})

    def handovers(self):                                  # 20.12.: the juice box goes hand to hand
        return [(self.t_sold + 0.15, ("owner", "r"), ("sister", "r"))]

    def cast(self, t):
        ps, po = self.sis_base(t), self.own_base(t)
        if t < self.t_sold + 0.15:
            po["hold_r"] = kit.hold_world(w9.P_juicebox, 0.0, (0, 0.4, 0.2))
        else:
            ps["hold_r"] = kit.hold_world(w9.P_juicebox, 0.0, (0, 0.4, 0.2))
        return [(SISTER, ps), (OWNER, po)] + crowd(t + self.T0, n=3, z0=-12.0, avoid=[(ps["x"], ps["z"]), (po["x"], po["z"])])

    def overlays(self, img, t, info):
        c = info["cam"]
        return tags(img, c, info, [("sister", "$1", max(0.0, t - self.t_sold), 56), ("owner", "$30", 0.0, 44)], t)


class S2(Sister):
    continuity_ok = {("bag", "POP-IN"), ("bag", "TELEPORT"), ("bag_strap", "POP-IN")}     # it drops in from above the frame (the gag)
    name, dur, T0 = "S2", 2.40, 9.05
    CAM = cam(("STATIC", 0.0, 1.0, (1.0, WY + 6.6, 0.0), dict(dist=28.0, fov=36, azim=44.0, elev=7.0)),
              ("COMEDIC_PUNCH_IN", 1.0, 2.40, (SIS[0], WY + 6.0, SIS[1]), dict(dist=22.0, fov=36, azim=50.0, elev=10.0,
                                                                             snap_at=0.0, snap=0.12, zoom=0.85)))
    T_DROP = 1.05                                                    # the bag lands on her ("backpack")

    acting = dict(
        sister=dict(moves=[(T_DROP, "take", dict(amp=0.6)), pose_seq((T_DROP + 0.25, dict(body_lean=-7.0, hpitch=4.0, pelvis_y=-0.12,
                    ra=30.0, la=30.0, rbend=100.0, lbend=100.0), 0.9))],
                    faces=[(0.0, "_beam"), (T_DROP, ("_wide", 0.9), 0.12), (T_DROP + 0.4, "_strain", 0.3)]),
        owner=dict(moves=[(0.1, "talk_open", dict(hand="r", dur=1.0)), pose_seq((T_DROP + 0.2, "chest_out", 0.8))],
                   faces=[(0.0, "smug")]))
    life2 = dict(look={"sister": life2.gaze_keys([(0.0, "owner"), (1.0, (SIS[0], WY + 14.0, SIS[1] - 2.0), 0.15)]),
                       "owner": "sister"})

    def cast(self, t):
        ps, po = self.sis_base(t), self.own_base(t)
        ps["hold_r"] = kit.hold_world(w9.P_juicebox, 0.0, (0, 0.4, 0.2))
        return [(SISTER, ps), (OWNER, po)]

    def props(self, sc, t):
        bag_on_back(sc, self.info, "sister", t, self.T_DROP)

    def overlays(self, img, t, info):
        c = info["cam"]
        img = tags(img, c, info, [("sister", "$1", 1.0, 52)], t)
        if t < 1.25:
            img = label(img, c, (OWN[0] + 1.0, WY + 11.0, OWN[1]), "Never put my\nbackpack down!", 44, (40, 40, 40),
                        (250, 250, 250), popk(t, 0.15))
        return img


def bag_on_back(sc, info, who, t, t_drop, scale=1.25, gone=None):
    """The kid's giant backpack: falls onto her back at t_drop (squash), stays there."""
    u = t - t_drop
    if u < -0.35 or (gone is not None and t > gone):
        return
    fall = 30.0 * (max(0.0, -u) / 0.35) ** 2                # dropped from far above the frame (comic gravity)
    sq = 1.0 - 0.18 * math.exp(-max(0.0, u) * 9) * math.sin(max(0.0, u) * 30)
    h = 4.2 * scale * sq                                   # measured mount: front face on her back AND behind her hair
    M_ = kit.back_mount(sc, who, info[who][0]["Tm"], 1.9 * scale, -1.4, -1.4 + h)   # 21.12.: lower (bottom at the hips), smaller
    w9.P_backpack(sc, M_ @ Mt(0, fall, 0) @ My(180) @ Ms(scale, scale * sq, scale), owner="bag", col=(40, 120, 220))
    if fall == 0.0:                                         # shoulder straps: bag face -> over the shoulder -> chest
        Tm = info[who][0]["Tm"]
        zb = (np.linalg.inv(Tm) @ M_[:, 3])[2] + 0.95 * scale  # bag front face in torso coords
        for sx in (-1.0, 1.0):                               # 21.12.: on the shoulders (torso origin is mid-torso)
            sc.add("box", (0.42, 0.22, -zb + 0.95, 0.08), Tm @ Mt(sx, 1.66, 0.5 * (zb + 0.95)), (30, 90, 170), 0.5, owner="bag_strap")
            sc.add("box", (0.42, 1.5, 0.16, 0.06), Tm @ Mt(sx, 0.9, 1.0), (30, 90, 170), 0.5, owner="bag_strap")


class S3(Sister):
    continuity_ok = {("bag_strap", "POP-OUT")}                        # the straps snap open as she is set FREE
    name, dur, T0 = "S3", 4.39, 11.45
    CAM = cam(("SLOW_ORBIT", 0.0, 2.67, (1.0, WY + 6.0, 0.0), dict(dist=28.0, fov=36, azim=-28.0, elev=6.0, rate=-3.0)),
              ("COMEDIC_PUNCH_IN", 2.67, 4.39, (0.4, WY + 7.0, 0.0), dict(dist=26.0, fov=36, azim=-8.0, elev=6.0, snap_at=0.0,
                                                                          snap=0.1, zoom=0.86)))

    @property
    def t_free(self):
        return word_t("free", self.T0) + 0.1

    def tug(self, t):
        """0..1 tug strength (he pulls on 'changed' ... until he gives up)."""
        return ss(0.3, 0.7, t) * (1 - ss(self.t_free - 0.9, self.t_free - 0.5, t))

    @property
    def acting(self):
        tf = self.t_free
        return dict(
            sister=dict(moves=[pose_seq((0.0, dict(body_lean=-7.0, hpitch=4.0, pelvis_y=-0.12), 0.3),
                                        (0.9, dict(body_lean=-2.0, twist=-14.0, hroll=6.0, pelvis_y=-0.06), 0.4),
                                        (1.8, dict(body_lean=-3.0, twist=12.0, hroll=-6.0, pelvis_y=-0.06), 0.3),
                                        (tf, "chest_out", 0.2), (tf + 0.5, dict(ra=30.0, rbend=95.0, hroll=-5.0), 0.8))],
                        faces=[(0.0, "_strain"), (tf, "_wide", 0.15), (tf + 0.45, "_beam", 0.25)]),
            owner=dict(moves=[pose_seq((0.3, dict(body_lean=9.0, hpitch=-3.0, pelvis_y=-0.08), 0.7),
                                       (1.6, dict(body_lean=11.0, hpitch=-6.0, pelvis_y=-0.1), 0.6),
                                       (tf - 0.7, "sigh", 0.2), (tf - 0.35, dict(ra=40.0, la=40.0, rbend=30.0, lbend=30.0,
                                       rsplay=30.0, lsplay=30.0, body_lean=-2.0), 0.5))],
                       faces=[(0.0, "neutral"), (0.4, "_strain", 0.2), (tf - 0.7, "_flat", 0.3)]))

    life2 = dict(look={"sister": "owner", "owner": "sister"})

    def cast(self, t):
        g = self.tug(t)
        drag = 1.6 * g * (0.6 + 0.4 * math.sin(t * 7.0))           # she is pulled toward him in jerks
        ps = kid(SISTER, t, [(0.0, "neutral")], SIS[0] + drag, SIS[1], yaw_to(*SIS, *OWN) - 25.0 * (1 - g))
        po = kid(OWNER, t, [(0.0, "neutral")], OWN[0] + 1.2 * g, OWN[1], yaw_to(*OWN, *SIS))
        ps["hold_r"] = kit.hold_world(w9.P_juicebox, 0.0, (0, 0.4, 0.2))
        if g > 0.1:                                                  # his hands on the strap
            po.update(ra=70.0 * g, la=66.0 * g, rbend=20.0, lbend=24.0, lock_r=True, lock_l=True)
        return [(SISTER, ps), (OWNER, po)]

    def props(self, sc, t):
        tf = self.t_free
        if t < tf:
            bag_on_back(sc, self.info, "sister", t, -1.0)
        else:                                                        # review: it slides off her back and falls DOWN
            u = t - tf
            # 20.12.: it starts EXACTLY where the measured back mount holds it (same function), then falls with gravity
            M0 = kit.back_mount(sc, "sister", self.info["sister"][0]["Tm"], 1.9 * 1.25, -1.4, -1.4 + 4.2 * 1.25) @ My(180)
            x0, y0, z0 = M0[:3, 3]
            R = M0.copy(); R[:3, 3] = 0
            yg = WY + 2.1 * 1.25
            y = max(yg, y0 - 24.0 * u * u) + 0.5 * abs(math.sin(u * 14)) * math.exp(-u * 7) * (y0 - 24.0 * u * u < yg)
            k = min(1.0, u / 0.35)
            back = R[:3, 2]                                           # slides off backwards (away from her)
            w9.P_backpack(sc, Mt(x0 + 0.9 * k * back[0], y, z0 + 0.9 * k * back[2]) @ R @ Mx(-25.0 * k) @ Ms(1.25),
                          owner="bag", col=(40, 120, 220))

    def overlays(self, img, t, info):
        c = info["cam"]
        tf = self.t_free
        img = tags(img, c, info, [("sister", "$1", 1.0 if t < tf else max(0.0, 1 - (t - tf) * 4), 52)], t)
        tu = word_t("Orders", self.T0)
        g = self.tug(t)
        if g > 0.3 and t < tf and "sister" in info.get("info", info):   # the bag will not come off: it is LOCKED by the order
            (bx, by), _ = c.world_to_screen(head_world(info, "sister") + np.array([0.0, -3.0, -1.6]))
            img = sticker(img, (bx, by), "LOCKED", 40, (255, 255, 255), (40, 40, 200), min(1.0, (g - 0.3) * 4), -8,
                          1.0 + 0.1 * abs(math.sin(t * 7.0)))
        if tu <= t < tf - 0.7:
            img = sticker(img, (540, 330), "ORDERS CAN'T\nBE UNDONE", 50, (255, 255, 255), (40, 40, 200), popk(t, tu), 4)
        if t >= tf - 0.55:
            img = label(img, c, (OWN[0] + 1.0, WY + 14.5, OWN[1]), "You're free!", 46, (40, 40, 40), (250, 250, 250),
                        popk(t, tf - 0.55))
        if t >= tf:
            (x, y), _ = c.world_to_screen(head_world(info, "sister") + np.array([0, 4.0, 0]))
            img = free_stamp(img, (x, y), popk(t, tf, 0.2))
        return img


# ---------------------------------------------------------------- Z1
class Z1(Street):
    name, dur, T0 = "Z1", 1.34, 15.84
    CAM = cam(("STATIC", 0.0, 0.45, (TK[0], WY + 7.8, TK[1]), dict(dist=17.0, fov=36, azim=-16.0, elev=4.0)),
              ("COMEDIC_PUNCH_IN", 0.45, 1.34, Face("tiko"), dict(dist=17.0, fov=36, azim=-16.0, elev=4.0,
                                                                              snap_at=0.0, snap=0.1, zoom=0.84)))
    life2 = dict(look={"tiko": life2.gaze_keys([(0.0, (TK[0] - 6.0, WY + 8.0, TK[1] + 10.0)), (0.55, (TK[0], WY + 18.0, TK[1] + 3.0), 0.3),
                                                (1.05, (TK[0], WY + 8.0, 30.0), 0.2)])},
                 calm={"tiko": [(0.9, 1.34)]})
    acting = dict(tiko=dict(moves=[pose_seq((0.4, "unimpressed", 0.5), (1.0, dict(hpitch=-1.0, hroll=4.0), 0.4))],
                            faces=[(0.0, "_flat"), (0.6, ("_flat", 1.0), 0.3)]))

    def cast(self, t):
        return [(TIKO, kid(TIKO, t, [(0.0, "neutral")], TK[0], TK[1], -10.0))] + crowd(t + self.T0, n=4, avoid=[TK])

    def overlays(self, img, t, info):
        c = info["cam"]
        img = crowd_tags(img, c, info, t)
        snap = math.exp(-((t - 0.5) / 0.12) ** 2)
        img, _ = w9.price_tag(img, c, head_world(info, "tiko"), "$0", size=int(64 * (1 + 0.3 * snap)), lift=2.0, t=t)
        return img


SHOTS = [H1(), H2(), R1(), S1(), S2(), S3(), Z1()]
