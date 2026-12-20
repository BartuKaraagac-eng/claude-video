---
name: make-episode
description: Produce a new Bizarre World episode (3D minifig-style vertical short) end to end - idea, script, voice-over in the channel owner's cloned voice, shot code, preview sheet for approval, render, sound, captions, QC and delivery. Use when the user asks for a new episode, a new Folge, or gives an idea for a bizarre world.
---

# Make a Bizarre World episode

Work in `bizarre-world/` (this skill's project folder; `cd` there first). **Read `playbook/REGELN.md` first** (the recipe from
15 reference hits; `playbook/README.md` lists the writer agents), then `SERIES.md` before writing anything,
and use `episodes/ep004/` as the reference for every pattern (acts, shots, episode.py, VO plan, SFX).

The user is the producer. Talk to them in German, briefly. Episode content (VO, captions) is English.
**Since 18.12.2026 (REGELN K/S, playbook/KANAL_ANALYSE.md):** creative foundation first. Order: story beats, **five hook
variants**, full English script → critical score 1–10 per hook and for the script (originality, clarity, curiosity, emotion,
humour, logic) in `writers/bewertung.md` → second-accurate storyboard `STORYBOARD.md` → short previews (3–6 s, draft) of the
2–3 strongest hooks with the BIZARRE signature (`engine/signature.py`). **Then stop and send these to the user. No full render
before the creative foundation is approved.** 40–60 s, standalone story, "In this BIZARRE world, …" first line,
VO planned at Adam ×1.20 = 3.3 words/s (≈155 words for 50 s).

There are **two stops**: the creative package (hooks, script, storyboard, hook previews) and the preview sheet (step 5). Everything before and after runs without asking,
unless something is blocked.

## 1. Idea → story
- Writers' room with the agents in `.claude/agents/` (one area each, files in `episodes/epNNN/writers/`):
  `bw-ideen` → user picks the rule → `bw-story` → `bw-hook` → `bw-erzaehltext` → `bw-pruefer` (A–D). Fix every ✘ with the
  responsible agent, then turn the result into `STORY.md`. `python3 playbook/check_script.py` must show 0 FAIL.
- Input: the user's idea, or none: then invent a new rule that no earlier episode used (`ls episodes/`, read their `STORY.md`).
- `python3 bw.py new epNNN "Title"` (next free number), then fill `episodes/epNNN/STORY.md`: idea, the rule, beats along
  the SERIES.md structure, VO table, shot list (ID, duration, stage, action, camera).
- ~~300–400 words, 110–140 s~~ 125–185 words, 40–60 s (REGELN K8/K12), grouped into 10–16 VO lines (fewer generations, fluent delivery). Every line must be showable with our engine (minifigs, props, sets) – if a beat
  needs something we can't build convincingly, rewrite the beat.

## 2. Voice-over (ElevenLabs MCP)
- Voice: `creative_list_voices` and pick the channel owner's clone (their own voice, named by them; ask once which one
  if several personal voices exist). Only if no clone exists yet, use Liam `TX3LPaxmHKxFdv7VOQHJ` and say so in the report.
- One flow per episode (`creative_create_flow`), one `creative_generate_speech` per VO line, model `eleven_v4`,
  generations_count 1. Never call a generation twice to retry. Poll `creative_get_flow_run_status` until done; it gives the
  mp3 URL and word timings.
- **Voice target (playbook C7):** bright voice (about 180–220 Hz), about 3 words per speech second; the post-processing route (tempo/pitch via ffmpeg) is parked, so pick a naturally brighter voice from `creative_list_voices`.
- **Direct every line** (SERIES.md "Sound"): clear, confident, lively narrator; one or two audio tags per line that match
  the beat (`[confident, playful]` hook, `[deadpan]` comedy, `[sad, sincere]` emotion, `[excited]` surprise, `[nervous]`
  suspense). No `[whispers]`/`[quietly]` unless the scene needs it – then add the line to `VO_INTENT` with the reason.
  Avoid "..." inside sentences (it produces artificial pauses); use commas.
- Write all lines to a JSON list `[{"id","prompt","url","dur","words"}]` and run `python3 bw.py epNNN vo-import lines.json`.
- Check credits first (`account_get_usage`); if the script doesn't fit, tell the user before generating.

## 3. Shots
- `act1.py`, `act2.py`, … one class per shot, based on the stages in `engine/stages.py` (`YardShot`, `DiningShot`,
  `StreetShot`, `SchoolShot`) or your own `DShot` subclass with a **new `set_name`** for any new or changed set.
- Acting: `kit.stand` + `G.Gesture` (V8 arms), `kit.simple` for extras, `spans=` for talking. Camera: `kit.fig_plan`.
- New props: `P_<name>(sc, M, owner)` in the act file; move to `engine/kit.py` only if clearly reusable.
- `shots.py` lists the acts in order; `episode.py`: `vo_plan` (anchor each VO piece to its shot), `SFX`, `AMB_KIND`, `CAPTION_LOW`,
  and the sound design: `MUSIC_MOOD` (mood per story beat), `MUSIC_CUES` (stop before a punchline, hit on a twist, riser into a
  reveal), `VO_INTENT`, plus SFX for every visible action (steps, doors, cloth, status windows, magic, reactions).
- `python3 bw.py epNNN vo-qc` right after the VO import: every `FIX` line is re-directed and regenerated (one take each)
  or, if the delivery is dramaturgically right, declared in `VO_INTENT`.
- `python3 bw.py epNNN timeline` – fix every "longer than its window" by lengthening shots or moving anchors.
- **Camera check while building shots (playbook E4):** at least every third shot is a wide/aerial shot of the world the text names,
  the camera moves in at least half of the shots, close-ups only on feeling and punchline; average shot ≤ 2.5 s (`bw.py epNNN timeline`).
- Design lock (SERIES.md): never change cast designs, hair, proportions, `mfig.py`, `arm_motion.py`.

## 3a. Life + camera (System 1 + 2, mandatory since 18.12.2026)
- Every shot class gets `life2 = dict(...)`: gaze targets, events for reactions, `calm` windows for intended stillness.
- `shots.py` calls `life2.install(SHOTS)`.
- Camera: a `cinecam.CineCam` plan. Choose the mode by beat (`cinecam.choose`).
- Before any render, run `life2.freeze_report(shot)`, `life2.sync_report(shot)` and `cinecam.qc(CAM, 0, dur)`. All three must pass (REGELN L1–L7).
- Example: `episodes/ep009/hk9n.py` (H3N). Lab: `episodes/lab_life/`.

## 3b. Reference comparison (every episode AND every correction pass – never wait to be asked)
- `bash playbook/ref_sheets.sh <folder with the 15 reference mp4s> <latest cut.mp4> <scratchpad>/refs`, then look at ALL 15 sheets
  next to our own and tick `playbook/referenzen/ANALYSE.md` section 5 (world, interiors, light, captions, inserts, faces, camera,
  ending, body language). Everything missing goes into the same pass. Rule H in `playbook/REGELN.md`.

## 4. Self-check before showing anything
- Render single frames of critical moments (`bw.py epNNN sheet /tmp/x.jpg S05:1.2 ...`) and look at them yourself:
  framing, faces not under the caption zone, hands/props connected, no clipping, nobody floating.
- Fix and repeat until it's clean.

## 5. STOP – preview sheet
- **Draft + independent QC first (REGELN F4):** `python3 bw.py epNNN render all --procs 4 --draft 0.5` (low-res, about 2.6x faster),
  then `python3 bw.py epNNN qc-sheet`, then agent `bw-qc` (writes `writers/6_qc.md`). Fix every MUSS item, repeat until
  `FREIGABE: JA`. The full render refuses to start without it.
- `python3 bw.py epNNN sheet episodes/epNNN/out/preview.jpg` (start/middle/end of every shot) **plus** the draft MP4 for the user.
- Send it to the user with: title, the rule, a 3–4 line summary, total length, which voice was used, and the VO script.
- Wait for "OK"/"Freigabe" or changes. Apply changes, send a new sheet. **Do not start the full render without approval.**

## 6. Render
- `python3 bw.py epNNN render S01 S02 ... --procs 4` in the background, in batches that finish within about 1.5 h
  (background jobs are capped at 2 h). Render progress is visible in `episodes/epNNN/out/shots/`.

## 7. Post, check, deliver
- `python3 bw.py epNNN post` → `out/final/EPNNN.mp4`, `EPNNN_clean.mp4`, `EPNNN_nomusic.mp4`, `EPNNN_nomusic_clean.mp4`,
  `captions.srt`, stems (`vo`, `music`, `sfx`, `ambience`, `mix`, `mix_nomusic` .wav) and `audio_qc.txt`. It must report
  `dead air: none`; otherwise add ambience details / SFX in the gaps and run post again (no re-render needed).
- `python3 playbook/check_script.py --episode epNNN --runtime <s>` 0 FAIL, then `bw-pruefer` ticks `playbook/REGELN.md` E–F.
- `python3 playbook/vo_luecken.py episodes/epNNN`: speech coverage 90–95 %, 2.8–3.2 words per speech second, at most 2 pauses
  over 0.6 s (REGELN I). The voice leads, the shots follow: plan the VO timeline first, then derive the shot lengths. No blanket x1.25.
- `python3 bw.py epNNN check` must print `CHECK OK` (frames, no-music version, dead air, VO-QC, loudness −19.5 LUFS).
- Listen-through of the VO for pronunciation (or a transcript of `vo.wav`); report honestly if it could not be done.
- Watch the final: a contact sheet of the finished MP4 (`deliver` makes one) plus spot checks of captions.
- `python3 bw.py epNNN deliver <scratchpad>/deliver_epNNN`, then send the MP4s to the user with a short German report
  (what was made, length, checks run – only claim checks that actually ran).

## Rules
- Never commit or push without the user's OK; the repo is public. Never commit voice samples, music or renders.
- Only own or licensed material; no third-party voices/music; no LEGO/JoJo branding in titles.
- Keep earlier versions: re-renders write new files, back up a delivered episode before changing it.
