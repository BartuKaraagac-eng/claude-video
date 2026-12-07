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
