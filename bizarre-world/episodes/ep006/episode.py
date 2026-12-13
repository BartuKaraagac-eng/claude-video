"""EP006 "The Weakest Human - Part 2" - episode config for engine/post.py (keys: see episodes/_template/episode.py).

VO: PLACEHOLDER voice (Kokoro am_fenrir, Apache-2.0, local; pitch x1.28, tempo x1.25), one file per sentence (V09a ...),
until the producer records the lines with ElevenLabs Adam (writers/4_skript_elevenlabs.md). Captions word by word.
Sound: snd6 adds the episode's own SFX kinds (dragon wings, roar, growls, claws, the tear, calendar rip, coin, crowd,
keys, the CONFIRM click ...) and beds (shadow, square, control, dawn); engine files untouched."""
import snd6  # noqa: F401  (registers the episode's SFX kinds and ambience beds)

NAME = "EP006"
TITLE = "The Weakest Human – Part 2"

_ANCH = [  # V5 (13.12.): VO laeuft durch, Shots folgen der Stimme. Plan: writers/7_vo_timing.md
         ("V01", "In", "E01", 0.0), ("V02", "Nobody", "E02", 0.1), ("V03", "Well,", "E03", 0.1), ("V04", "But", "E04", 0.1),
         ("V05", "Everyone", "E04", 1.49), ("V06", "I", "F01", 0.97), ("V07", "I", "F02", 1.58), ("V08", "Then", "F03", 1.26),
         ("V09a", "I", "R01", 0.1), ("V09b", "Then", "R02", 0.1), ("V09c", "Last", "R03", 0.1), ("V10c", "I", "R04", 0.1),
         ("V10a", "Midnight.", "R05", 0.35), ("V10b", "Levels", "R05", 1.88), ("V11a", "Day", "M01", 0.1), ("V11b", "Day", "M02", 0.1),
         ("V11c", "Day", "M03", 0.1), ("V12a", "Day", "M04", 0.1), ("V12b", "Day", "M05", 0.1), ("V12c", "Day", "M06", 0.1),
         ("V13a", "Day", "M07", 0.1), ("V13b", "Day", "M08", 0.1), ("V14a", "Kids", "C01", 0.1), ("V14b", "Axel", "C03", 0.1),
         ("V15a", "Then", "B01", 0.1), ("V15b", "He", "B02", 0.45), ("V16a", "Under", "K01", 0.1), ("V16b", "One", "K01", 2.89),
         ("V17", "He", "K02", 0.1),
]


def vo_plan(at):
    return [(v, [(w, at(s, dt))]) for v, w, s, dt in _ANCH]


CAPTION_MODE = "words"
CAPTION_WORDS_MAX = 1
CAPTION_BASE = "&H0030E6FF&"
CAPTION_BIG = 128
CAPTION_HL = {w: "gold" for w in ("two", "five", "thirteen", "twentyeight", "fiftytwo", "sixtyfive", "seat", "pat", "forty")}
CAPTION_HL.update({w: "red" for w in ("zero", "vanish", "ran", "monster", "tore", "fall", "anomaly", "name", "number", "alone",
                                      "clapping", "last")})
CAPTION_HL.update({w: "blue" for w in ("blue", "window", "midnight", "controller")})
CAPTION_HL_COLS = {"gold": "&H00FFFFFF&"}
CAPTION_LOW = [("E01", "E04", 300), ("R05", "R05", 260), ("M05", "M05", 260), ("C02", "C02", 260), ("K03", "K03", 260)]

AMB_KIND = {"shadowland2_v2": "shadow", "ep4_room_m5": "morning", "ep4_room_n5": "night", "street5_v4b": "square",
            "street5_v4b_dusk": "city", "ep5_hall_v2": "school", "ep6_control_v1": "control"}
MUSIC = "score"
MUSIC_MOOD = {"E01": "mystic", "E03": "tense", "F02": "rest", "F03": "mystic", "R01": "warm", "R03": "light", "R05": "warm",
              "M01": "light", "M06": "epic", "C01": "warm", "B01": "tense", "K01": "tense"}
MUSIC_CUES = [("E01", 0.32, "hit"), ("E04", 1.3, "riser", 0.3), ("E04", 1.6, "hit"), ("F01", 0.78, "stop", 1.6),
              ("F03", 1.4, "riser", 0.15), ("F03", 1.55, "hit"), ("R05", 0.75, "riser", 0.2), ("R05", 0.95, "hit"),
              ("M04", 0.95, "hit"), ("M05", 1.45, "hit"), ("M06", 0.0, "hit"), ("M07", 1.25, "hit"), ("M08", 0.75, "hit"),
              ("B01", 0.0, "stop", 0.4), ("K03", 0.75, "stop", 2.0)]
VO_INTENT = {v: "placeholder voice (Kokoro, local) until the producer's Adam take; tempo 0.92, no x1.25 (V5: 90 %+ speech coverage)" for v, *_ in _ANCH}

SFX = [
    # hook: the rift, the landing, the dragon, the climbers, the run
    ("E01", 0.0, "tear_open"), ("E01", 0.05, "gust"), ("E01", 0.32, "thud_body"), ("E01", 1.3, "wings"), ("E01", 1.4, "gust"),
    ("E02", 0.0, "wings"), ("E02", 0.9, "roar"), ("E02", 1.4, "gust"),
    ("E03", 0.05, "claws"), ("E03", 0.5, "gravel"), ("E03", 0.95, "growl"), ("E03", 1.6, "imp_patter"),
    ("E04", 0.3, "claws"), ("E04", 1.0, "growl"), ("E04", 1.55, "whoosh_fast"), ("E04", 1.7, "steps"), ("E04", 2.4, "steps"),
    ("E04", 2.2, "kid_breath"), ("E04", 3.0, "gravel"),
    # trip, cap, imp, tear
    ("F01", 0.3, "gravel"), ("F01", 0.78, "thud_body"), ("F01", 0.4, "cloth"),
    ("F02", 0.02, "cap_land"), ("F02", 0.3, "imp_patter"), ("F02", 0.2, "kid_breath"), ("F02", 1.2, "chirp_imp"),
    ("F02", 1.65, "imp_patter"),
    ("F03", 0.35, "cloth"), ("F03", 0.95, "cloth"), ("F03", 1.05, "chirp_imp"), ("F03", 1.55, "tear_open"),
    ("F03", 2.0, "whoosh_fast"), ("F03", 2.5, "magic"),
    # home, the window, the work, midnight
    ("R01", 0.05, "magic"), ("R01", 0.42, "bed_bounce"), ("R01", 1.55, "ui_close"), ("R02", 0.1, "ui_open"),
    ("R03", 0.3, "react"), ("R03", 1.05, "cloth"), ("R03", 1.6, "cloth"), ("R03", 2.2, "cloth"), ("R03", 1.4, "tick"),
    ("R04", 0.0, "steps"), ("R04", 0.4, "kid_breath"),
    ("R05", 0.2, "tick"), ("R05", 0.35, "tick"), ("R05", 0.95, "pulse_up"),
    # montage: a calendar rip on every day card
    ("M01", 0.0, "rip_paper"), ("M01", 0.4, "cloth"), ("M01", 1.6, "thud_body"), ("M02", 0.0, "rip_paper"), ("M02", 0.75, "splash"),
    ("M02", 0.1, "steps"), ("M02", 1.3, "ting"), ("M03", 0.0, "rip_paper"), ("M03", 0.4, "spoon_clink"), ("M03", 1.5, "spoon_clink"),
    ("M03", 2.6, "coin"), ("M04", 0.0, "rip_paper"), ("M04", 0.4, "ting2"), ("M04", 1.05, "dog_jump"),
    ("M05", 0.0, "rip_paper"), ("M05", 1.3, "ting2"), ("M05", 1.6, "react"), ("M06", 0.0, "rip_paper"), ("M06", 0.05, "whoosh_fast"),
    ("M06", 0.1, "steps"), ("M07", 0.0, "rip_paper"), ("M07", 1.3, "ting2"), ("M07", 1.95, "cloth"), ("M07", 2.1, "cloth"),
    ("M08", 0.0, "rip_paper"), ("M08", 0.75, "pulse_up"),
    # society, mayor
    ("C01", 0.0, "kid_steps"), ("C01", 0.9, "cloth"), ("C02", 0.0, "whoosh_split"), ("C03", 0.3, "spoon_clink"),
    ("B01", 0.0, "crowd_cheer"), ("B02", 0.0, "crowd_cheer"), ("B02", 0.4, "sneeze_hit"),
    # control room, the click
    ("K01", 0.0, "door"), ("K01", 0.2, "server_hum_up"), ("K01", 1.9, "beep_err"), ("K01", 2.6, "beep_err"),
    ("K02", 0.3, "keys"), ("K02", 0.65, "keys"), ("K02", 0.95, "ui_open"), ("K03", 0.75, "click_big"),
]
