"""V6: Tiko's new animation layer, taken over from the uploaded 'Tiko_Animationen_Claude' package.

walk_pose(): the articulated gait of Tiko_Gelenke_Gehen_Sprint.GelenkGang (knees, stance foot locked in the world,
heel strike / toe-off roll, smoothed trunk) driven by an existing core.Walker path, plus a closing step so the
walk ends with the feet together.
acting(): the reaction timing of Tiko_Mimik.Faces (face first, head follows with a delay and settles, one-sided
brows for confusion). It only acts on expression CHANGES (face -> face2), so steady poses stay exactly as in V5.2.
Both are pure functions of the pose / time, so freezes, re-renders and QC stay deterministic."""
import copy
import math
import numpy as np

import core  # noqa: F401  (sets up the import path)
import mfig
from arm_motion import arms
from core import pose, clamp01, ease, FWD

WALK_SPEED, WALK_STRIDE = 3.85, 1.36        # authored pair from Tiko_Gelenke_Gehen_Sprint (cadence is kept)
CONTACT, LIFT = 0.62, 0.42
CLOSE_DUR = 0.40                            # closing step after the path ends


def _bump(u):
    return math.sin(math.pi * clamp01(u)) ** 2


def _smooth(v):
    v = clamp01(v)
    return v * v * (3 - 2 * v)


RUN = dict(contact=.29, lift=.86, landing=0.0, release=-23.0, hip_z=.09)
WALK = dict(contact=CONTACT, lift=LIFT, landing=13.0, release=-15.0, hip_z=.015)


def _gait(d, stride, kin, run=False, sole=.62):
    """GelenkGang.actors for travelled distance d (body-local ankles, trunk and arm values); run=True: GelenkSprint
    (short ground contact, push-off, flight phase). sole: ankle -> sole bottom (Tiko .62 with his shoe sole, others .52)."""
    g = RUN if run else WALK
    contact = g["contact"]
    cycle = d / (2 * stride) + .12
    osc = math.cos(math.tau * (cycle - .10)) * kin
    arm = math.cos(math.tau * (cycle - .046)) * kin
    elbow = math.cos(math.tau * (cycle - .13)) * kin
    step = cycle % .5
    flight = .18 * _bump((step - contact) / (.5 - contact)) * kin if run else 0.0

    def ankle(side, phase):
        index = math.floor(phase)
        u = phase - index
        q = clamp01((u - contact) / (1 - contact))
        mark = 2 * stride * (index + contact / 2 - (.12 if side < 0 else .62))
        foot_world = mark + 2 * stride * _smooth(q)
        landing, release = g["landing"] * kin, g["release"] * kin
        if u < contact:
            pitch = landing * (1 - _smooth(u / (contact * .27))) + release * _smooth((u / contact - .62) / .38)
        else:
            pitch = release * (1 - _smooth(q / .54)) + landing * _smooth((q - .70) / .30)
        a = math.radians(-pitch)
        pivot = -.74 if pitch >= 0 else 1.20
        ry = -sole * math.cos(a) - pivot * math.sin(a)
        rz = -sole * math.sin(a) + pivot * math.cos(a)
        return [side * 1.03, -ry + g["lift"] * kin * _bump(q) + flight, foot_world - d + pivot - rz], -pitch

    right, pr = ankle(-1, cycle)
    left, pl = ankle(1, cycle + .5)
    return dict(right=right, left=left, pr=pr, pl=pl, osc=osc, arm=arm, elbow=elbow, step=step, contact=contact)


def stride_for(speed, run=False):
    """demo pairs: walk 1.36 @ 3.85, sprint 2.77 @ 12.1; other speeds raise cadence and stride together (sqrt)"""
    s0, v0 = (2.77, 12.1) if run else (WALK_STRIDE, WALK_SPEED)
    return s0 * math.sqrt(max(speed, 0.5) / v0)


def _pelvis_height(right, left, hip_x, hip_z, target=.145):
    lim = []
    for side, (fx, fy, fz) in ((-1, right), (1, left)):
        hor = math.hypot(fx - (side * .89 + hip_x), fz - hip_z)
        lim.append(fy + math.sqrt(max(0.0, 2.145 ** 2 - hor ** 2)) - mfig.LEG_L)
    a, b = lim
    reach = .5 * (a + b - math.hypot(a - b, .11))
    return .5 * (target + reach - math.hypot(target - reach, .075))


def walk_pose(walker, t, face="smile", sole=.62):
    """Articulated walk along `walker` (a core.Walker), gait of the uploaded GelenkGang (V7: demo stride/cadence)."""
    stride = stride_for(walker.speed)
    d = walker.dist(t)
    x, z, yaw = walker.at(d)
    if walker.floor_fn is not None:
        walker.y = walker.floor_y(d)
    kin = ease(clamp01(d / (0.5 * stride))) * ease(clamp01((walker.D - d) / (0.5 * stride)))
    kin = max(kin, 0.0)
    g = _gait(d, stride, max(kin, 0.35), sole=sole)     # feet keep their world marks while slowing; amplitudes ease
    right, left = g["right"], g["left"]
    # closing step: the rear foot comes up beside the front one, the trunk moves over both (front foot stays put)
    w = ease(clamp01((t - walker.t1) / CLOSE_DUR))
    shift = 0.0
    if t > walker.t1 - 1e-6 and w > 0:
        front, rear = (right, left) if right[2] >= left[2] else (left, right)
        shift = front[2] * w
        hy0 = rear[1]
        rear[2] = rear[2] + (front[2] - rear[2]) * w
        rear[1] = hy0 * (1 - w) + sole * w + 0.35 * _bump(w)          # visible lift on the way
        for a in (right, left):
            a[2] -= shift
            a[1] = a[1] * (1 - w) + sole * w if a is front else a[1]
        g["pr"] *= (1 - w); g["pl"] *= (1 - w)
    hip_x = -.065 * g["osc"]
    hip_z = .015
    height = _pelvis_height(right, left, hip_x, hip_z)
    yr = math.radians(yaw)
    p = pose(t=t, x=x + math.sin(yr) * shift, y=walker.y, z=z + math.cos(yr) * shift, yaw=yaw, face=face,
             planted_knees=True, sole_y=-sole, foot_pitch_r=g["pr"], foot_pitch_l=g["pl"],
             ankle_r=tuple(right), ankle_l=tuple(left), pelvis_x=hip_x, pelvis_y=height, pelvis_z=hip_z,
             twist=-7 * g["arm"], body_lean=FWD(2.5), body_roll=1.35 * g["osc"], hy=3 * g["arm"],
             ra=-18 * g["arm"], la=18 * g["arm"],
             rbend=27 - 12 * g["elbow"], lbend=27 + 12 * g["elbow"], rh=-12 * g["elbow"], lh=-12 * g["elbow"])
    p.update(arms(d, stride, kin))
    return p


def walk_contacts(walker):
    """Heel strikes of walk_pose (absolute times) + the closing step, for footstep sounds."""
    stride = stride_for(walker.speed)
    out, prev = [], None
    for i in range(int(walker.T * 500) + 2):
        t = walker.t0 + i / 500
        k = math.floor(walker.dist(t) / stride + .24)
        if prev is not None and k != prev:
            out.append(t)
        prev = k
    out.append(walker.t1 + CLOSE_DUR * 0.8)
    return out


# ---- facial acting (Tiko_Mimik timing) -------------------------------------------------------------------------
# head attitude per expression: (pitch, roll) in degrees, values from the reel's beats
ATTITUDE = {"confused": (9, 7), "shock": (-5, 0), "gasp": (-5, 0), "sad": (15, 7), "laugh": (-18, -4),
            "determined": (7, -4), "grin": (-5, -4), "smug": (-5, -4), "smile": (0, 0), "angry": (6, 3),
            "terror": (9, 4), "villain": (-9, -4), "wink": (-13, 7), "neutral": (0, 0), "chew": (-2, 0)}
ONESIDED = ("confused", "smug", "villain")


ATT_SCALE = 0.6      # V10.1: share of the expression's head attitude that the head keeps
ATT_DELAY = 0.06     # the head starts to follow the face this long after the change ...
ATT_DUR = 0.45       # ... and arrives smoothly over this time (no snap, no pop back)


def _att(face):
    return np.array(ATTITUDE.get(face, (0, 0)), float)


def attitude_track(faces, t):
    """V10.1: head attitude (pitch, roll) at time t from a face timeline [(t, face), ...]. Persistent and C1-smooth:
    every expression change eases the head from the old attitude to the new one, it never jumps or snaps back."""
    cur = faces[0][1]
    acc = _att(cur)
    for tc, f in faces[1:]:
        if f == cur:
            continue
        acc = acc + (_att(f) - _att(cur)) * ease(clamp01((t - tc - ATT_DELAY) / ATT_DUR))
        cur = f
    return ATT_SCALE * acc


def acting(p, faces=None, t=None):
    """Head follows the expression (V10.1: persistent, smoothly eased attitude - fixes the head twitch of V10, where the
    attitude was only added during the 0.18 s face blend and then dropped back). One raised brow for doubt. In place."""
    if p.get("no_acting") or p.get("_acted"):
        return p
    a, b, fw = p.get("face"), p.get("face2"), float(p.get("fw", 0.0) or 0.0)
    if faces is not None and t is not None:
        pitch, roll = attitude_track(faces, t)
    else:                                                # no timeline known: persistent blend, still no pop
        att = _att(a) if not b or fw <= 0 else _att(a) + (_att(b) - _att(a)) * ease(clamp01(fw))
        pitch, roll = ATT_SCALE * att
    p["hpitch"] = p.get("hpitch", 0.0) + float(pitch)
    p["hroll"] = p.get("hroll", 0.0) + float(roll)
    p["_acted"] = True
    if b and b != a and fw > 0.0 and b in ONESIDED:
        mouth = mfig.face_params(a, b, fw)
        p["face_acting"] = {"brows": ((.13 * fw, -9 * fw), (-.045 * fw, 5 * fw)),
                            "mouth": tuple(mouth[k] for k in ("mo", "mw", "mc", "sk"))}
    return p


def wrap_tiko(shot):
    """Apply acting() to Tiko's pose in every frame of a shot (instance-level, other figures untouched)."""
    orig = shot.actors

    def actors(t):
        out = []
        for f, p in orig(t):
            if isinstance(p, dict) and "_gait" in p:
                p = articulate(f, p)
            out.append((f, acting(p) if f is mfig.TIKO else p))
        return out
    shot.actors = actors
    return shot


# ---- V7: the same gait for every walking figure, the sprint for the robber, wider cameras ----------------------
ARM_KEYS = ("ra", "la", "rh", "lh", "twist", "hy", "lean", "roll", "y")
_orig_walker_pose = core.Walker.pose
_orig_walker_contacts = core.Walker.contacts


def _marked_pose(self, t, face="smile"):
    p = _orig_walker_pose(self, t, face)
    if not self.short and type(self) is core.Walker:
        p["_gait"] = (self, t, face)
        p["_orig"] = {k: p[k] for k in ARM_KEYS}
    return p


def _contacts(self):
    if self.short or type(self) is not core.Walker:
        return _orig_walker_contacts(self)
    return walk_contacts(self)


core.Walker.pose = _marked_pose
core.Walker.contacts = _contacts


def sole_of(fig):
    return .62 if fig.sole else .52


def articulate(fig, p):
    """Swap the old leg cycle of a Walker pose for the articulated gait; keep every offset the scene added on top
    (sneaking arms, carried load, head turns ...): new = gait value + (scene value - old gait value)."""
    p = dict(p)                                         # never touch a cached pose
    walker, t, face = p.pop("_gait")
    orig = p.pop("_orig")
    g = walk_pose(walker, t, face=p.get("face", face), sole=sole_of(fig))
    for k in ARM_KEYS:
        base = g.get(k, 0.0) if k != "y" else g["y"]
        p[k] = base + (p[k] - orig[k])
    for k in ("planted_knees", "sole_y", "foot_pitch_r", "foot_pitch_l", "ankle_r", "ankle_l", "pelvis_x", "pelvis_y",
              "pelvis_z", "body_lean", "body_roll", "rbend", "lbend"):
        p[k] = g[k]
    for side in ("r", "l"):
        key = side + "splay"
        p.setdefault(key, g[key] + fig.splay - 14.0)
        if p.get("hold_" + side) is not None:
            p[side + "a"] = orig[side + "a"] + (p[side + "a"] - g[side + "a"])
            p[side + "bend"] = 22.0
            p[side + "h"] = orig[side + "h"] + (p[side + "h"] - g[side + "h"])
            p.pop(key, None)
    # the scene's extra lean/roll (sneaking crouch ...) bends the trunk; tilting the root would swing the planted feet
    p["body_lean"] += p.pop("lean") - 0.0
    p["body_roll"] += p.pop("roll") - 0.0
    p["lean"], p["roll"] = 0.0, 0.0
    if t > walker.t1:                                   # closing step moves the trunk over the feet
        p["x"] += g["x"] - walker.at(walker.dist(t))[0]
        p["z"] += g["z"] - walker.at(walker.dist(t))[1]
    return p


def sprint_pose(runner, t, face="determined", hold_arm=None, sole=.52):
    """GelenkSprint on a core.Runner path: short ground contact, push-off, flight phase, pumping arms."""
    d = runner.dist(t)
    x, z, yaw = runner.at(min(d, runner.L))
    u = t - runner.t0
    v = float(np.interp(u, runner._ts, runner._v)) if u > 0 else 0.0
    kin = ease(clamp01(v / runner.V))
    stride = stride_for(runner.V, run=True)
    g = _gait(d, stride, max(kin, 0.2), run=True, sole=sole)
    a, b = g["right"], g["left"]
    hip_x, hip_z = -.065 * g["osc"], RUN["hip_z"]
    reach = _pelvis_height(a, b, hip_x, hip_z, target=(.13 + .14 * _bump((g["step"] - g["contact"]) / (.5 - g["contact"]))))
    arm = g["arm"]
    p = pose(t=t, x=x, y=runner.y, z=z, yaw=yaw, face=face, planted_knees=True, sole_y=-sole,
             foot_pitch_r=g["pr"], foot_pitch_l=g["pl"], ankle_r=tuple(a), ankle_l=tuple(b),
             pelvis_x=hip_x, pelvis_y=reach, pelvis_z=hip_z, twist=-7 * arm, body_lean=FWD(19 * kin),
             body_roll=1.35 * g["osc"], hy=3 * arm, ra=-51 * arm, la=51 * arm,
             rbend=39 - 12 * g["elbow"], lbend=39 + 12 * g["elbow"], rh=-12 * g["elbow"], lh=-12 * g["elbow"])
    p.update(arms(d, stride, kin, run=True))
    if hold_arm == "l":
        p["la"] = 0.45 * p["la"] + 12
    elif hold_arm == "r":
        p["ra"] = 0.45 * p["ra"] + 12
    p["airborne"] = min(a[1], b[1]) > sole + 0.03
    return p


# camera pull-back per shot: (factor, mode) - "d" dolly back along the view axis, "z" zoom out (interiors)
CAM_PULL = {"S01": (2.1, "d"), "S01B": (2.1, "d"), "S01C": (1.4, "d"), "S05": (1.8, "z"), "S07": (1.9, "z"), "S09": (1.7, "z"),
            "S10": (1.8, "z"), "S12": (2.9, "d"), "S13": (1.6, "d"), "S16": (1.9, "d"), "S20": (1.3, "d"), "S21": (1.3, "d"), "S19": (1.3, "d"),
            "S23": (1.7, "d"), "S24": (2.2, "d"), "S26": (1.35, "d"), "S27B": (1.2, "d"), "S29": (1.3, "d"),
            "S31": (1.5, "d")}


def pull_camera(shot):
    if shot.name not in CAM_PULL:
        return shot
    f, mode = CAM_PULL[shot.name]
    orig = shot.camera

    def camera(t):
        c = copy.copy(orig(t))
        if mode == "z":
            c.fpx = c.fpx / f
        else:
            fwd = c.M[2]
            c.pos = c.target - fwd * c.dist * f
            c.focus *= f
            c.dist *= f
        return c
    shot.camera = camera
    return shot


def sprint_contacts(runner, t_end):
    """foot strikes of sprint_pose up to t_end (for footstep sounds)"""
    stride = stride_for(runner.V, run=True)
    out, prev = [], None
    for i in range(int((t_end - runner.t0) * 500) + 1):
        t = runner.t0 + i / 500
        k = math.floor(runner.dist(t) / stride + .24)
        if prev is not None and k != prev:
            out.append(t)
        prev = k
    return out
