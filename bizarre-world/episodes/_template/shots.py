"""Shot registry: edit order + timeline. Add act modules in story order; each defines SHOTS = [S01(), ...]."""
import act1

_ALL = list(act1.SHOTS)
SHOTS = {s.name: s for s in _ALL}
ORDER = [s.name for s in _ALL]
