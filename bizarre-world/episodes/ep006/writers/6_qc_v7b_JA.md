# EP006 Teil 2 "The Weakest Human" - Bild-QC, Nachprüfung Entwurf V7b (13.12.2026)

Gesehen: alle 10 QC-Bögen (`out/qc/1..10`, frisch). `python3 playbook/vo_luecken.py episodes/ep006` gelaufen (nur Messung: 56,43 s, Sprechanteil 86 %, 4,14 W/s, 2 Pausen über 0,6 s).
NICHT geprüft: Ton, Aussprache, SFX-/Musik-Sync (G7), Bewegung zwischen den 0,5-s-Stichproben (Zucken, Pops). Bewertung stützt sich auf Stichproben alle 0,5 s (erste 3 s alle 0,25 s), keine Einzelbilder aus dem MP4.
Vorgänger: `6_qc_v7a_NEIN.md` (6 MUSS).

## Prüfung der korrigierten MUSS-Punkte

| Nr. | Stelle | Ergebnis |
|---|---|---|
| 1 M08 | 41,5-42,5 s | ✔ Bei 41,5 s kleiner Kalender, kein Abzeichen; bei 42,0 s große DAY-30-Karte über dem Kopf, Abzeichen noch nicht da; ab 42,5 s Lv.52 neben kleinem Kalender, nichts überdeckt Gesicht. |
| 2 F02 | 12,0-14,5 s | ✔ Seitenansicht, Tikos Gesicht frei, dunkle Mütze bei 12,5-13,5 s im Maul des Imps erkennbar, bei 14,0 s landet sie auf Tikos Kopf. (Bei 13,5 s liegt die Mütze kurz vor Tikos Gesicht: gewollter Übergabemoment, SOLLTE 4.) |
| 3 M05 | 37,5-38,5 s | ✔ Lv.28 liegt nicht mehr über dem Mund, Mund frei (Zunge sichtbar). Neu: Kalender überlappt Lv.28 (SOLLTE 1). |
| 4 M01 | 27,0-29,0 s | ✔ Kopf ganz im Bild, Kamera weiter weg, Badge frei. Kleinigkeit: FLOP überdeckt bei 29,0 s das Lv.2-Abzeichen (SOLLTE 5). |
| 5 M06/M07 | 39,0-41,0 s | ✔ im Kern: Kalender klein in der Ecke, Kochgesicht frei bei 39,0 s, Brillenkind nicht mehr zwischen Tiko und Axel, Badges von Nachbarn blenden aus. Reste siehe SOLLTE 2 und 3. |
| 6 Sprechanteil | gesamt | als dokumentierte Produzenten-Ausnahme gewertet (PROGRESS.md 13.12.). Messung: 86 %, 4,14 W/s, 6 Pausen ≥ 0,3 s, nur 2 über 0,6 s (44,89-45,57 s = 0,67 s; Ende 1,55 s), also im erlaubten Rahmen "1-2 bewusste Stellen". |

## Bereiche

| Bereich | Urteil | Begründung |
|---|---|---|
| R Regeln | ✔ mit Ausnahme | B1/B2/B5 ✔ (0,0 s Aktion, Totale 2,75 s). C2/I1 86 % und C7/I2 4,14 W/s bleiben unter Ziel: dokumentierte Produzenten-Ausnahme. E1 ✔ (viele kurze Shots, kein Standbild über 4 s; M08 ca. 3,7 s). E2 ✔ überwiegend (F02 "brought it back" jetzt gezeigt). E3 ✔ (Gesichter bei Gefühl: R05, M05, K03). E4 ✔ (Totalen E02/E03, F-Shots, B01, K01). G1 ✔ bis auf offenen Punkt Mütze (SOLLTE 6). G2 ✔ (keine UI mehr über Gesichtern; Restüberlappungen SOLLTE 1-3). G3 ✘ knapp (M08, R02/R03 steif, SOLLTE 7). G4 ✔. G5 ✔ (Hauptfigur nirgends angeschnitten; einmal Mützenkrempe am Rand SOLLTE 3). G6 ✔. G7 nicht prüfbar. G8 ✔ überwiegend (Fenster ≥ 44 px, nur CONFIRM bei 54,5 s mit Überlappung, SOLLTE 2). |
| H Erste 3 s | ✔ | 0,0 s: Tiko in der Luft, Lv.1 groß, 0,5 s Lv.0, dann Lv.?, Totale bei 2,75 s. Zahl und Figur auf dem Handy lesbar. Vorbehalt unverändert: "vanish" nur über Lv.?. |
| L Logik/Kontinuität | ✔ | Level-Folge 1, 2, 5, 13, 28 (Tiko) / 27 (Schwester), 40, 52, 65, Axel 50 stimmig. F02 zeigt jetzt die Mütze. Offen: Mütze liegt bei 16,5 s als Kuppel am Boden, obwohl Tiko sie bei 15-16 s trägt (SOLLTE 6). |
| K Kamera/Komposition | ✔ | M01 und M03 nicht mehr angeschnitten, Untertitelzone (unteres Drittel) frei bis auf Fenster in K02/E-Shots. Kleinigkeiten: Brillenkind am rechten Rand (M07), Tikos Krempe bei 40,5 s am linken Rand. |
| B Körpersprache/Hintergrund | ✘ (SOLLTE) | M08 (42-45 s) Tiko steht mit hängenden Armen, R02/R03 nur Gesicht; Hintergrund in B01 und F-Shots lebt. Nicht blockierend, aber offen. |
| X Kollisionen | ✔ | Kein Figur-in-Figur mehr sichtbar in M06/M07 (Axels Hand berührt Tikos Ärmel bei 40,5 s, wirkt wie gewollter Stups). UI-Überlappungen siehe SOLLTE 1, 2, 5. |
| S Stumm verständlich | ✔ | Level-Zahlen, Kalender, ANOMALY und 65 -> 0 erzählen die Geschichte. Schwach wie zuvor: "Axel ate alone". |

## Mängel

### MUSS
Keine offen.

### SOLLTE
1. **M05, 37,5-38,0 s:** Kalender "12" überlappt oben das Lv.28-Abzeichen (Zahl noch lesbar, aber angeschnitten). Vorschlag: Kalender in dieser Phase 10-15 % nach rechts oder Lv.28 etwas tiefer setzen.
2. **K02, 54,5 s:** CONFIRM-Fenster liegt jetzt über der Zeile "NOW: 0_" des LEVEL-CONTROL-Fensters (Text halb verdeckt). Vorschlag: CONFIRM weiter nach unten rechts versetzen oder das erste Fenster nach oben schieben, ohne in die Untertitelzone zu rutschen.
3. **M07, 40,0-41,0 s:** Brillenkind (rechts) am Bildrand abgeschnitten, Tikos Mützenkrempe bei 40,5 s am linken Rand. Vorschlag: Kamera 5 % weiter weg oder Gruppe leicht nach innen.
4. **F02, 13,5 s:** Mütze liegt kurz vor Tikos Gesicht (Übergabe). Vorschlag: Mütze bei "back" etwas tiefer/seitlich halten.
5. **M01, 29,0 s:** FLOP-Text deckt Lv.2-Abzeichen. Vorschlag: FLOP 20 px nach links/unten.
6. **Mütze (G1):** Kuppel liegt bei 16,5 s am Boden, Tiko trägt Mütze bei 15-16 s und später in R01; erklären (Lv.0 = zweites Objekt) oder weglassen.
7. **Körpersprache:** M08 (42-45 s) Arme hängen, "proud, big" ohne Geste; R02/R03 ohne Arme. Vorschlag: Brust raus, Fäuste hüftwärts, kleiner Kopfwurf.
8. Weitere offene SOLLTE aus V7a (Drachenschatten/"vanish" in E01, "Axel ate alone" ohne Essen, B01 Mayor klein, ANOMALY-Schrift bei 51 s klein) bleiben dem Produzenten vorgelegt.

FREIGABE: JA
