# EP009 Paket B – Acting & Bau (Studio 05, 18.12.2026)

Datei: `episodes/ep009/act9b.py` (SHOTS = S02a, S02b, G01, G02a, G02b, B01, B02, B06). Keine Änderung an engine/, hk9*, w8, mfig,
arm_motion, TIKO_DESIGN, shots.py. Exporte für Paket C: `P_musicbox(sc, M_, owner, glow, lid)`, `musicbox_tag(img, cam, pos, glow, pop, …)`,
`warm_glow(img, xy, amt, …)`. Neues Set `ep9_oma_v1` (Omas Wohnzimmer, eigenes kleines Set statt world4.room_day: das wäre
Tikos Zimmer mit Bett/Postern gewesen), `ep9_square_day_v1` (Rathausplatz bei Tag). Schule = `stages.SchoolShot` (unverändert),
Villa = `w8.Villa` (Tag). Lila nur Oma (Strickjacke, Wollknäuel/Strickzeug im Sessel). Gesichts-Mischungen (`_skeptic`, `_narrow`,
`_resigned`, `_hope`, `_softsmile`, `_wink`, `_greedy`) werden zur Laufzeit in `mfig.FACE` registriert (nur Parametermixe, mfig.py unverändert).

## Dauern (Platzhalter-VO ep9full, + 0,2 s Atem; Shots decken die Lücke bis zum nächsten Shot)
| Shot | Dauer | VO-Anker (shot-lokal) |
|---|---|---|
| S02a | 1,6 | V08 ab 15,4 s |
| S02b | 1,7 | "Free" 0,02, "broken" 1,01 (Daumen runter T_DOWN 1,0) |
| G01 | 3,0 | "zero" ≈ 0,80 ($0 poppt), Glow 1,80 |
| G02a | 1,3 | "priceless" 0,62–1,16 (Glow), Zwinkern 1,02 |
| G02b | 1,0 | "weird" ≈ 0,40 (Augenrollen 0,38) |
| B01 | 1,2 | "moved in" 0,85–1,1 |
| B02 | 1,4 | "Buying" 0,48 (Punch-in, Geldfächer, Dollaraugen) |
| B06 | 0,8 | "mayor" 0,38–0,68 (Übergabe 0,30, SOLD 0,55) |
Hinweis: Shotplan nennt "broken" bei 17,6 s; nach lines.json liegt es bei 18,0 s (V08 ab 15,4). Ich habe lines.json genommen.

## Absicht je Figur und Beat
- **S02a** Tiko: will gewählt werden (auf die Zehen, Brust zu den Käufen, "peer"), die Hoffnung sinkt, als das zweite Kind gekauft ist (1,2 s, sigh, `_resigned`). Kind daneben: ein Blick zu Tiko, dann dreht es sich zum Kapitän weg (es will selbst gewählt werden). Kapitän A: Antizipation (Arm zurück), Keks hin, Nicken = Deal (SOLD 0,55). Kapitän B: zahlt $2 (SOLD 1,05). Gekaufte Kinder reagieren zeitversetzt (0,58 / 1,08). Tiko allein links hinten, Käufe ziehen nach rechts.
- **S02b** Kind (Rücken, Vordergrund links): Daumen hoch zu den Käufern, kurzes Ausholen, Daumen runter auf "broken". Tiko: hört zu, dann kein Zucken – er erstarrt (calm 1,05–1,5), ein langsames Blinzeln, Mund leicht schief (`_resigned`), Schultern sinken minimal.
- **G01** Raum leer, nur Push-in (reine Dolly), $0 poppt mit Überschwinger, warmer Impuls 1,8 s (Saat).
- **G02a** Oma: Zärtlichkeit, ein Geheimnis, das sie genießt. Kopf zur Spieluhr, linke Hand streicht zweimal über den Deckel, "priceless" = Glow, Kopf hebt sich zuerst (Kopf führt), dann Zwinkern zur Kamera, kleines stolzes Nachsetzen. Hände unter dem Gesicht.
- **G02b** Tiko: liebevoll ungläubig. Braue hoch + Mund seitlich (asym), Augen schmal, Augenrollen nach oben (Blickziel) mit Kopfneigung 5–6°, halber Seufzer.
- **B01** Bill: Ankunft des Besitzers – Dip (Antizipation), großer Atemzug, Brust raus, Kinn hoch, Arme tief und weit offen (nicht über den Kopf), bewegter Halt. Möbelpacker trägt Goldstuhl, verlagert das Gewicht. Tag läuft aus dem Bild (eigene Zeichnung ohne Clamping).
- **B02** Bill: Gier. Blick scannt links→rechts über die Häuser, Brauen hoch, Bündel hoch und auffächern auf "Buying", Gesicht `money` (Dollaraugen, Zähne bewusst: Meme-Grinsen), Fächer seitlich neben dem Gesicht.
- **B06** Bürgermeister: zögernd-gierig, Hand vor, nimmt Koffer (0,30), SOLD 0,55, kleine Verbeugung. Bill: reicht den Koffer hoch, danach Brust raus. Übergabe auf der Kameraseite (Bills rechte, Mayors linke Hand), sonst verdeckt Bills Rücken alles.

## Messwerte (acting.clearance_report / hold_report / pop_report, cinecam.qc)
| Shot | Clearance min | Hold max | größter Sprung/Frame | Kamera-QC |
|---|---|---|---|---|
| S02a | −0,07 (alle) | jock 0,37, kid 0,30 | kid hy 13,5° @0,63; kid2 la 6,8° | STATIC ok |
| S02b | −0,07 | 0,03 | kid ra 12,5° @0,17 | MICRO_DRIFT 0,7°/s ok |
| G01 | – | – | – | PUSH_IN ok |
| G02a | (Arme mit Requisit) | 0,03 | grandma hy 5,0° | STATIC ok |
| G02b | −0,07 | 0,03 | tiko hy 8,9° @0,67 | LOCK 0,2°/s ok |
| B01 | bill −0,02 | mover 0,37 | bill la 4,6° | STATIC ok |
| B02 | bill −0,02 | 0,03 | bill hy 7,3° @0,30 | PUNCH_IN ok |
| B06 | −0,07 / −0,00 | 0,03 | bill ra 10,7° @0,47 (Loslassen) | STATIC ok |
Vorher behoben: Kopf des Kindes 80°/Frame (Blickziel hinter dem Kopf → Figur halb zur Kamera gedreht), Arm-Sprünge 35° beim Keks/Geld (jetzt gekeyt), Tiko hy 20° beim Augenrollen (Ziel näher, Wendezeit 0,4).
Wichtig gefunden: `acting.perform` mischt händisch gesetzte Arme mit der Ruhepose (×0,35). Gekeyte Arme deshalb mit `lock_*`/`hold_*`.

Kontrollbilder (Entwurf 0,5): `/tmp/claude-0/s/441296776654/scratchpad/b9_v1.jpg` … `b9_v8.jpg`.

## Ehrliche Schwächen
- **S02b Daumen runter nicht lesbar.** Daumen hoch ist sichtbar (0,8 s), nach dem Umklappen zeigt der Daumen aus dem Bild bzw. hinter die Faust (kurzes Kind, Hand tief). Zwei Korrekturrunden ohne sichtbare Verbesserung → gestoppt. Vorschlag: Kamera tiefer/anderer Winkel (Director) oder Kind auf eine Stufe stellen.
- S02a: Kapitän B (nerd) steht fast verdeckt hinter Kapitän A; die Tags rechts oben liegen dicht (1 COOKIE / $2 / SOLD). Tags 50 px, Tiko 58 px (Hook: 68) – Größe mit Paket A/C abgleichen (L7).
- G01: Die Fahrt startet schon nah am Regal; Uhr, Sessel und Vordergrund-Pflanze sind kaum/nicht im Bild (Raum wirkt nicht als "Wohnzimmer"). Shotplan-Distanzen ergeben hier ein engeres Bild als berechnet.
- G02a: Gesicht bei ≈0,30–0,35 statt 0,28; Kamera dist 19 statt 15 (bei 15 verdeckte die Spieluhr den Mund).
- G02b: Augenrollen ist v. a. Kopfneigung + Lider; Pupillen nach oben kaum sichtbar.
- B01: Bill steigt nicht aus (nur offene Tür, er steht daneben); Stuhl verdeckt den Möbelpacker teilweise; Umzugswagen ist ein einfacher Platzhalter (`van`, Paket A baut `P_van`).
- B06: Kein Tippen an den Zylinder (0,8 s zu kurz, Hand ginge durch die Krempe) – stattdessen kleine Verbeugung.
- Oma hat kein Preisschild (außerhalb des Bilds in G02a); Wert nicht im Skript.
- Bewegung nur in Standbildern geprüft; das Video (Entwurf) ist nicht angesehen.

## Runde 2 (19.12.2026, nach 6_qc_full_v1.md M3/M4 und 8_schnitt_full_v1.md) – Dauern unverändert
Backup: `scratchpad/bak_r3/act9b_v1.py`, alte Drafts `scratchpad/bak_r3/draft_old/`.
- **S02b (M3):** Absicht Tiko: hört zu, ohne zu lächeln; „broken“ trifft ihn (Brauen hoch, 0,35 s starr), dann langsames
  Blinzeln in Kränkung. Gesichter `_flat` (neu, Mund zu) → `_wide` 0,45 @1,06 → `sad` 0,75 @1,42. Daumen über Blocking
  gelöst: Figuren 6 Einheiten von der Schulwand weg (`TK_S2` z 9), Kamera breiter über den Rücken des Kindes (dist 18,
  fov 52), das Kind hebt den **linken** Arm seitlich (la 115, lsplay 50, gekeyt mit `lock_l`), Daumen dicker/länger und
  dreht 165° nach unten – vor dem weißen Zaun, nicht vor Tiko oder einer Faust. `thumb_cb` hat neue optionale Parameter.
- **G02a (M4):** Das $0 hängt jetzt an der Vorderseite der Spieluhr (`self._front`), nicht neben Omas Schulter. Oma hat
  kein Schild. Leuchten bei „priceless“ stärker (Spitze 1,35, 0,7 s).
- **G01 (Schnitt):** Kamera dist 24 → 17: die Spieluhr ist ab Frame 0 groß in der Bildmitte.
- **B01 (Schnitt):** `act9a.P_van` statt Platzhalter, Seitenansicht mit offener Ladefläche, Kartons, Rampe; Kamera azim
  25 → 60; Möbelpacker mit Goldstuhl links vor dem Wagen (vorher hinter Bill); Bill yaw 20, Blick über die Straße.
- **B06 (Schnitt):** Kamera azim −15 → 32 (von Bills rechter Seite): Gesicht, Amtskette und Koffer des Bürgermeisters
  frei, Bill nur als Arm/Schulter am linken Rand.
- Messwerte: S02b clearance −0,07 (tiko, kid), hold 0,03, pop kid la 11,4° @0,20; G02a hold 0,03; B01 clearance bill
  −0,02, hold mover 0,37; B06 clearance −0,07/−0,00, pop bill ra 10,7° @0,47 (alt, Loslassen).
- Kontrollbilder: `scratchpad/r3c/after1.jpg`, `after2.jpg`, `b01.jpg`, `b06.jpg`.
- Schwach: S02b Tiko klein (Halbtotale), die Trauer bei 1,65 nur schwach lesbar; Daumen-runter-Hand nahe am Kopf des Kindes
  (nicht davor). G02a: Schild sitzt tief, knapp unter der Untertitelzone. B01: Fahrerhaus links angeschnitten, Limo-Heck
  unten rechts im Bild.
