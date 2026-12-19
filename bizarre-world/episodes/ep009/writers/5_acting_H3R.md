# EP009 H3R: H3N mit System 3 (Acting V2, Pose-to-Pose) – Szenentest 18.12.2026 (bw-animation)

Grundlage: Plan `5_acting_TEST.md`, Erkenntnisse `lab_life/ACTING_R3.md`. H3N (`hk9n.py`) ist unverändert.
Freigabe steht aus (bw-qc). Kamera, Licht, Set, Geld-Physik, Schilder, Signature: identisch zu H3N.

## Dateien
- `episodes/ep009/hk9r.py` (neu): Kopie von `hk9n.py`, Klasse `H3R`, Shot-Name `H3R` (Render `out/shots_draft/H3R.mp4`).
  Das Set wird mit H3N geteilt (gleicher Set-Name = gleicher Inhalt im Cache, es wird nichts überschrieben).
- `episodes/ep009/shots.py`: `hk9r` registriert, `acting.install(SHOTS)` ergänzt (wirkt nur auf Klassen mit `acting`, also nur H3R).
- Vorschau: `out/preview/EP009_hook_H3R_LQ.mp4` über den Wrapper `scratchpad/h3r/prev_h3r.py` (ruft `preview9.py`
  unverändert auf; gleiche VO-Datei H3N, gleiche SFX, gleicher Sting und gleiche Atmo, Entwurf 0,35).
- `engine/acting.py`: nicht geändert.

## Änderungen gegenüber H3N
1. **Tiko: Pose-to-Pose statt gekeyter Arm-Mischung.** `tiko_pose` liefert nur noch Füße, Drehung zur Kamera und die
   kleinen Kopf-Ducks bei Treffern. Arme und Körper kommen aus einer einzigen `pose`-Folge (`_TK_SEQ`, absolute Armwinkel
   über `_arms()` auf die Acting-Ruhe umgerechnet). Grund: `perform()` mischt gekeyte Arme mit 35 % in die Ruhe (Schild wäre
   eingesackt), und jeder neue Move schneidet die späteren Keys eines Kanals ab (Startle hätte die Folge beendet).
   - A: Schild, Gewicht leicht nach hinten → Reflex auf den Signature-Schlag 0,55 (ohne Antizipation: Ducken, Schultern
     hoch, Arme enger, Spitze 0,64–0,76) → bewegter Halt.
   - B: Gewicht auf das hintere Bein (Hüfte führt), lehnt sich vom Strahl weg.
   - C: kleines Einziehen (Antizipation 3,70) → Schild öffnet sich zum Linsen, Kopf neigt sich vor (4,00) → auf
     „million“ weiter vor, Arme tiefer (4,34, bewegter Halt).
   - D: Dip (4,76) → auf die Zehen, Brust raus, Hände offen vor dem Körper (4,98) → Halt → Reflex auf $0 (5,41: Ruck,
     Brust zurück, Hände zucken hoch) → erstarrt (5,66).
   - E: Luft anhalten bis 6,05 (still) → ausatmen bis 6,80: Arme fallen, Schultern und Kopf sinken → bewegter Halt bis Ende.
2. **Emotion in Stufen (Gesicht):** `_wide` 80 % (Mund zu, keine Zähne vor dem Schlag; QC R3 Punkt 2) → scared auf den Signature-Schlag (0,55) → `_wide` 60 % (3,62) → `_wide` 100 % auf „million“
   (4,26) → Sterne-Augen → `shock` 100 % auf $0 (5,32, 0,14 s, Blink; Runde 2: `_wide` las sich im A/B schwächer als H3N, voller `shock` zeigt keine Zähne) → sad 45 % (5,92) → sad (6,30). `_wide` statt Teil-`shock`
   (zeigt Zähne). **Sterne-Augen:** Die Acting-Gesichtsschicht baut die Augen aus eo/es/hap neu und verliert das
   Meme-Overlay `me` (Sterne). Deshalb liefert `acting_at()` von 4,72 (Punch-in-Schnitt, unsichtbar) bis 5,32 (Reflex)
   Tikos Gesicht aus `stand()`. Erster Versuch mit Wechsel bei 4,78 zeigte für 2–3 Frames Spiralaugen (Mischung von `me`),
   jetzt steht `starstruck` schon vor dem Schnitt.
3. **Bill:** `proud` 2,45 (Spitze im Reveal), `belly_laugh` 3,60 (Kopf in den Nacken ≈ 4,2 auf „million“), `startle`
   5,62 (0,32 s nach Tiko). Arme bleiben am Gebläse (hold/lock). Gesicht smug → grin 50 % (3,20, Vorbote) → laugh →
   Lachen verebbt (5,05) → `_wide` 80 % (5,66).
4. **Passant:** `double_take` 0,75 (Schnapp ≈ 1,84, noch in A), `startle` 4,50 (0,28 s nach dem Millionen-Pop).
5. **life2 nur darunter:** Events `laugh`, `startle` ×2, `slump`, `notice` gestrichen (Acting spielt sie), nur der
   `flinch` von Tiko bei 2,25 bleibt. Blick über `life2.gaze_keys` statt harter Lambda-Umschaltung.
   Tikos Blick auf sein Schild: Ziel nicht mehr genau über dem Kopf (dort ist die Blick-Gierung unbestimmt, H3N drehte den
   Kopf um 38,6° in einem Frame), sondern hoch und 2 Einheiten zur Punch-in-Kamera, Wendezeit 0,22 s.
   `calm` für Tiko ab 6,40.
6. **Kamera:** unverändert. Geprüft per Projektion: Köpfe in allen fünf Einstellungen bei 39–56 % Bildhöhe (über der
   62-%-Grenze); Bilder zeigen keine dominierende Fassade in A–E, die einen Eingriff begründen würde.

## Messwerte (Skripte `scratchpad/h3r/aq9.py`, `pq9.py`; Kopien von aq.py/pq.py für EP009)
| | H3N | H3R |
|---|---|---|
| clearance (min) | tiko **−1,11**, passer **−0,53** | tiko −0,07, passer −0,07 (bill: Arme am Gebläse, nicht geprüft) |
| hold (max s) | bill 0,03 / tiko 0,03 / passer 0,03 | bill 0,07 / tiko 0,03 / passer 0,33 (2,43–2,73, außerhalb des Bildes, starrt nach dem Double-Take) |
| größter Sprung/Frame | tiko hy **38,6°** @4,70, passer hy 14,1° @0,63, bill hpitch 7,2° | tiko hy 14,6° @4,87 (Reflexblick zum Schild, nach dem Schnitt), passer lbend 9,8° @1,93, bill ra 2,8° |

## Kontrollbilder (angesehen, Entwurf 0,35)
`scratchpad/h3r/s1.jpg` … `s5.jpg`, A/B-Bild `ab.jpg` (0,4 / 0,7 / 1,85 / 2,5 / 2,8 / 3,3 / 3,95 / 4,2 / 4,45 / 4,74–5,6 / 5,9 / 6,5 / 6,85).
Hände nicht in Kopf oder Mütze, Gesichter in D und E lesbar.

## Schwach / offen
- Bills Gesicht ist in B/C teils vom Gebläse-Griff und von Schild/Pops verdeckt (Blocking/Overlay wie in H3N, nicht Acting).
  Sein `proud`/`belly_laugh` wirkt deshalb hauptsächlich über Kopf und Oberkörper.
- 5,36–5,45: Übergang Sternen-Grinsen → shock: 1–2 Frames Blink mit flachem Mund (rund-Mund schließt sich zwischendurch).
- Ab 5,7 liegt ein heller senkrechter Glanzstreifen auf Tikos Gesicht (Kopf-Specular, auch in H3N; Licht, nicht Acting).
- Beim Wechsel 5,32 verschwinden die Sterne hart (bewusst auf dem Reflex, mit Blink) – im Bewegtbild prüfen.
- In D beginnt der Blick zum Schild im Profil (4,74–4,85), das Gesicht kommt erst ab ≈ 4,9 zur Kamera.
- Startle von Bill (5,62) und Passant-Startle (4,50) liegen im Off bzw. sehr klein im Bild.

## A/B
`out/preview/EP009_AB_H3N_H3R_LQ.mp4` (links H3N, rechts H3R, gleiche Kamera, gleiches Licht und Set). Aus Einzelbildern
(nicht bewegt angesehen): A gleich lesbar, Schild ohne Arme im Körper; D/E: Hände offen vor der Brust, Reflex mit
Händen hoch, dann fallen die Arme (H3N: Arme hängen ab 5,0 nur herunter); der Blick zum Schild ohne 38°-Kopfsprung.

## QC-R3-Hinweise (Koordinator, nachträglich umgesetzt)
1. Gehobener Arm vor dem eigenen Gesicht: kein Winken in H3R; der Schild hält die Hände unter dem Kinn (Bilder 0,4 / 1,85).
2. Keine Zähne vor dem Auslöser: Startgesicht jetzt `_wide` 80 % statt scared 70 %.
3. Keine eingefrorene Fäuste-Pose: Reflex-Hände 5,41–6,05 (0,6 s, mit Luft-Anhalten begründet), dann fallen die Arme in lockere Ruhe.
4. Bildrand: Kamera unverändert; in B ist Tiko über die Schulter angeschnitten (gewollt), in D/E die Hände (Nah).
5. Abspreizung: Endpose jetzt Arme leicht nach vorn (ra 11 / la 9, Splay-Wunsch 12/14). `arm_clearance` hebt den
   Splay trotzdem auf die Engine-Grenze 28° (ARM_REST_CAP), weil der Arm sonst im Torso steckt. Näher geht nur mit
   Engine-Änderung (nicht meine Rolle, bw-engine).

## QC R4 (18.12.2026, nach 6_qc_H3R.md / 8_schnitt_EP009.md)
Backup vorher: `scratchpad/bak_r3/hk9r_v2.py`, alter Draft + Vorschau in `scratchpad/bak_r3/render_v2/`.
- **Bläser-Griff über Bills Auge (MUSS 3):** Bläser jetzt auf Hüfthöhe (`BILL_RA/LA` 52/48 statt 80/76, im Roll 36/32),
  `NOZZLE` folgt dem Rohr (WY+4,85 statt 6,2). Bills Gesicht in B 2,4–3,5 frei (Bild `h3r/fx/bill.jpg`).
- **Glanzstreifen durchs Auge (MUSS 2):** Ursache ist das Key-Specular (Key az −48° ≈ Kamerarichtung D −38°/E −62°),
  nicht das Env-Softbox. Nur im Shot gelöst: `H3R.light` = Street9-Licht mit steilerem Key (−0,35, 0,92, 0,3), Farbe und
  Stärke gleich. Streifen in D/E weg, A–C sieht fast gleich aus (A/B-Bild `h3r/fx/lt2.jpg`). Keine Engine-Änderung.
- **Tiko mit Rücken in C (SOLLTE):** C-Kamera azim 32 → 20, Ziel/Abstand angepasst (gleiche Seite der Achse), Tikos Körper
  ab dem Schnitt C um 30° zur Kamera geöffnet (`TK_CHEAT`), Blick ab 3,62 auf die Scheine vor seinen Händen (`MONEY_PT`):
  Gesicht ab ≈ 4,0 in 3/4. Nebeneffekt: in D steht Tiko frontaler (Profil-Problem 4,73–4,87 kleiner).
- **Pops in C (SOLLTE):** `POP_XY` (560,1060)/(430,480)/(560,290): kein Pop über Gesicht oder Schild (`h3r/fx/c6.jpg`).
- clearance tiko −0,07 / passer −0,07; hold bill 0,07 / tiko 0,03 / passer 0,43 (Passant außerhalb des Bildes).
- Offen (nicht Teil dieses Auftrags): Trauer-Blinzeln 6,37–6,45 (MUSS 1), Sterne-Wechsel 5,33 (SOLLTE 4), Startgesicht
  1,5 s mit Zähnen (scared).

## Runde 2 (19.12.2026, nach 6_qc_full_v1.md M1 / 6_qc_H3R.md MUSS 1, SOLLTE 4) – nur Gesicht und Lidschlag
Backup: `scratchpad/bak_r3/hk9r_v3.py`, alter Draft `scratchpad/bak_r3/draft_old/H3R.mp4`. Kamera, Timing, Posen unverändert.
- Absicht: 1,1–2,0 überrumpelt (nicht ängstlich-zähnefletschend); 4,7–5,3 „stunned“ = Staunen, nicht Gier; ab „Mine“
  (5,31) trifft es ihn: Brauen innen hoch, Mund zu, sinkt in Traurigkeit.
- Neue Mischgesichter (nur Parameter, `hk9r.py` oben): `_aghast` (Schock, Mund zu) statt `scared`; `_awe` (Augen weit,
  kleiner runder „o“-Mund) statt `starstruck` (Sterne + Zahn-Grinsen, Overlay `acting_at` abgeschaltet); `_hurtwide` →
  `_sadw` (Brauen innen hoch, Mund zu). Kein Zwischenstand mit Zähnen mehr.
- Lidschlag: der Wechsel `_hurtwide`→`_sadw` löst kein Blinzeln aus (Augenöffnung ändert sich zu wenig); life2
  `cfg tiko blink=2.7` (statt 2,9) legt die Zufallsblinks auf 4,38 (Orbit) und 5,40 (fällt mit dem Reflexblinzeln
  zusammen) statt 4,75 („stunned“) und 5,85 (Trauer). Der halb geschlossene „wütende“ Frame bei 6,2 ist weg.
- Geprüft an Einzelbildern (Entwurf 0,35): 1,3 / 1,8 / 4,76–5,45 / 5,85–6,85 (`scratchpad/r3c/hk_after.jpg`,
  `hk_after2.jpg`). Keine Zähne. 4,85 noch ein flacher Übergangsmund (vor dem „o“), 5,45 ein Reflexblinzeln.
- clearance tiko −0,07 / passer −0,07; hold bill 0,07 / tiko 0,03 / passer 0,43; pop tiko hpitch 13,5° @4,87 (alt, Punch-in).
