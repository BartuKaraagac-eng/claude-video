"""EP009 shot registry. For now only the hook previews (hk9); the episode shots follow after the user's OK."""
import os as _os

import r3d2
import hk9
import hk9n
import life2

r3d2.render.keep_depth = True
_ALL = list(hk9.SHOTS) + list(hk9n.SHOTS)
SHOTS = {s.name: s for s in _ALL}
ORDER = [s.name for s in _ALL]
life2.install(SHOTS)                    # System 1 for shots that opt in (class attribute life2): H3N

if _os.environ.get("BW_FILM", "1") != "0":
    import film
    import looks8_ref as _L
    film.install(SHOTS, {"street5_v4b": _L.DAY})
