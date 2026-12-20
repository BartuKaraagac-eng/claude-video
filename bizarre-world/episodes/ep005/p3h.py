"""EP005 Teil 1 - home at night (beats 4-6): games, the dog whines, 23:59 grin, midnight, the red window, the badge flips to
'?', the floor opens, the dog bites his hoodie, he falls anyway; the controller stays on the mattress; the painting's eyes."""
import math

import numpy as np

import h5                  # noqa: F401  (path setup)
import kit
import sysui
import ep5u as E
import p1w
from h5 import T
from kit import TIKO, stand, lerp

ss, key, _cam = T.ss, T.key, T._cam
lying = T.E2.lying
HIP = (12.0, 5.35, -12.0)              # Tiko sitting up on his bed, facing the TV on the desk (-x)
TVP = (-14.0, 10.6, -14.7)
CLOCK = (4.0, 5.6, -15.5)              # digital clock on the night stand
DOG0 = (2.5, -4.0)
PADBED = (9.6, 5.75, -10.6)            # where the controller lies on the mattress afterwards
P = (2.0, -2.0)                        # where he stands when the floor opens (on the rug)
RED_BGR = (60, 60, 255)


class Night(T.E2.RoomNight):
    tv_on = True
    set_name = "ep4_room_n5"

    def build_set(self, sc):
        super().build_set(sc)
        E.room_extras(sc, night=True)

    def tv(self, t):
        return 1.0 if self.tv_on else 0.0

    def props(self, sc, t):
        g = self.tv(t)
        fl = 0.75 + 0.25 * math.sin(t * 23.0) * math.sin(t * 7.0)
        E.tv(sc, TVP[0], TVP[1], TVP[2], 90, glow=g * fl, col=(90 + 120 * (math.sin(t * 5) > 0), 150, 255))
        E.W4.box(sc, 2.4, 0.0, -17.4, 5.6, 4.8, -13.8, T.W.WOOD, 0.6)                     # night stand
        sc.add("box", (2.4, 1.3, 1.0, 0.15), kit.Mt(*CLOCK), (26, 26, 30), 0.6, owner="clock")
        self.more(sc, t)

    def more(self, sc, t):
        pass

    def tiko_bed(self, t, faces, L=6.0, **kw):
        p = lying(t, faces, HIP, -90, L, **dict(dict(ra=55.0, la=55.0, rbend=70.0, lbend=70.0, hpitch=-4.0), **kw))
        return p

    def pad_in_hands(self, sc):
        if "tiko" not in self.info:
            return
        o = self.info["tiko"][0]
        c = (np.asarray(o["hand_r"]) + np.asarray(o["hand_l"])) / 2
        E.controller(sc, kit.Mt(*c) @ kit.My(-90) @ kit.Mx(-30))

    def tv_light(self, img, t, amt=1.0):
        fl = 0.7 + 0.3 * math.sin(t * 23.0) * math.sin(t * 7.0)
        return E.tint(img, 0.35 * amt * fl, (255, 190, 120))


class Games(Night):
    """'I had games to play.' - on the bed, controller, TV glow, big grin."""
    name, dur = "S19", 1.9
    T_WIN = 1.25

    def cast(self, t):
        # V2: the whole body plays - leans into the game, the torso steers with the thumbs, the head counters; a little win
        # (leans back, controller up) instead of arms held still while only the hands jitter
        j = math.sin(t * 31.0) * 6           # V3: the arms keep the controller; only thumbs, torso and head play
        steer = 7.0 * math.sin(t * 4.3) * math.sin(t * 1.7 + 0.6)
        inn = ss(0.15, 0.6, t) * (1 - ss(self.T_WIN - 0.1, self.T_WIN + 0.1, t))
        win = ss(self.T_WIN - 0.05, self.T_WIN + 0.2, t) * (1 - ss(self.T_WIN + 0.45, self.T_WIN + 0.75, t))
        p = self.tiko_bed(t, [(0.0, "serious"), (0.4, "grin"), (self.T_WIN, "laugh"), (self.T_WIN + 0.5, "grin")],
                          L=6.0 - 7 * inn + 6 * win, ra=55, la=55, rbend=70, lbend=70,
                          rh=0.5 * j * (1 - win), lh=-0.5 * j * (1 - win), hpitch=-4 + 5 * inn - 4 * win, look=(-0.9, 0.2))
        p["twist"] = p.get("twist", 0.0) + steer * (1 - win)
        p["hroll"] = p.get("hroll", 0.0) - 0.5 * steer * (1 - win) + 3 * win
        return [(TIKO, p)]

    def more(self, sc, t):
        self.pad_in_hands(sc)
        kit.P_dog(sc, kit.Mt(DOG0[0], 0.0, DOG0[1]) @ kit.My(90) @ kit.Ms(1.2), tail=10 * math.sin(t * 6), head_yaw=-20)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-9.0, -7.0, k), 14.0, 1.0], [10.0, 8.6, -12.0], 38, 0.004)

    def overlays(self, img, t, info):
        img = self.tv_light(img, t)
        return E.lv(img, info, info["cam"], "tiko", 1, "red", size=80, lift=2.2)


class Whine(Night):
    """'My dog whined. I pushed him off.' - the dog nudges him, he shoves the dog away without looking."""
    name, dur = "S20", 1.7
    T_PUSH = 0.85

    def cast(self, t):
        push = ss(self.T_PUSH - 0.15, self.T_PUSH + 0.05, t) * (1 - ss(self.T_PUSH + 0.35, self.T_PUSH + 0.7, t))
        # V2: the push comes from the body - he turns his torso toward the dog, leans into it, eyes stay on the game
        p = self.tiko_bed(t, [(0.0, "grin"), (0.5, "serious"), (self.T_PUSH + 0.4, "grin")], L=6.0 - 5 * push,
                          la=lerp(55, 80, push), lbend=lerp(70, 20, push), lsplay=22 * push, hy=-6 * push)
        p["twist"] = p.get("twist", 0.0) + 8 * push
        p["hroll"] = p.get("hroll", 0.0) - 4 * push
        return [(TIKO, p)]

    def more(self, sc, t):
        self.pad_in_hands(sc)
        back = ss(self.T_PUSH, self.T_PUSH + 0.3, t)               # the dog is on the bed, nudging him - pushed off, it drops
        nudge = math.sin(min(t, self.T_PUSH) * 12.0) * 15 * (1 - back)
        x = lerp(8.4, 4.8, back)                                    # V2: beside him, not inside him
        y = 5.2 if t < self.T_PUSH + 0.1 else max(0.0, 5.2 - 30.0 * (t - self.T_PUSH - 0.1) ** 2)
        kit.P_dog(sc, kit.Mt(x, y, -6.6) @ kit.My(lerp(70, 40, back)) @ kit.Mz(25 * back * (y > 0.01)) @ kit.Ms(1.1),
                  tail=-30 * back, head_yaw=nudge)
        self.dog_head = np.array([x + 0.8, y + 4.4, -6.6])

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        # V4: closer on boy + dog (the push was unreadable in the wide at 47 s)
        return _cam([lerp(-3.0, -2.2, k), 12.0, lerp(9.0, 8.0, k)], [8.6, 7.4, -9.8], 36, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.tv_light(img, t, 0.7)
        img = E.lv(img, info, cam, "tiko", 1, "red", size=70, lift=2.2)
        # V4: no dog badge in this close shot (it could only sit on Tiko's cap); Lv.12 was established in S08
        (x, y), _ = cam.world_to_screen(self.dog_head)
        return sysui.pop(img, (x - 400, y - 330), "whine...", (t - 0.1) / 0.9, style="blue", size=58)


class Clock(Night):
    """'At 11:59, I grinned. What could go wrong?' - the clock in front, 23:59; a big grin and a shrug."""
    name, dur = "S21", 2.5
    TIME = "23:59"

    def cast(self, t):
        sh = ss(1.35, 1.6, t) * (1 - ss(2.1, 2.4, t))
        # V2: a small, whole-body shrug (leans back, head tilts, hands open a little) - not arms flung out
        p = self.tiko_bed(t, [(0.0, "smug"), (0.9, "grin"), (1.35, "laugh")], L=6.0 + 7 * sh, ra=lerp(55, 44, sh), la=lerp(55, 51, sh),     # V4: one-sided shrug
                          rbend=lerp(70, 98, sh), lbend=lerp(70, 76, sh), rsplay=16 * sh, lsplay=4 * sh, hroll=9 * sh, hpitch=-4 - 5 * sh,
                          rh=4 * math.sin(t * 2.3), lh=-2 * math.sin(t * 1.7 + 0.5))
        p["twist"] = p.get("twist", 0.0) + 4 * sh
        return [(TIKO, p)]

    def more(self, sc, t):
        self.pad_in_hands(sc)
        kit.P_dog(sc, kit.Mt(DOG0[0] - 2.0, 0.0, DOG0[1] + 1.0) @ kit.My(70) @ kit.Ms(1.2), tail=20 * math.sin(t * 5), head_yaw=10 + 20 * math.sin(t * 1.7))

    CUT = 0.95

    def camera(self, t):                     # V4: A) insert on the clock 23:59, B) close on his grin (was one wide, 48-51 s)
        if t < self.CUT:
            k = ss(0.0, self.CUT, t)
            return _cam([lerp(5.6, 5.2, k), 8.6, lerp(-6.0, -7.0, k)], [4.2, 7.4, -15.5], 34, 0.003)
        k = ss(self.CUT, self.dur, t)
        return _cam([lerp(2.4, 3.4, k), 12.6, lerp(-5.6, -6.4, k)], [12.0, 11.2, -12.0], 30, 0.004)

    def clock(self, img, cam, text, col=(60, 60, 255), size=104):
        (x, y), z = cam.world_to_screen(np.array([CLOCK[0], CLOCK[1] + 2.6, CLOCK[2]]))
        return E.digits(img, (x, y), text, size=size, col=col) if z > 0.2 else img

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = self.tv_light(img, t, 0.7)
        if t < self.CUT:
            (x, y), z = cam.world_to_screen(np.array([CLOCK[0], CLOCK[1], CLOCK[2] + 0.6]))   # on the clock's face
            return E.digits(img, (x, y), self.TIME, size=210, col=(60, 60, 255))
        return E.lv(img, info, cam, "tiko", 1, "red", size=90, lift=1.8)


class Midnight(Clock):
    """'Midnight. Darkness.' - 00:00, the TV dies, the room goes dark."""
    name, dur = "S22", 1.3
    T_OFF = 0.2

    def tv(self, t):
        return 0.0 if t >= self.T_OFF else 1.0

    def cast(self, t):
        return [(TIKO, self.tiko_bed(t, [(0.0, "grin"), (self.T_OFF + 0.1, "confused")], hy=25 * ss(0.6, 1.0, t)))]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([-12.0 + k, 15.0, 14.0 - k], [7.6, 7.6, -14.0], lerp(46, 42, k), 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        d = ss(self.T_OFF, self.T_OFF + 0.15, t)
        img = self.tv_light(img, t, 1 - d)
        img = E.grade(img, 0.7 * d, (20, 6, 6))
        img = E.lv(img, info, cam, "tiko", 1, "red", size=70, lift=2.2)
        return self.clock(img, cam, "23:59" if t < self.T_OFF else "00:00")


RED_LINES = [("TIME IS UP.", "", 1.44), ("YOUR DEBT IS DUE.", "", 2.12), ("WE ARE COLLECTING.", "accent", 2.68)]


class RedWindow(Night):
    """'A red window appeared. "TIME IS UP. YOUR DEBT IS DUE. WE ARE COLLECTING."'"""
    name, dur = "S23", 3.4
    tv_on = False
    T_WIN = 0.5

    def cast(self, t):
        back = ss(self.T_WIN, self.T_WIN + 0.3, t)
        # V4: no hands-up (52-55 s looked staged): he pulls back, one hand drops to the mattress, the other comes to his
        # chest; the eyes go up to the window and the head follows a moment later
        eyes = ss(self.T_WIN, self.T_WIN + 0.12, t)
        return [(TIKO, self.tiko_bed(t, [(0.0, "confused"), (self.T_WIN, "shock"), (2.2, "terror")], L=6.0 + 10 * back,
                                     ra=lerp(24, 18, back), rbend=lerp(44, 26, back), rsplay=8 * back,     # from hands in lap
                                     la=lerp(24, 40, back), lbend=lerp(46, 112, back), lsplay=-6 * back,
                                     hpitch=-4 + 10 * ss(self.T_WIN + 0.15, self.T_WIN + 0.5, t), hroll=-3 * back,
                                     look=(0.2 * eyes, 0.8 * eyes)))]

    def more(self, sc, t):
        sc.add("box", (2.4, 0.5, 1.2, 0.2), kit.Mt(*PADBED) @ kit.My(-60), (44, 46, 54), 0.6, owner="pad")

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-4.0, -1.0, k), 11.5, -9.0], [12.0, 9.5, -12.0], 38, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        r = ss(self.T_WIN, self.T_WIN + 0.3, t)
        img = E.grade(img, 0.6, (20, 6, 6))
        img = T.W.red_grade(img, 0.55 * r)
        lines = [(txt if t >= ta else " ", kind) for txt, kind, ta in RED_LINES]
        return sysui.window(img, "SYSTEM", lines, (540, 400), (t - self.T_WIN) / 0.35, style="red", width=900, size=62)


class Flip(Night):
    """'My badge flipped from one to a question mark.' - close on his face; Lv.1 glitches, then Lv.?"""
    name, dur = "S24", 2.1
    tv_on = False
    T_FLIP = 1.2

    def cast(self, t):
        return [(TIKO, self.tiko_bed(t, [(0.0, "terror"), (self.T_FLIP, "shock")], L=16.0, ra=18.0, rbend=26, rsplay=8,
                                     la=40.0, lbend=112, lsplay=-6, hroll=-3.0,     # V4: continues S23's small pose
                                     hpitch=-14 * ss(0.3, 0.7, t), look=(0.0, 0.8 * ss(0.3, 0.7, t))))]

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(0.0, 1.5, k), 12.6, -12.4], [12.0, 11.8, -12.0], 34, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.grade(img, 0.55, (20, 6, 6))
        img = T.W.red_grade(img, 0.4)
        g = self.T_FLIP - 0.25 <= t < self.T_FLIP
        lvl = ("?" if int(t * 30) % 2 else 1) if g else ("?" if t >= self.T_FLIP else 1)
        img = E.lv(img, info, cam, "tiko", lvl, "red", size=int(190 * (1 + 0.12 * ss(self.T_FLIP, self.T_FLIP + 0.08, t)
                                                                     * (1 - ss(self.T_FLIP + 0.1, self.T_FLIP + 0.3, t)))),
                   lift=1.6, shake=5.0 if g else 1.5, t=t)
        img = T.ring(img, cam, E.head_c(info, "tiko") + np.array([0, 3.5, 0]), (t - self.T_FLIP) / 0.6, col=(255, 70, 170))
        return T.flash(img, 0.3 * (1 - ss(self.T_FLIP, self.T_FLIP + 0.2, t)) if t >= self.T_FLIP else 0, (255, 120, 200))


class Fall(Night):
    """'The floor opened. My dog bit my hoodie, and I fell anyway.'"""
    name, dur = "S25", 3.0
    tv_on = False
    T_OPEN, T_BITE, T_FALL = 0.3, 1.05, 2.0

    def portal_r(self, t):
        return 3.6 * ss(self.T_OPEN - 0.1, self.T_OPEN + 0.25, t)

    def y(self, t):
        return key(t, [(0.0, 0.0), (self.T_OPEN + 0.15, 0.0), (self.T_OPEN + 0.4, -5.0), (self.T_BITE, -6.0)]) \
            + (0.4 * math.sin((t - self.T_BITE) * 14) if self.T_BITE < t < self.T_FALL else 0.0) \
            - (40.0 * (t - self.T_FALL) ** 2 if t > self.T_FALL else 0.0)

    def cast(self, t):
        y = self.y(t)
        if y < -18:
            return []
        p = stand(t, None, [(0.0, "confused"), (self.T_OPEN + 0.1, "terror")], x=P[0], y=y, z=P[1], yaw=30,
                  extra=dict(ra=lerp(16, 165, ss(self.T_OPEN, self.T_OPEN + 0.3, t)), la=lerp(14, 150, ss(self.T_OPEN, self.T_OPEN + 0.3, t)),
                             rbend=20, lbend=30, rsplay=16 * (1 - ss(self.T_OPEN, self.T_OPEN + 0.3, t)),
                             lsplay=14 * (1 - ss(self.T_OPEN, self.T_OPEN + 0.3, t))))   # V4: hands beside, not over the hips
        p["still"] = True
        return [(TIKO, p)]

    def more(self, sc, t):
        E.portal(sc, P[0], P[1], self.portal_r(t), t=t)
        sc.add("box", (2.4, 0.5, 1.2, 0.2), kit.Mt(*PADBED) @ kit.My(-60), (44, 46, 54), 0.6, owner="pad")
        lunge = ss(self.T_BITE - 0.35, self.T_BITE, t)
        x = lerp(P[0] + 9.0, P[0] + 3.4, lunge)
        kit.P_dog(sc, kit.Mt(x, 0.0, P[1] + 1.0) @ kit.My(-90) @ kit.Mx(-14 * lunge) @ kit.Ms(1.2),
                  tail=20 * math.sin(t * 20), head_yaw=8 * math.sin(t * 25) * (self.T_BITE < t < self.T_FALL))
        self.dog_head = np.array([x - 1.0, 5.0, P[1] + 1.0])

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([P[0] + lerp(-4.0, -2.0, k), lerp(24.0, 22.0, k), P[1] + lerp(20.0, 17.0, k)], [P[0] + 2.0, 2.0, P[1] - 1.0], 44, 0.004)

    def overlays(self, img, t, info):
        cam = info["cam"]
        img = E.grade(img, 0.5, (30, 8, 14))
        if t < self.T_FALL + 0.12:                                 # V2: the badge goes with him
            img = E.lv(img, info, cam, "tiko", "?", "red", size=90, lift=2.4, shake=3.0, t=t)
        (x, y), _ = cam.world_to_screen(self.dog_head)
        img = sysui.pop(img, (x + 60, y - 120), "CHOMP!", (t - self.T_BITE) / 0.7, style="blue", size=70)
        return sysui.pop(img, (x - 60, y - 140), "RIIIP", (t - self.T_FALL) / 0.7, style="red", size=70)


class After(Night):
    """'Level one had become a question.' - the hole closes; the dog alone at the spot; the controller on the mattress."""
    name, dur = "S26", 1.7
    tv_on = False

    def more(self, sc, t):
        E.portal(sc, P[0], P[1], 3.6 * (1 - ss(0.1, 0.8, t)), t=t)
        sc.add("box", (2.4, 0.5, 1.2, 0.2), kit.Mt(*PADBED) @ kit.My(-60), (44, 46, 54), 0.6, owner="pad")
        kit.P_dog(sc, kit.Mt(P[0] + 4.0, 0.0, P[1] + 1.0) @ kit.My(-90) @ kit.Mx(10) @ kit.Ms(1.2), tail=-30.0, head_yaw=0)

    def camera(self, t):
        k = ss(0.0, self.dur, t)
        return _cam([lerp(-6.0, -4.0, k), lerp(18.0, 16.0, k), lerp(16.0, 12.0, k)], [6.0, 3.0, -6.0], 40, 0.004)

    def overlays(self, img, t, info):
        return E.grade(img, 0.55 + 0.1 * ss(0.0, self.dur, t), (30, 8, 14))


class Eyes(p1w.Square):
    """Insert: the painting from the square in the dark - its eyes light up. V3: held ~1.5 s longer (user): a slow push-in,
    the eyes pulse like breathing, then flare once; no fade to black - S28 cross-fades into the PART 2 card."""
    name, dur = "S27", 2.4
    D0, D1 = 13.0, 8.6

    def props(self, sc, t):
        self.eyes = E.painting(sc, *p1w.PAINT, yaw=10.0)

    def dist(self, t):
        return lerp(self.D0, self.D1, ss(0.0, self.dur, t))

    def camera(self, t):
        a = math.radians(10.0)
        x, y, z = p1w.PAINT
        hy = y + 2.6
        d = self.dist(t)
        return _cam([x + math.sin(a) * d, hy + 0.3, z + math.cos(a) * d], [x, hy, z], 30, 0.002)

    def eye_amt(self, t):
        breathe = 0.85 + 0.15 * math.sin((t - 0.5) * 5.0)
        flare = 0.5 * math.exp(-((t - 1.75) / 0.12) ** 2)
        return ss(0.1, 0.4, t) * breathe + flare

    def overlays(self, img, t, info):                # V3: darker than the square, but the monster's shape stays readable
        img = E.grade(img, 0.42, (10, 4, 8))
        img = E.tint(img, 0.35, (150, 40, 110))
        return E.eyes_glow(img, info["cam"], self.eyes, self.eye_amt(t), col=(255, 70, 170))


class PartTwo(Eyes):
    """V3 end card (user request): the monster stays and keeps glowing under a dark veil while 'PART 2' cross-fades in."""
    name, dur = "S28", 2.3

    def dist(self, t):
        return lerp(Eyes.D1, Eyes.D1 - 0.9, ss(0.0, self.dur, t))

    def eye_amt(self, t):
        return 0.85 + 0.15 * math.sin((t + Eyes.dur - 0.5) * 5.0)

    def overlays(self, img, t, info):                # the eyes stay bright on top of the veil, under the card text
        img = E.grade(img, 0.42, (10, 4, 8))
        img = E.tint(img, 0.35, (150, 40, 110))
        img = E.part2_card(img, ss(0.0, 0.7, t), t)
        return E.eyes_glow(img, info["cam"], self.eyes, self.eye_amt(t), col=(255, 70, 170))


SHOTS = [Games(), Whine(), Clock(), Midnight(), RedWindow(), Flip(), Fall(), After(), Eyes(), PartTwo()]
