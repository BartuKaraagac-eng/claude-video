# Ton (Wissen für bw-audio)
Grundlage: SERIES.md „Sound“ (Audio v2), `engine/audio2.py`, `engine/post.py`, `engine/vo_qc.py`.
- Vier Ebenen (VO, Musik, SFX, Atmo), Stems plus `mix` und `mix_nomusic`. Beide Mischungen −19,5 LUFS, Spitze unter −1 dBFS,
  `dead air: none`.
- Stimme: Adam (ElevenLabs, eleven_v4), Tempo ×1,20 genau einmal, Tonhöhe gleich. Bis zur Aufnahme Platzhalter
  Kokoro `am_fenrir` (Tempo 1,134). Credits sparen, nie neu generieren ohne OK.
- Sting V2 (`audio2.signature_sting()`) auf „BIZARRE“. Musik eigen und synthetisch (MUSIC_MOOD, MUSIC_CUES), unter der
  Stimme etwa −8 dB. Der Song des Nutzers wird nicht verwendet.
- Jede sichtbare Aktion hat ein SFX, jedes Set eine Atmo mit Details. Flüstern nur mit Begründung in VO_INTENT.
- Aussprache und Klang können Agenten nicht hören. Der Nutzer hört gegen.
