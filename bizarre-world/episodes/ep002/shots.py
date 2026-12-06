"""EP002 shot registry: edit order + timeline (absolute start of every shot, VO placement)."""
import act1
_ALL = list(act1.SHOTS)
try:
    import act2
    _ALL += act2.SHOTS
except ImportError:
    pass
try:
    import act3
    _ALL += act3.SHOTS
except ImportError:
    pass
SHOTS = {s.name: s for s in _ALL}
ORDER = [s.name for s in _ALL]
