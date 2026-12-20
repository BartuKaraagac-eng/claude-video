# EP007 – „The Weakest Human – Part 3: Rise of the Shadow Monarch“ – Plan und Stand

Auftrag: der autonome Master-Prompt des Nutzers vom 13.12.2026. Der Nutzer hat ausdrücklich freigegeben, Part 3 vollständig zu programmieren, zu testen und final zu rendern.
**Nicht freigegeben:** Commit, Push und PR. Das braucht weiter ein ausdrückliches OK.

## Phasen

| Phase | Stand |
|---|---|
| 1 Story, Beats, Hook (`writers/2_story.md`, `3_hook.md`) | fertig |
| 2 Skript (`writers/4_skript.txt`, 346 Wörter, 40 VO-Stücke, check_script 0 FAIL) | fertig |
| 3 Platzhalter-VO (Kokoro lokal, `vo/V01–V40.mp3` und `words.json`) | fertig |
| 4 Timing aus der Stimme (`t7.py`: 95,3 s, 44 Shots) | fertig |
| 5 Engine: Punktlichter (r3d2 V11), Chunk-Render mit Wiederaufnahme (render.py V6), `film.py`, `vfx.py`, sheet-Optionen | gebaut; Chunk-Render im Entwurf im Einsatz (Abbruch + Neustart getestet: Chunk-Ordner `out/tmp/draft_<ID>/`) |
| 6 Sets: Tresorraum (`w7.Vault`), Rathausplatz bei Nacht mit Portal (`w7.Square`), Verbeugung (`w7.shade`) | fertig |
| 7 Shots: `e7a` (Hook, Zimmer, Platz), `e7b` (Tresor, Prophezeiung, Angebot, Entscheidung), `e7c` (Portal, Verwandlung, Finale) | alle 44 geschrieben, Prüfbögen c1–c3/r1 angesehen und korrigiert; motion-qc sauber bis auf die absichtlich starre Stein-Statue (Z05 noch nachprüfen) |
| 8 Ton (`episode.py`: vo_plan aus t7, 120+ SFX, Atmo `vault`/`night_sq`, Musik-Stimmungen; `snd7.py` eigene Geräusche) | geschrieben, `post` noch nicht gelaufen |
| 9 Entwurf, QC-Bogen, bw-qc (`writers/6_qc.md`), motion-qc, Logik-QC, Fixes | Entwurf läuft (`render <Liste> --draft 0.5 --procs 4`) |
| 10 Voller Render (in Chunks, wiederaufnehmbar), post, check, deliver, Berichte | offen |
| 11 Doku: EP007_STORYBOARD, EP007_QC_REPORT, ENGINE_CHANGELOG, RENDER_BENCHMARKS, HANDOFF, PROGRESS, SERIES, REGELN, AGENTS | offen |
| 12 EP008 erst nach vollständig geprüftem Part 3 | gesperrt |

## Stimme (wichtig für die spätere echte Aufnahme)

- Der Platzhalter ist Kokoro `am_fenrir` (SID 14), lokal, Apache-2.0. Erzeugt wird er mit `vo/gen.py`, dann `vo/align.py`, dann `vo/install.py`.
  - Tempo 1,134, Tonhöhe unverändert.
  - Das entspricht dem gemessenen Sprechtempo von Adam ×1,20 aus EP006 (3,94 W/s).
  - Kokoro spricht von sich aus schneller als Adam. Mit Tempo 1,20 käme es auf 4,17 W/s.
- **Die 1,20× gilt für die Aufnahme des Nutzers. Die fertige Aufnahme nicht noch einmal beschleunigen.**
- So wird die echte Aufnahme eingesetzt:
  1. Sie in 40 Stücke `V01–V40` schneiden (Skript `split_adam`-Muster) und Wortzeiten ausrichten.
  2. Als `vo/V*.mp3` und `vo/words.json` installieren.
  3. `t7.py` rechnet den Schnitt dann automatisch neu, weil alle Shot-Längen aus den Wortzeiten folgen.
- Die Kokoro-Modelle liegen im Scratchpad (`tts2/`, `asr2/`, `ttsrun/lex.txt`). Ein Neustart kann sie löschen. Die fertigen Platzhalter-Dateien liegen dauerhaft in `vo/`.

## Befehle

```bash
cd bizarre-world
python3 episodes/ep007/t7.py                          # Schnitt aus der Stimme (Shot-Starts, Längen, Abdeckung)
BW_DRAFT=0.5 python3 bw.py ep007 sheet out.jpg H01:1 V01:2   # Einzelbilder prüfen
python3 bw.py ep007 render --draft 0.5 --procs 4      # Entwurf aller Shots
python3 bw.py ep007 qc-sheet                           # QC-Bogen, danach bw-qc → writers/6_qc.md „FREIGABE: JA“
python3 bw.py ep007 render --procs 4                   # voller Render: Chunks, bricht er ab, einfach neu starten
python3 bw.py ep007 post && python3 bw.py ep007 check && python3 bw.py ep007 deliver episodes/ep007/out/delivery
```

## Nächster Schritt

EP007 ist **fertig und geliefert** (14.12.2026, `out/delivery/`, Befunde in `EP007_QC_REPORT.md`). Erledigt: Entwurf,
bw-qc Runde 1–3 (FREIGABE JA), voller Render (2 h 28 min), `post`, `check` = CHECK OK, fertiges Video als Bildfolge gesichtet,
Lieferung mit `extras7.py`, `EP007_vs_EP006.jpg`, Regel H am fertigen Video.

Offen, nur mit dem Nutzer:
1. **Echte Aufnahme** (Adam, `eleven_v4`, danach ×1,20 genau einmal, Tonhöhe gleich): als `vo/V01…V40.mp3` plus `vo/words.json`
   einsetzen, `t7.py` taktet die Schnitte selbst neu. Dann Entwurf, bw-qc, voller Render, post, check, deliver, extras7.
2. Gegenhören (Aussprache und Betonung sind nicht automatisch prüfbar).
3. Commit nur mit ausdrücklichem OK.

Danach laut Auftrag: **EP008** (mindestens 10 Welt-Ideen, die beste wählen, neue Geschichte mit Tiko ohne Level-System).

## Stand pro Shot

(wird beim Bauen gepflegt)
