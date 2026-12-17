"""EP008 shot registry. Edit order = t8.ORDER (the cut computed from the voice); shots come from e8a (hook, the rule's
world, the richest man, Tiko and Grandma), e8b (the plate, the deal, the archive, the twist), e8c (home, the finale)."""
import importlib
import os as _os

import r3d2
import t8

r3d2.render.keep_depth = True                         # vfx: particles are depth-tested against the scene
r3d2.render.mask_owners = {"tiko": {"tiko"}}

_ALL, _HIDDEN = [], []
for _m in ("e8a", "e8b", "e8c"):
    try:
        _mod = importlib.import_module(_m)
    except ModuleNotFoundError as e:
        if e.name != _m:
            raise
        continue
    _ALL += list(_mod.SHOTS)
    _HIDDEN += list(getattr(_mod, "HIDDEN", []))
SHOTS = {s.name: s for s in _ALL}
ORDER = [n for n in t8.ORDER if n in SHOTS]

# Film look (engine/film.py) on every shot, also on the hidden sub-shots that a shot hands its frames to.
if _os.environ.get("BW_FILM", "1") != "0":
    import film
    import looks8
    film.install(dict(SHOTS, **{h.name: h for h in _HIDDEN}), looks8.LOOKS)
