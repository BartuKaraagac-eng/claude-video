"""EP007 shot registry. Edit order = t7.ORDER (the cut computed from the voice); shots come from e7a (hook, room,
square), e7b (vault, prophecy, offer, decision), e7c (portal, transformation, finale)."""
import importlib
import os as _os

import r3d2
import t7

r3d2.render.keep_depth = True                         # vfx: particles/portal are depth-tested against the scene
r3d2.render.mask_owners = {"tiko": {"tiko"}, "mon": {"mon"}, "mayor": {"mayor"}}

_ALL, _HIDDEN = [], []
for _m in ("e7a", "e7b", "e7c"):
    try:
        _mod = importlib.import_module(_m)
    except ModuleNotFoundError as e:
        if e.name != _m:
            raise
        continue
    _ALL += list(_mod.SHOTS)
    _HIDDEN += list(getattr(_mod, "HIDDEN", []))
SHOTS = {s.name: s for s in _ALL}
ORDER = [n for n in t7.ORDER if n in SHOTS]

# Film look (engine/film.py) on every shot, also on the hidden sub-shots that a shot hands its frames to.
if _os.environ.get("BW_FILM", "1") != "0":
    import film
    import looks7
    import w7
    _all = dict(SHOTS, **{h.name: h for h in _HIDDEN})
    film.install({k: v for k, v in _all.items() if not isinstance(v, w7.Memory)}, looks7.LOOKS)   # memories: footage, own grade
