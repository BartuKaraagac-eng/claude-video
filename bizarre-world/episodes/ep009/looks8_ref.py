"""EP009 uses the EP008 day film look on the EP005 street."""
import os
import sys
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ep008"))
import looks8  # noqa: E402
DAY = looks8._DAY
