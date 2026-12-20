"""EP009 shot registry: hook previews (hk9, hk9n, hk9r) + episode shots act9a/b/c (each module defines SHOTS)."""
import os as _os

import r3d2
import hk9
import hk9n
import hk9r
import life2
import acting

r3d2.render.keep_depth = True
_ALL = list(hk9.SHOTS) + list(hk9n.SHOTS) + list(hk9r.SHOTS)
for _m in ("act9a", "act9b", "act9c"):          # episode shots (packages A/B/C, writers/7_shotplan.md), as they get built
    if _os.path.exists(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), _m + ".py")):
        _ALL += list(__import__(_m).SHOTS)
SHOTS = {s.name: s for s in _ALL}
ORDER = [s.name for s in _ALL]
life2.install(SHOTS)                    # System 1 for shots that opt in (class attribute life2): H3N, H3R
acting.install(SHOTS)                   # System 3 for shots that opt in (class attribute acting): H3R

if _os.environ.get("BW_FILM", "1") != "0":
    import film
    import looks8_ref as _L
    film.install(SHOTS, {"street5_v4b": _L.DAY})
