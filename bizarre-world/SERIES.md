# Bizarre World – series bible

Every episode is a short vertical film (1080×1920, 30 fps, about 1:30–2:15) in LEGO-minifigure style, rendered by our own
engine (`engine/`). Every episode shows a **different world with one bizarre rule** ("everything falls up", "time stops when
you clap", ...). Tiko lives in it as if it were normal and tells us about it.

## Format
- **Recipe:** `playbook/` (from 15 reference hits, 07.12.2026) is binding. Read `playbook/REGELN.md` before every episode
  and tick it off at the end. Where this file and the playbook differ, the playbook wins.
- **Narrator:** Tiko, first person, English; rule in present tense, story in past tense. Lively, about 160 words per minute,
  speech for at least 82 % of the runtime, sentences of 5–8 words (`playbook/erzaehltext/`).
- **Hook (first 10 s):** first word at 0.0 s: *"In this town, <rule>."* (not "bizarre"), then cost/number, then danger or
  mystery; frame 0 is a moving wide shot of the town under the rule (`playbook/hook/`). Never whispered.
- **Structure:** the 10 beats in `playbook/storytelling/STORYTELLING.md` (rule, cost and mystery, 3–5 gags, Tiko the odd
  one out, plants, trouble at 20–40 %, escalation, discovery at about 60 %, twist from plants only, payoff and an ending type:
  cliffhanger, relief plus gag, or tear twist). 110–140 s.
- **No end title.** The film ends on the gag image.
- **VO lines** are 1–3 sentences, numbered V01, V02, …, each anchored to the shot it describes.
- Each episode is a self-contained story. No "previously on", no running continuity apart from the cast.
- **YouTube note:** each episode needs its own rule, its own story and its own sets/props. Avoid reused shots and text
  templates (repetitive/reused-content policy).

## Cast (designs are locked – `engine/mfig.py`)
| Figure | Role | Design (do not change) |
|--------|------|------------------------|
| `TIKO` | narrator, about 10, curious, a bit clumsy, kind | black backwards cap, brown curls, red hoodie with white stripe, black trousers, red/white shoes – see `engine/TIKO_DESIGN.md` |
| `GRANDMA` | warm, sly, Tiko's favourite person | purple cardigan, white bun, glasses |
| `DAD` | practical, inventor of everyday solutions | teal shirt and tie, moustache |
| `SISTER` | little sister, cheeky | short, pink top with star, blonde pigtails |
| extras | `KID`, `FISHER`, `PILOT`, `WORKER`, `TELLER`, `COP`, … | from `mfig.py` / `kit.py` |

Younger Tiko (flashbacks) = `copy.copy(TIKO)` with uniform `.scale` (6 years 0.58, 9 years 0.76, last year 0.9) and
`p["still"] = True`. Nothing else changes.

## Animation rules
- **Only real minifig joints:** hips, shoulders, wrists, head turn. No elbows, no knees.
- **V8 arm system:** gestures are `gesture.Gesture` keys on top of `kit.stand`; never edit `arm_motion.py` / `mfig.py`.
- Feet stay on the ground (no sinking, no floating); walking via `core`/`tiko_anim`.
- Faces from the set of expressions in `mfig` (smile, grin, laugh, shock, sad, confused, determined, serious, neutral, wink …)
  plus the meme faces in `engine/faces_meme.py` (bruh, sus, troll, lol, sob, dizzy, ko, starstruck, money, awkward, empty,
  rage, shy), added on top of `mfig` without changing it. Meme faces go in short face close-ups on gag and reaction beats.
  Talking: `spans=` mouth windows where the VO speaks.
- `lean > 0` tilts the figure backwards: use `G.FWD(deg)` for leaning forward.

## Camera (V9, `engine/CAMERA_V9.md`)
- The camera serves the story: `kit.fig_plan` frames the named figures (single about 70 %, group about 66 % frame height,
  15° off-axis). Use `kit.fixed` only for authored moves (reveal, tilt, vehicle).
- Captions sit at about 70 % frame height: no faces there. Where small figures stand at that height, use `CAPTION_LOW`.

## Look
- Sets in `engine/stages.py` / `sets_ep.py` / `sets3.py`. **Changing a set means a new `set_name`** (render caches by name).
- New props as `P_<name>(sc, M, owner=…)` functions in the episode or, if reusable, in `engine/kit.py`.
- Lighting/skies: `L_DAY`, `L_DUSK`, `L_RAIN`, `L_IN` …, `SKY_DAY`, `SKY_DUSK`, `SKY_RAIN`, `SKY_HIGH`.

## Sound (audio v2 – sound is part of the staging, not an add-on)
- **Four independent layers**, each saved as its own stem so any change is a re-mix (`bw.py epNNN post`), never a re-render:
  1. **VO / dialogue**, 2. **music**, 3. **situational SFX**, 4. **continuous ambience**. Code: `engine/post.py` + `engine/audio2.py`.
- **Narrator:** clear, natural, confident and lively. No constant whispering, no mysterious over-emphasis, no artificial
  breath pauses, no monotone melody. The delivery follows the beat: comedy = dry/playful timing, emotion = sincere and
  warm (voiced, not breathy), surprise = bright and quick, suspense = tight and low. **Whispering only where the story needs
  it** (e.g. sneaking past a sleeper) – then declared in `VO_INTENT`. The hook line is never whispered.
- **Voice:** the channel owner's own voice (ElevenLabs instant voice clone, model `eleven_v4`). Fallback until the clone
  exists: Liam (`TX3LPaxmHKxFdv7VOQHJ`). Direction via audio tags: `[confident, playful]`, `[deadpan]`, `[excited]`,
  `[sad, sincere]`, `[nervous]`, `[commanding]` …; `[whispers]` only with a matching `VO_INTENT`.
- **Music:** own adaptive score by default (`MUSIC = "score"`): a mood per shot (`MUSIC_MOOD`: light, warm, tense, mystic,
  epic, rest), crossfaded; cues (`MUSIC_CUES`) for deliberate pauses (`stop`), accents on twists (`hit`) and builds (`riser`);
  ducked about 8 dB under the voice. The owner's own track (`assets/music/`) only with `MUSIC = "user"`.
  **Every episode is also exported without music** (`EPNNN_nomusic.mp4`, `EPNNN_nomusic_clean.mp4`) so the owner can add a
  sound directly in TikTok / YouTube Shorts.
- **SFX/ambience:** synthesised (no third-party samples). Ambience per set (`AMB_KIND`: room, kitchen, night, morning,
  garage, city, street, yard, evening, school, wind, dream, rain), crossfaded at cuts, with small details (creaks, clock,
  crickets, birds, clinks). SFX for steps, doors, cloth, magic, status windows (`ui_open`/`ui_close`), reactions, impacts.
  **No unintended acoustic holes:** `post` reports dead air in the no-music mix; it must say `none`.
- **QC before export:** `bw.py epNNN vo-qc` (whisper, monotone, artificial pauses, rate, level per line) and `check`
  (frames, no-music version, dead air, VO-QC, loudness). Pronunciation: listen-through / transcript of every line.
- **Captions:** burned in (Inter Display ExtraBold, word by word from the VO timings) plus a clean version and an SRT.
- Loudness: every finished mix is normalised to −19.5 LUFS integrated (`LOUDNESS`), soft-limited below −1 dBFS.

## Legal & branding
- Only own or licensed material: own engine, own music, own voice. No third-party voices, music, characters or logos.
- "LEGO" is a trademark: do not use it in titles or thumbnails or as a channel name; say "brick" / "minifig style".
- No "JoJo" references or other borrowed franchise branding.
