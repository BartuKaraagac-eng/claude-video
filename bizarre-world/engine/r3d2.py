"""Toy-film renderer V2 (numpy + OpenCV, CPU only).

Visibility: painter-sorted faces rasterised as *face ids* (no colour) -> per-pixel G-buffer.
Shading per pixel: exact depth from the face plane, analytic smooth normals of the source primitive
(sphere / tapered cylinder / rounded box), shadow map with PCF, screen-space AO, hemisphere ambient,
Blinn-Phong plastic speculars with Fresnel, environment reflections with soft-box highlights,
procedural stud baseplates and brick seams, bloom, ACES tonemap, mild depth of field, edge AA.
"""
import math
import numpy as np
import cv2

W, H = 1080, 1920
SH = 2
SCL = 1 << SH
NEAR = 0.25


# ================================================================ matrices
def Mx(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]], float)


def My(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]], float)


def Mz(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)


def Mt(x, y, z):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m


def Ms(x, y=None, z=None):
    return np.diag([x, x if y is None else y, x if z is None else z, 1.0])


# ================================================================ meshes (local) -> quads (F,4,3), flat (F,) bool
def m_sphere(seg=22, rings=14):
    Q = []
    for j in range(rings):
        p0, p1 = math.pi * j / rings, math.pi * (j + 1) / rings
        for i in range(seg):
            a, b = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
            pt = lambda p, q: (math.sin(p) * math.cos(q), math.cos(p), math.sin(p) * math.sin(q))
            Q.append([pt(p0, a), pt(p0, b), pt(p1, b), pt(p1, a)])
    return np.array(Q, float), np.zeros(len(Q), bool)


def m_cyl(r0, r1, h, seg=28, top=True, bot=True):
    th = np.linspace(0, 2 * math.pi, seg + 1)
    Q, F = [], []
    for i in range(seg):
        a, b = th[i], th[i + 1]
        Q.append([(r0 * math.cos(b), -h / 2, r0 * math.sin(b)), (r0 * math.cos(a), -h / 2, r0 * math.sin(a)),
                  (r1 * math.cos(a), h / 2, r1 * math.sin(a)), (r1 * math.cos(b), h / 2, r1 * math.sin(b))])
        F.append(False)
    for on, y, rr, sg in ((top, h / 2, r1, 1), (bot, -h / 2, r0, -1)):
        if not on or rr <= 0:
            continue
        for i in range(0, seg, 2):
            a, b, c = th[i], th[i + 1], th[min(i + 2, seg)]
            pts = [(0, y, 0), (rr * math.cos(a), y, rr * math.sin(a)), (rr * math.cos(b), y, rr * math.sin(b)), (rr * math.cos(c), y, rr * math.sin(c))]
            Q.append(pts if sg < 0 else pts[::-1])
            F.append(True)
    return np.array(Q, float), np.array(F, bool)


def _grid(half, r, step=1.4):
    a = max(0.0, half - r)
    inner = [-a]
    n = int(math.ceil(2 * a / step))
    for k in range(1, n):
        inner.append(-a + 2 * a * k / n)
    inner.append(a)
    outer = [half - r * 0.62, half - r * 0.2]
    vals = [-half] + [-v for v in outer[::-1]] + inner + outer + [half]
    vals = sorted(set(round(v, 5) for v in vals))
    return [v / half for v in vals]


def m_rbox(sx, sy, sz, r, step=3.0):
    half = np.array([sx, sy, sz]) / 2
    r = min(r, half.min() * 0.95)
    G = [_grid(h_, r, step) for h_ in half]
    Q = []

    def P(ax, sg, ax2, u, v):
        q = np.zeros(3)
        q[ax] = sg * half[ax]
        q[ax2[0]] = u * half[ax2[0]]
        q[ax2[1]] = v * half[ax2[1]]
        c = np.clip(q, -half + r, half - r)
        d = q - c
        n = np.linalg.norm(d)
        return c + (r * d / n if n > 1e-9 else 0)
    for ax, sg, ax2 in ((2, 1, (0, 1)), (2, -1, (0, 1)), (0, 1, (2, 1)), (0, -1, (2, 1)), (1, 1, (0, 2)), (1, -1, (0, 2))):
        gu, gv = G[ax2[0]], G[ax2[1]]
        for i in range(len(gu) - 1):
            for j in range(len(gv) - 1):
                pts = [P(ax, sg, ax2, gu[i], gv[j]), P(ax, sg, ax2, gu[i + 1], gv[j]), P(ax, sg, ax2, gu[i + 1], gv[j + 1]), P(ax, sg, ax2, gu[i], gv[j + 1])]
                nrm = np.cross(pts[2] - pts[0], pts[3] - pts[1])
                ctr = np.mean(pts, 0)
                if nrm @ (ctr - 0) < 0 and np.linalg.norm(nrm) > 0:
                    pts = pts[::-1]
                Q.append(pts)
    return np.array(Q, float), np.zeros(len(Q), bool)


def m_tbox(sxb, sxt, sy, sz, r):
    Q, F = m_rbox(sxb, sy, sz, r)
    Q = Q.copy()
    k = (sxb + (sxt - sxb) * (Q[..., 1] + sy / 2) / sy) / sxb
    Q[..., 0] *= k
    return Q, F


def m_tube(ro, ri, h, a0, a1, seg=20):
    th = np.linspace(a0, a1, seg + 1)
    Q, F = [], []
    for i in range(seg):
        a, b = th[i], th[i + 1]
        o = lambda r, ang, y: (r * math.cos(ang), y, r * math.sin(ang))
        Q.append([o(ro, b, -h / 2), o(ro, a, -h / 2), o(ro, a, h / 2), o(ro, b, h / 2)]); F.append(False)
        Q.append([o(ri, a, -h / 2), o(ri, b, -h / 2), o(ri, b, h / 2), o(ri, a, h / 2)]); F.append(False)
        Q.append([o(ro, a, h / 2), o(ri, a, h / 2), o(ri, b, h / 2), o(ro, b, h / 2)]); F.append(True)
        Q.append([o(ro, b, -h / 2), o(ri, b, -h / 2), o(ri, a, -h / 2), o(ro, a, -h / 2)]); F.append(True)
    for ang, sg in ((a0, 1), (a1, -1)):
        o = lambda r, y: (r * math.cos(ang), y, r * math.sin(ang))
        q = [o(ri, -h / 2), o(ro, -h / 2), o(ro, h / 2), o(ri, h / 2)]
        Q.append(q if sg > 0 else q[::-1]); F.append(True)
    return np.array(Q, float), np.array(F, bool)


def m_quad(sx, sy):
    return np.array([[(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0)]], float), np.array([True])


_MC = {}
TYPES = {"sph": 0, "cyl": 1, "box": 2, "quad": 3, "tbox": 4, "faces": 3, "tube": 1}


def mesh(kind, *a):
    k = (kind,) + tuple(round(x, 4) if isinstance(x, float) else x for x in a)
    if k not in _MC:
        _MC[k] = {"sph": m_sphere, "cyl": m_cyl, "box": m_rbox, "quad": m_quad, "tbox": m_tbox, "tube": m_tube}[kind](*a)
    return _MC[k]


# ================================================================ materials
MAT_PLASTIC, MAT_STUDS, MAT_BRICK, MAT_HAIR, MAT_GLASS, MAT_MATTE, MAT_GRASS, MAT_TILE = 0, 1, 2, 3, 4, 5, 6, 7
MAT_EMIT = 8          # V10 (EP003): self-lit surfaces (portal, glowing dream objects); colour may exceed 255 for bloom


class Scene:
    def __init__(self):
        self.prims = []
        self.decals = []     # (pts3 (k,3), rgb, parent prim, gloss, owner)
        self.texq = []       # (o, e1, e2, rgba(float), parent or -1, owner)

    def add(self, kind, args, M, color, gloss=0.6, layer=1, owner="env", mat=MAT_PLASTIC, shadow=True, step=None, bias=0.0, parent=-1):
        a = tuple(args)
        if kind == "box":
            a = tuple(args[:4]) + ((step if step is not None else (1000.0 if layer == 0 else 3.0)),)
        Q, flat = mesh(kind, *a)
        R, t = M[:3, :3], M[:3, 3]
        Pw = Q @ R.T + t
        Minv = np.linalg.inv(M)[:3]
        par = np.zeros(6)
        if kind == "cyl":
            par[:3] = args[:3]
        elif kind == "tube":
            par[:4] = (args[0], args[0], args[2], args[1])
        elif kind == "box":
            par[:4] = args[:4]
        elif kind == "tbox":
            par[:] = (args[0], args[2], args[3], args[4], args[1], 0)
        self.prims.append((TYPES[kind], par, Minv, Pw, flat, np.array(color, float), gloss, layer, owner, mat, shadow, bias, parent))
        return len(self.prims) - 1

    def trim_last(self, keep):
        p = list(self.prims[-1])
        p[3], p[4] = p[3][keep], p[4][keep]
        self.prims[-1] = tuple(p)

    def faces(self, quads, color, gloss=0.6, layer=1, owner="env", mat=MAT_PLASTIC, shadow=True):
        Q = []
        for q in quads:
            q = np.asarray(q, float)
            if len(q) == 3:
                q = np.vstack([q, q[2:3]])
            Q.append(q)
        Q = np.array(Q, float)
        self.prims.append((3, np.zeros(6), np.eye(4)[:3], Q, np.ones(len(Q), bool), np.array(color, float), gloss, layer, owner, mat, shadow, 0.0, -1))
        return len(self.prims) - 1

    def decal(self, pts3, rgb, parent, gloss=0.55, owner=None):
        self.decals.append((np.asarray(pts3, float), np.array(rgb, float), parent, gloss, owner))

    def tex(self, o, e1, e2, rgba, parent=-1, owner="env"):
        self.texq.append((np.asarray(o, float), np.asarray(e1, float), np.asarray(e2, float), rgba, parent, owner))


class Cam:
    def __init__(self, pos, target, fov=38.0, focus=None, ap=0.6, roll=0.0):
        self.pos = np.asarray(pos, float)
        self.target = np.asarray(target, float)
        f = self.target - self.pos
        self.dist = float(np.linalg.norm(f))
        f /= self.dist
        r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
        u = np.cross(r, f)
        if roll:
            a = math.radians(roll)
            r, u = r * math.cos(a) + u * math.sin(a), -r * math.sin(a) + u * math.cos(a)
        self.M = np.stack([r, u, f])
        self.fpx = (H / 2) / math.tan(math.radians(fov) / 2)
        self.focus = self.dist if focus is None else focus
        self.ap = ap

    def cam(self, P):
        return (P - self.pos) @ self.M.T

    def proj(self, Pc):
        z = np.maximum(Pc[..., 2], NEAR)
        return np.stack([W / 2 + self.fpx * Pc[..., 0] / z, H / 2 - self.fpx * Pc[..., 1] / z], -1)

    def world_to_screen(self, P):
        Pc = self.cam(np.asarray(P, float)[None])
        return self.proj(Pc)[0], Pc[0, 2]


# ================================================================ lighting rig
class Light:
    def __init__(self, key=(-0.55, 0.66, 0.5), key_col=(1.0, 0.93, 0.82), key_i=2.9, fill=(0.75, 0.25, 0.55), fill_col=(0.55, 0.68, 1.0), fill_i=0.32,
                 rim=(0.55, 0.45, -0.75), rim_col=(1.0, 0.82, 0.62), rim_i=1.0, sky=(0.42, 0.52, 0.72), ground=(0.34, 0.28, 0.21), amb_i=0.7,
                 env_top=(0.45, 0.6, 0.95), env_hor=(0.8, 0.72, 0.62), env_bot=(0.22, 0.2, 0.17), exposure=0.72, fog=(0.75, 0.82, 0.95), fog_k=0.0,
                 shadow_extent=34.0, shadow_res=2048):
        n = lambda v: np.array(v, float) / np.linalg.norm(v)
        self.key, self.fill, self.rim = n(key), n(fill), n(rim)
        self.key_c = np.array(key_col) * key_i
        self.fill_c = np.array(fill_col) * fill_i
        self.rim_c = np.array(rim_col) * rim_i
        self.sky, self.ground, self.amb_i = np.array(sky), np.array(ground), amb_i
        self.env_top, self.env_hor, self.env_bot = np.array(env_top), np.array(env_hor), np.array(env_bot)
        self.exposure, self.fog, self.fog_k = exposure, np.array(fog), fog_k
        self.sext, self.sres = shadow_extent, shadow_res


def env_color(R, L, gloss):
    """Environment seen in reflections: gradient sky + two soft boxes (big studio lights)."""
    y = R[:, 1:2]
    c = np.where(y > 0, L.env_hor + (L.env_top - L.env_hor) * np.sqrt(np.clip(y, 0, 1)), L.env_hor + (L.env_bot - L.env_hor) * np.clip(-y * 3, 0, 1))
    wdt = 0.06 + 0.25 * (1 - gloss[:, None])
    for d, inten in ((np.array([-0.45, 0.7, 0.55]), 3.6), (np.array([0.7, 0.35, 0.6]), 1.4)):
        d = d / np.linalg.norm(d)
        k = np.clip((R @ d)[:, None], -1, 1)
        box = np.clip((k - (1 - wdt)) / wdt, 0, 1) ** 2
        c = c + box * inten * (1 - 0.6 * (1 - gloss[:, None]))
    return c


def _vnoise(x, z, seed=0):
    """Smooth 2D value noise in [0, 1] (hash lattice + smoothstep bilinear)."""
    x = np.asarray(x, np.float64); z = np.asarray(z, np.float64)
    ix, iz = np.floor(x), np.floor(z)
    fx, fz = x - ix, z - iz
    ux, uz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)

    def h(a, b):
        return np.mod(np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453, 1.0)
    v00, v10, v01, v11 = h(ix, iz), h(ix + 1, iz), h(ix, iz + 1), h(ix + 1, iz + 1)
    return ((v00 * (1 - ux) + v10 * ux) * (1 - uz) + (v01 * (1 - ux) + v11 * ux) * uz).astype(np.float32)


def nrm(v):
    return v / (np.sqrt((v * v).sum(-1, keepdims=True)) + 1e-9)


def aces(x):
    return np.clip(x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)


# ================================================================ render
_SCACHE = {}


def render(sc, cam, L, sky_fn=None, shadow_center=None, freeze=0.0, colored=(), dof=True, bloom=0.06, want_depth=False, grade=None):
    pos, Mc, f = cam.pos, cam.M, cam.fpx
    # ---------------- gather faces
    PW, PRIM, FLAT, LAY, BIAS = [], [], [], [], []
    for i, pr in enumerate(sc.prims):
        PW.append(pr[3]); PRIM.append(np.full(len(pr[3]), i, np.int32)); FLAT.append(pr[4]); LAY.append(np.full(len(pr[3]), pr[7], np.int8)); BIAS.append(np.full(len(pr[3]), pr[11], np.float32))
    PW = np.concatenate(PW); PRIM = np.concatenate(PRIM); FLAT = np.concatenate(FLAT); LAY = np.concatenate(LAY); BIAS = np.concatenate(BIAS)
    nq = np.cross(PW[:, 2] - PW[:, 0], PW[:, 3] - PW[:, 1])
    nl = np.linalg.norm(nq, axis=1)
    okf = nl > 1e-9
    nq = nq / np.maximum(nl, 1e-12)[:, None]
    ctr = PW.mean(1)
    NF = len(PW)
    # attributes per prim
    np_ = len(sc.prims)
    PTYPE = np.array([p[0] for p in sc.prims], np.int8)
    PPAR = np.array([p[1] for p in sc.prims], np.float32)
    PMINV = np.array([p[2] for p in sc.prims], np.float32)
    PCOL = np.array([p[5] for p in sc.prims], np.float32)
    PGL = np.array([p[6] for p in sc.prims], np.float32)
    PMAT = np.array([p[9] for p in sc.prims], np.int8)
    PSHD = np.array([p[10] for p in sc.prims], bool)
    PPARENT = np.array([p[12] for p in sc.prims], np.int64)
    owners = [p[8] for p in sc.prims]
    PCOLOR_OWN = np.array([(o in colored) for o in owners], bool)
    # ---------------- camera-space faces
    Xc = (PW - pos) @ Mc.T
    nc = nq @ Mc.T
    dc = (nc * Xc[:, 0]).sum(1)
    front = (nq * (pos - ctr)).sum(1) > 0
    zmin = Xc[:, :, 2].min(1)
    vis = okf & front & (Xc[:, :, 2].max(1) > NEAR)
    S = cam.proj(Xc)
    inb = (S[:, :, 0].max(1) > -50) & (S[:, :, 0].min(1) < W + 50) & (S[:, :, 1].max(1) > -50) & (S[:, :, 1].min(1) < H + 50)
    vis &= inb
    zraw = Xc[:, :, 2].mean(1)
    zc = zraw - BIAS
    # hair is sorted per face like everything else (sorting whole lobes by their mean depth let the head
    # paint over the back of the hair shell and lobes pop in front of / behind each other)
    idb = np.full((H, W), -1, np.float32)
    # decal records (ids after faces)
    D = len(sc.decals)
    dec_key, dec_pts, dec_plane = [], [], []
    near_of_prim = np.full(np_, np.inf)
    vi = np.nonzero(vis)[0]
    np.minimum.at(near_of_prim, PRIM[vi], zc[vi])
    dec_attr = []
    par_ctr = {}
    for j, (p3, rgb, par, gl, own) in enumerate(sc.decals):
        c3 = p3.mean(0)
        nn = np.zeros(3)
        for k in range(len(p3)):
            a, b = p3[k], p3[(k + 1) % len(p3)]
            nn += np.cross(a - c3, b - c3)
        if np.linalg.norm(nn) < 1e-12:
            continue
        nn /= np.linalg.norm(nn)
        # orient the decal normal OUTWARD from its parent body (not towards the camera): otherwise the
        # facing test below always passes and prints show through the back of heads / torsos
        if par not in par_ctr:
            par_ctr[par] = sc.prims[par][3].reshape(-1, 3).mean(0)
        if nn @ (c3 - par_ctr[par]) < 0:
            nn = -nn
        pc = cam.cam(p3)
        if (pc[:, 2] < NEAR).any() or not np.isfinite(near_of_prim[par]):
            continue
        # visible only if the outward side faces the camera (cull grazing angles too)
        if ((pos - c3) @ nn) < 0.08 * np.linalg.norm(pos - c3):
            continue
        dec_key.append(near_of_prim[par] - 0.002 - 1e-6 * j)
        dec_pts.append(np.round(cam.proj(pc) * SCL).astype(np.int32))
        ncam = nn @ Mc.T
        dec_attr.append((ncam, float(ncam @ pc[0]), par, rgb, gl, own if own is not None else owners[par]))
    # textured quads
    T = len(sc.texq)
    tex_attr, tex_key, tex_pts = [], [], []
    for j, (o, e1, e2, rgba, par, own) in enumerate(sc.texq):
        corners = np.array([o, o + e1, o + e1 + e2, o + e2])
        nn = np.cross(e1, e2); nn /= np.linalg.norm(nn)
        c3 = corners.mean(0)
        if nn @ (pos - c3) <= 0:
            continue
        pc = cam.cam(corners)
        if (pc[:, 2] < NEAR).any():
            continue
        key = (near_of_prim[par] - 0.003) if par >= 0 and np.isfinite(near_of_prim[par]) else pc[:, 2].mean() - 0.01
        tex_key.append(key)
        tex_pts.append(np.round(cam.proj(pc) * SCL).astype(np.int32))
        ncam = nn @ Mc.T
        tex_attr.append((ncam, float(ncam @ pc[0]), o, e1, e2, rgba, own))
    # ---------------- rasterisation
    # layer 0 (ground plates) is painted back-to-front first; every other face (set AND characters) then goes
    # through a per-pixel depth test with the exact plane depth. Faces are visited back-to-front and a
    # near-coplanar face (within ZEPS) still wins as in the old painter, so flush trim keeps its look while
    # real occlusions (door glass vs door, hair lobes, arm vs torso, feet vs path) are resolved per pixel.
    ZEPS = 0.01
    order0 = vi[LAY[vi] == 0]
    order0 = order0[np.argsort(-zc[order0])]
    order1 = vi[LAY[vi] != 0]
    order1 = order1[np.argsort(-zc[order1], kind="stable")]
    Si = np.round(S * SCL).astype(np.int32)
    Si = np.clip(Si, -(1 << 28), 1 << 28)
    fcp = cv2.fillConvexPoly
    # faces crossing the near plane: clip them in camera space BEFORE projecting (projecting the vertices
    # behind the camera smeared long plates such as the curb into streaks across the frame)
    POLY = {}
    for k in np.nonzero(vis & (Xc[:, :, 2].min(1) < NEAR))[0]:
        Pc_, outp = Xc[k], []
        for i_ in range(4):
            a_, b_ = Pc_[i_], Pc_[(i_ + 1) % 4]
            ia, ib = a_[2] >= NEAR, b_[2] >= NEAR
            if ia:
                outp.append(a_)
            if ia != ib:
                outp.append(a_ + (NEAR - a_[2]) / (b_[2] - a_[2]) * (b_ - a_))
        if len(outp) >= 3:
            POLY[k] = np.clip(np.round(cam.proj(np.array(outp)) * SCL), -(1 << 28), 1 << 28).astype(np.int32)
        else:
            POLY[k] = None
    for k in order0:
        pts = POLY.get(k, Si[k]) if k in POLY else Si[k]
        if pts is not None:
            fcp(idb, pts, float(k), cv2.LINE_8, SH)
    RX = ((np.arange(W, dtype=np.float32) + 0.5 - W / 2) / f)
    RY = (-(np.arange(H, dtype=np.float32) + 0.5 - H / 2) / f)
    zb = np.full((H, W), np.inf, np.float32)
    # a planar face's depth lies between its nearest and farthest vertex: clamping to that range removes the
    # garbage depth of faces seen (almost) edge-on, whose plane passes near the camera (0/0 -> streaks)
    ZLO = np.maximum(Xc[:, :, 2].min(1), NEAR).astype(np.float32)
    ZHI = Xc[:, :, 2].max(1).astype(np.float32)
    # faces seen exactly edge-on project to slivers < 1 px wide; OpenCV still rasterises them as a 1-px line
    # whose plane depth is pure extrapolation -> they are left out of the depth test (neighbours cover them)
    e_ = np.roll(S, -1, axis=1) - S
    area_ = 0.5 * np.abs((S[:, :, 0] * np.roll(S[:, :, 1], -1, axis=1) - np.roll(S[:, :, 0], -1, axis=1) * S[:, :, 1]).sum(1))
    SLIVER = area_ / np.maximum(np.linalg.norm(e_, axis=2).max(1), 1e-6) < 0.6
    # Hair has densely tessellated crown fans. Adjacent projected faces
    # can all be subpixel, so discarding them opens holes at a distance.
    SLIVER[(PMAT[PRIM] == MAT_HAIR) & (PTYPE[PRIM] == 3)] = False
    for k in POLY:
        SLIVER[k] = POLY[k] is None
    g0 = idb >= 0
    if g0.any():
        ey, ex = np.nonzero(g0)
        fe = idb[g0].astype(np.int64)
        den = nc[fe, 0] * RX[ex] + nc[fe, 1] * RY[ey] + nc[fe, 2]
        with np.errstate(divide="ignore", invalid="ignore"):
            ze = dc[fe] / den
        ze = np.where(np.isfinite(ze) & (ze > 0) & ~SLIVER[fe], ze, ZHI[fe])
        ze = np.clip(ze, ZLO[fe], ZHI[fe])
        ze[~(ze > NEAR)] = np.inf
        zb[ey, ex] = ze
    for k in order1[~SLIVER[order1]]:
        pts = POLY[k] if k in POLY else Si[k]
        x0 = max(0, int(pts[:, 0].min()) >> SH); x1 = min(W, (int(pts[:, 0].max()) >> SH) + 2)
        y0 = max(0, int(pts[:, 1].min()) >> SH); y1 = min(H, (int(pts[:, 1].max()) >> SH) + 2)
        if x1 <= x0 or y1 <= y0:
            continue
        msk = np.zeros((y1 - y0, x1 - x0), np.uint8)
        fcp(msk, pts - np.array([x0 << SH, y0 << SH], np.int32), 1, cv2.LINE_8, SH)
        my, mx = np.nonzero(msk)
        if len(my) == 0:
            continue
        gy, gx = my + y0, mx + x0
        den = nc[k, 0] * RX[gx] + nc[k, 1] * RY[gy] + nc[k, 2]
        with np.errstate(divide="ignore", invalid="ignore"):
            zf = dc[k] / den
        zf = np.where(np.isfinite(zf) & (zf > 0), zf, ZHI[k])
        zf = np.clip(zf, ZLO[k], ZHI[k])
        zf = np.where(zf > NEAR, zf - BIAS[k], np.inf)
        win = zf <= zb[gy, gx] + ZEPS
        if win.any():
            zb[gy[win], gx[win]] = np.minimum(zf[win], zb[gy[win], gx[win]])
            idb[gy[win], gx[win]] = float(k)
    # textured quads. EP008: per-pixel depth test like the faces (before, they were painted on top of everything, so a
    # clock hand in front of its dial, or a person in front of a sign, vanished behind the texture). Back to front, with
    # a small tolerance so a texture still wins over the card, plate or dial it is printed on.
    TEPS = 0.04
    for jt in np.argsort(-np.array(tex_key), kind="stable") if tex_key else []:
        pts = tex_pts[jt]
        x0 = max(0, int(pts[:, 0].min()) >> SH); x1 = min(W, (int(pts[:, 0].max()) >> SH) + 2)
        y0 = max(0, int(pts[:, 1].min()) >> SH); y1 = min(H, (int(pts[:, 1].max()) >> SH) + 2)
        if x1 <= x0 or y1 <= y0:
            continue
        msk = np.zeros((y1 - y0, x1 - x0), np.uint8)
        fcp(msk, pts - np.array([x0 << SH, y0 << SH], np.int32), 1, cv2.LINE_8, SH)
        my, mx = np.nonzero(msk)
        if len(my) == 0:
            continue
        gy, gx = my + y0, mx + x0
        n_, d_ = tex_attr[jt][0], tex_attr[jt][1]
        den = n_[0] * RX[gx] + n_[1] * RY[gy] + n_[2]
        with np.errstate(divide="ignore", invalid="ignore"):
            zt = d_ / den
        zt = np.where(np.isfinite(zt) & (zt > NEAR), zt, np.inf)
        win = zt <= zb[gy, gx] + TEPS
        if win.any():
            zb[gy[win], gx[win]] = np.minimum(zt[win], zb[gy[win], gx[win]])
            idb[gy[win], gx[win]] = float(NF + 100000 + jt)
    # decals: rasterised into their own buffer (in their own order) and only kept on pixels where the
    # visible surface IS the decal's parent prim -> an arm or a curl in front of a print hides it
    if dec_key:
        idd = np.full((H, W), -1, np.float32)
        for jd in np.argsort(-np.array(dec_key), kind="stable"):
            cv2.fillPoly(idd, [dec_pts[jd]], float(NF + jd), cv2.LINE_8, SH)
        dpar = np.array([a[2] for a in dec_attr], np.int64)
        m = idd >= 0
        under = idb[m].astype(np.int64)
        uprim = np.where((under >= 0) & (under < NF), PRIM[np.clip(under, 0, NF - 1)], -2)
        dj_ = idd[m].astype(np.int64) - NF
        ok = uprim == dpar[dj_]
        ys_, xs_ = np.nonzero(m)
        idb[ys_[ok], xs_[ok]] = idd[m][ok]
    # ---------------- G-buffer
    idx = idb.astype(np.int64)
    valid = idx >= 0
    yy, xx = np.nonzero(valid)
    fi = idx[valid]
    n = len(fi)
    rx = ((xx + 0.5 - W / 2) / f).astype(np.float32)
    ry = (-(yy + 0.5 - H / 2) / f).astype(np.float32)
    isF = fi < NF
    isD = (fi >= NF) & (fi < NF + 100000)
    isT = fi >= NF + 100000
    fF = np.where(isF, fi, 0)
    # plane (camera space)
    PLN = np.zeros((n, 3), np.float32)
    PLD = np.zeros(n, np.float32)
    PLN[isF] = nc[fF[isF]]
    PLD[isF] = dc[fF[isF]]
    prim = np.zeros(n, np.int64)
    prim[isF] = PRIM[fF[isF]]
    # optional screen masks of chosen owners: render.mask_owners = {"name": {owners}} -> render.last_mask {"name": (H, W) bool}.
    # Off unless an episode sets it (EP006: shadow aura around the creatures, living lava).
    _mo = getattr(render, "mask_owners", None)
    if _mo:
        render.last_mask = {}
        for _nm, _set in _mo.items():
            _own = np.array([o in _set for o in owners], bool)
            _sel = np.zeros(n, bool)
            _sel[isF] = _own[prim[isF]]
            _mk = np.zeros((H, W), bool)
            _mk[yy[_sel], xx[_sel]] = True
            render.last_mask[_nm] = _mk
    alb = np.zeros((n, 3), np.float32)
    gl = np.zeros(n, np.float32)
    mat = np.zeros(n, np.int8)
    colored_px = np.zeros(n, bool)
    flatn = np.zeros(n, bool)
    flatn[isF] = FLAT[fF[isF]]
    alb[isF] = PCOL[prim[isF]]
    gl[isF] = PGL[prim[isF]]
    mat[isF] = PMAT[prim[isF]]
    colored_px[isF] = PCOLOR_OWN[prim[isF]]
    if isD.any():
        dj = fi[isD] - NF
        A_n = np.array([a[0] for a in dec_attr], np.float32)
        A_d = np.array([a[1] for a in dec_attr], np.float32)
        A_p = np.array([a[2] for a in dec_attr], np.int64)
        A_c = np.array([a[3] for a in dec_attr], np.float32)
        A_g = np.array([a[4] for a in dec_attr], np.float32)
        A_o = np.array([a[5] in colored for a in dec_attr], bool)
        PLN[isD] = A_n[dj]; PLD[isD] = A_d[dj]; prim[isD] = A_p[dj]; alb[isD] = A_c[dj]; gl[isD] = A_g[dj]; colored_px[isD] = A_o[dj]
        mat[isD] = MAT_PLASTIC
    if isT.any():
        tj = fi[isT] - NF - 100000
        PLN[isT] = np.array([a[0] for a in tex_attr], np.float32)[tj]
        PLD[isT] = np.array([a[1] for a in tex_attr], np.float32)[tj]
        flatn[isT] = True
        gl[isT] = 0.35
        colored_px[isT] = np.array([a[6] in colored for a in tex_attr], bool)[tj]
    den = PLN[:, 0] * rx + PLN[:, 1] * ry + PLN[:, 2]
    den = np.where(np.abs(den) < 1e-6, 1e-6, den)
    s = np.clip(PLD / den, NEAR, 5000).astype(np.float32)
    Xp = np.stack([rx * s, ry * s, s], 1)
    Pw = (pos.astype(np.float32) + Xp @ Mc.astype(np.float32))
    # exact ray-sphere hit for sphere primitives (facets are only a coverage proxy)
    sp_ = isF & (PTYPE[prim] == 0)
    if sp_.any():
        ii = np.nonzero(sp_)[0]
        Mi = PMINV[prim[ii]]
        p32 = pos.astype(np.float32)
        o = np.einsum("kij,j->ki", Mi[:, :, :3], p32) + Mi[:, :, 3]
        dv = np.einsum("kij,kj->ki", Mi[:, :, :3], Pw[ii] - p32)
        a = (dv * dv).sum(1); b = 2 * (o * dv).sum(1); c = (o * o).sum(1) - 1
        disc = b * b - 4 * a * c
        tt = (-b - np.sqrt(np.maximum(disc, 0))) / np.maximum(2 * a, 1e-9)
        ok = (disc > 0) & (tt > 0.5) & (tt < 1.05)
        jj = ii[ok]; tk = tt[ok]
        Pw[jj] = p32 + tk[:, None] * (Pw[jj] - p32)
        s[jj] = s[jj] * tk
        Xp[jj] = Xp[jj] * tk[:, None]
    hp_ = isF & (PPARENT[prim] >= 0)
    if hp_.any():
        ih = np.nonzero(hp_)[0]
        hid = PPARENT[prim[ih]]
        Mi = PMINV[hid]
        Lc = np.einsum("kij,kj->ki", Mi[:, :, :3], Pw[ih]) + Mi[:, :, 3]
        Rh = PPAR[hid, 0]
        hh = PPAR[hid, 2] / 2
        inside = (np.sqrt(Lc[:, 0] ** 2 + Lc[:, 2] ** 2) < Rh - 0.002) & (Lc[:, 1] < hh + 0.2) & (Lc[:, 1] > -hh - 0.2)
        if inside.any():
            ii = ih[inside]; hid2 = hid[inside]; Mi2 = Mi[inside]; R2 = Rh[inside]; h2 = hh[inside]
            o = np.einsum("kij,j->ki", Mi2[:, :, :3], pos.astype(np.float32)) + Mi2[:, :, 3]
            dv = np.einsum("kij,kj->ki", Mi2[:, :, :3], Pw[ii] - pos.astype(np.float32))
            a = dv[:, 0] ** 2 + dv[:, 2] ** 2
            b = 2 * (o[:, 0] * dv[:, 0] + o[:, 2] * dv[:, 2])
            c = o[:, 0] ** 2 + o[:, 2] ** 2 - R2 ** 2
            disc = b * b - 4 * a * c
            tt = (-b - np.sqrt(np.maximum(disc, 0))) / np.maximum(2 * a, 1e-9)
            Lh = o + tt[:, None] * dv
            ok = (disc > 0) & (tt > 0) & (np.abs(Lh[:, 1]) <= h2)
            jj = ii[ok]
            if len(jj):
                tk = tt[ok]
                Pw[jj] = pos.astype(np.float32) + tk[:, None] * (Pw[jj] - pos.astype(np.float32))
                s[jj] = s[jj] * tk
                Xp[jj] = Xp[jj] * tk[:, None]
                prim[jj] = hid2[ok]
                alb[jj] = PCOL[hid2[ok]]
                gl[jj] = PGL[hid2[ok]]
                mat[jj] = PMAT[hid2[ok]]
                flatn[jj] = False
    # textures
    if isT.any():
        ti = np.nonzero(isT)[0]
        tj = fi[ti] - NF - 100000
        for j in np.unique(tj):
            sel = ti[tj == j]
            o, e1, e2, rgba = tex_attr[j][2], tex_attr[j][3], tex_attr[j][4], tex_attr[j][5]
            d = Pw[sel] - o
            u = np.clip(d @ e1 / (e1 @ e1), 0, 0.9999)
            v = np.clip(d @ e2 / (e2 @ e2), 0, 0.9999)
            th, tw = rgba.shape[:2]
            px = rgba[np.minimum(((1 - v) * th).astype(int), th - 1), np.minimum((u * tw).astype(int), tw - 1)]   # EP008: v=0 -> row th crashed
            alb[sel] = px[:, :3]
    # normals
    N = np.zeros((n, 3), np.float32)
    an = ~flatn
    if an.any():
        ia = np.nonzero(an)[0]
        pid = prim[ia]
        Mi = PMINV[pid]
        Lc = np.einsum("kij,kj->ki", Mi[:, :, :3], Pw[ia]) + Mi[:, :, 3]
        typ = PTYPE[pid]
        nL = Lc.copy()
        c1 = typ == 1
        if c1.any():
            q = Lc[c1]
            rr = np.sqrt(q[:, 0] ** 2 + q[:, 2] ** 2) + 1e-9
            pp = PPAR[pid[c1]]
            nn1 = np.stack([q[:, 0] / rr, (pp[:, 0] - pp[:, 1]) / np.maximum(pp[:, 2], 1e-6), q[:, 2] / rr], 1)
            inner = (pp[:, 3] > 0) & (rr < (pp[:, 0] + pp[:, 3]) / 2)
            nn1[inner] *= -1
            nL[c1] = nn1
        c2 = typ == 2
        if c2.any():
            q = Lc[c2]
            pp = PPAR[pid[c2]]
            half = pp[:, :3] / 2
            r = np.minimum(pp[:, 3:4], half.min(1, keepdims=True) * 0.95)
            cc = np.clip(q, -half + r, half - r)
            dd = q - cc
            dn = np.linalg.norm(dd, axis=1)
            # flat interior: use dominant axis
            ax = np.argmax(np.abs(q) / half, 1)
            fallback = np.zeros_like(q)
            fallback[np.arange(len(q)), ax] = np.sign(q[np.arange(len(q)), ax])
            nL[c2] = np.where((dn > 1e-4)[:, None], dd / np.maximum(dn, 1e-9)[:, None], fallback)
        c4 = typ == 4
        if c4.any():
            q = Lc[c4]
            pp = PPAR[pid[c4]]
            sxb, sy_, sz_, r_, sxt = pp[:, 0], pp[:, 1], pp[:, 2], pp[:, 3], pp[:, 4]
            kk = (sxb + (sxt - sxb) * (q[:, 1] + sy_ / 2) / sy_) / sxb
            ky = (sxt - sxb) / sy_ / sxb
            qb = q.copy(); qb[:, 0] = q[:, 0] / kk
            half = np.stack([sxb, sy_, sz_], 1) / 2
            r = np.minimum(r_[:, None], half.min(1, keepdims=True) * 0.95)
            cc = np.clip(qb, -half + r, half - r)
            dd = qb - cc
            dn = np.linalg.norm(dd, axis=1)
            ax = np.argmax(np.abs(qb) / half, 1)
            fb = np.zeros_like(qb); fb[np.arange(len(qb)), ax] = np.sign(qb[np.arange(len(qb)), ax])
            nb = np.where((dn > 1e-4)[:, None], dd / np.maximum(dn, 1e-9)[:, None], fb)
            nL[c4] = np.stack([nb[:, 0] / kk, nb[:, 1] - qb[:, 0] * ky * nb[:, 0] / kk, nb[:, 2]], 1)
        Nw = np.einsum("kji,kj->ki", Mi[:, :, :3], nL)
        N[ia] = nrm(Nw)
    if flatn.any():
        N[flatn] = PLN[flatn] @ Mc
        nn = N[flatn]
        N[flatn] = nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9)
    # Blend adjacent face normals across molded hair to soften specular facets.
    hair_pixels = np.flatnonzero((mat == MAT_HAIR) & (fi < NF) & (PTYPE[prim] == 3))
    if len(hair_pixels):
        face_ids = fi[hair_pixels]
        for pid in np.unique(prim[hair_pixels]):
            mesh_faces = np.flatnonzero(PRIM == pid)
            corners = PW[mesh_faces]
            _, indices = np.unique(corners.reshape(-1,3).round(6),axis=0,return_inverse=True)
            indices = indices.reshape(-1,4)
            normals = np.zeros((indices.max()+1,3))
            for col in range(4):
                np.add.at(normals,indices[:,col],nq[mesh_faces]*nl[mesh_faces,None])
            normals = nrm(normals)
            chosen = prim[hair_pixels] == pid
            pixels = hair_pixels[chosen]
            local_faces = np.searchsorted(mesh_faces,face_ids[chosen])
            distances = np.linalg.norm(corners[local_faces]-Pw[pixels,None,:],axis=-1)
            weights = 1/np.maximum(distances,.0001)**2
            N[pixels] = nrm((normals[indices[local_faces]]*weights[...,None]).sum(1))
    V = pos.astype(np.float32) - Pw
    V = nrm(V)
    flip = (N * V).sum(1) < -0.3
    N[flip] *= -1
    # procedural details
    occ_extra = np.ones(n, np.float32)
    ms = mat == MAT_STUDS
    if ms.any():
        q = Pw[ms]
        fx = np.mod(q[:, 0], 2.0) - 1.0
        fz = np.mod(q[:, 2], 2.0) - 1.0
        dr = np.sqrt(fx * fx + fz * fz)
        rim = np.clip(1 - np.abs(dr - 0.62) / 0.07, 0, 1)
        out = np.clip((dr - 0.62) / 0.06, 0, 1) * np.clip((0.95 - dr) / 0.33, 0, 1)
        tilt = np.stack([fx / (dr + 1e-6), np.zeros_like(dr), fz / (dr + 1e-6)], 1)
        nn = N[ms] + tilt * (rim * 0.9)[:, None]
        N[ms] = nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9)
        occ_extra[ms] = 1 - 0.45 * out
        inner = dr < 0.55
        alb[ms] = alb[ms] * np.where(inner, 1.05, 1.0)[:, None]
    mb = mat == MAT_BRICK
    if mb.any():
        q = Pw[mb]
        nb = N[mb]
        hz = np.where(np.abs(nb[:, 0]) > np.abs(nb[:, 2]), q[:, 2], q[:, 0])
        row = np.floor(q[:, 1] / 2.4)
        gy_ = np.abs(np.mod(q[:, 1], 2.4) - 1.2)
        gx_ = np.abs(np.mod(hz + row * 4.0, 8.0) - 4.0)
        seam = np.clip((0.07 - (1.2 - gy_)) / 0.04, 0, 1)
        seam = np.maximum(seam, np.clip((0.07 - (4.0 - gx_)) / 0.04, 0, 1))
        occ_extra[mb] = 1 - 0.55 * seam
        var = (np.sin(row * 12.9898 + np.floor((hz + row * 4.0) / 8.0) * 78.233) * 43758.5453) % 1.0
        alb[mb] = alb[mb] * (0.94 + 0.1 * var)[:, None]
    mt = mat == MAT_TILE
    if mt.any():
        q = Pw[mt]
        gx_ = np.abs(np.mod(q[:, 0], 4.0) - 2.0)
        gz_ = np.abs(np.mod(q[:, 2], 4.0) - 2.0)
        seam = np.maximum(np.clip((0.06 - (2.0 - gx_)) / 0.03, 0, 1), np.clip((0.06 - (2.0 - gz_)) / 0.03, 0, 1))
        occ_extra[mt] = 1 - 0.5 * seam
    mg = mat == MAT_GRASS
    if mg.any():
        q = Pw[mg]
        fx = np.mod(q[:, 0], 2.0) - 1.0
        fz = np.mod(q[:, 2], 2.0) - 1.0
        dr = np.sqrt(fx * fx + fz * fz)
        rim = np.clip(1 - np.abs(dr - 0.62) / 0.07, 0, 1)
        tilt = np.stack([fx / (dr + 1e-6), np.zeros_like(dr), fz / (dr + 1e-6)], 1)
        nn = N[mg] + tilt * (rim * 0.45)[:, None]          # studs subtler under the grass texture (V3)
        N[mg] = nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9)
        occ_extra[mg] = 1 - 0.25 * np.clip((dr - 0.62) / 0.06, 0, 1) * np.clip((0.95 - dr) / 0.33, 0, 1)
        # V3: lawn look - patchy colour (fbm), dry/yellow spots, fine blade-scale grain, darker damp hollows
        n1 = 0.6 * _vnoise(q[:, 0] / 9.0, q[:, 2] / 9.0, 1) + 0.4 * _vnoise(q[:, 0] / 3.7, q[:, 2] / 3.7, 2)
        n2 = _vnoise(q[:, 0] / 21.0 + 7.3, q[:, 2] / 21.0 - 2.1, 3)
        n3 = 0.5 * _vnoise(q[:, 0] / 0.42, q[:, 2] / 0.42, 4) + 0.5 * _vnoise(q[:, 0] / 0.17, q[:, 2] / 0.55, 5)
        a_ = alb[mg] * (0.78 + 0.36 * n1)[:, None] * (0.86 + 0.24 * n3)[:, None]
        dry = (np.clip((n2 - 0.6) / 0.25, 0, 1) * 0.38)[:, None]
        a_ = a_ * (1 - dry) + dry * np.array([158.0, 164.0, 72.0], np.float32)
        damp = (np.clip((0.3 - n1) / 0.3, 0, 1) * 0.18)[:, None]
        alb[mg] = a_ * (1 - damp) + damp * np.array([40.0, 96.0, 36.0], np.float32)
        tilt2 = np.stack([_vnoise(q[:, 0] / 0.3, q[:, 2] / 0.3, 6) - 0.5, np.zeros_like(n3), _vnoise(q[:, 0] / 0.3 + 3.1, q[:, 2] / 0.3, 7) - 0.5], 1)
        nn = N[mg] + tilt2 * 0.35
        N[mg] = nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9)
    # ---------------- shadow map
    sm_res, E = L.sres, L.sext
    lz = -L.key
    lx = np.cross([0, 1, 0], lz); lx /= np.linalg.norm(lx)
    ly = np.cross(lz, lx)
    cen = np.asarray(shadow_center if shadow_center is not None else cam.target, float)
    sc_ = sm_res / (2 * E)
    nstat = getattr(sc, "static_count", 0)
    PLAY = np.array([p[7] for p in sc.prims], np.int8)
    caster = PSHD & (PLAY != 0)

    def shadow_depth(prim_mask):
        sel = caster & prim_mask
        sidx = np.nonzero(sel[PRIM] & okf)[0]
        smd = np.full((sm_res, sm_res), np.inf, np.float32)
        if len(sidx) == 0:
            return smd
        Pl = PW[sidx] - cen
        U_ = Pl @ lx; V_ = Pl @ ly; Wd = Pl @ lz
        inr = (U_.max(1) > -E) & (U_.min(1) < E) & (V_.max(1) > -E) & (V_.min(1) < E)
        sidx, U_, V_, Wd = sidx[inr], U_[inr], V_[inr], Wd[inr]
        SP = np.stack([(U_ + E) * sc_, (E - V_) * sc_], -1)
        # drop faces the sun sees edge-on (sliver < 0.6 texel): their extrapolated depth leaked light lines
        e_ = np.roll(SP, -1, axis=1) - SP
        ar_ = 0.5 * np.abs((SP[:, :, 0] * np.roll(SP[:, :, 1], -1, axis=1) - np.roll(SP[:, :, 0], -1, axis=1) * SP[:, :, 1]).sum(1))
        keep_ = ar_ / np.maximum(np.linalg.norm(e_, axis=2).max(1), 1e-6) >= 0.6
        sidx, U_, V_, Wd, SP = sidx[keep_], U_[keep_], V_[keep_], Wd[keep_], SP[keep_]
        SPi = np.clip(np.round(SP * SCL), -(1 << 28), 1 << 28).astype(np.int32)
        smid = np.full((sm_res, sm_res), -1, np.float32)
        for k in np.argsort(-Wd.mean(1)):
            fcp(smid, SPi[k], float(k), cv2.LINE_8, SH)
        si = smid.astype(np.int64)
        sv = si >= 0
        ty, tx = np.nonzero(sv)
        sk = si[sv]
        fnorm = nq[sidx[sk]]
        nlx, nly, nlz = fnorm @ lx, fnorm @ ly, fnorm @ lz
        dpl = (fnorm * (PW[sidx[sk], 0] - cen)).sum(1)
        uu = (tx + 0.5) / sc_ - E
        vv = E - (ty + 0.5) / sc_
        ok_ = np.abs(nlz) > 0.05
        dd_ = np.where(ok_, (dpl - uu * nlx - vv * nly) / np.where(ok_, nlz, 1), Wd[sk].mean(1))
        smd[ty, tx] = np.clip(dd_, Wd[sk].min(1), Wd[sk].max(1))   # a planar face lies within its vertex depths
        return smd
    pmask_static = np.zeros(np_, bool); pmask_static[:nstat] = True
    ckey = (id(sc.prims[0]) if nstat else None, nstat, tuple(np.round(cen, 3)), E, sm_res, tuple(np.round(L.key, 4)))
    if nstat and _SCACHE.get("key") == ckey:
        smd_s = _SCACHE["smd"]
    else:
        smd_s = shadow_depth(pmask_static)
        if nstat:
            _SCACHE.clear(); _SCACHE["key"] = ckey; _SCACHE["smd"] = smd_s
    smd = np.minimum(smd_s, shadow_depth(~pmask_static))
    # lookup (with normal offset), PCF
    ndl = np.clip(N @ L.key, 0, 1)
    Po = Pw + N * 0.07 - cen
    pu, pv, pw = Po @ lx, Po @ ly, Po @ lz
    bias = 0.05 + 0.12 * (1 - ndl)
    fxs = (pu + E) * sc_ - 0.5
    fys = (E - pv) * sc_ - 0.5
    taps = [(0, 0), (1.6, 0.3), (-1.4, 0.9), (0.4, -1.7), (-0.6, -1.2), (1.1, 1.5), (-1.8, -0.2), (0.9, -0.9), (-0.3, 1.9), (2.2, -1.1), (-2.1, 1.6), (0.2, 2.6)]
    lit = np.zeros(n, np.float32)
    softness = getattr(L, "shadow_softness", 1.6)
    for dx, dy in taps:
        ix = np.clip(np.round(fxs + dx * softness).astype(np.int64), 0, sm_res - 1)
        iy = np.clip(np.round(fys + dy * softness).astype(np.int64), 0, sm_res - 1)
        lit += (pw - bias <= smd[iy, ix])
    lit /= len(taps)
    outside = (np.abs(pu) > E) | (np.abs(pv) > E)
    lit[outside] = 1.0
    limg = np.ones((H, W), np.float32); limg[yy, xx] = lit
    wimg = np.zeros((H, W), np.float32); wimg[yy, xx] = 1.0
    lb = cv2.GaussianBlur(limg * wimg, (0, 0), 2.4); wb = cv2.GaussianBlur(wimg, (0, 0), 2.4)
    lit = (lb / np.maximum(wb, 1e-3))[yy, xx]
    # ---------------- SSAO (half res)
    hh, ww = H // 2, W // 2
    Xfull = np.zeros((H, W, 3), np.float32)
    Nfull = np.zeros((H, W, 3), np.float32)
    Xfull[yy, xx] = Xp
    Nfull[yy, xx] = N @ Mc.T
    Xh = Xfull[::2, ::2]
    Nh = Nfull[::2, ::2]
    zh = Xh[:, :, 2]
    vh = zh > 0
    gy2, gx2 = np.mgrid[0:hh, 0:ww]
    rad = np.clip(1.1 * (f / 2) / np.maximum(zh, 0.3), 2, 70)
    bay = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16.0
    rot = bay[gy2 % 4, gx2 % 4]
    occ = np.zeros((hh, ww), np.float32)
    NS = 10
    for k in range(NS):
        a = 2 * math.pi * (k + rot) / NS
        rr = rad * ((k + 0.5) / NS) ** 0.6
        sx = np.clip((gx2 + np.cos(a) * rr).astype(np.int64), 0, ww - 1)
        sy = np.clip((gy2 + np.sin(a) * rr).astype(np.int64), 0, hh - 1)
        Sx = Xh[sy, sx]
        vvv = Sx - Xh
        ok = Sx[:, :, 2] > 0
        dd = (vvv * vvv).sum(2)
        dt = (vvv * Nh).sum(2)
        occ += np.where(ok, np.clip(dt - 0.015 * zh, 0, None) / (dd + 0.05) * np.clip(1 - dd / 9.0, 0, 1), 0)
    ao = np.clip(1 - 1.35 * occ / NS, 0, 1) ** 1.15
    ao[~vh] = 1
    ao = cv2.GaussianBlur(ao, (0, 0), 2.6)
    ao_full = cv2.resize(ao, (W, H), interpolation=cv2.INTER_LINEAR)[yy, xx] * occ_extra
    # ---------------- shading (linear)
    a_lin = (alb / 255.0) ** 2.2
    if freeze > 0:
        g = (a_lin @ np.array([0.3, 0.59, 0.11], np.float32))[:, None]
        tint = g * np.array([0.82, 0.9, 1.12], np.float32)
        a_lin = np.where(colored_px[:, None], a_lin, a_lin * (1 - freeze) + tint * freeze)
    ndf = np.clip(N @ L.fill, 0, 1)
    ndr = np.clip(N @ L.rim, 0, 1)
    hemi = (0.5 + 0.5 * N[:, 1:2])
    amb = (L.ground + (L.sky - L.ground) * hemi) * L.amb_i
    diff = a_lin * (L.key_c * (ndl * lit)[:, None] + L.fill_c * ndf[:, None] + amb * ao_full[:, None] + L.rim_c * (0.15 * ndr)[:, None])
    e = 14.0 * (55.0 ** gl)
    Hk = L.key + V
    Hk = nrm(Hk)
    ndh = np.clip((N * Hk).sum(1), 0, 1)
    vdh = np.clip((V * Hk).sum(1), 0, 1)
    Fs = 0.04 + 0.96 * (1 - vdh) ** 5
    spec_k = ((e + 8) / (8 * math.pi)) * ndh ** e * Fs * ndl * lit
    Hr = L.rim + V
    Hr = nrm(Hr)
    spec_r = ((e + 8) / (8 * math.pi)) * np.clip((N * Hr).sum(1), 0, 1) ** e * (0.04 + 0.96 * (1 - np.clip((V * Hr).sum(1), 0, 1)) ** 5) * ndr
    ndv = np.clip((N * V).sum(1), 0, 1)
    Rf = 2 * ndv[:, None] * N - V
    Fe = 0.04 + 0.96 * (1 - ndv) ** 5
    envc = env_color(Rf, L, gl)
    glass = mat == MAT_GLASS
    matte = mat == MAT_MATTE
    ks = np.where(matte, 0.15, 1.0) * (0.25 + 0.75 * gl)
    col = diff + (L.key_c * spec_k[:, None] + L.rim_c * spec_r[:, None]) * ks[:, None] + envc * (Fe * gl * gl * np.where(matte, 0.1, 1.0) * np.where(glass, 3.0, 1.0) * (0.35 + 0.65 * ao_full))[:, None]
    # V11 (EP007): dynamic point lights - L.points = [(pos xyz, rgb 0..1, intensity, range), ...] (portal, aura, screens,
    # energy tanks). Lambert + Blinn-Phong with Fresnel, inverse-square falloff with a smooth window to zero at `range`,
    # wrapped a little (soft emitters), dimmed by AO so contact areas stay grounded. No shadow map per point light
    # (cost); the key light keeps the hard shadows. Empty list = old behaviour, bit for bit.
    for pl in (getattr(L, "points", None) or ()):
        pp, pc, pi_, prange = np.asarray(pl[0], np.float32), np.asarray(pl[1], np.float32), float(pl[2]), float(pl[3])
        dv = pp[None, :] - Pw
        d2 = (dv * dv).sum(1)
        dl = np.sqrt(d2) + 1e-6
        Ld = dv / dl[:, None]
        win = np.clip(1 - (dl / prange) ** 4, 0, 1) ** 2
        att = pi_ * win / (1.0 + d2 / (0.12 * prange * prange))
        if not np.any(att > 1e-4):
            continue
        ndp = np.clip(((N * Ld).sum(1) + 0.25) / 1.25, 0, 1)
        Hp = nrm(Ld + V)
        sp = ((e + 8) / (8 * math.pi)) * np.clip((N * Hp).sum(1), 0, 1) ** e * (0.04 + 0.96 * (1 - np.clip((V * Hp).sum(1), 0, 1)) ** 5) * ndp
        k_ = (att * (0.45 + 0.55 * ao_full))[:, None]
        col += (a_lin * ndp[:, None] + (sp * ks)[:, None]) * pc[None, :] * k_
    # fog by distance
    if L.fog_k > 0:
        fg = 1 - np.exp(-np.maximum(s - 25, 0) * L.fog_k)
        col = col * (1 - fg[:, None]) + L.fog * fg[:, None]
    # optional contour light for chosen owners (L.edge = (owners, rgb, strength)): a fresnel edge that stays
    # readable through fog, so dark creatures separate from dark rock (EP006). Off unless a Light sets it.
    edge = getattr(L, "edge", None)
    for eg in ([edge] if edge and isinstance(edge[0], tuple) and isinstance(edge[0][0], str) else (edge or [])):
        own_e = np.array([o in eg[0] for o in owners], bool)[prim]       # one entry or a list of (owners, rgb, k)
        if own_e.any():
            rimk = (1 - ndv[own_e]) ** 2.6 * (0.35 + 0.65 * ndr[own_e]) * eg[2]
            col[own_e] += np.array(eg[1], np.float32) * rimk[:, None]
    # self-lit surfaces ignore lights, AO and fog (V10)
    emit = mat == MAT_EMIT
    if emit.any():
        col[emit] = a_lin[emit]
    # ---------------- background
    img = np.zeros((H, W, 3), np.float32)
    if sky_fn is not None:
        img[:] = sky_fn(cam, freeze)
    img[yy, xx] = col
    img *= L.exposure
    # bloom
    if bloom:
        small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        hi = np.clip(small - 1.0, 0, 8)
        bl = cv2.GaussianBlur(hi, (0, 0), 6) + cv2.GaussianBlur(hi, (0, 0), 18)
        img += cv2.resize(bl, (W, H), interpolation=cv2.INTER_LINEAR) * bloom
    out = aces(img)
    lum = (out @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    out = np.clip(lum + (out - lum) * 1.15, 0, 1)
    out = np.clip(out + 0.18 * (out - out * out) * (2 * out - 1) * -1.0 + 0.1 * (out - 0.5) * out * (1 - out) * 4, 0, 1)
    if grade is not None:
        out = grade(out)
    out = np.clip(out, 0, 1) ** (1 / 2.2)
    o8 = (out * 255 + 0.5).astype(np.uint8)[:, :, ::-1].copy()
    # depth of field (mild)
    zfull = np.full((H, W), 1e4, np.float32)
    zfull[yy, xx] = s
    if getattr(render, "keep_depth", False):         # opt-in (EP006 film pass): depth + light of the last frame
        render.last_depth, render.last_light = zfull, L
    if dof and cam.ap > 0:
        coc = np.clip(np.abs(zfull - cam.focus) / np.maximum(zfull, 1e-3) * cam.ap * 6.0, 0, 2.0)
        b1 = cv2.GaussianBlur(o8, (0, 0), 1.6).astype(np.float32)
        b2 = cv2.GaussianBlur(o8, (0, 0), 3.6).astype(np.float32)
        cm = cv2.GaussianBlur(coc, (0, 0), 2)[..., None]
        o = o8.astype(np.float32)
        w1 = np.clip(cm, 0, 1); w2 = np.clip(cm - 1, 0, 1)
        o8 = (o * (1 - w1) + b1 * (w1 - w2) + b2 * w2).astype(np.uint8)
    # edge AA on id discontinuities
    e_ = np.zeros((H, W), np.uint8)
    e_[:, 1:] |= (idx[:, 1:] != idx[:, :-1])
    e_[1:, :] |= (idx[1:, :] != idx[:-1, :])
    e_ = cv2.dilate(e_, np.ones((2, 2), np.uint8))
    bl = cv2.GaussianBlur(o8, (0, 0), 0.75)
    m = cv2.GaussianBlur(e_.astype(np.float32), (0, 0), 0.7)[..., None]
    m = np.clip(m * 1.6, 0, 1)
    o8 = (o8 * (1 - m) + bl * m).astype(np.uint8)
    # vignette
    if getattr(render, "_vig_size", None) != (W, H):     # cached per size (draft renders use a smaller image)
        render._vig_size = (W, H)
        vy, vx = np.mgrid[0:H, 0:W]
        render._vig = (1 - 0.28 * np.clip(((vx - W / 2) ** 2 / (W * 0.7) ** 2 + (vy - H / 2) ** 2 / (H * 0.62) ** 2) - 0.25, 0, 1))[..., None].astype(np.float32)
    o8 = (o8 * render._vig).astype(np.uint8)
    if want_depth:
        return o8, zfull, idx
    return o8
