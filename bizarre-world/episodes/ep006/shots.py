"""Shot registry: edit order + timeline. s6 = hook (Schattenland E01-E04), t2a = beats 4-5, t2b = beats 6-10."""
import importlib

_ALL = []
for _m in ("s6", "t2a", "t2b"):
    try:
        _ALL += list(importlib.import_module(_m).SHOTS)
    except ModuleNotFoundError as e:
        if e.name != _m:
            raise
SHOTS = {s.name: s for s in _ALL}
ORDER = [s.name for s in _ALL]

# Film look for every shot (haze, light shafts, halation, depth of field, grade, grain). BW_FILM=0 switches it off.
# Installed before fx6, so in the Schattenland the lava/aura pass runs first and the film grade sits on top.
import os as _os
if _os.environ.get("BW_FILM", "1") != "0":
    import film6
    film6.install(SHOTS)

# Schattenland look pass (lava, sparks, moon, creature aura, sharpness). BW_FX6=0 switches it off for comparisons.
import os as _os
if _os.environ.get("BW_FX6", "1") != "0":
    import fx6, s6, t2a
    fx6.install([s6.E01, s6.E02, s6.E03, s6.E04, t2a.F01, t2a.F02, t2a.F03])

# V7 (13.12.): shots follow the producer's Adam take x1.2 - new lengths, time maps per shot, B02 dropped (retime6.py).
if _os.environ.get("BW_RETIME", "1") != "0":
    import retime6
    retime6.install(SHOTS, ORDER)
