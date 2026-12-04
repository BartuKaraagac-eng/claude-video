"""Optional cinematic sprint upgrade for EP001 V5.2.

Drop this file into ep001/ beside core.py. It reuses the approved minifigure rig,
Runner path model, custom r3d2 renderer and existing Cam/Light classes. It adds
no joints and does not modify character geometry or proportions.

Usage from a scene module (import path assumes ep001 is on sys.path):
    from cinematic_sprint import CinematicRunner, sprint_camera, sprint_light
    RUN = CinematicRunner(path, t0=0.0, speed=9.0, y=Y)
    light = sprint_light()
    # actors(): return [(mfig.TIKO, RUN.pose(t, face="determined"))]
    # camera(): return sprint_camera(RUN, t)

This is an opt-in replacement for a test shot, not a global replacement of Runner.
"""
from __future__ import annotations

import math
import numpy as np

from core import Runner, FWD, ease, clamp01
from r3d2 import Cam, Light


class CinematicRunner(Runner):
    """A more authored sprint profile while retaining the existing LEGO rig.

    Parameters are deliberately conservative because the approved rig has stiff
    one-piece legs and shoulder-pitch arms (no knees/elbows).
    """

    def __init__(self, path, t0=0.0, speed=9.0, y=0.0, *,
                 tau=0.24, stride=2.85, stride_min=1.15,
                 hop=0.46, fwd=14.0, ph0=0.0,
                 arm_amp=68.0, torso_twist=10.0, body_roll=2.0,
                 foot_lift=0.42, wrist_follow=7.0,
                 anticipation=0.16, impact_tilt=1.8, hop_power=8.0):
        super().__init__(path, t0=t0, speed=speed, y=y, tau=tau,
                         stride=stride, stride_min=stride_min, hop=hop,
                         fwd=fwd, ph0=ph0)
        self.arm_amp = float(arm_amp)
        self.torso_twist = float(torso_twist)
        self.body_roll = float(body_roll)
        self.foot_lift = float(foot_lift)
        self.wrist_follow = float(wrist_follow)
        self.anticipation = max(0.0, float(anticipation))
        self.impact_tilt = float(impact_tilt)
        # QC-driven change: the base hop (|sin|^1.5) keeps the body lifted ~70 % of the cycle, so the
        # sprint reads as a hop. A sharper profile keeps the body low at each touchdown and shortens flight.
        self.hop_power = float(hop_power)

    def pose(self, t, face="determined", hold_arm=None):
        p = super().pose(t, face=face, hold_arm=hold_arm)
        u = float(t - self.t0)

        # Pre-launch anticipation: a short, controlled compression/lean. The
        # figure remains on the original ground plane and uses only existing DOFs.
        if self.anticipation > 0.0 and -self.anticipation < u < 0.0:
            a = ease(clamp01((u + self.anticipation) / self.anticipation))
            p["lean"] = FWD(4.0 * a)
            p["ra"] = -12.0 * a
            p["la"] = 12.0 * a
            p["rh"] = 2.0 * a
            p["lh"] = -2.0 * a
            return p

        if u <= 0.0:
            return p

        v = float(np.interp(u, self._ts, self._v))
        ph = float(np.interp(u, self._ts, self._ph))
        ramp = ease(clamp01(u / 0.28))
        s, c = math.sin(ph), math.cos(ph)
        speed_mix = min(1.0, max(0.0, v / max(self.V, 1e-6)))

        # A little more shoulder drive than the baseline, but never a new elbow
        # bend or a change to the minifigure silhouette.
        arm = self.arm_amp * (0.90 + 0.10 * speed_mix)
        p["ra"] = -arm * s * ramp + 7.0 * ramp
        p["la"] =  arm * s * ramp + 7.0 * ramp
        if hold_arm == "r":
            p["ra"] = 0.45 * p["ra"] + 12.0
        elif hold_arm == "l":
            p["la"] = 0.45 * p["la"] + 12.0

        # Secondary wrist overlap: small counter-swing makes the hands feel less
        # locked to the upper arms. Keep amplitudes subtle for LEGO C-hands.
        p["rh"] = 18.0 * c * ramp + self.wrist_follow * math.sin(2.0 * ph + 0.35) * ramp
        p["lh"] = -18.0 * c * ramp - self.wrist_follow * math.sin(2.0 * ph + 0.35) * ramp

        # Torso counter-rotation and restrained side-to-side weight response.
        p["twist"] = -self.torso_twist * s * ramp
        p["hy"] = 5.5 * s * ramp
        p["roll"] = self.body_roll * s * ramp

        # A small secondary lean pulse adds force without making the head drift
        # far beyond the feet. FWD() preserves the project's sign convention.
        lean = self.fwd + 1.1 * math.cos(2.0 * ph - 0.25)
        p["lean"] = FWD(lean * ramp)

        # Body height: short flight, long contact (see hop_power).
        ramp_h = ramp * min(1.0, v / max(self.V, 1e-6)) ** 2
        p["y"] = self.y + self.hop * ramp_h * abs(s) ** self.hop_power
        p["airborne"] = p["y"] > self.y + 0.03

        # Slightly more readable toe/foot clearance in the swing phase. The
        # existing build() ground compensation remains responsible for sole fit.
        p["rlift"] = self.foot_lift * max(0.0, math.cos(ph)) * ramp
        p["llift"] = self.foot_lift * max(0.0, -math.cos(ph)) * ramp

        # A restrained landing accent around alternating contacts. No random
        # per-frame offsets: this is deterministic at any sample rate.
        phase_to_contact = (ph + math.pi / 2.0) % math.pi - math.pi / 2.0
        contact = math.exp(-((phase_to_contact / 0.24) ** 2))
        p["lean"] += FWD(self.impact_tilt * contact * ramp)
        return p


def sprint_camera(runner, t, *, side=15.0, height=6.2, trailing=0.0,
                  look_ahead=2.0, target_height=3.8, fov=39.0,
                  focus=None, ap=0.055):
    """Deterministic side-tracking camera that leads the runner slightly.

    `side` is the camera's lateral distance from the path; `trailing` moves it
    behind the runner. Keep these values fixed within a shot for stable framing.
    """
    d = min(max(runner.dist(t), 0.0), runner.L)
    x, z, yaw_deg = runner.at(d)
    a = math.radians(yaw_deg)
    forward = np.array([math.sin(a), 0.0, math.cos(a)])
    right = np.array([math.cos(a), 0.0, -math.sin(a)])
    root = np.array([x, runner.y, z], dtype=float)
    cam_pos = root + right * side - forward * trailing + np.array([0.0, height, 0.0])
    target = root + forward * look_ahead + np.array([0.0, target_height, 0.0])
    return Cam(cam_pos, target, fov=fov, focus=focus, ap=ap)


def sprint_light():
    """Warm key + cool fill + amber rim, tuned for glossy toy-plastic surfaces."""
    return Light(
        key=(-0.48, 0.72, 0.50), key_col=(1.0, 0.78, 0.52), key_i=3.15,
        fill=(0.72, 0.25, 0.62), fill_col=(0.48, 0.66, 1.0), fill_i=0.42,
        rim=(0.42, 0.50, -0.76), rim_col=(1.0, 0.58, 0.28), rim_i=1.35,
        sky=(0.25, 0.32, 0.48), ground=(0.22, 0.15, 0.10), amb_i=0.58,
        env_top=(0.28, 0.40, 0.68), env_hor=(0.72, 0.48, 0.30),
        env_bot=(0.12, 0.10, 0.09), exposure=0.76,
        fog=(0.58, 0.66, 0.82), fog_k=0.008,
        shadow_extent=26.0, shadow_res=2048)
