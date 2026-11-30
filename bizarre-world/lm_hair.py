"""Moulded LEGO-style hair pieces (replaces the stacked-sphere hair of mfig.hair for the new cast).

Every piece is ONE continuous sculpted shell, like a real injection-moulded hair part:
  * a radial surface r(theta, y) around the head (local head frame: y up, +z = face),
  * strand grooves carved into it (meridian strands for fringe styles, front-to-back strands for swept styles),
  * a pointed / scalloped lower edge (strand tips) and a visible rim thickness,
  * smooth shading through r3d2's type-5 normal lookup (needs patches/r3d2_smooth_mesh.patch).

Styles (reference photos: swept dark-brown piece, tan shaggy fringe piece, bob / long pieces):
  lm_tousled  - shaggy, fringe over the forehead, pointed tips (Tiko)
  lm_swept    - combed back with a side part and a front quiff (Dad)
  lm_updo     - waved, combed back into a sculpted bun (Grandma)
  lm_bob      - straight bob with a blunt fringe (Sister)
  lm_long     - long straight hair to the shoulders, middle-ish part
Any other hair name falls through to the original mfig.hair.
"""
import math
import numpy as np

import mfig
import r3d2
from r3d2 import Mt, Mx, MAT_HAIR

HEAD_R = mfig.HEAD_R
R_IN = HEAD_R + 0.012          # rim sits flush on the head
TWO_PI = 2 * math.pi


def _ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _ridge(u, sharp=0.55):
    """Rounded strand crests with crisp valleys. u in radians of the strand period."""
    return np.abs(np.cos(u * 0.5)) ** sharp


def _dome(y, a, yc, ytop):
    k = np.clip((y - yc) / (ytop - yc), 0.0, 1.0)
    return a * np.sqrt(np.maximum(1.0 - k * k, 0.0))


# ============================================================ styles: r(th, y), edge(th), ytop
class Style:
    ytop = 1.62
    a = 1.38          # shell radius on the sides
    yc = 0.5          # where the dome starts
    nt, ny = 300, 64

    def base(self, th, y):
        return _dome(y, self.a, self.yc, self.ytop)

    def detail(self, th, y, r0):
        return 0.0

    def r(self, th, y):
        r0 = self.base(th, y)
        r = r0 + self.detail(th, y, r0)
        snug = np.where(y < 0.86, R_IN + 0.06, 0.0)   # never inside the head below the top lip
        return np.maximum(r, snug)

    def edge(self, th):
        raise NotImplementedError


def _band(th, front, side, back, fw=0.75, bw=2.2):
    """Smooth hairline height by azimuth: front (|th| < fw) -> side -> back (|th| > bw)."""
    a = np.abs(th)
    s1 = _ss(fw * 0.7, fw * 1.6, a)
    s2 = _ss(bw * 0.8, bw * 1.2, a)
    return front * (1 - s1) + side * s1 * (1 - s2) + back * s2


class Tousled(Style):
    a = 1.42

    def g(self, th, y):          # strand coordinate: meridians with a sweep to one side and a wave
        return th + 0.22 * (self.ytop - y) + 0.035 * np.sin(4 * y + 2 * th)

    def detail(self, th, y, r0):
        amp = 0.03 + 0.035 * _ss(1.4, 0.0, y)
        return amp * _ridge(TWO_PI * self.g(th, y) / 0.36, 0.8) + 0.05 * _ss(0.9, 0.0, np.abs(th)) * _ss(0.6, 1.1, y) * (1.4 - y)

    def edge(self, th):
        base = _band(th, 0.74, -0.12, -0.7)
        tip_len = _band(th, 0.12, 0.16, 0.2)
        # tips follow the strand coordinate at the lower edge
        return base - tip_len * _ridge(TWO_PI * self.g(th, base) / 0.36, 3.0)


class Swept(Style):
    a = 1.36
    yc = 0.55
    PART = 0.42

    def detail(self, th, y, r0):
        x, z = r0 * np.sin(th), r0 * np.cos(th)
        # strands run front-to-back over the top, combed back on the sides and fan down the back; the
        # field's pole sits below the nape (outside the piece) so there is no whorl on the back of the head
        psi = np.arctan2(x, y + 1.0) + 0.02 * np.sin(2.5 * z)
        amp = 0.03 + 0.015 * _ss(1.3, 0.2, y)
        d = amp * _ridge(TWO_PI * psi / 0.13, 0.75)
        # front quiff: volume above the forehead, swept to the right of the part
        d += 0.16 * np.exp(-((th + 0.15) / 0.75) ** 2) * np.exp(-((y - 1.05) / 0.32) ** 2)
        # side part: a crisp valley on top
        part = np.exp(-((x - self.PART) / 0.045) ** 2) * _ss(0.95, 1.15, y) * _ss(-0.9, -0.2, z)
        return d - 0.07 * part

    def edge(self, th):
        base = _band(th, 0.86, 0.0, -0.7, fw=0.7)
        return base - 0.06 * _ridge(TWO_PI * th / 0.3, 4.0) * _ss(1.2, 2.4, np.abs(th))


class Updo(Style):
    a = 1.37
    yc = 0.55

    def detail(self, th, y, r0):
        x, z = r0 * np.sin(th), r0 * np.cos(th)
        psi = np.arctan2(x, y + 1.0)
        wave = 0.05 * np.sin(4.0 * z + 1.5 * y)                     # permed waves running back
        amp = 0.04
        return amp * _ridge(TWO_PI * (psi + wave) / 0.14, 0.75) + 0.06 * np.exp(-((y - 0.8) / 0.3) ** 2) * (np.abs(th) > 0.6)

    def edge(self, th):
        return _band(th, 0.84, 0.05, -0.62, fw=0.7) - 0.06 * _ridge(TWO_PI * th / 0.25, 3.0) * _ss(0.8, 1.4, np.abs(th))


class Bob(Style):
    a = 1.44
    yc = 0.45

    def base(self, th, y):
        r = _dome(y, self.a, self.yc, self.ytop)
        return r - 0.06 * _ss(0.0, -0.45, y)                         # bob curls in at the bottom

    def detail(self, th, y, r0):
        return 0.025 * _ridge(TWO_PI * th / 0.26, 0.8)

    def edge(self, th):
        return _band(th, 0.7, -0.3, -0.42, fw=0.62)


class Long(Style):
    a = 1.42
    yc = 0.45
    nt, ny = 200, 56

    def g(self, th, y):
        return th + 0.03 * np.sin(4 * y)

    def detail(self, th, y, r0):
        return 0.025 * _ridge(TWO_PI * self.g(th, y) / 0.26, 0.8) + 0.05 * _ss(0.4, -1.2, y)

    def edge(self, th):
        base = _band(th, 0.7, -1.25, -1.55, fw=0.62)
        return base - 0.1 * _ridge(TWO_PI * th / 0.3, 3.0) * _ss(0.9, 1.3, np.abs(th))


class Bun(Style):
    """Sculpted knot: spiral strands around a squashed sphere (own local frame)."""
    rb = 0.56
    ytop = 0.56
    nt, ny = 160, 32

    def r(self, th, y):
        r0 = np.sqrt(np.maximum(self.rb ** 2 - y ** 2, 1e-6)) * 1.08
        return r0 + 0.035 * _ridge(TWO_PI * (th + 1.1 * y) / 0.75, 0.8) * (r0 / self.rb)

    def edge(self, th):
        return np.full_like(th, -0.5)


STYLES = {"lm_tousled": Tousled(), "lm_swept": Swept(), "lm_updo": Updo(), "lm_bob": Bob(), "lm_long": Long()}
_BUN = Bun()


# ============================================================ mesh + normal grid
def _P(st, th, y):
    r = st.r(th, y)
    return np.stack([r * np.sin(th), y, r * np.cos(th)], -1)


_GRID = {}


def _normal_grid(name, st, y0=-1.8, nth=1440, nyg=520):
    if name in _GRID:
        return _GRID[name]
    th = np.linspace(-math.pi, math.pi, nth, endpoint=False)
    ys = np.linspace(y0, st.ytop - 1e-3, nyg)
    T, Y = np.meshgrid(th, ys)
    e = 1e-3
    Pt = (_P(st, T + e, Y) - _P(st, T - e, Y)) / (2 * e)
    Py = (_P(st, T, Y + e) - _P(st, T, Y - e)) / (2 * e)
    N = np.cross(Pt, Py)
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    gid = r3d2.register_smooth("hair:" + name, N, y0, st.ytop - 1e-3)
    _GRID[name] = gid
    return gid


_MESH = {}


def _mesh(name, st):
    """Local quads (F,4,3) of the outer shell + rim quads, both oriented outward."""
    if name in _MESH:
        return _MESH[name]
    th = np.linspace(-math.pi, math.pi, st.nt + 1)
    yb = st.edge(th)
    s = np.linspace(0.0, 1.0, st.ny + 1) ** 0.85
    Y = yb[None, :] + (st.ytop - yb[None, :]) * s[:, None]          # (ny+1, nt+1)
    T = np.broadcast_to(th[None, :], Y.shape)
    P = _P(st, T, Y)
    shell = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 4, 3)
    # rim: from the outer lower edge inward to the head surface (gives the part its thickness)
    Pin = np.stack([R_IN * np.sin(th), yb, R_IN * np.cos(th)], -1)
    rim = np.stack([P[0, :-1], P[0, 1:], Pin[1:], Pin[:-1]], 1)
    _MESH[name] = (_orient(shell, True, 0.0 if name == "bun" else 0.3), _orient(rim, False))
    return _MESH[name]


def _orient(Q, outward, drop=0.3):
    """Flip quads so the renderer's face normal (diag cross) points away from the piece's centre (outward)
    or downward (rim)."""
    n = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])
    if outward:
        ref = Q.mean(1)
        ref[:, 1] -= drop
    else:
        ref = np.array([0.0, -1.0, 0.0])
    bad = (n * ref).sum(1) < 0
    Q = Q.copy()
    Q[bad] = Q[bad][:, ::-1]
    return Q


def _add(sc, Q_local, M, color, owner, parent, smooth_id, flat, gloss=0.62, bias=0.05):
    R, t = M[:3, :3], M[:3, 3]
    Pw = Q_local @ R.T + t
    par = np.zeros(6)
    par[0] = smooth_id
    Minv = np.linalg.inv(M)[:3]
    typ = 3 if flat else 5
    sc.prims.append((typ, par, Minv, Pw, np.full(len(Pw), flat, bool), np.array(color, float), gloss, 1, owner, MAT_HAIR, True, bias, parent))
    return len(sc.prims) - 1


def build_hair(sc, d, Hm, owner, head=-1):
    st = STYLES[d.hair]
    gid = _normal_grid(d.hair, st)
    shell, rim = _mesh(d.hair, st)
    col = d.hair_c
    _add(sc, shell, Hm, col, owner, head, gid, flat=False)
    _add(sc, rim, Hm, tuple(c * 0.8 for c in col), owner, head, 0, flat=True)
    if d.hair == "lm_updo":
        Mb = Hm @ Mt(0, 1.38, -0.62) @ Mx(-38)
        bid = _normal_grid("bun", _BUN, y0=-0.56)
        bshell, _ = _mesh("bun", _BUN)
        _add(sc, bshell, Mb, col, owner, -1, bid, flat=False)


_orig_hair = mfig.hair


def hair(sc, d, Hm, owner, head=-1):
    if d.hair in STYLES:
        return build_hair(sc, d, Hm, owner, head)
    return _orig_hair(sc, d, Hm, owner, head)


mfig.hair = hair
