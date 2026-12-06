"""EP000 "Untitled" - episode config for engine/post.py (see episodes/ep002/episode.py for a full example).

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
NAME = "EP000"
TITLE = "Untitled"


def vo_plan(at):
    return [
        ("V01", [("In", at("S01", 0.3))]),
        ("V02", [("Grandma", at("S02", 0.2))]),
    ]


AMB_KIND = {}
CAPTION_LOW = []
SFX = [
    ("S02", 0.4, "ting"),
]
