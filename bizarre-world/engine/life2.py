"""Continuous Life Animation (System 1, 18.12.2026).

An additive micro-animation layer that runs on top of every primary action (authored pose, Act, walk, prop hold).
It never replaces the action, it only adds small signals:
  - breathing (chest, shoulders, head as one unit, irregular rate)
  - weight shifts (planted feet: the hips move over the feet, the head balances against it)
  - torso / shoulder drift, asymmetric hand play
  - irregular blinking (random intervals, double blinks, blinks on gaze shifts and on events)
  - situational gaze: look targets (a figure or a point), eyes lead the head, micro saccades
  - reactions to events (startle, notice, laugh, flinch, slump) with a per-character reaction delay
  - per-character parameters (energy, tempo, blink rate, posture) and per-character phases (no two figures in sync)
Safety rules: walking poses (_gait) only get head, eyes and blinks; a hand that holds a prop is never moved; planted
feet stay where they are (the hips move, the feet don't); `still` poses stay frozen (time-stop effects).
Deliberate stillness: shot.life2 "calm" windows reduce the layer to breathing + blinks.

Use: life2.install(SHOTS) in an episode's shots.py. A shot opts in with a class attribute
    life2 = dict(look={"tiko": "bill", "bill": (x, y, z)},          # gaze targets: figure name, point or fn(t)
                 events=[(t, "startle", (x, y, z), 1.0, ("tiko",))],  # (time, kind, where, strength, who or None=all)
                 calm={"tiko": [(t0, t1)]},                          # deliberate stillness windows
                 cfg={"bill": dict(energy=0.6)})                     # per-figure overrides
or `def life2_at(self, t)` returning such a dict. freeze_report(shot) checks the 5-frame freeze rule on the poses."""
import math
from functools import lru_cache

import numpy as np

import core
import mfig
import motion as M
import tiko_anim as TA

VERSION = 2   # 18.12. late: lean signs fixed (lean > 0 is BACK), splay starts from the figure, drift/floor knobs
FPS = 30

# ---------------------------------------------------------------- character table
# energy: overall amplitude | tempo: speed of the slow drifts | blink: mean seconds between blinks
# breath: (breaths per second, depth) | weight: hip travel of a weight shift | hands: wrist play (deg)
# posture: constant offsets that give the figure its body language | react: reaction delay (s)
BASE = dict(energy=1.0, tempo=1.0, blink=3.4, breath=(0.27, 1.0), weight=0.10, hands=4.0, gaze=1.0, react=0.22,
            posture={})
PERSONA = {
    "tiko": dict(energy=1.15, tempo=1.25, blink=2.9, breath=(0.31, 1.0), weight=0.12, hands=6.0, gaze=1.1, react=0.16),
    "kid": dict(energy=1.1, tempo=1.2, blink=3.0, breath=(0.32, 0.9), weight=0.11, hands=5.0, react=0.18),
    "adult": dict(energy=0.85, tempo=0.85, blink=3.8, breath=(0.24, 1.0), weight=0.09, hands=3.0, react=0.25),
    "grandma": dict(energy=0.7, tempo=0.7, blink=4.2, breath=(0.22, 0.9), weight=0.06, hands=2.5, react=0.32),
}
NAMED = {
    # the billionaire: slow, wide, chest out, chin up, few blinks (he has nothing to fear)
    "bill": dict(energy=0.8, tempo=0.7, blink=4.8, breath=(0.21, 1.2), weight=0.13, hands=2.0, gaze=0.8, react=0.34,
                 posture=dict(body_lean=2.5, hpitch=-4.0, rsplay=3.0, lsplay=3.0)),   # lean > 0 = back (chest out)
    "sister": dict(energy=1.2, tempo=1.35, blink=2.6, hands=6.0, react=0.27),
    "passer": dict(react=0.38),
}

CHEAT = 40.0                      # max angle between face and camera that a gaze turn may create (dialogue cheat)
CHANS = ("body_lean", "body_roll", "twist", "hy", "hpitch", "hroll", "ra", "la", "rh", "lh", "rbend", "lbend",
         "rsplay", "lsplay", "lean", "roll", "pelvis_x", "pelvis_z")


def cfg_for(name, persona, over=None):
    c = dict(BASE)
    c.update(PERSONA.get(persona, {}))
    c.update(NAMED.get(name, {}))
    if over:
        c.update(over)
    return c


def seed_of(name):
    return sum((i + 1) * ord(ch) for i, ch in enumerate(name)) % 997


def _h(i, s):
    return ((math.sin(i * 12.9898 + s * 78.233) * 43758.5453) % 1.0)


def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a))) if b > a else float(t >= b)
    return u * u * u * (u * (u * 6 - 15) + 10)


# ---------------------------------------------------------------- blinking
@lru_cache(maxsize=256)
def _blink_times(seed, mean, horizon=120.0):
    """Irregular blink onsets: gamma-like intervals (0.35..2.2 x mean), 15 % double blinks."""
    out, t, i = [], -3.0 + 3.0 * _h(0, seed), 1
    while t < horizon:
        out.append(t)
        if _h(i, seed + 3) < 0.15:                      # double blink
            out.append(t + 0.28 + 0.08 * _h(i, seed + 4))
        u = _h(i, seed + 1) * 0.6 + _h(i, seed + 2) * 0.4
        t += mean * (0.35 + 1.85 * u * u)
        i += 1
    return tuple(out)


def _lid(dt, dur=0.16):
    """Closure 0..1 for one blink started dt ago: fast close (40 %), slower open."""
    if dt < 0 or dt > dur:
        return 0.0
    c = dur * 0.4
    if dt < c:
        u = dt / c
        return u * u * (3 - 2 * u)
    u = (dt - c) / (dur - c)
    return 1.0 - u * u * (3 - 2 * u)


def blink(t, seed, mean, extra=()):
    v = 0.0
    for t0 in _blink_times(seed, round(mean, 2)):
        if t0 > t:
            break
        if t - t0 < 0.2:
            v = max(v, _lid(t - t0))
    for t0 in extra:                                      # reaction blinks / blinks on big gaze shifts
        if 0.0 <= t - t0 < 0.2:
            v = max(v, _lid(t - t0, 0.14))
    return v


# ---------------------------------------------------------------- geometry helpers
@lru_cache(maxsize=64)
def _head_h(fig_name):
    f = _FIGS.get(fig_name)
    if f is None:
        return 7.8
    import r3d2
    sc = r3d2.Scene()
    o = mfig.build(sc, f, core.pose(t=0.0))
    return float(o["Hm"][1, 3])


_FIGS = {}


class _NullScene:
    def __getattr__(self, k):
        return lambda *a, **kw: None


def head_point(f, p):
    _FIGS.setdefault(f.name, f)
    return np.array([p.get("x", 0.0), p.get("y", 0.0) + _head_h(f.name), p.get("z", 0.0)])


def _angles(src, dst, yaw):
    d = np.asarray(dst, float) - src
    hor = math.hypot(d[0], d[2]) + 1e-6
    yaw_w = math.degrees(math.atan2(d[0], d[2]))
    rel = (yaw_w - yaw + 180.0) % 360.0 - 180.0
    pitch = -math.degrees(math.atan2(d[1], hor))          # hpitch > 0 looks down
    return rel, pitch


# ---------------------------------------------------------------- reactions
REACT = {
    #            head pull  lean   shoulder  blink  look_for  hold   decay
    "startle": dict(pull=-6.0, lean=3.5, sh=7.0, look=1.0, hold=0.7, decay=0.9),
    "notice": dict(pull=0.0, lean=0.0, sh=0.0, look=1.0, hold=1.2, decay=0.8),
    "flinch": dict(pull=-9.0, lean=5.0, sh=10.0, look=0.4, hold=0.4, decay=0.6),
    "laugh": dict(pull=-8.0, lean=3.0, sh=4.0, look=0.0, hold=1.0, decay=0.6, bob=1.0),
    "slump": dict(pull=3.5, lean=-2.5, sh=-6.0, look=0.0, hold=99.0, decay=1.2),
    "lift": dict(pull=-3.0, lean=1.5, sh=3.0, look=1.0, hold=1.0, decay=0.8),
}


def _react(t, events, name, c, seed):
    """Sum of active reactions -> (offsets dict, gaze target or None, gaze weight, blink onsets)."""
    off = {k: 0.0 for k in ("hpitch", "body_lean", "sh", "bob")}
    tgt, gw, blinks = None, 0.0, []
    for i, ev in enumerate(events or ()):
        t0, kind, where, amp = ev[0], ev[1], ev[2], (ev[3] if len(ev) > 3 else 1.0)
        who = ev[4] if len(ev) > 4 else None
        if who and name not in who:
            continue
        R = REACT.get(kind, REACT["notice"])
        d = c["react"] * (0.8 + 0.4 * _h(i, seed + 9))     # per-character reaction delay
        ta = t0 + d
        if t < ta:
            continue
        blinks.append(ta + 0.02)
        u = t - ta
        att = ss(0.0, 0.12, u)                               # fast attack ...
        rel = 1.0 - ss(R["hold"], R["hold"] + R["decay"], u)  # ... hold, slow release (never snaps back)
        w = att * rel * amp
        over = 1.0 + 0.25 * math.exp(-((u - 0.16) / 0.07) ** 2)  # small overshoot right after the attack
        off["hpitch"] += R["pull"] * w * over
        off["body_lean"] += R["lean"] * w * over
        off["sh"] += R["sh"] * w * over
        if R.get("bob"):
            off["bob"] += w * R["bob"]
        if where is not None and R["look"] > 0:
            k = R["look"] * ss(0.0, 0.18, u) * rel
            if k > gw:
                tgt, gw = where, k
    return off, tgt, gw, blinks


# ---------------------------------------------------------------- the layer
def apply(f, p, t, ctx, others):
    """Adds the life layer to pose p of figure f (in place) and returns p."""
    if p.get("still"):
        return p
    name = f.name
    persona = M.persona_of(f)
    c = cfg_for(name, persona, (ctx.get("cfg") or {}).get(name))
    s = seed_of(name)
    walking = bool(p.get("_gait"))
    holds_r = bool(p.get("hold_r") or p.get("lock_r"))         # lock_*: a hand rests on a prop held by the other one
    holds_l = bool(p.get("hold_l") or p.get("lock_l"))
    authored_life = bool(p.get("_life") or p.get("_idle"))   # Act / simple poses already breathe
    calm = 0.0
    for a, b in (ctx.get("calm") or {}).get(name, ()):
        calm = max(calm, ss(a - 0.3, a, t) * (1 - ss(b, b + 0.3, t)))
    e = c["energy"] * (1.0 - 0.5 * calm) * float(ctx.get("amt", 1.0))
    ed = e * float(ctx.get("drift", 1.0))                     # slow random drifts (acting turns them down)
    floor = 1.0 if ctx.get("floor", True) else 0.0           # forced motion floor (off when an acting layer leads)
    tp = c["tempo"]

    def nz(k, rate):
        return M.noise(t, s + k, rate * tp)

    # breathing: irregular rate, chest + shoulders + head together (the existing layer may already breathe: top up only)
    rate, depth = c["breath"]
    rate_i = rate * (0.85 + 0.3 * _h(1, s))                      # own breathing rate and phase per character
    ph0 = ((s * 0.6180339887) % 1.0) / rate_i                    # (golden-ratio spacing: two figures rarely share a phase)
    br = M._breath(t + ph0, rate_i, s + 5) * depth * (0.45 if authored_life else 1.0) * (1.0 + 0.3 * calm)
    # weight shift: slow hold-and-move drift (not a sine)
    wsh = nz(20, 0.18) * 0.8 + nz(21, 0.45) * 0.2
    off, tgt, gw, rblinks = _react(t, ctx.get("events"), name, c, s)
    d = {k: 0.0 for k in CHANS}
    if not walking:
        d["body_lean"] += 0.55 * br * e + off["body_lean"]
        d["body_roll"] += 1.1 * wsh * ed
        d["twist"] += 1.6 * nz(22, 0.22) * ed
        if p.get("planted_knees") and "ankle_r" in p:       # feet stay, the hips travel over them
            d["pelvis_x"] += c["weight"] * wsh * ed
        else:
            d["roll"] += 0.5 * wsh * ed
        sh = 1.2 * br * e + off["sh"]                         # shoulders rise with the breath / with a startle
        if not holds_r:
            d["ra"] += 0.35 * sh + 1.4 * nz(30, 0.3) * e
            d["rsplay"] += 0.6 * sh
            d["rh"] += c["hands"] * nz(31, 0.5) * e
            d["rbend"] += 1.8 * nz(32, 0.27) * e
        if not holds_l:
            d["la"] += 0.35 * sh + 1.1 * nz(33, 0.24) * e
            d["lsplay"] += 0.6 * sh
            d["lh"] += 0.7 * c["hands"] * nz(34, 0.41) * e
            d["lbend"] += 1.4 * nz(35, 0.33) * e
        if off["bob"]:                                        # laughing: shoulder bob, irregular
            bob = off["bob"] * (0.6 + 0.4 * nz(36, 2.0))
            d["body_lean"] += 2.2 * bob * abs(math.sin(t * 15.0 + s))
            d["hpitch"] += -2.0 * bob * abs(math.sin(t * 15.0 + s + 0.4))
    d["hpitch"] += -0.6 * br * e + off["hpitch"] + 0.8 * nz(40, 0.35) * e
    # motion floor: the head drifts on a tiny ellipse (roll 1.2 deg, pitch 0.8 deg, ~0.3 Hz, own phase) - at every moment at
    # least one channel moves > 0.03 deg per frame, so no pose is ever numerically frozen (5-frame rule)
    phq = 2 * math.pi * 0.3 * (t + ph0) + 0.6 * M.noise(t + ph0, s + 95, 0.12)
    d["hroll"] += -0.9 * wsh * ed + 0.7 * nz(41, 0.3) * ed + 1.2 * math.cos(phq) * floor
    d["hpitch"] += 0.8 * math.sin(phq) * floor
    d["hy"] += 1.2 * nz(42, 0.25) * ed
    # posture offsets (body language) - eased in from t=0 so they never pop
    for k, v in c["posture"].items():
        if k in ("rsplay", "ra") and holds_r or k in ("lsplay", "la") and holds_l:
            continue
        d[k] = d.get(k, 0.0) + v

    # gaze: explicit target > event target > none (keep the authored look); eyes lead, the head follows to 70 %
    look_spec = (ctx.get("look") or {}).get(name)
    src = head_point(f, p)
    if callable(look_spec):
        look_spec = look_spec(t)
    yaw0 = p.get("yaw", 0.0)

    def _ang(spec):                                          # (rel, pitch) of one target spec, None = no target
        if spec is None:
            return None
        if isinstance(spec, str):
            q = others.get(spec)
            return _angles(src, head_point(*q), yaw0) if q is not None else None
        return _angles(src, np.asarray(spec, float), yaw0)

    eye_rel = None
    if isinstance(look_spec, dict):                          # a gaze change in progress (gaze_keys): blend the ANGLES,
        A, B = _ang(look_spec.get("a")) or (0.0, 0.0), _ang(look_spec.get("b")) or (0.0, 0.0)   # never the points
        wh, we = look_spec["w"], look_spec.get("we", look_spec["w"])
        aw = (A[0] + (B[0] - A[0]) * wh, A[1] + (B[1] - A[1]) * wh)
        eye_rel = (A[0] + (B[0] - A[0]) * we, A[1] + (B[1] - A[1]) * we)   # the eyes get there first
        ex_w = 0.0 if look_spec.get("a") is None and look_spec.get("b") is None else 1.0
    else:
        aw = _ang(look_spec)
        ex_w = 1.0 if aw is not None else 0.0
    lx0, ly0 = p.get("look") or (0.0, 0.0)
    w_ex = ex_w
    if w_ex or gw > 0.0:
        rel_w, pit_w = aw if aw is not None else (0.0, 0.0)
        rel_e = pit_e = 0.0
        if tgt is not None:
            rel_e, pit_e = _angles(src, tgt, yaw0)
        w = max(w_ex, gw)
        rel = (rel_w * w_ex * (1 - gw) + rel_e * gw) / max(1e-6, w_ex * (1 - gw) + gw)
        pit = (pit_w * w_ex * (1 - gw) + pit_e * gw) / max(1e-6, w_ex * (1 - gw) + gw)
        head = max(-55.0, min(55.0, 0.55 * rel * c["gaze"]))   # the eyes do the rest (face stays readable)
        tw = max(-12.0, min(12.0, 0.18 * rel)) if (not walking and not holds_r and not holds_l) else 0.0
        campos = ctx.get("_cam")
        if campos is not None and ctx.get("cheat", True):       # cheat to camera: head + torso turn never take the face
            cam_yaw = math.degrees(math.atan2(campos[0] - src[0], campos[2] - src[2]))   # more than CHEAT deg off the lens
            lim = ctx.get("cheat_deg", CHEAT)
            base = (yaw0 + p.get("hy", 0.0) + p.get("twist", 0.0) - cam_yaw + 180.0) % 360.0 - 180.0
            off = (yaw0 + head + tw + p.get("twist", 0.0) - cam_yaw + 180.0) % 360.0 - 180.0
            if abs(off) > lim and abs(off) > abs(base):           # only limit what the gaze adds, never the authored pose
                cut = abs(off) - max(lim, abs(base))
                ct = min(abs(tw), cut * abs(tw) / max(1e-6, abs(tw) + abs(head)))
                tw -= math.copysign(ct, tw) if tw else 0.0
                head -= math.copysign(cut - ct, off)
        d["hy"] += (head - p.get("hy", 0.0)) * w            # the head turns to the target (authored hy fades out)
        d["hpitch"] += max(-14.0, min(7.0, 0.4 * pit)) * w   # the head tips a little, the eyes go the rest (face stays visible)
        d["twist"] += tw * w
        er = eye_rel[0] if eye_rel is not None else rel
        ep = eye_rel[1] if eye_rel is not None else pit
        ex = max(-1.0, min(1.0, (er - head - tw) / 18.0))  # the eyes cover the rest
        ey = max(-1.0, min(1.0, -0.6 * ep / 14.0))
        lx0, ly0 = lx0 * (1 - w) + ex * w, ly0 * (1 - w) + ey * w
    # micro saccades: hold-and-jump, small (keeps a held stare alive)
    k = math.floor(t * (1.6 + 0.8 * _h(2, s)) + _h(3, s))
    sx = 0.10 * (2 * _h(k, s + 50) - 1)
    sy = 0.06 * (2 * _h(k, s + 51) - 1)
    p["look"] = (lx0 + sx * e, ly0 + sy * e)

    for kk, v in d.items():
        if v:
            if kk in ("rsplay", "lsplay") and kk not in p:          # no splay yet: start from the figure's own
                p[kk] = f.splay * (1.0 - 0.7 * min(1.0, max(0.0, p.get("ra" if kk[0] == "r" else "la", 0.0)) / 80.0))
            p[kk] = p.get(kk, 22.0 if kk.endswith("bend") else 0.0) + v
    if "pelvis_x" in d and d["pelvis_x"] and p.get("planted_knees") and "ankle_r" in p:
        p["pelvis_y"] = min(p.get("pelvis_y", 0.145), TA._pelvis_height(p["ankle_r"], p["ankle_l"], p["pelvis_x"],
                                                                         p.get("pelvis_z", 0.015), target=p.get("pelvis_y", 0.145)))

    # irregular blink (replaces the periodic engine blink: face_acting switches it off, mouth/brows stay identical)
    bl = blink(t, s, c["blink"], tuple(rblinks) + tuple((ctx.get("_extra_blinks") or {}).get(name, ())))
    p["blink"] = max(float(p.get("blink", 0.0) or 0.0), bl)
    if p.get("face_acting") is None and p.get("face"):
        F = mfig.face_params(p["face"], p.get("face2"), float(p.get("fw", 0.0) or 0.0))
        p["face_acting"] = {"brows": ((0.0, 0.0), (0.0, 0.0)), "mouth": (F["mo"], F["mw"], F["mc"], F["sk"])}
    p["_life2"] = True
    return p


def ctx_of(shot, t):
    ctx = dict(getattr(shot, "life2", None) or {})
    if hasattr(shot, "life2_at"):
        ctx.update(shot.life2_at(t) or {})
    return ctx


def actors(shot, base, t):
    cast = base(t)
    ctx = ctx_of(shot, t)
    try:
        ctx["_cam"] = np.asarray(shot.camera(t).pos, float)
    except Exception:                                          # no camera known (e.g. QC on poses only): no cheat
        ctx["_cam"] = None
    if ctx.get("off"):
        return cast
    others = {f.name: (f, p) for f, p in cast}
    out = []
    for f, p in cast:
        p = dict(p)
        if f.name not in ctx.get("skip", ()):
            apply(f, p, t, ctx, others)
        out.append((f, p))
    return out


def install(shots):
    """Wrap actors() of every shot class that has `life2` / `life2_at` (others stay untouched)."""
    done = set()
    for sh in (shots.values() if isinstance(shots, dict) else shots):
        cls = type(sh)
        if cls in done or not (hasattr(cls, "life2") or hasattr(cls, "life2_at")):
            continue
        done.add(cls)
        base = getattr(cls.actors, "_life2_base", cls.actors)

        def act(self, t, _b=base):
            return actors(self, lambda tt: _b(self, tt), t)
        act._life2_base = base
        cls.actors = act


# ---------------------------------------------------------------- QC: 5-frame freeze rule
def _vec(p):
    v = []
    for k in CHANS + ("x", "y", "z", "yaw", "blink"):
        x = p.get(k, 0.0)
        v.append(float(x) if isinstance(x, (int, float)) else 0.0)
    lk = p.get("look") or (0.0, 0.0)
    v += [10.0 * lk[0], 10.0 * lk[1]]                    # 0.1 look units ~ 1 deg
    return np.array(v)


def freeze_report(shot, fps=FPS, eps=0.03, max_run=5):
    """Per figure: longest run of frames in which no channel moved more than eps (deg / units). A run > max_run
    frames is a freeze (deliberate stillness is marked with p['still'] and skipped)."""
    n = int(round(shot.dur * fps))
    prev, run, worst, still = {}, {}, {}, {}
    for i in range(n):
        t = i / fps
        for f, p in shot.actors(t):
            nm = f.name
            if p.get("still"):
                still[nm] = still.get(nm, 0) + 1
                prev.pop(nm, None)
                run[nm] = 0
                continue
            v = _vec(p)
            if nm in prev and np.max(np.abs(v - prev[nm])) < eps:
                run[nm] = run.get(nm, 0) + 1
            else:
                run[nm] = 0
            worst[nm] = max(worst.get(nm, 0), run[nm] + 1 if nm in prev else 1)
            prev[nm] = v
    return {nm: dict(longest=w, ok=w <= max_run, still_frames=still.get(nm, 0)) for nm, w in worst.items()}


def sync_report(shot, fps=FPS, skip=()):
    """Correlation of the frame-to-frame motion of breathing / head channels between figures (high = they move in sync,
    which looks fake). skip: windows with a shared reaction to one event (that correlation is meant)."""
    n = int(round(shot.dur * fps))
    tr = {}
    for i in range(n):
        if any(a <= i / fps <= b for a, b in skip):
            continue
        for f, p in shot.actors(i / fps):
            tr.setdefault(f.name, {})[i] = np.array([p.get("body_lean", 0.0), p.get("hy", 0.0), p.get("hpitch", 0.0)])
    names = sorted(tr)
    out = {}
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            A, B = tr[names[a]], tr[names[b]]
            idx = [i for i in A if i - 1 in A and i in B and i - 1 in B]
            if len(idx) < 10:
                continue
            dA = np.array([A[i] - A[i - 1] for i in idx])
            dB = np.array([B[i] - B[i - 1] for i in idx])
            cs = [float(np.corrcoef(dA[:, j], dB[:, j])[0, 1]) for j in range(3) if dA[:, j].std() > 1e-6 and dB[:, j].std() > 1e-6]
            out[(names[a], names[b])] = round(max(cs), 2) if cs else 0.0
    return out


def gaze_keys(keys, turn=0.35, reflex=0.16):
    """Smooth gaze changes for `look`: keys = [(t, target)] or [(t, target, dur)] (target: figure name, point or None).
    Returns fn(t) for life2 look: the eyes arrive first (60 % of the turn time), the head eases in (smootherstep) with a
    small overshoot on fast (reflex) turns. A turn shorter than `reflex` s counts as a reflex. Replaces hard switches
    (which made the head jump ~150 deg in one frame - QC 18.12.)."""
    ks = [(k[0], k[1], k[2] if len(k) > 2 else turn) for k in keys]

    def fn(t):
        cur = ks[0][1]
        for i in range(1, len(ks)):
            t0, tgt, dur = ks[i]
            if t < t0:
                break
            u = (t - t0) / max(1e-3, dur)
            if u >= 1.0:
                cur = tgt
                continue
            ue = min(1.0, u / 0.6)
            we = ue * ue * (3 - 2 * ue)
            wh = u * u * u * (u * (u * 6 - 15) + 10)
            if dur <= reflex + 1e-6:
                wh += 0.06 * math.sin(math.pi * min(1.0, u * 1.25)) * (u > 0.5)
            return {"a": cur, "b": tgt, "w": wh, "we": we}
        return cur
    return fn
