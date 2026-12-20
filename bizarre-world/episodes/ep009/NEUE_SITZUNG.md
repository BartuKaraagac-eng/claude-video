# Übergabe für die nächste Sitzung – EP009 „Free to a Good Home“ (Stand 19.12.2026)

**Auftrag der nächsten Sitzung:** nur die bestmögliche Umsetzung von EP009: individuelle Charakteranimation, Gesichtsausdrücke, Kameraführung,
Comedy-Timing, visuelles Storytelling. Das Skript ist **final und freigegeben** (`writers/4_skript_V6.txt`, 217 Wörter). Keine Story-Diskussion mehr.

## Zuerst lesen (in dieser Reihenfolge, nicht mehr)
1. `HANDOFF.md` (kommt automatisch über CLAUDE.md), 2. diese Datei, 3. `STORY.md` (Logik und Regie-Pflichten), 4. `playbook/ANIMATION_STAND.md`,
5. `playbook/REGELN.md` Teile K, S, L (Rest nur bei Bedarf). Nicht neu analysieren, was dort entschieden ist.

## Produktionsstand
- Skript V6 final. **Nächster Schritt liegt beim Nutzer:** ElevenLabs-Vertonung (Adam, `eleven_v4`, danach ×1,20 genau einmal). Der Nutzer liefert die Audiodatei.
  Ohne diese Datei: **keine Animation, kein Storyboard, kein Render.** Auch den falsch gesungenen Papa-Gesang (siehe STORY.md) muss der Nutzer liefern oder freigeben.
- Die gesamte alte Vollvorschau (`out/preview/EP009_full_LQ.mp4`, `act9a/b/c.py`, `hk9r.py`) gehört zur **alten, verworfenen Story**. Teile (Figuren, Sets,
  Signature, Systeme) sind nutzbar, einzelne Shots meist nicht. Vor dem Storyboard Shot für Shot prüfen, nichts annehmen.
- Nichts committet seit d1cea7e; alle EP009-Dateien dieser Sitzung liegen nur im Arbeitsbaum. Commit/Push nur mit ausdrücklichem OK des Nutzers.
- ElevenLabs-Credits: zuletzt ca. 85 Zeichen, Reset 27.12.2026. Nichts erzeugen.

## Ablauf nach Eintreffen der Audiodatei
1. `vo-import`/Timing aus der echten Datei, Wortzeiten prüfen. 2. Shotplan und Storyboard **auf die echte Stimme** timen (Länge ≈ 60–66 s).
3. Pro Szene **einzelne Regie** statt Standardlauf: Absicht der Figur, Pose-zu-Pose, Gesicht, Blick, Gewicht, Reaktion der Zuhörer, Comedy-Takes.
4. LQ-Vorschau (`--draft 0.35`), ansehen und prüfen, dann `bw-qc` nur gezielt, dann Nutzer-OK, dann Final-Render. Vorschaubogen vor jedem vollen Render.

## Kreative Regeln, kurz (Details in REGELN.md)
- K: eine Folge, eine Regel, Unwahrscheinliches im ersten Bild, Tikos Problem bis 8 s, Impuls alle 3–5 s, keine Moral, kein generischer KI-Ton, logische Wendung aus Saaten.
- S: Erste Zeile „In this BIZARRE world, …“ mit Signature M und Sting (`engine/signature.py`, `audio2.signature_sting()`).
- L1–L10: life2 + cinecam + acting in jeder Szene, Arme nie im Körper, Kamera dient der Geschichte, A/B nur mit gleicher Kamera.
- Nutzerwünsche: Emotion über Nahaufnahmen, Bildaufbau nach der ganzen Aktion, weniger Automatik, mehr Handschrift pro Szene; trockener Humor wird ernst gespielt.
- Fest: Lila nur für Oma. Figuren-Designs gesperrt. Keine Markennamen. Keine QC-Schwellen ändern, nur um Warnungen zu löschen.
- Ehrlichkeit: nie behaupten, etwas sei gelaufen oder geprüft, wenn nicht. Animation nur beurteilen, wenn Bewegung wirklich angesehen wurde (nicht nur Standbilder).

## Technische Kurzhinweise
- `python3 bw.py ep009 render <Shots> --procs 4 --draft 0.35`; Final ca. 2,5 s/Frame mit 4 Prozessen. Kamera vorher mit `cam.world_to_screen` prüfen.
- Neues Set braucht neuen `set_name`. Render-Warteschlangen müssen fertige Shots überspringen. Backups vor Änderungen.
- Bekannte Fehlerarten aus der alten QC (gelten weiter): Sohlen flackern im Sitzen, Aufstehen ohne Gewichtsverlagerung, fehlendes Kopfschütteln bei „no“,
  Objekte, die Schilder oder Gesichter kreuzen, zu kleine Figuren in Totalen.

## Audio-Eingang vom 19.12. (lokal in `vo/eingang_19_12/`, NICHT committet, Stimmproben)
- `adam_erzaehler_roh_85s.mp3`: Adam („Dominant, Firm“), eleven_v4, **roh, ohne ×1,20**, 85,3 s, −17,3 LUFS, Peak −1,2 dBFS. Mit ×1,20 einmal ≈ 71 s,
  also **über dem Ziel 40–60 s** (≈ 3,05 Wörter/s gesamt). Entscheidung offen: Text kürzen (siehe STORY.md „Offen“) oder Länge akzeptieren.
- `fish_6_8s.wav` (6,83 s) und `fish_2_0s.wav` (2,00 s): Fish-Audio-Dateien, beide mit Peak 0,0 dBFS (evtl. übersteuert, prüfen), −12,3 / −10,4 LUFS.
  **Noch nicht abgehört oder per ASR zugeordnet.** Vermutung: 6,8 s = Papa-Gesang, 2,0 s = Wort „BIZARRE“ (2,0 s ist länger als die geplanten 0,6–1,0 s, müsste gekürzt werden).
- Die Dateien liegen nur in dieser Container-Sitzung. In einem neuen Chat muss der Nutzer sie erneut hochladen, sonst sind sie weg.
- Für Wortzeiten: lokales ASR `scratchpad/asr2` (sherpa-onnx zipformer) und Skript `scratchpad/ttsrun/align.py` (erwartet Satz-WAVs plus `sentences.json`; für eine Gesamtdatei anpassen).

## Produktionsstand 19.12.2026 abends (Masterprompt-Durchlauf)
- **Ton:** `vo9.py` baut aus der Adam-Rohaufnahme (×1,20 einmal) die Zeilen `vo/V01..V43.mp3`, setzt das eigene „BIZARRE“
  (0,87–2,53 s) und Papas Gesang `vo/VSING.mp3` (67,05–70,05 s) ein. Zeitachse: `vo/master.json`, Gesamtlänge 76,39 s.
  Wortzeiten: `vo/lines_adam_roh_wortzeiten.json` (Spracherkennung + Abgleich, 12 von 217 Wörtern interpoliert).
- **Shots (30, 76,8 s):** `v6base.py` (Besetzung, Gesichter, Requisiten, Helfer), `v6a.py` (H1–Z1 Straße), `v6b.py` (K1–B2 Küche,
  P1–P3 Villa), `v6c.py` (C1–V2 Einkäufe, Dino, Vulkan), `v6d.py` (V3–E1 Villa-Garten abends, E2–E4 Küche nachts). Registry `shots.py`.
  Alte Story: `shots_oldstory.py`, `episode_oldstory.py`.
- **Ton-Konfiguration:** `episode.py` (V6): jede Zeile an ihrem Aufnahmezeitpunkt verankert, SFX an Wörtern, Musik pausiert beim Gesang.
- **Geprüft:** nur Standbilder (Bögen im Scratchpad), noch keine Bewegung, kein Gegenhören von Schnitt/Gesang.
- **LQ-Vorschau fertig (19.12. spät):** `out/EP009_V6_LQ_Vorschau.mp4` (klein: `_klein.mp4`), 76,8 s, −19,5 LUFS, keine Tonlücken,
  Spracherkennung bestätigt die Reihenfolge (BIZARRE, Gesang vor „Dad bought me too“, Schluss). An den Nutzer geschickt, **wartet auf OK**.
- **Nächster Befehl nach OK:** Vollrender (`render all --procs 4`, braucht QC-Freigabe oder `--no-qc` mit OK), dann `post`, `check`, `deliver`.
  Vollrender erst nach OK. 4K: r3d2 rechnet fest in 1080×1920; nativ 4K ist ungetestet.

## Korrekturrunde nach Nutzerkritik + Final-Render (19.12.2026 nachts)
Der Nutzer hat die V6-LQ-Vorschau kritisiert und den finalen Render freigegeben („Fange mit der endgültigen Folge an … fixe nebenbei diese Punkte“).
Backups vor der Runde: `scratchpad/bak_v6_r2/` (nur in dieser Sitzung).
- **Kamera allgemein:** `v6base.cam()` macht aus SLOW_ORBIT jetzt STATIC (keine Dauerdrehung). Tags weichen einander aus (bis 6× um 1,5 nach oben, sonst weggelassen).
- **S3 Rucksack:** „LOCKED“-Aufkleber solange gezogen wird, „ORDERS CAN'T BE UNDONE“ als Bildschirm-Sticker; nach dem Loslassen fällt der Rucksack mit Schwerkraft zu Boden (kleiner Aufprall).
- **Z1:** weniger Kopfraum (Ziel WY+8,8). **H2:** ruhiger, kein Orbit.
- **B1:** Bill hält sichtbar einen Geldschein (`P_cash`), der an Papa übergeht.
- **C2:** Becherstapel unter Papas Gesicht. **D1:** Dino nicht mehr abgeschnitten. **Dino:** sitzt jetzt an den Händen (`grip()`: Mittel der Hände
  bzw. die höhere Hand, wenn eine Hand Bill festhält), Neigung und Schwanken.
- **D2:** Telefon am Ohr. **V1:** tiefe Totale, dann Push-in auf den Vulkan; Quittung größer.
- **V6 (Konfrontation, neu):** Bill will dem Arbeiter zahlen, Papa und Tiko halten seine Arme, Dino bleibt über den Köpfen. Kamera: über die Schulter des Arbeiters
  (azim BILL_YAW−12, elev 16, dist 26; per Umgebungsvariable `V6A` testbar), dann „FULL PRICE?“-Nahaufnahme, dann Punch-in auf Tiko zur Order.
- **V7:** Lava erreicht sichtbar den Pool („TSSSSS!“), Freigabe, FREE-Stempel. **E1:** Dino fällt flach, Blick, Rennen (Tracking).
- **E1H (neu):** Ankunft in der Küche, „5:58 PM“. **Küche:** neues Party-Set `ep9_kitchen_party_v1` (Lampe höher), Kuchen zwischen den Figuren,
  Kamera frontal mit elev 9–10, damit Gesichter über dem Kuchen bleiben. **E4:** Kerzen-Einstellung im Profil (azim 42), dann Push-in auf Tiko.
- **Geprüft:** Standbild-Bögen (r1–r5) und LQ-Bewegungsstreifen von V6, V7, E1 (je 5 Bilder/s). Kein bw-qc-Agent (Budget, keine Subagents).
- **Final-Render:** `python3 bw.py ep009 render all --procs 4 --no-qc` (nativ 1080×1920, ≈ 3 s/Frame). 4K nicht gemacht: r3d2 rechnet fest in 1080×1920.
- **FINAL GELIEFERT (19.12. nachts):** `out/delivery/` (4 MP4, SRT, Stems, Code-ZIP, Kontaktbogen, QC-Bericht `EP009_QC_Bericht.md`), 76,83 s,
  1080×1920, −19,5 LUFS, keine Tonlücken. `check` = FAILED nur wegen vo-qc (10 Zeilen der echten Adam-Aufnahme, nicht ohne Neuaufnahme behebbar).
  Alte Lieferung (falls vorhanden) als `out/delivery_alt_*`. Nichts committet.

## 20.12.2026 – Master Production Upgrade (vollständige Korrektur)

Neue, wiederverwendbare Systeme (Engine):
- `engine/continuity_qc.py` + `bw.py epNNN continuity [shots]`: prüft JEDES Bild (30 fps) ohne Rendern.
  - Prüft auf: TELEPORT, POP-IN/OUT, IN-SET (Körperpunkte in Set-Boxen), BODY-OVERLAP (V2: Rumpf-Quader und Kopf-Zylinder).
  - Ausgabe mit Zeit, Frame, Objekt und Schwere. Gewollte Ausnahmen pro Shot über `continuity_ok`.
- `kit.top_mount` (Hut auf dem höchsten Punkt der Frisur oder Kappe) und `kit.back_mount` (Rucksack am Rücken inkl. Haare).
- `kit.route` (Wege um Hindernisse).
- `kit.reach_pose` / `apply_handovers` (Arm-IK): ein Shot definiert `handovers()`. Die Figuren treten heran, drehen sich zum Übergabepunkt, die Hände treffen sich, und den Rest gleitet das Objekt über 6 Frames.
- Beim Kontakt mit dem Boden stehen alle Figuren 0,015 über dem Boden. Vorher lagen die Sohlen genau in der Bodenebene, was Flackern verursachte.
- `acting._m_pose`: kein Ruck im ersten Frame mehr.
- `core.ACTIVE` und `v6base.Face`: Die Kamera folgt geglättet dem Gesicht, die Augen liegen auf dem oberen Drittel.
- Preisschilder werden stufenlos nach oben verdrängt. Vorher sprangen sie in 1,5-Einheiten-Stufen, das war das Text-Flackern.

EP009-Fixes:
- Passanten: eine Richtung, feste Abstände, Abstand zu Fassade und Türpfeilern, gehen HINTER stehenden Figuren um sie herum.
- Rucksack hinter der Schwester mit Gurten; Hut auf der Kappe, von Papa geworfen; Saft, Geld und Karte gehen von Hand zu Hand.
- Handy wandert in die Jackentasche; Lava liegt auf dem Kegel; Dino-Griff und Fall mit Schwerkraft.
- In V6/V7 stehen Papa und Tiko weiter von Bill weg, die V7-Kamera ist auf 0° gestellt.
- E1: Wege um Bill herum; E1H: Wege hinter dem Tisch, Blick erst nach dem Laufen; Tiko 0,5 vom Tisch weg (E3).
- D2-Weg von der Fassade weg; die Kassiererin steht nicht mehr im Türpfeiler; Gesichtsübergänge in E2/E3 weicher.

Prüfstand vor dem finalen Render:
- continuity: 0 HIGH, 0 MID. Es bleiben nur die 4 Sprünge am gewollten Zeitsprung-Schnitt in D1.

Noch offen (ehrlich):
- motion-qc meldet weiter Kopf- und Arm-Spitzen, die meisten aus der alten Animation.
- „Lebendige Welt“ und mehr Kamera-Abwechslung sind nicht neu gebaut worden.

Backups:
- `out/shots_v6_1912/` und `out/delivery_v6_1912/`.

## 21.12.2026 – Gezielte Korrekturrunde (Budget knapp)
Erledigt:
- **B1:** Bill lief in Papa hinein. Schritt 3,0 → 1,5, Übergabe-Mindestabstand `handover_gap = 5.0`, nur für B1.
- **E1:** Der Dino kippt nach hinten weg und landet hinter der Gruppe auf den Füßen. Vorher fiel er durch Bill.
- **S2/S3:** Rucksack tiefer und kleiner (Skala 1,25). Die Gurte lagen in Kopfhöhe und liegen jetzt auf den Schultern. Grund: der Rumpf hat seinen Ursprung in der Mitte, Schulter bei y ≈ 1,6.
- **Hut:** Der Ring ist breiter (1,25), etwas tiefer gesetzt und leicht geneigt. Er sitzt um die Kuppel der Cap, statt obendrauf zu schweben.
- **P3:** Kamera mit fov 50 und dist 29 (ab dist > 29 steht der Zaun im Bild). Bill, Tiko und Papa sind im Bild. Die Sticker „BUY BARGAINS“ und „ORDER“ sitzen im unteren Drittel und verdecken keine Preisschilder mehr.
- **E2/E3/E4:** Push-in-Distanz 13/14 → 16/17,5, der Hut ist im Bild.

Offen (nächste Sitzung):
- Objekte, die plötzlich erscheinen oder verschwinden: keine systematische Prüfung, weil gehaltene Requisiten in continuity_qc zum Besitzer der Figur zählen.
- Erzählung und Bild sind nur stichprobenartig abgeglichen.
- E1: Der Dino fällt aus dem Bild, der Aufprall ist nicht zu sehen.
- In P3 ist Papa am rechten Rand leicht angeschnitten.
- motion-qc: alte Kopf- und Arm-Spitzen.
- vo-qc: die 10 Zeilen der Adam-Aufnahme.

Zwischenstände: scratchpad `stage1` bis `stage5`; Shots vor dieser Runde in `scratchpad/shots_2012_bak`.
