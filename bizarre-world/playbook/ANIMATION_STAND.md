# Animations-Stand für neue Sitzungen (Stand 19.12.2026)

Damit eine neue Sitzung nicht alles neu lesen muss: Reihenfolge HANDOFF.md → diese Datei → `episodes/ep009/STORY.md`. Mehr nur bei Bedarf.

## Funktionierende Systeme (Pflicht für neue Shots, REGELN L1–L10)
- `engine/life2.py` V2: Lebendigkeit (Atmung, Gewicht, Blick, Mikrobewegung); Vorzeichenfehler behoben.
- `engine/cinecam.py`: Kino-Kamera, mit `compose()` und `figure_items()` für den Bildaufbau nach der ganzen Aktion.
- `engine/acting.py` VERSION 2: Absicht, Pose-to-Pose, Anticipation, Overlap, Gesichtsübergänge, Zuhörer, Gewicht, Comedy-Takes.
- `engine/signature.py` Variante M (REGELN S7–S13) und `audio2.signature_sting()` V2.
- Gesperrt: `engine/mfig.py`, `arm_motion.py`, `TIKO_DESIGN.md`. Arme nicht im Körper (L8–L10).
- Beispiele: `episodes/ep009/hk9r.py` (Hook H3R), `act9a/b/c.py` (31 Shots), `fullprev9.py` (Vollvorschau), Labor `episodes/lab_life/` (`compare2.sh`).
- Studio: neun Subagents `.claude/agents/bw-*.md`, Ablauf in `playbook/STUDIO.md`. Nur gezielt einsetzen, jeder Start kostet Kontext.

## Erkenntnisse aus den Tests und Nutzerrückmeldungen
- Nutzerurteil: sichtbare Verbesserung, aber oft noch mechanisches Acting. Entscheidung: **weniger Automatik, mehr individuelle Regie je Szene**.
- Emotion über Nahaufnahmen; Bildaufbau nach der ganzen Aktion, nicht nach der Startpose.
- H3R war die beste Hook (7/10). Keine weiteren isolierten Laborrunden; Verbesserungen direkt an der Folge anwenden.
- QC der alten Vollvorschau (50 s, 31 Shots): REJECT, 2 MUST (Sohlen flackern im Sitzen, kein Kopfschütteln bei „said no“),
  13 SHOULD. Diese Shots gehören zur alten Story und sind für V6 großteils hinfällig; die Fehlerarten gelten aber weiter.
- Berichte: `episodes/ep009/writers/5_acting_*.md`, `6_qc_full_v1/v2.md`, `7_shotplan.md`, `8_schnitt_EP009.md`.

## Rechen- und Arbeitskosten
- Entwurf: `python3 bw.py ep009 render <Shots> --procs 4 --draft 0.35`. Final etwa 2,5 s pro Frame mit 4 Prozessen, im Hintergrund in Paketen.
- Vorher Kameras per `cam.world_to_screen` prüfen. Geändertes Set braucht neuen `set_name`.
- Platzhalter-Stimme: Kokoro `am_fenrir`, Tempo 1,134 (nur für Timing, nicht für Humor). Echte Stimme: Adam, `eleven_v4`, dann ×1,20 einmal.
- ElevenLabs: Free-Tier, zuletzt bekannt ca. 85 Zeichen frei, Reset 27.12.2026, nichts erzeugen ohne OK.

## Wiederverwendung für V6 (vor dem Storyboard prüfen, nicht angenommen)
Neu nötig: Sister-Rucksack-Szene, Bills Einkäufe (Kaffee, Dino), Vulkan, Festhalte-Szene, Diner-Ende. Figuren, Sets (Villa), Signature und
Systeme bleiben. Die alten Park-/Bulldozer-/Montage-Shots sind für V6 meist nicht brauchbar.
