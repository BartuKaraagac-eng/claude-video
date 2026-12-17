# QC EP006, Nachprüfung Film-Look (13.12.2026)

Geprüft: nur die drei Vergleichsbögen `out/qc_film/a.jpg`, `b.jpg`, `c.jpg` (Standbilder, Entwurfsauflösung, 21 Shot-Zeitpunkte, jeweils ohne/mit Look). Blocking und Timing laut Auftrag unverändert gegenüber V7b (`6_qc_v7b_JA.md`, dort FREIGABE: JA) und nicht neu geprüft. NICHT geprüft: Bewegung (Flimmern von Staub/Korn/Strahlen über Zeit), echte Render-Auflösung, Kompression auf dem Handy, Zimmer-Strahlstärke 0,42 (a.jpg zeigt noch 0,50), alle Shots, die nicht auf den Bögen sind.

| Bereich | Urteil | Begründung |
|---|---|---|
| R Regeln | ✔ (eingeschränkt) | Look ändert keine Regel-Inhalte (Hook, Text, Blocking). Badges, Fenster, Zahlen bleiben scharf und über dem Look. Ton/Text-Regeln hier nicht prüfbar. |
| H Erste 3 s | ✔ | E02 (1,0 s): Lv.? und Tiko bleiben lesbar, etwas dunkler, aber Aktion/Figur erkennbar. R01/R05: Gesicht und Lv.2 klar. |
| L Logik/Kontinuität | ✔ | Alle Level-Zahlen (Lv.2/5/27/28/40/50/52/65/80), Tage (2/3/5/7/12/18/24/30) und Requisiten identisch zur Variante ohne Look. Farbkorrektur pro Set wirkt konsistent (Zimmer warm, Schule bunt, Fantasy rot/violett). |
| K Kamera/Komposition | ✔ | Komposition unverändert. Strahlen und Dunst legen nichts Neues über Gesichter. Untertitelzone im Bild nicht sichtbar verschmutzt. |
| B Körpersprache/Hintergrund | ✔ | Unverändert. Schärfentiefe: Nebenfiguren (M07 grüner Junge, B01 Menge) leicht weicher, Tiko scharf, wirkt gewollt. Staub bringt etwas Bewegung (zeitlich nicht prüfbar). |
| X Kollisionen/Artefakte | ✔ | Keine neuen Überdeckungen oder Artefakte sichtbar. M05 behoben: Lv.28 (870, 530) sitzt unter dem Kalender und neben Lv.27, bei 0,1 s und 0,3 s komplett frei. K02 behoben: "NOW: 0_" frei, LEVEL-CONTROL und CONFIRM sauber getrennt. |
| S Stumm verständlich | ✔ | Alle Story-Details (Anomaly TIKO 1->65, 65 -> 0, Push-ups 41/100, SPLASH, Lv.-Sprünge) bleiben lesbar. |

## Mängel

### MUSS
Keine.

### SOLLTE
1. **E02 (1,0 s), F02 (1,2 s):** Mit Look sind Tiko (E02, unten rechts, klein) und der Wolf/Schatten (F02) dunkler und kontrastärmer. Wolfsaugen noch sichtbar, aber auf dem Handy bei Helligkeit niedrig knapp. Vorschlag: Hook-Shots (E02, F02, E04) Tiefen-Dunst/Vignette ca. 15 % reduzieren oder Tiko minimal aufhellen.
2. **M05 (0,1 / 0,3 s), M04, M06:** Lichtstrahlen laufen diagonal über die helle Wand hinter Lv.27/Kalender. Lesbar, aber der Kontrast der Badges sinkt etwas. Mit final 0,42 vermutlich ok; im Vorschaubogen der Zimmer-Shots mit 0,42 gegenprüfen.
3. **M08 (3,0 s), M06:** Violett/rosa Tönung der Schule (Farbsaum, Set-Korrektur) wirkt weich, Gesichter minimal weniger knackig. Vorschlag: Halation in Gesichtsnähe leicht senken, falls im Vollbild milchig.
4. **Filmkorn/Staub (alle Shots):** Auf Standbildern unkritisch, bewegt unprüfbar. Vorschlag: Beim vollen Render erst 1–2 Shots (z. B. M05, K02) als Bewegtbild ansehen, ob Korn/Staub flimmert oder Komprimierung ruckelt, bevor alles gerendert wird.

FREIGABE: JA


## Nachfreigabe Film-Look (Bewegtbild)

Geprüft: mv.jpg (F02 oben, M03 unten, neu vs. v7b), cons_F02.jpg, cons_M03.jpg (Frames 40–42, 2x). Die MP4s selbst habe ich nicht zerlegt, und ich habe nur diese Stichproben gesehen, keine Vollsequenz.

- (a) Flackern: Auf den drei Folgeframes bleiben Staubpunkte, Lichtstrahlen und Dunst ruhig. Nur das Korn ändert sich von Frame zu Frame, fein und gleichmäßig, ohne Pumpen oder Blinken. Der Messwert 2.9–3.1 (max 5.5) ist Korn, kein Flackern. Auf dem Handy wirkt das als Filmkorn und nicht störend. Ein Restrisiko ist die Kompression: Korn frisst Bitrate, und TikTok/Shorts können es zu Blockrauschen machen. Das ist nicht prüfbar, weil nur Roh-Shots vorliegen.
- (b) Hook-Shots: F02 ist lesbar. Tiko und das Buch sind klar, der Himmel ist hell orange, und der Wolf mit den roten Augen hebt sich ab. Die untere Bildhälfte ist fast schwarz, was die Untertitelzone sauber hält, aber viel leere Dunkelheit ergibt. Ich sehe den Dunst nicht mehr als Schleier. Die Hook-Shots sind hell genug. Ein direkter Helligkeitsvergleich zum Stand vor der Änderung liegt nicht vor.
- (c) Neue Probleme: keine harten.
  - Das Lv.-Badge am Wolf (F02, Mitte und Ende) ist klein und im Handy-Format kaum lesbar. Im vierten Frame sitzt es auf dunklem Rauch. Das war schon vorher so und kommt nicht vom Look.
  - M03: Der DAY-5-Kalender überdeckt Tikos Körper und die Hand, und Lv.27 sitzt am Kalenderrand. Das ist identisch in der v7b-Fassung, also kein Problem des Looks. Das Gesicht (weinend) bleibt frei und erkennbar.
  - Tiko ist in beiden Shots scharf, die Unschärfe trifft nur den Rand. Ausgefressene Lichter sehe ich nicht. Die weißen Flächen (Bild, Bett) behalten Zeichnung.

MUSS: keine.

SOLLTE:
1. Korn leicht senken (um etwa 20–30 %) oder nach dem Encode am Handy prüfen, ob Blockrauschen entsteht.
2. F02: Das Lv.-Badge am Wolf größer oder heller machen und nicht auf dunklen Rauch setzen.
3. F02: Die untere Hälfte ist sehr dunkel. Etwas Bodenlicht oder Kamera näher an Tiko, falls Zeit bleibt.
4. M03: Kalender weiter von Tikos Körper wegsetzen (alt, nicht neu).

Nachtrag: Korn −25 % umgesetzt (nur grain-Werte), Urteil unverändert.

FREIGABE: JA
