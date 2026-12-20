#!/usr/bin/env python3
"""Sprechpausen-Uebersicht einer Folge (nach `bw.py epNNN post`): Abdeckung, Tempo und jede Luecke >= 0,3 s mit Shot.
Aufruf: python3 playbook/vo_luecken.py episodes/epNNN [--min 0.3]
Misst aus vo/words.json (Wortzeiten) und out/final/timings.csv (VO-Starts, Shots). Ziel siehe REGELN.md Abschnitt I."""
import csv, json, sys
ep = sys.argv[1]; MIN = float(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 0.3
W = json.load(open(f"{ep}/vo/words.json"))
rows = list(csv.reader(open(f"{ep}/out/final/timings.csv")))[1:]
pics = [(float(r[1]), float(r[2]), r[3]) for r in rows if r[0] == "picture"]
T = pics[-1][1]
segs = sorted((float(r[1]) + w["start"], float(r[1]) + w["end"], r[3].split(":")[0])
              for r in rows if r[0] == "vo_piece" for w in W[r[3].split(":")[0]]["words"] if w.get("type", "word") == "word")
merged = []
for a, b, v in segs:
    if merged and a <= merged[-1][1] + 0.05:
        merged[-1][1] = max(merged[-1][1], b); merged[-1][3] = v
    else:
        merged.append([a, b, v, v])
shot = lambda t: next((p[2] for p in pics if p[0] <= t < p[1]), "Ende")
speech = sum(b - a for a, b, *_ in merged)
gaps, cur, last = [], 0.0, "Start"
for a, b, v0, v1 in merged:
    if a - cur >= MIN: gaps.append((cur, a, last, v0))
    cur, last = b, v1
if T - cur >= MIN: gaps.append((cur, T, last, "Ende"))
print(f"Laufzeit {T:.2f} s | Sprechzeit {speech:.2f} s | Abdeckung {100 * speech / T:.0f} % (Ziel 90-95) | "
      f"{len(segs)} Woerter = {60 * len(segs) / T:.0f} W/min | Tempo {len(segs) / speech:.2f} W/Sprechsekunde (Ziel 2,8-3,2)")
print("| von s | bis s | Pause s | nach | vor | Shot |\n|---|---|---|---|---|---|")
for a, b, l, n in gaps:
    flag = "  <-- zu lang" if b - a > 0.6 else ""
    print(f"| {a:.2f} | {b:.2f} | {b - a:.2f} | {l} | {n} | {shot((a + b) / 2)} |{flag}")
print(f"Pausen >= {MIN} s: {len(gaps)}, zusammen {sum(b - a for a, b, *_ in gaps):.2f} s; ueber 0,6 s: {sum(b - a > 0.6 for a, b, *_ in gaps)} "
      f"(erlaubt: 1-2 bewusste Stellen)")
