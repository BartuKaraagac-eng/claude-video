"""Shared cinematic finish for every clip: a very light filmic split-tone (cool shadows, warm highlights).
Kept subtle on purpose so approved character colours stay true."""
import numpy as np

_W = np.array([0.2126, 0.7152, 0.0722], np.float32)
_SH = np.array([0.985, 1.0, 1.025], np.float32)    # shadows: a touch cooler
_HI = np.array([1.025, 1.0, 0.975], np.float32)    # highlights: a touch warmer


def grade(img):
    """img: linear RGB float in [0, 1] (applied by r3d2.render before gamma)."""
    lum = (img @ _W)[..., None]
    sh = (1 - lum) ** 2
    hi = lum ** 2
    tint = 1 + (_SH - 1) * sh + (_HI - 1) * hi
    return np.clip(img * tint, 0, 1)
