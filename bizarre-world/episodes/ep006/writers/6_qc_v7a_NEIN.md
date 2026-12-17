# EP006 Teil 2 "The Weakest Human" - Bild-QC, Entwurf V7 (13.12.2026)

Gesehen: alle 10 QC-Bögen (`out/qc/1..10`), dazu aus `out/final/EP006.mp4` Einzelbilder bei 41,6-42,2 s (M08), 45,4-46,3 s (C01), 12,0-13,5 s (F02), alle Stille-Standbilder. `python3 playbook/vo_luecken.py episodes/ep006` gelaufen (nur Messung).
NICHT geprüft: Ton, Aussprache, SFX-/Musik-Sync (G7), Wirkung der Bewegung zwischen den 0,5-s-Stichproben (Zucken, Pops aus motion-qc sind in Standbildern nicht sichtbar). Wort-zu-Bild-Zeiten sind aus `timing_v7.json` und Untertitel-Einzelbildern abgeleitet.

## Bereiche

| Bereich | Urteil | Begründung |
|---|---|---|
| R Regeln | ✘ | Siehe Einzelliste unten. I1 Sprechanteil 86 % (Ziel 90-95), I2 Tempo 4,14 W/s (bewusst x1,2 vom Produzenten), G2 und G5 verletzt. |
| H Erste 3 s | ✔ | 0,0 s: Tiko landet in der Luft, Badge Lv.1 groß, 0,5 s Lv.0, dann Lv.? mit Zoom-Out zur Totalen bei 2,75 s. Zahl und Figur auf dem Handy lesbar. Vorbehalt: "vanish" wird nur durch Lv.? gezeigt, der Drachenschatten ist in den Stichproben nicht erkennbar (SOLLTE 1). |
| L Logik/Kontinuität | ✘ | F02 "brought it back" zeigt die Mütze nicht (12,4-13,3 s). C01/C02: "saved me a seat" liegt unter Split-Screen. Level-Zahlen sonst stimmig (1, 2, 5, 13, 28, 40, 52, 65; Axel 50; Schwester 27). |
| K Kamera/Komposition | ✘ | M01 27-29,6 s Kopf rechts angeschnitten. M03 33-35,3 s Tiko links angeschnitten. B01 Mayor winzig und halb verdeckt. K02 CONFIRM-Fenster reicht bis in die Untertitel-Zone. |
| B Körpersprache/Hintergrund | ✘ | M04 (35,3-37,4 s) und M08 (41,7-45,5 s) steht Tiko mit hängenden Armen. R02/R03 (18-21 s) nur Gesicht, keine Arme. E04 Gesicht ohne Körper. Hintergrund in B01, E02/E03 lebt (Jubel, Imps). |
| X Kollisionen | ✘ | Kalender über Tikos Stirn und Level-Abzeichen (M08), Lv.28-Badge über Mund der Schwester (M05), Kalender über Kochkopf (M06), Tiko/Koch/Axel/Brillenkind ineinander (M06/M07), Imp steckt vor/in Tiko (F02), Sitzbeine als flache Platten (F02/F03). |
| S Stumm verständlich | ✔ mit Vorbehalt | Story ist über Level-Badges, Kalender und die Schlussfenster (ANOMALY, 65 -> 0) lesbar. Schwach: Kobold bringt Mütze (F02), "Axel ate alone" (kein Essen sichtbar), Mayor klatscht nicht (B01 zu klein). |

## Regeln im Einzelnen
- B1 (Hook "In this town,") ✔ V01. B2 ✔ Wort bei 0,0 s. B5 ✔ Zahl groß, Aktion läuft, Totale bei 2,75 s.
- B3/B4 ✔ laut Skript V7 (Zahl 0, "vanish", Frage "where"). Nicht erneut per check_script gemessen.
- C (Text): C1 ✔ 215 W/min. C2/I1 ✘ 86 %: Pause 44,89-45,57 s 0,67 s (V13b-V14a, M08) und 1,55 s Ende (bewusst). C7/I2 ✘ 4,14 W/s statt 2,8-3,2 (Produzentenwahl x1,2, bitte als Ausnahme dokumentieren). Aussprache nicht prüfbar.
- E1 ✔ Schnitt-Schnitt im Mittel unter 2,5 s (27 Shots / 56,4 s = 2,1 s), M08 3,7 s statisch ist knapp unter 4 s. E2 ✘ siehe MUSS 2 und SOLLTE 6/7. E3 ✔ Großaufnahmen bei Gefühl (E04, R05, M05, K03). E4 ✔ Totalen E02/E03, F-Shots, B01, K01 (Kamera bewegt).
- G1 Logik ✘ (Mütze F02, "Lv.28" Doppelbadge, Mütze bleibt bei 16,5 s liegen und ist in R01 auf dem Kopf: erklären oder weglassen).
- G2 Überschneidungen ✘ (siehe MUSS 1, 3, 5, 6).
- G3 Jede Figur lebt ✘ (M04, M08, R02/R03, Axel bei 47-48 s und Imps im Hintergrund von F-Shots eher statisch).
- G4 Bewegung passt zur Emotion ✔ überwiegend (Schreck E04, Sturz F01, Jubel B01); M08 "proud, big" ohne Geste ✘ nur als SOLLTE.
- G5 Kamera ✘ (MUSS 4, M03 Beschnitt). G6 ✔ pro Shot eine Info; M01 hat zwei (Push-ups plus Flop) ohne Sit-ups/Run. G7 nicht prüfbar. G8 ✘ knapp: ANOMALY "TIKO 1->65" bei 50,5-51,5 s ca. 28 px, CONFIRM-Fenster 54,5 s in Untertitel-Zone.

## Mängel

### MUSS
1. **M08, 41,7-42,2 s:** DAY-30-Kalender (groß, mittig) deckt das Lv.52-Abzeichen ("Lv." sichtbar, Zahl weg) und Tikos Stirn/Mütze; Abzeichen springt zwischen 41,5 s (oben links neben kleinem Kalender) und 42,0 s. Vorschlag: Kalender sofort klein in die Ecke (wie ab 42,5 s) oder bei 41,5-42,2 s ganz weglassen; Abzeichen an fester Position über dem Kopf, mindestens 0,25 s unverdeckt.
2. **F02, 12,4-13,4 s ("One of them brought it back"):** Imp steht als Block vor Tiko, hält keine Mütze in der Hand, Tikos Kopf und Oberkörper größtenteils verdeckt; Mütze erscheint erst bei 13,5 s ("Never"). Vorschlag: Mütze (Schlüsselaktion "back") im Maul/Hand des Imps sichtbar auf "back" bei ca. 13,2 s, Imp seitlich versetzt, Tiko-Gesicht frei.
3. **M05, 37,5-39,0 s:** Gold-Badge "Lv.28" liegt über Mund/Kinn der Schwester (UI über Gesicht, zusätzlich Lv.27 darüber, dadurch zwei Zahlen für eine Figur). Vorschlag: Lv.28 (Tikos Level) neben/über Tiko setzen oder Schwester-Badge auf Lv.27 mit Pfeil oben rechts; nie über dem Mund (dort liegt die Pointe "Zunge zurück").
4. **M01, 27,0-29,6 s:** Tikos Kopf klebt am rechten Bildrand und ist abgeschnitten; Lv-Badge ebenfalls halb draußen (27,5 s). Vorschlag: Kamera 15-20 % nach rechts schwenken oder Tiko weiter zur Mitte setzen. Außerdem zeigt das Bild nur Liegestütze, der Satz nennt "Push-ups, sit-ups and a run" (siehe SOLLTE 6).
5. **M06/M07, 39,0-41,2 s:** Bei 39,0-39,5 s deckt der DAY-18-Kalender das Gesicht des Kochs; bei 39,5 s steckt Tiko mit seinem Körper im Koch (Lv.40 und Lv.22 Badges liegen ineinander); bei 40,0-41,0 s stecken Tiko, das Brillenkind und Axel mit Köpfen und Armen ineinander (Axels Arm läuft durch das Brillenkind). Vorschlag: Figuren mit 1 Figurbreite Abstand staffeln, Brillenkind aus dem Schuss nehmen, Kalender 39,0 s nach oben rechts in die Ecke.
6. **R/I1 Sprechanteil:** 86 % (Ziel 90-95), Pause 44,89-45,57 s (0,67 s, über 0,6 s) unter dem Standbild M08/C01. Vorschlag: V13b-Ende und V14a um ca. 0,3 s zusammenschieben (Stimme führt: C01-Start nach vorn) und die Ausnahme Tempo x1,2 (4,14 W/s) als Produzentenentscheidung ins Logbuch schreiben. Ohne das bleibt die Regel I1/I2 offen.

### SOLLTE
1. **E01 0,0-2,7 s:** "vanish" wird nur durch Lv.1 -> Lv.0 -> Lv.? gezeigt, nichts verschwindet, Drachenschatten nicht erkennbar. Vorschlag: bei 1,5-2,0 s einen Imp/Statisten mit Lv.0 sichtbar in Funken auflösen.
2. **E04, 7,0-8,5 s "Everyone around me was level zero":** nur Tikos Gesicht groß, die Lv.0-Menge ist nicht im Bild (erst ab 8,5 s ein Imp unten). Vorschlag: Kamera etwas weiter, Imps mit Lv.0 hinter Tiko; Tiko mit Armen/Schultern zucken lassen (G3).
3. **F03, 15,4-16,8 s "the ground tore open":** der Riss besteht nur aus lila Funken, Boden bleibt zu; Tiko verschwindet ohne Sturz. Vorschlag: sichtbarer dunkler Riss unter ihm bei 16,0 s. Sitzbeine als flache rosa Platten (11,0-16,0 s) wirken wie Kollision mit dem Boden; Mütze bleibt bei 16,5 s liegen, in R01 trägt Tiko sie wieder (kurz erklären oder Mütze mitnehmen).
4. **R01, 17,0-17,5 s:** "next to my controller" ist nicht lesbar (dunkler Klotz neben den Beinen, klein). Controller größer/näher an die Hand legen.
5. **R02/R03, 18,2-21,3 s:** Gesicht ohne Arme, fast kein Bewegen nur Blick; "I fell" bei 20,5 s nur ein Flackern. Hand zum Fenster oder Kopfrucken ergänzen (G3/G4).
6. **M01, 26,1-29,6 s und M02:** "sit-ups and a run" fehlt im Bild; Counter "Push-ups 41/100, 23:58" steht 3,5 s unverändert. Kurz Sit-up-Schnitt (0,5 s) oder Zähler hochzählen lassen; FLOP wie geplant bei 28,4 s ist in der Stichprobe nicht erkennbar.
7. **M03, 31,2-35,3 s:** Kein Löffel sichtbar bei "spoon-feeding" (ca. 32,5 s), Tiko links angeschnitten, "$1" sehr klein. Löffel zwischen Schwester und Tiko, Tiko nach rechts schieben, "$1" groß (>= 44 px).
8. **M06, 38,98-39,93 s (0,95 s):** Tag 18 hat keine Sprachzeile mehr (REGELN I8), nur Blitz-Bild; "Adults started waving" nicht erzählt. Mit nur 0,95 s kaum erkennbar. Zeile in V12b/V13a vorziehen oder Tag-18-Shot 0,3 s verlängern.
9. **M04, 35,3-37,4 s und M08, 41,7-45,5 s:** Tiko steht mit hängenden Armen fast regungslos. M08 "proud, big" braucht Geste (Faust/Brust raus), Abzeichen-Zählung 52 -> 65 ist als Einziges bewegt; Badge-Sprung bei 44,0 s (Lv.64 größer) schlägt in Lv.65 nur klein ohne Burst (LEVEL UP und Riser sind in der Stichprobe nicht sichtbar, Ton nicht geprüft).
10. **C01/C02, 45,5-47,3 s:** Unter "saved me a seat" läuft Tiko an der Bank vorbei (0,76 s), die Kinder winken nicht und schauen nicht zu ihm, dann Split-Screen DAY 1/DAY 30, der nichts zum Satz sagt. Reihenfolge ändern: Kinder winken Tiko heran/rücken zusammen auf "seat", Split-Screen kürzen.
11. **C03, 47,25-48,5 s "Axel ate alone":** Axel hat nur leere weiße Quader vor sich, kein Essen/Tablett, steht steif. Tablett oder Sandwich plus Seufzen, Kopf sinken.
12. **B01, 48,5-50,4 s:** Mayor winzig (Lv.80, Zylinder) und hinter Vordergrundköpfen; "not clapping" kaum zu sehen; Tiko am rechten Rand angeschnitten (Lv.65 halb draußen). Zoom auf den Mayor mit sichtbar hängenden Händen oder Kamera nach links.
13. **K01, 50,5-53,4 s:** "Anomaly TIKO 1->65" bei 50,5-51,5 s sehr klein (ca. 28 px, G8 verlangt 44 px); Mayor nur als Randfigur links, obwohl der Satz "he could change anyone's level" lautet. Fenster größer ab 50,5 s, Mayor an der Konsole.
14. **K02, 54,5 s:** CONFIRM-Fenster reicht bis in das untere Drittel (Untertitel-Zone). Fenster höher setzen.
15. **motion-qc 17 Punkte:** In den Stichproben nicht sicher bewertbar. Bild-Hinweise: C01 Tiko läuft in 0,76 s durch (x1,38), wirkt aber natürlich (Gehschritt, kein Sprung); F02 (x1,35) wirkt ohne Auffälligkeit; M08 ist statisch (siehe 9). Die 17 Punkte (Arm-Pops C01, Axel M07, Mayor K01 1,2 s eingefroren) bitte in einem Bewegungsvergleich Bild für Bild prüfen, ich habe sie nicht bestätigt oder widerlegt.

## Erste Antworten auf die Fragen
- **Schlüsselaktionen zu den Wörtern:** gut bei E02/E03 (Menge zu "packed"), F01 (Sturz auf "tripped", 10,5 s), M04 (Hund legt sich auf "passed the dog", ca. 37,0 s), M05 (Zunge zurück auf "wasn't laughing", 38,3 s), M03 ($1 auf "dollar", 34,0 s), R02 (Fenster auf "blue window", 18,5 s), R05 (Uhr 00:00 auf "midnight", 22,5 s), Lv.65 bei 44,5 s knapp vor Satzende (44,89 s). Nicht stimmig: F02 "brought it back" (MUSS 2), C01/C02 "saved me a seat", M03 "spoon-feeding", M01 "sit-ups and a run".
- **Tempoänderung:** C01 und F02 wirken nicht unnatürlich; M08 wirkt statisch (SOLLTE 9).
- **Überdeckung M08 41,5-42,0 s:** bestätigt (MUSS 1).

FREIGABE: NEIN
