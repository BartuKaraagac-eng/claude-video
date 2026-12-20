# 7 Audio-Test H3N LQ (Studio 07, Funktionstest)
Datei: episodes/ep009/out/preview/EP009_hook_H3N_LQ.mp4, Dauer 6,90 s. Platzhalter-Stimme (bekannt). Nur gemessen, nichts gehört.

## Messwerte (ffmpeg ebur128 / astats / silencedetect)
- Integrierte Lautheit: -19,5 LUFS (Soll -19,5) OK. LRA 1,3 LU.
- True Peak: -5,0 dBFS (Soll unter -1) OK.
- Lücken: silencedetect (-50 dB, ab 0,25 s) meldet keine Stille, kein dead air OK (nur auf dem fertigen Mix gemessen, nicht pro Ebene).
- RMS pro 0,5-s-Fenster (dB): 0,0-0,5 s -38,0 | 0,5-1,0 s -25,2 | 1,0-3,0 s ca. -19 bis -18 | 3,0-4,0 s -19,8/-20,6 | 4,5-5,5 s -15,3/-15,4 (lautester Bereich) | 5,5-6,9 s -17,0 bis -20,9.
  Hinweis: Fensterzuordnung grob (Ausgabe nicht exakt mit Zeitstempel geparst).

## Nicht prüfbar / offen
- Sting-Position auf "BIZARRE": keine words.json für die H3N-Vorschau (vo/ enthält nur prevvo.py), daher kein exakter Zeitpunkt. prevvo.py rendert BIZARRE als eigenes Stück direkt nach "In this" (Tempo x0,74, Pegel +1,45). Der Pegelanstieg ab ca. 0,5 s passt dazu, ist aber kein Beweis. Gegenhören.
- Musik unter VO (ca. -8 dB): im Mix nicht trennbar, Stems fehlen in der Vorschau. Nicht belegt.
- SFX pro sichtbarer Aktion, Atmo pro Set: nicht prüfbar ohne Stems/Shotliste.
- Aussprache und Klang kann ich nicht hören.

## Fazit
Lautheit und Spitze erfüllen AUDIO.md, kein dead air. Sting-Sitz und Musikabsenkung bleiben ungeprüft.
Nutzer muss gegenhören: BIZARRE-Sting im Takt mit dem Bild, Musik unter der Stimme, SFX pro Aktion.
