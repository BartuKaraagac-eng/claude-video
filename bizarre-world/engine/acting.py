"""Character Acting (System 3, 18.12.2026).

life2 keeps a figure alive (breath, blinks, gaze). This layer gives it intent: a performance authored like a key-frame
animator would do it, and played back with the classic principles built in.

  profile      per character body language: weight on one leg, asymmetric arms, head tilt, tempo, size of gestures
  moves        authored key lists with anticipation, the action, overshoot and settle (slow in / slow out through a
               monotone Hermite spline, no linear blends, no robot stops at every key)
  overlap      every body part has its own delay: hips lead, then torso, shoulders, head, elbows, wrists (or the head
               leads for attention moves); the arms also drag behind fast torso moves (follow-through)
  face         expression changes run feature by feature (brows first, then eyes, then mouth) over 0.3-0.8 s;
               a blink rides on a big change; weights allow a partial expression (e.g. 40 % shock)
  listen/talk  generators: listener nods and brow lifts at irregular moments while someone talks; talk beats
  weight       weight shifts are events (anticipate, transfer, overshoot, settle) - feet stay planted, the hips move
  arms         a clearance pass keeps every arm outside the torso and hips (the arms were inside the body before)
  intensity    every performance has a level (0.4 subtle .. 1 normal .. 1.8 comedy); the moves scale with it

Natural holds are allowed: during a hold only breath, blinks and the eyes move (no forced motion floor).

Use in a shot class:
    acting = dict(intensity=1.0,
                  tiko=dict(moves=[(0.3, "weight", dict(to=1)), (1.3, "startle", dict(amp=0.6))],
                            faces=[(0.0, "neutral"), (1.4, ("shock", 0.5), 0.3), (2.0, "serious", 0.6)],
                            talk=[(0.2, 1.3)], listen="sister"))
and acting.install(SHOTS) (after/instead of life2.install; life2 settings of the shot still apply)."""
import math
from functools import lru_cache

import numpy as np

import core
import mfig
import motion as M
import tiko_anim as TA
from r3d2 import Mt, Mx, My, Mz

VERSION = 2   # R3 18.12.: pose (key poses), gait_body, wave_high

# ---------------------------------------------------------------- channel groups and their overlap delays (s)
GROUP = {"pelvis_x": "hips", "pelvis_y": "hips", "roll": "hips", "lean": "hips", "y": "hips", "x": "hips", "z": "hips",
         "body_lean": "torso", "body_roll": "torso", "twist": "torso",
         "ra": "shoulder", "la": "shoulder", "rsplay": "shoulder", "lsplay": "shoulder", "rroll": "shoulder",
         "lroll": "shoulder",
         "hy": "head", "hpitch": "head", "hroll": "head",
         "rbend": "elbow", "lbend": "elbow", "rh": "wrist", "lh": "wrist", "rl": "hips", "ll": "hips"}
DELAY = {"body": dict(hips=0.0, torso=0.035, shoulder=0.055, head=0.075, elbow=0.095, wrist=0.13),
         "head": dict(head=0.0, torso=0.06, hips=0.10, shoulder=0.08, elbow=0.11, wrist=0.14)}

# ---------------------------------------------------------------- character profiles (body language)
# weight: which leg carries the weight (+1 left, -1 right); rest: asymmetric arm rest; tilt: head roll at rest
# tempo: > 1 faster moves; size: amplitude of gestures; react: reaction delay (s)
PROFILE = {
    "tiko": dict(tempo=1.15, size=1.0, react=0.14, weight=1, hips=0.20, tilt=-2.5, lean=-1.0,
                 rest=dict(ra=7.0, la=3.0, rbend=30.0, lbend=19.0, rh=-14.0, lh=8.0, rroll=16.0, lroll=14.0),   # R3: forearms turn in toward the thighs (+ = in)
                 splay=(22.0, 24.0)),
    "sister": dict(tempo=1.3, size=1.15, react=0.22, weight=-1, hips=0.0, tilt=4.0, lean=1.5,
                   rest=dict(ra=4.0, la=10.0, rbend=24.0, lbend=40.0, rh=10.0, lh=-18.0),
                   splay=(23.0, 21.0)),
    "bill": dict(tempo=0.75, size=1.2, react=0.32, weight=-1, hips=0.16, tilt=1.5, lean=3.5,
                 rest=dict(ra=-4.0, la=-2.0, rbend=14.0, lbend=16.0, rh=6.0, lh=-6.0),
                 splay=(27.0, 28.0)),
    "passer": dict(tempo=0.9, size=0.85, react=0.36, weight=1, hips=0.14, tilt=-1.0, lean=0.0,
                   rest=dict(ra=3.0, la=5.0, rbend=20.0, lbend=24.0, rh=-4.0, lh=6.0),
                   splay=(21.0, 22.0)),
    "adult": dict(tempo=0.9, size=0.9, react=0.28, weight=1, hips=0.15, tilt=-1.0, lean=0.0,
                  rest=dict(ra=3.0, la=4.0, rbend=20.0, lbend=24.0), splay=(21.0, 22.0)),
    "kid": dict(tempo=1.2, size=1.1, react=0.18, weight=-1, hips=0.15, tilt=2.0, lean=0.0,
                rest=dict(ra=5.0, la=4.0, rbend=24.0, lbend=26.0), splay=(22.0, 22.0)),
}


def profile_of(f):
    return PROFILE.get(f.name) or PROFILE[M.persona_of(f) if M.persona_of(f) in PROFILE else "adult"]


# ---------------------------------------------------------------- spline (slow in / slow out, no overshoot of its own)
def _hermite(keys, t):
    """keys: sorted [(t, v)]. Monotone cubic Hermite (Fritsch-Carlson): passes every key, eases into the first and
    last key, never invents a bump between two keys (overshoot only where an animator keyed it)."""
    n = len(keys)
    if n == 0:
        return 0.0
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    ts = [k[0] for k in keys]
    vs = [k[1] for k in keys]
    i = max(0, min(n - 2, int(np.searchsorted(ts, t, side="right")) - 1))
    d = [(vs[j + 1] - vs[j]) / max(1e-6, ts[j + 1] - ts[j]) for j in range(n - 1)]
    m = [0.0] * n
    for j in range(1, n - 1):
        if d[j - 1] * d[j] <= 0:
            m[j] = 0.0                                   # a turning point: the move stops there (slow in / out)
        else:
            m[j] = 2.0 / (1.0 / d[j - 1] + 1.0 / d[j])   # harmonic mean keeps it monotone
    h = ts[i + 1] - ts[i]
    u = (t - ts[i]) / h
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return h00 * vs[i] + h10 * h * m[i] + h01 * vs[i + 1] + h11 * h * m[i + 1]


# ---------------------------------------------------------------- the move library
# Each move returns (order, keys) with keys = [(dt, {channel: offset})]; the last key persists (an attitude stays until
# the next move changes it). Offsets are relative to the pose before the move. a = amplitude (intensity * size).
def _m_weight(a, to=1, planted=True, **_):
    """Weight transfer to the left (+1) or right (-1) leg: hips dip and go the other way first, travel, overshoot, settle;
    the shoulders counter-tilt, the head stays level."""
    s = float(to)
    if planted:
        X = 0.20 * s
        return "body", [(0.0, dict(pelvis_x=0.0, body_roll=0.0, hroll=0.0)),
                        (0.14, dict(pelvis_x=-0.05 * s, pelvis_y=-0.03, body_roll=0.6 * s)),
                        (0.42, dict(pelvis_x=X * 1.12, pelvis_y=-0.05, body_roll=-2.6 * s, hroll=1.8 * s)),
                        (0.62, dict(pelvis_x=X * 0.97, pelvis_y=-0.02, body_roll=-2.1 * s, hroll=1.2 * s)),
                        (0.80, dict(pelvis_x=X, pelvis_y=0.0, body_roll=-2.2 * s, hroll=1.3 * s))]
    return "body", [(0.0, dict(roll=0.0, rl=0.0, ll=0.0)), (0.14, dict(roll=-0.4 * s)),
                    (0.45, dict(roll=2.2 * s, body_roll=-1.6 * s, hroll=1.2 * s, rl=3.0 * s, ll=-2.0 * s)),
                    (0.75, dict(roll=1.9 * s, body_roll=-1.4 * s, hroll=1.0 * s, rl=2.6 * s, ll=-1.7 * s))]


def _m_startle(a, **_):
    """A sudden noise: no anticipation (it is a reflex) - shoulders up, chest back, arms pull in; then it lets go."""
    return "body", [(0.0, {}),
                    (0.09, dict(body_lean=6.0 * a, twist=-5.0 * a, ra=6 * a, la=6 * a, rsplay=-6 * a, lsplay=-6 * a, rbend=18 * a,
                                lbend=18 * a, pelvis_y=-0.06 * a, hpitch=-3 * a)),
                    (0.20, dict(body_lean=6.8 * a, twist=-6.0 * a, ra=7 * a, la=7 * a, rsplay=-7 * a, lsplay=-7 * a, rbend=22 * a,
                                lbend=22 * a, pelvis_y=-0.07 * a, hpitch=-4 * a)),
                    (0.70, dict(body_lean=3.5 * a, twist=-3.0 * a, ra=4 * a, la=4 * a, rsplay=-4 * a, lsplay=-4 * a, rbend=12 * a,
                                lbend=12 * a, pelvis_y=-0.03 * a, hpitch=-1.5 * a)),
                    (1.30, dict(body_lean=0.6 * a, twist=-0.5 * a, ra=1 * a, la=1 * a, rsplay=0.0, lsplay=0.0, rbend=3 * a,
                                lbend=3 * a, pelvis_y=0.0, hpitch=0.0))]


def _m_exhale(a, **_):
    """Relief / annoyance: chest drops, head sinks a little, comes back half."""
    return "body", [(0.0, {}), (0.18, dict(body_lean=1.0 * a, hpitch=-1.5 * a)),
                    (0.55, dict(body_lean=-3.0 * a, hpitch=4.0 * a, ra=-2 * a, la=-2 * a, pelvis_y=-0.04 * a)),
                    (1.0, dict(body_lean=-1.6 * a, hpitch=2.0 * a, pelvis_y=-0.02 * a))]


def _m_slump(a, **_):
    """Bad news: a held breath (stillness), then the air goes out - shoulders drop, chest caves, head sinks, knees give.
    It stays (an emotional state, not a reaction)."""
    return "body", [(0.0, {}), (0.10, dict(body_lean=1.2 * a, hpitch=-1.5 * a, pelvis_y=0.02 * a)),
                    (0.38, dict(body_lean=1.3 * a, hpitch=-1.6 * a, pelvis_y=0.02 * a)),     # held breath
                    (1.25, dict(body_lean=-5.5 * a, hpitch=6.5 * a, ra=-3 * a, la=-3 * a, rbend=-6 * a,
                                lbend=-6 * a, rsplay=-4 * a, lsplay=-4 * a, pelvis_y=-0.10 * a, hroll=-2.5 * a)),
                    (1.75, dict(body_lean=-5.0 * a, hpitch=6.0 * a, ra=-3 * a, la=-3 * a, rbend=-6 * a,
                                lbend=-6 * a, rsplay=-4 * a, lsplay=-4 * a, pelvis_y=-0.09 * a, hroll=-2.0 * a))]


def _m_nod(a, **_):
    """One listener nod: a small lift (anticipation), down, a smaller bounce, settle."""
    return "head", [(0.0, {}), (0.08, dict(hpitch=-1.2 * a)), (0.24, dict(hpitch=5.0 * a, body_lean=-0.6 * a)),
                    (0.40, dict(hpitch=-0.8 * a)), (0.56, dict(hpitch=0.6 * a)), (0.70, dict(hpitch=0.0))]


def _m_interest(a, **_):
    """Listening harder: head tilts and comes forward a little, brows go up (face side handles the brows)."""
    return "head", [(0.0, {}), (0.35, dict(hroll=5.0 * a, hpitch=-2.0 * a, body_lean=-1.6 * a)),
                    (0.55, dict(hroll=4.3 * a, hpitch=-1.6 * a, body_lean=-1.4 * a))]


def _m_laugh(a, hand="l", pumps=4, bend=95.0, **_):
    """A giggle with a hand to the mouth: inhale back (anticipation), fold forward, decaying shoulder pumps, settle
    into a proud little lean back. bend: forearm offset (R3 option: lower it for a figure whose rest bend is high)."""
    s = "l" if hand == "l" else "r"
    keys = [(0.0, {}), (0.14, dict(body_lean=3.0 * a, hpitch=-5.0 * a, pelvis_y=0.03 * a)),
            (0.38, {"body_lean": -6.0 * a, "hpitch": 4.0 * a, s + "a": 78.0, s + "bend": bend, s + "splay": 4.0,
                    s + "h": 25.0, "pelvis_y": -0.05 * a})]
    tt, amp = 0.38, 1.0
    for k in range(pumps):                                   # irregular, decaying pumps
        tt += 0.11 + 0.025 * ((k * 7) % 3)
        keys.append((tt, {"body_lean": (-8.5 + 3.0 * (k % 2)) * a * amp, "hpitch": (6.0 - 3.0 * (k % 2)) * a * amp,
                          s + "a": 78.0 + 6 * (k % 2), s + "bend": bend, s + "splay": 4.0, s + "h": 25.0,
                          "pelvis_y": -0.06 * a * amp}))
        amp *= 0.8
    keys += [(tt + 0.35, {"body_lean": 1.5 * a, "hpitch": -2.0 * a, s + "a": 30.0, s + "bend": 50.0, s + "splay": 2.0,
                          s + "h": 10.0, "hroll": 3.0 * a}),
             (tt + 0.75, {"body_lean": 1.2 * a, "hpitch": -1.0 * a, s + "a": 6.0, s + "bend": 10.0, s + "h": 0.0,
                          "hroll": 3.5 * a, "pelvis_y": 0.0, s + "splay": 0.0})]
    return "body", keys


def _m_belly_laugh(a, **_):
    """The big man's laugh: a slow inhale, head back, a hand on the belly, heavy pumps."""
    keys = [(0.0, {}), (0.25, dict(body_lean=3.0 * a, hpitch=-3.0 * a, pelvis_y=0.03)),
            (0.45, dict(body_lean=7.0 * a, hpitch=-11.0 * a, ra=30.0, rbend=80.0, rsplay=-4.0, rh=-20.0,
                        la=14.0 * a, lsplay=10.0 * a, lbend=20.0))]
    tt, amp = 0.45, 1.0
    for k in range(4):
        tt += 0.17 + 0.03 * (k % 2)
        keys.append((tt, dict(body_lean=(7.0 - 4.0 * (k % 2)) * a * amp + 2.0, hpitch=(-11.0 + 5.0 * (k % 2)) * a * amp,
                              ra=30.0, rbend=80.0, rsplay=-4.0, rh=-20.0, la=14.0 * a, lsplay=10.0 * a, lbend=20.0,
                              pelvis_y=-0.04 * (k % 2))))
        amp *= 0.85
    keys.append((tt + 0.5, dict(body_lean=3.5 * a, hpitch=-4.0 * a, ra=24.0, rbend=70.0, rsplay=-3.0, rh=-14.0,
                                la=6.0, lsplay=4.0, lbend=10.0, pelvis_y=0.0)))
    return "body", keys


def _m_take(a, jump=0.8, back=0.0, **_):
    """Comedy take: the reflex jump - the body leaves the ground, arms fly up and out (a Y, never across the head), head
    back; on landing the knees take the weight (dip), the arms follow through past the end pose and settle into a
    'whoa' (hands at chest height, open). Arm angles do not scale with the intensity (joint limits); the body does."""
    keys = [(0.0, {}),
            (0.06, dict(pelvis_y=-0.08, body_lean=-2.0 * a, ra=10, la=10, rbend=20, lbend=20)),        # tiny squash
            (0.20, dict(y=jump * a, z=-back * 0.6, pelvis_y=0.06, body_lean=7.0 * a, hpitch=-7.0 * a, ra=92,
                        la=98, rsplay=44, lsplay=46, rbend=18, lbend=20, rh=-30, lh=30)),
            (0.33, dict(y=jump * a * 0.85, z=-back * 0.9, pelvis_y=0.05, body_lean=6.0 * a, hpitch=-6.0 * a,
                        ra=98, la=102, rsplay=48, lsplay=50, rbend=14, lbend=16, rh=-30, lh=30)),
            (0.46, dict(y=0.0, z=-back, pelvis_y=-0.20 * a, body_lean=-2.5 * a, hpitch=4.0 * a, ra=58, la=62,
                        rsplay=30, lsplay=32, rbend=40, lbend=42, rh=-20, lh=22)),                        # landing
            (0.62, dict(y=0.0, z=-back, pelvis_y=-0.08 * a, body_lean=2.0 * a, hpitch=-2.0 * a, ra=30, la=34,
                        rsplay=14, lsplay=16, rbend=62, lbend=60, rh=-12, lh=14)),
            (0.90, dict(y=0.0, z=-back, pelvis_y=-0.10 * a, body_lean=3.0 * a, hpitch=-1.0, ra=22, la=26,
                        rsplay=24, lsplay=26, rbend=34, lbend=36, rh=-35, lh=38)),                   # open, palms out
            (1.30, dict(y=0.0, z=-back, pelvis_y=-0.08 * a, body_lean=3.6 * a, hpitch=-1.5, ra=18, la=22,
                        rsplay=24, lsplay=26, rbend=30, lbend=33, rh=-32, lh=34))]
    return "body", keys


def _m_hop_back(a, back=0.8, **_):
    """A small girl hops back, hands fly to the cheeks."""
    return "body", [(0.0, {}), (0.07, dict(pelvis_y=-0.05, body_lean=-2.0 * a)),
                    (0.27, dict(y=0.45 * a, z=-back * 0.6, body_lean=6.0 * a, hpitch=-6.0 * a, ra=95, la=95,
                                rbend=86, lbend=86, rsplay=6, lsplay=6, rh=-40, lh=40)),
                    (0.40, dict(y=0.0, z=-back, body_lean=-3.0 * a, hpitch=4.0 * a, ra=118, la=118, rbend=100,
                                lbend=100, rsplay=4, lsplay=4, rh=-55, lh=55)),
                    (0.55, dict(y=0.0, z=-back, body_lean=1.5 * a, hpitch=-2.0 * a, ra=110, la=110, rbend=96,
                                lbend=96, rsplay=5, lsplay=5, rh=-50, lh=50)),
                    (0.80, dict(y=0.0, z=-back, body_lean=0.8 * a, hpitch=-1.0 * a, ra=112, la=112, rbend=98,
                                lbend=98, rsplay=5, lsplay=5, rh=-52, lh=52))]


def _m_double_take(a, **_):
    """Glance (head only) ... looks away as if nothing happened ... snaps back, the body follows, arms open."""
    return "head", [(0.0, {}), (0.12, dict(hy=-18 * a)), (0.40, dict(hy=-20 * a)), (0.55, dict(hy=6 * a)),
                    (0.78, dict(hy=4 * a)),                                                     # looks away
                    (0.86, dict(hy=8 * a, hpitch=1.0)),                                         # anticipation
                    (0.98, dict(hy=-34 * a, hpitch=-5 * a, body_lean=5 * a, twist=-8 * a, ra=10, la=10, rsplay=8,
                                lsplay=8, rbend=30, lbend=30, pelvis_y=-0.05)),
                    (1.10, dict(hy=-30 * a, hpitch=-4 * a, body_lean=4 * a, twist=-7 * a, ra=14, la=14, rsplay=12,
                                lsplay=12, rbend=40, lbend=40, pelvis_y=-0.06)),
                    (1.40, dict(hy=-28 * a, hpitch=-3 * a, body_lean=3.5 * a, twist=-6 * a, ra=12, la=12, rsplay=11,
                                lsplay=11, rbend=36, lbend=36, pelvis_y=-0.05))]


def _m_talk_open(a, hand="r", beats=(), dur=1.1, **_):
    """Telling: the hand drops a touch (anticipation), opens out and forward; small down-beats on stressed words;
    the body leans into the story; at the end the hand returns (drag on the wrist)."""
    s = "r" if hand == "r" else "l"
    up = {s + "a": 30 * a, s + "splay": 18 * a, s + "bend": 55.0, s + "h": -35.0 if s == "r" else 35.0,
          "body_lean": -2.5 * a, "twist": (-5.0 if s == "r" else 5.0) * a}
    keys = [(0.0, {}), (0.10, {s + "a": -4.0, s + "bend": 10.0, "body_lean": 0.5}), (0.32, up)]
    for b in beats:
        if 0.34 < b < dur - 0.2:
            dn = dict(up)
            dn[s + "a"] = up[s + "a"] - 10 * a
            dn[s + "bend"] = up[s + "bend"] + 8
            keys += [(b - 0.06, dict(up)), (b + 0.05, dn), (b + 0.20, dict(up))]
    keys += [(dur, dict(up)), (dur + 0.25, {s + "a": 18 * a, s + "splay": 6 * a, s + "bend": 40.0,
                                            s + "h": -10.0 if s == "r" else 10.0, "body_lean": -0.8 * a}),
             (dur + 0.55, {s + "a": 0.0, s + "splay": 0.0, s + "bend": 0.0, s + "h": 0.0, "body_lean": 0.0,
                           "twist": 0.0})]
    keys.sort(key=lambda k: k[0])
    return "body", keys


def _m_proud(a, **_):
    """Pleased with himself: a little bounce up on the toes, chest out, head tilt, shoulders back."""
    return "body", [(0.0, {}), (0.10, dict(pelvis_y=-0.05)),
                    (0.26, dict(pelvis_y=0.10, body_lean=6.0 * a, hpitch=-7.0 * a, hroll=-6.0 * a, rsplay=6 * a,
                                lsplay=6 * a, ra=-6, la=-6)),
                    (0.44, dict(pelvis_y=-0.03, body_lean=4.8 * a, hpitch=-5.5 * a, hroll=-7.0 * a, rsplay=5 * a,
                                lsplay=5 * a, ra=-5, la=-5)),
                    (0.70, dict(pelvis_y=0.0, body_lean=5.0 * a, hpitch=-5.8 * a, hroll=-6.5 * a, rsplay=5 * a,
                                lsplay=5 * a, ra=-5, la=-5))]


def _m_wave(a, hand="l", dur=0.8, **_):
    """A wave while walking: the arm lifts out of its swing, the hand waves (decaying), drops back."""
    s = hand
    keys = [(0.0, {"_" + s: 0.0}), (0.18, {"_" + s: 1.0})]
    n = 4
    for k in range(n):
        keys.append((0.18 + (k + 0.5) * (dur - 0.35) / n, {"_" + s: 1.0, s + "h": (28 if k % 2 else -28) * a}))
    keys += [(dur - 0.12, {"_" + s: 1.0, s + "h": 0.0}), (dur + 0.12, {"_" + s: 0.0})]
    return "body", keys


def _m_shake(a, **_):
    """A tiny, tired head shake (no, no)."""
    return "head", [(0.0, {}), (0.16, dict(hy=-5 * a)), (0.36, dict(hy=4 * a)), (0.56, dict(hy=-2.5 * a)),
                    (0.80, dict(hy=0.0))]


def _m_shrug(a, **_):
    return "body", [(0.0, {}), (0.1, dict(pelvis_y=-0.03)),
                    (0.3, dict(ra=10 * a, la=10 * a, rsplay=12 * a, lsplay=12 * a, rbend=30, lbend=30, rh=-30, lh=30,
                               hroll=6 * a, body_lean=1.0)),
                    (0.65, dict(ra=8 * a, la=8 * a, rsplay=10 * a, lsplay=10 * a, rbend=26, lbend=26, rh=-25, lh=25,
                                hroll=5 * a)),
                    (1.0, dict(ra=0, la=0, rsplay=0, lsplay=0, rbend=0, lbend=0, rh=0, lh=0, hroll=2 * a))]


# ---------------------------------------------------------------- key poses (pose-to-pose, R3 18.12.2026)
# A key pose is a full attitude relative to the figure's rest (channels not named = 0 = back at rest). Body and head
# channels scale with the amplitude, arm angles never do (joint limits). Use the "pose" move to chain them.
ARM_ANGLE = ("ra", "la", "rsplay", "lsplay", "rbend", "lbend", "rh", "lh", "rroll", "lroll", "y", "z")
POSES = {
    "rest": {},
    # waiting / attention
    "peer": dict(body_lean=-3.0, twist=6.0, hpitch=-3.0, hroll=-1.5, pelvis_y=0.03),       # looks hard down the street
    "peer_r": dict(body_lean=-3.0, twist=-6.0, hpitch=-3.0, hroll=1.5, pelvis_y=0.03),
    "impatient": dict(body_lean=0.8, hroll=-6.0, hpitch=1.5, twist=2.0),                   # head sags to one side
    "sigh": dict(body_lean=-2.2, hpitch=4.0, hroll=-3.0, pelvis_y=-0.04, ra=-2.0, la=-2.0),
    # listening / telling
    "lean_in": dict(body_lean=-4.5, twist=5.0, hpitch=-1.0, hroll=4.0, pelvis_y=-0.02),    # leans toward the talker
    "lean_in_r": dict(body_lean=-4.5, twist=-5.0, hpitch=-1.0, hroll=-4.0, pelvis_y=-0.02),
    "tell_set": dict(body_lean=-2.5, twist=4.0, hroll=-2.0, pelvis_y=-0.02),               # hips lead into a story
    "tell_hit": dict(body_lean=-4.0, twist=7.0, hpitch=2.5, hroll=-3.0, pelvis_y=-0.04),   # the punchline (chin down)
    "chest_out": dict(body_lean=5.5, hpitch=-6.0, hroll=-5.0, pelvis_y=0.06, rsplay=4.0, lsplay=4.0, ra=-6.0,
                      la=-6.0),                                                            # proud: chest up, chin up
    # emotion (bad news)
    "puzzled": dict(hroll=7.0, hpitch=-1.5, body_lean=0.8, twist=-2.0),                    # "what?" head tilt
    "freeze": dict(body_lean=1.6, hpitch=-2.5, hroll=1.0, pelvis_y=0.03),                  # realization: still, up
    "deflate": dict(body_lean=-6.0, hpitch=9.0, hroll=-3.0, pelvis_y=-0.11, ra=-3.0, la=-3.0, rbend=-6.0,
                    lbend=-6.0),                                                           # shoulders down, head down
    # comedy
    "recoil": dict(body_lean=6.5, hpitch=-5.0, pelvis_y=-0.05, ra=24.0, la=26.0, rbend=78.0, lbend=80.0, rh=-30.0,
                   lh=30.0, rsplay=6.0, lsplay=6.0),                                       # hands to the chest
    "greedy": dict(body_lean=-7.0, hpitch=4.0, hroll=5.0, twist=6.0, pelvis_y=-0.06),      # leans toward the money
    "unimpressed": dict(body_lean=2.0, hpitch=-3.0, hroll=3.5),                            # chin up, eyes down at it
}


def _m_pose(a, seq=(), drift=0.12, **_):
    """Pose-to-pose: seq = [(dt, pose, hold)] - pose is a name in POSES or a dict. Each key is a full pose (channels it
    does not name return to rest); hold = a moving hold: the pose keeps settling by `drift` of its size, never dead.
    The figure passes through every key with slow-in / slow-out; overlap delays come from the body order (hips lead)."""
    items = []
    for it in seq:
        dt, pose = float(it[0]), it[1]
        hold = float(it[2]) if len(it) > 2 else 0.0
        P = dict(POSES[pose]) if isinstance(pose, str) else dict(pose)
        P = {k: (v if k in ARM_ANGLE else v * a) for k, v in P.items()}
        items.append((dt, P, hold))
    names = set()
    for _, P, _ in items:
        names |= set(P)
    keys = [(0.0, {k: 0.0 for k in names})]
    if items and items[0][0] <= 1e-6:            # 20.12.: a key at t=0 means "the shot STARTS in this pose": hold it from
        first = {k: items[0][1].get(k, 0.0) for k in names}   # before 0, so the overlap delays never sample rest -> no snap
        keys = [(-2.0, first)]
    for dt, P, hold in items:
        full = {k: P.get(k, 0.0) for k in names}
        keys.append((dt, full))
        if hold > 0:
            keys.append((dt + hold, {k: v * (1.0 - drift) for k, v in full.items()}))
    keys.sort(key=lambda k: k[0])
    return "body", keys


def _m_gait_body(a, fade=0.3, until=None, **_):
    """Walking with the whole body (R3): a weight channel that switches on the gait body in perform() - forward lean,
    shoulders counter-rotate against the stride, the torso rolls over the standing leg, the head stays level."""
    keys = [(0.0, {"_gait": 0.0}), (fade, {"_gait": min(1.5, a)})]
    if until is not None:
        keys += [(until, {"_gait": min(1.5, a)}), (until + fade, {"_gait": 0.0})]
    return "body", keys


def _m_wave_high(a, hand="r", dur=0.9, **_):
    """A wave up and out to the side (R3): the arm rises as a Y above the shoulder, outside every face, the forearm
    swings side to side (not a wrist twist), decaying; drops back. Use when the wave would cross another face."""
    s = hand
    up = 0.46                                               # 150 deg of arm: >= 14 frames (no pop)
    keys = [(0.0, {"_hi_" + s: 0.0}), (0.07, {"_hi_" + s: -0.04}), (up, {"_hi_" + s: 1.0})]
    n = 4
    for k in range(n):
        sw = (1.0 if k % 2 else -1.0) * (1.0 - 0.18 * k)
        keys.append((up + (k + 0.5) * (dur - up - 0.18) / n, {"_hi_" + s: 1.0, s + "splay": 9.0 * sw,
                                                              s + "bend": 12.0 * (1 + sw)}))
    keys += [(dur - 0.12, {"_hi_" + s: 1.0, s + "splay": 0.0, s + "bend": 0.0}), (dur + 0.36, {"_hi_" + s: 0.0})]
    return "body", keys


MOVES = dict(weight=_m_weight, startle=_m_startle, exhale=_m_exhale, slump=_m_slump, nod=_m_nod, interest=_m_interest,
             laugh=_m_laugh, belly_laugh=_m_belly_laugh, take=_m_take, hop_back=_m_hop_back,
             double_take=_m_double_take, talk_open=_m_talk_open, proud=_m_proud, wave=_m_wave, shake=_m_shake,
             shrug=_m_shrug, pose=_m_pose, gait_body=_m_gait_body, wave_high=_m_wave_high)
WAVE_POSE = dict(a=40.0, splay=62.0, bend=95.0)   # upper arm out sideways, forearm up: hand beside the head
WAVE_HIGH = dict(a=152.0, splay=30.0, bend=10.0)  # R3: arm straight up, hand beside the cap (A/B 18.12.: no face hit)
WAVE_POSES = {"": WAVE_POSE, "hi_": WAVE_HIGH}


# ---------------------------------------------------------------- tracks
@lru_cache(maxsize=512)
def _compiled(spec_key, tempo, size, inten, planted):
    """Compile one figure's moves into per-channel key lists (with the overlap delays)."""
    moves, = spec_key
    chans = {}
    for (t0, kind, kw) in moves:
        kw = dict(kw)
        amp = float(kw.pop("amp", 1.0)) * inten * size
        order, keys = MOVES[kind](amp, planted=planted, **kw)
        sp = 1.0 / tempo if kind not in ("talk_open", "wave", "wave_high", "pose", "gait_body") else 1.0   # authored timing
        dl = DELAY[order]
        names = set()
        for _, d in keys:
            names |= set(d)
        for ch in names:
            g = GROUP.get(ch.lstrip("_"), "wrist")
            dt0 = dl.get(g, 0.0) / tempo
            base_prev = chans.get(ch, [])
            prev = _hermite(base_prev, t0 + dt0) if base_prev else 0.0
            ks = []
            last = 0.0
            for dt, d in keys:
                last = d.get(ch, last if dt > 0 else 0.0)
                ks.append((t0 + dt0 + dt * sp, prev + last))
            # a new move starts from where the channel is (no pop): drop the old keys after its start
            chans[ch] = [k for k in base_prev if k[0] < ks[0][0] - 1e-6] + ks
    return chans


def _freeze(o):
    if isinstance(o, dict):
        return tuple(sorted((k, _freeze(v)) for k, v in o.items()))
    if isinstance(o, (list, tuple)):
        return tuple(_freeze(v) for v in o)
    return o


def _track_value(chans, ch, t):
    ks = chans.get(ch)
    return _hermite(ks, t) if ks else 0.0


# ---------------------------------------------------------------- faces (feature by feature)
def _face_key(k):
    if isinstance(k, tuple):
        return k[0], float(k[1])
    return k, 1.0


def _face_params_w(name, w):
    base = dict(mfig.FACE["neutral"])
    F = mfig.face_params(name)
    return {k: base.get(k, 0.0) + (F.get(k, 0.0) - base.get(k, 0.0)) * w for k in set(base) | set(F)}


# R3: acting-only expressions (parameter mixes of existing face features, no new artwork): a realization with the mouth
# shut (partial "shock"/"scared" show teeth in a close-up - QC 18.12.)
ACT_FACES = {"_wide": dict(eo=1.28, es=1.18, ba=-14.0, by=0.14, mc=-0.15, mo=0.0, mw=0.34, sk=0.0, pup=1.0)}
for _k, _v in ACT_FACES.items():
    mfig.FACE.setdefault(_k, _v)


FEAT = {"brows": (("ba", "by"), 0.0, 0.70), "eyes": (("eo", "es", "hap", "pup", "wob", "wink", "asym"), 0.05, 0.85),
        "mouth": (("mc", "mo", "mw", "sk", "chew", "round"), 0.10, 1.0)}


def face_state(faces, t):
    """faces: [(t, name | (name, weight), dur?)]. Returns per-feature parameter dicts and the blink onsets."""
    out = {}
    blinks = []
    states = []
    for i, k in enumerate(faces):
        tt, nm = k[0], k[1]
        dur = k[2] if len(k) > 2 else 0.45
        name, w = _face_key(nm)
        states.append((tt, _face_params_w(name, w), dur, name))
    for feat, (keys, lag, frac) in FEAT.items():
        cur = dict(states[0][1])
        for j in range(1, len(states)):
            tt, P, dur, _ = states[j]
            a = tt + lag * dur / 0.45
            u = min(1.0, max(0.0, (t - a) / max(0.05, dur * frac)))
            if u <= 0:
                break
            u = u * u * (3 - 2 * u)
            for kk in keys:
                cur[kk] = cur.get(kk, 0.0) + (P.get(kk, 0.0) - cur.get(kk, 0.0)) * u
        out[feat] = cur
    for j in range(1, len(states)):
        tt, P, dur, _ = states[j]
        P0 = states[j - 1][1]
        if abs(P.get("eo", 1) - P0.get("eo", 1)) + abs(P.get("ba", 0) - P0.get("ba", 0)) / 20 > 0.35:
            blinks.append(tt + 0.02)
    return out, blinks


def _apply_face(p, faces, t, talk=(), brow_beats=()):
    st, bl = face_state(faces, t)
    E, B, Mo = st["eyes"], st["brows"], st["mouth"]
    E = dict(E)
    E["round"] = Mo.get("round", 0.0)                       # round eyes and the round "o" mouth switch together
    # eyes through the engine face (it draws lids, round eyes, happy arcs): build a temporary entry
    eyes = {k: E.get(k, mfig.FACE["neutral"].get(k, 0.0)) for k in ("eo", "es", "hap", "round", "pup", "wob",
                                                                               "wink", "asym")}
    eyes.update(ba=0.0, by=0.0, mc=Mo.get("mc", 0.15), mo=Mo.get("mo", 0.0), mw=Mo.get("mw", 0.36),
                          sk=Mo.get("sk", 0.0))
    key = "_act_" + "_".join("%.3f" % eyes[k] for k in sorted(eyes))
    if key not in mfig.FACE:
        mfig.FACE[key] = eyes
    p["face"], p["face2"], p["fw"] = key, None, 0.0
    lift = B.get("by", 0.0)
    ang = B.get("ba", 0.0)
    for bt in brow_beats:                                   # brow flashes on stressed words / when interested
        u = t - bt
        if 0 <= u < 0.5:
            lift += 0.07 * math.sin(math.pi * u / 0.5) ** 2
            ang -= 5.0 * math.sin(math.pi * u / 0.5) ** 2
    mo, mw, mc, sk = Mo.get("mo", 0.0), Mo.get("mw", 0.36), Mo.get("mc", 0.15), Mo.get("sk", 0.0)
    rnd = Mo.get("round", 0.0)
    if 0.0 < rnd < 1.0:                                     # an "o" mouth closes before it changes shape: no toothy
        mo *= min(1.0, abs(rnd - 0.5) * 2.0) ** 1.5         # half-grin in the middle of shock -> calm (QC 18.12.)
    for a, b in talk:
        if a <= t <= b:
            x = t - a
            env = min(1.0, x / 0.06, (b - t) / 0.06)
            s = abs(math.sin(math.pi * (6.8 * x + 0.3 * math.sin(4.3 * x) + 0.17 * math.sin(9.1 * x))))
            mo = max(mo, env * (0.06 + 0.36 * s))
            mw *= 1 - 0.12 * env * s
    # brows: the engine adds 'lift' to by and 'tilt' (deg) to the angle (angle is mirrored per side: sg * ba)
    p["face_acting"] = {"brows": ((lift, -ang), (lift, ang)), "mouth": (mo, mw, mc, sk)}
    return bl


# ---------------------------------------------------------------- listener / talker generators
def listen_moves(spans, seed, start_delay=0.25):
    """Irregular nods while the other one talks (never on a fixed beat), plus brow beats."""
    out, brows = [], []
    for a, b in spans:
        tt = a + start_delay + 0.15 * M._h(1, seed)
        k = 0
        while tt < b - 0.1:
            if M._h(k, seed + 7) > -0.3:
                out.append((tt, "nod", dict(amp=0.55 + 0.35 * abs(M._h(k, seed + 3)))))
            else:
                brows.append(tt)
            tt += 0.55 + 0.35 * abs(M._h(k, seed + 11))
            k += 1
    return out, brows


# ---------------------------------------------------------------- arm clearance (arms outside the torso / hips)
TORSO_HW = (1.5, 1.95)          # torso half width at the top / bottom (tbox 3.0 / 3.9)
TORSO_HD = 0.95
HIP_HD = 0.81


def _arm_points(p, fig, sg, splay):
    k = "r" if sg < 0 else "l"
    ra = p.get("ra" if sg < 0 else "la", 0.0)
    S0 = Mt(sg * 1.5, 1.05, 0) @ Mx(-ra)
    U = S0 @ Mt(sg * 0.12, 0, 0) @ Mz(sg * splay) @ My(-sg * p.get(k + "roll", 0.0))
    E = U @ Mt(0, -1.2, 0)
    Fo = E @ Mx(-p.get(k + "bend", 22.0))
    pts = [(U @ np.array([0, -1.0, 0, 1.0]))[:3], (E @ np.array([0, 0, 0, 1.0]))[:3]]
    rad = [0.57, 0.56]
    for y in (-0.4, -0.75, -1.05):
        pts.append((Fo @ np.array([0, y, 0, 1.0]))[:3])
        rad.append(0.52)
    pts.append((Fo @ np.array([0, -1.55, 0, 1.0]))[:3])
    rad.append(0.5)
    return np.array(pts), np.array(rad)


def _clear(p, fig, sg, splay, margin):
    P, R = _arm_points(p, fig, sg, splay)
    x, y, z = np.abs(P[:, 0]), P[:, 1], np.abs(P[:, 2])
    hw = np.where(y > -1.6, TORSO_HW[0] + (TORSO_HW[1] - TORSO_HW[0]) * (1.6 - np.clip(y, -1.6, 1.6)) / 3.2, TORSO_HW[1])
    hd = np.where(y > -1.6, TORSO_HD, HIP_HD)
    inside = y > -2.45
    dx = x - hw - R
    dz = z - hd - R
    dy = -2.45 - y - R                                      # below the hips: clear
    dyu = y - 1.75                                          # above the shoulders: clear (the head is not tested)
    c = np.maximum(np.maximum(np.maximum(dx, dz), np.where(inside, -9.0, dy)), dyu)
    # the upper arm is seated in the shoulder (a real minifig arm overlaps the torso there): tolerance shrinks to the hand
    tol = np.array([0.12, 0.03, 0.0, 0.0, 0.0, 0.0])
    return float((c + tol).min()) - margin


def default_splay(fig, p, side):
    ra = p.get("ra" if side == "r" else "la", 0.0)
    return fig.splay * (1.0 - 0.7 * min(1.0, max(0.0, ra) / 80.0))


ARM_CAP = 42.0          # raised arms may splay up to this
ARM_REST_CAP = 28.0     # hanging arms: 28 deg looked right in the test (20 = pressed into the torso, 35 = too wide)


def arm_clearance(fig, p, margin=0.05, cap=None):
    """Raise the splay of each free arm just enough that it stays outside the torso and the hips (bisection)."""
    for sg, k in ((-1, "r"), (1, "l")):
        if p.get("hold_" + k) or p.get("lock_" + k):
            continue
        s0 = p.get(k + "splay")
        if s0 is None:
            s0 = default_splay(fig, p, k)
        ra = p.get("ra" if sg < 0 else "la", 0.0)
        cp = cap if cap is not None else ARM_REST_CAP + (ARM_CAP - ARM_REST_CAP) * min(1.0, max(0.0, ra - 20.0) / 60.0)
        if _clear(p, fig, sg, s0, margin) >= 0:
            p[k + "splay"] = s0
            continue
        lo, hi = s0, max(s0, cp)
        if _clear(p, fig, sg, hi, margin) < 0:
            p[k + "splay"] = hi
            continue
        for _ in range(14):
            mid = 0.5 * (lo + hi)
            if _clear(p, fig, sg, mid, margin) >= 0:
                hi = mid
            else:
                lo = mid
        p[k + "splay"] = hi
    return p


# ---------------------------------------------------------------- the layer
ARM_KEYS = ("ra", "la", "rsplay", "lsplay", "rbend", "lbend", "rh", "lh", "rroll", "lroll")


def perform(f, p, t, spec, inten, ctx):
    """Apply profile + moves + face of one figure to pose p (in place). Returns extra blink onsets."""
    prof = dict(profile_of(f))
    prof.update(spec.get("profile", {}))
    planted = bool(p.get("planted_knees") and "ankle_r" in p)
    walking = bool(p.get("_gait"))
    level = float(spec.get("intensity", inten))
    g_arm = -p.get("twist", 0.0) / 7.0 if walking else 0.0       # gait phase of walk_pose (twist = -7 * arm)
    g_osc = p.get("body_roll", 0.0) / 1.35 if walking else 0.0
    # 1) body language at rest (eased in from the authored pose; walking keeps its arms and hips)
    if not walking:
        for k, v in prof["rest"].items():
            if not (p.get("hold_r") or p.get("lock_r")) and k[0] == "r" or not (p.get("hold_l") or p.get("lock_l")) and k[0] == "l":
                p[k] = p.get(k, 22.0 if k.endswith("bend") else 0.0) * 0.35 + v
        if not (p.get("hold_r") or p.get("lock_r")):
            p["rsplay"] = prof["splay"][0]
        if not (p.get("hold_l") or p.get("lock_l")):
            p["lsplay"] = prof["splay"][1]
        w = prof["weight"]
        if planted:
            p["pelvis_x"] = p.get("pelvis_x", 0.0) + prof["hips"] * w
            p["body_roll"] = p.get("body_roll", 0.0) - 2.0 * w * (prof["hips"] / 0.2)
        else:
            p["roll"] = p.get("roll", 0.0) + 1.2 * w
            p["rl"] = p.get("rl", 0.0) + 2.5 * w
            p["ll"] = p.get("ll", 0.0) - 1.5 * w
            p["body_roll"] = p.get("body_roll", 0.0) - 1.0 * w
        p["hroll"] = p.get("hroll", 0.0) + prof["tilt"]
        p["body_lean"] = p.get("body_lean", 0.0) + prof["lean"]
    # 2) moves
    moves = list(spec.get("moves", ()))
    brows = list(spec.get("brow_beats", ()))
    if spec.get("listen_to"):
        lm, lb = listen_moves(spec["listen_to"], sum(map(ord, f.name)))
        moves += lm
        brows += lb
    moves.sort(key=lambda m: m[0])
    key = (_freeze(moves),)
    chans = _compiled(key, prof["tempo"], prof["size"], level, planted)
    wave = {}
    for ch in chans:
        v = _track_value(chans, ch, t)
        if ch.startswith("_"):
            wave[ch[1:]] = v
            continue
        if walking and GROUP.get(ch) in ("hips",) and ch not in ("y",):
            continue
        if ch in ("pelvis_x",) and not planted:
            p["roll"] = p.get("roll", 0.0) + 10.0 * v
            continue
        if ch == "pelvis_y" and not planted:
            continue
        side = ch[0] if ch in ARM_KEYS else None
        if side and (p.get("hold_" + side) or p.get("lock_" + side)):
            continue
        p[ch] = p.get(ch, 22.0 if ch.endswith("bend") else 0.0) + v
    for k in ("rbend", "lbend"):
        if k in p:
            p[k] = min(140.0, max(0.0, p[k]))
    for k, (lo, hi) in M.LIMITS.items():                     # soft joint limits (a big take stays inside them)
        if k in p:
            p[k] = M._soft(p[k], lo, hi)
    gw = wave.pop("gait", 0.0)
    if walking and gw > 0:                                   # R3 gait body: lean into the walk, shoulders against hips
        p["body_lean"] = p.get("body_lean", 0.0) - 5.5 * gw
        p["twist"] = p.get("twist", 0.0) - 9.0 * gw * g_arm
        p["body_roll"] = p.get("body_roll", 0.0) + 1.6 * gw * g_osc
        p["hroll"] = p.get("hroll", 0.0) - 1.8 * gw * g_osc
        p["hpitch"] = p.get("hpitch", 0.0) - 4.0 * gw
        p["hy"] = p.get("hy", 0.0) + 6.0 * gw * g_arm
        for sd, sg in (("r", -1.0), ("l", 1.0)):
            if not (p.get("hold_" + sd) or p.get("lock_" + sd)):
                p[sd + "a"] = p.get(sd + "a", 0.0) + 7.0 * gw * sg * g_arm
    for nm, w in wave.items():                               # wave: blend the arm out of the walk swing
        if w > 0:
            s = nm[-1]
            WP = WAVE_POSES.get(nm[:-1], WAVE_POSE)
            for k, v in (("a", WP["a"]), ("splay", WP["splay"]), ("bend", WP["bend"])):
                kk = s + k
                cur = p.get(kk, 22.0 if k == "bend" else 0.0)
                osc = _track_value(chans, kk, t) if nm.startswith("hi_") else 0.0   # the forearm swing rides on top
                p[kk] = cur + (v + osc - cur) * w
    # follow-through: the arms drag behind fast torso moves (overlapping action, also for authored poses)
    if not walking:
        dl = _track_value(chans, "body_lean", t - 0.09) - _track_value(chans, "body_lean", t)
        for s in ("r", "l"):
            if not (p.get("hold_" + s) or p.get("lock_" + s)):
                p[s + "a"] = p.get(s + "a", 0.0) + 0.55 * dl
                p[s + "h"] = p.get(s + "h", 0.0) + (1 if s == "l" else -1) * 0.8 * dl
    if planted and ("pelvis_x" in chans or "pelvis_y" in chans or not walking):
        tgt = p.get("pelvis_y", 0.145)
        p["pelvis_y"] = min(tgt, TA._pelvis_height(p["ankle_r"], p["ankle_l"], p.get("pelvis_x", 0.0),
                                                   p.get("pelvis_z", 0.015), target=tgt))
    # 3) face
    bl = []
    if spec.get("faces"):
        bl = _apply_face(p, spec["faces"], t, spec.get("talk", ()), brows)
    p["_acting"] = True
    return bl


def ctx_of(shot, t):
    c = dict(getattr(shot, "acting", None) or {})
    if hasattr(shot, "acting_at"):
        c.update(shot.acting_at(t) or {})
    return c


def actors(shot, base, t):
    import life2
    cast = base(t)
    A = ctx_of(shot, t)
    L = life2.ctx_of(shot, t)
    try:
        L["_cam"] = np.asarray(shot.camera(t).pos, float)
    except Exception:
        L["_cam"] = None
    L.setdefault("floor", False)                              # acting: no forced motion floor
    L.setdefault("drift", 0.35)                               # the slow random drifts give way to intent
    inten = float(A.get("intensity", 1.0))
    others = {f.name: (f, p) for f, p in cast}
    out = []
    for f, p in cast:
        p = dict(p)
        spec = A.get(f.name)
        extra_bl = []
        if spec is not None and not p.get("still"):
            extra_bl = perform(f, p, t, spec, inten, A)
            if p.get("face_acting") is not None:
                p["_face_set"] = True
        if not L.get("off") and f.name not in L.get("skip", ()):
            L["_extra_blinks"] = {f.name: extra_bl}
            life2.apply(f, p, t, L, others)
        if not p.get("still") and not p.get("_gait"):
            arm_clearance(f, p)
        elif p.get("_gait"):
            arm_clearance(f, p, margin=0.0)
        out.append((f, p))
    return out


def install(shots):
    """Wrap actors() of every shot class with an `acting` attribute (replaces the life2 wrapper there)."""
    done = set()
    for sh in (shots.values() if isinstance(shots, dict) else shots):
        cls = type(sh)
        if cls in done or not (hasattr(cls, "acting") or hasattr(cls, "acting_at")):
            continue
        done.add(cls)
        base = getattr(cls.actors, "_life2_base", None) or getattr(cls.actors, "_acting_base", None) or cls.actors

        def act(self, t, _b=base):
            return actors(self, lambda tt: _b(self, tt), t)
        act._acting_base = base
        act._life2_base = base
        cls.actors = act


# ---------------------------------------------------------------- QC
def clearance_report(shot, fps=30, step=3):
    """Worst arm clearance per figure over the shot (negative = an arm is inside the body)."""
    n = int(round(shot.dur * fps))
    worst = {}
    for i in range(0, n, step):
        for f, p in shot.actors(i / fps):
            if p.get("_gait"):
                continue
            for sg, k in ((-1, "r"), (1, "l")):
                if p.get("hold_" + k) or p.get("lock_" + k):
                    continue
                s = p.get(k + "splay")
                s = default_splay(f, p, k) if s is None else s
                c = _clear(p, f, sg, s, 0.0)
                worst[f.name] = min(worst.get(f.name, 9.0), round(c, 2))
    return worst


def hold_report(shot, fps=30, eps=0.03):
    """Longest stretch of frames with no body / head motion > eps (breath and eyes excluded): natural holds are
    fine - this only shows them; a hold > 1.5 s on a figure the scene is about is worth a look."""
    import life2
    n = int(round(shot.dur * fps))
    prev, run, worst = {}, {}, {}
    for i in range(n):
        for f, p in shot.actors(i / fps):
            v = life2._vec(p)
            nm = f.name
            if nm in prev and np.max(np.abs(v - prev[nm])) < eps:
                run[nm] = run.get(nm, 0) + 1
            else:
                run[nm] = 0
            worst[nm] = max(worst.get(nm, 0), run[nm] + 1)
            prev[nm] = v
    return {k: round(v / fps, 2) for k, v in worst.items()}


POP_CH = ("hy", "hpitch", "hroll", "twist", "body_lean", "body_roll", "ra", "la", "rsplay", "lsplay", "rbend", "lbend")


def pop_report(shot, fps=30, limit=None):
    """Largest frame-to-frame jump per figure and channel (deg). A head that turns > 9 deg in one frame without a
    reflex reads as a pop (QC 18.12.: 150 deg in one frame). Returns {figure: (channel, deg, time)} worst cases."""
    n = int(round(shot.dur * fps))
    prev, worst = {}, {}
    for i in range(n):
        t = i / fps
        for f, p in shot.actors(t):
            v = {k: float(p.get(k, 0.0) or 0.0) for k in POP_CH}
            if f.name in prev:
                for k in POP_CH:
                    d = abs(v[k] - prev[f.name][k])
                    if d > worst.get(f.name, ("", 0.0, 0.0))[1]:
                        worst[f.name] = (k, round(d, 1), round(t, 2))
            prev[f.name] = v
    return worst
