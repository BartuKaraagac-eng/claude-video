# Render-Benchmarks – Bizarre World

Gemessen im Cloud-Container: 4 Kerne (Intel Xeon @ 2,10 GHz), 15 GB RAM, kein GPU. Alle Zeiten Wandzeit mit
`bw.py <ep> render … --procs 4`. Nur gemessene Werte, keine Schätzungen (Schätzungen sind als solche markiert).

## Übersicht

| Folge | Modus | Frames | Dauer | s pro Frame (Wand) | Bemerkung |
|---|---|---|---|---|---|
| EP006 | voll (1080×1920) | 1693 | ca. 1 h 40 min | ca. 3,5 | Film-Look, r3d2 V10/V11 |
| EP007 | Entwurf 0,5 (3D in 540×960, Overlays scharf) | 2863 (alle 44 Shots) | siehe Tabelle unten | 1,0–3,0 | Massenszenen am langsamsten |
| EP007 | voll (1080×1920) | 2863 (44 Shots) | 2 h 27 min 41 s (14.12. 07:59–10:26 UTC) | 3,1 im Schnitt (1,8–6,1) | Faktor Voll/Entwurf 1,87 |

## EP007 – Entwurf 0,5 pro Shot (render.py V6, Blöcke à 6 Frames)

| Shot | Frames | Sekunden | s/Frame | | Shot | Frames | Sekunden | s/Frame |
|---|---|---|---|---|---|---|---|---|
| H01 | 76 | 116 | 1,5 | | O03 | 48 | 70 | 1,5 |
| H02 | 79 | 115 | 1,5 | | O04 | 66 | 89 | 1,3 |
| H03 | 75 | 104 | 1,4 | | O05 | 47 | 64 | 1,4 |
| H04 | 96 | 128 | 1,3 | | O06 | 40 | 4 | 0,1 (Erinnerung: fertiges Material) |
| R01 | 36 | 65 | 1,8 | | O07 | 47 | 6 | 0,1 (Erinnerung) |
| R02 | 42 | 74 | 1,8 | | D01 | 59 | 89 | 1,5 |
| A01 | 50 | 106 | 2,1 | | D02 | 53 | 74 | 1,4 |
| A02 | 45 | 92 | 2,0 | | D03 | 48 | 62 | 1,3 |
| V01 | 105 | 186 | 1,8 | | X01 | 22 | 29 | 1,3 |
| V02 | 133 | 227 | 1,7 | | X02 | 51 | 83 | 1,6 |
| V03 | 59 | 85 | 1,4 | | X03 | 71 | 118 | 1,7 |
| V04 | 79 | 145 | 1,8 | | X04 | 66 | 100 | 1,5 |
| P01 | 88 | 100 | 1,1 | | X05 | 49 | 114 | 2,3 |
| P02 | 45 | 52 | 1,2 | | X06 | 61 | 147 | 2,4 |
| P03 | 60 | 78 | 1,3 | | M01 | 87 | 239 | 2,7 |
| P04 | 84 | 150 | 1,8 | | M02 | 67 | 193 | 2,9 |
| O01 | 56 | 88 | 1,6 | | M03 | 52 | 152 | 2,9 |
| O02 | 85 | 117 | 1,4 | | M04 | 70 | 190 | 2,7 |
| | | | | | M05 | 52 | 129 | 2,5 |

| M06 | 43 | 101 | 2,3 | | Z03 | 85 | 157 | 1,8 |
| M07 | 40 | 102 | 2,6 | | Z04 | 83 | 99 | 1,2 |
| Z01 | 86 | 418 | 4,9 (Wiedersehen: viele Familien + Verwandlung) | | Z05 | 104 | 535 | 5,1 (Schluss-Totale, ganze Stadt) |
| Z02 | 73 | 137 | 1,9 | | | | | |

**Entwurf 3 (nach den Korrekturen, 14.12. 06:09–06:29 UTC):** H04 120 s, R02 49, V01 120, V02 165, D01 75, O01 70, O02 92,
O03 56, X04 76, X05 77, X06 106, M04 131, M06 74, M07 83 s. Die Platz-Shots sind 25–35 % schneller als in Entwurf 2
(X05 114 → 77 s, M04 190 → 131 s). Vermutete Gründe, nicht einzeln gemessen: weniger Wesen im Bild (Sichtlinien-Test lässt
  sie ganz weg) und während Entwurf 2 liefen nebenher Prüfbögen.

**Entwurf 4 (14.12.):** V02 163 s, M06 78, Z02 117 s. **Entwurf 5 (warmes Ende):** Z01 324 s, Z02 120, Z03 139, Z05 435 s.
Z01 und Z05 sind gegenüber Entwurf 2 rund 20 % schneller (418 → 324, 535 → 435). Grund nicht gemessen. Möglich: die violetten
Laternen-Kugeln fallen als Requisiten weg (`lamp_violet` 0, die Zahl der Punktlichter bleibt gleich) und kein paralleler Prüfbogen.

**Entwurf 6 (nach bw-qc Runde 1, 14.12.):** A01 75 s, D02 66, O07 6 (nur Video-Einblendung aus EP006), P04 120, X06 109,
Z04 94, H03 68, V02 164 s. X06 danach noch einmal 110 s (Arm-Endpose, siehe PROGRESS).
Z04 danach noch zweimal: 99 s (Kamera unter der Decke) und 80 s (ohne Tank-Licht, nach bw-qc Runde 2).

## EP007 – voller Render pro Shot (14.12., `render all --procs 4`, render.py V6)

Gemessen aus dem Render-Log. Spalte „Faktor“ = Voll geteilt durch die letzte Entwurfszeit desselben Shots. Die Entwurfszeiten
stammen aus verschiedenen Läufen (teils mit parallelen Prüfbögen), der Faktor ist deshalb nur ein Anhaltspunkt.

| Shot | Frames | s | s/Frame | Faktor | | Shot | Frames | s | s/Frame | Faktor |
|---|---|---|---|---|---|---|---|---|---|---|
| H01 | 76 | 204 | 2,7 | 1,76 | | O04 | 66 | 210 | 3,2 | 2,36 |
| H02 | 79 | 183 | 2,3 | 1,59 | | O05 | 47 | 145 | 3,1 | 2,27 |
| H03 | 75 | 141 | 1,9 | 2,07 | | O06 | 40 | 4 | 0,1 | – (Erinnerung) |
| H04 | 96 | 218 | 2,3 | 1,82 | | O07 | 47 | 5 | 0,1 | – (Erinnerung) |
| R01 | 36 | 92 | 2,6 | 1,42 | | D01 | 59 | 196 | 3,3 | 2,61 |
| R02 | 42 | 107 | 2,5 | 2,18 | | D02 | 53 | 146 | 2,8 | 2,21 |
| A01 | 50 | 149 | 3,0 | 1,99 | | D03 | 48 | 137 | 2,9 | 2,21 |
| A02 | 45 | 131 | 2,9 | 1,42 | | X01 | 22 | 60 | 2,7 | 2,07 |
| V01 | 105 | 349 | 3,3 | 2,91 | | X02 | 51 | 147 | 2,9 | 1,77 |
| V02 | 133 | 411 | 3,1 | 2,51 | | X03 | 71 | 164 | 2,3 | 1,39 |
| V03 | 59 | 122 | 2,1 | 1,44 | | X04 | 66 | 117 | 1,8 | 1,54 |
| V04 | 79 | 280 | 3,5 | 1,93 | | X05 | 49 | 132 | 2,7 | 1,71 |
| P01 | 88 | 267 | 3,0 | 2,67 | | X06 | 61 | 212 | 3,5 | 1,93 |
| P02 | 45 | 96 | 2,1 | 1,85 | | M01 | 87 | 305 | 3,5 | 1,28 |
| P03 | 60 | 191 | 3,2 | 2,45 | | M02 | 67 | 249 | 3,7 | 1,29 |
| P04 | 84 | 306 | 3,6 | 2,55 | | M03 | 52 | 207 | 4,0 | 1,36 |
| O01 | 56 | 194 | 3,5 | 2,77 | | M04 | 70 | 249 | 3,6 | 1,90 |
| O02 | 85 | 249 | 2,9 | 2,71 | | M05 | 52 | 190 | 3,7 | 1,47 |
| O03 | 48 | 149 | 3,1 | 2,66 | | M06 | 43 | 146 | 3,4 | 1,87 |
| | | | | | | M07 | 40 | 152 | 3,8 | 1,83 |
| Z01 | 86 | 487 | 5,7 | 1,50 | | Z04 | 83 | 194 | 2,3 | 2,42 |
| Z02 | 73 | 240 | 3,3 | 2,05 | | Z05 | 104 | 633 | 6,1 | 1,46 |
| Z03 | 85 | 285 | 3,4 | 2,05 | | | | | | |

Summe der Shot-Zeiten 8851 s, Wandzeit 8861 s (die Shots laufen nacheinander, je Shot 4 Prozesse). Danach `post` (Ton, Mix,
Untertitel, 4 Fassungen) 4 min 12 s.

## Erkenntnisse
- **Massenszenen kosten das Doppelte:** Platz-Shots mit 40–50 Schattenwesen (M01–M05) brauchen 2,5–2,9 s/Frame im Entwurf,
  Innenräume 1,1–1,8 s. Haupttreiber ist die Zahl der Körper (jedes Wesen 30–60 Grundkörper) und die Punktlichter.
- **Blöcke à 6 Frames (render.py V6)** verteilen die Last besser als ein Teil pro Prozess; ein Neustart des Containers verliert
  höchstens die laufenden Blöcke.
- **Code-Änderungen während eines Renders** wirken erst beim nächsten Start (Module sind geladen). Die Signatur der Blöcke
  enthält alle `.py` der Folge und der Engine: alte Blöcke werden nie mit neuem Code gemischt.
- **Voller Render EP007 gemessen:** 2 h 28 min für 2863 Frames, Faktor Voll/Entwurf 1,87. Die Schätzung vorher (3–4,5 h,
  Faktor 2,0–2,5 aus EP006) war zu hoch. Massenszenen (M01–M03, Z01, Z05) haben einen kleineren Faktor (1,3–1,5) als viele Innenräume
  (V01, O01–O03, D01: 2,6–2,9). Vermutung, nicht einzeln gemessen: Bei Massenszenen kostet die Zahl der Körper, die von der
  Auflösung kaum abhängt, bei Innenräumen eher die Pixel.
- **Faustregel für künftige Folgen:** voller Render ≈ 1,9 × Entwurf 0,5, im Schnitt 3,1 s pro Frame mit 4 Prozessen.
