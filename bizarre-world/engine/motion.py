"""V12 body language: one whole-body acting system with a movement personality per character.

Diagnosis 10.12.2026 (EP004T4 still read as mechanical, although the arms were asymmetric since V11):
  1. every figure moved with the same timing, weight and amplitude (one spring tuning, one ease for all)
  2. the arms moved alone: torso, head and weight never answered a gesture (no coupling between body parts)
  3. three unrelated layers drove the head (acting attitude, kit._actors_lively holds, scripted ss() ramps):
     yaw, pitch and roll jumped at different random times, with nothing to do with the arms or the eyes
  4. the idle was made of sines (core.idle, kit.lively, Act breathing on single joints): both arms swung like
     pendulums at the same rate, the body rocked periodically - the clearest 'machine' signal on a still figure
  5. rest poses were mirror images (both arms 0 deg, splay 20, bend 22)
  6. head turns were smoothstep ramps without lead, overshoot or eyes

V12 fixes it at the root (engine, not episodes):
  PERSONAS      timing (tempo, attack), weight (spring frequency, damping = overshoot), amplitude (energy),
                asymmetric relaxed rest pose, breathing, weight shifts, glances - per character (persona_of(fig))
  Act(keys)     gestures as before (lead arm, follow arm later and smaller, anticipation, moving holds), now in the
                persona's tempo/ease/weight, plus a COUPLING pass: arm motion drives torso lean/twist/roll, the
                head counters the torso (stays level, settles later) and dips into each gesture's beat
  life()        coordinated idle for EVERY figure (kit.simple + DShot.actors use it): one breath signal for chest,
                shoulders and head; slow weight shifts with the head counter-balancing; glances where eyes lead,
                the head follows with the persona's spring and holds - no sines on joints
  Lego limits   minifig arms work from the shoulder: elbow changes are damped (persona elbow), joint ranges soft-limited
Keys: (t, dur, pose) or (t, dur, kind, pose); kind is ignored. 'hy' (gaze) keeps its value (not scaled by energy).
The V11 version is kept as engine/motion_v11.py (EP004T4 uses it).
"""
import math

import numpy as np

import gesture as G

R2L = {"ra": "la", "rbend": "lbend", "rsplay": "lsplay", "rroll": "lroll", "rh": "lh"}
L2R = {v: k for k, v in R2L.items()}
INTENSITY = {"calm": 0.35, "nervous": 0.55, "scared": 0.75, "shock": 1.0, "joy": 0.85}
BODY = ("twist", "body_lean", "body_roll")
ARMS = ("ra", "la", "rbend", "lbend", "rsplay", "lsplay", "rroll", "lroll", "rh", "lh")
LIMITS = {"ra": (-45.0, 150.0), "la": (-45.0, 150.0), "rsplay": (-25.0, 65.0), "lsplay": (-25.0, 65.0)}

# energy: amplitude, tempo: duration scale, freq/zeta: spring weight (zeta < 1 overshoots), attack: ease skew (< 1 quick
# start + long settle = impulsive, > 1 = calm wind-up), follow/lag: second arm, settle: hold relaxes toward rest,
# elbow: elbow-change scale (shoulder does the work), couple: torso/head coupling, breath (Hz, depth),
# sway (deg, period s), glance (deg, mean period s, turn time s), rest: relaxed asymmetric offsets
PERSONAS = {
    "tiko": dict(energy=1.0, tempo=0.9, freq=1.0, zeta=0.74, attack=0.8, follow=0.72, lag=0.08, settle=0.22,
                 elbow=0.86, couple=1.0, breath=(0.31, 1.0), sway=(1.0, 3.2), glance=(9.0, 1.7, 0.16),
                 rest=dict(ra=5, la=1, rsplay=-4, lsplay=4, rbend=-8, lbend=5, rh=-7, lh=5, hroll=1.6, twist=2.0)),
    "grandma": dict(energy=0.58, tempo=1.35, freq=0.74, zeta=1.08, attack=1.2, follow=0.6, lag=0.17, settle=0.1,
                    elbow=0.78, couple=0.65, breath=(0.2, 0.8), sway=(0.45, 5.5), glance=(5.0, 3.4, 0.34),
                    rest=dict(ra=3, la=6, rsplay=2, lsplay=-2, rbend=4, lbend=-4, hroll=-1.2, hpitch=2.0)),
    "kid": dict(energy=0.88, tempo=0.97, freq=0.96, zeta=0.8, attack=0.86, follow=0.74, lag=0.09, settle=0.18,
                elbow=0.86, couple=0.9, breath=(0.28, 0.9), sway=(0.8, 3.6), glance=(8.0, 2.0, 0.2),
                rest=dict(ra=2, la=5, rsplay=-1, lsplay=2, rbend=2, lbend=-6, rh=4, lh=-3, hroll=-1.0, twist=-1.5)),
    "adult": dict(energy=0.74, tempo=1.1, freq=0.9, zeta=0.92, attack=1.0, follow=0.68, lag=0.12, settle=0.14,
                  elbow=0.82, couple=0.8, breath=(0.23, 0.85), sway=(0.6, 4.5), glance=(6.0, 2.6, 0.26),
                  rest=dict(ra=3, la=0, rsplay=1, lsplay=-2, rbend=-2, lbend=3, hroll=0.8, twist=1.0)),
}
PERSONAS["default"] = PERSONAS["adult"]
KIDS = ("kid", "nerd", "jock", "cheer", "goth", "sister", "mila", "bully")


def persona_of(fig_or_name):
    n = getattr(fig_or_name, "name", fig_or_name) or ""
    if n == "tiko":
        return "tiko"
    if n in ("grandma", "oma"):
        return "grandma"
    return "kid" if any(k in n for k in KIDS) else "adult"


def _h(n, seed):
    return ((math.sin(n * 12.9898 + seed * 78.233) * 43758.5453) % 1.0) * 2 - 1


def noise(t, seed, rate=0.7):
    """Smooth value noise in [-1, 1] (deterministic, no periodic look)."""
    x = t * rate + seed * 17.31
    i = math.floor(x)
    f = x - i
    u = f * f * f * (f * (f * 6 - 15) + 10)
    return _h(i, seed) + (_h(i + 1, seed) - _h(i, seed)) * u


def _soft(v, lo, hi):
    """Soft joint limit: linear inside, eases into the limit instead of a hard stop."""
    k = 0.15 * (hi - lo)
    if v > hi - k:
        return hi - k + k * math.tanh((v - hi + k) / k)
    if v < lo + k:
        return lo + k - k * math.tanh((lo + k - v) / k)
    return v


def _lp(x, tau, dt=G.DT):
    a = dt / (tau + dt)
    y = np.empty_like(x)
    acc = x[0]
    for i, v in enumerate(x):
        acc += a * (v - acc)
        y[i] = acc
    return y


def _breath(t, rate, seed):
    """One irregular breath signal (-1..1): the rate wanders slowly, so it never looks like a metronome."""
    ph = rate * t + 0.18 * noise(t, seed + 90, 0.15)
    return math.sin(2 * math.pi * ph)


def _glance(t, seed, period, turn):
    """Glance track (yaw, pitch in -1..1, eye lead): holds a target, then turns quickly; the eyes go first."""
    k, start = 0, -2.0
    while True:                                        # irregular hold lengths, deterministic per seed
        ln = period * (0.6 + 0.8 * (0.5 + 0.5 * _h(k, seed + 31)))
        if start + ln > t:
            break
        start += ln
        k += 1

    def tgt(i):
        if i % 3 == 2:                                 # every third glance comes back to the centre
            return 0.15 * _h(i, seed), 0.1
        return _h(i, seed), 0.5 * _h(i, seed + 7)
    a, b = tgt(k), tgt(k + 1)
    u = min(1.0, max(0.0, (t - start - (ln - turn)) / turn))
    s = u * u * u * (u * (u * 6 - 15) + 10)
    yaw = a[0] + (b[0] - a[0]) * s
    pitch = a[1] + (b[1] - a[1]) * s
    eu = min(1.0, max(0.0, (t - start - (ln - turn - 0.08)) / 0.06))     # eyes jump 80 ms before the head turns
    return yaw, pitch, (a[0] + (b[0] - a[0]) * eu) - yaw


def life(p, t, persona="default", seed=0, amt=1.0, busy=0.0, glances=True, whole=False, breath=True, arms=True, body=True):
    """Coordinated idle (adds to p): breathing (chest + shoulders + head as one), weight shifts with the head
    balancing against them, glances with the eyes leading. whole=True drives the figure's lean/roll (simple poses).
    arms: True / False / a tuple of the arms that may move ("ra", "la"); body=False keeps torso and figure still
    (a hand holds a prop: only head and eyes live, so the hand stays on the prop)."""
    P = PERSONAS.get(persona, PERSONAS["default"])
    rate, depth = P["breath"]
    b = _breath(t, rate, seed) * depth * amt
    sway, per = P["sway"]
    w = noise(t, seed + 40, 1.0 / per) * sway * amt
    tw = noise(t, seed + 41, 0.8 / per) * sway * amt
    lean, roll = ("lean", "roll") if whole else ("body_lean", "body_roll")
    if not breath:                                             # (already has a breathing idle, e.g. kit.simple)
        b = w = tw = 0.0
    arms = ("ra", "la") if arms is True else (arms or ())
    if not body:
        b = w = tw = 0.0
    p[lean] = p.get(lean, 0.0) + 0.45 * b
    p[roll] = p.get(roll, 0.0) + 1.3 * w
    p["twist"] = p.get("twist", 0.0) + 1.4 * tw
    if "ra" in arms:                                           # (only free, hanging arms)
        p["ra"] = p.get("ra", 0.0) + 0.9 * b + 0.8 * w
    if "la" in arms:
        p["la"] = p.get("la", 0.0) + 0.9 * b - 0.8 * w
    p["hpitch"] = p.get("hpitch", 0.0) - 0.4 * b
    p["hroll"] = p.get("hroll", 0.0) - 0.75 * w            # the head stays level against the weight shift
    p["hy"] = p.get("hy", 0.0) - 0.6 * tw
    if glances:
        g_amp, g_per, g_turn = P["glance"]
        q = (1.0 - min(1.0, busy)) * amt
        yaw, pitch, eyes = _glance(t, seed + 50, g_per, g_turn)
        p["hy"] += g_amp * yaw * q
        p["hpitch"] += 0.5 * g_amp * pitch * q
        lx, ly = p.get("look") or (0.0, 0.0)
        p["look"] = (lx + 1.6 * eyes * q + 0.25 * noise(t, seed + 60, 0.9), ly + 0.15 * noise(t, seed + 61, 0.7))
    if persona == "tiko":                                      # Tiko fidgets a little with his hands (impulsive kid)
        if "ra" in arms:
            p["rh"] = p.get("rh", 0.0) + 6.0 * amt * noise(t, seed + 70, 0.6)
        if "la" in arms:
            p["lh"] = p.get("lh", 0.0) + 4.0 * amt * noise(t, seed + 71, 0.5)
    return p


class Act:
    def __init__(self, keys, t_end, lead="r", amp=1.0, follow_amp=None, lag=None, seed=0, anticipate=True, settle=True,
                 body=True, breathe=1.0, tremble=None, persona="default", rest=None, glances=True, profile=None):
        P = self.P = PERSONAS.get(persona, PERSONAS["default"])
        self.persona = persona
        self.rest = dict(G.REST)
        for c, v in P["rest"].items():                    # relaxed, asymmetric rest of this character
            self.rest[c] = self.rest.get(c, 0.0) + v
        self.rest.update(rest or {})                       # a shot's own rest (e.g. holding a cup) wins
        self.seed, self.breathe, self.tremble, self.glances = seed, breathe, tremble or [], glances
        follow_amp = P["follow"] if follow_amp is None else follow_amp
        lag = P["lag"] if lag is None else lag
        amp = amp * P["energy"]
        ease = P["attack"]
        lead_set = set(R2L) if lead == "r" else set(L2R)
        mirror = R2L if lead == "r" else L2R
        cur = dict(self.rest)
        raw = sorted((k if len(k) == 3 else (k[0], k[1], k[3])) for k in keys)
        out = []
        for n, (t0, dur, pose) in enumerate(raw):
            sc = {}
            for c, v in pose.items():
                r = self.rest.get(c, 0.0)
                k = 1.0 if c in BODY or c == "hy" else amp
                if c in ("rbend", "lbend"):
                    k *= P["elbow"]
                v = r + (v - r) * k
                sc[c] = _soft(v, *LIMITS[c]) if c in LIMITS else v
            ld = {c: v for c, v in sc.items() if c in lead_set or (c not in R2L and c not in L2R)}
            fl = {c: v for c, v in sc.items() if c not in ld}
            fl = {c: cur[c] + (v - cur[c]) * follow_amp for c, v in fl.items()}
            arm_lead = [c for c in ld if c in lead_set and c in ("ra", "la")]
            big = max([abs(ld[c] - cur[c]) for c in arm_lead] or [0.0])
            d = dur * P["tempo"] * (0.85 + 0.3 * min(1.0, big / 100.0))      # bigger moves take a little longer
            if not fl and arm_lead:                     # one-arm key: the other arm reacts a little (secondary action)
                c = arm_lead[0]
                fl = {mirror[c]: cur[mirror[c]] + 0.12 * (ld[c] - cur[c])}
            if anticipate and big > 35:                 # anticipation: a small dip the other way, the head with it
                ta = 0.13 * P["tempo"] / P["freq"]
                pre = {c: cur[c] - 0.1 * (ld[c] - cur[c]) for c in arm_lead}
                pre["hpitch"] = cur.get("hpitch", 0.0) + 2.0
                out.append((t0 - ta, ta, ease, pre))
            out.append((t0, d, ease, ld))
            if fl:
                out.append((t0 + (lag if big > 25 else lag * 0.5), d * 1.15, ease, fl))
            cur.update(ld)
            cur.update(fl)
            nxt = raw[n + 1][0] if n + 1 < len(raw) else t_end + 1.0
            hold0 = t0 + d + 0.35
            if settle and nxt - hold0 > 0.5:            # moving hold: relax toward rest instead of freezing
                rel = {c: cur[c] + (self.rest.get(c, 0.0) - cur[c]) * P["settle"] for c in set(ld) | set(fl)
                       if c not in BODY and c != "hy" and c in self.rest}
                out.append((hold0, min(1.4, nxt - hold0), 1.15, rel))
                cur.update(rel)
        self.g = G.Gesture(out, t_end, rest=self.rest, profile=(P["freq"], P["zeta"] / 0.85))
        self._couple(body)

    def _couple(self, body):
        """Whole-body coordination from the arm curves: the torso answers the arms, the head counters the torso."""
        g, P, r = self.g, self.P, self.rest
        A = g.curves["ra"] - r["ra"]
        B = g.curves["la"] - r["la"]
        spd = np.abs(np.gradient(A, G.DT)) + np.abs(np.gradient(B, G.DT))          # deg/s of both shoulders
        eff = _lp(spd, 0.12)
        self.busy = np.clip(eff / 120.0, 0.0, 1.0)
        self.add = {}
        if not body:
            return
        k = P["couple"]
        raise_ = _lp((A + B) * 0.5, 0.22)
        diff = _lp(A - B, 0.28)
        beat = _lp(np.clip(np.gradient(eff, G.DT), 0, None), 0.1)                    # when a move accelerates
        lean = k * 0.03 * raise_                                                       # arms up -> chest opens back
        twist = k * np.clip(0.05 * diff, -6, 6)                                        # torso turns with the lead arm
        roll = k * np.clip(0.022 * diff, -2.5, 2.5)
        d = int(0.07 / G.DT)
        roll_d = np.r_[np.full(d, roll[0]), roll[:-d]]
        lean_d = np.r_[np.full(d, lean[0]), lean[:-d]]
        self.add = dict(body_lean=lean, twist=twist, body_roll=roll,
                        hroll=-0.6 * _lp(roll_d, 0.12),                                # head stays level, settles later
                        hpitch=-0.4 * _lp(lean_d, 0.12) + k * np.clip(beat / 900.0, 0, 3.0))   # small nod on the beat

    def sample(self, t):
        g = self.g
        p = g.sample(t)
        for c, arr in self.add.items():
            p[c] += float(np.interp(t, g.ts, arr))
        busy = float(np.interp(t, g.ts, self.busy))
        if self.breathe:
            life(p, t, self.persona, self.seed, amt=self.breathe, busy=busy, glances=self.glances)
        s = self.seed
        for a, z, amt in self.tremble:                  # fear tremble: small, irregular, fades in/out
            if a <= t <= z:
                w = min(1.0, (t - a) / 0.25, (z - t) / 0.25) * amt
                p["ra"] += 1.6 * w * noise(t, s + 11, 7.0)
                p["la"] += 1.6 * w * noise(t, s + 12, 6.3)
                p["hroll"] += 0.8 * w * noise(t, s + 13, 5.1)
        p["_life"], p["_busy"] = True, busy
        return p


def put(p, q, skip=()):
    """Copy an Act sample q into an existing pose p (every acting channel + eyes) and mark it as alive."""
    for c in list(G.CHANNELS) + ["look"]:
        if c in q and c not in skip and not c.startswith("pelvis"):
            p[c] = q[c]
    p["_life"] = True
    return p


def blend(p, q, w, chans=ARMS):
    """Blend an acting sample q over a base pose p (e.g. a walk) with weight w (0..1); w should itself ease."""
    for c in chans:
        if c in q:
            p[c] = p.get(c, 0.0) + (q[c] - p.get(c, 0.0)) * w
    return p
