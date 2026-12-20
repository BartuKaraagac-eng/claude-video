"""EP009 "Free to a Good Home" (V6, 19.12.2026) - episode config for engine/post.py (keys: see episodes/_template/episode.py).

VO: the producer's own recording (ElevenLabs Adam, x1.20 applied once in vo9.py), cut into V01..V43 by vo9.py; the word
"BIZARRE" in V01 is the producer's own self-made take, Dad's singing (VSING) is the producer's own Dad voice. Every line is
anchored to the picture at its recorded start (vo/master.json), so voice and shots share one timeline.
The old story's config is kept in episode_oldstory.py."""
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
for _d in ("ep006", "ep007", "ep008"):
    _p = os.path.join(os.path.dirname(_HERE), _d)
    if _p not in sys.path:
        sys.path.append(_p)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import snd8  # noqa: E402,F401  (registers the villa / night-kitchen ambience beds and EP008 SFX kinds)

NAME = "EP009"
TITLE = "Free to a Good Home"
SIGNATURE = "M"

_M = json.load(open(os.path.join(_HERE, "vo", "master.json")))
_W = json.load(open(os.path.join(_HERE, "vo", "words.json")))
# shot starts on the story clock (the T0 every shot is directed against)
_T0 = [("H1", 0.0), ("H2", 2.62), ("R1", 4.62), ("S1", 6.76), ("S2", 9.05), ("S3", 11.45), ("Z1", 15.84), ("K1", 17.18),
       ("K2", 19.74), ("B1", 22.03), ("B2", 23.78), ("P1", 24.95), ("P2", 27.83), ("P3", 30.98), ("C1", 35.33), ("C2", 37.00),
       ("C3", 39.08), ("D1", 40.74), ("D2", 44.05), ("V1", 45.97), ("V2", 48.59), ("V3", 51.27), ("V4", 53.08), ("V5", 55.50),
       ("V6", 56.95), ("V7", 60.67), ("E1", 63.54), ("E1H", 65.45), ("E2", 66.75), ("E3", 70.42), ("E4", 72.65)]


def _shot(t_abs):
    cur = _T0[0]
    for s in _T0:
        if s[1] <= t_abs + 1e-6:
            cur = s
    return cur


def _loc(t_abs):
    s, t0 = _shot(t_abs)
    return s, round(t_abs - t0, 3)


_WORDS = [w for l in _M["lines"] for w in l["words"]]


def _wt(text, nth=0, after=0.0):
    key = "".join(c for c in text.lower() if c.isalnum())
    hits = [w["start"] for w in _WORDS if "".join(c for c in w["text"].lower() if c.isalnum()) == key and w["start"] >= after]
    return hits[nth]


def _anchors():
    out = []
    for l in _M["lines"]:
        a = l["words"][0]["start"] - 0.06 if l["id"] != "V01" else 0.0
        out.append((l["id"], _W[l["id"]]["words"][0]["text"], *_loc(max(0.0, a))))
    sing = _M["sing"][0] + _W["VSING"]["words"][0]["start"] - 0.06
    out.append(("VSING", _W["VSING"]["words"][0]["text"], *_loc(sing)))
    return sorted(out, key=lambda r: dict(_T0)[r[2]] + r[3])


_ANCH = _anchors()


def vo_plan(at):
    return [(v, [(w, at(s, dt))]) for v, w, s, dt in _ANCH]


CAPTION_MODE = "words"
CAPTION_WORDS_MAX = 1
CAPTION_BASE = "&H0030E6FF&"
CAPTION_BIG = 128
CAPTION_HL = {w: "gold" for w in ("price", "fifteen", "zero", "hundred", "forty", "ninety", "thousand", "ten", "free",
                                   "freebie", "bargains", "discount", "discounts", "fiveforty", "fiftyeight", "dollars")}
CAPTION_HL.update({w: "red" for w in ("sold", "screamed", "undone", "never", "lunged", "volcano", "lava")})
CAPTION_HL_COLS = {"gold": "&H00FFFFFF&"}
CAPTION_LOW = []

AMB_KIND = {"street5_v4b": "street", "ep8_villa_v1": "villa", "ep8_kitchen_v1": "room", "ep9_kitchen_party_v1": "kitchen_n"}
MUSIC = "score"
MUSIC_MOOD = {"H1": "mystic", "R1": "light", "K1": "warm", "B1": "tense", "B2": "rest", "P1": "light", "C1": "light",
              "V1": "mystic", "V3": "tense", "V5": "epic", "E1": "tense", "E1H": "warm", "E2": "rest", "E3": "warm"}
_wake = _loc(52.56)
MUSIC_CUES = [("H1", round(_M["bizarre"][0] - 0.05, 3), "hit"), ("B1", _loc(_wt("bought"))[1], "hit"),
              (_wake[0], _wake[1], "hit"), ("E2", 0.0, "stop", 3.7), ("E4", _loc(_wt("wish"))[1] + 0.25, "hit")]
VO_INTENT = {}


def _sfx(t_abs, kind):
    s, dt = _loc(t_abs)
    return (s, max(0.0, dt), kind)


SFX = [
    ("H1", round(_M["bizarre"][0] - 0.05, 3), "signature_sting"),
    _sfx(_wt("Pay") + 0.05, "ting"), _sfx(_wt("obey") + 0.1, "pop"),
    _sfx(_wt("sold"), "pop"), _sfx(_wt("juice"), "ting2"),
    _sfx(_wt("backpack") + 0.1, "land"), _sfx(_wt("changed"), "react"),
    _sfx(_wt("Orders"), "impact"), _sfx(_wt("free") + 0.1, "sparkle"),
    _sfx(_wt("zero"), "ting3"),
    _sfx(_wt("birthday") + 0.15, "pop"), _sfx(_wt("bought"), "impact"), _sfx(_wt("six"), "tick"),
    _sfx(_wt("except"), "react"), _sfx(_wt("off", after=27.0), "pop"), _sfx(_wt("freebie"), "ting"),
    _sfx(_wt("card"), "cloth"), _sfx(_wt("two", after=33.0), "impact"),
    _sfx(_wt("discount"), "whoosh_up"), _sfx(_wt("forty", after=36.0), "pop"), _sfx(_wt("screamed"), "impact"),
    _sfx(_wt("ninety"), "ting"), _sfx(_wt("carried"), "steps"), _sfx(_wt("hung"), "click"),
    _sfx(_wt("volcano"), "magic"), _sfx(_wt("kissed"), "pop"),
    _sfx(52.56, "impact"), _sfx(52.62, "gust"), _sfx(_wt("Removal"), "cloth"), _sfx(_wt("no", after=54.0), "impact"),
    _sfx(_wt("lunged") - 0.05, "whoosh_fast"), _sfx(_wt("grabbed"), "cloth"), _sfx(_wt("His", after=59.0), "impact"),
    _sfx(61.65, "gust"), _sfx(61.70, "impact"), _sfx(_wt("free", after=62.0) + 0.3, "sparkle"), _sfx(_wt("Both") + 0.05, "sparkle"),
    _sfx(_wt("left"), "land"), _sfx(_wt("ran") - 0.4, "steps"), _sfx(_wt("Five"), "tick"),
    _sfx(_wt("bought", after=70.0) + 0.1, "pop"), _sfx(_wt("Zero", after=71.0), "ting"),
    _sfx(_wt("wish") + 0.25, "blow"),
]
