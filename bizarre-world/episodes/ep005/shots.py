"""Shot registry: edit order + timeline. Hook h5.py, world p1w.py, school p2s.py, home/night p3h.py
(episode modules are not called act*/world*: those names belong to EP003/EP004)."""
import importlib

_ALL = []
for _m in ("h5", "p1w", "p2s", "p3h"):
    try:
        _ALL += list(importlib.import_module(_m).SHOTS)
    except ModuleNotFoundError as e:
        if e.name != _m:
            raise
SHOTS = {s.name: s for s in _ALL}
ORDER = [s.name for s in _ALL]
