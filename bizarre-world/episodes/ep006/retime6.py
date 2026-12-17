"""V7 retime (13.12.): the producer's Adam take x1.2 leads, the shots follow (writers/7_vo_timing.md, timing_v7.json).

Each shot keeps its animation code; a piecewise-linear map new_t -> old_t (keypoints below) puts its key action on the word
that names it. sh.dur becomes the new length (frame-exact to the cut list); inside frame()/actors() the shot sees its old
dur and old time, so every ss(0, self.dur, t) camera move and every T_* beat stays intact. SFX/music cue times in
episode.py stay written in old shot time and are mapped with to_new(). B02 is dropped from the edit.
"""
import json
import os
from bisect import bisect_right

FPS = 30
_PLAN = json.load(open(os.path.join(os.path.dirname(__file__), "timing_v7.json")))
CUT = {n: (round(a * FPS) / FPS, round(b * FPS) / FPS) for n, a, b in _PLAN["cut"]}
NEW_DUR = {n: b - a for n, (a, b) in CUT.items()}
DROP = ["B02"]

# (new_t, old_t) keypoints; the last one is (new_dur, old_end). Comments: what lands on which word (new shot time).
KEYS = {
    "E01": [(0.0, 0.0), (0.4, 0.32), (None, 2.3)],                        # landing thud early, dragon shadow on "vanish"
    "E02": [(0.0, 0.45), (None, 2.45)],                                   # trimmed: roar on "comes back", valley turns on "where"
    "E03": [(0.0, 0.0), (None, 2.0)],                                     # x0.8: eyes open one by one until "packed"
    "E04": [(0.0, 0.0), (1.95, 1.6), (None, 2.38)],                       # sprint starts on "Except me"
    "F01": [(0.0, 0.0), (0.6, 0.32), (1.05, 0.78), (None, 1.15)],         # trip, hit the ground on "tripped"
    "F02": [(0.0, 0.0), (1.0, 1.35), (None, 2.75)],                       # imp picks the cap up, holds it out on "back"
    "F03": [(0.0, 0.0), (1.2, 0.95), (2.3, 1.55), (2.85, 1.95), (None, 2.45)],   # cap on at "thank", tear on "ground tore"
    "R01": [(0.0, 0.0), (0.42, 0.42), (None, 1.7)],
    "R02": [(0.0, 0.0), (None, 1.6)],
    "R03": [(0.0, 0.05), (1.29, 0.55), (None, 1.04)],                     # red flicker on "fell", hand pulls back, cut to the run
    "R04": [(0.0, 0.1), (None, 0.88)],                                    # "Not this time." over the run
    "R05": [(0.0, 0.0), (1.3, 0.95), (None, 3.68)],                       # clock, LEVEL UP on "level two"
    "M01": [(0.0, 0.0), (2.3, 1.55), (None, 2.77)],                       # push-ups slow down, FLOP on "how far could I go?"
    "M02": [(0.0, 0.08), (None, 1.62)],
    "M03": [(0.0, 0.0), (1.7, 1.5), (2.6, 2.5), (None, 3.93)],            # spoon on "spoon-feeding", $1 on "dollar"
    "M04": [(0.0, 0.0), (0.9, 0.55), (1.6, 1.05), (None, 1.6)],           # dog sees the badge, lies down on "passed the dog"
    "M05": [(0.0, 0.55), (0.85, 1.5), (None, 2.25)],                      # sister reads the level on "wasn't laughing"
    "M06": [(0.0, 0.05), (None, 1.05)],
    "M07": [(0.0, 0.5), (0.6, 1.3), (1.35, 1.9), (None, 2.4)],            # push fails, the pat on "friends"
    "M08": [(0.0, 0.0), (None, 3.73)],                                    # native 3.73 s now (t2b): LEVEL UP on "sixty-five"
    "C01": [(0.0, 0.1), (None, 1.15)],
    "C02": [(0.0, 0.0), (None, 1.1)],
    "C03": [(0.0, 0.0), (None, 1.3)],
    "B01": [(0.0, 0.0), (None, 1.94)],
    "K01": [(0.0, 0.2), (None, 3.7)],                                     # screens light up on "change anyone's level"
    "K02": [(0.0, 0.0), (None, 1.71)],
    "K03": [(0.0, 0.0), (None, 1.3)],
}


def _pts(sid):
    return [(NEW_DUR[sid] if a is None else a, b) for a, b in KEYS[sid]]


def to_old(sid, t):
    P = _pts(sid)
    xs = [p[0] for p in P]
    i = min(max(bisect_right(xs, t) - 1, 0), len(P) - 2)
    (a0, b0), (a1, b1) = P[i], P[i + 1]
    return b0 + (b1 - b0) * (t - a0) / (a1 - a0)


def to_new(sid, t):
    """Inverse map for old-time SFX/cues; None if the moment was cut away."""
    P = _pts(sid)
    for (a0, b0), (a1, b1) in zip(P, P[1:]):
        if min(b0, b1) - 1e-6 <= t <= max(b0, b1) + 1e-6 and b1 != b0:
            return a0 + (a1 - a0) * (t - b0) / (b1 - b0)
    return None


def remap_events(events):
    """episode.py lists (shot, old_dt, kind, ...): dt 0 stays on the cut; moments that were cut away are dropped."""
    out = []
    for ev in events:
        sid, dt = ev[0], ev[1]
        if sid in DROP:
            continue
        nt = 0.0 if dt == 0 else to_new(sid, dt)
        if nt is None or nt >= NEW_DUR[sid] - 0.02:
            continue
        out.append((sid, round(max(0.0, nt), 3)) + tuple(ev[2:]))
    return out


def install(shots_map, order):
    for sid in DROP:
        if sid in order:
            order.remove(sid)
    for sid in order:
        sh = shots_map[sid]
        old_dur = type(sh).dur
        cls = type(sh)

        def frame(t, _sh=sh, _sid=sid, _od=old_dur, _f=cls.frame):
            new = _sh.dur
            _sh.dur, _sh._rt = _od, True
            try:
                return _f(_sh, to_old(_sid, t))
            finally:
                _sh.dur, _sh._rt = new, False

        def actors(t, _sh=sh, _sid=sid, _od=old_dur, _a=cls.actors):
            if getattr(_sh, "_rt", False):
                return _a(_sh, t)
            new = _sh.dur
            _sh.dur = _od
            try:
                return _a(_sh, to_old(_sid, t))
            finally:
                _sh.dur = new

        sh.frame, sh.actors, sh._rt = frame, actors, False
        sh.dur = NEW_DUR[sid]
