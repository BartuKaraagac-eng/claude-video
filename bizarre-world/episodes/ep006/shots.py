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
