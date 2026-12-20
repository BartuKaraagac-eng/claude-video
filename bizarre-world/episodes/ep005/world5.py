"""EP005 world: the bully AXEL (level 50) and his torso print. mfig.py / cast_ext.py stay untouched - the print is added by
chaining mfig.torso_prints (same pattern as cast_ext)."""
import numpy as np

import mfig
from mfig import C, Fig, Mt, Mz

import cast_ext  # noqa: F401  (registers hair "bald", accessories, extra prints first; we chain after it)

_prev_torso = mfig.torso_prints


def _torso_axel(sc, d, tor, Tm):
    _prev_torso(sc, d, tor, Tm)
    if "varsity" not in d.torso_print:
        return

    def fp(x, y, z=0.968):
        k = (3.9 + (3.0 - 3.9) * (y / 3.2)) / 3.9
        return (Tm @ np.array([x * k, y - 1.6, z, 1]))[:3]

    def P(pts, col, gl=0.5):
        sc.decal([fp(x, y) for x, y in pts], col, tor, gl)
    # white tee in the open front, dark-green jacket either side, zipper line, gold collar band, one gold patch on the chest
    P([(-0.62, 0.0), (0.62, 0.0), (0.5, 3.18), (-0.5, 3.18)], (236, 236, 232), 0.45)
    P([(-0.66, 0.0), (-0.58, 0.0), (-0.46, 3.18), (-0.54, 3.18)], (14, 38, 24), 0.6)
    P([(0.58, 0.0), (0.66, 0.0), (0.54, 3.18), (0.46, 3.18)], (14, 38, 24), 0.6)
    P([(-1.95, 0.0), (1.95, 0.0), (1.95, 0.22), (-1.95, 0.22)], (22, 30, 26), 0.5)           # waistband
    P([(-1.95, 0.22), (-1.7, 0.22), (-1.7, 2.9), (-1.95, 2.9)], (240, 196, 60), 0.7)          # gold side stripes
    P([(1.7, 0.22), (1.95, 0.22), (1.95, 2.9), (1.7, 2.9)], (240, 196, 60), 0.7)
    P([(0.9, 2.1), (1.5, 2.1), (1.5, 2.7), (0.9, 2.7)], (240, 196, 60), 0.7)                  # chest patch
    P([(1.05, 2.22), (1.35, 2.22), (1.2, 2.58)], (14, 38, 24), 0.6)


mfig.torso_prints = _torso_axel

# Axel: dark-green varsity jacket (arms too), black trousers, side-swept dark hair, a bit broader than the others, cocky face
AXEL = Fig("axel", C("#154226"), C("#1A1A1E"), "swept", C("#2A1A12"), brows=C("#2A1A12"), torso_print=("varsity",),
           arms=C("#154226"), hips=C("#1A1A1E"), feet=C("#101012"), sole=(232, 232, 232), scale=1.08, splay=12.0)


# Hook victim: the man (Lv.1) with a blue beanie that stays behind
MAN = Fig("man", C("#B08A3E"), C("#3A3A40"), "beanie", C("#2A5D9E"), brows=C("#2A1A12"), torso_print=("jacket",),
          arms=C("#B08A3E"), feet=(30, 30, 32))
