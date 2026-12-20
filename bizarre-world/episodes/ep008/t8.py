"""EP008 timing: the voice leads, the picture follows (REGELN I3).

Every VO piece's start in the episode is computed from vo/words.json (piece lengths + fixed gaps), and every shot is cut
at an anchor (a VO piece / word + offset). Shot lengths therefore follow the recording automatically: when the producer's
real take (Adam x1.20) replaces the placeholder, install it as vo/V01..V37.mp3 + words.json and the cut retimes itself.
"""
import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(_HERE, "vo", "words.json")))
LEAD = 0.30                                   # first word after 0.3 s (hook starts on picture + sound)
GAP = 0.10                                    # gap between pieces (sentence to sentence, REGELN: 0.1-0.2 s)
PAUSE = {"V25": 0.80, "V35": 1.00}            # the two deliberate pauses: after "eighty-four" (reveal), the last blow-out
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
    """Index of the first word of piece v whose text starts with `text` (case-insensitive, exact for 1-letter words)."""
    for i, w in enumerate(W[v]["words"]):
        s = w["text"].lower().strip('",.:!?')
        if (s == text.lower()) if len(text) == 1 else s.startswith(text.lower()):
            return i
    raise KeyError((v, text))


def at_word(v, text, off=0.0, end=False):
    return wt(v, find(v, text), end) + off


# ---------------------------------------------------------------- the cut: (shot, start time) in edit order
def _cut():
    c = [("B01", 0.0), ("B02", VO_T["V02"] - 0.10), ("B03", at_word("V02", "you", -0.05)),
         ("B04", at_word("V02", "but", -0.05)), ("B05", VO_T["V03"] - 0.05)]
    c += [("G01", VO_T["V04"] - 0.05), ("G02", VO_T["V05"] - 0.05), ("G03", VO_T["V06"] - 0.05)]
    c += [("R01", VO_T["V07"] - 0.05), ("R02", VO_T["V08"] - 0.05), ("R03", VO_T["V09"] - 0.05),
          ("R04", at_word("V09", "so", -0.05))]
    c += [("I01", VO_T["V10"] - 0.05), ("I02", at_word("V10", "except", -0.08)), ("I03", VO_T["V11"] - 0.05)]
    c += [("S01", VO_T["V12"] - 0.05), ("S02", VO_T["V13"] - 0.05), ("S03", VO_T["V14"] - 0.05), ("S04", VO_T["V15"] - 0.05)]
    c += [("K01", VO_T["V16"] - 0.08), ("K02", VO_T["V17"] - 0.05), ("K03", at_word("V17", "i", -0.05))]
    c += [("E01", VO_T["V18"] - 0.08), ("E02", at_word("V18", "i", -0.05)), ("E03", at_word("V18", "fourteen", -0.05)),
          ("E04", VO_T["V19"] - 0.05), ("E05", VO_T["V20"] - 0.08), ("E06", VO_T["V21"] - 0.05)]
    c += [("D01", VO_T["V22"] - 0.05), ("D02", VO_T["V23"] - 0.05)]
    c += [("W01", VO_T["V24"] - 0.05), ("W02", vend("V24") + 0.12), ("W03", VO_T["V26"] - 0.05), ("W04", VO_T["V27"] - 0.05),
          ("W05", VO_T["V28"] - 0.05), ("W06", VO_T["V29"] - 0.05), ("W07", VO_T["V30"] - 0.05), ("W08", VO_T["V31"] - 0.05),
          ("W09", at_word("V31", "she", -0.05))]
    c += [("Z01", VO_T["V32"] - 0.10), ("Z02", at_word("V32", "i", -0.05)), ("Z03", VO_T["V33"] - 0.05),
          ("Z04", VO_T["V34"] - 0.05), ("Z05", at_word("V34", "all", -0.05)), ("Z06", VO_T["V35"] - 0.05),
          ("Z07", VO_T["V36"] - 0.05), ("Z08", VO_T["V37"] - 0.05)]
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
