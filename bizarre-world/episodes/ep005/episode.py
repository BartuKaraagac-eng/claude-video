"""EP005 "The Weakest Human (Part 1)" - episode config for engine/post.py (keys: see episodes/_template/episode.py).

VO: PLACEHOLDER voice (Kokoro am_fenrir, Apache-2.0, local; pitch x1.28, tempo x1.25), one file per sentence V01-V31 + V32 (V2: hat on the way home);
V15-V17 re-made without the spoken sound words (Thud/Splash/Slam are SFX only)
(vo/words.json: word timings from a local ASR alignment, vo/asr_report.txt). Captions word by word, key words coloured."""
NAME = "EP005"
TITLE = "The Weakest Human (Part 1)"

_ANCH = [("V01", "S01", 0.05), ("V02", "S01", 2.17), ("V03", "S01", 3.2), ("V04", "S02", 1.2), ("V05", "S03", 0.1), ("V06", "S04", 0.3),
         ("V07", "S05", 0.1), ("V08", "S05", 2.35), ("V09", "S06", 0.1), ("V10", "S07", 0.1), ("V11", "S08", 0.1), ("V12", "S08", 1.65),
         ("V13", "S09", 0.2), ("V14", "S10", 0.1), ("V15", "S11", 0.05), ("V16", "S12", 0.05), ("V17", "S13", 0.1), ("V18", "S14", 0.1),
         ("V19", "S15", 0.15), ("V20", "S16", 0.1), ("V21", "S17", 0.2), ("V22", "S18", 0.1), ("V32", "S18B", 0.25), ("V23", "S19", 0.1), ("V24", "S20", 0.1),
         ("V25", "S21", 0.2), ("V26", "S22", 0.15), ("V27", "S23", 0.35), ("V28", "S23", 1.42), ("V29", "S24", 0.3), ("V30", "S25", 0.27),
         ("V31", "S26", 0.15)]
_FIRST = {"V01": "In", "V02": "It", "V03": "Hit", "V04": "Nobody", "V05": "Mine", "V06": "Guess", "V07": "The", "V08": "Our",
          "V09": "When", "V10": "My", "V11": "Even", "V12": "He", "V13": "Me?", "V14": "Then", "V15": "That", "V16": "Then",
          "V17": "Then", "V18": '"Nice', "V19": "Nobody", "V20": "In", "V21": '"One', "V22": "I", "V32": "On", "V23": "I", "V24": "My", "V25": "At",
          "V26": "Midnight.", "V27": "A", "V28": '"TIME', "V29": "My", "V30": "The", "V31": "Level"}


def vo_plan(at):
    return [(v, [(_FIRST[v], at(s, dt))]) for v, s, dt in _ANCH]


CAPTION_MODE = "words"
CAPTION_HL = {w: "gold" for w in ("eighty", "twentyseven", "twelve", "fifty", "love", "bless", "11:59", "grin", "grinned")}
CAPTION_HL.update({w: "red" for w in ("zero", "vanish", "drop", "next", "last", "loser", "hat", "midnight",
                                      "darkness", "red", "debt", "collecting", "fell", "question", "nobody")})
CAPTION_HL.update({w: "blue" for w in ("blue", "glow", "situps", "pushups", "kilometers", "deadline", "games", "ad")})

AMB_KIND = {"street_v1": "city", "street5_v2": "city", "street5_v3b": "city", "street5_v3b_dusk": "city", "street5_v4b": "city", "street5_v4b_dusk": "city", "ep4_room_m5": "morning", "ep4_room_n5": "night", "ep4_room_m": "morning", "ep5_hall_v1": "school", "ep5_hall_v2": "school",
            "ep4_room_n": "night"}
# V3 (reference style, ANALYSE.md 5.4): one word at a time, yellow with a thick dark outline, key words larger; gold -> white
CAPTION_WORDS_MAX = 1
CAPTION_BASE = "&H0030E6FF&"
CAPTION_BIG = 128
CAPTION_HL_COLS = {"gold": "&H00FFFFFF&"}
CAPTION_LOW = [("S16", "S18", 300), ("S21", "S21", 260), ("S24", "S24", 260)]   # V4: under the chin in the close-ups   # inside-locker close-ups: under his chin
MUSIC = "none"                                          # V2: no background music (producer, 11.12.)
MUSIC_MOOD = {"S01": "tense", "S02": "mystic", "S03": "tense", "S05": "light", "S07": "light", "S10": "tense", "S16": "mystic",
              "S19": "light", "S22": "tense", "S23": "epic", "S26": "mystic"}
MUSIC_CUES = [("S01", 2.72, "hit"), ("S01", 2.75, "stop", 0.6), ("S11", 1.33, "hit"), ("S13", 0.7, "hit"), ("S22", 0.2, "stop", 0.5),
              ("S24", 0.2, "riser", 1.0), ("S24", 1.2, "hit"), ("S25", 2.0, "hit"), ("S27", 0.1, "hit"), ("S27", 0.6, "stop", 0.3)]
VO_INTENT = {f"V{i:02d}": "ElevenLabs Adam, original pitch, tempo x1.25 on purpose (producer asked for x1.2-1.3, like the reference shorts)" for i in range(1, 33)}
SFX = [
    ("S01", 0.0, "steps"), ("S01", 0.45, "click"), ("S01", 0.5, "hop"), ("S01", 1.25, "impact"), ("S01", 1.28, "land"), ("S01", 1.32, "ui_close"),
    ("S01", 2.72, "ting"), ("S01", 2.75, "magic"), ("S01", 2.9, "sparkle"),
    ("S02", 0.0, "whoosh_up"), ("S02", 0.9, "steps"), ("S03", 0.6, "cloth"),
    ("S05", 0.3, "react"), ("S05", 0.5, "sparkle"), ("S06", 0.62, "pop"), ("S06", 1.78, "react"), ("S06", 1.85, "sparkle"),
    ("S07", 0.45, "taunt"), ("S08", 1.55, "whoosh_fast"), ("S08", 1.75, "ting2"), ("S09", 0.1, "kid_steps"), ("S09", 0.5, "steps"),
    ("S10", 0.0, "steps"), ("S10", 1.2, "steps"), ("S11", 0.95, "whoosh_fast"), ("S11", 1.33, "impact"), ("S11", 1.36, "land"),
    ("S12", 0.3, "cloth"), ("S12", 1.0, "pour"), ("S12", 1.95, "splat"), ("S13", 0.45, "whoosh_fast"), ("S13", 0.7, "door"),
    ("S13", 0.7, "impact"), ("S14", 0.3, "taunt"), ("S15", 0.1, "kid_steps"), ("S15", 0.7, "steps"), ("S16", 0.95, "ui_open"),
    ("S17", 1.45, "whoosh_fast"), ("S17", 2.6, "whoosh_fast"), ("S17", 3.9, "cloth"),
    ("S18B", 0.0, "kid_steps"), ("S18B", 1.1, "steps"), ("S18B", 1.5, "cloth"), ("S19", 1.25, "ting2"), ("S11", 1.45, "react"),
    ("S17", 0.62, "tick"), ("S17", 1.56, "tick"), ("S17", 2.12, "tick"), ("S17", 2.68, "chime"), ("S18", 0.5, "whoosh_fast"),
    ("S18", 0.6, "ui_close"), ("S19", 0.2, "click"), ("S19", 0.7, "click"), ("S20", 0.85, "cloth"),
    ("S21", 0.2, "tick"), ("S22", 0.2, "click"), ("S22", 0.2, "tick"), ("S23", 0.5, "alarm"),
    ("S23", 0.5, "ui_open"), ("S24", 1.2, "magic"), ("S25", 0.3, "gust"), ("S25", 0.3, "magic"), ("S25", 1.05, "pop"),
    ("S25", 2.0, "rip"), ("S25", 2.05, "whoosh_fast"), ("S26", 0.1, "gust"), ("S27", 0.1, "magic"), ("S27", 1.7, "bass"), ("S28", 0.05, "whoosh_fast"), ("S28", 0.3, "impact"), ("S28", 0.55, "sparkle"),
]
