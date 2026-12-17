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

## J. Technik-Lehren aus EP007 (seit 14.12.2026, gelten ab sofort für alle Folgen)
- [ ] J1 **Kamerahöhe für Gesichter:** Der Kopf-Mittelpunkt eines stehenden Tiko liegt bei y ≈ 8,7 über seinem Boden (Axel 9,4,
      Schwester 7,1). Großaufnahmen zielen auf y 8,7–9,8, nicht auf 11–12, sonst zeigt das Bild die Kappe statt des Gesichts.
- [ ] J2 **Blickrichtung prüfen:** yaw 0 schaut nach +z. Steht die Kamera bei +z, muss die Figur yaw ≈ 0 haben, sonst sieht man
      den Hinterkopf. Im Prüfbogen jede Großaufnahme darauf ansehen.
- [ ] J3 **Massenszenen:** Jede Figur einer Menge ist eine eigene Figur mit eigenem Namen (`copy` + `name = …_i`). Sonst mischt
      `motion-qc` die Messwerte und Abzeichen/Masken kollidieren. Statisten bekommen Leben (Gesten-Engine oder Sinus-Drift mit
      eigener Phase), sonst meldet `motion-qc` „frozen“/„mirrored“ zu Recht.
- [ ] J4 **Sichtlinie frei:** In Mengen werden Wesen, deren gebaute Geometrie (Bounding-Box, auch Flügel und Hörner) die Linie
      Kamera → Hauptfigur oder Kamera → Kameraziel schneidet, für den **ganzen** Shot weggelassen (Start-, Mitte- und Endkamera),
      damit nichts aufpoppt (`e7c.in_view`). Grobe Radien reichen nicht: ein Gargoyle-Flügel hat in EP007 M01 alles verdeckt.
- [ ] J5 **Zeitfenster prüfen:** `ss(a, b, t)` mit a > b springt. Aus Wortzeiten berechnete Fenster (`L(...)`) können sich
      umdrehen, wenn der Satz kurz ist. Bewegungen in kurzen Shots so planen, dass sie in die Lücke passen (EP007 D01).
- [ ] J6 **Weiche Impulse:** Pulse auf Wortzeiten (Level-Zähler) als Summe glatter Glocken `(u/τ)²·e^(2(1−u/τ))`, nie als
      `exp(−u/τ)`, das bei jedem neuen Wort zurückspringt (Kopfzucken in M02). Schreck-Gesten mit `ss` über ≥ 0,4 s statt einer
      harten Feder, beide Arme zeitversetzt.
- [ ] J7 **UI-Fenster oben:** System-Fenster und Titel bei y ≤ 600, Untertitel-Band y ≈ 1230–1360 bleibt frei. Das Abzeichen
      der Hauptfigur weglassen, solange ein großer Titel an derselben Stelle steht.
- [ ] J8 **Erst Prüfbogen, dann Entwurf:** Für jeden neuen Akt einen Prüfbogen mit 1–2 Bildern pro Shot rendern
      (`BW_DRAFT=0.5 BW_CELL=360 BW_PER_ROW=6 bw.py <ep> sheet …`) und Bild für Bild ansehen, bevor der Entwurf aller Shots läuft.
      Code-Änderungen während eines laufenden Renders wirken nicht (die Module sind geladen): betroffene Shots danach neu.
- [ ] J9 **Schärfe:** Der Film-Look stellt auf Tiko scharf, **wenn er im Bild ist** (film.py V2), sonst auf die nächste Figur im
      Bild. Bei Über-die-Schulter-Shots die Hauptfigur des Shots setzen: `film = dict(focus="mayor")`. Den Entwurf jedes Shots
      als Bildfolge ansehen: ein unscharfes Gesicht im Mittelpunkt ist ein Fehler (EP007 O01/O02/X04).
- [ ] J10 **Vordergrund ist kein Kopf:** Eine Kamera näher als ~8 Einheiten an einem Kopf füllt das halbe Bild. Vor dem Rendern
      Abstand und Projektion der Kopfbreite prüfen (EP007 O01 V1: nur Hinterkopf im Bild).
- [ ] J11 **Große Titel passen sich an:** `w7.big_text` verkleinert die Schrift, bis der Titel ≤ 88 % der Bildbreite hat.
      Neue Titel-Helfer genauso bauen, nie eine feste Größe für lange Wörter („SHADOW MONARCH“ war abgeschnitten).
      Genauso `w7.file_window`: jede Zeile bleibt im Fensterrahmen (V02 „SENT TO SHADOWLAND“ ragte im Entwurf 2 heraus).
      Lange UI-Texte immer im Standbild in voller Auflösung prüfen, nicht nur im Kontaktbogen.
- [ ] J12 **Die Auflösung bekommt ihr eigenes Licht:** Endet eine Folge am selben Ort wie die Gefahr, ändert sich das Licht mit der
      Wende (EP007 Z01–Z05: Laternen wieder warm, Portal-Licht gedimmt, warme Farbkorrektur über `film_at`). Die Farbkorrektur allein
      reicht nicht, die farbigen Punktlichter der Szene müssen mit (`portal_glow`, `lamp_violet`). Gefunden beim Regel-H-Abgleich.
- [ ] J13 **Gesten über die ganze Bewegung prüfen, nicht nur am Zielpunkt:** Eine Arm-Geste wird als Kachelbild über den ganzen Shot
      angesehen (alle 5 Frames). EP007 X06: Auf dem Standbild saß die Hand an der Mütze, in der Bewegung schwang der Arm danach
      weit vom Kopf weg, weil der Endwert (ra 168) zu groß war. Den Endwert dort setzen, wo die Hand im Kachelbild richtig sitzt.
- [ ] J14 **Kamera im Raum lassen:** Die Projektion (`world_to_screen`) prüft nur, ob Punkte im Bild liegen, nicht, ob eine Decke oder
      Wand davor ist. Kamerahöhe immer gegen Decke und Wände des Sets prüfen (EP007 Z04: Kamera bei y 62 über der Decke y 30 → Bild schwarz).

## F. Abschluss (zusätzlich zu `bw.py check`)
- [ ] F1 `python3 playbook/check_script.py --episode epNNN --runtime <s>` meldet 0 FAIL.
- [ ] F2 Fertiges MP4 einmal mit Ton ansehen: Würde ich nach 3 s weiterscrollen? Gibt es Stellen ohne Text?
      `vo_luecken.py` meldet ≥ 90 % und höchstens 2 Pausen über 0,6 s.
- [ ] F3 Im QC-Bericht alle Punkte A–F mit ✔ oder ✘ (mit Grund) aufführen.
- [ ] F4 **Vor dem Voll-Render:** Entwurf (`render all --draft 0.5`), `qc-sheet`, Agent `bw-qc` → `writers/6_qc.md` endet mit
      `FREIGABE: JA`. Ohne das verweigert `bw.py render` den Voll-Render. Jeder Shot hat eine Geste (Körpersprache), nicht nur ein Gesicht.
