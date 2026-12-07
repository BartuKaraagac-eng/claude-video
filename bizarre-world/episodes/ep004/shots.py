"""Shot registry: edit order + timeline."""
import act1
import act2

_ALL = list(act1.SHOTS) + list(act2.SHOTS)
SHOTS = {s.name: s for s in _ALL}
ORDER = [s.name for s in _ALL]
