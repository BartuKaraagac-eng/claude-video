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
