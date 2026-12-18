"""LAB_LIFE "Life + camera lab" - episode config for engine/post.py (see episodes/ep004/episode.py for a full example).

NAME        output file stem
vo_plan(at) VO lines split into pieces, each anchored to picture: (VO id, [(first word of the piece, absolute start | None)])
            None = run on right after the previous piece. at(shot, dt) = absolute time of a shot-local moment.
            The first word must match the VO line's first word exactly ("Me," keeps its comma). "I|felt" = two-word match.
SFX         (shot, shot-local t, kind) - kinds: see build_audio in engine/post.py
            (boing, whoosh_up, whoosh_fast, sparkle, pour, splat, hop, land, slide_up, steps, steps_small, kid_steps,
             ratchet1/3/_fast, taunt, ting/ting2/ting3, rip, click, pop, cast, engine, bloop, tear, tear_up, blow)
AMB_KIND    set_name -> ambience kind (room, street, rain, yard, evening, school, wind); engine defaults cover the stages
CAPTION_LOW (first shot, last shot[, margin_v]) windows where captions sit lower (small figures at caption height; default 300)
MUSIC_GAIN  optional, 1.0 = channel default level
--- audio v2 (see SERIES.md "Sound" and engine/audio2.py) ---
SFX kinds v2: door, steps, cloth, magic, ui_open, ui_close, react, gust, tick, impact
AMB_KIND    also: kitchen, night, morning, garage, city, dream
MUSIC       "score" (own adaptive score, default) | "none" | "user" (assets/music track)
MUSIC_MOOD  {shot: light|warm|tense|mystic|epic|rest} - a shot without an entry keeps the previous mood
MUSIC_CUES  [(shot, t, "stop", secs) | (shot, t, "hit") | (shot, t, "riser", secs)]
VO_INTENT   {VO id: reason} - deliveries vo-qc flags but the story wants (a whisper while sneaking, a sigh pause)
LOUDNESS    target LUFS of the finished mixes (default -19.5)
"""
NAME = "LAB_LIFE"
TITLE = "Life + camera lab"


def vo_plan(at):
    return [
        ("V01", [("In", at("S01", 0.3))]),
        ("V02", [("Grandma", at("S02", 0.2))]),
    ]


AMB_KIND = {}
CAPTION_LOW = []
MUSIC = "score"
MUSIC_MOOD = {"S01": "light"}
MUSIC_CUES = []
VO_INTENT = {}
SFX = [
    ("S02", 0.4, "ting"),
]
