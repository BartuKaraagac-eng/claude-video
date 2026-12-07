"""EP003 "The Door Next to Your Bed" - episode config for engine/post.py (see episodes/ep002/episode.py for a full example).

NAME        output file stem
vo_plan(at) VO lines split into pieces, each anchored to picture: (VO id, [(first word of the piece, absolute start | None)])
            None = run on right after the previous piece. at(shot, dt) = absolute time of a shot-local moment.
            The first word must match the VO line's first word exactly ("Me," keeps its comma). "I|felt" = two-word match.
SFX         (shot, shot-local t, kind) - kinds: see build_audio in engine/post.py
            (boing, whoosh_up, whoosh_fast, sparkle, pour, splat, hop, land, slide_up, steps, steps_small, kid_steps,
             ratchet1/3/_fast, taunt, ting/ting2/ting3, rip, click, pop, cast, engine, bloop, tear, tear_up, blow)
AMB_KIND    set_name -> ambience kind (room, street, rain, yard, evening, school, wind); engine defaults cover the stages
CAPTION_LOW (first shot, last shot) windows where captions sit lower (small figures at caption height)
MUSIC_GAIN  optional, 1.0 = channel default level
"""
NAME = "EP003"
TITLE = "The Door Next to Your Bed"


def vo_plan(at):
    return [
        ("V01", [("In", at("S01", 0.1))]),
        ("V02", [("Fall", at("S02A", 1.12))]),
        ("V03", [("Tomorrow's", at("S03A", 0.5))]),
        ("V04", [("Okay,", at("S03B", 0.0))]),                                    # "Later." as his wave ends
        ("V05", [("So", at("S05A", 0.3))]),
        ("V06", [("Rule", at("S05B", 0.2))]),
        ("V07", [("Her", at("S07B", 0.4))]),
        ("V08", [("I", at("S08", 0.5))]),
        ("V09", [("And", at("S09", 0.3)), ("With", at("S10", 0.2))]),
        ("V10", [("Because", at("S11", 0.4))]),
        ("V11", [("Uh-oh.", at("S12A", 1.0))]),
        ("V12", [("I", at("S13A", 0.35)), ("I", at("S13B", 0.25))]),
        ("V13", [("We", at("S14", 3.84))]),                                       # "moon" as she touches it
        ("V14", [("Turns", at("S15", 3.3)), ("little", at("S16", 0.5))]),
    ]


AMB_KIND = {"ep3_bedroom_n": "night", "ep3_bedroom_d": "morning", "ep3_dream": "dream", "ep3_disco": "dream"}

# ---- audio v2: own adaptive score (no user track; the producer adds a sound on TikTok, see the *_nomusic exports)
MUSIC = "score"
MUSIC_MOOD = {"S01": "mystic", "S02A": "warm", "S03A": "light", "S04": "rest", "S05A": "tense", "S06": "mystic", "S07B": "epic",
              "S08": "light", "S11": "warm", "S12A": "tense", "S13A": "warm", "S14": "light"}
MUSIC_CUES = [("S03B", 6.05, "stop", 0.9),               # "Later." - the music drops out with her face
              ("S06", 1.3, "riser", 1.2),                # build into the step through the portal
              ("S12A", 0.55, "hit"),                     # she sees him
              ("S16", 1.9, "hit")]                       # the camera flash: the twist
VO_INTENT = {"V04": "sigh before 'I said, Later.'", "V06": "whisper: sneaking past the sleeping dreamer",
             "V07": "awed, slow reveal", "V09": "softly: the emotional turn", "V10": "sad and sincere: the emotional low point",
             "V11": "nervous staccato", "V14": "sigh before the punchline"}
CAPTION_LOW = [("S03A", "S03A", 110), ("S08", "S08"), ("S14", "S14")]   # S03A: under their feet (moon lamp above them)
_HOPS4 = [("S14", 0.55 + 0.42 * k, "hop") for k in range(8)]
SFX = [
    ("S01", 0.05, "sparkle"),
    ("S02B", 0.15, "sparkle"),
    ("S03A", 0.8, "bloop"), ("S03A", 2.2, "bloop"), ("S03A", 3.6, "bloop"),
    ("S03B", 1.2, "bloop"), ("S03B", 3.0, "bloop"), ("S03B", 6.05, "whoosh_fast"),
    ("S05A", 0.1, "steps_small"),
    ("S06", 0.6, "ting"), ("S06", 1.3, "whoosh_up"),
    ("S07A", 0.5, "land"),
    ("S08", 0.1, "steps"),
    ("S09", 1.3, "hop"), ("S09", 1.75, "pop"), ("S09", 2.7, "hop"), ("S09", 3.15, "pop"),
    ("S10", 0.95, "hop"), ("S10", 1.4, "pop"),
    ("S12A", 0.55, "ting2"),
    ("S12B", 0.0, "tear_up"), ("S12B", 0.6, "whoosh_up"), ("S12B", 1.6, "sparkle"),
    ("S13A", 0.85, "ting"),
] + _HOPS4 + [
    ("S14", 4.26, "hop"), ("S14", 4.56, "sparkle"), ("S14", 4.86, "land"),          # her jump to the moon, landing
    ("S15", 0.0, "boing"), ("S15", 1.35, "whoosh_fast"), ("S15", 2.7, "whoosh_fast"), ("S15", 3.2, "sparkle"),
    ("S16", 1.9, "click"), ("S16", 1.95, "ting"),
]
# audio v2 layer 3: foley + magic accents, every quiet gap filled
SFX += [
    ("S01", 0.05, "magic"), ("S01", 1.5, "gust"),
    ("S02B", 0.15, "magic"),
    ("S03A", 1.4, "click"), ("S03A", 3.0, "click"),
    ("S03B", 0.5, "cloth"), ("S03B", 2.0, "click"), ("S03B", 4.0, "click"),
    ("S05B", 0.2, "magic"), ("S05B", 0.5, "cloth"), ("S05B", 1.8, "cloth"),
    ("S06", 0.2, "magic"), ("S06", 1.4, "gust"),
    ("S07B", 0.1, "gust"), ("S07B", 1.2, "magic"),
    ("S08", 2.5, "steps"),
    ("S12A", 0.5, "react"), ("S12B", 0.2, "gust"), ("S12B", 0.3, "impact"),
    ("S13A", 0.2, "cloth"), ("S13B", 0.5, "cloth"),
    ("S16", 0.3, "magic"), ("S16", 3.0, "react"),
]
