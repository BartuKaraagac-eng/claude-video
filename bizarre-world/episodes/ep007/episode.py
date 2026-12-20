"""EP007 "The Weakest Human - Part 3: Rise of the Shadow Monarch" - episode config for engine/post.py
(keys: see episodes/_template/episode.py).

VO: PLATZHALTER (Kokoro am_fenrir, tempo 1.134 = the measured pace of the producer's Adam take x1.20), one file per
script line V01..V40 (vo/). The producer replaces it with Adam x1.20 later: install the new pieces with the same ids,
then t7.py retimes every shot and every anchor below automatically (the voice leads, the picture follows).
Never apply x1.20 to a take that was already sped up.
Sound: snd7 (on top of snd6) adds the episode's SFX kinds and beds (vault, night_sq); engine files untouched."""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
for _d in ("ep006",):
    _p = os.path.join(os.path.dirname(_HERE), _d)
    if _p not in sys.path:
        sys.path.append(_p)

import snd7  # noqa: E402,F401  (registers the episode's SFX kinds and ambience beds)
import t7    # noqa: E402

NAME = "EP007"
TITLE = "The Weakest Human - Part 3: Rise of the Shadow Monarch"
L, D = t7.L, t7.dur


def _shot_of(t_abs):
    cur = t7.ORDER[0]
    for n in t7.ORDER:
        if t7.START[n] <= t_abs + 1e-6:
            cur = n
    return cur


def _anchors():
    out = []
    for v in sorted(t7.VO_T):
        t0 = t7.VO_T[v]
        s = _shot_of(t0)
        out.append((v, t7.W[v]["words"][0]["text"], s, round(t0 - t7.START[s], 3)))
    return out


_ANCH = _anchors()


def vo_plan(at):
    return [(v, [(w, at(s, dt))]) for v, w, s, dt in _ANCH]


CAPTION_MODE = "words"
CAPTION_WORDS_MAX = 1
CAPTION_BASE = "&H0030E6FF&"
CAPTION_BIG = 128
CAPTION_HL = {w: "gold" for w in ("thirty", "seventy", "eighty", "ninety", "ninetynine", "hundred", "one")}
CAPTION_HL.update({w: "red" for w in ("zero", "disappear", "no", "stolen", "steal", "crack", "forgotten", "fairy")})
CAPTION_HL.update({w: "blue" for w in ("quest", "arrow", "screens", "tanks", "console")})
CAPTION_HL.update({w: "violet" for w in ("purple", "portal", "monarch", "hidden", "class", "bowed", "symbol", "shadow", "shadows")})
CAPTION_HL_COLS = {"gold": "&H00FFFFFF&", "violet": "&H00FF70E0&"}
CAPTION_LOW = []

AMB_KIND = {"ep6_control_v1": "control", "ep4_room_n5": "night", "ep7_vault_v1": "vault", "ep7_square_night_v1": "night_sq"}
MUSIC = "score"
MUSIC_MOOD = {"H01": "tense", "H04": "mystic", "R01": "light", "A01": "mystic", "V01": "mystic", "V02": "tense", "V03": "rest",
              "P01": "mystic", "O01": "tense", "O05": "rest", "D01": "warm", "D03": "epic", "X01": "tense", "X03": "epic",
              "X06": "warm", "M01": "rest", "M02": "epic", "Z01": "warm", "Z04": "rest", "Z05": "warm"}
MUSIC_CUES = [("H02", L("H02", "V02", "zero", 0.05), "hit"), ("H03", 0.05, "stop", 0.5), ("H04", L("H04", "V04", "quest", -0.1), "hit"),
              ("V02", L("V02", "V09", "shadow", 0.1), "hit"), ("P04", L("P04", "V15", "same", -0.1), "hit"),
              ("D02", D("D02") - 0.4, "riser", 0.35), ("D03", 0.12, "hit"), ("X03", 0.15, "hit"),
              ("M01", 0.0, "stop", 0.7), ("M01", L("M01", "V30", "quest", -0.55), "hit"), ("M02", L("M02", "V31", "hundred", -0.05), "hit"),
              ("M04", L("M04", "V33", "shadow", -0.15), "hit"), ("M07", 0.45, "hit"), ("Z04", 0.0, "stop", 0.6)]
VO_INTENT = {v: "PLATZHALTER Kokoro (am_fenrir, tempo 1.134) - wird durch den Adam-Take x1.20 ersetzt" for v, *_ in _ANCH}


def _m02():
    out = []
    for j, w in enumerate(("seventy", "eighty", "ninety", "ninety-nine")):
        out.append(("M02", L("M02", "V31", w, -0.05), "lv_tick"))
    t100 = L("M02", "V31", "hundred", -0.05)
    return out + [("M02", t100, "lv_hundred"), ("M02", t100 + 0.05, "shock_ring")]


SFX = [
    # hook: the control room, the vanishing baker, CONFIRM, ACCESS DENIED, the purple window
    ("H01", 0.05, "ui_open"), ("H01", 0.1, "server_hum_up"), ("H01", L("H01", "V01", "disappear", -0.05), "glitch"),
    ("H01", L("H01", "V01", "disappear", 0.05), "transform"),
    ("H02", 0.1, "keys"), ("H02", L("H02", "V02", "zero", 0.05), "click_big"),
    ("H03", 0.05, "denied"), ("H03", 0.35, "glitch"), ("H03", L("H03", "V03", "not", 0.0), "react"),
    ("H04", 0.15, "glitch"), ("H04", 0.6, "glitch"), ("H04", L("H04", "V04", "quest", -0.1), "ui_open"),
    ("H04", L("H04", "V04", "quest", 0.0), "magic"),
    # the arrow, the statue, the hatch
    ("R01", 0.05, "ui_open"), ("R01", 0.5, "react"), ("R02", 0.1, "ui_open"), ("R02", 0.6, "cloth"), ("R02", 0.9, "magic"),
    ("A01", 0.0, "steps"), ("A01", 0.75, "steps"), ("A02", 0.25, "stone_slide"), ("A02", 0.7, "magic"), ("A02", 0.3, "gust"),
    # the vault: screens, the baker's file, the tanks
    ("V01", 0.0, "steps"), ("V01", 0.2, "server_hum_up"), ("V01", 1.6, "steps"),
    ("V02", 0.1, "ui_open"), ("V02", L("V02", "V08", "zero", -0.1), "beep_err"), ("V02", L("V02", "V09", "photo", 0.0), "transform"),
    ("V02", L("V02", "V09", "shadow", 0.1), "impact"),
    ("V03", 0.2, "heartbeat"), ("V04", 0.1, "keys"), ("V04", 1.2, "beep_err"),
    # the prophecy stone
    ("P01", 0.1, "gust"), ("P01", 0.6, "magic"), ("P02", 0.25, "glitch"),
    ("P03", L("P03", "V14", "weakest", -0.05), "tick"), ("P03", L("P03", "V14", "rule", -0.05), "tick"),
    ("P03", L("P03", "V14", "forgotten", -0.05), "tick"), ("P04", 0.1, "ui_open"), ("P04", L("P04", "V15", "same", -0.1), "magic"),
    # the mayor's offer, the memories
    ("O01", 0.05, "react"), ("O01", 0.3, "steps"), ("O02", 0.0, "steps"), ("O02", 0.5, "cloth"), ("O02", L("O02", "V17", "until", -0.1), "cloth"),
    ("O03", 0.3, "cloth"), ("O03", 0.6, "energy_rush"), ("O04", 0.4, "heartbeat"), ("O05", 0.2, "heartbeat"), ("O05", 1.0, "cloth"),
    ("O06", 0.0, "whoosh_split"), ("O07", 0.0, "whoosh_split"), ("O07", 0.4, "chirp_imp"),
    # the decision, the tanks burst
    ("D01", L("D01", "V22", "no", -0.1), "cloth"), ("D01", L("D01", "V22", "touched", 0.1), "ui_open"),
    ("D01", L("D01", "V22", "touched", 0.15), "magic"),
    ("D02", L("D02", "V23", "switched", 0.0), "ui_open"), ("D02", L("D02", "V23", "switched", 0.05), "pulse_up"),
    ("D03", 0.1, "impact"), ("D03", 0.12, "glass_burst"), ("D03", 0.3, "energy_rush"),
    # the portal, the town looks up, the shadows pour out
    ("X01", 0.0, "power_down"), ("X02", 0.15, "glitch"), ("X02", 0.45, "magic"),
    ("X03", 0.1, "portal_open"), ("X03", 1.2, "portal_hum"),
    ("X04", 0.25, "crowd_gasp"), ("X04", 0.6, "react"),
    ("X05", 0.0, "swarm"), ("X05", 0.3, "portal_hum"), ("X05", 0.9, "swarm"),
    ("X06", 0.2, "imp_patter"), ("X06", L("X06", "V29", "spotted", -0.1), "chirp_imp"), ("X06", L("X06", "V29", "spotted", 0.4), "imp_patter"),
    # the transformation
    ("M01", 0.0, "portal_hum"), ("M01", L("M01", "V30", "quest", -0.55), "ui_open"), ("M01", L("M01", "V30", "quest", -0.5), "pulse_up"),
] + _m02() + [
    ("M03", 0.05, "energy_rush"), ("M03", 0.9, "magic"),
    ("M04", 0.25, "magic"), ("M04", 0.3, "heartbeat"), ("M04", L("M04", "V33", "shadow", -0.15), "ui_open"),
    ("M04", L("M04", "V33", "shadow", -0.12), "impact"),
    ("M05", 0.1, "bow_wave"), ("M05", 0.4, "cloth"), ("M06", 0.2, "heartbeat"), ("M06", 0.6, "crowd_gasp"),
    ("M07", 0.1, "cloth"), ("M07", 0.45, "shock_ring"),
    # the shadows become people again, the end
    ("Z01", 0.15, "cloth"), ("Z01", L("Z01", "V36", "shadows", 0.0), "transform"), ("Z01", L("Z01", "V36", "shadows", 0.35), "transform"),
    ("Z01", L("Z01", "V36", "people", 0.1), "crowd_gasp"),
    ("Z02", 0.2, "crowd_joy"), ("Z02", 0.4, "cloth"), ("Z02", 0.9, "cloth"),
    ("Z03", 0.2, "react"), ("Z03", 1.5, "cloth"),
    ("Z04", 0.0, "power_down"), ("Z04", 0.5, "system_off"),
    ("Z05", 0.2, "crowd_joy"), ("Z05", 1.2, "energy_rush"), ("Z05", 2.2, "magic"),
]
