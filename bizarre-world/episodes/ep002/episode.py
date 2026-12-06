"""EP002 "Everything Falls Up" - episode config for the engine's post (engine/post.py).

NAME        output file stem
vo_plan(at) VO lines split into pieces, each anchored to picture: (VO id, [(first word of the piece, absolute start | None)])
            None = run on right after the previous piece. at(shot, dt) gives the absolute time of a shot-local moment.
SFX         (shot, shot-local t, kind) - kinds: see build_audio in engine/post.py
AMB_KIND    set_name -> ambience kind
CAPTION_LOW (first shot, last shot) windows where captions sit lower (small figures at caption height)
"""
import math

NAME = "EP002"
TITLE = "Everything Falls Up"


def vo_plan(at):
    return [
        ("V01", [("In", at("S01", 0.5)), ("everything", at("S02", 0.55))]),
        ("V02", [("Drop", at("S03", 0.25)), ("Every", None), ("Dad", at("S04", 0.15)), ("He", None)]),
        ("V03", [("People", at("S05", 0.2)), ("So", None), ("Anything", None)]),
        ("V04", [("Rain", at("S06A", 0.3)), ("You", None), ("Just", at("S06B", 0.35))]),
        ("V05", [("Balloons", at("S07", 0.2)), ("Nobody", None), ("Kids", None)]),
        ("V06", [("Outside", at("S08A", 0.2)), ("Whatever", None), ("Those", at("S08B", 1.0))]),
        ("V07", [("Me,", at("S09A", 0.1)), ("At", at("S09B", 0.15)), ("At", at("S09C", 0.1)), ("Last", at("S09D", 0.15))]),
        ("V08", [("At", at("S10", 0.25)), ("My", None)]),
        ("V09", [("Grandma", at("S11A", 0.2)), ("She", None), ("I", at("S11B", 1.4))]),
        ("V10", [("This", at("S12A", 0.1)), ("I", at("S12B", 0.3)), ("This", None)]),
        ("V11", [("Then", at("S13", 0.2)), ("So", None)]),
        ("V12", [("Balloons", at("S14A", 0.15)), ("So", None), ("I|felt", at("S14B", 0.3))]),
        ("V14", [("So", at("S16A", 1.6)), ("I", at("S16B", 0.3)), ("I", None)]),
        ("V15", [("It's", at("S17", 1.25)), ("The", None)]),
        ("V16", [("She", at("S18A", 0.2)), ("She", None), ("Grandpa's", at("S18B", 0.15)), ("So", at("S18C", 0.1))]),
        ("V17", [("She", at("S19", 0.3)), ("We", None)]),
        ("V18", [("Somewhere", at("S20", 1.5))]),
    ]


AMB_KIND = {"bank": "street", "bank2": "street", "bank_rain": "rain", "bank_rain2": "rain", "kitchen2": "room", "kitchen3": "room", "yard": "yard", "yard_sky": "yard", "school": "school",
            "gma_window": "evening", "highsky": "wind"}

CAPTION_LOW = [("S09B", "S09D")]      # flashbacks: kid Tiko is small, captions would cover his face

SFX = [  # (shot, local t, kind)
    ("S01", 1.0, "boing"), ("S01", 1.05, "whoosh_up"), ("S02", 1.05, "sparkle"),
    ("S03", 0.75, "pour"), ("S04", 1.95, "splat"), ("S05", 0.55, "hop"), ("S05", 1.35, "land"), ("S05", 4.6, "slide_up"),
    ("S07", 0.3, "steps_small"), ("S08B", 0.2, "ratchet3"),
    ("S10", 5.0, "tear"), ("S10", 5.8, "tear_up"),
    ("S09B", 0.75, "slide_up"), ("S09C", 0.25, "kid_steps"), ("S09C", 1.05, "hop"), ("S09C", 1.2, "slide_up"), ("S09C", 1.5, "land"), ("S09D", 0.75, "slide_up"), ("S10", 0.6, "taunt"),
    ("S12A", 0.4, "ting"), ("S12B", 1.0, "rip"), ("S12B", 2.0, "rip"), ("S12B", 3.0, "rip"),
    ("S13", 1.45, "ting"), ("S13", 3.6, "click"), ("S14A", 0.75, "whoosh_up"), ("S14B", 0.0, "steps"),
    ("S15A", 1.3, "pop"), ("S15B", 0.05, "whoosh_fast"), ("S16A", 0.5, "hop"), ("S16A", 0.55, "slide_up"), ("S16A", 1.1, "click"),
    ("S16A", 1.55, "land"), ("S17", 1.45, "rip"), ("S17", 1.45, "sparkle"), ("S17", 1.8, "ratchet1"),
    ("S18A", 1.3, "cast"), ("S18A", 1.4, "ratchet_fast"), ("S18B", 0.0, "ratchet3"), ("S18C", 0.9, "ting"), ("S18C", 1.05, "ting2"),
    ("S18C", 1.2, "ting3"), ("S20", 0.0, "engine"), ("S20", 2.5, "whoosh_fast"), ("S20", 3.7, "blow"), ("S20", 5.2, "sparkle"),
]


for _sd in (0.0, 1.3):
    for _n in range(1, 14):
        _t = (_n * math.pi - _sd) / 6.2
        if 0.1 < _t < 6.2:
            SFX.append(("S07", _t, "bloop"))
