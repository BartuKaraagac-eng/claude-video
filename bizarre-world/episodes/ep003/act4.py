"""EP003 act 4: the morning (S13), the brick staircase to the moon lamp (S14), his own dream (S15) - and who walks in (S16).

The payoff of the clues: her drawing (two figures on a staircase to a moon) + the moon lamp on her ceiling = what she
wanted. The closing gag turns the episode's rule around: little sisters can walk into dreams too."""
import math

import numpy as np

import kit
from kit import TIKO, SISTER, DShot, simple, smooth, lerp
from r3d2 import Mt, My, Mx, Ms
import world as Wd
from act2 import ss, faces_at, _cam, mix
import act1
from act1 import Evening, HOLD, sister_eve, paper_corners

FPS = 30


# ================================================================ S13: the morning
class Morning(Evening):
    set_name = "ep3_bedroom_d"
    light = Wd.L_MORN
    sky = Wd.SKY_MORN
    shadow_center = (0, 0, 4)

    def build_set(self, sc):
        Wd.bedroom_day(sc)


TIKO_LIE = dict(x=-8.0, y=2.38, z=7.4)          # on her rug, where he fell asleep (head towards +x)


class S13A(Morning):
    """V12a 'I didn't buy her a present.' Top-down on him, asleep on her rug in the morning light - his eyes open."""
    name, dur, g0 = "S13A", 1.9, 0.0
    T_WAKE = 0.8

    def tiko(self, t):
        faces = [(0.0, "smile"), (self.T_WAKE, "confused"), (1.5, "smile")]       # asleep face_acting until T_WAKE, then eyes open
        p = simple(t, faces, x=TIKO_LIE["x"], y=TIKO_LIE["y"], z=TIKO_LIE["z"], yaw=-90.0, lean=90.0, ground=False, still=True)
        p.update(ra=6.0, la=10.0, rh=0.0, lh=0.0, hy=0.0)
        if t < self.T_WAKE:
            p["face_acting"] = {"brows": ((0.0, 0.0), (0.0, 0.0)), "mouth": (0.0, 0.36, 0.7, 0.0)}   # asleep, soft smile
        p["hpitch"] = -10.0 * ss(self.T_WAKE + 0.2, self.T_WAKE + 0.6, t)
        q = faces_at(p, faces, t)
        q["blink"] = 1.0 - ss(self.T_WAKE, self.T_WAKE + 0.12, t)        # eyes shut while asleep, then they open
        return q

    def cast(self, t):
        return [(TIKO, self.tiko(t))]

    def camera(self, t):
        k = smooth(min(1.0, t / self.dur))
        head = np.array([-0.4, TIKO_LIE["y"], TIKO_LIE["z"]])
        pos = head + np.array([-3.4, lerp(15.0, 13.6, k), 0.0])                 # from above: his body runs down the frame
        return _cam(pos, head + np.array([-2.6, 0.0, 0.0]), 40, 0.004)

    def overlays(self, img, t, info):
        return img


class S13B(Morning):
    """V12b 'I gave her the whole day.' His view, up from the floor: she leans over him with the drawing - and above her,
    the moon lamp on the ceiling."""
    name, dur, g0 = "S13B", 2.3, 1.9

    def sis(self, t):
        faces = [(0.0, "grin"), (1.0, "laugh")]
        p = sister_eve(t, -90.0, faces, dict(ra=64.0, la=50.0, rbend=30.0, lbend=40.0, rsplay=10.0, lsplay=14.0), paper=True,
                       x=4.4, z=TIKO_LIE["z"] + 0.6)
        p["lean"] = 10.0
        return p

    def cast(self, t):
        return [(SISTER, self.sis(t))]

    def camera(self, t):
        k = smooth(min(1.0, t / self.dur))
        pos = np.array([lerp(-5.6, -5.0, k), 3.0, lerp(19.0, 18.2, k)])          # low, from beside his head
        return _cam(pos, np.array([4.3, lerp(6.2, 6.5, k), TIKO_LIE["z"] + 0.4]), 40, 0.004)

    def overlays(self, img, t, info):
        sp = self.sis(t)
        return Wd.paper_overlay(img, info["cam"], paper_corners(sp, sp["yaw"]))


# ================================================================ S14: the staircase to the moon
N_STEPS, RISE, RUN = 8, 1.55, 2.0
STEP_Z, STEP_W = 2.0, 4.4
STEP_X = [Wd.LAMP[0] - RUN * (N_STEPS - 1 - k) for k in range(N_STEPS)]      # top step right under the lamp
STEP_COLS = [(230, 60, 70), (250, 200, 50), (60, 150, 230), (90, 200, 120)]
HOP0, HOP_T = 0.55, 0.42
T_REACH, T_TOUCH = HOP0 + N_STEPS * HOP_T + 0.1, HOP0 + N_STEPS * HOP_T + 0.65
TIKO_X, TIKO_Z = 4.5, 5.0                         # beside the top step: enters as the camera pulls back
TOUCH_X, TOUCH_Z, TOUCH_JUMP, TOUCH_UP = 2.1, 0.91, 1.24, 0.3     # stance + jump for the touch (searched, hair clears)


def brick_stairs(sc):
    for k, x in enumerate(STEP_X):
        top = RISE * (k + 1)
        col = STEP_COLS[k % 4]
        sc.add("box", (RUN, top, STEP_W, 0.08), Mt(x, top / 2, STEP_Z), col, 0.8, owner="stairs")
        for i in (-0.5, 0.5):
            for j in (-1.5, -0.5, 0.5, 1.5):
                sc.add("cyl", (0.32, 0.32, 0.22, 12), Mt(x + i, top + 0.11, STEP_Z + j), col, 0.8, owner="stairs")


def hop_spot(t):
    """Her feet: hop by hop up the steps (k = -1 is the floor in front of the first step)."""
    spots = [(STEP_X[0] - 2.6, 0.0)] + [(x, RISE * (k + 1)) for k, x in enumerate(STEP_X)]
    i = int(max(0, min(N_STEPS, (t - HOP0) // HOP_T)))
    if t < HOP0:
        return np.array([spots[0][0], spots[0][1]]), 0.0
    if i >= N_STEPS:
        return np.array(spots[-1]), 0.0
    u = smooth(min(1.0, (t - HOP0 - i * HOP_T) / (HOP_T * 0.8)))
    a, b = np.array(spots[i]), np.array(spots[i + 1])
    p = a + (b - a) * u
    p[1] += 1.1 * math.sin(math.pi * u)
    return p, math.sin(math.pi * u)


class S14(Morning):
    """V13 'We reached the moon by lunch.' She hops up the brick staircase he built; the camera cranes up with her; she
    touches the moon lamp - and it lights up. He cheers from the bottom."""
    name, dur, g0 = "S14", 6.2, 0.0

    def sis(self, t):
        (x, y), air = hop_spot(t)
        faces = [(0.0, "grin"), (T_REACH, "determined"), (T_TOUCH, "laugh")]
        last = HOP0 + (N_STEPS - 1) * HOP_T                       # the last hop lands her beside the lamp, not under it
        z = lerp(STEP_Z, TOUCH_Z, ss(last, last + HOP_T * 0.8, t))
        p = simple(t, faces, x=x + (TOUCH_X - STEP_X[-1]) * ss(last, last + HOP_T * 0.8, t), z=z, yaw=90.0, y=y,
                   ground=False, still=True)
        swing = air
        p.update(ra=20 + 70 * swing, la=20 + 70 * swing, rbend=30, lbend=30, rsplay=12, lsplay=12)
        reach = ss(T_REACH, T_TOUCH - 0.15, t)
        p["ra"] = lerp(p["ra"], 161.0, reach)                     # measured: only the hand meets the moon (hair clears it)
        p["rbend"] = lerp(30.0, 6.0, reach)
        p["rsplay"] = lerp(12.0, 16.0, reach)
        p["la"] = lerp(p["la"], 60.0, reach)
        p["lsplay"] = lerp(12.0, 30.0, reach)
        lean = reach * (1 - ss(T_TOUCH + 0.4, T_TOUCH + 0.9, t))
        p["body_roll"] = -11.0 * lean
        p["body_lean"] = 5.0 * lean
        p["hpitch"] = -26.0 * reach
        u = (t - (T_TOUCH - TOUCH_UP)) / (2 * TOUCH_UP)           # the jump: apex exactly at the touch
        if 0.0 < u < 1.0:
            p["y"] = y + TOUCH_JUMP * math.sin(math.pi * u)
        return faces_at(p, faces, t)

    def tiko(self, t):
        faces = [(0.0, "smile"), (T_TOUCH + 0.1, "laugh")]
        p = simple(t, faces, x=TIKO_X, z=TIKO_Z, yaw=-25.0)       # turned to her (up and to his right) and to us
        look = ss(0.6, 4.4, t)
        p["hpitch"] = p.get("hpitch", 0.0) - 26.0 * look
        cheer = ss(T_TOUCH + 0.05, T_TOUCH + 0.3, t)
        p["ra"] = lerp(p.get("ra", 0.0), 168.0, cheer)
        p["la"] = lerp(p.get("la", 0.0), 150.0 + 12 * math.sin(t * 14), cheer)
        p["rsplay"] = lerp(p.get("rsplay", 0.0), 22.0, cheer)
        p["lsplay"] = lerp(p.get("lsplay", 0.0), 30.0, cheer)
        p["y"] = p.get("y", 0.0) + 0.45 * cheer * abs(math.sin((t - T_TOUCH) * 2 * math.pi / 0.55))
        p["ground"] = cheer <= 0
        return faces_at(p, faces, t)

    def cast(self, t):
        return [(TIKO, self.tiko(t)), (SISTER, self.sis(t))]

    def props(self, sc, t):
        Wd.duvet(sc, 0.0)
        brick_stairs(sc)
        glow = ss(T_TOUCH, T_TOUCH + 0.35, t)
        if glow > 0:                                                    # the moon lights up under her hand
            sc.add("sph", (), Mt(*Wd.LAMP) @ Ms(Wd.LAMP_R * 1.02), tuple(int(lerp(c0, c1, glow)) for c0, c1 in
                   zip((236, 228, 196), (440, 400, 310))), 0.35, mat=Wd.MAT_EMIT if glow > 0.3 else Wd.MAT_MATTE, shadow=False,
                   owner="moonglow")

    def camera(self, t):
        k = ss(0.3, T_TOUCH, t)                                     # crane up with her ...
        b = ss(T_TOUCH - 0.6, T_TOUCH + 0.9, t)                     # ... and back: the moon, her and him cheering below
        tgt = np.array([lerp(lerp(-11.0, 0.6, k), -1.5, b), lerp(lerp(6.5, 17.0, k), 12.0, b), 3.0])
        pos = tgt + np.array([lerp(lerp(4.0, 1.5, k), 0.0, b), lerp(lerp(0.5, -2.0, k), 0.0, b), lerp(lerp(36.0, 31.0, k), 50.0, b)])
        return _cam(pos, tgt, 40, 0.004)

    def overlays(self, img, t, info):
        glow = ss(T_TOUCH, T_TOUCH + 0.35, t) * (1 - 0.35 * ss(T_TOUCH + 0.4, self.dur, t))
        if glow > 0:
            img = Wd.glow_overlay(img, info["cam"], Wd.LAMP, Wd.LAMP_R * 3.2, 0.5 * glow, col=(255, 236, 190))
        return img


# ================================================================ S15/S16: his own dream - and who walks in
POSES = [   # JoJo-style poses, snapped between (key, hold): upper-body channels
    dict(ra=166, rbend=132, rsplay=8, la=-24, lbend=22, lsplay=22, twist=24, body_roll=-8, hroll=12, hy=-16, hpitch=-6),
    dict(ra=178, rbend=2, rsplay=16, la=42, lbend=112, lsplay=52, twist=-22, body_roll=9, hroll=-6, hy=24, hpitch=-14),
    dict(ra=122, rbend=62, rsplay=-30, la=122, lbend=62, lsplay=-30, twist=6, body_roll=0, hroll=-10, hy=-8, hpitch=-10),
]
POSE_T = [0.0, 1.35, 2.7]
POSE_FACES = [(0.0, "smug"), (1.35, "determined"), (2.7, "wink")]
T_FLASH = 5.55                    # S16 local time of the photo flash (global: S15.dur + 1.55 later in the cut)


class Disco(DShot):
    set_name = "ep3_disco"
    light = Wd.L_DISCO
    sky = Wd.SKY_DISCO
    shadow_center = (0, 0, 0)

    def build_set(self, sc):
        Wd.disco(sc)


def tiko_disco(g):
    """g: seconds since S15 began. Poses snap (0.14 s) and hold with a little rhythmic bounce."""
    i = max(k for k, t0 in enumerate(POSE_T) if g >= t0 - 1e-9)
    p = simple(g, POSE_FACES, x=0.0, z=0.0, yaw=0.0, still=True)
    prev = POSES[i - 1] if i > 0 else dict(ra=20, rbend=20, rsplay=10, la=20, lbend=20, lsplay=10, twist=0, body_roll=0,
                                         hroll=0, hy=0, hpitch=0)
    w = ss(POSE_T[i], POSE_T[i] + 0.14, g)                       # arms/body snap...
    wh = ss(POSE_T[i], POSE_T[i] + 0.42, g)                      # ...the head follows smoothly (no whip)
    for k_, v in POSES[i].items():
        ww = wh if k_ in ("hy", "hroll", "hpitch") else w
        p[k_] = prev.get(k_, 0.0) + (v - prev.get(k_, 0.0)) * ww
    beat = abs(math.sin(g * math.pi * 2 / 0.5))
    p["y"] = p.get("y", 0.0) + 0.12 * beat
    p["ground"] = False
    p["hroll"] = p.get("hroll", 0.0) + 2.0 * math.sin(g * math.pi * 2 / 1.0)
    return faces_at(p, POSE_FACES, g)


def menacing(img, cam, anchor, t, alpha):
    """JoJo's 'menacing' sound effect (ゴゴゴ) floating beside him. IPAGothic: the project fonts have no kana."""
    from PIL import Image, ImageDraw, ImageFont
    (x, y), z = cam.world_to_screen(np.asarray(anchor, float))
    if z <= 0 or alpha <= 0:
        return img
    im = Image.fromarray(img)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    font = ImageFont.truetype("/usr/share/fonts/truetype/fonts-japanese-gothic.ttf", 150)
    for k in range(3):
        jx = 4 * math.sin(t * 40 + k * 2)
        jy = 4 * math.cos(t * 37 + k)
        px, py = x - 420 + 50 * k + jx, y - 560 + 170 * k + jy
        d.text((px, py), "ゴ", font=font, fill=(150, 60, 200, int(255 * alpha)), stroke_width=9,
               stroke_fill=(20, 0, 30, int(255 * alpha)))
    im = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
    return np.asarray(im)


class S15(Disco):
    """His own door opened that night: a disco stage, a mirror ball, a crowd of plush bears - and Tiko, striking poses.
    At the end, at the edge of the stage, a door glows open."""
    name, dur, g0 = "S15", 4.0, 0.0

    def cast(self, t):
        return [(TIKO, tiko_disco(t))]

    def props(self, sc, t):
        op = ss(3.1, 3.9, t)
        if op > 0:
            Wd.portal(sc, t, open_amt=op, owner="dportal", frame=Wd.disco_portal_frame())

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        pos = np.array([lerp(5.0, 22.0, k), lerp(9.6, 11.0, k), 33.0])                    # over his plush fans, arcing round
        return _cam(pos, np.array([lerp(-1.0, -5.6, k), lerp(7.5, 6.4, k), lerp(0.0, -2.1, k)]), 40, 0.004)  # door behind him

    def overlays(self, img, t, info):
        a = ss(1.4, 1.6, t) * (1 - ss(2.6, 2.75, t))
        return menacing(img, info["cam"], (0.0, 10.0, 0.0), t, a)


SIS_DOOR = Wd.DISCO_PORTAL + Wd.DISCO_PORTAL_N * 1.6
SIS_DOOR_YAW = math.degrees(math.atan2(Wd.DISCO_PORTAL_N[0], Wd.DISCO_PORTAL_N[2]))


class S16(Disco):
    """V14 'Turns out... little sisters can walk in too.' She leans out of the glowing door with a camera. FLASH. The photo:
    Tiko, mid-pose, caught - frozen as a polaroid."""
    name, dur, g0 = "S16", 4.4, 0.0
    T_SHOT = 1.9

    def sis(self, t):
        faces = [(0.0, "smug"), (self.T_SHOT - 0.5, "grin")]          # (rsplay < 0: hands meet at the camera)
        p = simple(t, faces, x=SIS_DOOR[0], z=SIS_DOOR[2], yaw=SIS_DOOR_YAW, still=True)
        lean = ss(0.0, 0.6, t)
        p["lean"] = 16.0 * lean
        p.update(ra=lerp(20, 96, lean), la=lerp(20, 96, lean), rbend=lerp(20, 92, lean), lbend=lerp(20, 92, lean),
                 rsplay=-8.0, lsplay=-8.0)
        p["lean"] = 6.0 * lean
        return faces_at(p, faces, t)

    def tiko(self, t):
        p = tiko_disco(4.0 + t)
        turn = ss(self.T_SHOT - 0.55, self.T_SHOT - 0.25, t)          # he notices her - caught mid-pose
        p["yaw"] = lerp(0.0, -62.0, turn)
        p["hy"] = lerp(p.get("hy", 0.0), -34.0, turn)
        faces = [(0.0, "wink"), (self.T_SHOT - 0.5, "shock")]
        return faces_at(p, faces, t)

    def cast(self, t):
        tf = min(t, self.T_SHOT)
        return [(TIKO, self.tiko(tf)), (SISTER, self.sis(tf))]

    def props(self, sc, t):
        tf = min(t, self.T_SHOT)
        Wd.portal(sc, tf, open_amt=1.0, owner="dportal", frame=Wd.disco_portal_frame())
        sp = self.sis(tf)
        mid = (kit.hand_pos(SISTER, sp, "r") + kit.hand_pos(SISTER, sp, "l")) / 2
        Wd.camera_prop(sc, Mt(*mid) @ My(SIS_DOOR_YAW) @ Mt(0.0, 0.3, 0.5), "cam")

    def camera(self, t):
        if t >= self.T_SHOT:                     # the photo: what her camera saw
            eye = SIS_DOOR + np.array([0.0, 6.6, 0.0]) + Wd.DISCO_PORTAL_N * 2.2
            return _cam(eye, np.array([0.0, 6.4, 0.0]), 30, 0.0)
        k = ss(0.0, self.T_SHOT, t)
        pos = np.array([lerp(-4.0, -4.8, k), lerp(8.0, 7.6, k), lerp(14.0, 12.5, k)])  # from the stage edge: her in the door
        return _cam(pos, np.array([-13.5, 7.0, -4.6]), 36, 0.006)

    def overlays(self, img, t, info):
        if t < self.T_SHOT:
            return img
        import cv2
        u = t - self.T_SHOT
        flash = 1 - ss(0.0, 0.35, u)
        H_, W_ = img.shape[:2]
        k = ss(0.25, 0.8, u)
        bg = cv2.GaussianBlur(img, (0, 0), 18) * (1 - 0.55 * k)
        s = lerp(1.0, 0.78, k)
        ang = lerp(0.0, -5.0, k)
        pad = int(26 * k)
        photo = cv2.copyMakeBorder(img, pad, int(pad * 4.2), pad, pad, cv2.BORDER_CONSTANT, value=(246, 244, 238))
        ph, pw = photo.shape[:2]
        M = cv2.getRotationMatrix2D((pw / 2, ph / 2), ang, s * W_ / pw)
        M[0, 2] += W_ / 2 - pw / 2
        M[1, 2] += H_ / 2 - ph / 2 - 40 * k
        out = cv2.warpAffine(photo.astype(np.uint8), M, (W_, H_), borderValue=(0, 0, 0))
        mask = cv2.warpAffine(np.full((ph, pw), 255, np.uint8), M, (W_, H_))[..., None] / 255.0
        img = (bg * (1 - mask) + out * mask).astype(np.float32)
        white = np.full_like(img, 255.0)
        return np.clip(img * (1 - flash) + white * flash, 0, 255).astype(np.uint8)


SHOTS = [S13A(), S13B(), S14(), S15(), S16()]
