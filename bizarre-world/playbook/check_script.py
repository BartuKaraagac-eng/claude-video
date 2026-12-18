#!/usr/bin/env python3
"""Script check for Bizarre World against the reference measurements (playbook/referenzen/ANALYSE.md).

Usage:
  python3 playbook/check_script.py script.txt --seconds 120      # plain script, one sentence per line
  python3 playbook/check_script.py --episode ep005               # VO lines from episodes/ep005/vo/words.json
  python3 playbook/check_script.py --episode ep005 --runtime 118 # + speech share against the real runtime

Each line is PASS / WARN / FAIL. Exit code 1 if anything FAILs.
"""
import argparse, json, re, statistics as st, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# reference values (15 hits, see ANALYSE.md)
WPM_MIN, WPM_REF = 140, 155          # spoken words per minute of runtime
SPEECH_MIN = 0.80                   # VO time / runtime
GAP_MAX = 1.2                       # longest pause between two VO pieces (s)
RULE_WORDS = (5, 14)
SENT_MED_MAX, SENT_MAX = 9, 22
TROUBLE = r"\b(one day|one morning|one night|one afternoon|one evening|until one|then one|last week|that day|but one day|until the day)\b"
IDEA = r"\b(that's when|i realized|i noticed|i remembered|i understood|then it hit me|i figured|i finally understood)\b"
BANNED_END = r"(it was all a dream|i woke up|i learned|the lesson|moral|part 2|part two|follow for|like and subscribe|to be continued)"
STAKE = r"(\d|hundred|thousand|million|forever|never|every|die|dead|disappear|vanish|erased|forbidden|illegal|arrest|lose|years?)"

res = []
def out(level, msg): res.append(level); print(f"{level:4} {msg}")

ap = argparse.ArgumentParser()
ap.add_argument("script", nargs="?")
ap.add_argument("--episode")
ap.add_argument("--seconds", type=float, help="target runtime of the short")
ap.add_argument("--runtime", type=float, help="real runtime (episode mode): speech share")
a = ap.parse_args()

durs = []
if a.episode:
    w = json.load(open(ROOT / "episodes" / a.episode / "vo" / "words.json"))
    lines = [re.sub(r"\[[^\]]*\]\s*", "", v["prompt"]).strip() for v in w.values()]
    durs = [v["dur"] for v in w.values()]
elif a.script:
    lines = [re.sub(r"\[[^\]]*\]\s*", "", l).strip() for l in open(a.script) if l.strip() and not l.startswith("#")]   # audio tags are not words
else:
    lines = [re.sub(r"\[[^\]]*\]\s*", "", l).strip() for l in sys.stdin if l.strip() and not l.startswith("#")]
text = " ".join(lines)
words = text.split()
sents = [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
low = text.lower()

# 1 rule line
first = sents[0]
if re.match(r"\[?[^\]]*\]?\s*in this bizarre world\b", first.lower()) or first.lower().startswith("in this bizarre world"):
    out("PASS", f"signature rule line (REGELN S1): {first!r}")
else:
    out("FAIL", f"first sentence must start 'In this BIZARRE world, ...' (REGELN S1, since 18.12.2026) -> {first!r}")
if not RULE_WORDS[0] <= len(first.split()) <= RULE_WORDS[1]:
    out("WARN", f"rule line has {len(first.split())} words (refs {RULE_WORDS[0]}-{RULE_WORDS[1]})")
first20 = " ".join(words[: max(25, len(words) // 6)]).lower()
if re.search(STAKE, first20):
    out("PASS", "stake/number in the first 15 % (cost, count or danger)")
else:
    out("WARN", "no number, cost or danger in the first 15 %: the rule has no stakes yet")

# 2 length & pace
sec = a.runtime or a.seconds
if sec:
    wpm = len(words) / sec * 60
    lvl = "PASS" if wpm >= WPM_MIN else "FAIL"
    out(lvl, f"{len(words)} words in {sec:.0f} s = {wpm:.0f} wpm (refs median {WPM_REF}, min {WPM_MIN})")
else:
    out("WARN", f"{len(words)} words; give --seconds to check the pace (refs: ~{WPM_REF} words per minute)")
if durs and a.runtime:
    share = sum(durs) / a.runtime
    out("PASS" if share >= SPEECH_MIN else "FAIL", f"speech share {share*100:.0f} % (refs 83-90 %, min {SPEECH_MIN*100:.0f} %)")

# 3 sentences
sl = [len(s.split()) for s in sents]
out("PASS" if 4 <= st.median(sl) <= SENT_MED_MAX else "WARN",
    f"median sentence {st.median(sl):.0f} words (refs 5-8; under 4 sounds choppy, over {SENT_MED_MAX} drags)")
for s in sents:
    if len(s.split()) > SENT_MAX:
        out("WARN", f"long sentence ({len(s.split())} words): {s[:70]}...")

# 4 structure
def pos(rx, start=0.12):
    m = re.search(rx, low[int(len(low) * start):])
    return (m.start() + int(len(low) * start)) / len(low) if m else None
t = pos(TROUBLE)
out("PASS" if t and 0.2 <= t <= 0.5 else "WARN", f"trouble line ('One day...') at {t*100:.0f} %" if t else "no trouble line ('One day / Until one night ...') found")
i = pos(IDEA, 0.3)
out("PASS" if i and 0.5 <= i <= 0.85 else "WARN", f"idea line ('That's when I realized...') at {i*100:.0f} %" if i else "no idea/discovery line ('I noticed / That's when ...') found")
q = text.count('"') // 2
out("PASS" if q >= 1 else "WARN", f"{q} quoted lines (refs: 2-5 short quotes, read by the narrator)")

# 5 ending
tail = " ".join(sents[-3:]).lower()
if re.search(BANNED_END, tail):
    out("FAIL", "forbidden ending (dream / moral / part 2 / call to follow)")
else:
    out("PASS", f"last line: {sents[-1]!r}")

print(f"\nSUMMARY: {res.count('FAIL')} FAIL, {res.count('WARN')} WARN, {res.count('PASS')} PASS")
sys.exit(1 if "FAIL" in res else 0)
