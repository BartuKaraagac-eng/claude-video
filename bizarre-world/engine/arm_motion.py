"""Deterministic distance-driven arm animation; angles in degrees."""
import math

def arms(distance, stride, activity, run=False, splay=14.0):
    k = max(0., min(1., activity))
    phase = math.tau * (distance / (2 * stride) + .12 - .046)
    out = {}
    for side, offset, sign, gain in [('r', 0., -1., 1.), ('l', math.pi + .09, -1., .94)]:
        a = phase + offset
        swing = sign * (math.cos(a) + .13 * math.sin(2*a)) / 1.13
        lag = -math.cos(a - .45)
        out[side+'a'] = k * ((53 if run else 29) * gain * swing + (8 if run else 2))
        out[side+'bend'] = 22 + k * ((35 if run else 10) + (18 if run else 10)*lag)
        out[side+'h'] = k * (10 if run else 7) * math.sin(a - .72)
        out[side+'splay'] = splay + k * (3 + 3*math.sin(a-.2))
    return out
