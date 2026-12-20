# Playbook – Rezept für Bizarre-World-Folgen

Entstanden am 07.12.2026 aus 15 erfolgreichen „In this town“-Videos und dem Vergleich mit den eigenen Folgen EP003/EP004.

| Ordner / Datei | Inhalt | Agent (nur dieser schreibt dort mit) |
|---|---|---|
| `REGELN.md` | Checkliste: **vor** jeder Folge lesen, **am Ende** abhaken | alle lesen, `bw-pruefer` prüft |
| `ideen/IDEEN.md` | Regel-Test, Ideen-Familien, Ideenbank | `bw-ideen` |
| `hook/HOOK.md` | Rezept für die ersten 10 s | `bw-hook` |
| `erzaehltext/ERZAEHLTEXT.md` | Tempo, Stil, Bausteine, ElevenLabs-Regie | `bw-erzaehltext` |
| `storytelling/STORYTELLING.md` | 10 Beats, Wendungen, Ende-Typen | `bw-story` |
| `bild/BILD.md` | Shot für Shot: Schnittrhythmus, Bebilderung, Licht | Hauptsession (Shots) |
| `figuren/FIGUREN.md` | wiederkehrende Rollen und Archetypen, unser Cast | `bw-story` und Hauptsession |
| `referenzen/ANALYSE.md` | Messwerte und Kurzanalyse R01–R15 | nur bei neuer Analyse |
| `referenzen/transkripte/` | volle Transkripte und Hook-Bogen (nur lokal, nicht im Git) | – |
| `check_script.py` | automatische Prüfung von Skript oder fertiger VO | – |

## Ablauf einer Folge mit Agenten (in `.claude/agents/`)

1. **`bw-ideen`** → `episodes/epNNN/writers/1_idee.md` (5 Regeln, eine Empfehlung). Der Nutzer wählt.
2. **`bw-story`** → `writers/2_story.md` (Beats, Saaten, Wendung, Ende).
3. **`bw-hook`** → `writers/3_hook.md` (Zeilen 1–3 plus Bild der ersten 3 Shots).
4. **`bw-erzaehltext`** → `writers/4_skript.txt` (VO-Zeilen mit Tags). Ruft `check_script.py` auf.
5. **`bw-pruefer`** → `writers/5_pruefung.md` (REGELN A–D, ✔/✘). Bei ✘ geht es an den zuständigen Agenten zurück.
6. Hauptsession: STORY.md, VO, Shots, Vorschaubogen, Render, Post (Skill `make-episode`). Danach prüft **`bw-pruefer`** E–F.

Neue Erkenntnisse (z. B. Aufrufzahlen eigener Folgen) kommen in `referenzen/ANALYSE.md` und als Regel in `REGELN.md`.
