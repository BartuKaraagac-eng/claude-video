# Bizarre World – automatic episode production

Own 3D engine (numpy software renderer, minifig rig, sets, camera director, sound design, captions) plus a CLI that
turns an episode folder into a finished vertical film.

```
bizarre-world/
  bw.py                  CLI (new, timeline, vo-import, vo-qc, sheet, render, motion-qc, post, check, deliver)
  SERIES.md              series bible: format, cast, rules – read before writing an episode
  engine/                renderer, rig, sets, stages, kit (props, acting, camera), post (sound, mix, captions), fonts
  episodes/_template/    starting point for a new episode
  episodes/ep003/        "The Door Next to Your Bed" (dream world)
  episodes/ep004/        "The Weakest Kid in School" (level system) – current reference episode
  assets/music/          channel music (local only, not in git)
  .claude/skills/make-episode/SKILL.md   the production workflow for Claude Code
```

## Requirements
Python 3.10+, `pip install -r requirements.txt`, `ffmpeg`/`ffprobe` on PATH. Voice generation uses the ElevenLabs
MCP connector in Claude.

## Workflow (one approval stop)
```bash
python3 bw.py new ep003 "Title"          # 1. scaffold
#   write STORY.md, VO lines, act*.py, shots.py, episode.py (see the skill)
python3 bw.py ep003 vo-import lines.json  # 2. voice-over (mp3 + word timings)
python3 bw.py ep003 timeline              # 3. timing check
python3 bw.py ep003 sheet out/sheet.jpg   # 4. preview sheet  ->  STOP: producer approves
python3 bw.py ep003 render all --procs 4  # 5. render (long: run in batches)
python3 bw.py ep003 post                  # 6. sound, music, mix, captions -> out/final/EP003.mp4
python3 bw.py ep003 check                 # 7. QC
python3 bw.py ep003 deliver <dir>         # 8. hand-off
```

Render time: about 1–3 s per frame per process; a 2-minute episode (about 3600 frames) takes a few hours on 4 processes.
