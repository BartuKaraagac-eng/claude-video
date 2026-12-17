"""Write EP007_STORYBOARD.md from the cut (t7) and the shot docstrings (e7a/e7b/e7c) - run again after a new VO take:
    cd bizarre-world && python3 episodes/ep007/make_storyboard.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, "engine")]

import paths  # noqa: E402,F401
import t7     # noqa: E402
import shots  # noqa: E402

ACTS = [("H", "Hook: Kontrollraum, ACCESS DENIED, das violette Quest-Fenster"), ("R", "Zimmer: der Pfeil"),
        ("A", "Rathausplatz: Statue und Luke"), ("V", "Tresorraum: Bildschirme, die Akte des Bäckers"),
        ("P", "Der Prophezeiungsstein"), ("O", "Das Angebot des Bürgermeisters, Erinnerungen"), ("D", "Entscheidung: die Tanks platzen"),
        ("X", "Portal: die Stadt schaut hoch, die Schatten kommen"), ("M", "Verwandlung: Lv.100, Shadow Monarch, Verbeugung"),
        ("Z", "Ende: die Schatten werden wieder Menschen")]


def vo_in(n):
    a, b = t7.START[n], t7.START[n] + t7.DUR[n]
    out = []
    for v in sorted(t7.W):
        for w, ws in zip(t7.W[v]["words"], [t7.wt(v, i) for i in range(len(t7.W[v]["words"]))]):
            if a - 0.05 <= ws < b - 0.05:
                out.append(w["text"])
    return " ".join(out)


def main():
    by = shots.SHOTS
    L = ["# EP007 – Storyboard (aus `t7.py` und den Shot-Beschreibungen erzeugt)", "",
         f"Länge {t7.END:.2f} s, {len(t7.ORDER)} Shots, 1080×1920, 30 fps. Die Stimme führt: jeder Schnitt sitzt auf einem Wort "
         "(Platzhalter-Stimme Kokoro, Tempo wie Adam ×1,20). Neu erzeugen: `python3 episodes/ep007/make_storyboard.py`.", ""]
    for key, title in ACTS:
        L += [f"## {key} – {title}", "", "| Shot | Start | Länge | VO im Shot | Bild |", "|---|---:|---:|---|---|"]
        for n in t7.ORDER:
            if not n.startswith(key):
                continue
            doc = " ".join((by[n].__class__.__doc__ or "").split()) if n in by else "(fehlt)"
            L.append(f"| {n} | {t7.START[n]:.2f} | {t7.DUR[n]:.2f} | {vo_in(n)} | {doc} |")
        L.append("")
    with open(os.path.join(HERE, "EP007_STORYBOARD.md"), "w") as f:
        f.write("\n".join(L))
    print("EP007_STORYBOARD.md:", len(t7.ORDER), "shots")


if __name__ == "__main__":
    main()
