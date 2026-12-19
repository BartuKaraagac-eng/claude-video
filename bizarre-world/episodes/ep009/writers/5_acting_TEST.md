# EP009 H3N: Acting-Plan mit System 3 (TEST, Studio-Probe 18.12.2026)

Stand: nur ein Plan, nichts umgesetzt, nichts gerendert. Grundlage sind `hk9n.py` (H3N, 6,90 s) und `engine/acting.py` (MOVES, PROFILE, perform).
Zeiten sind absolute Shot-Zeiten. In `perform` wird jede Move-Dauer durch das Profil-`tempo` geteilt
(tiko 1,15 -> x0,87; bill 0,75 -> x1,33; passer 0,9 -> x1,11). Die Spitzenzeiten unten sind schon damit umgerechnet.
Amplitude = `amp` x Intensität x Profil-`size`.

## Rahmen

- **Intensität:** Shot `intensity=1.1`; `tiko` 1.0 (Ende ehrlich, nicht als Comedy); `bill` 1.4 (Karikatur); `passer` 0.8.
- **Bill hält das Gebläse** (`hold_r` und `lock_l`), deshalb überspringt `perform` alle Arm-Kanäle. Bei `belly_laugh` und `proud` wirken nur Hüfte, Torso und Kopf. Das ist gewollt, die Hände bleiben am Gebläse.
- **Tikos Arme sind gekeyt** (shield, peek, hope in `tiko_pose`). Moves addieren Offsets darauf. Deshalb keine Arm-Moves in A/B, nur `startle` mit kleinem `amp` (Gefahr: Hände an der Mütze, siehe Risiken).
- **life2-Events, die Acting ersetzt, fallen weg**, sonst wirken sie doppelt: `laugh` (bill), `startle` (tiko, bill), `slump` (tiko), `notice` (passer).
  Es bleibt nur `flinch` für tiko bei TB-0,05. `calm` für tiko ab T_SLUMP+0,35 bleibt.
- **Gesichter:** Die `faces` in `acting` ersetzen die Listen in `stand()` und `simple()`. Jeder Wechsel bekommt 0,25 bis 0,6 s, große Wechsel bekommen einen Blink, kein harter Schnitt.

## Einstellung A (0,00-2,30): Medium auf Tiko im Geldsturm, Signature M bei 0,50

- **Tiko: Absicht.** „Ich will nicht getroffen werden, aber ich muss sehen, was da passiert.“ Er hat Angst und ist verwirrt.
  - `0.20 weight(to=-1, amp=0.8)`: Das Gewicht geht vom Gebläse weg, die Füße bleiben stehen.
  - `0.55 startle(amp=0.35)`: Kleiner Zusammenzucker auf dem Signature-Schlag „ドン!“. Spitze bei ca. 0,72. Die Arme bleiben im Schild und bekommen nur ca. +3° ra und +9° bend.
  - **Gesicht:** `(0.0, ("scared",0.7))`, dann `(0.55, "scared", 0.25)` (die Angst wird auf dem Schlag stärker).
- **Bill (meist im Off):** `0.40 weight(to=+1, amp=0.6)`, ein breiter Stand. **Gesicht:** `(0.0, "smug")`.
- **Passant: Absicht.** „Hä? ... Moment, regnet es da GELD?“
  - `0.75 double_take(amp=0.7)`: Er schaut kurz hin, weg und schnappt bei ca. 1,84 zurück. Das ist noch in A, sein $40-Schild ist dann zu sehen.
  - **Gesicht:** `(0.0,"neutral")`, dann `(1.80, ("shock",0.7), 0.3)`.
  - Ersetzt das life2-Event `notice` bei 1,4.

## Einstellung B (2,30-3,55): Reveal über Tikos Schulter auf den Milliardär

- **Bill: Absicht.** „Seht alle her, was ich mir leisten kann.“ Er genießt es.
  - `2.45 proud(amp=0.8)`: Brust raus, Kinn hoch, Kopf geneigt. Die Spitze liegt bei ca. 2,80, mitten im Kameraschwenk.
  - **Gesicht:** `(2.30, "smug")`, dann `(3.20, ("grin",0.5), 0.4)`. Das Grinsen kündigt das Lachen an (Anticipation).
- **Tiko (von hinten):** `2.55 weight(to=-1, amp=0.5)`, er weicht dem Strahl weiter aus. Dazu kommt der life2-`flinch` bei 2,25 (bleibt).

## Einstellung C (3,55-4,72): Zweier-Einstellung, $10,000 / $100,000 / $1,000,000 (3,70 / 4,00 / 4,22)

- **Bill: Absicht.** „Je mehr Nullen, desto lauter lache ich.“
  - `3.60 belly_laugh(amp=1.0)`: Das Einatmen dauert bis ca. 3,93. Der Kopf geht bei ca. 4,20 in den Nacken, genau auf „million“ (4,17) und den roten Pop (4,22). Danach kommen schwere Lach-Stöße bis ca. 5,1.
  - **Gesicht:** `(3.55, ("laugh",0.5), 0.3)`, dann `(4.05, "laugh", 0.25)`.
- **Tiko: Absicht.** „Ist das ... für mich?“ Er linst hinter dem Schild hervor (peek ist gekeyt).
  - `3.84 interest(amp=0.7)`: Der Kopf neigt sich und kommt vor. Das liegt 0,14 s nach dem ersten Pop und nicht synchron mit Bill.
  - **Gesicht:** `(3.55, ("shock",0.55), 0.4)`, dann `(4.30, ("shock",0.9), 0.3)`.
- **Passant: Absicht.** „Eine MILLION?!“
  - `4.50 startle(amp=0.45)`: Das ist 0,28 s nach dem Millionen-Pop, also zeitversetzt (react 0,36).
  - **Gesicht:** `(4.45, "shock", 0.3)`.

## Einstellung D (4,72-5,62): Punch-in auf Tikos Schild, es rollt, Schnapp auf $0 bei 5,30 („Mine“)

- **Tiko: Absicht.** „Vielleicht bin ich jetzt doch etwas wert!“ Darauf folgt der Absturz.
  - `4.82 proud(amp=0.45)`: Er geht hoffnungsvoll auf die Zehen, die Brust kommt raus. Die Spitze liegt bei ca. 5,05. Bewusst kein `take`: Die Arme würden im Punch-in durch Schild und Mütze fliegen.
  - `5.32 startle(amp=0.6)`: Der Reflex auf das Schnappen zu $0 kommt ohne Anticipation. Er ersetzt den life2-`startle`.
  - **Gesicht:** `(4.78, ("starstruck",0.6), 0.25)`, dann `(4.98, "starstruck", 0.3)`, dann `(5.36, ("shock",0.8), 0.3)` mit Blink.
- **Bill (im Off, schaut auf das Schild):** `5.62 startle(amp=0.5)`. Das ist 0,30 s nach Tiko (react 0,32), also nicht synchron. Ersetzt den life2-`startle`.
  - **Gesicht:** `(5.05, ("laugh",0.4), 0.4)` (das Lachen verebbt beim Stopp des Gebläses), dann `(5.45, ("shock",0.7), 0.4)`.

## Einstellung E (5,62-6,90): emotionaler Push-in, Tiko sackt zusammen und schaut auf den Geldhaufen

- **Tiko: Absicht.** „Natürlich. Null. Wie immer.“ Er resigniert still, es ist keine Pointe.
  - `5.72 slump(amp=0.9)`: Den Atem hält er bei ca. 5,81 bis 6,05 an (auf „still says“). Die Luft geht bis ca. 6,81 raus (auf „zero.“). Danach bleibt er so.
    - Startet bewusst früher als T_SLUMP=6,05, sonst ist der Slump bei 6,90 erst halb fertig.
    - Er geht aus dem Ausklang des `startle` hervor, ohne Pop, weil ein neuer Move vom aktuellen Kanalwert startet.
  - Optional `6.40 shake(amp=0.4)`: ein winziges „nein“. Nur nehmen, wenn das Bild es trägt, sonst weglassen (keine Bewegung ohne Absicht).
  - **Gesicht:** `(5.90, ("sad",0.4), 0.5)`, dann `(6.25, "sad", 0.6)`.
  - Ab ca. 6,8 gibt es einen bewussten Hold: Nur Atem, Augen und Blinks laufen. `calm` ab 6,40 bleibt.
- **Bill (wenn im Bild):** Er bleibt nach dem `startle` stehen und starrt. Das ist ein bewusster Hold, kein weiterer Move.

## Blickführung (life2.gaze_keys statt harter Lambda-Umschaltung)

```python
TAG = (TK_P[0] - 0.3, WY + 13.5, TK_P[1] + 0.5)          # Tikos eigenes Schild
PILE = (TK_P[0] - 2.0, WY + 0.2, TK_P[1] + 3.0)
look = {"tiko":   life2.gaze_keys([(0.0, NOZZLE), (2.40, bill_head(), 0.40),      # zum Mann, im Reveal sichtbar
                                   (4.70, TAG, 0.16),                            # Reflex: das Schild rollt
                                   (5.95, PILE, 0.55)]),                         # langsam nach unten, traurig
        "bill":   life2.gaze_keys([(0.0, tiko_head()), (4.84, (TK_P[0], WY + 12.0, TK_P[1]), 0.40)]),  # 0,14 s nach Tiko
        "passer": life2.gaze_keys([(0.0, None), (1.78, (TK_P[0], WY + 6.0, TK_P[1]), 0.16)])}         # mit dem Double-Take
```

## Zuhörer- und Gruppenreaktionen (Versatz, keine Synchronität)

| Auslöser | Tiko | Bill | Passant |
|---|---|---|---|
| Signature 0,55 | startle 0,55 | - | - |
| Geld-Erkenntnis | - | - | double_take 0,75 (Schnapp ca. 1,84) |
| Pops 3,70-4,22 | interest 3,84 | belly_laugh 3,60 (Spitze 4,20) | startle 4,50 |
| Schnapp $0 5,30 | startle 5,32 | startle 5,62 | (nicht im Bild) |
| „zero.“ | slump 5,72 | Hold | - |

Kein `listen_to`: Tiko ist Erzähler-VO, ohne Lippen im Bild und ohne `talk`.

## Prüfungen nach der Umsetzung (stehen noch aus)

- `acting.clearance_report(shot)` muss für alle Figuren ≥ −0,10 liefern. Kritisch sind Tiko bei 0,55 bis 0,9 (Schild plus startle) und bei 5,3 bis 5,6 (hope-Arme plus startle).
- `acting.hold_report(shot)`: Erwartet wird nur der Hold von Tiko am Ende (< 0,3 s im Bild) und Bill im Off ab ca. 6,3.
- Kontrollbilder (`bw.py ep009 sheet`) bei 0,6 / 1,85 / 2,8 / 4,2 / 5,1 / 5,4 / 6,5 / 6,85 ansehen. Hände dürfen nicht an Mütze oder Schild kommen, Gesichter müssen in D und E lesbar bleiben.
- A/B gegen das jetzige H3N mit gleicher Kamera (`compare2.sh`).

## Risiken und offene Punkte

1. Tikos Arme sind vom Shot gekeyt, die Acting-Ruhepose (`rest`) mischt sich ein (`p*0.35 + rest`). Dadurch kann der Schild in A schwächer werden.
   Ob man Tiko in A/B `lock_r` und `lock_l` setzt oder `profile` überschreibt, sieht man erst im Bild.
2. Bill ist laut `simple()` vermutlich nicht `planted`. `weight` nimmt dann den Zweig mit roll, rl und ll. Füße prüfen.
3. Der `belly_laugh` von Bill läuft bis ca. 5,1 und überlappt den Gebläse-Stopp bei 5,00. Das ist gewollt (er lacht noch, als es stoppt), muss aber im Bild geprüft werden.
