"""EP008 "The Tree That Talks Too Much" - episode config for engine/post.py (keys: see episodes/_template/episode.py).

VO: PLATZHALTER (Kokoro am_fenrir, tempo 1.134 = the measured pace of the producer's Adam take x1.20), one file per
script line V01..V37 (vo/). The producer replaces it with Adam x1.20 later: install the new pieces with the same ids,
then t8.py retimes every shot and every anchor below automatically (the voice leads, the picture follows).
Never apply x1.20 to a take that was already sped up.
Sound: snd8 (on top of snd6 + snd7) adds the episode's SFX kinds and beds (park, archive, villa, limit, night kitchen);
engine files untouched."""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
for _d in ("ep006", "ep007"):
    _p = os.path.join(os.path.dirname(_HERE), _d)
    if _p not in sys.path:
        sys.path.append(_p)

import snd8  # noqa: E402,F401  (registers the episode's SFX kinds and ambience beds)
import t8    # noqa: E402

NAME = "EP008"
TITLE = "The Tree That Talks Too Much"
L, D = t8.L, t8.dur


def _shot_of(t_abs):
    cur = t8.ORDER[0]
    for n in t8.ORDER:
        if t8.START[n] <= t_abs + 1e-6:
            cur = n
    return cur


def _anchors():
    out = []
    for v in sorted(t8.VO_T):
        t0 = t8.VO_T[v]
        s = _shot_of(t0)
        out.append((v, t8.W[v]["words"][0]["text"], s, round(t0 - t8.START[s], 3)))
    return out


_ANCH = _anchors()


def vo_plan(at):
    return [(v, [(w, at(s, dt))]) for v, w, s, dt in _ANCH]


CAPTION_MODE = "words"
CAPTION_WORDS_MAX = 1
CAPTION_BASE = "&H0030E6FF&"
CAPTION_BIG = 128
CAPTION_HL = {w: "gold" for w in ("eighty", "eightyfour", "seventynine", "hundred", "ten", "fourteen", "thousand", "seven", "four",
                                  "gold", "midnight")}
CAPTION_HL.update({w: "green" for w in ("tree", "trees", "whisper")})
CAPTION_HL.update({w: "red" for w in ("never", "snatched", "report", "forgotten", "younger", "papers")})
CAPTION_HL.update({w: "violet" for w in ("purple", "grandma", "blossoms")})
CAPTION_HL_COLS = {"gold": "&H00FFFFFF&", "violet": "&H00FF70E0&"}
CAPTION_LOW = []

AMB_KIND = {"ep8_park_v1": "park_night", "ep8_park_day_v1": "park_day", "ep8_limit_v2": "limit", "ep8_villa_v1": "villa",
            "ep8_villa_eve_v1": "villa", "ep8_archive_v1": "archive", "ep8_square_v1": "night_sq", "ep8_yard_v1": "yard",
            "ep8_yard_eve_v1": "evening", "ep8_kitchen_v1": "morning", "ep8_kitchen_n_v1": "kitchen_n"}
MUSIC = "score"
MUSIC_MOOD = {"B01": "mystic", "B04": "rest", "B05": "mystic", "G01": "light", "R01": "tense", "R03": "mystic", "R04": "tense",
              "I01": "light", "I02": "rest", "I03": "warm", "S02": "light", "S03": "warm", "K01": "tense", "K02": "rest", "K03": "tense",
              "E01": "tense", "E06": "mystic", "D02": "mystic", "W01": "rest", "W02": "warm", "W03": "tense", "W06": "epic",
              "W08": "warm", "Z02": "rest", "Z03": "warm", "Z04": "light", "Z05": "epic", "Z06": "warm", "Z07": "rest", "Z08": "warm"}
MUSIC_CUES = [("B01", 1.72, "hit"), ("B02", 0.05, "hit"), ("I02", 0.0, "stop", 0.6), ("K01", L("K01", "V16", "brass", 0.0), "hit"),
              ("E04", L("E04", "V19", "every", 0.3), "hit"), ("D02", L("D02", "V23", "purple", -0.05), "hit"),
              ("W01", L("W01", "V24", "eighty-four", -0.05), "hit"), ("W02", 0.0, "stop", 0.75), ("W05", D("W05") - 0.4, "riser", 0.35),
              ("W06", 0.02, "hit"), ("W07", 0.25, "hit"), ("Z05", 0.8, "riser", 0.4), ("Z05", 1.43, "hit"),
              ("Z06", 1.28, "hit")]
VO_INTENT = {v: "PLATZHALTER Kokoro (am_fenrir, tempo 1.134) - wird durch den Adam-Take x1.20 ersetzt" for v, *_ in _ANCH}

SFX = [
    # hook: Walter becomes a tree at his midnight party; the clock; the hat; the guests leave; the trees whisper
    ("B01", 0.0, "leaf_swirl"), ("B01", 0.1, "crowd_joy"), ("B01", 1.72, "crowd_gasp"), ("B01", 1.95, "tree_grow"), ("B01", 2.3, "applause"),
    ("B02", 0.03, "bong"), ("B02", 0.65, "cloth"), ("B02", 0.8, "rustle"),
    ("B03", 0.42, "hat_drop"), ("B03", 0.45, "rustle"),
    ("B04", 0.0, "steps"), ("B04", 0.9, "cloth"),
    ("B05", 0.3, "whisper_tree"), ("B05", 1.2, "rustle"), ("B05", 1.4, "magic"),
    # the rule's world: the dog, the town limit, the swing
    ("G01", 0.2, "sniff"), ("G01", 0.95, "dog_jump"), ("G01", 1.55, "land"),
    ("G02", 0.2, "gust"), ("G02", 1.2, "rustle"),
    ("G03", 0.1, "swing"), ("G03", 1.0, "swing"), ("G03", 0.5, "hop"),
    # the richest man
    ("R01", 0.8, "cloth"), ("R01", 1.6, "tick"),
    ("R02", 0.75, "blow"), ("R02", 1.05, "applause"),
    ("R03", 0.0, "steps"), ("R03", 0.6, "paper"), ("R03", 1.0, "drawer_shut"),
    ("R04", 0.4, "car_door"), ("R04", 0.6, "steps"), ("R04", 2.0, "thud_body"), ("R04", 2.4, "paper"), ("R04", 2.7, "click_big"),
    # Tiko and Grandma
    ("I01", 0.0, "applause"), ("I01", 0.1, "confetti"), ("I01", 1.0, "applause"),
    ("I02", 0.0, "applause"),
    ("I03", 0.3, "cloth"), ("I03", 1.9, "ting"),
    ("S01", 0.2, "spoon_clink"), ("S01", 0.9, "paper"), ("S01", 1.6, "pen_click"),
    ("S02", 0.3, "tick"), ("S02", 0.55, "tick"), ("S02", 0.9, "blow"), ("S02", 1.3, "react"),
    ("S03", 0.2, "cloth"), ("S03", 1.0, "whoosh_up"),
    ("S04", 0.6, "cloth"), ("S04", 1.5, "magic"), ("S04", L("S04", "V15", "talks", -0.1), "rustle"),
    # the plate arrives, seven days
    ("K01", 0.1, "door"), ("K01", 0.5, "cloth"), ("K01", L("K01", "V16", "brass", 0.0), "ting"),
    ("K02", 0.3, "clock_tick"), ("K02", 1.3, "clock_tick"),
    ("K03", 0.35, "heartbeat"), ("K03", 0.8, "cloth"),
    # the deal: the jar, the laugh, the gate
    ("E01", 0.06, "rip_paper"),
    ("E02", 0.0, "steps"), ("E02", 1.2, "tick"),
    ("E03", 0.5, "jar"), ("E03", 1.5, "coin"), ("E03", 1.6, "jar"),
    ("E04", 0.2, "react"), ("E04", L("E04", "V19", "every", -0.07), "gate_creak"), ("E04", L("E04", "V19", "every", 0.3), "gate_shut"),
    ("E05", 0.1, "rip_paper"), ("E05", 0.9, "car_door"), ("E05", 1.1, "steps"), ("E05", 2.0, "kid_steps"),
    ("E06", 0.05, "click_big"), ("E06", 0.3, "cloth"), ("E06", L("E06", "V21", "pencil", 0.0), "ting"),
    # the archive: the drawer, the purple ink, eighty-four
    ("D01", 0.1, "clock_tick"), ("D01", 0.95, "steps"), ("D01", L("D01", "V22", "I", 0.67), "drawer"),
    ("D02", 0.3, "paper"), ("D02", L("D02", "V23", "purple", -0.05), "heartbeat"), ("D02", L("D02", "V23", "purple", 0.0), "ting2"),
    ("W01", 0.2, "paper"), ("W01", L("W01", "V24", "eighty-four", -0.05), "heartbeat"),
    ("W02", 0.3, "heartbeat"), ("W02", L("W02", "V25", "She", -0.06), "whoosh_split"),
    # caught; midnight; the richest man becomes a tree
    ("W03", 0.0, "click_big"), ("W03", 0.2, "steps"), ("W03", L("W03", "V26", "snatched", -0.05), "paper"),
    ("W04", 0.3, "paper"), ("W04", 0.9, "cloth"),
    ("W05", 0.1, "clock_tick"), ("W05", 0.15, "cloth"), ("W05", L("W05", "V28", "didn't", 0.0), "cloth"), ("W05", 1.1, "clock_tick"),
    ("W06", 0.02, "bong"), ("W06", L("W06", "V29", "He'd", 0.25), "ting"),
    ("W07", 0.0, "leaf_swirl"), ("W07", 0.0, "tree_grow"), ("W07", 0.1, "gust"), ("W07", 0.8, "flash_drop"),
    ("W08", 0.1, "paper"), ("W08", 0.55, "drawer_shut"),
    ("W09", 0.0, "door"), ("W09", 0.2, "kid_steps"), ("W09", 0.8, "kid_steps"),
    # home: the pen, 'You said ten'
    ("Z01", 0.05, "door"), ("Z01", 0.6, "cloth"),
    ("Z02", 0.1, "cloth"), ("Z02", 0.5, "cloth"),
    ("Z03", 0.3, "cloth"),
    # Sunday at midnight: eighty-four candles, her tree; the bench
    ("Z04", 0.0, "crowd_joy"), ("Z04", 0.5, "tick"), ("Z04", 0.8, "tick"), ("Z04", 1.05, "tick"),
    ("Z05", 0.1, "tick"), ("Z05", 0.4, "tick"), ("Z05", 1.15, "blow"), ("Z05", 1.43, "leaf_swirl"), ("Z05", 1.5, "magic"),
    ("Z05", 1.88, "tree_grow"),
    ("Z06", 0.0, "tree_grow"), ("Z06", L("Z06", "V35", "purple", -0.15), "blossom"), ("Z06", 0.6, "crowd_gasp"),
    ("Z06", L("Z06", "V35", "glasses", -0.12), "ting"),
    ("Z07", 0.6, "whisper_tree"), ("Z07", L("Z07", "V36", "whisper", 0.0), "rustle"), ("Z07", 2.0, "magic"),
    ("Z08", L("Z08", "V37", "talks", -0.15), "rustle"), ("Z08", L("Z08", "V37", "talks", 0.0), "whisper_tree"),
    ("Z08", L("Z08", "V37", "talks", 0.3), "rustle"),
]
