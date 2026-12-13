# EP006 Schattenland – Inszenierung V3 (12.12.2026)

## Warum Tiko trotz motion.py V12 mechanisch wirkte (technische Ursache)

Das Bewegungssystem (Federn, Kopplung Arm→Oberkörper→Kopf, Atmung, Blicke) war nicht der Fehler. Die Shots haben es umgangen:

1. **Ganze Armposen als Schlüssel.** Die Shots gaben komplette Arm-Zielposen vor (ra 150, rbend 104 …). Das System kann nur von Pose zu Pose federn.
   Große Arm-Ziele sieht man deshalb als „Pose → Pose“. Ausdruck lag in den Armen statt in Kopf, Augen und Gewicht.
2. **Arme blockieren Blicke.** `life()` schaltet Blicke ab, solange sich die Arme bewegen (`busy`).
   Jede große Armgeste ließ deshalb Kopf und Augen einfrieren.
3. **Überschreiben nach dem Sampling.** Die Shots setzten danach `p["look"] = …` und `p["lean"] += ss(…)`.
   - Die Augen hatten damit keinen Vorlauf und keine Sakkaden.
   - Neigungen liefen als Smoothstep-Rampen ohne Feder. Genau diese Rampen hatte die V12-Diagnose entfernt.
4. **E05 ohne Act.** `stand(t, None)` hatte weder Act noch Atmung. Die Arme wurden per `lerp` bewegt, und in einem Frame wurde auf die Sprintpose umgeschaltet.
5. **Schlüssel bei t=0.** Jeder Shot startete bei t=0 aus der Ruhepose. Die Feder sprang dadurch im ersten Frame (Kopfzucken bei 0,03 s).

## Korrektur (nur Episode, gesperrte Figuren-Dateien unberührt)

- Schlüssel auf Kopf (hy, hpitch, hroll), Rumpf (twist, body_lean, body_roll) und Gewicht. Die Arme bleiben nahe der Ruhepose und folgen nur.
- Augen über `gaze()`: Sakkade 60 ms, 80 ms vor dem Kopf. Sie addieren sich zur Atmung, statt sie zu ersetzen. Zufallsblicke sind aus (`glances=False`), weil der Blick inszeniert ist.
- Landung, Ducken, Schlucken und Schritt laufen über eine gedämpfte Feder (`spring()`), nicht über Rampen.
- Erster Schlüssel bei t=−0,5 s: Jeder Shot beginnt eingeschwungen.
- Sprint: Act mit „Blick zurück → los“. Danach wird über 0,45 s in die Sprintpose überblendet. Die Drehung um 180° entfällt, weil Tiko am Ende von E04 schon zur Kamera steht.

## Kamera und Wesen

- Rückenansicht: vorher etwa 4,8 s (E02 und E03), jetzt etwa 1 s am Anfang von E02. E03 ist ein Schulterblick mit Handlung und endet mit Tikos Gesicht.
- Blickführung:
  - E01 schwenkt mit Tikos Blick nach oben, E02 folgt dem Drachen ins Tal.
  - E03 zeigt, was aus dem Tal hochkommt.
  - Cut auf Tikos Wegdrehen zu E04 (Großaufnahme bei 7,1–8,1 s, beibehalten).
  - E05 ist die Flucht.
- E03: drei Wesen mit eigener Handlung.
  - Der Brocken zieht sich über die Kante und hebt den Kopf.
  - Der Lauerer reckt den Hals.
  - Der Kobold springt auf die Kante.
  - Die Augen öffnen sich erst, wenn der jeweilige Kopf hochkommt.
- Konturlicht: `r3d2.Light.edge` (optional, Standard aus). Fresnel-Kante violett, Stärke 1,3, nur für die Besitzer „mon“ und „giant“.

## Referenzabgleich H (alle 15 Bögen, ANALYSE 5)

| Punkt | Stand |
|---|---|
| 6 Gefühl über das Gesicht, Arme ruhig, Augen spielen | ✔ Arme ruhig, Großaufnahme E04, Augen führen |
| 7 Kamera fliegt, Untersicht auf Monster | ✔ Kranflug E02; ✘ E03 blickt auf die Wesen hinab, Untersicht fehlt noch |
| 9 Körpersprache zurückhaltend, die Welt bewegt sich | ✔ |
| 1 und 3 Welt voll, Licht erzählt | ✔ unverändert (vom Nutzer freigegeben) |
| 4 und 8 Untertitel und Ende | – noch kein Ton, folgt in der Episode |

## Bekannt offen

- Der Sprintstart bei 0,53 s in E05 zuckt noch leicht: Die Beine schalten von Stand auf Sprint um. Die alte Fassung hatte das stärker (Arm 57 °/f² statt jetzt 12).
- Kopf in E05 laut motion-qc: 5,1 °/f². Die Grenze liegt knapp darunter.

# V4 (12.12.2026, Nutzerliste nach V3)

- **Hook 0–2 s ohne Vorwissen:** Ein violetter Riss im Himmel, aus dem Tiko fällt und der sich schließt. Sein Abzeichen flackert
  1 → 0 → 7 → 99 … und bleibt bei „?“ stehen. Man sieht damit sofort: Diese Figur hat eine Stufe, und die ist gerade kaputt.
- **7–11 s als eine Einstellung:** E04 und E05 sind zusammengelegt, sodass die Spannung ohne Schnitt steigt.
  - Die Großaufnahme bleibt bei 7,1–8,1 s.
  - Hinter Tiko steigen unscharf die Augen eines Brockens auf.
  - Er schaut zurück und rennt los.
  - Die Kamera fährt vor ihm zurück und wird weiter, die Kletterer erscheinen, Tiko holt auf.
- **Gewicht und Kopf:** `pelvis_x`-Verlagerungen in allen Shots, Kopfneigung beim Drachen, zweiter Blick nach oben am Ende von E01. Die Arme sind unverändert.
- **Wesen mit eigenem Muster und eigener Reaktion:**
  - E03: Der Brocken zieht sich in zwei Zügen hoch und beugt sich vor, als Tiko zurückweicht. Der Lauerer steigt langsam auf, legt den Kopf schief und richtet sich ruckartig auf, als Tiko sich wegdreht. Der Kobold springt und hüpft Tiko hinterher.
  - E04: Der Brocken zieht sich in Rucken hoch, der Kobold krabbelt zappelig, der Lauerer gleitet. Alle Köpfe folgen dem rennenden Tiko.
  - E02: Die Menge im Tal dreht sich am Ende zur Kante. In E03 bleibt sie sichtbar, vorher fehlte sie dort (Kontinuitätsfehler, behoben).
- **Konturlicht:** auch für Tiko, schwächer (0,6 statt 1,3), über eine Liste je Figurengruppe in `r3d2.Light.edge`.
- **Kontinuität:** Startpunkt des Sprints = Endpunkt des Schritts (z = TZ + 1,7). Der Weg führt an allen Kristallen vorbei.
  motion-qc: Kopf ok in allen Shots. Der Armruck bei 3,27 s im Sprintzyklus ist unverändert aus der EP005-Sprintanimation.
