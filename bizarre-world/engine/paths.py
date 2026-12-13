"""Where things live. The engine is shared; every episode is a folder episodes/<id>/ with its own shots, VO and output.

Set the episode with setup(<episode dir>) (bw.py does this) - render workers inherit it (fork + environment)."""
import os
import sys

ENGINE = os.path.dirname(os.path.abspath(__file__))
CHANNEL = os.path.dirname(ENGINE)
EPISODES = os.path.join(CHANNEL, "episodes")
ASSETS = os.path.join(CHANNEL, "assets")
MUSIC_DIR = os.path.join(ASSETS, "music")          # the channel's own music (local only, not in git)
FONT_DIR = os.path.join(ENGINE, "fonts")


def setup(ep_dir):
    ep_dir = os.path.abspath(ep_dir)
    os.environ["BW_EPISODE_DIR"] = ep_dir
    for p in (ENGINE, ep_dir):
        if p in sys.path:
            sys.path.remove(p)
    sys.path[:0] = [ep_dir, ENGINE]                 # the episode's shots/act modules win over the engine
    return ep_dir


def ep_dir():
    d = os.environ.get("BW_EPISODE_DIR")
    if not d:
        raise RuntimeError("no episode selected - run through bw.py (or call paths.setup(<episode dir>))")
    return d


def out_dir(*p):
    return os.path.join(ep_dir(), "out", *p)


def draft():
    """Draft factor from BW_DRAFT: a value strictly between 0 and 1, else 0 (= full render). Invalid text raises."""
    v = os.environ.get("BW_DRAFT", "").strip()
    if not v:
        return 0.0
    try:
        f = float(v)
    except ValueError:
        f = -1.0
    if not 0 < f < 1:
        raise ValueError(f"BW_DRAFT={v!r}: a draft factor must be between 0 and 1 (e.g. 0.5)")
    return f


def shots_dir(*p):
    """Rendered shots: out/shots (full resolution) or out/shots_draft (draft renders never overwrite the real shots)."""
    return out_dir("shots_draft" if draft() else "shots", *p)


def vo_dir():
    return os.path.join(ep_dir(), "vo")


def music_file():
    """The channel music bed: the first audio file in assets/music (sorted), or None (-> synthesized fallback theme)."""
    if not os.path.isdir(MUSIC_DIR):
        return None
    for f in sorted(os.listdir(MUSIC_DIR)):
        if f.lower().endswith((".wav", ".mp3", ".m4a", ".flac", ".aac", ".ogg")):
            return os.path.join(MUSIC_DIR, f)
    return None
