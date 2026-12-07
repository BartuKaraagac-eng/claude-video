"""EP004 "The Weakest Kid in School" - episode config for engine/post.py (see episodes/ep004/episode.py for a full example).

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
MASTER_GAIN_DB optional mix trim in dB (default 0)
"""
NAME = "EP004"
TITLE = "The Weakest Kid in School"


def vo_plan(at):
    return [
        ("V01", [("In", at("S01", 0.2))]),
        ("V02", [("Broccoli", at("S02A", 0.1)), ("Homework", at("S02B", 0.15))]),
        ("V03", [("Dad's", at("S03", 0.6))]),                                     # "zero" as the red +0 XP pops
        ("V04", [("Grandma", at("S04", 0.3))]),
        ("V05", [("Me?", at("S05", 0.2))]),
        ("V06", [("Officially", at("S05", 2.0))]),
        ("V07", [("Then", at("S07", 0.4))]),
        ("V08", [("Three...", at("S08", 0.1))]),
        ("V09", [("Midnight.", at("S09", 0.4))]),
        ("V10", [("...clean", at("S10", 0.9))]),                                  # with the red window
        ("V11", [("That", at("S11", 0.6))]),
        ("V12", [("Grandma", at("S12", 0.3))]),
        ("V13", [("Then", at("S13", 0.2))]),
        ("V14", [("Arise.", at("S14", 0.9))]),                                    # hand up at 1.05
        ("V15", [("So", at("S16", 0.4))]),
        ("V16", [("Next", at("S17", 0.1))]),
        ("V17", [("Shadows", at("S18", 2.6))]),
    ]


AMB_KIND = {"ep4_dining4": "kitchen", "ep4_room_d": "morning", "ep4_room_n": "night", "ep4_room_mtn": "night", "ep4_room_m": "morning",
            "ep4_garage": "garage"}

# ---- audio v2: own adaptive score (no user track; the producer adds a sound on TikTok, see the *_nomusic exports)
MUSIC = "score"
MUSIC_MOOD = {"S01": "light", "S04": "warm", "S05": "light", "S07": "mystic", "S09": "tense", "S11": "rest", "S12": "warm",
              "S13": "mystic", "S15": "epic", "S16": "warm", "S17": "light", "S18": "rest"}
MUSIC_CUES = [("S03", 0.9, "stop", 1.2),                 # Dad's joke dies: the music stops with it (+0 XP)
              ("S13", 2.1, "riser", 1.6),                # build into Grandma's blue eye flash
              ("S14", 0.45, "stop", 0.55), ("S14", 1.05, "hit"),   # a breath of silence, then "Arise." hits
              ("S18", 1.4, "hit")]                       # the garage door opens on the junk mountain
VO_INTENT = {"V08": "strained, out of breath between the sit-ups", "V09": "panicked staccato"}
CAPTION_LOW = [("S01", "S01", 120), ("S13", "S13", 200), ("S17", "S17", 900)]   # S01: under LEVEL UP + window; S13: under his mouth; S17: above the push-up toys
_RISE = [("S15", tr, "hop") for tr in (0.5, 0.75, 0.95, 1.15, 1.35, 1.55)]
SFX = [
    ("S01", 0.95, "click"), ("S01", 1.25, "whoosh_fast"), ("S01", 1.35, "bass"), ("S01", 1.35, "chime"),
    ("S01", 2.35, "sparkle"), ("S01", 2.35, "ting3"),
    ("S02A", 1.0, "chime"),
    ("S02B", 0.85, "click"), ("S02B", 0.9, "chime"),
    ("S03", 1.0, "bloop"),
    ("S04", 2.3, "sparkle"),
    ("S05", 0.0, "steps"),
    ("S06", 0.75, "boing"), ("S06", 0.8, "bloop"),
    ("S07", 0.6, "whoosh_fast"), ("S07", 0.7, "bass"), ("S07", 0.7, "chime"),
    ("S08", 0.75, "ting"), ("S08", 1.85, "ting"), ("S08", 3.3, "ting"), ("S08", 3.75, "land"),
    ("S09", 0.35, "alarm"), ("S09", 0.35, "bass"), ("S09", 2.0, "whoosh_fast"),
    ("S10", 0.1, "bass"), ("S10", 0.9, "alarm"),
    ("S11", 1.4, "chime"),
    ("S13", 2.1, "sparkle"),
    ("S14", 1.0, "cast"), ("S14", 1.1, "bass"), ("S14", 1.3, "whoosh_up"),
] + _RISE + [
    ("S15", 4.2, "chime"), ("S15", 4.6, "sparkle"),
    ("S16", 0.3, "ratchet3"), ("S16", 1.9, "ting2"),
    ("S17", 2.9, "alarm"), ("S17", 2.9, "bass"),
    ("S18", 0.3, "bass"), ("S18", 1.4, "ratchet3"),
]
# audio v2 layer 3: foley + status-window + magic accents, and every quiet gap filled
_KNIT = [(sh, round(a + i * 0.36, 2), "tick") for sh, a, b in (("S04", 0.8, 2.2), ("S04", 3.2, 5.4), ("S12", 2.2, 5.0), ("S16", 0.6, 4.2))
         for i in range(int((b - a) / 0.36) + 1)]
SFX += _KNIT + [
    ("S01", 0.3, "cloth"), ("S01", 1.35, "ui_open"),
    ("S02A", 1.0, "ui_open"), ("S02B", 0.1, "cloth"), ("S02B", 0.9, "ui_open"),
    ("S03", 0.2, "cloth"), ("S03", 1.0, "ui_close"),
    ("S05", 1.8, "steps"), ("S06", 1.3, "react"),
    ("S07", 0.2, "cloth"), ("S07", 0.7, "ui_open"),
    ("S08", 0.25, "cloth"), ("S08", 1.30, "cloth"), ("S08", 2.45, "cloth"),
    ("S09", 0.35, "ui_open"), ("S09", 2.3, "magic"),
    ("S10", 0.9, "ui_open"), ("S10", 2.2, "cloth"), ("S10", 2.6, "land"), ("S10", 3.3, "bloop"),
    ("S11", 0.3, "cloth"), ("S11", 0.9, "click"), ("S11", 1.4, "ui_open"), ("S11", 3.0, "cloth"),
    ("S12", 0.4, "steps"), ("S12", 1.6, "land"), ("S12", 2.4, "ui_open"), ("S12", 3.6, "ui_close"),
    ("S13", 0.4, "cloth"), ("S13", 1.9, "magic"),
    ("S14", 0.35, "cloth"), ("S14", 1.3, "magic"), ("S14", 2.2, "gust"), ("S14", 2.3, "impact"), ("S14", 3.2, "magic"),
    ("S15", 1.8, "steps"), ("S15", 2.6, "steps"), ("S15", 3.4, "land"), ("S15", 3.8, "land"), ("S15", 4.2, "ui_open"),
    ("S16", 2.6, "magic"),
    ("S17", 0.5, "click"), ("S17", 1.6, "click")] + [("S17", round(0.3 + 0.7 * i, 2), "bloop") for i in range(4)] + [
    ("S17", 2.9, "ui_open"), ("S17", 4.0, "react"),
    ("S18", 0.1, "steps"), ("S18", 4.2, "gust")]
