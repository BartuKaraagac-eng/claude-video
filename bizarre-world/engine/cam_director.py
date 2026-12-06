"""V9 camera director: authored intent in, smooth readable camera out.

Per frame the planner of the current segment says WHAT to show (subjects, framing mode, angle, fill).
The director turns that into a camera in four deterministic passes over the whole timeline:
  1. ideal camera from the real posed meshes (hair, hands and feet included), default 70 % frame height,
     15 deg off the subject's forward axis, 9:16 frame, fixed lens (no zoom pumping),
  2. obstacle detection: line-of-sight tests from the camera to head, hands, feet and chest against the set's
     solid boxes; a blocked view swings the camera around the subject in small steps (smallest change wins),
  3. smoothing: critically damped spring per segment (cuts reset it), so the camera eases like an operator,
  4. safety guard: if hair/hands/feet would leave the safe frame, the camera backs off - eased in *before*
     it is needed (look-ahead), so the guard never causes a jump.
Everything is precomputed on the frame grid, so any frame renders identically in any worker."""
import math

import numpy as np

import r3d2
from core import Cam, Scene, build

FILL, ANGLE, ELEV, FOV = 0.70, 15.0, 6.0, 36.0
MIN_CAM_Y = 0.9
SAFE_TOP, SAFE_BOTTOM, SAFE_SIDE = 0.05, 0.09, 0.07        # fraction of the frame kept clear (9:16, UI-safe bottom)


# ------------------------------------------------------------------ geometry helpers
def figure_parts(fig, p):
    """Posed mesh points of one figure, split into the parts the framing QC cares about."""
    sc = Scene()
    out = build(sc, fig, p, owner=fig.name)
    pts = {"all": [], "hair": [], "hand_r": [], "hand_l": [], "feet": [], "head": []}
    head = np.asarray(out["head"])
    allp = [pr[3].reshape(-1, 3) for pr in sc.prims]
    lo = min(a[:, 1].min() for a in allp)
    for pr in sc.prims:
        a = pr[3].reshape(-1, 3)
        c = a.mean(0)
        pts["all"].append(a)
        if pr[9] in (r3d2.MAT_HAIR, r3d2.MAT_MATTE) and c[1] > head[1] - 1.6:
            pts["hair"].append(a)
        elif np.linalg.norm(c - head) < 1.9:
            pts["head"].append(a)
        elif np.linalg.norm(c - out["hand_r"]) < 0.75:
            pts["hand_r"].append(a)
        elif np.linalg.norm(c - out["hand_l"]) < 0.75:
            pts["hand_l"].append(a)
        elif c[1] < lo + 0.9:
            pts["feet"].append(a)
    res = {k: (np.concatenate(v) if v else np.zeros((0, 3))) for k, v in pts.items()}
    res["head_c"] = head
    res["hand_c"] = (np.asarray(out["hand_r"]), np.asarray(out["hand_l"]))
    return res


def env_boxes(sc_env, min_top=0.35, max_extent=60.0):
    """Axis-aligned boxes of the set's solid parts (ground slabs and tiny details skipped)."""
    B = []
    for pr in sc_env.prims:
        a = pr[3].reshape(-1, 3)
        lo, hi = a.min(0), a.max(0)
        if hi[1] < min_top or (hi - lo).max() > max_extent or (hi - lo).max() < 0.25:
            continue
        B.append((lo, hi))
    return (np.array([b[0] for b in B]), np.array([b[1] for b in B])) if B else (np.zeros((0, 3)), np.zeros((0, 3)))


def blocked(cam_pos, points, boxes, pad=0.25):
    """Fraction of camera->point sight lines that pass through any box (slab test, vectorised)."""
    lo, hi = boxes
    if not len(lo):
        return 0.0
    if np.any(np.all((cam_pos > lo - 0.4) & (cam_pos < hi + 0.4), axis=1)):
        return 1.0                                             # camera inside (or brushing) solid set geometry
    hits = 0
    for q in points:
        d = q - cam_pos
        inv = 1.0 / np.where(np.abs(d) < 1e-9, 1e-9, d)
        t1 = (lo - pad - cam_pos) * inv
        t2 = (hi + pad - cam_pos) * inv
        tn = np.minimum(t1, t2).max(1)
        tf = np.maximum(t1, t2).min(1)
        if np.any((tn < tf) & (tf > 0.02) & (tn < 0.97)):
            hits += 1
    return hits / max(1, len(points))


def frame_ratio(cam, P):
    """How far the points reach into the safe area: <= 1 means inside (per side margins)."""
    pc = cam.cam(P)
    xy = cam.proj(pc)
    W, H = r3d2.W, r3d2.H
    rx = np.abs(xy[:, 0] - W / 2) / (W * (0.5 - SAFE_SIDE))
    up = (H / 2 - xy[:, 1]) / (H * (0.5 - SAFE_TOP))
    dn = (xy[:, 1] - H / 2) / (H * (0.5 - SAFE_BOTTOM))
    return float(max(rx.max(), up.max(), dn.max())), float(pc[:, 2].min())


def view_dir(yaw_deg, az_deg, elev_deg):
    """Unit vector from the target to the camera: az degrees off the subject's front axis, elev above."""
    a = math.radians(yaw_deg + az_deg)
    e = math.radians(elev_deg)
    return np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])


# ------------------------------------------------------------------ the director
class Director:
    """segments: list of (t0, t1, plan) - plan(t) -> dict(
         points=Nx3 subject points to frame, center=(x,y,z) aim point, yaw=deg subject front, az=deg, elev=deg,
         fill=0.70, fov=36, height=None (override framed height), tau=0.25 s spring, fixed=None (explicit (pos, target)))"""

    def __init__(self, segments, boxes, fps=30, look_ahead=0.5):
        self.fps = fps
        self.segments = segments
        n = int(round(segments[-1][1] * fps)) + 1
        self.ts = np.arange(n) / fps
        self.look_ahead = look_ahead
        extra = np.zeros(len(self.ts))
        for _ in range(3):                  # re-plan obstacle avoidance at the FINAL distance (spring + guard included)
            self._solve(boxes, extra)
            final_block = np.array([blocked(self.pos[k], self._plan(t).get("los", self._plan(t)["points"][:1]), boxes)
                                    for k, t in enumerate(self.ts)])
            self.final_occluded = final_block
            if not final_block.any():
                break
            extra = np.maximum(extra, self.guard)

    def _solve(self, boxes, extra):
        fps, look_ahead = self.fps, self.look_ahead
        pos, tgt, fov, occl, swing = [], [], [], [], []
        prev = 0.0
        for k, t in enumerate(self.ts):
            plan = self._plan(t)
            p, g, f, o, s = self._ideal(plan, boxes, extra[k], prev)
            prev = s
            pos.append(p); tgt.append(g); fov.append(f); occl.append(o); swing.append(s)
        pos, tgt, fov = np.array(pos), np.array(tgt), np.array(fov)
        self.ideal_occluded = np.array(occl)
        self.avoid_swing = np.array(swing)
        # pass 3: spring per segment
        seg_id = np.array([self._seg(t) for t in self.ts])
        self.seg_id = seg_id
        sp, st = pos.copy(), tgt.copy()
        for k in range(len(self.ts)):
            if k == 0 or seg_id[k] != seg_id[k - 1]:
                vp = np.zeros(3); vt = np.zeros(3)
                continue
            tau = self._plan(self.ts[k]).get("tau", 0.25)
            w = 2.0 / max(tau, 1e-3)
            dt = 1.0 / fps
            for arr, v, src in ((sp, vp, pos), (st, vt, tgt)):
                x = arr[k - 1]
                # velocity feed-forward: a subject moving at constant speed is followed without lag (no creeping
                # closer during a sprint), only changes of speed/direction are smoothed
                a_, b_ = k - 6, k + 6                               # robust velocity over +-0.2 s, same segment
                while seg_id[max(a_, 0)] != seg_id[k]:
                    a_ += 1
                while b_ >= len(seg_id) or seg_id[b_] != seg_id[k]:
                    b_ -= 1
                a_ = max(a_, 0)
                vs = (src[b_] - src[a_]) * fps / max(1, b_ - a_)
                a = w * w * (src[k] - x) + 2 * w * (vs - v)
                v += a * dt
                arr[k] = x + v * dt
        # pass 4: safety guard with look-ahead (extra distance along the view axis)
        need = np.zeros(len(self.ts))
        for k, t in enumerate(self.ts):
            plan = self._plan(t)
            if plan.get("fixed") is not None:          # authored fixed camera: no guard
                continue
            P = plan["points"]
            d = sp[k] - st[k]
            dist = np.linalg.norm(d)
            u = d / dist
            extra = 0.0
            for _ in range(30):
                cam = Cam(st[k] + u * (dist + extra), st[k], fov=fov[k], ap=0.0)
                r, zmin = frame_ratio(cam, P)
                if r <= 1.0 and zmin > 0.3:
                    break
                extra += 0.08 * dist
            need[k] = extra
        guard = need.copy()
        la = int(look_ahead * fps)
        for k in range(len(need)):                      # eased max over the next look-ahead window (same segment)
            for j in range(k + 1, min(len(need), k + la + 1)):
                if seg_id[j] != seg_id[k]:
                    break
                w = 0.5 - 0.5 * math.cos(math.pi * (1 - (j - k) / (la + 1)))
                guard[k] = max(guard[k], need[j] * w)
        for k in range(len(need)):                      # and ease back out over the look-ahead window
            for j in range(max(0, k - la), k):
                if seg_id[j] != seg_id[k]:
                    continue
                w = 0.5 - 0.5 * math.cos(math.pi * (1 - (k - j) / (la + 1)))
                guard[k] = max(guard[k], guard[j] * w * 0.999)
        self.guard = guard
        u = (sp - st) / np.linalg.norm(sp - st, axis=1)[:, None]
        self.pos = st + u * (np.linalg.norm(sp - st, axis=1) + guard)[:, None]
        self.pos[:, 1] = np.maximum(self.pos[:, 1], MIN_CAM_Y)           # never below a minifig's knee height
        self.tgt = st
        self.fov = fov

    def _seg(self, t):
        for i, (a, b, _) in enumerate(self.segments):
            if a - 1e-9 <= t < b - 1e-9:
                return i
        return len(self.segments) - 1

    def _plan(self, t):
        return self.segments[self._seg(t)][2](t)

    def _ideal(self, plan, boxes, extra=0.0, prev=0.0):
        if plan.get("fixed") is not None:
            pos, tgt = (np.asarray(v, float) for v in plan["fixed"])
            return pos, tgt, plan.get("fov", FOV), blocked(pos, plan.get("los", plan["points"][:1]), boxes), 0.0
        fov = plan.get("fov", FOV)
        P = plan["points"]
        c = np.asarray(plan["center"], float)
        h = plan.get("height") or float(np.ptp(P[:, 1]))
        dist = h / (2 * math.tan(math.radians(fov / 2)) * plan.get("fill", FILL))
        width = float(np.ptp(P[:, 0] if plan.get("width_axis", "x") == "x" else P[:, 2]))
        if plan.get("fit_width"):
            dist = max(dist, plan["fit_width"] / (2 * math.tan(math.radians(fov / 2)) * 9 / 16 * (1 - 2 * SAFE_SIDE)))
        dist_chk = dist + extra
        az0, el0 = plan.get("az", ANGLE), plan.get("elev", ELEV)
        los = plan.get("los", P)
        best = None
        # smallest change from the authored angle wins; ties go to the side used on the previous frame (hysteresis)
        # a swing already taken is kept while it stays clear (no back-and-forth hunting around an obstacle)
        prev_step, prev_de = (round(prev / 6) * 6, 8 if abs(prev - round(prev / 6) * 6) > 1 else 0) if prev else (0, 0)
        steps = sorted((0, 6, -6, 12, -12, 18, -18, 24, -24, 30, -30, 36, -36),
                       key=lambda s_: (s_ != prev_step, abs(s_), 0 if s_ * prev > 0 else 1))
        for step in steps:
            for de in ((prev_de, 8 - prev_de) if step == prev_step else (0, 8)):
                d = view_dir(plan["yaw"], az0 + step, el0 + de)
                pos = c + d * dist
                if blocked(c + d * dist_chk, los, boxes) > 0.0:
                    continue
                b = blocked(pos, los, boxes)
                if b == 0.0:
                    best = (pos, step + 0.3 * de)
                    break
            if best:
                break
        b0 = blocked(c + view_dir(plan["yaw"], az0, el0) * dist, los, boxes)
        if best is None:
            best = (c + view_dir(plan["yaw"], az0, el0) * dist, 0.0)
        return best[0], c, fov, b0, best[1]

    def camera(self, t):
        k = min(len(self.ts) - 1, max(0, int(round(t * self.fps))))
        return Cam(self.pos[k], self.tgt[k], fov=float(self.fov[k]), ap=0.035)
