# Engine-Test 2026-12-18: Kosten von arm_clearance in acting.actors()

Nur Lesen und ein kurzes Timing (Shot `L5_act`, 4 Figuren, 20 Frames ab t=2,0 s, kein Render, Rechner mit laufendem 4-Prozess-Render, also Werte eher pessimistisch). Kein Patch angewendet.

## Befund
- `arm_clearance` (engine/acting.py, Z. 507) prueft pro freiem Arm erst `s0`, dann die Obergrenze `cap`, dann maximal 14 Bisektionsschritte. Jede Pruefung ist ein `_clear` (6 Punkte, numpy, ca. 45-65 us).
- Gemessen: `actors()` gesamt ca. 2,2 ms/Frame, davon 27 `_clear`-Aufrufe/Frame (4 Figuren, 8 Arme maximal) = ca. 1,2-1,7 ms. Ein einzelner `arm_clearance`-Aufruf kostet 0,09-0,27 ms (je nach Pose, Bisektion nur bei Durchdringung).
- Zum Vergleich: Renderzeit ca. 2,5 s/Frame (4 Prozesse, HANDOFF). `actors()` ist also unter 0,1 % davon. Auch `camera(t)`-Mehrfachaufrufe fallen nicht ins Gewicht.
- Draft/Sheet-Renders rufen `actors` evtl. mehrfach pro Frame (Kamera/Projektion); auch dann unter 10 ms.

## Vorschlag
Kein Cache noetig. Der Gewinn (< 2 ms/Frame) steht in keinem Verhaeltnis zum Risiko: Der Cache-Schluessel muesste alle Posenwerte (ra, rbend, rroll, splay, hold/lock ...) enthalten, Posen aendern sich aber fast jeden Frame (life2-Drift, Atmung), Trefferquote nahe 0. Falls trotzdem gewuenscht: Schluessel = gerundetes Tupel (ra, bend, roll, s0, cap) pro Arm; oder Bisektion auf 8 statt 14 Schritte (Genauigkeit unter 0,2 Grad bei 14 Grad Bereich), spart ca. 40 % der `_clear`-Aufrufe in Durchdringungsfaellen. Nicht empfohlen ohne echten Engpass.
