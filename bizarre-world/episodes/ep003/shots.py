"""Shot registry: edit order + timeline (acts in story order)."""
import importlib

_ALL = []
for _m in ("act1", "act2", "act3", "act4"):
    try:
        _ALL += list(importlib.import_module(_m).SHOTS)
    except ModuleNotFoundError as e:
        if e.name != _m:
            raise
SHOTS = {s.name: s for s in _ALL}
ORDER = [s.name for s in _ALL]
