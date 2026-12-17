# EP007 „The Weakest Human – Part 3: Rise of the Shadow Monarch“ – QC-Bericht

Stand: 14.12.2026, nach dem vollen Render, `post`, `check` und der Lieferung.

## Eckdaten
- Bild: 1080×1920, 30 fps, 44 Shots, 2863 Frames (**95,4 s**). Ziel des Auftrags: 85–100 s.
- Stimme: **Platzhalter** Kokoro `am_fenrir`, Tempo 1,134. Das entspricht dem gemessenen Tempo von Adam ×1,20 aus EP006.
  Die echte Aufnahme (Adam, ×1,20 genau einmal, Tonhöhe gleich) ersetzt sie. `t7.py` taktet dann alle Shots neu.
- Entwurf (0,5): `check` = **CHECK OK**, Lautheit −19,5 LUFS, akustische Lücken: keine, vo-qc: ok.
- **Voller Render:** 14.12. 07:59–10:26 UTC (2 h 28 min, `render all --procs 4`), alle 44 Shots, keine Fehler im Log.
- **Fertige Fassung:** `check` = **CHECK OK** (44 Shots, 2863 Frames, Lautheit −19,5 LUFS, akustische Lücken: keine, vo-qc: ok).

## Technische Prüfung der fertigen Dateien (gemessen mit ffprobe und ffmpeg `ebur128`)
| Datei | Bild | Frames | Dauer Bild / Ton | Ton | Lautheit | Spitze |
|---|---|---|---|---|---|---|
| `EP007.mp4` (Untertitel, Musik) | 1080×1920, 30 fps, H.264, yuv420p | 2863 | 95,43 s / 95,42 s | AAC 48 kHz Stereo | −19,5 LUFS | −2,3 dBFS |
| `EP007_clean.mp4` (ohne Untertitel) | gleich | 2863 | 95,43 s / 95,42 s | gleich | gleich | gleich |
| `EP007_nomusic.mp4` | gleich | 2863 | 95,43 s / 95,42 s | gleich | −19,5 LUFS | −2,2 dBFS |
| `EP007_nomusic_clean.mp4` | gleich | 2863 | 95,43 s / 95,42 s | gleich | gleich | gleich |
| `EP007_ohne_Platzhalterstimme.mp4` | gleich | 2863 | 95,43 s | gleich | −24,2 LUFS (nur SFX und Atmo) | – |
| `EP007_ohne_Platzhalterstimme_musik.mp4` | gleich | 2863 | 95,43 s | gleich | −24,0 LUFS (mit Musik) | – |
- Alle 44 Shot-Dateien haben 1080×1920. Die Summe ihrer Frames (2863) ist gleich der Zahl im fertigen Video: kein Frame fehlt.
- Ton ist 0,01 s kürzer als das Bild (AAC-Blockgröße), kein hörbarer Unterschied.
- Die Fassungen ohne Stimme sind leiser, weil die Stimme fehlt. Sie sind zum Anlegen der echten Aufnahme gedacht und nicht auf −19,5 LUFS gebracht.
- Laufzeitfehler: keine im Render-Log, in `post`, `check`, `deliver` und `extras7.py`.

## Sprechanteil (Regel I1, gemessen mit `playbook/vo_luecken.py`)
- **87 %** (83,3 s Sprache in 95,4 s), 346 Wörter, 4,15 Wörter pro Sprechsekunde. **Ziel 90–95 % nicht erreicht.**
- Pausen über 0,6 s: genau die zwei im Skript als bewusst markierten Stellen. 1,06 s Stille vor „FINAL QUEST COMPLETED“ (M01), 1,32 s Schlussbild.
- Den Rest machen die kleinen Lücken zwischen den Wörtern der Platzhalter-Stimme aus (zusammen etwa 9 s).
  Auch ohne die zwei Pausen läge der Wert bei etwa 90 %. Mehr ist mit dieser Stimme nur über künstliches Zusammenschieben möglich.
- Mit der echten Aufnahme ändert sich der Wert. Nach `t7.py` neu messen.
- Das Tempo liegt bewusst über Regel I2 (2,8–3,2 W/s). Der Nutzer hat ×1,20 so gewählt, siehe EP006.

## So wurde geprüft (ehrlich)
- **Entwurf 2 (alle 44 Shots):** jeder Shot als Bildfolge mit 4 Bildern pro Sekunde angesehen, bei Bedarf einzelne Frames in voller Auflösung.
  Das ist keine Wiedergabe in Echtzeit.
- **Entwurf 3–5 (19 korrigierte Shots):** ebenso Bildfolgen mit 4–6 Bildern pro Sekunde, kritische Stellen Frame für Frame (O03 jedes 2. Frame).
- **motion-qc über alle 44 Shots:** 18 Meldungen, alle zur Steinstatue (absichtlich unbewegt). Alle Figuren ok.
  Die Grenzwerte wurden nicht verändert.
- **Ton:** nur Messwerte (Lautheit, Lücken, vo-qc). Gehört habe ich nichts. Die Aussprache ist nicht automatisch prüfbar, bitte einmal gegenhören.
- **Unabhängige Bild-QC (Agent bw-qc), Runde 1:** **FREIGABE: NEIN**. 4 MUSS- und 21 SOLLTE-Punkte. Der Agent sah nur Standbilder
  (QC-Bogen), keine Bewegung. Alle 4 MUSS-Punkte und 5 SOLLTE-Punkte sind korrigiert (Tabelle unten).
- **bw-qc Runde 2:** **FREIGABE: JA**, 0 MUSS, 13 SOLLTE-Gruppen. Angesehen: alle 17 QC-Bögen, zehn Vollbilder mit Untertiteln und
  11 Shots als Bewegung (je 12 Frames als Kachelbild). Nicht angesehen: Ton und die übrigen 33 Shots als Bewegung.
- **bw-qc Runde 3** (nach der Z04-Korrektur, siehe Tabelle): **FREIGABE: JA**, 0 MUSS. Angesehen: Z04 als Bewegung, Übergang
  Z03 → Z04 → Z05 und 3 der 17 QC-Bögen. Dass sich sonst nichts geändert hat, habe ich selbst nachgeprüft: Der Code-Unterschied
  betrifft nur die Klasse Z04, und alle anderen Entwurfs-Shots sind älter als Runde 2. Befunde: `writers/6_qc.md`,
  ältere Runden in `out/6_qc_runde1.md.txt` und `out/6_qc_runde2.md.txt`.
- **Entwurf 6 (8 korrigierte Shots nach Runde 1):** jeder Shot als Kachelbild über die ganze Länge (11–14 Bilder) angesehen.
  Dabei gefunden: X06 – in Bewegung schwang der Arm nach dem Griff an die Mütze seitlich weit vom Kopf weg (auf dem Standbild
  davor nicht sichtbar). Endpose korrigiert (Hand bleibt am Schirm), X06 neu gerendert und erneut als Bildfolge geprüft: ok.
  motion-qc der 8 Shots: ok (nur die Statue). post/check --draft: CHECK OK, −19,5 LUFS, keine akustischen Lücken.
- **Fertiges Video (voller Render) mit Untertiteln:** als Bildfolge angesehen, jedes 10. Frame (3 Bilder pro Sekunde, 287 Bilder
  auf 9 Kachelbögen). Das ist keine Wiedergabe in Echtzeit. Dazu zwei Ausschnitte in voller Auflösung (Z05 Menge, X06 Großaufnahme):
  Kanten glatt, keine Treppen, kein Rauschen. Ergebnis: keine neuen Fehler, alles wie im freigegebenen Entwurf.
- **Helligkeit aller 2863 Frames gemessen** (ffmpeg `signalstats`): kein schwarzes oder leeres Frame (dunkelstes Frame: mittlere
  Helligkeit 29,7 von 255). 25 Sprünge über 25 Stufen, davon 22 genau an Schnitten. Die drei übrigen sind gewollt: H01 Frame 21 (Schnitt
  innerhalb des Shots von der LEVEL-CONTROL-Tafel auf die Straße), H02 (Blitz bei CONFIRMED, klingt ab), D03 (Tank birst).
  Einzelne Frame-Spitzen über 6 Stufen innerhalb eines Shots gibt es nur zweimal: H01 Frame 60–63, wo der Bäcker zum Schatten
  flackert (2 Hell-Dunkel-Wechsel in 0,13 s, 14 von 255 Stufen, also unter der Grenze von 3 Blitzen pro Sekunde), und den H02-Blitz.

## Gefundene Fehler und Korrekturen
| Shot | Fehler im Entwurf | Korrektur |
|---|---|---|
| H04, R02 | violetter Lichtbalken quer über Tikos Haar | Punktlicht höher und seitlich gesetzt |
| V01 | Treppengeländer quer durchs Bild | neue Kamera, per Projektion geprüft |
| V02 | „SHADOWLAND“ und „SENT TO SHADOWLAND“ ragten über den Rand | Titel und Fensterzeilen passen sich der Breite an (`w7.big_text`, `w7.file_window`) |
| O01, O02, X04 | Bürgermeister bzw. Familie unscharf: die Schärfe lag auf einem Tiko außerhalb des Bildes | `film.py` V2: Schärfe nur auf Figuren im Bild, Schlüssel `focus` |
| O01 | Tikos Hinterkopf füllte das halbe Bild | Über-die-Schulter-Shot, Bürgermeister scharf auf der Treppe |
| X05 | Schwarm verdeckte Tiko, Abzeichen schwebte über einem Wesen | Wesen, die eine Sichtlinie schneiden, werden ganz weggelassen |
| X06 | Mützen-Wesen nur von hinten, verdeckte Tiko | seitlicher Two-Shot, leuchtende Augen sichtbar |
| M04 | „SHADOW MONARCH“ abgeschnitten | Titel passt sich an |
| M06 | Gesicht weich und angeschnitten, Aura lag über dem Bürgermeister, danach Aura fast unsichtbar | Fokus Bürgermeister, Verdeckung `vfx.in_front`, Ausschnitt 30 % Richtung Tiko, Aura stärker |
| M07 | Gesichter angeschnitten, dann nur im Profil, Wesen vor dem Bürgermeister | weitere Kamera, 3/4-Stellung, Sichtlinie zum Gesicht frei (`keep=`) |
| Z02 | Umarmung zeigte nur unscharfe Rücken | Kamera von vorn, Fokus auf dem Bäcker |
| Z01–Z05 | Schluss im selben Violett wie die Gefahr (Regel H, Punkt 3) | Laternen werden mit der Lichtwelle wieder warm, Portal-Licht gedimmt, warme Farbkorrektur |
| A01 | bw-qc MUSS: Baum am Bordstein verdeckte Tiko beim Gehen | neuer Laufweg vor dem Baum, Kamera tiefer und näher |
| D02 | bw-qc MUSS: „DISCOVER THE TRUTH: DONE“ lief über den Fensterrand | `sysui.window` V2: zu lange Zeilen werden kleiner gesetzt |
| O07 | bw-qc MUSS: Mützen-Wesen nicht als Bäcker-Freund erkennbar | Erinnerung zeigt jetzt EP006 F03: Übergabe der Mütze |
| X06 | bw-qc MUSS: Mützen-Wesen nicht lesbar | mehr Abstand zu Tiko, Tiko tippt an seine Mütze, Kamera zwischen beiden |
| P04 | bw-qc MUSS: Tiko verdeckt, Quest-Fenster mit leeren Zeilen | Tiko links vom Stein in 3/4, Siegel in den leeren Zeilen |
| H03 | bw-qc SOLLTE: Gesicht des Bürgermeisters erst geschockt, dann wütend | wütend von Anfang an, dann unsicher |
| V02 | bw-qc SOLLTE: Fenster zu tief (Regel J7) | Fenster höher (Mitte y 600) |
| Z04 | bw-qc SOLLTE: nur der Stein im Bild, Tanks fehlten | hohe Totale unter der Decke: zerbrochene leere Tanks links und rechts, Stein mit SYSTEM OFFLINE in der Mitte |
| Z04 | bw-qc Runde 2 SOLLTE: Tanks leuchteten noch, Bild dunkel | kein Energie-Leuchten und kein Tank-Licht mehr (System offline), kühles Arbeitslicht von oben |

## Logik-Prüfung (Skript und Bild, gegen EP005/EP006)
| Punkt | Befund | |
|---|---|---|
| Kontinuität zu Part 1 und 2 | Tiko beginnt bei Lv.65 (Ende EP006), der CONFIRM des Bürgermeisters aus EP006 ist der Hook. Mütze, Schwester, Hund, Axel, Bäcker und das kleine Wesen kommen aus EP005/EP006. Die Erinnerung O07 ist echtes Bild aus EP006 (F03) | ✔ |
| Level | Bürgermeister 80, Axel 50, Bäcker 30 → 0 → 30, Tiko 65 → 100. Gleich in Abzeichen, Akte, Zählung und Schluss | ✔ |
| Motiv des Bürgermeisters | Er stiehlt Level (Tanks) und will Tiko auf 0 setzen, weil die Prophezeiung ab Tikos Aufstieg kein Märchen mehr ist (V17) | ✔ |
| Ursprung des Quest-Systems | Nur angedeutet: Die Quests tragen das Symbol des alten Steins, gehören also nicht dem Bürgermeister (V15). Eine genauere Herkunft erklärt die Folge bewusst nicht | ✔ (angedeutet) |
| Prophezeiung | „The weakest will rule the forgotten“: Tiko war Lv.1, die Vergessenen sind die Schatten, am Ende verbeugen sie sich | ✔ |
| Tikos Entscheidung | Er lehnt die gestohlenen Level ab, weil er an Axel und an den kleinen Schatten denkt (V20–V22) | ✔ |
| Verwandlung | Quest erfüllt → Lv.100 ohne gestohlene Level → versteckte Klasse SHADOW MONARCH | ✔ |
| Rückkehr der Bewohner | Tiko hebt die Hand, die Schatten werden Menschen, der Bäcker bekommt seine 30 zurück. Der Rückfluss der Level selbst ist im Bild kaum sichtbar (M03, SOLLTE) | ✔ mit Vorbehalt |
| Auflösung | System offline (Z04), Tiko bleibt Lv.100, kein Cliffhanger. Was mit dem Bürgermeister passiert, bleibt offen: Er steht nur fassungslos da | ✔ |
| Ich-Perspektive | Alle 41 Sätze sind Tikos Ich-Stimme, keine fremde Erzählstimme | ✔ |
| Für neue Zuschauer | Die erste Zeile erklärt die Regel („level zero means you disappear“). Wer Part 1 und 2 nicht kennt, versteht die Geschichte. Den Mützen-Gag versteht man nur mit Part 2 ganz | ✔ mit Vorbehalt |

## Animations-Prüfung (was geprüft wurde und wie)
- **Automatisch (`motion-qc`, alle 44 Shots):** Kopfdrehung pro Frame, Beschleunigung, Ellbogen und Arm-Sprünge. 0 Meldungen bei Figuren.
  Gemeldet wurde nur die Steinstatue, die absichtlich unbewegt ist.
- **Per Auge (Kachelbilder, 4–6 Bilder pro Sekunde):** Bodenkontakt, Kollisionen, Durchdringungen, Handhaltung, Haare und Gesichter.
  Gefunden und behoben: A01 Baum vor Tiko, X06 Schnauze an Tiko, X06 Arm. O02 (Bürgermeister „halb im Tank“, bw-qc Runde 1) als Bildfolge nachgeprüft: Er tritt hinter dem Tank hervor, Verdeckung, keine Durchdringung.
- **Nicht automatisch prüfbar:** Rutschende Füße. Die Laufwege sind gesetzt (`core.Walker`), die Schritte nicht vermessen.
  Steife oder gleichförmige Gesichter in Massenszenen: Die Wesen haben Augen statt Gesichter, die Menschen in Z01–Z05 lächeln alle gleich (SOLLTE).

## Regel H: Abgleich mit allen 15 Referenzen (ANALYSE.md Abschnitt 5)
Eigener Bogen: 1 Bild pro Sekunde, zuerst aus dem Entwurf, am 14.12. noch einmal aus dem **fertigen Video** (`refs/OWN_ep007_final.jpg`
im Scratchpad), mit demselben ffmpeg-Befehl wie `ref_sheets.sh`. Verglichen mit allen 15 Bögen R01–R15 (1 Bild alle 2 s, Übersicht
`all15.jpg`), genauer mit R05 und R13. Am fertigen Video hat sich gegenüber dem Entwurf keine Bewertung geändert.
| # | Punkt | EP007 | |
|---|---|---|---|
| 1 | Welt ist voll | Straße mit Bäckerei, Weihnachtsbaum und Laternen. Platz mit Rathaus, Fahnen, Plakaten, Statue und Laternen. Nachthimmel mit Sternen, Skyline in der Luftaufnahme | ✔ |
| 2 | Innenräume bewohnt | Kontrollraum mit Bildschirmen, Tresor mit Tanks, Bildschirmwand, Treppe und Lampen | ✔ |
| 3 | Licht erzählt | Rot: Level-Control und Gefahr. Blau: Quest. Violett: Tresor, Portal, Verwandlung. Warm-rosa: Wiedersehen (Z01–Z03), kühl: System offline (Z04), warm: Schlussbild (Z05) | ✔ (nach Korrektur, vorher ✘) |
| 4 | Untertitel | ein Wort, gelb, dunkle Kontur, Schlüsselwörter größer und farbig | ✔ |
| 5 | Inserts groß | LEVEL CONTROL, ACCESS DENIED, Akte #0412, Steintafel bildfüllend, FINAL QUEST, HIDDEN CLASS, SYSTEM OFFLINE | ✔ |
| 6 | Gefühl = Gesicht | Großaufnahmen von Tiko und vom Bürgermeister an allen Gefühlsbeats | ✔ |
| 7 | Kamera fliegt | Luftaufnahmen (Portal, Verbeugung), Untersicht auf Portal, Rathaus und Bürgermeister, Rückfahrt am Schluss | ✔ |
| 8 | Ende | Tafel SYSTEM OFFLINE, Schlussbild steht 1,3 s, kein Cliffhanger (laut Auftrag) | ✔ |
| 9 | Körpersprache | ruhig, große Gesten nur an Pointen (Hand heben, Griff nach Tiko) | ✔ |
| – | Schnittrhythmus | 44 Shots in 95 s, im Schnitt 2,2 s (Referenzen: 2,3 s) | ✔ |
| – | Neu gesehen | Die Referenzen wechseln öfter Ort und Farbwelt (R13: 8 Orte in 2 min). EP007 hat 7 Orte, aber ab 0:55 lange violett. Der warme Schluss bricht das | ✔ |

## Vorher/Nachher gegenüber EP006
| | EP006 (geliefert) | EP007 |
|---|---|---|
| Länge, Shots | 56,4 s, 27 Shots | 95,4 s, 44 Shots |
| Film-Look | `film6.py` in der Folge | Engine-Modul `film.py`: Looks pro Set, Fokus nur auf Figuren im Bild, `focus` pro Shot |
| Licht | feste Lichter | dynamische Punktlichter (r3d2 V11): Portal, Tanks, Aura beleuchten die Szene |
| Effekte | kaum | `vfx.py`: Partikel, Portal mit Tiefe, Aura mit Verdeckung, Augen, Schockring, Blitzbögen |
| Massenszenen | wenige Figuren | 40–50 Schattenwesen und eine ganze Stadt, mit Sichtlinien-Test |
| Render | ein Lauf | Blöcke à 6 Frames, nach Abbruch wiederaufnehmbar (render V6) |
| motion-qc | 16 Meldungen (Arm-Sprünge) | 0 bei Figuren, nur die Steinstatue (absichtlich) |
| Sprechanteil | 86 % (Adam) | 87 % (Platzhalter) |
| Vergleichsbild | – | `EP007_vs_EP006.jpg` in der Lieferung: je 6 Bilder an denselben Stellen (3, 20, 40, 60, 80, 97 % der Länge) |

## Lieferung (`episodes/ep007/out/delivery/`)
- `EP007.mp4`, `EP007_clean.mp4`, `EP007_nomusic.mp4`, `EP007_nomusic_clean.mp4`: mit und ohne Untertitel, mit und ohne Musik.
- `EP007_ohne_Platzhalterstimme.mp4` und `EP007_ohne_Platzhalterstimme_musik.mp4`: ohne Kokoro-Stimme, für die echte Aufnahme.
- `audio_stems/`: VO, Musik, SFX, Atmo, Mix, Mix ohne Musik (WAV).
- `EP007.srt`, `EP007_skript.txt` (Zeilen mit Zeit und Regie-Tags), `EP007_vo_timing.json` (Shots, VO-Zeilen, Wörter mit Zeiten),
  `EP007_timings.csv`, `EP007_kontaktbogen.jpg`, `EP007_vs_EP006.jpg`, `EP007_vo_qc.txt`, `EP007_audio_qc.txt`, dieser Bericht
  als `EP007_QC_Bericht.md`.

**Neu bauen (reproduzierbar):**
```bash
cd bizarre-world
python3 bw.py ep007 render all --procs 4        # ca. 2,5 h; fertige Blöcke werden übersprungen
python3 bw.py ep007 post                        # ca. 4 min
python3 bw.py ep007 check                       # muss CHECK OK zeigen
python3 bw.py ep007 deliver episodes/ep007/out/delivery
python3 episodes/ep007/extras7.py episodes/ep007/out/delivery
```
Mit der echten Aufnahme: als `vo/V01…mp3` plus `vo/words.json` einsetzen. `t7.py` rechnet die Schnitte beim nächsten Lauf selbst neu (die Stimme führt). Danach Entwurf, bw-qc und voller Render wie oben.

## Offen (SOLLTE, nicht blockierend)
- Z05: Das Portal schließt sich außerhalb des Bildes (Kamera fährt auf Tiko und die Familien zurück, der Himmel ist angeschnitten).
  Sichtbar ist nur, wie sein Licht auf der Fassade schwächer wird. Bewusst so gelassen: Das Schlussbild gehört Tiko und den Familien.
- Weitere bw-qc-SOLLTE-Punkte aus Runde 1, nicht geändert: V01 Tiko kommt spät ins Bild, V03/P02 leerer heller Hintergrund,
  V04 Abzeichen am Rand, P01/P03 Steindetails, O01–O06 kleine Bildausschnitt-Fragen, D01 Konsole, D03 kleine Figuren,
  X04 leerer Himmel, X05/M05 volles Bild, M03 Level-Fluss nicht sichtbar, Z02 mehr Familien, Z03 Umstehende zeigen nicht,
  Untertitel über Gesichtern in Großaufnahmen, A01/X03 leeres unteres Drittel. Begründung: kosmetisch, keine Logik- oder Lesbarkeitsfehler.
- A01: Die untere Bildhälfte ist dunkel.
- O04: Das Level-Abzeichen sitzt knapp auf dem Hut des Bürgermeisters.
- M06: Ein schmaler violetter Rand bleibt an Hut und Schulter des Bürgermeisters (Gegenlicht der Aura).
- Aussprache und Betonung der Platzhalter-Stimme sind ungeprüft. Sie wird ohnehin ersetzt.
- Sprechanteil 87 % statt 90–95 % (siehe oben).
