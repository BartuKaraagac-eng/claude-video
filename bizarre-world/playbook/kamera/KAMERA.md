# Kamera (Wissen für bw-director)
System: `engine/cinecam.py`, Modi: SLOW_ORBIT, MICRO_DRIFT, DYNAMIC_TRACKING, EMOTIONAL_PUSH_IN, EMOTIONAL_LOCK,
COMEDIC_PUNCH_IN, DRAMATIC_REVEAL, STATIC. `cinecam.qc(CAM, 0, dur)` muss für jedes Segment ok zeigen.
Regeln: REGELN.md L5–L7, E. Historie: `engine/CAMERA_V9.md`, `engine/CINEMATIC_MASTER.md`.

- **Gewicht bestimmt die Bewegung:** Erzählung 2–5°/s, Dialog 0,5–2°/s, Reveal kurz 8–15°/s, Emotion 0–0,5°/s,
  Schlüsselmoment statisch.
- Bei einem Beat-Wechsel wird geschnitten, nicht weitergedreht. Eine Hook hat mindestens drei Einstellungsgrößen.
- Hochformat: Tiko ist etwa 12–13 Einheiten hoch und braucht Abstand. Kameras vorher per `cam.world_to_screen` prüfen.
- Gesichter bleiben außerhalb des unteren Drittels (Untertitel). Preisschilder und UI haben eine konstante Bildschirmgröße.
- Dialog: Blickziele drehen das Gesicht höchstens 55° von der Kamera weg (life2 CHEAT).
- Kameraverbesserungen werden getrennt von Animation getestet: gleiche Animation, nur andere Kamera.
