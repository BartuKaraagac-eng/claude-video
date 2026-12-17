"""VFX V1 (EP007): deterministic, depth-aware effects for the toy-film renderer.

Every effect is a pure function of (image, camera, t, parameters): the same frame always gives the same pixels, so shots
can be split into chunks and rendered in parallel or resumed. Effects that live in the 3D world (particles, the portal,
glows) are projected with the shot camera and occluded against the renderer's depth buffer (r3d2.render.last_depth,
enable with r3d2.render.keep_depth = True), so a building in front of the portal hides it and dust behind a figure is
hidden by the figure - no flat 2D stickers.

- particles(): analytic particle systems in world space (birth/life loop, velocity, swirl around an axis, turbulence,
  rise, size/alpha over life, colour ramp), depth sorted, motion streaks (shutter), soft glow, additive or dark (smoke)
- portal(): a layered vortex on a 3D plane - back halo, three counter-rotating swirl layers at different depths
  (parallax), a dark void with a glimpse of the other world, a hot rim, crawling arcs; warped by a homography
- aura(): dark shadow flames + violet rim around a figure mask (r3d2.render.mask_owners), rising and flickering
- glow(), eyes(), ring(): point glows with lens streaks, energy rings
"""
import math

import cv2
import numpy as np

import r3d2

# ------------------------------------------------------------------ helpers


def project(cam, P):
    """World points (N,3) -> screen xy (N,2) in output pixels and camera depth (N,)."""
    P = np.asarray(P, float).reshape(-1, 3)
    Pc = (P - cam.pos) @ cam.M.T
    return cam.proj(Pc), Pc[:, 2]


def scene_depth(H, W):
    """Renderer depth of the last frame resized to the output image (None if keep_depth is off)."""
    z = getattr(r3d2.render, "last_depth", None)
    if z is None:
        return None
    if z.shape != (H, W):
        key = (id(z), H, W)
        if getattr(scene_depth, "_k", None) != key:
            scene_depth._k, scene_depth._v = key, cv2.resize(z, (W, H), interpolation=cv2.INTER_NEAREST)
        return scene_depth._v
    return z


def mask(name, H, W, blur=0.0):
    """Float mask (0..1) of r3d2.render.mask_owners[name] for the last frame, at output size."""
    d = getattr(r3d2.render, "last_mask", None)
    m = d.get(name) if isinstance(d, dict) else None
    if m is None:
        return None
    m = cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(m, (0, 0), blur) if blur > 0 else m


def in_front(m, H, W, margin=1.0, blur=1.5):
    """V1.1: mask of everything nearer to the camera than the figure in mask m (median depth inside m, minus margin) -
    pass it as occ= so an aura or glow drawn around a figure stays behind people and creatures standing in front of it."""
    zs = scene_depth(H, W)
    if zs is None or m is None:
        return None
    inside = zs[m > 0.5]
    if not inside.size:
        return None
    f = (zs < float(np.median(inside)) - margin).astype(np.float32) * (m < 0.5)
    return cv2.GaussianBlur(f, (0, 0), blur) if blur > 0 else f


_TEX = {}


def noise_tex(seed, size=256):
    """Tileable smooth value noise (4 octaves) in [0, 1]."""
    k = (seed, size)
    if k not in _TEX:
        rng = np.random.default_rng(seed * 7919 + 13)
        acc = np.zeros((size, size), np.float32)
        for cells, w in ((4, 0.5), (8, 0.26), (16, 0.15), (32, 0.09)):
            g = rng.random((cells, cells)).astype(np.float32)
            g = np.tile(g, (3, 3))
            up = cv2.resize(g, (size * 3, size * 3), interpolation=cv2.INTER_CUBIC)[size:2 * size, size:2 * size]
            acc += w * up
        acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
        _TEX[k] = acc
    return _TEX[k]


def sample_tex(tex, u, v):
    """Bilinear, wrapping lookup of a noise texture at float coords (in texels)."""
    s = tex.shape[0]
    return cv2.remap(tex, (np.mod(u, s)).astype(np.float32), (np.mod(v, s)).astype(np.float32), cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_WRAP)


def _add(img, layer, k=1.0):
    return np.clip(img.astype(np.float32) + layer * k, 0, 255)


def screen(base, layer):
    """Screen blend (0..255 float) - bright light on top without blowing out."""
    a = base / 255.0
    b = np.clip(layer / 255.0, 0, 1)
    return (1 - (1 - a) * (1 - b)) * 255.0


# ------------------------------------------------------------------ particles


def _ramp(cols, u):
    """Colour ramp over life: cols = [(u, (b, g, r)), ...]; u (N,) -> (N, 3)."""
    us = np.array([c[0] for c in cols], np.float32)
    cs = np.array([c[1] for c in cols], np.float32)
    return np.stack([np.interp(u, us, cs[:, i]) for i in range(3)], 1)


def particle_state(t, n, seed, life, emit, vel=(0, 0, 0), spread=0.0, swirl=None, rise=0.0, turb=0.0, drag=0.0, t0=0.0):
    """Analytic particle positions at time t. Each particle i is born at phase b_i and lives `life` seconds, then
    respawns (looping). emit(rng, n) -> (n,3) birth points. swirl = (centre, axis, omega rad/s, pull per s).
    Returns P (n,3), age (n,) in 0..1, alive mask (particles not yet born before t0 are hidden)."""
    rng = np.random.default_rng(seed)
    birth = rng.random(n) * life
    life_i = life * (0.75 + 0.5 * rng.random(n))
    cycles = np.floor((t - birth) / life_i)
    a = (t - birth) - cycles * life_i                        # age in seconds
    born_at = t - a
    alive = born_at >= t0 - life_i * 0.999                   # the first generation may already be in flight at t0
    # per-generation randomness: seed by (i, cycle) so each respawn has a new start
    g = (np.arange(n) * 7919 + cycles.astype(np.int64) * 104729 + seed * 31) % 2147483647
    rg = np.random.default_rng(int(seed) + 1)
    base = emit(rg, n)                                       # stable per particle
    jit = ((np.sin(g[:, None] * np.array([12.9898, 78.233, 37.719])) * 43758.5453) % 1.0) - 0.5
    P0 = base + jit * spread
    v = np.asarray(vel, float)[None, :] + jit[:, ::-1] * spread * 0.6
    dmp = (1 - np.exp(-drag * a)) / drag if drag > 0 else a
    P = P0 + v * dmp[:, None]
    P[:, 1] += rise * a * a * 0.5
    if swirl is not None:
        c, ax, om, pull = swirl
        c = np.asarray(c, float); ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax)
        r = P - c
        h = (r @ ax)[:, None] * ax[None, :]
        rp = r - h
        ang = om * a
        ca, sa = np.cos(ang)[:, None], np.sin(ang)[:, None]
        rot = rp * ca + np.cross(ax[None, :], rp) * sa
        shrink = np.clip(1 - pull * a, 0.05, 2.0)[:, None]
        P = c + h + rot * shrink
    if turb > 0:
        ph = np.arange(n)[:, None] * 1.7
        P = P + turb * np.sin(np.array([1.3, 1.7, 1.1]) * (a[:, None] * 2.1 + ph)) * np.clip(a, 0, 1)[:, None]
    return P, np.clip(a / life_i, 0, 1), alive


def particles(img, cam, t, n=200, seed=1, life=2.0, emit=None, vel=(0, 0, 0), spread=0.0, swirl=None, rise=0.0, turb=0.0,
              drag=0.0, size=0.25, size_end=None, cols=((0.0, (255, 120, 200)), (1.0, (180, 60, 120))), alpha=1.0,
              fade_in=0.15, fade_out=0.35, shutter=0.5, mode="add", glow=1.0, t0=-1e9, occlude=True, amt=1.0, max_px=60):
    """Draw an analytic particle system. size in world units (projected), shutter = fraction of a 1/30 s frame used for
    the motion streak. mode 'add' (light) or 'dark' (smoke that darkens). Returns uint8."""
    if amt <= 0:
        return img
    H, W = img.shape[:2]
    emit = emit or (lambda rg, k: rg.normal(0, 1, (k, 3)))
    P, u, alive = particle_state(t, n, seed, life, emit, vel, spread, swirl, rise, turb, drag, t0)
    Pp, _u2, _a2 = particle_state(t - shutter / 30.0, n, seed, life, emit, vel, spread, swirl, rise, turb, drag, t0)
    xy, z = project(cam, P)
    xyp, zp = project(cam, Pp)
    sz = size if size_end is None else size + (size_end - size) * u
    rad = np.clip(sz * cam.fpx / np.maximum(z, 0.3), 0.6, max_px)
    a = alpha * amt * np.clip(u / max(fade_in, 1e-3), 0, 1) * np.clip((1 - u) / max(fade_out, 1e-3), 0, 1)
    ok = alive & (z > 0.4) & (xy[:, 0] > -rad) & (xy[:, 0] < W + rad) & (xy[:, 1] > -rad) & (xy[:, 1] < H + rad) & (a > 0.01)
    ok &= (zp > 0.4) & ((u > 0.02) | (np.abs(xy - xyp).sum(1) < 200))     # no streak across a respawn jump
    if occlude:
        zs = scene_depth(H, W)
        if zs is not None:
            xi = np.clip(xy[:, 0].astype(int), 0, W - 1); yi = np.clip(xy[:, 1].astype(int), 0, H - 1)
            vis = np.clip((zs[yi, xi] - z + 0.6) / 1.2, 0, 1)
            a = a * vis
            ok &= vis > 0.02
    idx = np.nonzero(ok)[0]
    if not len(idx):
        return img
    idx = idx[np.argsort(-z[idx])]                           # far first
    col = _ramp(cols, u)
    s = 0.5                                                  # accumulate at half resolution, then soften (glow)
    acc = np.zeros((int(H * s) + 1, int(W * s) + 1, 3), np.float32)
    for i in idx:
        r_ = max(1, int(round(rad[i] * s)))
        p1 = (int(xy[i, 0] * s), int(xy[i, 1] * s)); p0 = (int(xyp[i, 0] * s), int(xyp[i, 1] * s))
        c = tuple(float(v) * float(a[i]) for v in col[i])
        if abs(p1[0] - p0[0]) + abs(p1[1] - p0[1]) > 1:
            cv2.line(acc, p0, p1, c, r_ * 2, cv2.LINE_8)
        cv2.circle(acc, p1, r_, c, -1, cv2.LINE_8)
    core_ = cv2.GaussianBlur(acc, (0, 0), 0.8)
    layer = cv2.resize(core_, (W, H), interpolation=cv2.INTER_LINEAR)
    if glow > 0:
        layer += cv2.resize(cv2.GaussianBlur(acc, (0, 0), 6.0), (W, H), interpolation=cv2.INTER_LINEAR) * glow
    if mode == "dark":
        k = np.clip(layer.max(2, keepdims=True) / 255.0, 0, 1)
        out = img.astype(np.float32) * (1 - 0.85 * k) + np.array(cols[0][1], np.float32) * 0.25 * k
        return np.clip(out, 0, 255).astype(np.uint8)
    return _add(img, layer).astype(np.uint8)


def emit_sphere(c, r):
    c = np.asarray(c, float)

    def f(rg, k):
        v = rg.normal(0, 1, (k, 3)); v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9
        return c + v * r * rg.random((k, 1)) ** (1 / 3)
    return f


def emit_disk(c, ax_u, ax_v, r0, r1):
    c, ax_u, ax_v = (np.asarray(x, float) for x in (c, ax_u, ax_v))

    def f(rg, k):
        a = rg.random(k) * 2 * math.pi
        rr = np.sqrt(r0 * r0 + (r1 * r1 - r0 * r0) * rg.random(k))
        return c + np.cos(a)[:, None] * rr[:, None] * ax_u + np.sin(a)[:, None] * rr[:, None] * ax_v
    return f


def emit_box(lo, hi):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)

    def f(rg, k):
        return lo + (hi - lo) * rg.random((k, 3))
    return f


def emit_points(pts, r=0.3):
    pts = np.asarray(pts, float).reshape(-1, 3)

    def f(rg, k):
        return pts[rg.integers(0, len(pts), k)] + rg.normal(0, r, (k, 3))
    return f


# ------------------------------------------------------------------ point glow, eyes, rings


def glow(img, xy, radius, col, amt=1.0, streak=0.0, core=0.35):
    """Soft light at a screen point (radius px) with an optional horizontal anamorphic streak."""
    if amt <= 0:
        return img
    H, W = img.shape[:2]
    x, y = float(xy[0]), float(xy[1])
    R = int(radius * 3 + 4)
    x0, x1, y0, y1 = max(0, int(x - R)), min(W, int(x + R)), max(0, int(y - R)), min(H, int(y + R))
    out = img.astype(np.float32)
    if x1 > x0 and y1 > y0:
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d2 = ((xx - x) ** 2 + (yy - y) ** 2) / (radius * radius)
        g = np.exp(-d2 * 1.6) * 0.75 + np.exp(-d2 * 12.0) * core * 4.0
        out[y0:y1, x0:x1] += g[..., None] * np.array(col, np.float32) * amt
    if streak > 0:
        sw = int(radius * 9 * streak)
        sx0, sx1 = max(0, int(x - sw)), min(W, int(x + sw))
        sy0, sy1 = max(0, int(y - radius * 0.35)), min(H, int(y + radius * 0.35) + 1)
        if sx1 > sx0 and sy1 > sy0:
            yy, xx = np.mgrid[sy0:sy1, sx0:sx1].astype(np.float32)
            g = np.exp(-((xx - x) / max(sw, 1)) ** 2 * 3.0) * np.exp(-((yy - y) / max(radius * 0.12, 1)) ** 2)
            out[sy0:sy1, sx0:sx1] += g[..., None] * np.array(col, np.float32) * amt * 0.6 * streak
    return np.clip(out, 0, 255).astype(np.uint8)


def eyes(img, cam, pts, amt, col=(255, 90, 200), size=0.18, streak=0.6, occlude=True):
    """Glowing eyes at world points (depth-tested): small hot core, wide soft glow, thin streak."""
    if amt <= 0 or not len(pts):
        return img
    H, W = img.shape[:2]
    xy, z = project(cam, np.asarray(pts, float))
    zs = scene_depth(H, W) if occlude else None
    for (x, y), d in zip(xy, z):
        if d <= 0.4 or not (0 <= x < W and 0 <= y < H):
            continue
        if zs is not None and zs[int(y), int(x)] < d - 0.8:
            continue
        r = max(2.0, size * cam.fpx / d)
        img = glow(img, (x, y), r, col, amt, streak=streak)
    return img


def ring(img, xy, r, width, col, amt=1.0):
    """An energy ring (shock wave) at a screen point: bright thin edge + soft inner glow."""
    if amt <= 0 or r <= 1:
        return img
    H, W = img.shape[:2]
    lay = np.zeros((H, W, 3), np.float32)
    cv2.circle(lay, (int(xy[0]), int(xy[1])), int(r), tuple(float(c) for c in col), max(1, int(width)), cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), max(1.0, width * 0.6)) * 1.6 + cv2.GaussianBlur(lay, (0, 0), width * 3 + 4) * 1.2
    return _add(img, lay, amt).astype(np.uint8)


# ------------------------------------------------------------------ portal


def _portal_tex(t, size, seed, spin, cols, void_world=None):
    """Procedural vortex (BGR float 0..255 + alpha 0..1) on a square of side 2.5 R, radius R = size * 0.4."""
    s = size
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    cx = cy = (s - 1) / 2
    R = s * 0.4
    dx, dy = (xx - cx) / R, (yy - cy) / R
    r = np.sqrt(dx * dx + dy * dy) + 1e-6
    th = np.arctan2(dy, dx)
    tex = noise_tex(seed, 256)
    tex2 = noise_tex(seed + 1, 256)
    col_void, col_mid, col_rim, col_out = (np.array(c, np.float32) for c in cols)
    # three swirl layers at different twist and speed (log spiral coordinates)
    acc = np.zeros((s, s), np.float32)
    for k, (tw, sp, sc, w) in enumerate(((2.6, 0.55, 1.0, 0.5), (4.0, -0.9, 1.6, 0.32), (6.5, 1.5, 2.4, 0.18))):
        u = (th / (2 * math.pi)) * 256 * sc + np.log(r) * 256 * 0.25 * tw - t * sp * spin * 256 * 0.25
        v = np.log(r) * 256 * 0.9 * sc + t * 40 * (k + 1)
        acc += w * sample_tex(tex if k % 2 == 0 else tex2, u, v)
    band = np.clip((acc - 0.35) * 2.2, 0, 1)
    # radial structure: void inside 0.55, swirl 0.45..1.05, hot rim at 1.0, halo outside
    void = np.clip((0.62 - r) / 0.18, 0, 1)
    swirl_w = np.clip((r - 0.30) / 0.25, 0, 1) * np.clip((1.12 - r) / 0.12, 0, 1)
    rim = np.exp(-((r - 1.0) / 0.035) ** 2) * (0.75 + 0.25 * np.sin(th * 7 + t * 5.0)) + np.exp(-((r - 1.0) / 0.09) ** 2) * 0.5
    halo = np.exp(-np.maximum(r - 1.0, 0) * 3.2) * (r > 0.95)
    col = col_void[None, None] * (0.35 + 0.65 * void[..., None])
    sw = band * swirl_w
    col = col * (1 - sw[..., None]) + (col_mid[None, None] * (0.5 + 1.1 * band[..., None])) * sw[..., None]
    if void_world is not None:                              # a glimpse through: the other world's red horizon and eyes
        col = col + void_world(dx, dy, r, t)[..., :3] * void[..., None]
    col = col + col_rim[None, None] * rim[..., None] * 1.25
    alpha = np.clip(np.maximum(void, sw * 0.95) + rim, 0, 1) * (r < 1.25)
    glow_ = col_out[None, None] * halo[..., None] * 0.55
    return col, alpha, glow_


def portal(img, cam, t, C, nrm, up, R, amt=1.0, seed=3, spin=1.0, size=640,
           cols=((26, 6, 20), (235, 70, 190), (255, 200, 255), (210, 60, 170)), void_world=None, layers=3, occlude=True):
    """A vortex on the plane through C with normal nrm (up = in-plane up axis), radius R (world units), opening amt 0..1.
    Back layer (big, slow, dark halo), main disk, front ribbons (smaller, faster) - each warped by its own homography
    at its own depth, so the camera sees parallax; depth-tested against the scene."""
    if amt <= 0.01:
        return img
    H, W = img.shape[:2]
    C, nrm, up = (np.asarray(v, float) for v in (C, nrm, up))
    nrm = nrm / np.linalg.norm(nrm)
    right = np.cross(up, nrm); right /= np.linalg.norm(right)
    up = np.cross(nrm, right)
    out = img.astype(np.float32)
    zs = scene_depth(H, W) if occlude else None
    Rk = R * (0.15 + 0.85 * (1 - (1 - amt) ** 3))
    specs = [(-0.10 * R, 1.35, 0.55, seed + 10, 0.6, 0.55), (0.0, 1.0, 1.0, seed, 1.0, 1.0), (0.08 * R, 0.82, -1.4, seed + 20, 1.0, 0.5)][:max(1, layers)]
    for off, scl, sp, sd, opac, glow_k in specs:
        Cl = C - nrm * off
        half = Rk * scl * 1.25
        corners = np.array([Cl - right * half + up * half, Cl + right * half + up * half, Cl + right * half - up * half,
                            Cl - right * half - up * half])
        xy, z = project(cam, corners)
        if (z <= 0.5).any():
            continue
        col, alpha, glow_ = _portal_tex(t, size, sd, spin * sp, cols, void_world if off == 0.0 else None)
        src = np.array([[0, 0], [size - 1, 0], [size - 1, size - 1], [0, size - 1]], np.float32)
        Hm = cv2.getPerspectiveTransform(src, xy.astype(np.float32))
        wc = cv2.warpPerspective(col, Hm, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        wa = cv2.warpPerspective(alpha, Hm, (W, H), flags=cv2.INTER_LINEAR, borderValue=0) * opac * min(1.0, amt * 1.4)
        wg = cv2.warpPerspective(glow_, Hm, (W, H), flags=cv2.INTER_LINEAR, borderValue=0) * glow_k * amt
        if zs is not None:
            zc = float(((Cl - cam.pos) @ cam.M[2]))
            vis = np.clip((zs - zc + 2.0) / 4.0, 0, 1)
            wa = wa * vis; wg = wg * vis[..., None]
        if off < 0:                                          # back layer: glow only (atmosphere behind the disk)
            out = screen(out, wg * 1.4 + wc * wa[..., None] * 0.35)
            continue
        out = out * (1 - wa[..., None]) + wc * wa[..., None]
        out = screen(out, wg)
    return np.clip(out, 0, 255).astype(np.uint8)


def arcs(img, cam, t, C, nrm, up, R, n=5, seed=4, col=(255, 190, 255), amt=1.0, fps=30, hold=3):
    """Crawling energy arcs around the portal rim: jagged polylines that re-seed every `hold` frames."""
    if amt <= 0:
        return img
    H, W = img.shape[:2]
    C, nrm, up = (np.asarray(v, float) for v in (C, nrm, up))
    nrm = nrm / np.linalg.norm(nrm)
    right = np.cross(up, nrm); right /= np.linalg.norm(right)
    up = np.cross(nrm, right)
    fr = int(t * fps) // hold
    rng = np.random.default_rng(seed * 1000 + fr)
    lay = np.zeros((H, W, 3), np.float32)
    for k in range(n):
        a0 = rng.random() * 2 * math.pi
        span = 0.4 + 0.8 * rng.random()
        m = 14
        a = a0 + np.linspace(0, span, m)
        rr = R * (1.0 + np.cumsum(rng.normal(0, 0.035, m)) + 0.08 * rng.random() * np.sin(np.linspace(0, math.pi, m)))
        P = C[None] + np.cos(a)[:, None] * rr[:, None] * right[None] + np.sin(a)[:, None] * rr[:, None] * up[None] \
            + nrm[None] * rng.normal(0, 0.06 * R, (m, 1))
        xy, z = project(cam, P)
        if (z <= 0.5).any():
            continue
        pts = xy.astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(lay, [pts], False, tuple(float(c) for c in col), 2, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.0) * 1.3 + cv2.GaussianBlur(lay, (0, 0), 7.0) * 1.6
    return _add(img, lay, amt).astype(np.uint8)


# ------------------------------------------------------------------ aura


def aura(img, m, t, amt=1.0, dark=(30, 8, 26), glow_col=(255, 80, 200), height=1.0, seed=5, rim=1.0, width=1.0, occ=None):
    """Shadow-monarch aura around a figure mask m (H,W float 0..1): rising dark flames hugging the outline with a hot
    violet edge, plus an inner rim light on the silhouette. height scales how far the flames climb; width the spread.
    occ (V1.1): mask of figures standing in front (e.g. vfx.mask("mayor", H, W)) - the aura stays behind them."""
    if amt <= 0 or m is None or m.max() < 0.01:
        return img
    H, W = img.shape[:2]
    s = 0.5
    h2, w2 = int(H * s), int(W * s)
    ms = cv2.resize(m, (w2, h2), interpolation=cv2.INTER_AREA)
    ys, xs = np.nonzero(ms > 0.3)
    if not len(ys):
        return img
    fig_h = (ys.max() - ys.min() + 1)
    reach = max(6.0, fig_h * 0.16 * width)
    # distance outside the silhouette
    inv = (ms < 0.5).astype(np.uint8)
    dist = cv2.distanceTransform(inv, cv2.DIST_L2, 5)
    yy, xx = np.mgrid[0:h2, 0:w2].astype(np.float32)
    tex = noise_tex(seed, 256)
    sc = 256.0 / max(fig_h * 0.55, 8)
    u = xx * sc
    v = yy * sc + t * 256 * 0.9 * height                    # flames rise: texture scrolls upward
    n1 = sample_tex(tex, u, v)
    n2 = sample_tex(noise_tex(seed + 3, 256), u * 2.1 + 31, yy * sc * 2.1 + t * 256 * 1.7 * height)
    flick = 0.55 * n1 + 0.45 * n2
    # flames climb above the figure: stretch the reach upward using a vertically blurred, upward-shifted mask
    up_sh = int(reach * 1.6 * height)
    mu = np.zeros_like(ms)
    mu[:h2 - up_sh] = ms[up_sh:] if up_sh > 0 else ms
    plume = cv2.GaussianBlur(np.maximum(ms, mu), (0, 0), reach * 0.5)
    fall = np.exp(-dist / reach) * 0.65 + plume * 0.8
    flame = np.clip((flick * 1.25 - 0.42) * fall * 2.0, 0, 1) * (ms < 0.6)
    edge = np.clip(fall * 1.4 - 0.25, 0, 1) * np.clip(flick * 1.4 - 0.2, 0, 1) * (ms < 0.6)
    flame = cv2.resize(flame, (W, H), interpolation=cv2.INTER_LINEAR)
    edge = cv2.resize(edge, (W, H), interpolation=cv2.INTER_LINEAR)
    out = img.astype(np.float32)
    keep = 1.0 if occ is None else (1.0 - np.clip(cv2.resize(occ.astype(np.float32), (W, H)), 0, 1))[..., None]
    k = (flame * amt)[..., None] * keep
    out = out * (1 - 0.75 * k) + np.array(dark, np.float32) * 0.75 * k       # dark smoke body
    gl = cv2.GaussianBlur(edge, (0, 0), 3.0)[..., None] * np.array(glow_col, np.float32) * 0.9 * amt
    gl += cv2.GaussianBlur(edge, (0, 0), 14.0)[..., None] * np.array(glow_col, np.float32) * 0.6 * amt
    out = screen(out, gl * keep)
    if rim > 0:                                               # inner rim light along the silhouette edge
        mf = cv2.resize(ms, (W, H), interpolation=cv2.INTER_LINEAR)
        er = cv2.erode((mf > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8), iterations=2).astype(np.float32)
        rim_m = np.clip((mf > 0.5).astype(np.float32) - er, 0, 1)
        rim_m = cv2.GaussianBlur(rim_m, (0, 0), 2.0)[..., None]
        out = screen(out, rim_m * np.array(glow_col, np.float32) * 0.8 * rim * amt)
    return np.clip(out, 0, 255).astype(np.uint8)


def tint_mask(img, m, col, amt):
    """Colour wash restricted to a mask (e.g. violet light on a figure)."""
    if amt <= 0 or m is None:
        return img
    k = (m * amt)[..., None]
    out = img.astype(np.float32)
    return np.clip(out * (1 - k * 0.5) + out * (np.array(col, np.float32) / 255.0) * k * 0.9 + np.array(col, np.float32) * k * 0.12,
                   0, 255).astype(np.uint8)


def chroma_glitch(img, amt, t, seed=0):
    """Digital glitch: RGB split + a few horizontally displaced bands (deterministic in t)."""
    if amt <= 0:
        return img
    H, W = img.shape[:2]
    out = img.copy()
    d = int(14 * amt)
    out[:, :, 2] = np.roll(img[:, :, 2], d, 1)
    out[:, :, 0] = np.roll(img[:, :, 0], -d, 1)
    rng = np.random.default_rng(seed * 997 + int(t * 30))
    for _ in range(int(6 * amt) + 1):
        y0 = int(rng.random() * H); h = int(8 + rng.random() * 60 * amt)
        out[y0:y0 + h] = np.roll(out[y0:y0 + h], int(rng.normal(0, 60 * amt)), 1)
    return out
