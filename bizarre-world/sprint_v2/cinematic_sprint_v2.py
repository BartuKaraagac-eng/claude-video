"""Cinematic sprint V2 patch for EP001 V5.2 custom NumPy renderer.

This is an opt-in replacement for the earlier cinematic_sprint.py.
It deliberately preserves the approved Runner leg cycle and character rig.

Key fixes vs V1:
1) Camera now has a forward offset, so it sees the minifigure's +Z/front face
   instead of sitting almost exactly broadside to the path.
2) Runner defaults match the original Runner (speed=11, tau=.28, stride=2.7,
   stride_min=1.1, hop=.55, fwd=12) for fair A/B comparisons.
3) Anticipation is explicitly supported by starting the runner at t0 > 0;
   render the pre-roll interval [0, t0] to see it.
4) No leg-angle rewrite: the original, tested lower-body gait is retained.
5) Lighting uses a less orange environment horizon; floor material remains
   scene-owned and must be adjusted in the scene if it is still too orange.

Drop beside ep001/core.py as ep001/cinematic_sprint_v2.py.
"""
from __future__ import annotations

import math
import numpy as np

from core import Runner, FWD, ease, clamp01
from r3d2 import Cam, Light


class CinematicRunnerV2(Runner):
    """Cinematic upper-body polish while preserving the original sprint legs."""

    def __init__(
        self, path, t0=0.18, speed=11.0, y=0.0, *,
        tau=0.28, stride=2.7, stride_min=1.1, hop=0.55, fwd=12.0,
        ph0=0.4 * math.pi,
        arm_amp=66.0, arm_bias=8.0, torso_twist=9.0,
        body_roll=1.8, wrist_amp=5.0, head_counter=3.5,
        foot_clearance_add=0.025, impact_tilt=1.0,
        anticipation=0.18,
    ):
        super().__init__(
            path, t0=t0, speed=speed, y=y, tau=tau, stride=stride,
            stride_min=stride_min, hop=hop, fwd=fwd, ph0=ph0
        )
        self.arm_amp = float(arm_amp)
        self.arm_bias = float(arm_bias)
        self.torso_twist = float(torso_twist)
        self.body_roll = float(body_roll)
        self.wrist_amp = float(wrist_amp)
        self.head_counter = float(head_counter)
        self.foot_clearance_add = float(foot_clearance_add)
        self.impact_tilt = float(impact_tilt)
        self.anticipation = max(0.0, float(anticipation))

    def pose(self, t, face="determined", hold_arm=None):
        p = super().pose(t, face=face, hold_arm=hold_arm)
        u = float(t - self.t0)

        # Pre-roll only: this is visible when scene rendering starts before t0.
        # Keep the actual start instant at t0; do not shift the runner path.
        if self.anticipation > 0.0 and -self.anticipation <= u < 0.0:
            q = ease(clamp01((u + self.anticipation) / self.anticipation))
            # Compress into the start: restrained lean and arms drawn back.
            p["lean"] = FWD(2.0 + 2.0 * q)
            p["ra"] = -10.0 * q
            p["la"] = -10.0 * q
            p["rh"] = 2.0 * q
            p["lh"] = -2.0 * q
            p["roll"] = 0.0
            return p

        if u <= 0.0:
            return p

        v = float(np.interp(u, self._ts, self._v))
        ph = float(np.interp(u, self._ts, self._ph))
        ramp = ease(clamp01(u / 0.30))
        s, c = math.sin(ph), math.cos(ph)
        speed_mix = clamp01(v / max(self.V, 1e-6))

        # Keep parent rl/ll angles and phase untouched. Refine only arms/torso.
        arm = self.arm_amp * (0.92 + 0.08 * speed_mix)
        p["ra"] = -arm * s * ramp + self.arm_bias * ramp
        p["la"] =  arm * s * ramp + self.arm_bias * ramp

        if hold_arm == "r":
            p["ra"] = 0.45 * p["ra"] + 12.0
        elif hold_arm == "l":
            p["la"] = 0.45 * p["la"] + 12.0

        # Wrist follow-through is deliberately small for rigid LEGO C-hands.
        wrist = self.wrist_amp * math.sin(2.0 * ph + 0.30) * ramp
        p["rh"] = 18.0 * c * ramp + wrist
        p["lh"] = -18.0 * c * ramp - wrist

        # Torso counter-rotation and restrained lateral response.
        p["twist"] = -self.torso_twist * s * ramp
        p["hy"] = self.head_counter * s * ramp
        p["roll"] = self.body_roll * s * ramp

        # Preserve the base sprint's forward lean profile; add only a tiny pulse.
        base_lean = self.fwd + 1.5 * math.cos(2.0 * ph)
        p["lean"] = FWD(base_lean * ramp)

        # Preserve the original lift cycle and add only a tiny clearance amount.
        p["rlift"] += self.foot_clearance_add * max(0.0, math.cos(ph)) * ramp
        p["llift"] += self.foot_clearance_add * max(0.0, -math.cos(ph)) * ramp

        # Tiny contact accent; avoid large tilt spikes that destabilize the silhouette.
        phase_contact = (ph + math.pi / 2.0) % math.pi - math.pi / 2.0
        contact = math.exp(-((phase_contact / 0.30) ** 2))
        p["lean"] += FWD(self.impact_tilt * contact * ramp)
        return p


def sprint_camera_v2(
    runner, t, *, front=8.0, side=3.5, height=5.8,
    look_ahead=1.2, target_height=3.7, fov=42.0,
    focus=None, ap=0.045, side_sign=1.0,
):
    """Front-biased 3/4 tracking camera.

    The V1 camera used side=15 and no forward camera offset. Since face decals
    lie on the minifigure's +Z/front, that position viewed the figure nearly
    side-on and could reveal mostly hair/back. This places the camera in front
    of the character and slightly to one side.
    """
    d = min(max(runner.dist(t), 0.0), runner.L)
    x, z, yaw_deg = runner.at(d)
    a = math.radians(yaw_deg)
    forward = np.array([math.sin(a), 0.0, math.cos(a)], dtype=float)
    right = np.array([math.cos(a), 0.0, -math.sin(a)], dtype=float)
    root = np.array([x, runner.y, z], dtype=float)

    cam_pos = (
        root + forward * float(front)
        + right * (float(side) * float(side_sign))
        + np.array([0.0, float(height), 0.0])
    )
    target = root + forward * float(look_ahead) + np.array([0.0, float(target_height), 0.0])
    return Cam(cam_pos, target, fov=fov, focus=focus, ap=ap)


def sprint_light_v2():
    """Balanced warm key/cool fill; does not recolour the scene's floor material."""
    return Light(
        key=(-0.48, 0.72, 0.50), key_col=(1.0, 0.84, 0.68), key_i=2.85,
        fill=(0.72, 0.28, 0.62), fill_col=(0.56, 0.70, 1.0), fill_i=0.48,
        rim=(0.42, 0.50, -0.76), rim_col=(1.0, 0.62, 0.38), rim_i=1.20,
        sky=(0.34, 0.43, 0.58), ground=(0.20, 0.19, 0.18), amb_i=0.52,
        env_top=(0.30, 0.42, 0.66), env_hor=(0.48, 0.48, 0.50),
        env_bot=(0.13, 0.14, 0.17), exposure=0.72,
        fog=(0.58, 0.66, 0.82), fog_k=0.004,
        shadow_extent=26.0, shadow_res=2048,
    )
