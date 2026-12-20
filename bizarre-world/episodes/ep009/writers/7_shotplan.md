# EP009 "Everyone Has a Price" - Shotplan nach der Hook (Studio 04, ENTWURF)

Status: **Entwurf** (Skript/Storyboard noch ohne Freigabe des Nutzers). Nichts gerendert, keine Code-Änderung. Hook H3R (0-6,9 s) ist gesetzt und hier nicht verplant.
Basis: `writers/8_schnitt_EP009.md` (Ziel-Timeline 49,6 s), `4_skript.txt` V2, Platzhalter-VO `ep9full/lines.json` (Wortzeiten lokal je VO-Satz, "w" = Sekunden ab Satzanfang).
Korrekturen gegenüber STORYBOARD V3 (bitte dort nachziehen): doppelte Zeile B06 streichen; Montage = **Lehrerin / Cop / Papa** (Papa wird vor V20 verkauft); P03 = Bläser-Nahaufnahme, **keine** Hook-Wiederholung; Rattern des Schilds gehört in P04a (V16), nicht in den Hook; Spieluhr-Saat G01 + G02 ("priceless" = warmes Leuchten des $0), P04b greift sie wieder auf.

## Regie-Grundsätze (Vorgabe des Creative Directors)
- Kamera je Szene individuell, `cinecam` nur als Werkzeug. Bei Beat-Wechsel hart schneiden. Keine Dauerrotation: Dialog/Nahaufnahme 0-0,5 °/s, nur P01/P02 dürfen mikro-driften (<= 1 °/s). `cinecam.qc` je Segment muss `ok` zeigen.
- Gesichter: Mitte des Gesichts liegt bei 0,35-0,45 der Bildhöhe von oben, nie unter 0,62 (Untertitelzone). Nahaufnahme: Gesicht dominiert (Sichthöhe ~7 Einheiten um den Kopf). Aim-Regel für Nahaufnahmen: `aim.y = face_y - 0,10 * H_vis`. Tiko face_y = WY+7,8; Erwachsene ~WY+9,4 (Bauer prüft mit `cam.world_to_screen`).
- Distanz-Formel: `dist = H_vis / (frame * 2 * tan(fov/2))`. Richtwerte: Nah (H_vis 7, frame 1,0) fov 28 = 14,0 / fov 26 = 15,2 / fov 30 = 13,1; Halbnah (H_vis 10) fov 30 = 18,7; Halbtotale (Figur 70 %, H_vis 14,3) fov 36 = 22,0 / fov 40 = 19,6; Totale (H_vis 24) fov 44 = 29,7 / fov 50 = 25,7.
- Laufen vermeiden: Figuren stehen, wenden sich, gestikulieren; nur Fahrzeuge fahren (Bagger, Umzugswagen, Bus). Kein Gehzyklus im Bild; wo Wechsel nötig, Schnitt.
- Comedy durch Perspektivwechsel (Reaktion in anderer Einstellung als Auslöser), Timing (0,3-0,4 s Stille vor der Pointe), eine Pointe pro Bild. Preisschilder konstant in Bildschirmgröße (L7).
- Kein Lila außer Oma (Lila Strickjacke, `GRANDMA`). Keine neuen Engine-Systeme.

## Bau-Pakete (je ein Agent, eigene Datei; Reihenfolge A -> B -> C wegen geteilter Requisiten)
- **Paket A `act9a.py` - Straße/Haltestelle** (Set `Street9`, Dusk-Variante): Z0, R01, S01a, S01b, M1, M2, M3, E01a, E01b. Baut zusätzlich `P_mower` (Rasenmäher) und `P_van` (Umzugswagen/Kabine, klein), exportiert beide.
- **Paket B `act9b.py` - Schule, Omas Zimmer, Villa, Rathaus**: S02a, S02b (`stages.SchoolShot`), G01, G02a, G02b (Omas Wohnzimmer, neu klein), B01, B02 (`w8.Villa`), B06 (`w8.Hall`/Square am Tag). Baut `P_musicbox` (Spieluhr mit $0-Glow-Parameter) und exportiert sie.
- **Paket C `act9c.py` - Park** (`w8.Park` mit `night = False`, neuer `set_name`, da Schaukel und Schild dazukommen): P01, P02a-c, P03, P04a, P04b, P06, P07a, P07b, P08a-c. Baut `P_swing` (Schaukelgestell, Kette, Sitz), `P_dozer` (Bagger, Fahrerkabine offen), Schild "PARKING - PRIVATE"; importiert `P_mower` (A) und `P_musicbox` (B).

## Übersicht (Zeiten absolut, Platzhalter-VO + 0,2 s Atem)
Gewicht: N niedrig, M mittel, H hoch, S Schlüssel. Größe: T Totale, HT Halbtotale, HN Halbnah, N Nah, D Detail.

| Shot | von-bis | VO | Gew. | Größe | Modus (fov / azim / elev / dist / Rate) | Schnitt raus |
|---|---|---|---|---|---|---|
| Z0 | 6,9-8,7 | V04 "I always thought that meant I'm worth nothing." | S | N | EMOTIONAL_PUSH_IN, 28 / -15 / 3 / 14,0 / push 0,12 | hart, auf Stempel-Ton |
| R01a | 8,9-9,9 | V05 "Pay someone's price," | M | HN | STATIC, 36 / 70 / 4 / 22 | hart |
| R01b | 9,9-10,9 | "and they're yours for a day." | M | T | STATIC, 48 / -72(H1) / 36->fest / H1-Pos | hart |
| S01a | 11,1-13,1 | V06 "My sister sold herself for a juice box." | M | HN | STATIC, 34 / -20 / 2 / 20 | hart auf "backpack"-Reveal |
| S01b | 13,2-15,2 | V07 "She carried a kid's backpack all afternoon." | M | HN -> T | b1 STATIC 34 / b2 STATIC 40 / 180 / -4 / 26 | hart |
| S02a | 15,4-17,0 | V08 "At school, nobody picks the free kid." | M | T | STATIC, 44 / 20 / 12 / 30 | hart (Blickfolge) |
| S02b | 17,0-18,5 | ""Free stuff's usually broken."" | H | N | MICRO_DRIFT, 30 / 160 / 2 / 15 / 0,4 | hart |
| G01 | 18,7-21,5 | V09 "The only other zero I know is Grandma's music box." | M | HN -> N | EMOTIONAL_PUSH_IN, 34 / 10 / 4 / 24 -> 13 (push 0,45, nur Dolly) | Match-Cut auf Spieluhr-Form |
| G02a | 21,7-23,0 | V10 "She says it's priceless." | H | D/N | STATIC, 26 / -10 / 6 / 15 | hart (Zwinkern -> Reaktion) |
| G02b | 23,0-23,8 | "Grandma's weird." | H | N | EMOTIONAL_LOCK, 28 / 15 / 2 / 14,0 / 0,2 | hart |
| B01 | 24,0-25,2 | V11 "Then a billionaire moved in." | M | HT | STATIC, 38 / 25 / 3 / 24 | hart |
| B02 | 25,2-26,4 | "His hobby? Buying people." | M | N | STATIC + PUNCH_IN auf "Buying", 30 / -10 / 2 / 13,1 | hart |
| M1 | 26,6-27,8 | V12 "He bought my teacher," | M | HN | STATIC, 36 / 150 / 3 / 20 | hart |
| M2 | 27,8-28,35 | "the cops," | M | HN | STATIC, 34 / 0 / -6 / 19 | hart |
| M3 | 28,35-28,8 | "and Dad." | M | HT | STATIC, 40 / -25 / 22 / 24 | hart |
| B06 | 28,9-29,7 | V13 "Then the mayor." | N | HN | STATIC, 36 / -15 / -4 / 22 | hart |
| P01 | 29,7-31,3 | "Our park was going to be his parking lot." | M | T | MICRO_DRIFT, 40 / 165 / 3 / 40 / 0,6 | hart |
| P02a | 31,5-32,4 | V14 "Then he saw my tag." | H | HN | STATIC, 36 / 15 / -3 / 22 | hart |
| P02b | 32,4-32,9 | ""Zero?"" | H | N | STATIC, 28 / -20 / 0 / 14,0 | hart |
| P02c | 32,9-33,5 | ""A freebie!"" | H | HT | STATIC, 40 / 160 / 3 / 21 | hart |
| P03 | 33,7-34,9 | V15 "So he got the money blower." | M | D | EMOTIONAL_LOCK, 30 / 170 / -8 / 12 | hart |
| P04a | 35,1-36,1 | V16 "The zero didn't move." | H | N | STATIC, 30 / 0 / 4 / 13,1 | Weiche 0,3 s? nein: hart |
| P04b | 36,3-38,0 | V17 "Then it clicked. Grandma's music box." | S | N -> D | PUSH_IN 26 / -12 / 3 / 15,2 (push 0,12), dann Weiche 0,4 s auf Spieluhr | hart |
| P06 | 38,2-41,1 | V18 "Zero doesn't mean worthless. It means no number is big enough." | S | N | EMOTIONAL_PUSH_IN, 26 / 10 / -12 / 15,2 (push 0,2) | hart (hit auf "enough") |
| P07a | 41,3-42,3 | V19 "So I sat on my swing" | H | HN | STATIC, 34 / 5 / -4 / 20 | hart auf "and said" |
| P07b | 42,3-42,9 | "and said no." | S | N | STATIC, 28 / -8 / 0 / 14,0 | hart |
| P08a | 43,1-44,55 | V20 "Then Dad's tag dropped to zero." | H | HN | STATIC, 36 / -10 / -3 / 22 | hart |
| P08b | 44,55-45,8 | "Then the bulldozer guy's." | H | HN | STATIC, 34 / 170 / -6 / 20 | hart |
| P08c | 45,8-46,7 | "Then everyone's." | H | T | STATIC, 50 / 20 / 24 / 25,7 | hart (Schwarzblende-frei, Nacht-Schnitt) |
| E01a | 46,9-48,3 | V21 "The billionaire left that night." | N | T | STATIC, 44 / 30 / 4 / 32 | hart auf "tag?" |
| E01b | 48,3-49,6 | "His tag? Three dollars." | S | N | STATIC + PUNCH_IN bei "Three" (snap 0,14), 30 / -25 / 2 / 13,1 | Ende (0,4 s Stille, Blip) |

Einstellungsgrößen (34 Setups in 25 Szenen): Detail 3, Nah 13, Halbnah 10, Halbtotale 3, Totale 5 (inkl. Wechsel in S01b/G01). Jede Szenen-Gruppe hat mindestens 2 Größen.

## Paket A - Straße

### Z0 (6,9-8,7, S) Tiko Nahaufnahme "worth nothing"
- Set: `hk9.Z` (Haltestelle, Mast + Schild, wiederverwendet; Kamera neu). Tiko `TK=(4,1)`, yaw 12. Passant PASSER (-4,5,-3) und GRAN2 (12,5,-4) stehen, **kein Gehen**, drehen sich weg (Yaw +60).
- Kamera: PUSH_IN fov 28, azim -15 (3/4 von vorn rechts), elev 3, dist 14,0, aim (4, WY+7,1, 1), push 0,12, lens 0. Gesicht ~0,40 von oben, Tag $0 darüber im Bild.
- Bildaufbau: Tiko links-mittig, Blick geht nach links aus dem Bild (den Erwachsenen nach), Vordergrund: unscharfe Schulter eines Erwachsenen mit "$120" unten rechts, Hintergrund: Haltestellenschild, wegdrehende Erwachsene. Untertitel unten frei (nur Brust).
- Licht: Tag, kühler, etwas flach (einsam), Musik warm leise.
- Posen für bw-animation: 0,0 Tiko hofft, Blick folgt den Erwachsenen, Kinn leicht oben; 0,5 Passant wendet sich ab, Tiko merkt es (Brauen rauf, Mund zu); 1,15 bei "worth" Blick sinkt, hpitch -8; 1,45 "nothing" Augen auf den Boden, Schultern fallen 2 cm, ein Blinzeln, dann Halten 0,4 s.
- Schnitt: hart, Stempel-Thud (R01).

### R01a/b (8,9-10,9, M) Regel im Bild
- Set: `hk9.H1`-Bus (Straße, `bus_state`), gekürzt. R01a 0-1,0: Lady + Fahrer von der Seite, Münz-/Scheinübergabe bei "price" (w0,58). R01b 1,0-2,0: H1-Totale (pos (-72,36,16), tgt (-12,6,15), fov 48, fest, **keine** Lerp-Fahrt), SOLD-Stempel am Fahrer-Schild "$15" bei "yours" (w1,36 = 10,26 s), Bus beginnt U-Turn bei 10,4 (Fahrzeug, kein Gehen).
- Posen: Lady reicht Geld (Arm vor, 0,3 s), Fahrer Daumen/Nicken; nach SOLD wird Fahrer starr-glücklich, Lady winkt den Bus herum (Arm hoch, Lachen).
- R01a Kamera STATIC fov 36, azim 70, elev 4, dist 22, aim Mitte der Hände. Vordergrund: Bus-Tür-Rahmen; Hintergrund: Passanten mit Schildern.
- Schnitt: R01b -> S01a hart, Stempelton läuft in Saft-Schlürfen.

### S01a (11,1-13,1, M) Saft gegen Schwester
- Set: Straße (Straßenstück ohne Bus), SISTER bei (2,6, 2,0). Kind (KID) **nur als Hand/Schulter am linken Rand**, Rucksack bleibt aus dem Bild (Reveal erst in S01b).
- Kamera: STATIC fov 34, azim -20, elev 2, dist 20, aim Schwester-Brust (face ~0,38). Schwester halbrechts im Bild, Blick auf die Saftschachtel (Bildmitte), Vordergrund unscharfe Kinderhand.
- Posen (Zeit ab 11,1): 0,0 sie lächelt neutral; 0,5 bei "sold" Hand schnappt die Schachtel (schnell, 0,2 s) + Augen leuchten; 0,75 "herself" Schild "1 JUICE BOX" erscheint, sie nickt; 1,45 "juice" SOLD-Stempel; 1,6 erster Schlürf-Zug, zufrieden, Schultern runter. Kein Gehen.
- Schnitt: hart auf "backpack" (13,2 + 0,86).

### S01b (13,2-15,2, M) Rucksack, "all afternoon"
- Setup b1 (0-0,85): HN von vorn (STATIC fov 34, azim 180, elev -2, dist 20): Schwester steht stolz, saugt am Saft, Gurte über die Schultern sichtbar, Blick geradeaus (Kind folgt nicht im Bild).
- Setup b2 (0,85-2,0, Cut auf "backpack"): Halbtotale von hinten tief (STATIC fov 40, azim 0, elev -4, dist 26): Rucksack (`P_backpack`, Maßstab 1,55+) ragt, Schwester nur Beine/Kopf darunter, Kind sitzt auf Bank im Hintergrund und liest. Bildaufbau: Rucksack-Silhouette rechts, Schwester links darunter, Bank im Hintergrund = Tiefe.
- Licht: b1 Mittag (kit.L_DAY), b2 ab 1,3 ("all afternoon") dreht auf goldenes Spätlicht (`light`-Property pro Zeit, Set nicht ändern) - die Zeit vergeht ohne Laufen.
- Posen: 0,0 Schwester lächelt; 0,5 Knie wackeln unter dem Gewicht; 0,86 Reveal-Wobble (Rucksack neigt 4 Grad); 1,3 sie zieht den leeren Saft: lautes Röcheln (SFX) trotzdem glücklich; 1,7 hält durch, Daumen hoch zur Kamera. Comedy-Beat: Reveal exakt auf "backpack" (+0 s), 0,3 s Stille danach.
- Schnitt: hart auf Schulhof (Geräusch-Wechsel).

### M1 / M2 / M3 (26,6-28,8, M) Montage "teacher, cops, Dad"
Alle drei auf der Straße vor der Villa-Tür-Attrappe nicht nötig: einfaches Straßenstück, Milliardär links im Bild (Bildrichtung gleich: Bill links, Käufe rechts), Schnitte exakt auf die Wörter: "teacher" endet w1,10 (M1 0-1,2), "cops" w1,59 (M2 1,2-1,75), "Dad" w2,03 (M3 1,75-2,2).
- M1 Lehrerin (`named(mfig.TELLER,"teacher")` mit Brille/Haar abweichend von `lady`; Bauer prüft Lesbarkeit): STATIC fov 36, azim 150 (Über-die-Schulter über Bill, seine Schulter links im Vordergrund), elev 3, dist 20. Posen: 0,0 Bill reicht Bündel, Lehrerin nimmt; 0,35 SOLD (Stempel-Thud); 0,6-1,2 sie fächelt ihm mit einem Ordner Luft zu (3 Wedel, nicht mehr).
- M2 Cop (`mfig.COP`): Untersicht STATIC fov 34, azim 0, elev -6, dist 19; Cop überragt, salutiert und hält eine Tür (`w8.limo` im Hintergrund, Tür nur angelehnt); Posen: 0,0 SOLD, 0,15 Hacken zusammen, 0,3 Salut, Blick starr geradeaus.
- M3 Papa (`kit.DAD`, mit `P_mower`): Aufsicht STATIC fov 40, azim -25, elev 22, dist 24; Papa steht stramm hinter dem Mäher, Schild "$49.99" mit SOLD-Stempel bei w1,85; Tiko winzig im Mittelgrund rechts, Hand vor dem Mund (Reaktion, hält 0,3 s). Papa lächelt gezwungen, Augen weich (er kann nicht anders).
- Schnitt: hart; Musik tense-leicht.

### E01a/b (46,9-49,6, N/S) Abgang und Pointe
- Set: `Town5Dusk` (`street5_v4b_dusk`). E01a (0-1,4): Totale STATIC fov 44, azim 30, elev 4, dist 32: Umzugswagen fährt aus dem Bild nach rechts, Bills Kabine hell erleuchtet, Straße leer, Grillen. Kein Mensch sonst im Bild (die ganze Straße hat Null-Schilder -> wortlose Bestätigung: Tikos Schild hell oben links, andere $0).
- E01b (1,4-2,7): Nahaufnahme Bill im Seitenfenster der Kabine, STATIC fov 30, azim -25, elev 2, dist 13,1, aim face-0,7. Er sitzt allein, fahles Kabinenlicht, Blick geradeaus. Das Schild rollt von "$9,999,999,999" ohne Zwischenwerte zurück und steht bei "Three" (w1,85 = 48,75 s) auf "$3" - Punch-in (zoom 0,70, snap 0,14) auf den Moment, dann **nichts bewegt sich** 0,4 s, Blip nach "dollars" (w2,5).
- Posen: Bill senkt den Blick bei "night", die Mundwinkel unten, ein kurzes Blinzeln; kein Extra-Zucken.
- Schnitt: Standbild -> Ende.

## Paket B - Schule, Oma, Villa, Rathaus

### S02a / S02b (15,4-18,5) Schulhof
- Set: `stages.SchoolShot` (Hof mit Zaun). S02a (0-1,6, M): Totale STATIC fov 44, azim 20, elev 12, dist 30: Kapitäne zahlen Kindern ("1 COOKIE", "$2"), SOLD-Stempel, Kinderkette bildet sich; Tiko klein am Zaun links hinten mit $0, ein Kind dreht den Kopf weg von ihm. Blickrichtung des Bilds: rechts zu den Käufen, Tiko steht links am Rand = ausgegrenzt. Vordergrund: Zaunstäbe unscharf.
- S02b (1,6-3,1, H): MICRO_DRIFT 0,4 °/s, fov 30, azim 160 (Kamera hinter dem Kind, sein Hinterkopf + Daumen im Vordergrund links), elev 2, dist 15, aim Tiko-Gesicht-0,7 (Tiko rechts im Bild, Gesicht 0,38). Posen (w ab 1,6): Kind zeigt Daumen hoch (zu Käufern) dann bei "broken" (w2,61 = 17,6 s) Daumen runter (0,15 s Schnellen), Tiko hält 0,4 s ganz still, dann ein langsames Blinzeln, Mund nur leicht schief (nicht traurig - resigniert).
- Licht: heller Schulhof, kühler Himmel. Kein Gehzyklus: das Kind steht stehen, dreht sich nur.
- Schnitt: hart auf Wohnzimmerwärme (Licht-Kontrast).

### G01 (18,7-21,5, M) Spieluhr, Saat 1
- Set: Omas Wohnzimmer, neu klein auf `world4.room_day` (neuer `set_name` "ep9_oma_v1"): Regal, Sessel mit lila Strickzeug (nur hier Lila), Teppich, Stehlampe; Spieluhr (`P_musicbox`) auf dem Regal, warmes Fensterlicht.
- Kamera: PUSH_IN reine Dolly (Azim fest), fov 34 / azim 10 / elev 4, dist 24 -> 13 (push 0,45), aim wandert von Regal (y WY+9) auf Box. Vordergrund links: Pflanze/Lampe unscharf (Tiefe), Hintergrund: Sessel + Strickzeug.
- Beat: w0,84-1,1 "zero" -> $0-Schild poppt über der Box; w1,8 (=20,5 s) erstes warmes Aufleuchten (0,4 s, Glow +25 %, Spieluhr-Motiv 4 Töne); danach ruhig.
- Posen: niemand im Bild; Tikos Silhouette unscharf im Sessel? Nein, Raum leer, Uhr tickt.
- Schnitt: Match-Cut auf die Form der Spieluhr -> G02a Makro.

### G02a / G02b (21,7-23,8, H) Oma + Tiko skeptisch
- G02a (0-1,25): Detail/Nah STATIC fov 26, azim -10, elev 6, dist 15, aim Spieluhr-Höhe: Spieluhr in Omas Händen vorn, **Omas Gesicht in der oberen Bildhälfte** (Gesicht 0,28 von oben), Lila Strickjacke sichtbar. Bei "priceless" (w0,62-1,16, 22,3-22,9 s) Schild $0 leuchtet warm 0,5 s (kein Text), Oma streicht über den Deckel; w1,05 zwinkert sie in die Kamera (zu Tiko).
- G02b (1,25-2,1, Nahaufnahme Tiko skeptisch): EMOTIONAL_LOCK fov 28, azim 15, elev 2, dist 14,0, rate 0,2; Tiko nimmt linke Bildhälfte, Blick geht nach links (zu Oma, off), Gesicht 0,38. Posen: 0,0 eine Braue hoch, Mund seitlich; 0,45 bei "Grandma's" Augen schmal; 0,7 bei "weird" Augenrollen nach oben rechts, Kopf kippt 5 Grad; Ende: halber Seufzer. Comedy-Beat: 0,3 s Pause nach Omas Zwinkern, **dann** Tikos Blick.
- Licht: warm (Schlüssel 2700 K), Rim am Haar.
- Schnitt: hart, Licht wird kühl/golden (Villa).

### B01 / B02 (24,0-26,4, M) Milliardär zieht ein
- Set: `w8.Villa` (Tag, `kit.L_DAY`), Tor `gate`. B01 (0-1,3): HT STATIC fov 38 / azim 25 / elev 3 / dist 24: Bill im rechten Vordergrund steigt aus Limo/Auto, Villa nur Hintergrund (Handlung dominiert), Umzugswagen links hinten, ein Möbelpacker steht mit Goldstuhl. Sein Schild läuft **aus dem Bild nach rechts** ("$9,999,999,999,999,999"), Blick von Bill zur Kamera-links.
- B02 (1,3-2,4): N STATIC fov 30 / azim -10 / elev 2 / dist 13,1, Bill fächert ein Geldbündel vor sich, Augen über den Scheinen, Grinsen (meme "money"), Punch-in (zoom 0,70) bei "Buying" (w1,75 = 25,75 s), Geldrascheln.
- Posen: B01 Bill streckt sich, atmet ein, öffnet die Arme (er besitzt die Straße); B02 0,0 Blick wandert von links nach rechts über die Häuser, 0,45 Brauen hoch, 0,6 Bündel hoch.
- Schnitt: hart.

### B06 (28,9-29,7, N) Bürgermeister
- Set: `w8.Hall` (Rathaus, am Tag: `night=False`-Variante bzw. Licht auf `kit.L_DAY`, neuer `set_name`), MAYOR (`cast_ext.CAST["mayor"]`). STATIC fov 36 / azim -15 / elev -4 / dist 22, Mayor auf der Treppe oben, Bill unten links halb im Anschnitt (Tiefe), Geldkoffer wandert hoch. Posen: 0,0 Mayor streckt zögernd die Hand, 0,3 nimmt Koffer, 0,5 SOLD-Stempel bei "mayor" (w0,68 = 29,6 s), er tippt dem Zylinder zum Dank.
- Schnitt: hart auf Park.

## Paket C - Park

### P01 (29,7-31,3, M) Bagger gegen den Spielplatz
- Set: `w8.Park`-Tag, neuer `set_name` "ep9_park_day_v1", Schaukel (`P_swing`), Bagger (`P_dozer`), Schild "PARKING - PRIVATE". Kamera MICRO_DRIFT 0,6 °/s, fov 40 / azim 165 / elev 3 / dist 40, aim Bagger-Mitte. Bildaufbau: Schaukelgestell groß im Vordergrund, Tiko als Silhouette auf der Schaukel (Rücken zur Kamera, links), Bagger rollt vom Hintergrund heran und wird größer, Schild rechts. Blick: Tiko zum Bagger.
- Posen: Tiko sitzt, Beine hängen, kleiner Ruck der Schaukel beim Sehen (ein Pendelausschlag, nicht mehr); Bagger fährt gleichmäßig 5 Einheiten/s. Licht: Tag, Bagger gelb.
- Schnitt: hart (Bills Blick).

### P02a/b/c (31,5-33,5, H) "Freebie!" - drei Perspektiven
- P02a (0-0,9, 31,5-32,4): HN STATIC fov 36 / azim 15 / elev -3 / dist 22: Tiko sitzt auf der Schaukel (Gesicht 0,38), Bills Schulter + Kopf im linken Vordergrund (Rücken, schaut zu Tikos Schild). Posen: Bill dreht den Kopf, entdeckt $0 bei "tag" (w0,7), Brauen steigen.
- P02b (0,9-1,35): N STATIC fov 28 / azim -20 / elev 0 / dist 14,0: Bill Gesicht, Nahaufnahme; zum Wort "Zero?" (w0,96-1,33) Brauen oben, Mund formt "Oh", Augen werden gierig.
- P02c (1,35-2,0): HT STATIC fov 40 / azim 160 / elev 3 / dist 21, **Tiko starr im Vordergrund (Rücken, Hinterkopf, Schaukel hält still)**, Bill dahinter Arme breit, Lachen zeigt aufs Schild (Kontrast: Tiko unbewegt). SFX: Lacher bei "freebie" (w1,6 = 33,1 s).
- Comedy: der Auslöser (Schild) wird in P02a gezeigt, die Reaktion (Gier) in P02b, die Pointe (Lachen) in P02c von hinten -> drei Blickpunkte, jede 0,5-0,9 s.

### P03 (33,7-34,9, M) Bläser - nur das Werkzeug
- D/N EMOTIONAL_LOCK fov 30 / azim 170 / elev -8 / dist 12: Kamera hinter Bills Hüfte, Blick durch die Düse über Bills Arme zu Tiko winzig auf der Schaukel (Tiefe). Der Bläser (`P_blower`) wird in die Hände genommen, Bills Gesicht im Profil ganz oben im Bild (0,25 von oben) mit schiefem Grinsen. Anlassen bei "blower" (w0,78 = 34,5 s): Düse zuckt, erster Schein sprüht, Motor.
- Keine Hook-Wiederholung: kein Geldsturm, kein Mittelschuss von hinten/Tiko-Schulter.
- Schnitt: hart auf P04a.

### P04a (35,1-36,1, H) "The zero didn't move"
- N STATIC fov 30 / azim 0 / elev 4 / dist 13,1, aim face-0,10*H: Tiko Gesicht + $0 darüber in einem Bild; Scheinbündel treffen ihn und prallen ab (Brust, Schulter), er zuckt und hält die Augen zu.
- Schild: Slot-Rattern (hier und nur hier): Geisterziffern "$1"/"$5" alpha 0,35 flackern 0,5 s und federn zurück, nie ein Wert über $9; letztes Bild vor "move" (w0,75 = 35,85 s) ist immer "$0". Ein Schein segelt ab und fällt.
- Posen: 0,0 Augen zu, zieht Schultern hoch; 0,35 Blinzeln, schaut zum Schild (Augen nach oben); 0,75 "move" Augen wieder auf Bill, Mund bleibt klein offen; Blick in die Kamera nicht.
- Schnitt: hart auf Tiko (selbe Achse, kleinerer Winkel -> Aha).

### P04b (36,3-38,0, S) "Then it clicked" - Nahaufnahme
- N PUSH_IN fov 26 / azim -12 / elev 3 / dist 15,2 (push 0,12), aim face-0,10*H (Gesicht 0,40): Hintergrund unscharf Park + herabsinkende Scheine. Posen: 0,0 Tiko schaut leer vor sich; 0,33 "clicked": Augen weiten sich, Pupillen gehen nach oben links, Brauen steigen, kleines "O"; 0,6 Atemzug; 0,76 "Grandma's": Weiche (0,4 s) auf Spieluhr-Makro (`P_musicbox`, $0 warm strahlend, Spieluhr-Motiv, wie G02a) und Zwinkern-Standbild von Oma schemenhaft im Hintergrund; Ende 1,7 auf der Spieluhr.
- Schnitt: hart vom Standbild der Spieluhr auf P06 (Licht wechselt zu warm).

### P06 (38,2-41,1, S) "no number is big enough" - Nahaufnahme von unten
- Eine Einstellung, 2,9 s: EMOTIONAL_PUSH_IN fov 26 / azim 10 / elev -12 / dist 15,2, push 0,2, Rate 0-0,3 °/s. Tiko steht aus der Schaukel auf (beginnt Gesicht bei 0,52 von oben, steigt auf 0,35 - nie unter 0,62). Hinten Himmel, warmes Rimlicht um Haar, Scheine schweben unscharf. $0 oben im Bild leuchtet sanft warm.
- Posen: 0,0 Kopf gesenkt, Atem; 0,3 Kinn hoch, Augen fest; 0,8 bei "worthless" ein knappes Kopfschütteln (klein); 1,5 "no number" Blick geht nach links zu Bill (off-frame); 2,3 "big" Kinnlinie hart, Brauen ruhig; 2,47 "enough" nichts bewegt sich, Schild pulsiert 1x warm (Hit-Ton, Musik stop 0,3 s). Schilder bleiben in konstanter Größe.
- Schnitt: hart.

### P07a/b (41,3-42,9) "I sat on my swing and said no"
- P07a (0-1,0, H): HN STATIC fov 34 / azim 5 / elev -4 / dist 20: Tiko lässt sich demonstrativ auf die Schaukel fallen (Schaukel schwingt einmal aus), verschränkt die Arme (hold ab w0,6). Hintergrund: Bagger groß, verschwommen. Posen: 0,0 steht; 0,3 Drehung; 0,5 setzt sich; 0,8 Arme verschränken (festes Anhalten, keine Nach-Zucker).
- P07b (1,0-1,6, S): Nahaufnahme STATIC fov 28 / azim -8 / elev 0 / dist 14,0, Gesicht 0,38: ruhiger Blick geradeaus, Kopf bewegt sich ein Mal langsam von links nach rechts bei "no" (w1,44 = 42,7 s). Hinter ihm: Bagger bremst (Nick der Schaufel, Staubwolke), 1 m vor ihm, SFX Bremse.
- Schnitt: hart.

### P08a/b/c (43,1-46,7, H) Kaskade
- P08a Papa (0-1,45): HN STATIC fov 36 / azim -10 / elev -3 / dist 22; Papa mit Mäher (`P_mower`) am Parkrand, Schild "$49.99 SOLD". w0,68-1,06 "dropped": SOLD-Aufkleber löst sich und fällt, Ziffern fallen schnell herab, steht bei "zero" (w1,2) = $0. Posen: 0,0 verspannt, Lächeln fixiert; 0,7 Augen blinzeln, Schultern lösen sich; 1,2 Hand lässt den Mäher los (Motor stirbt), er sieht Tiko an (Blick raus links); 1,4 ein stilles Nicken.
- P08b Baggerfahrer (1,45-2,7): HN STATIC fov 34 / azim 170 / elev -6 / dist 20; Fahrer in offener Kabine, Schild SOLD fällt ab bei "guy's" (w2,39 = 45,5 s), $0. Posen: nimmt den Helm ab, zieht den Zündschlüssel, Dröhnen bricht ab; Stille 0,2 s.
- P08c Totale (2,7-3,6, = 45,8-46,7): fov 50 / azim 20 / elev 24 / dist 25,7, STATIC: Park voller Figuren (Lehrerin, Cop, Mayor, Passanten, Schwester + Kind, Dad hinten), Kette von Schildern kippt in ~0,4 s als Welle von hinten (Straßenrand) auf Tikos Schaukel zu -> "wie Dominosteine", Tiko mittig ruhig auf der Schaukel (Gesicht noch im Bild oben 0,30), Bill alleine im Vordergrund mit Bläser, Schild unverändert groß. Musik epic -> warm.
- Schnitt: harter Schnitt in die Nacht (E01a).

## Übergabe
- **bw-animation** (Absicht je Figur): im Plan pro Shot unter "Posen" mit Zeit relativ zum Shotanfang in Sekunden. Kernbögen: Tiko Z0 hoffend -> resigniert; G02b skeptisch-amüsiert; P04a erschrocken -> P04b erleuchtet; P06 gelassen entschlossen; P07 stur; P08 reglos-ruhig (nur Reaktionen der anderen). Oma G02a: zufrieden, zwinkert genau 1x. Bill: Z-Mitte gierig (B02, P02), P08c einsam - bei E01b leer/still. Papa: M3 gezwungen froh, P08a erleichtert.
- **Hauptsession** (Kamerawerte): Spalte "Modus" der Übersicht; `cinecam.compose` nur für Gruppen (S02a, P08c, E01a). `cinecam.qc` je Segment; Aim-Höhen per `cam.world_to_screen` prüfen (Gesichter <= 0,62 Bildhöhe).
- Neue Requisiten (klein): `P_mower`, `P_van` (A); `P_musicbox`, Omas Zimmer-Zubehör (B); `P_swing`, `P_dozer`, Parkschild (C). Alles neue Sets mit **neuem** `set_name`.

## Risiken
1. Zu viele kurze Setups (34): jede Szene muss in der Vorschau 1 Impuls tragen; M1-M3 sind 0,45-1,2 s - Rhythmus nach der echten Adam-Aufnahme (t9.py) prüfen.
2. Bagger, Schaukel und Oma-Zimmer sind neu; Park-Tag-Licht und Lila-Verbot (nur Oma) prüfen.
3. P08c Domino-Welle und S01b Lichtwechsel brauchen saubere Overlay-Zeiten; sonst vereinfachen (Welle als Zwei-Cut).
4. Kürzungskandidat bei Längenüberschreitung: S01a/b (Schwester), danach R01a.
