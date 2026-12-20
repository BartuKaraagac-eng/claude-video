# PROGRESS (production run until Mon 06:50 CET = 05:50 UTC)

## Done
- V10.1 engine: head twitch fixed (`tiko_anim.attitude_track`, persistent attitude); `bw.py <ep> motion-qc` (head acc/vel, elbows). Verified on ep003_test + ep002 (0 problems).
- EP003 "The Door Next to Your Bed": STORY.md (story, clues, VO, shot list), VO V01-V14 (ElevenLabs, Liam fallback voice) in `episodes/ep003/vo/`.
- EP003 act1 (S01, S02A, S02B, S03A, S03B, S04) previewed and corrected:
  S02 split (sleeping face / the door by the bed), S03A wide two-shot, S03B over his shoulder (her face + drawing + his
  'later' wave), console drawn between his hands, paper overlay occlusion-safe (keyed on the rendered sheet), S04 insert
  without his legs in frame.
- EP003 act2 (S05A-S07B) = V10 test beats, already QC'd.

- EP003 act3 (S08-S12B) and act4 (S13A-S16) written, previewed, corrected, motion-qc 0 problems.
- episode.py: VO plan (no overlaps, checked by dry run), SFX, ambience, low captions. SCRIPT_EN.md written. STORY.md = as shot.

- Engine: post writes timings.csv (shot starts, VO words, SFX cues); deliver also copies audio stems + timings. Tested on EP003.
- Renders done + frame QC: S01-S09, S11, S12B OK.
- Fixed after frame QC / projection check (00:20 UTC): S10 tiny Tiko left the frame on his hop (new camera); S12A his raised
  arm covered her face (new camera); S14 her hand never reached the moon (now: jump + tap, measured contact, hair clears)
  and Tiko cheered off-screen (now beside the stairs, camera pulls back); S15 Tiko cut at the edge + speaker stack inside her
  door ring (camera arcs round, speakers moved out). Worker restart at ~23:10 cost ~1 h.

- 01:10 UTC: EP003 DELIVERED (episodes/ep003/out/delivery): EP003.mp4 + clean, SRT, SCRIPT_EN, audio stems, timings,
  source ZIP, contact sheet, EP003_QC_Bericht.md. check: CHECK OK, 2181 frames, -19.2 LUFS, peak -0.7 dB.
  Last fixes: S03B falling sheet keeps the drawing, S13A eyes shut while asleep, S03A moon lamp in frame (all re-rendered + checked).
- EP004 pre-production: episodes/ep004/STORY.md ("The Weakest Kid in School": level system, Daily Quest, penalty
  'clean your room', Grandma lvl 99, 'Arise'), VO V01-V17, shot list S01-S18 (~84 s), build list, critical read.
  New engine module engine/sysui.py (system window blue/red, level badge, XP pop-up), tested on a still (scratchpad ui_test.jpg).

## Open
- Mon 07.12 (new week): user: finish ONLY EP004, save credits without losing quality. EP005 not started (user's call).
- EP004 VO V01-V17 complete (V17 generated later, 28 credits). Sets: dining (+armchair, scarf mountain, broccoli bowl),
  Tiko's room day/night/penalty (toy mountain, crate), garage. act1.py S01-S06 framed + checked on sheets;
  act2.py S07-S18 written, sheet iteration in progress. episode.py: vo_plan, SFX (new kinds chime/alarm/bass in post.py).
- EP004: all 18 shots framed on sheets, timeline 77.4 s (2322 frames, all VO in window), motion-qc 0 problems.
  Preview sheet episodes/ep004/out/preview.jpg approved by the user ("Ok", ~07:56 UTC). Render queue started 07:57
  (scratchpad e4/render_queue.sh, skips finished shots). Container restart ~08:50: S01-S08 kept, queue resumed at S09.
- EP004 DELIVERED (09:55 UTC): all 19 shots rendered (queue finished 09:38), post, check OK (2322 frames, -19.9 LUFS,
  peak -2.0 dBFS), motion-qc 0 problems. Fixes after the final review: new SFX chime/alarm/bass quieter + MASTER_GAIN_DB
  -1.5 (new optional episode key, default 0); CAPTION_LOW for S01/S13/S17; S01 window/LEVEL UP moved up (S01 re-rendered).
  Delivery: episodes/ep004/out/delivery (EP004.mp4, _clean, SRT, script, stems, timings, source ZIP, contact sheet,
  EP004_QC_Bericht.md). EP005 not started.

- AUDIO v2 (07.12, ~12:00 UTC), user: sound is the weak spot; permanent overhaul; remove the user's song from EP003/EP004.
  Engine: engine/audio2.py (ambience beds + details, adaptive own score with MUSIC_MOOD/MUSIC_CUES, v2 SFX kinds, sidechain,
  LUFS normalisation -19.5, dead-air check), engine/vo_qc.py (`bw.py <ep> vo-qc`), post.py (MUSIC mode score|none|user,
  VO line leveling, *_nomusic exports, mix_nomusic stem, audio_qc.txt), bw.py check includes no-music/dead-air/VO-QC.
  Rules in SERIES.md "Sound", make-episode SKILL.md, _template/episode.py.
  VO regenerated (eleven_v4, Liam, 285 credits, ~85 left): EP003 V01, V10; EP004 V01, V11, V14 (old takes in scratchpad
  audio2/vo_backup). EP003 + EP004 re-mixed and re-delivered (4 MP4 versions each, stems, QC); old deliveries in
  out/delivery_v1_usersong. Pronunciation not machine-checked (no ASR reachable).

## Known errors / notes
- Nothing committed or pushed (user rule). Voice: Liam fallback, the user's own clone is pending.

## Resume
`cd bizarre-world; python3 bw.py ep004 sheet out.jpg all` -> check; then `render`, `post`, `check`, `deliver`.
- 07.12 ~12:30 UTC: HANDOFF.md written (project summary for the next chat), linked from root CLAUDE.md; SERIES.md hook rule no longer 'whispered'.
- 07.12: user OK -> VO files + all shot renders committed (git add -f); user song stays local (user's choice).
- 07.12 ~20:30 UTC: PLAYBOOK. User: 3 published episodes flopped (people scroll away, dry narration, gaps). Analysed 15
  reference "In this town" hits (local Whisper small.en via sherpa-onnx + VAD, ffmpeg cut detection, frame sheets) vs EP003/EP004.
  Key gaps: 84-111 vs ~159 words/min, 62-70 % vs ~84 % speech, 73-77 s vs ~138 s, no stakes in the hook, "bizarre" in the
  rule line, ~4 s vs ~2 s shots. New: playbook/ (REGELN.md checklist, ideen/, hook/, erzaehltext/, storytelling/, bild/,
  referenzen/ANALYSE.md, check_script.py), agents .claude/agents/bw-{ideen,story,hook,erzaehltext,pruefer}.md, SERIES.md
  + make-episode skill point to the playbook. No view counts for the refs (vidIQ out of credits, sites blocked). Not committed.
- 07.12 ~21:10 UTC: Voice post-processing PARKED by the user. ffmpeg/rubberband tests on EP004 V01-V07 (1.2x tempo, +4 st pitch;
  variants C, C2 padded, C3 +2/+4 split, C4 compressor) all still crack at the start (user's ear). Cause is in the TTS take
  itself: rough "In" onset, next word 2.3x louder. Nothing of this is wired into post.py. Voice stays Liam as delivered.
  Measured reference voice for later: F0 ~191 Hz, ~3.0 words per speech second (playbook/erzaehltext/ERZAEHLTEXT.md).

## 2026-12-12 – EP005 V4 (Final Polishing)
- V3 gesichert (delivery_v3, shots_v3, code_v3). Fehlerliste aus dem V3-Render mit Zeitstempeln.
- Straße mit Details (street5_v4b), Hook-Badge 2→1→0, S03 3/4-Winkel, Crowd-Badges am eigenen Kopf (Koch 22), S11-Übergänge geblendet.
- 39–51 s: S17 C3 Nahe, S18 Swipe-Spur, S18B Mützen-Insert + Nahe, S20 näher, S21 Uhr-Insert + Grinsen. S23/S24/S25 Arme dezent.
- SFX ausgedünnt. bw-qc: NEIN (Koch-Level) → 2 Nachprüfungen → JA. Voller Render, post, CHECK OK, deliver. Nichts committet.

## 13.12.2026 – EP006 Tempo-Überarbeitung (Skript V5, nur Skript und VO-Timing)
- Pausenanalyse Entwurf V4: 66 % Sprache, 4,6 W/s (x1,25), 21 s Pausen. Bericht: `episodes/ep006/writers/7_vo_timing.md`.
- Skript V5: 185 Wörter, Platzhalter-VO mit Tempo 0,92 (2,99 W/s), 91 % Sprache, Pausen > 0,6 s nur nach „Sixty-five.“ und am Ende.
- Neue VO-Anker in `episode.py`, Schnittliste für den Bild-Schritt; Shotlängen noch nicht geändert, kein Render.
- Timing-Vorschau aus alten Entwurfs-Shots: `out/preview/EP006_timing_v5_nurStimme.mp4`.
- Dauerhaft: `playbook/REGELN.md` Abschnitt I (Storytelling und Voiceover), C2/C7/F2 angepasst, Werkzeug `playbook/vo_luecken.py`, Skill Schritt 7.
- Backups: `writers/4_skript_v4_vor_tempo.txt`, `writers/4_skript_elevenlabs_v4_vor_tempo.md`, `vo_v4_placeholder/`, `out/episode_v5_vor_tempo.py.txt`.

## 13.12.2026 – EP006 V6/V7: Skript, Adam-Stimme, Look, Umtaktung
- Skript V6 (menschlicher) und V7 (Nutzer-Korrekturen), 202 Wörter. Nutzer nahm V7 selbst mit ElevenLabs Adam (eleven_v4) auf.
- Nutzer wählte Tempo x1,2 (Originaltonhöhe), in 23 Stücke geteilt → `episodes/ep006/vo/`. Backups `vo_v4_placeholder/`, `vo_v5_placeholder/`.
- **Ausnahme von Regel I1/I2 (Produzentenentscheidung):** x1,2 ergibt 4,1 W/s und 86 % Sprechanteil (gemessen mit vo_luecken.py).
  Die Fugen zwischen den Sätzen liegen schon bei etwa 0,22 s. Die restlichen Pausen stecken in der Aufnahme selbst, dazu
  kommen die bewusste Reveal-Pause nach „sixty-five“ (0,67 s) und 1,55 s Klick/Ende. Ohne das Ende sind es 89 %.
- Look-Pass `episodes/ep006/fx6.py` für das Schattenland: Lava-Maske über Owner (`r3d2.render.mask_owners`), Funken, Mond, Schatten-Aura.
- `episodes/ep006/retime6.py`: Zeitkarte pro Shot (neu → alt) auf die Schnittliste `timing_v7.json`. B02 (Nies-Witz) entfällt. SFX und Musik-Cues werden umgerechnet. M08 neu (Zähler 52→65).
- Entwurf V7, bw-qc: NEIN (6 MUSS). Korrigiert: F02-Kamera (Mütze im Maul sichtbar), M01-Kamera, M05-Badge, M06-Nachbarn und Kalender, M07-Statist, M08-Badge erst nach der Kalenderkarte, K02-Fenster höher.
- Nichts committet.

## 13.12.2026 – EP006 Final: Film-Look und voller Render
- **Neu: `episodes/ep006/film6.py`**, ein Film-Look je Set, der vor den UI-Overlays liegt. Er bringt:
  - Licht: Lichtstrahlen mit Staub, Lichtverlauf von der Seite des Hauptlichts, Halation.
  - Tiefe: Dunst je nach Entfernung, Tiefenunschärfe mit Fokus auf Tiko.
  - Farbe und Optik: Split-Toning, S-Kurve, Filmkorn (−25 % nach dem QC), Farbsaum.
  - Engine: neuer Opt-in-Hook `keep_depth` in `r3d2.render` (Backup in `out/r3d2_vor_depthhook.py.txt`).
- **QC:**
  - bw-qc auf Standbildern: JA.
  - Bewegtbild-Test F02/M03: JA, danach die Korn-Senkung als Nachtrag.
  - Backups: `writers/6_qc_film_v1_JA.md`, `out/film6_v1_vor_grain.py.txt`.
- **Render:** voll gerendert, 27 Shots in 1693 Frames (56,4 s). Dauer etwa 1 h 40 min mit 4 Prozessen.
- **Abschluss:** post → `check`: CHECK OK (−19,5 LUFS, keine Lücken). Danach deliver nach `out/delivery`, mit QC-Bericht und Vorher/Nachher-Bild.
- Die Entwurfsfassung liegt in `out/final_draft_v7b/`.
- **Offen:**
  - F02: Wolf-Badge klein, unten sehr dunkel.
  - M03: Der Kalender überdeckt einen Teil des Körpers.
  - motion-qc: 16 Meldungen (kleine Arm-Sprünge).
  - Die Aussprache ist ungeprüft.

## 13.–14.12.2026 – EP007 „The Weakest Human – Part 3: Rise of the Shadow Monarch“ (autonomer Auftrag)
- **Grundlage:** Skript (7 Szenen), Platzhalter-Stimme Kokoro `am_fenrir` Tempo 1,134 (entspricht Adam ×1,20; ×1,20 nicht doppelt),
  Schnitt aus Wortzeiten (`t7.py`, 44 Shots, 95,4 s), Storyboard `EP007_STORYBOARD.md`, Plan `EP007_PLAN.md`.
- **Engine:** r3d2 V11 (dynamische Punktlichter), render.py V6 (Blöcke, wiederaufnehmbar), `film.py` (Film-Look als Modul),
  `vfx.py` (Partikel, Portal, Aura, Augen, Schockring). Details: `ENGINE_CHANGELOG.md`.
- **Prüfbögen c1–c4, r1:** Kameras, Blickrichtungen, Sichtlinien in Massenszenen (`in_view`), UI oben, Tafel-Insert. Korrigiert.
- **motion-qc:** 43 Meldungen → behoben bis auf die Statue (Stein, absichtlich „eingefroren“, steht im QC-Bericht).
- **Entwurf 0,5 (44 Shots) fertig** und Shot für Shot als Bildfolge (4 Bilder/s) angesehen. Gefunden und behoben:
  - `film.py` V2: Schärfe zog auf einen Tiko außerhalb des Bildes, Bürgermeister unscharf (O01, O02, X04) → nur Figuren im Bild,
    Look-Schlüssel `focus` (O01, M06, Z02).
  - `vfx.py` V1.1: Aura malte über Figuren vor Tiko (M06) → `in_front()`-Verdeckung.
  - `w7.big_text`: „SHADOW MONARCH“ ragte aus dem Bild → passt sich an.
  - H04/R02 violetter Lichtreflex auf den Haaren, V01 Treppengeländer quer durchs Bild, O01 Hinterkopf füllte das Bild,
    X05 Schwarm verdeckte Tiko, X06 Mützen-Wesen nur von hinten, M06/M07 Gesichter angeschnitten oder im Profil,
    M07 Wesen vor dem Bürgermeister, Z02 Umarmung ohne Gesichter → neue Kameras, Sichtlinien (`keep=`), 3/4-Staging.
- **Entwurf 3** (14 Shots, 14.12. 06:09–06:29 UTC) gesichtet: alle Korrekturen sitzen. Dabei neu gefunden:
  V02 „SENT TO SHADOWLAND“ ragte aus dem Akten-Fenster (`w7.file_window` passt Zeilen jetzt an), M06 Aura durch die neue
  Verdeckung fast unsichtbar (Bildausschnitt 30 % Richtung Tiko, Aura stärker und breiter). V02, M06, Z02 → Entwurf 4.
  Alte Entwürfe in `out/shots_draft_v1/`, Backups aller geänderten Dateien in `out/`.
- `RENDER_BENCHMARKS.md` neu (Entwurfszeiten pro Shot). REGELN J9–J11 neu.
- **Regel H (Referenzabgleich) beim Entwurf:** Der Schluss Z01–Z05 lag im selben Violett wie die Gefahr. Fix: `Restored`-Mixin in e7c
  (warme Laternen, `Square.portal_glow` dimmt das Portal-Licht, warmer Look `WARM`, Z01 blendet per `film_at` über). REGEL J12 neu.
  Entwurf 4 (V02, M06, Z02) und 5 (Z01, Z02, Z03, Z05) gesichtet: ok.
- **post/check --draft 0.5:** CHECK OK, −19,5 LUFS, keine akustischen Lücken. Sprechanteil 87 %. motion-qc über alle 44 Shots:
  nur die Steinstatue (absichtlich).
- **bw-qc Runde 1: FREIGABE NEIN** (4 MUSS, 21 SOLLTE, nur Standbilder). Korrigiert: A01 (Baum verdeckte Tiko → neuer Laufweg),
  D02 (Zeile zu lang → `sysui.window` V2), O07 (Erinnerung = EP006 F03 Mützen-Übergabe), X06 (Tiko tippt an die Mütze, mehr Abstand),
  P04 (Tiko links vom Stein, Siegel im Quest-Fenster), dazu H03 (Gesicht), V02 (Fenster höher, J7), Z04 (Totale unter der Decke
  mit leeren Tanks; ein erster Versuch lag über der Decke und war schwarz). Z05: Portal schließt außerhalb des Bildes, bewusst so.
  Entwurf 6 (diese 8 Shots) gesichtet (Kachelbilder über den ganzen Shot): X06 Arm schwang nach dem Mützengriff weg → Endpose
  ra 130 statt 168, neu gerendert, ok. Alte Entwürfe in `out/shots_draft_v3/` und `v4/`. post/check --draft: CHECK OK.
  REGELN J13 (Gesten über die ganze Bewegung prüfen) und J14 (Kamera gegen Decke/Wände prüfen) neu.
- **bw-qc Runde 2: FREIGABE JA** (0 MUSS, 13 SOLLTE). SOLLTE „Z04 Tanks leuchten noch“ sofort behoben (kein Tank-Licht und keine
  Energie, kühles Arbeitslicht), Z04 neu, post/check OK. **bw-qc Runde 3: FREIGABE JA.** Runden 1 und 2 gesichert in `out/`.
- **Voller Render** gestartet 14.12. 07:58 UTC, detached (`setsid nohup … render all --procs 4`, Log im Scratchpad).
  Bricht er ab: denselben Befehl neu starten, fertige Blöcke werden übersprungen.
- **Voller Render fertig:** 14.12. 07:59–10:26 UTC, 2 h 28 min, 44 Shots, 2863 Frames, keine Fehler. Faktor Voll/Entwurf 1,87
  (Zeiten pro Shot in `RENDER_BENCHMARKS.md`). Die Entwurfs-Fassung liegt gesichert in `out/final_draft_backup/`.
- **post** (4 min 12 s) und **check: CHECK OK** (2863 Frames, −19,5 LUFS, Spitze −2,3 dBFS, keine akustischen Lücken, vo-qc ok).
  ffprobe: alle 6 MP4s 1080×1920, 30 fps, 2863 Frames, 95,43 s.
- **Fertiges Video gesichtet** als Bildfolge (jedes 10. Frame, 9 Bögen) und in zwei Ausschnitten in voller Auflösung: keine neuen
  Fehler. Helligkeit aller Frames gemessen: kein schwarzes Frame, alle großen Sprünge an Schnitten oder gewollt (H01, H02, D03).
- **Lieferung** `episodes/ep007/out/delivery/` (16 Dateien plus `audio_stems/`), inkl. `EP007_vs_EP006.jpg` und QC-Bericht.
  Regel H am fertigen Video: Bewertung wie beim Entwurf, alle 9 Punkte ✔.
- Nichts committet.

## 14.12.2026 – EP008 Ideenphase (Auftrag vom 13.12., Punkt 5)
- EP007 ist fertig und geprüft, deshalb beginnt EP008: Agent bw-ideen sucht mindestens 10 Welt-Regeln ohne Level-System
  (`episodes/ep008/writers/1_idee.md`). Keine ElevenLabs-Generierung bis zum Reset am 27.12. Nichts committet.
- bw-ideen: 12 Regeln (`writers/1_idee.md`), Empfehlung Nr. 1 „Ziegel für jedes Geheimnis“. **Nicht gewählt:** zu nah an Referenz R15
  (Lüge = Stein: Ehrlichkeits-Regel, Papa als vermeintlicher Lügner, Autorität prahlt mit Ehrlichkeit). **Gewählt: Nr. 9**
  „In this town, when you turn 80, you become a tree.“ (Oma im Zentrum, keine Dublette). Begründung in `writers/1_wahl.md`.
  bw-story baut die Beats (85–100 s).
- bw-story: 10 Beats für 95 s, 5 Saaten (lila Tinte, Kerzen auspusten, Kinderbild „TILL I'M 10“, Opas flüsternder Baum,
  der Reiche kauft jüngere Urkunden). Wendung: Oma ist 84, nicht 80 (Familie hat ein Geheimnis, verborgene Güte), der Reiche
  wird von der eigenen Regel erwischt. Ende: Tränen-Twist mit warmer Auflösung (`writers/2_story.md`). bw-hook läuft.
- bw-hook: 3 Varianten, gesetzt **C** („…you keep one thing, but you never come home. Some trees whisper at night.“, 33 Wörter,
  ≈ 9,2 s), Echo zum Ende „Every night, I visit.“ Schals im Geäst gestrichen (keine Stoffe). bw-erzaehltext läuft (Ziel 95 s).

## 14.12.2026 – EP008 fertig und geliefert
- bw-qc Runde 1: FREIGABE NEIN (4 MUSS). Fixes in e8a/e8b/e8c/w8, 19 Shots neu gerendert. Runde 2: FREIGABE JA (0 MUSS, 12 SOLLTE).
- Vorschaubogen und Entwurf an den Nutzer geschickt, OK für den vollen Render erhalten.
- Voller Render, alle 47 Shots (ca. 19:25–21:26 UTC), danach `post` und `check` = CHECK OK: 2986 Frames, 99,5 s, −19,5 LUFS, akustische Lücken: keine.
- `deliver` und `extras8.py`: 6 MP4-Fassungen, darunter 2 ohne Platzhalter-Stimme, dazu Skript, VO-Timing und QC-Bericht.
- Sprechanteil 87 % (Ziel 90–95 % nicht erreicht). Aussprache ungeprüft. Kein Commit und kein Push (Nutzer: Nein).

## 17.12.2026 – EP007 mit Adam-Stimme neu gerendert und geliefert
- Voller Render mit echter Stimme (Adam ×1,20 einmal angewendet): 44/44 Shots, 0 Fehler.
- `post` dead air: none; `check` CHECK OK (3243 Frames, 108,10 s, −19,5 LUFS).
- Alter Lieferordner (Kokoro-Platzhalter) nach `out/backup/delivery_platzhalter_kokoro/` verschoben, neu geliefert.
- QC-Bericht `EP007_QC_Bericht.md` geschrieben. Offen: Gegenhören, bw-qc auf neue Fassung.
- Nicht committet, nicht gepusht.

## 18.12.2026 – Content-Strategie V2, Signature, EP009 „Everyone Has a Price“
- Kanalbewertung EP007 gegen die Richtwerte aus dem Algorithmus-Video: `playbook/KANAL_ANALYSE.md` (33,6 % angesehen statt 70–90 %,
  Serie verliert pro Teil Zuschauer, 108 s zu lang). Folgerung: eigenständige Folgen, 40–60 s, starkes erstes Bild.
- Regeln dauerhaft verankert: `REGELN.md` Teil K (K1–K16 + Produktionsablauf V2) und Teil S (Signature), `SERIES.md`,
  Skill `make-episode`, `check_script.py` (erste Zeile muss „In this BIZARRE world“ enthalten), alle bw-Agenten, HANDOFF.
- Signature gebaut: `engine/signature.py` (Varianten A Panel-Slam, B Glitch-Swirl, C Schock-Aura), `audio2.signature_sting()`,
  `post.py` blendet „BIZARRE“ in den ersten 4 s aus den Untertiteln aus. Doku `playbook/SIGNATURE.md`.
- EP009: Story, 5 Hooks mit Bewertung, Skript (16 Zeilen, 159 Wörter, ≈ 51 s, check_script 0 FAIL), sekundengenaues Storyboard.
- Hook-Vorschauen H1 (Bus wendet, A), H5 (Saft-Schwester, A), H3 (Million ins Gesicht, C): `episodes/ep009/hk9.py`, `w9.py`,
  `preview9.py` → `out/preview/EP009_hook_H*.mp4`. Platzhalter-Stimme Kokoro, nur die Vorschau-Shots gerendert
  (`--no-qc`, kein bw-qc, weil keine Folge). Kein voller Render der Folge. Nicht committet.

## 18.12.2026 abends – Signature V2 (Variante M) und finale Hook H3M für EP009
- Nutzer-Entscheid: H3 als Grundlage, dazu die Schwarz-Weiß-Manga-Inszenierung von BIZARRE aus H5; Signature soll dauerhaftes
  Wiedererkennungsmerkmal werden. Umgesetzt als **Variante M** in `engine/signature.py` (A/B/C bleiben): 1 Blitz-Frame statt
  weißem Übergang, BIZARRE 88 % breit und 1,45-fach hoch, Punch-in + Dreh-Kick + Rück-Snap, Lautwort „ドン!“ (IPAGothic).
  `audio2.signature_sting()` V2 mit Whip beim Rück-Snap. Regeln: `REGELN.md` S7–S13, `SIGNATURE.md`, `SERIES.md`.
- `check_script.py`: Regie-Tags in eckigen Klammern wurden als Wörter gezählt (und ließen die erste Zeile durchfallen) – behoben,
  Schwellen unverändert.
- EP009: neuer Hook-Shot `hk9.H3M` (Frame 0 = Tiko, $0, fliegendes Geld; Geld-Laubbläser; Milliardär „$9,999,999,999“;
  Schild rattert wie ein Spielautomat und schnappt auf $0; Push-in „worth nothing“). Skript V2 (175 Wörter, ≈ 53 s, 0 FAIL),
  Storyboard V2 (24 Shots). Schwester-Saft-Szene bleibt (S01). Vorschau `out/preview/EP009_hook_H3M.mp4`, Platzhalter-Stimme.
  Kein voller Render der Folge. Nicht committet.


## 18.12.2026 spät – System 1 (life2) + System 2 (cinecam), Labor, Hook H3N
- Neu: `engine/life2.py` (Lebendigkeit) und `engine/cinecam.py` (Kino-Kamera), siehe ENGINE_CHANGELOG. `mfig.py` und `arm_motion.py` sind unverändert.
- Labor `episodes/lab_life/`: 5 Szenen jeweils alt und neu (Stand, Dialog, Laufen mit Tracking, emotionale Nahaufnahme,
  Comedy-Gruppe), Entwurf 0,35, Vergleich nebeneinander `out/preview/LAB_alt_vs_neu.mp4` (`compare.sh`).
  Messung freeze_report (längster Stillstand in Frames):
  - alt: 8–10 in 4 von 5 Szenen
  - neu: 1–5 in allen Szenen

  Gefundene und behobene Fehler:
  - Dialog: Der Kopf drehte zu weit weg von der Kamera. Der Kopfanteil des Blicks sinkt von 0,72 auf 0,55.
  - Nahaufnahme: Das Senken des Kopfes verdeckte das Gesicht. Der Pitch ist jetzt begrenzt, die Augen übernehmen.
  - Comedy: Der Punch-in war zu eng.
  - Atem-Gleichtakt zweier Figuren: Jede Figur hat jetzt eine eigene Phase (goldener Schnitt).
- REGELN Teil L (L1–L7), SERIES, Skill (3a), HANDOFF aktualisiert.
- EP009: Hook H3N (6,9 s) mit beiden Systemen.
  - Geld fliegt jetzt nach Physik: Luftwiderstand, Endgeschwindigkeit, Flattern; die Scheine bleiben liegen, wo sie landen.
  - Milliardär: Körpersprache, Rückstoß des Bläsers.
  - Tiko: Ducken bei Treffern, Hoffnung beim Rattern, Schultern fallen.
  - Preisschilder: konstante Größe auf dem Bildschirm.
  - Neue Platzhalter-VO „H3N“.
  - LQ-Vorschau erstellt. Nur Einzelbilder und Bildstreifen angesehen, kein volles Abspielen mit Ton geprüft.

## 18.12.2026 nachts – Character Acting (System 3) und Studio-Struktur
- **Anlass:** Der Nutzer bewertete LAB_alt_vs_neu als „Verbesserung, aber nicht professionell“. Es fehlte Schauspiel, und die Arme waren zu nah am Körper.
- **Neu `engine/acting.py`:** Profile, Bewegungsbausteine, Overlap, Gesichtsübergänge, Zuhörer, Gewicht, Intensität und Arm-Abstand.
- **Arme:** steckten gemessen 0,5–0,9 Einheiten im Torso. Jetzt etwa −0,07 (an der Schulter ist eine Überlappung erlaubt). Bildtest: 28° für hängende Arme.
- **life2 V2:** Vorzeichen von `body_lean` korrigiert, Abspreizung startet am Figurenwert, keine erzwungene Mindestbewegung mit Acting.
- **Labor:**
  - L1–L5 als `_act` (alte Kamera) und `_actcam` (neue Kamera).
  - `compare2.sh` erzeugt `LAB_AB_animation.mp4` (nur Animation verschieden) und `LAB_AB_kamera.mp4` (nur Kamera verschieden).
- **Regeln:** L2 entschärft, L8–L10 neu.
- **Studio:**
  - Neun Rollen als Subagents (`.claude/agents/`).
  - Neu: bw-research, bw-director, bw-animation, bw-engine, bw-audio, bw-editing.
  - Erweitert: bw-qc (jetzt opus, PASS/REJECT), bw-ideen, bw-hook, bw-story, bw-erzaehltext, bw-pruefer.
  - Ablauf in `playbook/STUDIO.md`, Wissen in `playbook/animation|kamera|audio|schnitt|qc|research`, dazu `LESSONS_LEARNED.md`.
  - Neue Agenten sind erst in einer neuen Sitzung aufrufbar und dort noch nicht getestet.
