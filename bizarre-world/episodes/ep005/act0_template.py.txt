"""EP000 act 1 - example shots showing the patterns. Replace with the episode's own shots.

Rules (see SERIES.md): Tiko/Grandma/Dad/Sister designs are locked (mfig.py); only real minifig joints; V8 arm gestures via
gesture.Gesture + kit.stand; extras via kit.simple (they get subtle 'lively' motion automatically); camera via
kit.fig_plan (V9 director: frames the named figures) or kit.fixed for authored moves. One class per shot."""
import math

import numpy as np

from kit import *  # noqa: F401,F403  (TIKO, GRANDMA, DAD, SISTER, G (gestures), SE (sets), Mt/My/..., props P_*)
from kit import fig_plan, fixed, stand, simple, lerp, smooth
import kit
import stages
from stages import PATH_Y, WY

# ---------------------------------------------------------------- S01: Tiko introduces the rule (talking, one gesture)
SHRUG = G.Gesture([
    (0.15, 0.25, "smooth", dict(hpitch=-3, body_lean=G.FWD(-2))),
    (0.40, 0.22, "snap", dict(ra=30, la=30, rsplay=48, lsplay=48, rbend=82, lbend=82, rroll=-38, lroll=-38, rh=-30, lh=30, hroll=10)),
    (1.50, 0.40, "smooth", dict(ra=6, la=6, rsplay=22, lsplay=22, rbend=26, lbend=26, rroll=0, lroll=0, rh=0, lh=0, hroll=0)),
], t_end=3.0)


class S01(stages.YardShot):
    name, dur = "S01", 2.6

    def cast(self, t):
        # spans = talking mouth windows (shot-local seconds) - put them where the VO speaks
        p = stand(t, SHRUG, [(0.0, "smile"), (0.6, "confused")], x=0.0, y=PATH_Y, z=8.0, yaw=0, spans=[(0.2, 0.7), (0.9, 1.6)])
        return [(TIKO, p)]

    def plan(self, t, parts):
        return fig_plan(parts, ["tiko"], yaw=0, az=15, fill=0.72, tau=0.6)


# ---------------------------------------------------------------- S02: two-shot on the street, Grandma reacts
class S02(stages.StreetShot):
    name, dur = "S02", 3.0

    def cast(self, t):
        tk = stand(t, None, [(0.0, "smile"), (1.2, "laugh")], x=-4.0, y=WY, z=2.0, yaw=35)
        gm = simple(t, [(0.0, "smile"), (0.8, "wink")], x=4.0, y=WY, z=2.0, yaw=-35)
        gm["ra"] = 40 + 30 * smooth(min(1.0, t / 0.8))       # Grandma lifts her right arm
        return [(TIKO, tk), (GRANDMA, gm)]

    def plan(self, t, parts):
        return fig_plan(parts, ["tiko", "grandma"], yaw=0, az=10, fill=0.66, tau=0.6)


SHOTS = [S01(), S02()]
