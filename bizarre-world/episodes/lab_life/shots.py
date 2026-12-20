"""Lab: System 1 (engine/life2.py) + System 2 (engine/cinecam.py), five test scenes, each OLD (engine as of 18.12.) and
NEW (life2 + cinecam). Low-quality comparison renders only (BW_DRAFT)."""
import os as _os
import sys as _sys

_sys.path.append(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "ep009"))
import r3d2  # noqa: E402
import lab  # noqa: E402
import life2  # noqa: E402
import acting  # noqa: E402

r3d2.render.keep_depth = True
SHOTS = {s.name: s for s in lab.SHOTS}
ORDER = [s.name for s in lab.SHOTS]
life2.install(SHOTS)
acting.install(SHOTS)
if _os.environ.get("BW_FILM", "1") != "0":
    import film
    import looks8_ref as _L
    film.install(SHOTS, {"street5_v4b": _L.DAY})
