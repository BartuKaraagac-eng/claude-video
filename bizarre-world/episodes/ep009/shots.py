"""EP009 V6 "Free to a Good Home" shot registry (the old-story registry is kept in shots_oldstory.py)."""
import os as _os

import r3d2
import life2
import acting

r3d2.render.keep_depth = True
_ALL = []
for _m in ("v6a", "v6b", "v6c", "v6d"):
    if _os.path.exists(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), _m + ".py")):
        _ALL += list(__import__(_m).SHOTS)
SHOTS = {s.name: s for s in _ALL}
ORDER = [s.name for s in _ALL]
life2.install(SHOTS)
acting.install(SHOTS)

if _os.environ.get("BW_FILM", "1") != "0":
    import film
    import looks8_ref as _L
    film.install(SHOTS, {"street5_v4b": _L.DAY})
