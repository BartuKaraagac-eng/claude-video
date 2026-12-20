"""EP007 timing: the voice leads, the picture follows (REGELN I3).

Every VO piece's start in the episode is computed from vo/words.json (piece lengths + fixed gaps), and every shot is cut
at an anchor (a VO piece / word + offset). Shot lengths therefore follow the recording automatically: when the producer's
real take (Adam x1.20) replaces the placeholder, install it as vo/V01..V40.mp3 + words.json and the cut retimes itself.
"""
import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(_HERE, "vo", "words.json")))
LEAD = 0.30                                   # first word after 0.3 s (hook starts on picture + sound)
GAP = 0.10                                    # gap between pieces (sentence to sentence, REGELN: 0.1-0.2 s)
PAUSE = {"V30": 0.80}                         # the only deliberate pause: silence before FINAL QUEST COMPLETED
TAIL = 1.20                                   # end card hold after the last word

VO_T = {}                                     # piece id -> episode time of its first word
_t = LEAD
for _v in sorted(W):
    _t += PAUSE.get(_v, 0.0)
    _w0 = W[_v]["words"][0]["start"]
    VO_T[_v] = round(_t, 3)
    _t += W[_v]["dur"] - _w0 + GAP
END = round(_t - GAP + TAIL, 3)


def wt(v, i=0, end=False):
    """Episode time of word i of piece v (its start, or its end)."""
    w = W[v]["words"][i]
    return VO_T[v] + (w["end"] if end else w["start"]) - W[v]["words"][0]["start"]


def vend(v):
    return wt(v, -1, end=True)


def find(v, text):
    """Index of the first word of piece v whose text starts with `text` (case-insensitive)."""
    for i, w in enumerate(W[v]["words"]):
        if w["text"].lower().strip('",.:!?').startswith(text.lower()):
            return i
    raise KeyError((v, text))


def at_word(v, text, off=0.0, end=False):
    return wt(v, find(v, text), end) + off


# ---------------------------------------------------------------- the cut: (shot, start time) in edit order
def _cut():
    c = [("H01", 0.0)]
    c += [("H02", VO_T["V02"] - 0.10), ("H03", at_word("V03", "his", -0.15)), ("H04", VO_T["V04"] - 0.05)]
    c += [("R01", VO_T["V05"] - 0.05), ("R02", at_word("V05", "but", -0.05))]
    c += [("A01", VO_T["V06"] - 0.10), ("A02", at_word("V06", "behind", -0.10))]
    c += [("V01", VO_T["V07"] - 0.10), ("V02", VO_T["V08"] - 0.05), ("V03", VO_T["V10"] - 0.05), ("V04", VO_T["V11"] - 0.05)]
    c += [("P01", VO_T["V12"] - 0.10), ("P02", VO_T["V13"] - 0.05), ("P03", VO_T["V14"] - 0.05), ("P04", VO_T["V15"] - 0.05)]
    c += [("O01", VO_T["V16"] - 0.08), ("O02", VO_T["V17"] - 0.05), ("O03", VO_T["V18"] - 0.05), ("O04", VO_T["V19"] - 0.05),
          ("O05", VO_T["V20"] - 0.05), ("O06", VO_T["V21"] - 0.05), ("O07", at_word("V21", "and", -0.02))]
    c += [("D01", VO_T["V22"] - 0.10), ("D02", VO_T["V23"] - 0.05), ("D03", VO_T["V24"] - 0.12)]
    c += [("X01", VO_T["V25"] - 0.05), ("X02", at_word("V25", "and", -0.05)), ("X03", VO_T["V26"] - 0.05), ("X04", VO_T["V27"] - 0.05),
          ("X05", VO_T["V28"] - 0.05), ("X06", VO_T["V29"] - 0.05)]
    c += [("M01", VO_T["V30"] - 0.75), ("M02", VO_T["V31"] - 0.05), ("M03", VO_T["V32"] - 0.05), ("M04", VO_T["V33"] - 0.05),
          ("M05", VO_T["V34"] - 0.05), ("M06", VO_T["V35"] - 0.05), ("M07", at_word("V35", "and", -0.05))]
    c += [("Z01", VO_T["V36"] - 0.10), ("Z02", VO_T["V37"] - 0.05), ("Z03", VO_T["V38"] - 0.05), ("Z04", VO_T["V39"] - 0.05),
          ("Z05", VO_T["V40"] - 0.05)]
    return c


CUT = _cut()
START = {n: round(s, 3) for n, s in CUT}
DUR = {n: round((CUT[i + 1][1] if i + 1 < len(CUT) else END) - s, 3) for i, (n, s) in enumerate(CUT)}
ORDER = [n for n, _ in CUT]


def dur(name):
    return DUR[name]


def local(name, t_abs):
    """Episode time -> shot-local time of shot `name`."""
    return t_abs - START[name]


def L(name, v, text=None, off=0.0, end=False):
    """Shot-local time of a VO piece (or one of its words) inside shot `name`."""
    t = VO_T[v] if text is None else at_word(v, text, 0.0, end)
    return t + off - START[name]


if __name__ == "__main__":
    for n in ORDER:
        print(f"{n}  {START[n]:6.2f}  {DUR[n]:5.2f}")
    sp = sum(vend(v) - VO_T[v] for v in W)
    sd = sum(W[v]["dur"] for v in W)
    print(f"END {END:.2f} s  words {sp:.1f} s ({sp / END * 100:.0f} %)  pieces {sd:.1f} s ({sd / END * 100:.0f} %)  shots {len(ORDER)}")
