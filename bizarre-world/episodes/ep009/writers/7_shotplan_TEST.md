# EP009 Shotplan TEST (Studio-Probe, Entwurf) – nur R01, S01, S02 (die 3 Shots nach Z0)

Status: **Entwurf**, Probe, nichts gerendert, kein Code geändert. Grundlage: STORYBOARD V3, Skript V2, KAMERA.md, REGELN L5–L7.
Zeiten nach Storyboard V3 (werden von `t9.py` nach der Aufnahme neu getaktet). Winkel/Distanzen sind Planwerte und müssen vor dem Einbau per `cam.world_to_screen` und `cinecam.qc` geprüft werden. Distanzrichtwert: `dist_for(12,35°,0.70) ≈ 27`.

Kontext: Z0 (6,9–8,5 s) ist Tiko allein an der Haltestelle, Totale/Halbtotale, Emotion. Danach wechselt der Beat von Gefühl zu Regel-Erklärung, deshalb **harter Schnitt** in R01.

| Feld | R01 | S01 | S02 |
|---|---|---|---|
| Zeit / VO | 8,5–11,2 s „Pay someone's price, and they're yours for a day.“ | 11,6–16,3 s „My sister sold herself for a juice box. She carried a kid's backpack all afternoon.“ | 16,3–19,7 s „At school, nobody picks the free kid. 'Free stuff's usually broken.'“ |
| Gewicht | mittel (Regel, Erklärung) | mittel, Pointe am Ende hoch (Rucksack) | hoch (emotionaler Kern: Tiko wird abgelehnt) |
| Größe | Halbtotale bis Totale (Bus, Frau, Fahrer lesbar) | Zweier-Einstellung (Kind + Schwester), danach Nahe auf Schwester mit Rucksack | Totale (Schulhof) auf Nahe/Halbnahe (Tiko am Zaun) |
| cinecam | `DYNAMIC_TRACKING` seitlich dem Bus, Lead Room, gedämpft, dann `ESTABLISHING` 1,5°/s auf den Bus; Distanz ≈ 38, Brennweite weit (fov ≈ 40°), Azimut ≈ 70° (Seitenansicht), Rate 0–1,5°/s. Kein Orbit. | Segment 1 (11,6–13,6): `MICRO_DRIFT` 1°/s, Distanz ≈ 24, fov 35°, Azimut ≈ 35°. **Schnitt** bei Schlürfen/Rucksack. Segment 2 (13,6–16,3): `DYNAMIC_TRACKING` Seitenfahrt hinter der Schwester, Distanz ≈ 22, fov 35°, Azimut ≈ 90°, Lead Room nach vorn. | Segment 1 (16,3–18,0): `ESTABLISHING` 1,5°/s, Totale, Distanz ≈ 40, fov 40°, Azimut ≈ 20°. **Schnitt** auf Segment 2 (18,0–19,7): `EMOTIONAL_PUSH_IN` 0,3°/s, Distanz ≈ 30 → 24, fov 35°, Azimut ≈ 15°, Tiko füllt ~70 % der Höhe. |
| Bildaufbau | Frau links Mitte, Busfahrer im Busfenster rechts Mitte, Preis „$15“ über der Frau (konstante Schirmgröße). Blick: Frau zum Fahrer, Fahrer nach unten aufs Geld. Vordergrund: Haltestellenmast/Bank unscharf-nah am Rand. Hintergrund: wartende Passanten mit Schildern, Straße, Bus füllt die Mitte. Untertitelzone (unteres Drittel): nur Straße/Asphalt, keine Gesichter. SOLD-Stempel im oberen Drittel. | Kind (rechts, Saftschachtel in der Hand) reicht der Schwester die Box (links). Blicke: Schwester auf die Box, Kind auf Schwester. Schild „1 JUICE BOX“ über der Schwester, Köpfe im oberen Bilddrittel. Vordergrund: Zaun/Pflanzkübel am Rand. Hintergrund: Spielplatz mit Kindern. Segment 2: Schwester von hinten-seitlich, schleppt Riesen-Rucksack in der Bildmitte, Rucksack ist größer als sie (komisches Größenverhältnis), Gesicht hoch im Bild. Untertitelzone: Boden und Rucksack-Unterteil. | Segment 1: Kapitäne links mit Geld und „1 COOKIE / $2“-Schildern, SOLD-Stempel, Tiko klein rechts am Zaun im Mittelgrund, Schild $0. Segment 2: Tiko mittig leicht rechts, Kopf bei ~35 % Bildhöhe von oben (außerhalb der Untertitelzone), Blick nach links-unten zu den Kindern, die gehen; im Hintergrund unscharf ein Kind, das mit Daumen runter weggeht. Vordergrund: Zaunlatten, die Tiko leicht einrahmen (Isolation). Untertitelzone: Boden/Zaunfuß. |
| Licht / Stimmung | Tageslicht, neutral-kühl, klare Straße. Preisschilder gelb-warm als Akzent. Musik leicht, matter-of-fact. | Heller, warm, verspielt-komisch. Sonne seitlich, weiche Schatten. | Sonne kühler, flacher; Tiko leicht in Schatten des Zauns (Vignette sanft). Stimmung deadpan, dann traurig. Musik warm leise. |
| Schnitt hinaus | **Harter Schnitt** (neue Regel-Beispiel, neue Figuren). Bus-Wendung gibt Bewegungsrichtung links→rechts vor. | **Bewegungs-Schnitt**: Schwester läuft rechts aus dem Bild, Schulhof-Totale beginnt mit Bewegung rechts→links ins Bild. | **Harter Schnitt** auf Oma-Wohnzimmer G01 (Beat- und Farbwechsel kalt → warm). |

## Begründung je Shot
- **R01:** Regel muss in 2,7 s lesbar sein. Weite Seitenansicht zeigt Handlung (Zahlen, SOLD, Bus wendet) ohne Gesichtszwang. Tracking statt Orbit, weil sich der Bus bewegt. Die Bildrichtung des Wendens bleibt konstant (Richtungsumkehr unter 0,5 s ist verboten).
- **S01:** Zwei Beats (Tausch, dann Rucksack) mit eigener Größe. Beim Beatwechsel wird geschnitten, nicht gedreht. Komik kommt vom Größenverhältnis Rucksack/Schwester; Preisschild behält konstante Schirmgröße.
- **S02:** Emotionaler Kern der Welt-Erklärung (Tikos Isolation). Totale zeigt den Kontrast (Kinder werden gekauft), dann Push-in auf Tiko (L6: Emotion = PUSH_IN, 0–0,5°/s). Zaun als Vordergrund bringt Tiefe und Einsamkeit. Gesicht über der Untertitelzone.

## Übergabe an bw-animation (Fühlen / Tun)
- **R01:** Frau: gelassen, zahlt routiniert, nickt. Fahrer: kurz überrascht, dann willenlos, tritt aufs Gas, wendet. Passanten: schauen unbeteiligt auf ihre Schilder.
- **S01:** Kind: stolz, reicht die Box. Schwester: begeistert, schlürft, geht gehorsam mit großen Schritten, gebeugt unter dem Rucksack. Komik durch Ernst.
- **S02:** Kapitäne: selbstsicher, bezahlen beiläufig. Kinder: freuen sich über Cookie, gehen. Tiko: still, hofft kurz, Schultern sinken, schaut zum Boden; ein Kind zeigt Daumen runter, Tiko reagiert nur mit kleinem Blinzeln.

## Risiken
- R01 und S01 sind wiederverwendete Renders (H1, H5) mit alter Kamera: Einstellungsgrößen/Bewegung passen evtl. nicht zum Plan. Entweder neu mit cinecam rendern oder Plan anpassen.
- Alle drei Shots hintereinander sind Tafel-/Welt-Erklärung, Gefahr eines gleichförmigen Rhythmus. S02 setzt mit Push-in bewusst den Kontrast.
