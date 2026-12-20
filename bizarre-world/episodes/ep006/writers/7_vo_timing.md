# EP006 Teil 2 – Sprechpausen-Analyse und VO-Timing V5 (13.12.2026)

Anlass: Nutzer-Feedback zum Entwurf V4: zu ruhig, die Handlung wird zu lange nur von der Animation getragen.
Neue Regeln dazu: `playbook/REGELN.md` Abschnitt I. Messwerkzeug: `python3 playbook/vo_luecken.py episodes/ep006`.

## 1. Befund Entwurf V4 (gemessen aus Wortzeiten und Schnittliste, nicht geschätzt)

Laufzeit 67,23 s · Sprechzeit 44,47 s · **Abdeckung 66 %** · 205 Wörter (183 W/min) · **Tempo 4,61 Wörter pro Sprechsekunde**
(Referenz 3,04). Summe aller Pausen ≥ 0,3 s: **21,3 s**.

| von s | bis s | Pause s | nach | vor | Shot | Bewertung |
|---|---|---|---|---|---|---|
| 1,92 | 2,60 | 0,68 | V01 | V02 | E01 | zu lang |
| 3,91 | 5,20 | 1,29 | V02 | V03 | E02 | **Loch** (Drache ohne Text) |
| 9,58 | 11,20 | 1,62 | V05 | V06 | E04 | **Loch** (Sprint ohne Text) |
| 12,38 | 15,65 | **3,27** | V06 | V07 | F02 | **größtes Loch** (Kobold bringt die Mütze) |
| 17,92 | 18,85 | 0,93 | V08 | V09a | F03 | zu lang |
| 21,32 | 23,45 | 2,13 | V09a | V09b | R02 | **Loch** (Fenster ohne Text) |
| 25,18 | 27,55 | 2,37 | V09c | V10a | R04 | **Loch** (Abendlauf ohne Text) |
| 28,45 | 28,85 | 0,40 | V10a | V10b | R05 | ok |
| 31,98 | 32,54 | 0,56 | V10c | V11a | M01 | ok |
| 35,95 | 36,53 | 0,58 | V11b | V11c | M02 | ok |
| 39,95 | 40,33 | 0,38 | V11c | V12a | M03 | ok |
| 44,87 | 46,53 | 1,66 | V12b | V13a | M06 | **Loch** (Tag 18 nur Musik) |
| 49,13 | 49,53 | 0,41 | V13a | V13b | M07 | ok |
| 50,56 | 51,53 | 0,97 | V13b | V14a | M08 | bewusst (Höhepunkt 65), etwas lang |
| 52,93 | 53,28 | 0,35 | V14a | V14b | C01 | ok |
| 54,50 | 54,93 | 0,43 | V14b | V14c | C02 | ok |
| 55,73 | 56,33 | 0,60 | V14c | V15a | C03 | grenzwertig |
| 57,87 | 58,22 | 0,31 | V15a | V15b | B01 | ok |
| 59,59 | 60,36 | 0,77 | V15b | V16a | B02 | zu lang |
| 65,68 | 67,23 | 1,55 | V17 | Ende | K03 | bewusst (Klick, Schwarz) |

**Ursachen:**
1. Die Platzhalterstimme war wie geplant auf x1,25 beschleunigt: 4,6 W/s. Dieselben Wörter brauchen dadurch nur 44 s statt etwa 62 s.
   Die Wortzahl war also nicht das Problem, sondern das Tempo. (EP005: 73 %, 4,1 W/s – dasselbe Muster.)
2. Die Shots gaben das Timing vor. Die Stimme wartete auf die Animation, besonders bei Kobold (F02), Fenster (R02), Abendlauf (R04) und Tag 18 (M06).
3. Ein Tag der Montage (Tag 18) hatte keine eigene Zeile.

**Was nötig war:**
- E02 und E04: Stimme durchlaufen lassen, Shots kürzer schneiden (E04 −1,6 s).
- F02: von 3,4 auf 2,2 s kürzen; der Satz „I said thanks. To a monster.“ liegt jetzt auf dem Kobold, nicht danach.
- R02–R05: „I was done being dead last.“ vorgezogen auf den Abendlauf (R04), danach erst Mitternacht. Damit hat jede Szene Text.
- M06 (Tag 18): neue Zeile „Day eighteen: forty. Adults started waving.“
- B02–K01: keine Wartezeit mehr zwischen Niesen und Kontrollraum.
- Bewusste Pausen bleiben nur nach „Sixty-five.“ (Höhepunkt, ca. 0,6 s) und vor dem Klick am Ende (Cliffhanger).

## 2. Skript V5 – Zeitleiste (Platzhalterstimme, Tempo 0,92, gemessen)

185 Wörter · Sprechzeit 61,83 s · Laufzeit 67,93 s · **Abdeckung 91 %** · **2,99 W/s** · check_script: 0 FAIL, 0 WARN.

| ID | Zeit s | Shot | Regie | Text |
|---|---|---|---|---|
| V01 | 0.00–2.57 | E01 | `[confident, matter-of-fact]` | In this town, hit level zero and you vanish. |
| V02 | 2.72–4.63 | E02 | `[deadpan]` | Nobody comes back to say where. |
| V03 | 4.79–6.25 | E03 | `[dry, a little scared]` | Well, it's here. And crowded. |
| V04 | 6.40–7.64 | E04 | `[tense, quick]` | But I wasn't zero. |
| V05 | 7.79–9.52 | E04 | `[tense, fast]` | Everyone else was. I ran. |
| V06 | 9.67–11.46 | F01 | `[out of breath, quick]` | I tripped. My cap went flying. |
| V07 | 11.61–13.37 | F02 | `[sincere, a little confused]` | I said thanks. To a monster. |
| V08 | 13.52–14.98 | F03 | `[urgent]` | Then the ground tore open. |
| V09a | 15.13–16.80 | R01 | `[lively, relieved]` | I woke up by my controller. |
| V09b | 16.95–18.73 | R02 | `[uneasy]` | Then one blue window came back. |
| V09c | 18.88–21.43 | R03 | `[determined]` | Last time I skipped it. Not this time. |
| V10c | 21.58–23.28 | R04 | `[determined]` | I was done being dead last. |
| V10a | 23.43–24.81 | R05 | `[amazed]` | Midnight. Level two. |
| V10b | 24.96–27.35 | R05 | `[amazed, quick]` | Levels don't go up here. Mine did. |
| V11a | 27.50–30.38 | M01 | `[playful, quick]` | Day two: push-up forty-one. Face, meet carpet. |
| V11b | 30.53–32.64 | M02 | `[playful]` | Day three: rain, puddle, level five. |
| V11c | 32.79–36.38 | M03 | `[deadpan, funny]` | Day five: arms gone. My sister fed me. "One dollar." |
| V12a | 36.53–39.19 | M04 | `[smug]` | Day seven: thirteen. Finally beat the dog. |
| V12b | 39.34–42.57 | M05 | `[smug]` | Day twelve: twenty-eight. My sister's tongue went back in. |
| V12c | 42.72–45.22 | M06 | `[building]` | Day eighteen: forty. Adults started waving. |
| V13a | 45.38–48.71 | M07 | `[proud]` | Day twenty-four: fifty-two. Axel's shove became a pat. |
| V13b | 48.86–50.42 | M08 | `[proud, big]` | Day thirty. Sixty-five. |
| V14a | 51.02–53.05 | C01 | `[amused, a little dry]` | Kids who laughed at me saved me a seat. |
| V14b | 53.20–54.33 | C03 | `[flat]` | Axel ate alone. |
| V15a | 54.48–56.73 | B01 | `[uneasy, low]` | Then I noticed the mayor wasn't clapping. |
| V15b | 56.88–58.89 | B02 | `[uneasy]` | He sneezed. Nobody said "Bless you." |
| V16a | 59.04–61.68 | K01 | `[tense, low]` | Under town hall, screens tracked every level. |
| V16b | 61.83–64.35 | K01 | `[tense]` | One red line said "Anomaly." It was me. |
| V17 | 64.50–66.48 | K02 | `[cold, flat]` | He only had to change one number. |

Gemessen in der Timing-Vorschau (`out/preview/EP006_timing_v5_nurStimme.mp4`): Pausen über 0,6 s nur zwei – 0,8 s nach „Sixty-five.“
und 1,6 s am Ende (Klick, Schwarz). Alle anderen Pausen zwischen den Sätzen 0,30–0,39 s.

## 3. Neue Schnittliste (Bild folgt der Stimme)

| Shot | neu von–bis | neu Dauer | alt Dauer | Δ | VO im Shot |
|---|---|---|---|---|---|
| E01 |  0.00– 2.62 | 2.62 | 2.30 | +0.32 | V01 |
| E02 |  2.62– 4.69 | 2.06 | 2.80 | -0.74 | V02 |
| E03 |  4.69– 6.30 | 1.62 | 2.00 | -0.38 | V03 |
| E04 |  6.30– 8.69 | 2.39 | 4.00 | -1.61 | V04, V05 |
| F01 |  8.69–10.04 | 1.34 | 1.00 | +0.34 | V06 |
| F02 | 10.04–12.26 | 2.23 | 3.40 | -1.17 | V07 |
| F03 | 12.26–15.03 | 2.77 | 2.90 | -0.13 | V08 |
| R01 | 15.03–16.84 | 1.81 | 2.40 | -0.59 | V09a |
| R02 | 16.84–18.78 | 1.93 | 2.60 | -0.67 | V09b |
| R03 | 18.78–21.48 | 2.70 | 2.60 | +0.10 | V09c |
| R04 | 21.48–23.08 | 1.60 | 1.40 | +0.20 | V10c |
| R05 | 23.08–27.40 | 4.31 | 4.73 | -0.42 | V10a, V10b |
| M01 | 27.40–30.43 | 3.04 | 2.60 | +0.44 | V11a |
| M02 | 30.43–32.69 | 2.26 | 1.70 | +0.56 | V11b |
| M03 | 32.69–36.43 | 3.74 | 3.80 | -0.06 | V11c |
| M04 | 36.43–39.24 | 2.81 | 2.20 | +0.61 | V12a |
| M05 | 39.24–42.62 | 3.39 | 2.70 | +0.69 | V12b |
| M06 | 42.62–45.27 | 2.65 | 1.30 | +1.35 | V12c |
| M07 | 45.27–48.76 | 3.48 | 3.00 | +0.48 | V13a |
| M08 | 48.76–50.92 | 2.16 | 2.00 | +0.16 | V13b |
| C01 | 50.92–51.96 | 1.04 | 1.80 | -0.76 | V14a |
| C02 | 51.96–53.10 | 1.15 | 1.60 | -0.45 | (läuft weiter) |
| C03 | 53.10–54.38 | 1.27 | 1.40 | -0.13 | V14b |
| B01 | 54.38–56.43 | 2.05 | 1.90 | +0.15 | V15a |
| B02 | 56.43–58.94 | 2.51 | 2.00 | +0.51 | V15b |
| K01 | 58.94–64.40 | 5.46 | 4.10 | +1.36 | V16a, V16b |
| K02 | 64.40–66.63 | 2.22 | 1.70 | +0.52 | V17 |
| K03 | 66.63–67.93 | 1.30 | 1.30 | -0.00 | (läuft weiter) |

Laufzeit 67.93 s, Sprechzeit 61.83 s, Abdeckung 91 %, 2.99 W/s


**Für den Bild-Schritt (noch nicht gemacht, braucht neuen Entwurfs-Render):** In `t2a.py`/`t2b.py`/`s6.py` die `dur`-Werte nach dieser
Tabelle setzen und die Aktionszeiten (`T_…`) mitziehen: E04 Sprint früher, F02 Kobold schneller, R05 Mitternacht bei 0,35 s,
M06 länger (Tag 18 mit Läufer, Koch und Briefträger), K01 länger (Kamerafahrt). Danach SFX- und Musik-Zeiten in `episode.py` prüfen.
In der Timing-Vorschau sind verlängerte Shots als Standbild verlängert (M06 +1,35 s, K01 +1,36 s, R05 am Ende) – das ist kein Bildfehler,
sondern zeigt, wo der Render länger werden muss.

## 4. V7 mit Nutzer-Aufnahme (Adam, eleven_v4, ein Take, x1,2 nach Nutzerwahl, 13.12.2026)

Take 68,6 s roh, mit x1,2 57,2 s. In 23 Stücke an den Satzgrenzen geschnitten (Spracherkennung: alle Stücke vollständig erkannt).
Sprechzeit 51,24 s, 202 Wörter = 3,94 W/Sprechsekunde (schneller als REGELN I2 2,8–3,2: bewusste Nutzerwahl x1,2).
B02 (Niesen) entfällt. Pausen über 0,5 s in der Timing-Vorschau: 0,73 s nach „sixty-five“ und 1,54 s am Ende (Klick).

| Shot | neu von–bis | neu Dauer | alt Dauer | Δ | VO im Shot |
|---|---|---|---|---|---|
| E01 |  0.00– 2.71 | 2.71 | 2.30 | +0.41 | V01 |
| E02 |  2.71– 4.37 | 1.66 | 2.80 | -1.14 | V02 |
| E03 |  4.37– 6.87 | 2.49 | 2.00 | +0.49 | V03 |
| E04 |  6.87– 9.60 | 2.73 | 4.00 | -1.27 | V04 |
| F01 |  9.60–11.01 | 1.42 | 1.00 | +0.42 | V05, V06 |
| F02 | 11.01–13.33 | 2.32 | 3.40 | -1.08 | V07 |
| F03 | 13.33–16.76 | 3.43 | 2.90 | +0.53 | V08 |
| R01 | 16.76–18.24 | 1.48 | 2.40 | -0.92 | V09a |
| R02 | 18.24–19.72 | 1.48 | 2.60 | -1.12 | V09b |
| R03 | 19.72–21.31 | 1.59 | 2.60 | -1.01 | V09c |
| R04 | 21.31–22.09 | 0.78 | 1.40 | -0.62 | (läuft weiter) |
| R05 | 22.09–26.12 | 4.03 | 4.73 | -0.70 | V10a |
| M01 | 26.12–29.64 | 3.52 | 2.60 | +0.92 | V10b, V11a |
| M02 | 29.64–31.18 | 1.54 | 1.70 | -0.16 | (läuft weiter) |
| M03 | 31.18–35.31 | 4.13 | 3.80 | +0.33 | V11c |
| M04 | 35.31–37.45 | 2.14 | 2.20 | -0.06 | V12a |
| M05 | 37.45–38.98 | 1.53 | 2.70 | -1.17 | V12b |
| M06 | 38.98–39.93 | 0.95 | 1.30 | -0.35 | V13a |
| M07 | 39.93–41.73 | 1.79 | 3.00 | -1.21 | (läuft weiter) |
| M08 | 41.73–45.47 | 3.75 | 2.00 | +1.75 | V13b |
| C01 | 45.47–46.23 | 0.76 | 1.80 | -1.04 | V14a |
| C02 | 46.23–47.25 | 1.02 | 1.60 | -0.58 | (läuft weiter) |
| C03 | 47.25–48.53 | 1.28 | 1.40 | -0.12 | (läuft weiter) |
| B01 | 48.53–50.46 | 1.94 | 1.90 | +0.04 | V15a |
| K01 | 50.46–53.43 | 2.97 | 4.10 | -1.13 | V16a |
| K02 | 53.43–55.14 | 1.71 | 1.70 | +0.01 | V17 |
| K03 | 55.14–56.44 | 1.30 | 1.30 | -0.00 | (läuft weiter) |

Laufzeit 56.44 s, Sprechzeit 51.24 s, Abdeckung 91 %, 3.94 W/s

## 5. Umsetzung V7 im Bild (13.12.2026)

- `retime6.py`: Jeder Shot bekommt seine neue Länge aus `timing_v7.json` (bildgenau) und eine stückweise lineare
  Zeitkarte neu → alt. Die Schlüsselaktion liegt auf dem Wort, das sie nennt (Kommentare in `KEYS`).
  Innerhalb von `frame()`/`actors()` sieht der Shot seine alte Zeit und alte Dauer; Kamerafahrten bleiben intakt.
- B02 (Nies-Witz) fällt raus. B01 bekommt einen zweiten Jubel.
- SFX und Musik-Cues stehen in `episode.py` weiter in alter Shot-Zeit; `retime6.remap_events` rechnet sie um,
  weggeschnittene Momente fallen weg.
- R03 endet jetzt vor dem Sit-up-Schnitt: rotes Flackern auf „fell“, Hand zieht zurück, Schnitt zum Lauf („Not this time“).
- M08 neu nativ 3,73 s: Abzeichen zählt 52 → 64 auf „I'd somehow reached“, LEVEL UP 65 auf „sixty-five“ (Riser + Hit).
- M01: FLOP auf „how far could I go?“ (Liegestütze langsamer).
