# Bizarre World – Studio-Organisation (seit 18.12.2026)

Der Nutzer ist **Creative Director** und gibt endgültig frei. Die Hauptsession ist **Executive Producer**: Sie koordiniert,
entscheidet, baut zusammen und ruft die Agenten auf. Die Agenten sind echte Claude-Code-Subagents in `.claude/agents/`
(Repo-Wurzel). Jeder hat ein eigenes Kontextfenster und eigene Werkzeuge und lädt nur sein Wissen.

## Rollen

| Nr. | Rolle | Agent(en) | Modell | Schreibt nur | Wissen |
|---|---|---|---|---|---|
| 01 | Research & Analytics | `bw-research` | sonnet | `playbook/research/*.md` | KANAL_ANALYSE, referenzen/ANALYSE, LESSONS_LEARNED |
| 02 | Creative & Hook | `bw-ideen`, `bw-hook` | opus | `writers/1_idee.md`, `3_hook.md` | REGELN K/S/A/B, ideen/IDEEN, hook/HOOK, SIGNATURE |
| 03 | Storytelling | `bw-story`, `bw-erzaehltext` | opus | `writers/2_story.md`, `4_skript.txt`, `4_vo_zeilen.md` | REGELN K/C/D/I, storytelling/, erzaehltext/ |
| 04 | Cinematic Director | `bw-director` | sonnet | `writers/7_shotplan.md` | kamera/KAMERA, REGELN L5–L7/E, bild/BILD |
| 05 | Character Acting & Animation | `bw-animation` | opus | acting/life2-Blöcke der Shots, `acting.py` (MOVES/PROFILE), `episodes/lab_life/` | animation/ANIMATION, REGELN L, LESSONS_LEARNED |
| 06 | Engine & Performance | `bw-engine` | sonnet | `engine/`, `bw.py` (nur bei konkretem Fehler) | ENGINE_CHANGELOG, RENDER_BENCHMARKS |
| 07 | Voice & Sound | `bw-audio` | sonnet | Ton-Teile von `episode.py` | audio/AUDIO, SERIES „Sound“, REGELN I/J |
| 08 | Editing & Retention | `bw-editing` | sonnet | `writers/8_schnitt.md` | schnitt/SCHNITT, REGELN K8–K12 |
| 09 | Independent Quality Control | `bw-qc` (Urteil), `bw-pruefer` (Regel-Checks) | opus / sonnet | `writers/6_qc.md`, `writers/5_pruefung.md`, `qc/reports/` | qc/QC, REGELN, LESSONS_LEARNED |

- Kein Agent gibt seine eigene Arbeit frei. Das Urteil spricht nur `bw-qc`, das letzte Wort hat der Nutzer.
- `bw-qc` ändert keine Produktionsdateien. Das ist eine Vereinbarung im Agent-Text. Technisch kann ein Agent mit Bash
  trotzdem schreiben, deshalb prüft die Hauptsession nach jedem QC-Lauf mit `git status`, dass nur der Bericht neu ist.
- Gesperrt für alle: `engine/mfig.py`, `engine/arm_motion.py`, `TIKO_DESIGN.md`. Commit, Push und PR nur mit OK des Nutzers.
  ElevenLabs-Generierungen gibt es nur auf ausdrücklichen Wunsch.

## Ablauf einer Folge

| Phase | Wer | Ergebnis | Tor |
|---|---|---|---|
| 1 Recherche + Idee | bw-research → bw-ideen | 1_idee.md | – |
| 2 Hooks | bw-hook | 3_hook.md (≥ 5 Hooks) | – |
| 3 Drehbuch | bw-story → bw-erzaehltext | 2_story.md, 4_skript.txt | – |
| 4 Kreativ-QC | bw-pruefer, dann bw-qc | 5_pruefung.md, 6_qc.md | PASS, dann **OK des Nutzers** zum Skript |
| 5 Storyboard + Shotplan | bw-director | STORYBOARD.md, 7_shotplan.md | – |
| 6 Animation + Ton | Hauptsession baut Shots, bw-animation spielt, bw-audio | Shots, episode.py | – |
| 7 Schnitt + LQ-Vorschau | bw-editing, Hauptsession rendert `--draft 0.35` | 8_schnitt.md, Vorschau | – |
| 8 Technik- + Kreativ-QC | bw-qc | 6_qc.md | PASS, dann **OK des Nutzers** zum Render |
| 9 Korrektur | zuständiger Agent laut Mängelliste | – | höchstens 2 Runden, dann Restliste an den Nutzer |
| 10 Finaler Render | Hauptsession | `render`, `post`, `check`, `deliver` | CHECK OK |

`bw-engine` kommt nur dazu, wenn ein konkreter technischer Fehler auftritt.

## Gleichzeitigkeit und Dateien

- Höchstens **drei Agenten gleichzeitig**, und nur ohne offene Abhängigkeit. Erlaubt sind zum Beispiel bw-research und bw-ideen
  für verschiedene Folgen, oder bw-audio und bw-editing an derselben Vorschau, weil sie in verschiedene Dateien schreiben.
- Zwei Agenten schreiben nie in dieselbe Datei. Code-Änderungen (bw-animation, bw-engine) laufen nacheinander. Bei echter
  Parallelarbeit am Code bekommt jeder Agent einen eigenen Git-Worktree (`isolation: worktree` beim Aufruf), und die
  Hauptsession führt zusammen.
- Renders laufen in der Hauptsession im Hintergrund, nicht in Agenten. Das spart Kontext und vermeidet doppelte Renders.

## Modelle und Tokens

- **haiku:** Dateisuche, einfache Prüfungen, Zusammenfassungen. Wird beim Aufruf per `model: haiku` gewählt.
- **sonnet:** Recherche, Kamera, Ton, Schnitt, Engine, Regelprüfung.
- **opus:** Ideen, Hooks, Story, Erzähltext, Animation, unabhängige QC.
- Höheren Aufwand (`effort`) nur, wenn der Nutzer ihn ausdrücklich verlangt.
- Nur die Agenten aufrufen, die die Aufgabe braucht. Ergebnisse stehen in Dateien, damit neue Sitzungen dort weitermachen und
  nicht neu recherchieren.
- Neun Agenten kosten zusammen mehr Tokens als eine Sitzung. Der Gewinn liegt in getrennten Entscheidungen und einer
  unabhängigen Prüfung, nicht in gesparten Tokens.

## Aufruf

- **Einzeln:** Der Nutzer schreibt in der Sitzung zum Beispiel „Lass bw-qc den A/B-Test in episodes/lab_life prüfen“. Die
  Hauptsession ruft dann den Agenten mit klarer Aufgabe, Dateipfaden und dem erwarteten Ergebnis auf.
- **Neue Folge:** „Neue Folge: <Grundidee>“. Die Hauptsession geht die Phasen oben durch und hält an jedem Tor an.
- Neue Agent-Dateien lädt Claude Code beim Start einer Sitzung. Nach Änderungen an `.claude/agents/` eine neue Sitzung beginnen.
