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
