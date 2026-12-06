"""V8 gesture layer for standing acting (talk beats, exaggerated manga posing).

Animators key *target* poses only. Each joint group then follows its targets
  1. a little later than the group before it (head/torso lead, shoulder, elbow, wrist trail = overlapping action),
  2. through a damped spring, so fast moves overshoot and settle (follow-through).
Anticipation is keyed explicitly: a small counter-move right before a big one.
Deterministic: the springs are integrated once on a fixed 1/240 s grid and sampled, so any frame renders identically."""
import math

import numpy as np

# group: (delay s, spring frequency Hz, damping ratio) - lower damping = more overshoot
GROUPS = {"head": (-0.03, 3.2, 0.62), "torso": (0.00, 2.6, 0.78), "shoulder": (0.035, 3.4, 0.58),
          "elbow": (0.075, 3.9, 0.50), "wrist": (0.115, 4.6, 0.42), "legs": (0.00, 3.0, 0.85)}
CHANNELS = {"hy": "head", "hpitch": "head", "hroll": "head",
            "twist": "torso", "body_lean": "torso", "body_roll": "torso", "pelvis_x": "legs", "pelvis_y": "legs",
            "ra": "shoulder", "la": "shoulder", "rsplay": "shoulder", "lsplay": "shoulder", "rroll": "shoulder", "lroll": "shoulder",
            "rbend": "elbow", "lbend": "elbow", "rh": "wrist", "lh": "wrist"}
REST = dict(hy=0.0, hpitch=0.0, hroll=0.0, twist=0.0, body_lean=0.0, body_roll=0.0, pelvis_x=0.0, pelvis_y=0.145,
            ra=0.0, la=0.0, rsplay=20.0, lsplay=20.0, rroll=0.0, lroll=0.0, rbend=22.0, lbend=22.0, rh=0.0, lh=0.0)
DT = 1 / 240


def _ease(u, kind):
    u = min(1.0, max(0.0, u))
    if kind == "snap":                 # fast out, long settle: the spring adds the overshoot
        return 1 - (1 - u) ** 4
    return u * u * (3 - 2 * u)          # smooth in/out


class Gesture:
    """keys: list of (t, duration, kind, {channel: value}) - the move starts at t and arrives after `duration`."""

    def __init__(self, keys, t_end, rest=None):
        self.rest = dict(REST, **(rest or {}))
        self.keys = sorted(keys, key=lambda k: k[0])
        self.ts = np.arange(-0.5, t_end + 0.5, DT)
        self.curves = {}
        for ch, grp in CHANNELS.items():
            delay, f, zeta = GROUPS[grp]
            target = np.array([self._target(ch, t - delay) for t in self.ts])
            w = 2 * math.pi * f
            x, v = target[0], 0.0
            out = np.empty_like(target)
            for i, g in enumerate(target):        # semi-implicit Euler, stable at 240 Hz for these frequencies
                v += (w * w * (g - x) - 2 * zeta * w * v) * DT
                x += v * DT
                out[i] = x
            self.curves[ch] = out

    def _target(self, ch, t):
        val = self.rest[ch]
        for t0, dur, kind, pose in self.keys:
            if ch not in pose or t < t0:
                continue
            u = _ease((t - t0) / max(dur, 1e-3), kind)
            val = val + (pose[ch] - val) * u
        return val

    def sample(self, t):
        return {ch: float(np.interp(t, self.ts, c)) for ch, c in self.curves.items()}


def talk_mouth(face_params, t, spans, rate=7.5):
    """Mouth override for speech: syllable flaps inside `spans` [(t0, t1)], closed in between."""
    mo, mw, mc, sk = (face_params[k] for k in ("mo", "mw", "mc", "sk"))
    for a, b in spans:
        if a <= t <= b:
            env = min(1.0, (t - a) / 0.06, (b - t) / 0.06)
            s = abs(math.sin(math.pi * rate * (t - a)))
            mo = max(mo, env * (0.10 + 0.42 * s * (0.75 + 0.25 * math.sin(t * 3.1))))
            mw = mw * (1 - 0.18 * env * s)
    return {"brows": ((0.0, 0.0), (0.0, 0.0)), "mouth": (mo, mw, mc, sk)}


# ------------------------------------------------------------------ the two test performances (local time 0..3 s)
def FWD(d):
    return -d


TALK = Gesture([
    # anticipation: a small breath in, shoulders back
    (0.10, 0.22, "smooth", dict(ra=-8, la=-8, body_lean=FWD(-3), hpitch=-4)),
    # "So listen..." open palms forward-out
    (0.32, 0.26, "snap", dict(ra=48, la=48, rsplay=34, lsplay=34, rbend=58, lbend=58, rroll=-22, lroll=-22,
                              rh=-20, lh=20, body_lean=FWD(4), hpitch=3, hroll=4)),
    # wind-up for the point (anticipation: right arm draws back)
    (0.92, 0.14, "smooth", dict(ra=24, rbend=105, rsplay=26, twist=-6, hy=-6)),
    # point to the side; left hand drops to the hip, elbow out
    (1.06, 0.18, "snap", dict(ra=78, rsplay=30, rbend=8, rroll=0, rh=0, twist=14, hy=18, hroll=-5,
                              la=8, lsplay=42, lbend=92, lroll=40, lh=0)),
    # shrug: palms up, head tilts
    (1.62, 0.24, "snap", dict(ra=30, la=30, rsplay=48, lsplay=48, rbend=82, lbend=82, rroll=-38, lroll=-38,
                              rh=-30, lh=30, twist=0, hy=0, hroll=10, hpitch=-6, body_lean=FWD(-2))),
    # beat: anticipation up ...
    (2.22, 0.12, "smooth", dict(ra=70, rbend=118, rsplay=24, rroll=-5, la=12, lsplay=24, lbend=40, lroll=0,
                                hroll=0, hpitch=-3, twist=-5)),
    # ... and the chop down on the stressed word
    (2.34, 0.12, "snap", dict(ra=36, rbend=42, hpitch=6, body_lean=FWD(4), twist=4)),
    # settle
    (2.62, 0.35, "smooth", dict(ra=6, la=2, rsplay=22, lsplay=22, rbend=26, lbend=24, rroll=0, rh=0, lh=0,
                                twist=0, hpitch=0, body_lean=0, hroll=0)),
], t_end=3.0)
TALK_SPANS = [(0.34, 0.86), (1.08, 1.50), (1.66, 2.10), (2.28, 2.70)]
TALK_FACES = [(0.0, "smile"), (1.62, "confused"), (2.22, "grin")]

POWER_POSE = Gesture([
    # anticipation: drop, wind up the trunk the other way, arms gather in, head down
    (0.06, 0.34, "smooth", dict(pelvis_y=-0.42, twist=-26, body_lean=FWD(10), body_roll=-4, hpitch=12, hy=-6,
                                ra=44, la=44, rbend=112, lbend=112, rroll=16, lroll=16, rsplay=24, lsplay=24)),
    # SNAP into pose 1: trunk whips round and back, right forearm over the brow, left arm flung low and out
    (0.44, 0.16, "snap", dict(pelvis_y=-0.05, pelvis_x=0.25, twist=34, body_lean=FWD(-11), body_roll=9,
                              hy=-24, hpitch=-8, hroll=-13,
                              ra=158, rsplay=40, rbend=62, rroll=22, rh=-25,
                              la=14, lsplay=62, lbend=12, lroll=-10, lh=35)),
    # held pose keeps living: slow drift deeper into the twist
    (0.70, 0.85, "smooth", dict(twist=40, hroll=-16, body_roll=11)),
    # anticipation for pose 2: coil the other way, right arm pulls back to the shoulder
    (1.62, 0.20, "smooth", dict(pelvis_y=-0.30, pelvis_x=-0.1, twist=22, body_lean=FWD(4), hy=-10, hpitch=4, hroll=-4,
                                ra=60, rbend=128, rsplay=20, rroll=10, rh=0,
                                la=24, lsplay=40, lbend=60, lroll=10, lh=0)),
    # SNAP into pose 2: point straight at the viewer, other hand on the hip, chin up
    (1.84, 0.14, "snap", dict(pelvis_y=0.0, pelvis_x=-0.25, twist=-8, body_lean=FWD(7), body_roll=-6,
                              hy=8, hpitch=-7, hroll=9,
                              ra=86, rsplay=10, rbend=4, rroll=0, rh=0,
                              la=-6, lsplay=64, lbend=92, lroll=38, lh=0)),
    (2.10, 0.85, "smooth", dict(twist=-11, hroll=11)),
], t_end=3.0)
POWER_POSE_FACES = [(0.0, "determined"), (0.44, "smug"), (1.84, "villain")]


def face_at(faces, t, blend=0.18):
    """(face, face2, fw) for a face timeline, blended over `blend` s at each change."""
    cur, prev, t_change = faces[0][1], None, -9.0
    for tc, f in faces:
        if t >= tc and f != cur:
            prev, cur, t_change = cur, f, tc
        elif t >= tc:
            cur = f
    if prev is not None and t - t_change < blend:
        return prev, cur, (t - t_change) / blend
    return cur, None, 0.0
