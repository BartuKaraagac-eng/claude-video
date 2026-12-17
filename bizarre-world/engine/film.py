"""Engine film look (V1 from EP006 film6.py, generalized for EP007+): per-set presets in LOOK, per-shot overrides via
a class attribute `film = {...}` or a method `film_at(t) -> {...}` (looks that change over a shot, e.g. a transformation),
and light shafts that can come from a point light (`ray_point`: index into Light.points) instead of the key light.

EP006 film look (all shots), applied on the raw render before the UI overlays (badges, windows, captions stay crisp).

Per set (sh.set_name) a small "lighting and grade" recipe:
- aerial haze: depth-based mist in the set's air colour, so the background sits back and the room/town gets depth
- light shafts: screen-space scattering from the key light (sun, window, moon) through sky and bright openings
- halation: warm glow around the highlights, as on film stock
- shallow depth of field: focus on Tiko (else the nearest figure); background softens with distance
- grade: lift/gain per channel, split toning (cooler shadows, warmer highlights), a gentle S-curve and saturation
- lens: a hint of chromatic fringe at the frame edges, fine film grain (deterministic per frame)

Needs r3d2.render.keep_depth (opt-in hook: depth buffer and light of the last render). Deterministic in t, so the render
can be split across processes. BW_FILM=0 switches it off for comparisons.
"""
import math
import zlib

import cv2
import numpy as np

import r3d2

r3d2.render.keep_depth = True

# colours BGR 0..255; rays/halation/haze strengths 0..1
LOOK = {
    "shadowland2_v2": dict(air=0.010, dust=0, grad=0.10, haze=(70, 22, 48), haze_k=0.0035, haze_max=0.18, rays=0.16, ray_col=(70, 150, 255),
                           lift=(0.020, 0.008, 0.015), gain=(1.00, 1.02, 1.07), sh=(1.06, 0.98, 1.00), hi=(0.96, 1.00, 1.05),
                           sat=1.06, con=1.08, hal=0.20, dof=1.0, grain=3.00),
    "ep4_room_m5": dict(air=0.032, dust=110, grad=0.14, haze=(205, 228, 250), haze_k=0.0030, haze_max=0.16, rays=0.42, ray_col=(150, 215, 255),
                        lift=(0.020, 0.012, 0.006), gain=(0.96, 1.00, 1.04), sh=(1.05, 1.00, 0.97), hi=(0.95, 1.00, 1.05),
                        sat=1.07, con=1.07, hal=0.16, dof=0.8, grain=2.25),
    "ep4_room_n5": dict(air=0.030, dust=60, grad=0.16, haze=(95, 55, 28), haze_k=0.0040, haze_max=0.22, rays=0.30, ray_col=(255, 215, 175),
                        lift=(0.035, 0.018, 0.008), gain=(1.03, 1.00, 0.97), sh=(1.08, 1.00, 0.94), hi=(0.95, 1.00, 1.06),
                        sat=1.04, con=1.10, hal=0.22, dof=0.8, grain=3.00),
    "street5_v4b_dusk": dict(air=0.016, dust=70, grad=0.16, haze=(120, 175, 245), haze_k=0.0040, haze_max=0.28, rays=0.60, ray_col=(95, 175, 255),
                             lift=(0.030, 0.012, 0.010), gain=(0.94, 1.00, 1.06), sh=(1.08, 0.98, 0.96), hi=(0.93, 1.00, 1.07),
                             sat=1.10, con=1.08, hal=0.24, dof=1.0, grain=2.62),
    "street5_v4b": dict(air=0.012, dust=0, grad=0.10, haze=(245, 228, 205), haze_k=0.0032, haze_max=0.16, rays=0.32, ray_col=(190, 230, 255),
                        lift=(0.022, 0.012, 0.004), gain=(0.97, 1.00, 1.03), sh=(1.06, 1.00, 0.96), hi=(0.96, 1.00, 1.04),
                        sat=1.08, con=1.09, hal=0.14, dof=0.9, grain=2.25),
    "ep5_hall_v2": dict(air=0.026, dust=80, grad=0.12, haze=(215, 228, 238), haze_k=0.0026, haze_max=0.15, rays=0.30, ray_col=(170, 220, 255),
                        lift=(0.018, 0.012, 0.008), gain=(0.97, 1.00, 1.03), sh=(1.04, 1.00, 0.98), hi=(0.97, 1.00, 1.03),
                        sat=1.06, con=1.09, hal=0.14, dof=0.8, grain=2.25),
    "ep6_control_v1": dict(air=0.022, dust=50, grad=0.14, haze=(55, 70, 30), haze_k=0.0045, haze_max=0.26, rays=0.18, ray_col=(200, 255, 170),
                           lift=(0.028, 0.030, 0.010), gain=(1.02, 1.02, 0.95), sh=(1.08, 1.04, 0.92), hi=(0.98, 1.02, 1.00),
                           sat=1.02, con=1.10, hal=0.20, dof=0.8, grain=3.38),
}
DEFAULT = LOOK["street5_v4b"]
_W = np.array([0.0722, 0.7152, 0.2126], np.float32)      # luminance weights for BGR


def _depth(H, W):
    z = getattr(r3d2.render, "last_depth", None)
    if z is None:
        return None
    return cv2.resize(z, (W, H), interpolation=cv2.INTER_NEAREST) if z.shape != (H, W) else z


def _focus(info, cam, z, prefer=None):
    """Distance to focus on: Tiko's head if he is in the frame, else the nearest figure in the frame, else the centre of the
    frame. V2 (EP007): only figures that are actually on screen count - a Tiko behind the camera or outside the frame no
    longer pulls the focus away from the mayor in front of the lens. prefer (look key "focus", e.g. "mayor"): that figure
    wins over Tiko when it is on screen (over-the-shoulder shots)."""
    figs = info.get("info", {}) or {}
    best = tiko = None
    Wf, Hf = float(r3d2.W), float(r3d2.H)
    for name, (out, _p) in figs.items():
        Hm = out.get("Hm") if isinstance(out, dict) else None
        if Hm is None:
            continue
        d = None
        for ly in (8.5, 4.5, 0.9):                                # head, chest, feet: the first one that is on screen
            (_x, _y), dz = cam.world_to_screen((Hm @ np.array([0, ly, 0, 1.0]))[:3])
            if dz > 0.5 and -0.05 * Wf < _x < 1.05 * Wf and -0.05 * Hf < _y < 1.05 * Hf:
                d = dz
                break
        if d is None:
            continue
        if prefer and prefer in name:
            return float(d)
        if "tiko" in name and tiko is None:
            tiko = d
        best = d if best is None else min(best, d)
    if tiko is not None:
        return float(tiko)
    if best is not None:
        return float(best)
    H, W = z.shape
    c = z[H // 3: 2 * H // 3, W // 3: 2 * W // 3]
    c = c[c < 1e3]
    return float(np.median(c)) if c.size else 30.0


def haze(img, z, lk):
    k = np.clip(1 - np.exp(-np.minimum(z, 400.0) * lk["haze_k"]), 0, lk["haze_max"])
    k[z >= 1e3] *= 0.35                                    # the sky already carries its own colour
    k = cv2.GaussianBlur(k, (0, 0), 1.5)[..., None]
    return img * (1 - k) + np.array(lk["haze"], np.float32) * k


def _light_src(cam, L, W, H, lk=None):
    """(V2) With lk['ray_point'] = i the shafts come from point light i (portal, aura), if it is in front of the camera.
    Screen point the key light shines from: its projection if it is in front of the camera, else a point far outside
    the frame in the direction the light comes from (beams then enter from that side)."""
    rp = (lk or {}).get("ray_point")
    pts = getattr(L, "points", None) or []
    if rp is not None and rp < len(pts):
        (lx, ly), d = cam.world_to_screen(np.asarray(pts[rp][0], float))
        if d > 0.3:
            return float(lx), float(ly), 1.0
    k = cam.M @ np.asarray(L.key, float)                    # (right, up, forward) in camera space
    if k[2] > 0.15:
        (lx, ly), _d = cam.world_to_screen(cam.pos + np.asarray(L.key, float) * 5000.0)
        if -0.6 * W < lx < 1.6 * W and -0.6 * H < ly < 1.6 * H:
            return float(lx), float(ly), 1.0
    d = np.array([k[0], -k[1]], float)
    n = np.linalg.norm(d)
    d = d / n if n > 1e-6 else np.array([-0.5, -0.85])
    return float(W / 2 + d[0] * 1.15 * H), float(H / 2 + d[1] * 1.15 * H), 0.8


_N1 = {}


def _noise1d(seed):
    if seed not in _N1:
        rng = np.random.default_rng(seed + 5)
        acc = np.zeros(1024, np.float32)
        for cells, w in ((16, 0.55), (48, 0.3), (128, 0.15)):
            g = rng.random(cells).astype(np.float32)
            acc += w * np.interp(np.arange(1024) * cells / 1024.0, np.arange(cells + 1), np.append(g, g[0])).astype(np.float32)
        _N1[seed] = (acc - acc.min()) / (acc.max() - acc.min())
    return _N1[seed]


def beams(img, z, cam, L, lk, t, seed):
    """Volumetric light: soft shafts from the key light through the air in front of each surface (more air -> more light),
    plus dust motes drifting in the beams."""
    if lk["rays"] <= 0 or L is None:
        return img
    H, W = img.shape[:2]
    lx, ly, amt = _light_src(cam, L, W, H, lk)
    s = 4
    h, w = H // s, W // s
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xx, yy = xx * s, yy * s
    ang = np.arctan2(yy - ly, xx - lx)
    r = np.hypot(xx - lx, yy - ly)
    n1 = _noise1d(seed)
    u = (ang / (2 * math.pi) * 9.0 + 0.004 * t) % 1.0
    band = np.interp(u * 1023, np.arange(1024), n1).astype(np.float32)
    band = np.clip((band - 0.35) / 0.45, 0, 1) ** 1.6
    r0 = float(r.min())
    fall = np.exp(-(r - r0) / (1.25 * H))
    zs = cv2.resize(z, (w, h), interpolation=cv2.INTER_NEAREST)
    air = 1 - np.exp(-np.minimum(zs, 160.0) * lk.get("air", 0.018))
    field = cv2.GaussianBlur((band * fall * air).astype(np.float32), (0, 0), 2.0)
    big = cv2.resize(field, (W, H), interpolation=cv2.INTER_LINEAR)
    col = np.array(lk["ray_col"], np.float32)
    out = img + big[..., None] * col * (lk["rays"] * amt)
    nd = lk.get("dust", 0)
    if nd:
        rng = np.random.default_rng(seed + 99)
        px, py = rng.random(nd) * W, rng.random(nd) * H
        ph, sp, rad = rng.random(nd) * 6.28, 0.3 + rng.random(nd), (1.0 + 2.2 * rng.random(nd)) * H / 1920
        px = (px + 9 * np.sin(t * 0.6 * sp + ph) * H / 1920 + t * 6 * sp * H / 1920) % W
        py = (py - t * 14 * sp * H / 1920 + 6 * np.cos(t * 0.8 * sp + ph) * H / 1920) % H
        lay = np.zeros((H, W), np.float32)
        tw = 0.6 + 0.4 * np.sin(t * 5 * sp + ph * 3)
        for x_, y_, r_, a_ in zip(px, py, rad, tw):
            v = big[int(y_), int(x_)]
            if v > 0.05:
                cv2.circle(lay, (int(x_), int(y_)), max(1, int(r_)), float(v * a_), -1, cv2.LINE_AA)
        lay = cv2.GaussianBlur(lay, (0, 0), 0.9 * H / 1920 + 0.3)
        out = out + lay[..., None] * col * 1.6
    return out


def keylight(img, cam, L, lk):
    """Directional light falloff across the frame: the side the light comes from glows, the far side sinks into shadow."""
    g = lk.get("grad", 0.0)
    if g <= 0 or L is None:
        return img
    H, W = img.shape[:2]
    lx, ly, _a = _light_src(cam, L, W, H, lk)
    d = np.array([lx - W / 2, ly - H / 2], np.float32)
    d /= np.linalg.norm(d) + 1e-6
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
    v = ((xx * 8 - W / 2) * d[0] + (yy * 8 - H / 2) * d[1]) / (0.5 * H)
    m = cv2.resize((1 + g * np.clip(v, -1.2, 1.2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    return img * m[..., None]


def halation(img, lk):
    H, W = img.shape[:2]
    s = 4
    small = cv2.resize(img, (W // s, H // s), interpolation=cv2.INTER_AREA) / 255.0
    hi = np.clip((small @ _W) - 0.72, 0, 1)[..., None] * small
    g = cv2.GaussianBlur(hi, (0, 0), 6) * 0.6 + cv2.GaussianBlur(hi, (0, 0), 16) * 0.4
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    g *= np.array((0.75, 0.9, 1.15), np.float32)            # film halation leans warm/red
    return img + g * 255.0 * lk["hal"]


def dof(img, z, f, lk):
    if lk["dof"] <= 0:
        return img
    H = img.shape[0]
    sc = H / 1920
    coc = np.clip(np.abs(z - f) / np.maximum(z, 1e-3), 0, 4)           # relative distance from the focus plane
    coc = np.where(z >= 1e3, 1.6, coc) * lk["dof"] * 3.2
    coc = cv2.GaussianBlur(coc.astype(np.float32), (0, 0), 3 * sc + 0.5)[..., None]
    b1 = cv2.GaussianBlur(img, (0, 0), 2.6 * sc)
    b2 = cv2.GaussianBlur(img, (0, 0), 7.0 * sc)
    w1 = np.clip(coc, 0, 1)
    w2 = np.clip(coc - 1, 0, 1)
    return img * (1 - w1) + b1 * (w1 - w2) + b2 * w2


def grade(img, lk):
    x = np.clip(img / 255.0, 0, 1.6)
    x = np.clip(x, 0, None)
    lum = (x @ _W)[..., None]
    sh = np.clip(1 - lum * 1.6, 0, 1) ** 1.5
    hi = np.clip((lum - 0.45) * 1.8, 0, 1) ** 1.2
    x = x * (1 + (np.array(lk["sh"], np.float32) - 1) * sh + (np.array(lk["hi"], np.float32) - 1) * hi)
    x = x * np.array(lk["gain"], np.float32) + np.array(lk["lift"], np.float32) * (1 - np.clip(x, 0, 1))
    x = np.clip(x, 0, 1)
    lum = (x @ _W)[..., None]
    x = np.clip(lum + (x - lum) * lk["sat"], 0, 1)
    a = 1.0 + (lk["con"] - 1.0) * 3.0                        # filmic S: deeper shadows, rolled highlights, mid grey stays
    xa = np.power(np.clip(x, 1e-4, 1), a)
    x = xa / (xa + np.power(np.clip(1 - x, 1e-4, 1), a))
    return np.clip(x, 0, 1) * 255.0


def lens(img, t, seed, lk):
    H, W = img.shape[:2]
    out = img
    k = 0.0016                                              # chromatic fringe: red a touch outwards, blue inwards
    for ch, f in ((2, 1 + k), (0, 1 - k)):
        M = np.float32([[f, 0, W / 2 * (1 - f)], [0, f, H / 2 * (1 - f)]])
        out[..., ch] = cv2.warpAffine(img[..., ch], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if lk["grain"] > 0:
        rng = np.random.default_rng((seed * 7919 + int(round(t * 30))) & 0x7FFFFFFF)
        g = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
        g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
        lum = (out @ _W) / 255.0
        out = out + (g * lk["grain"] * (0.5 + 0.8 * lum * (1 - lum) * 4))[..., None]
    return out


def look(img, info, t, set_name, seed, over=None):
    lk = dict(LOOK.get(set_name, DEFAULT))
    if over:
        lk.update(over)
    H, W = img.shape[:2]
    z = _depth(H, W)
    cam = info["cam"]
    x = img.astype(np.float32)
    if z is not None:
        x = haze(x, z, lk)
        Lt = getattr(r3d2.render, "last_light", None)
        x = dof(x, z, _focus(info, cam, z, lk.get("focus")), lk)
        x = keylight(x, cam, Lt, lk)
        x = beams(x, z, cam, Lt, lk, t, seed)
    x = halation(x, lk)
    x = grade(x, lk)
    x = lens(x, t, seed, lk)
    return np.clip(x, 0, 255).astype(np.uint8)


def install(shots_map, looks=None):
    """Wrap each shot class's overlays once: film look first, then the shot's own overlays (UI stays crisp).
    looks: extra {set_name: preset} for this episode. Shots may set `film = {...}` or define `film_at(t)`."""
    if looks:
        LOOK.update(looks)
    done = set()
    for sid, sh in shots_map.items():
        cls = type(sh)
        if cls in done:
            continue
        done.add(cls)
        orig = cls.__dict__.get("overlays") or cls.overlays
        orig = getattr(orig, "_film_orig", orig)               # inherited from a wrapped shot class: wrap the original once
        seed = zlib.crc32(sid.encode()) & 0xFFFF

        def ov(self, img, t, info, _o=orig, _seed=seed):
            over = dict(getattr(self, "film", None) or {})
            if hasattr(self, "film_at"):
                over.update(self.film_at(t) or {})
            return _o(self, look(img, info, t, getattr(self, "set_name", ""), _seed, over), t, info)
        ov._film_orig = orig
        cls.overlays = ov
