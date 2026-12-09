# REGELN – vor jeder neuen Folge lesen, am Ende damit abhaken

Kurzfassung aus `referenzen/ANALYSE.md` (15 Referenzen gegenüber EP003/EP004). Jede Regel ist prüfbar.
Mit **[auto]** markierte Regeln prüft `python3 playbook/check_script.py`.

## A. Idee (vor dem Schreiben)
- [ ] A1 Regel besteht alle 7 Punkte des Regel-Tests (`ideen/IDEEN.md`).
- [ ] A2 Regel hat Preis oder Gefahr mit Zahl (Geld, Jahre, Tod, Verschwinden, Familie).
- [ ] A3 Die Regel enthält ein Rätsel und jemanden, der profitiert oder sie heimlich bricht.
- [ ] A4 Nicht schon als erfolgreiches „In this town“ im Netz vorhanden (kurze Suche).

## B. Hook (0–10 s)
- [ ] B1 **[auto]** Erster Satz beginnt mit „In this town,“ oder „In this world,“, 5–14 Wörter, ohne „bizarre“.
- [ ] B2 Das erste Wort fällt bei 0,0 s. Kein Intro, keine Stille, kein Titel.
- [ ] B3 **[auto]** In den ersten 15 % stehen Zahl, Preis oder Gefahr.
- [ ] B4 Bis 10 s gibt es Regel, Preis und eine offene Frage.
- [ ] B5 Frame 0 ist eine Totale mit fahrender Kamera, die die Regel ohne Ton zeigt.

## C. Erzähltext
- [ ] C1 **[auto]** ≥ 150 Wörter pro Minute Laufzeit (Referenz-Median 159).
- [ ] C2 **[auto]** Sprechanteil ≥ 82 % der Laufzeit. Keine Pause über 1,2 s außer 1–2 bewussten Stellen.
- [ ] C3 **[auto]** Satzlänge im Median 5–8 Wörter, kein Satz über 22 Wörter.
- [ ] C4 **[auto]** 2–5 kurze Zitate, dazu Lautwörter und Zahlen.
- [ ] C5 Ich-Erzähler Tiko, ein Bild pro Satz, Rollen statt Namen.
- [ ] C6 Kein Flüstern ohne Grund, kein „…“ mitten im Satz. Tempo zügig.
- [ ] C7 Stimme hell (F0 um 180–220 Hz), Tempo ≈ 3 Wörter pro Sprechsekunde (Referenz 3,04, wir bisher 2,4–2,7).

## D. Storytelling
- [ ] D1 Laufzeit 110–140 s (Referenz-Median 138 s).
- [ ] D2 3–5 Beispiel-Gags zur Regel in den ersten 20 %.
- [ ] D3 Tiko ist der Außenseiter der Regel („Except me.“ oder „And me?“).
- [ ] D4 **[auto]** Störung („One night …“) bei 20–45 %.
- [ ] D5 **[auto]** Entdeckung („Then I noticed …“) bei 50–85 %.
- [ ] D6 Jede Saat wird gezeigt **und** zahlt sich aus. Die Wendung nutzt nur Gepflanztes.
- [ ] D7 Wendungsart benannt (`storytelling/STORYTELLING.md`), Ende-Typ benannt, anders als in der letzten Folge.
- [ ] D8 **[auto]** Kein verbotenes Ende (Traum, Moral, „part 2“, „follow“). Letzter Satz ≤ 10 Wörter.

## E. Bild
- [ ] E1 Durchschnittlicher Shot ≤ 2,5 s. Kein Bild steht über 4 s still.
- [ ] E2 Jeder VO-Satz hat ein eigenes, wörtlich passendes Bild. Zahlen erscheinen als Objekte.
- [ ] E3 Gefühlsbeats in Großaufnahme. Das Licht wechselt mit der Stimmung.
- [ ] E4 Mindestens jeder dritte Shot eine Totale oder Luftaufnahme der Welt, Kamera in ≥ 50 % der Zeit bewegt (Referenz 51 %, EP004 18 %).

## F. Abschluss (zusätzlich zu `bw.py check`)
- [ ] F1 `python3 playbook/check_script.py --episode epNNN --runtime <s>` meldet 0 FAIL.
- [ ] F2 Fertiges MP4 einmal mit Ton ansehen: Würde ich nach 3 s weiterscrollen? Gibt es Stellen ohne Text?
- [ ] F3 Im QC-Bericht alle Punkte A–F mit ✔ oder ✘ (mit Grund) aufführen.
