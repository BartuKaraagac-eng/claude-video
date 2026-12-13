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
- [ ] B5 Frame 0 zeigt die Regel ohne Ton und ist **auf dem Handy lesbar**: Hauptfigur und Regel-Zahl groß, eine Aktion läuft schon.
      Bis spätestens 2,5 s fährt die Kamera in die Totale/Luftaufnahme der Welt. (Fehler im 19-s-Test: Totale so weit, dass nichts lesbar war.)

## C. Erzähltext
- [ ] C1 **[auto]** ≥ 150 Wörter pro Minute Laufzeit (Referenz-Median 159).
- [ ] C2 Sprechanteil **≥ 90 %** der Laufzeit (gemessen mit `vo_luecken.py`, siehe I1). Keine Pause über 0,6 s außer 1–2 bewussten Stellen.
- [ ] C3 **[auto]** Satzlänge im Median 5–8 Wörter, kein Satz über 22 Wörter.
- [ ] C4 **[auto]** 2–5 kurze Zitate, dazu Lautwörter und Zahlen.
- [ ] C5 Ich-Erzähler Tiko, ein Bild pro Satz, Rollen statt Namen.
- [ ] C6 Kein Flüstern ohne Grund, kein „…“ mitten im Satz. Tempo zügig.
- [ ] C7 Stimme hell (F0 um 180–220 Hz), Tempo ≈ 3 Wörter pro Sprechsekunde (Referenz 3,04; EP003/004 2,4–2,7 zu langsam, EP005/006 mit x1,25 4,1–4,6 zu schnell).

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

## G. Welt und Lebendigkeit (am Entwurf prüft der Agent `bw-qc` und gibt erst danach frei)
- [ ] G1 **Logik:** Gleiche Ursache, gleiche Wirkung (Lv.0 = POOF, ein Gegenstand bleibt liegen). Keine Zahl im Bild widerspricht dem Text.
- [ ] G2 **Keine Überschneidungen:** Figuren, Requisiten und Möbel stecken nicht ineinander. UI liegt nie über Gesichtern.
- [ ] G3 **Jede Figur lebt,** auch wenn sie nicht spricht: Kopf, asymmetrische Arme, Gewichtsverlagerung.
      Hintergrundfiguren handeln selbst und reagieren auf das Ereignis (hinsehen, zeigen, zurückweichen, flüstern).
- [ ] G4 **Bewegung passt zur Emotion:** Angst = klein, Arme an den Körper. Schreck = ruckartig. Trauer = sinken. Freude = hoch und offen.
- [ ] G5 **Kamera nach Situation,** nicht nach Quote. Totale nur so weit, dass Figuren und Zahlen lesbar bleiben.
      Keine leeren Bildhälften. Die Hauptfigur ist nie verdeckt oder angeschnitten.
- [ ] G6 **Jede Szene bringt Handlung, Neugier oder Gefühl.** Jede Info wird gezeigt **und** erzählt. Höchstens eine neue Info pro Shot.
- [ ] G7 **Ton:** SFX für jede sichtbare Aktion und jedes Fenster, Atmo pro Ort, Musik nach Stimmung, alles framegenau zum Bild.
- [ ] G8 **UI lesbar:** Fenster- und Levelschrift ≥ 44 px (bei 1080 px Breite), nie in der Untertitel-Zone (unteres Drittel).

## H. Referenzabgleich (bei **jeder** Folge und **jeder** Überarbeitung, ohne dass der Nutzer es sagen muss)
- [ ] H1 Vor dem Entwurf: `bash playbook/ref_sheets.sh <referenz-mp4s> <letzte-fassung.mp4> <scratchpad>/refs` und **alle 15** Bögen
      neben den eigenen Bogen legen. Punkte aus `referenzen/ANALYSE.md` Abschnitt 5 einzeln abhaken (Welt, Innenräume, Licht,
      Untertitel, Inserts, Gesichter, Kamera, Ende, Körpersprache).
- [ ] H2 Was fehlt, kommt in dieselbe Überarbeitung, nicht in eine spätere Runde. Im QC-Bericht steht die Liste mit ✔/✘.
- [ ] H3 Neue Erkenntnisse aus dem Vergleich ergänzen Abschnitt 5 von `referenzen/ANALYSE.md`.

## I. Storytelling und Voiceover (Tempo und Abdeckung, seit 13.12.2026, Anlass EP006)
Befund EP006-Entwurf V4: 205 Woerter, aber nur **66 % Sprechanteil**, 20 Pausen ueber 0,3 s (zusammen 21 s), sechs davon 1,3–3,3 s.
Ursache: Die Stimme war per x1,25 auf **4,6 Woerter pro Sprechsekunde** beschleunigt (Referenz 3,0), und die Shots gaben das Timing vor,
die Stimme wartete auf das Bild. EP005 hatte dasselbe Problem (73 %, 4,1 W/s). Der Skript-Check rechnet nur Woerter pro Minute und hat es nicht gemerkt.
- [ ] I1 **Sprechanteil 90–95 %** der Laufzeit, gemessen mit `python3 playbook/vo_luecken.py episodes/epNNN` nach `post`
      (nicht geschaetzt). Bei rund 67 s sind das 60–64 s Sprache.
- [ ] I2 **Woerter und Tempo zusammen planen:** rund 165–185 Woerter bei 67 s (etwa 2,6–2,8 Woerter pro Sekunde Laufzeit),
      gesprochen mit **2,8–3,2 Woertern pro Sprechsekunde**. Keine pauschale Beschleunigung (x1,25) mehr. Erst die erste Zeile
      aufnehmen, Tempo messen, dann den Faktor waehlen (meist 0,9–1,1).
- [ ] I3 **Die Stimme fuehrt, das Bild folgt.** Erst die VO-Zeitleiste bauen (Saetze mit 0,1–0,2 s Abstand), dann die Shotlaengen
      daraus ableiten. Ein Satz darf ueber einen Schnitt laufen. Kein Shot ohne Text, nur weil die Animation noch laeuft.
- [ ] I4 **Pausen ueber 0,6 s nur an 1–2 bewussten Stellen** (Enthuellung, emotionaler Hoehepunkt, letzter Schnitt), im Skript als
      `PAUSE` mit Grund markiert. Nach gewoehnlichen Aussagen keine kuenstliche Spannungspause.
- [ ] I5 **Alle 2–4 s eine neue Information oder Entwicklung.** Hat ein Shot keine, wird er gekuerzt oder bekommt einen Satz.
- [ ] I6 **Der Text sagt, was das Bild nicht sagt:** Tikos Gedanke, Witz, Gefuehl, Beobachtung, Folge oder Vorgeschichte.
      Reines Beschreiben des Sichtbaren hoechstens als Halbsatz. Keine Fuellsaetze, nur um eine Luecke zu schliessen.
- [ ] I7 **Uebergaenge in der Sprache:** „Then“, „Last time“, „Day …“, „But“, „So“ verbinden die Szenen. Jede Szene beginnt mit
      einem Satz, der an die vorige anknuepft, nicht mit Stille.
- [ ] I8 **Montagen:** Jeder Montage-Tag hat eine eigene Zeile (Tag, Zahl, Gag), auch kurze Shots. Kein Tag nur mit Musik.
- [ ] I9 Vor dem Entwurf: Zeitplan mit Shot | von–bis | VO im Shot (siehe `episodes/ep006/writers/7_vo_timing.md`) und eine
      Timing-Vorschau (alte Shots auf die neuen Laengen geschnitten, nur Stimme) ansehen, bevor neu gerendert wird.

## F. Abschluss (zusätzlich zu `bw.py check`)
- [ ] F1 `python3 playbook/check_script.py --episode epNNN --runtime <s>` meldet 0 FAIL.
- [ ] F2 Fertiges MP4 einmal mit Ton ansehen: Würde ich nach 3 s weiterscrollen? Gibt es Stellen ohne Text?
      `vo_luecken.py` meldet ≥ 90 % und höchstens 2 Pausen über 0,6 s.
- [ ] F3 Im QC-Bericht alle Punkte A–F mit ✔ oder ✘ (mit Grund) aufführen.
- [ ] F4 **Vor dem Voll-Render:** Entwurf (`render all --draft 0.5`), `qc-sheet`, Agent `bw-qc` → `writers/6_qc.md` endet mit
      `FREIGABE: JA`. Ohne das verweigert `bw.py render` den Voll-Render. Jeder Shot hat eine Geste (Körpersprache), nicht nur ein Gesicht.
