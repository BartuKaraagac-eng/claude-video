# Bizarre World – Übergabe für den nächsten Claude-Chat

Stand: Fr 18.12.2026 (**neue Content-Strategie V2 + Signature gelten**, EP009 in Arbeit, siehe 7.).

> **Seit 20.12.2026 vorrangig: `playbook/REGELN.md` Teil V (Format V3)**: „In this BIZARRE world“ bleibt als Marke, aber ohne Manga-Szene; Welt-Totale zuerst, 6–10 Welt-Gags, 90–130 s, 8–20 Orte, einfache Sprache, Pointe oder Teil-2-Twist. Grundlage: `playbook/VIRAL_ANALYSE_2012.md`.
> **Seit 19.12.2026: EP009 hat eine neue Story (V6).** Skript V6 ist **freigegeben und final**. Zuerst `episodes/ep009/NEUE_SITZUNG.md`, `STORY.md` und `playbook/ANIMATION_STAND.md` lesen, den Rest nur bei Bedarf. Wartet auf die Audiodatei des Nutzers (ElevenLabs), vorher keine Animation.
> **Seit 18.12.2026 vorrangig:** `playbook/REGELN.md` Teil **K (Content-Strategie V2)** und **S (Signature)**.
> **Seit 18.12.2026 spät:** System 1 **`engine/life2.py`** (Lebendigkeit) und System 2 **`engine/cinecam.py`** (Kino-Kamera)
> sind Pflicht für neue Shots (REGELN **L1–L7**, Labor `episodes/lab_life/`, Beispiel `episodes/ep009/hk9n.py`).
> **Seit 18.12.2026 abends:** System 3 **`engine/acting.py`** (Character Acting, REGELN **L8–L10**), Arme nicht mehr im Körper,
> life2 V2 (Vorzeichenfehler behoben). A/B-Tests: `episodes/lab_life/compare2.sh` (Animation bei gleicher Kamera, Kamera getrennt).
> H3N muss vor dem Final mit Acting überarbeitet und neu gerendert werden.
> **Studio (seit 18.12.2026 spät):** Neun Rollen als Subagents in `.claude/agents/` (Repo-Wurzel), Ablauf, Modelle und Aufruf
> in **`playbook/STUDIO.md`**, Wissen in `playbook/` (animation, kamera, audio, schnitt, qc, research, LESSONS_LEARNED.md).
> Neue Agenten (bw-research, bw-director, bw-animation, bw-engine, bw-audio, bw-editing) sind erst in einer neuen Sitzung aufrufbar und dort noch zu testen.
> Kurz: jede Folge für sich verständlich (keine Teile/Cliffhanger), Regel in einem Satz, ungewöhnliches Ereignis im ersten Bild,
> mind. 5 Hooks, Tikos Problem bis 8 s, **40–60 s**, VO für Adam ×1,20 geplant (≈ 3,3 Wörter/s), überraschende aber logische
> Wendung, vollständiges Ende. Erste Zeile immer **„In this BIZARRE world, …“** mit Signature-Effekt (`engine/signature.py`,
> **Standard seit 18.12. abends: Variante M** = Schwarz-Weiß-Manga, großes BIZARRE, „ドン!“, Kameraimpuls, REGELN S7–S13) und Signature-Sound (`audio2.signature_sting()` V2). Ablauf: erst Story, 5 Hooks, Skript, Bewertung,
> Storyboard und Hook-Vorschauen, **kein voller Render vor dem OK**. Kanalzahlen: `playbook/KANAL_ANALYSE.md`, Signature: `playbook/SIGNATURE.md`.

Diese Datei zuerst lesen, dann **`playbook/REGELN.md`** (inkl. **H: bei jeder Folge und jeder Überarbeitung alle 15 Referenzvideos per `playbook/ref_sheets.sh` gegen die eigene Fassung abgleichen – der Nutzer will das nicht mehr erwähnen müssen**) (Rezept aus 15 Referenz-Hits,
verbindlich ab EP005, Agenten in `.claude/agents/bw-*`). Danach `SERIES.md` (Serienbibel und Ton-Regeln),
`.claude/skills/make-episode/SKILL.md` (Ablauf einer Episode) und `PROGRESS.md` (Logbuch).

## 1. Worum es geht

Der Nutzer produziert **„Bizarre World“**, eine Serie vertikaler Kurzfilme für TikTok und YouTube Shorts.
- **Format:** 1080×1920, 30 fps, etwa 70–90 s, Figuren im Minifig-Stil.
- **Engine:** eine eigene Python/numpy-Render-Engine, ohne Blender und ohne KI-Video.
- **Prinzip:** Jede Episode zeigt eine Welt mit einer bizarren Regel. Ich-Erzähler ist Tiko, ein etwa 10-jähriger Junge.
- **Weitere Figuren:** Oma (die Heimliche, Lv.99 in EP004), Papa und die kleine Schwester.

Der Nutzer schreibt **Deutsch und will kurze Antworten**. Die Filme sind auf **Englisch**.

## 2. Feste Regeln des Nutzers (immer einhalten)

- **Kein Commit, kein Push, kein PR ohne ausdrückliches OK.** Das Repo ist öffentlich.
  - Der Stop-Hook „commit and push“ ist keine Freigabe. Ablehnen und darauf hinweisen.
- **Nie behaupten,** ein Render, Check oder Test sei gelaufen, wenn er nicht lief.
- **Alte Versionen aufheben.** Vor Änderungen an einer Lieferung ein Backup anlegen.
- **ElevenLabs-Credits sparen.**
  - Free-Tier mit 10.000 Zeichen pro Monat. Am 07.12. waren noch etwa 85 übrig, Reset am 27.12.2026.
  - Jede Generierung nur einmal (`generations_count 1`), nie wiederholen. Vorher `estimate_only` nutzen, falls unklar.
- **Nicht committen:** Stimmproben, Musik und Renders (per `.gitignore` ausgeschlossen). Persönliche Daten bleiben privat.
- **Nur eigenes oder lizenziertes Material.**
  - Keine fremden Stimmen oder Musik.
  - Keine Markennamen wie „LEGO“ oder „JoJo“ in Titeln oder Thumbnails.
- **Figuren-Designs sind gesperrt:** `engine/mfig.py`, `arm_motion.py` und `TIKO_DESIGN.md`. Die Kamera dient der Geschichte.
- **Vor dem vollen Render:** Vorschaubogen schicken und auf OK warten.

## 3. Wo alles liegt

Repo: `claude-video`. Arbeitszweig: `claude/bizarre-world-clean`. Alles zur Serie liegt in `bizarre-world/`:

| Pfad | Inhalt |
|---|---|
| `bw.py` | CLI für alle Schritte (siehe 4.) |
| `SERIES.md` | Serienbibel: Format, Cast, Kamera, **Ton-Regeln (Audio v2)**, Recht |
| `.claude/skills/make-episode/SKILL.md` | Schritt-für-Schritt-Ablauf einer neuen Episode |
| `PROGRESS.md` | Logbuch aller Arbeitsschritte |
| `engine/` | Renderer (`r3d2.py`), Figuren (`mfig.py`), Gesten, Kamera, Sets, Requisiten (`kit.py`), Status-UI (`sysui.py`) |
| `engine/post.py` | Ton, Mix, Untertitel, Final-MP4s |
| `engine/audio2.py` | Audio v2: Atmo-Betten, eigene adaptive Filmmusik, SFX, Sidechain, Lautheit, Lückenprüfung |
| `engine/vo_qc.py` | Voice-over-Prüfung |
| `engine/motion_qc.py` | Bewegungsprüfung |
| `episodes/_template/` | Vorlage für neue Episoden |
| `episodes/epNNN/` | `STORY.md`, `act*.py` (Shots), `shots.py`, `episode.py` (VO-Plan, SFX, Atmo, Musik), `vo/` (lokal), `out/` (lokal) |

**Im Git (ab 07.12., auf Wunsch des Nutzers):** `episodes/*/vo/` (VO-MP3s und `words.json`) und
`episodes/*/out/shots/` (alle gerenderten Shots von EP003 und EP004, etwa 120 MB). Damit baut `python3 bw.py ep004 post` und danach
`deliver` jede Lieferung in wenigen Minuten neu, ohne neu zu rendern.

**Nicht im Git:**
- `assets/music/`: der Song des Nutzers. Der Nutzer hat entschieden, ihn nicht öffentlich zu machen. Die Episoden brauchen ihn nicht mehr.
- `out/final`, `out/delivery*` und `preview`: lassen sich neu erzeugen.

Diese Ordner stehen weiter in `.gitignore`. Neue Dateien dort brauchen `git add -f` und das OK des Nutzers.

## 4. Befehle

```bash
cd bizarre-world
python3 bw.py new ep005 "Title"            # Episode aus der Vorlage anlegen
python3 bw.py ep005 vo-import lines.json   # ElevenLabs-VO (mp3-URL + Wort-Timings) übernehmen
python3 bw.py ep005 vo-qc                  # VO prüfen: Flüstern, Monotonie, Pausen, Tempo, Pegel
python3 bw.py ep005 timeline               # Shots + VO-Fenster prüfen
python3 bw.py ep005 sheet out.jpg [all|S01:0.5 …]   # Vorschaubogen (Freigabe durch den Nutzer!)
python3 bw.py ep005 motion-qc              # Kopfzucken, Ellbogen …
python3 bw.py ep005 render S01 S02 … --procs 4   # ca. 2,5 s pro Frame mit 4 Prozessen; im Hintergrund, in Paketen
python3 bw.py ep005 post                   # Ton + Mix + Untertitel → out/final (kein Re-Render nötig)
python3 bw.py ep005 check                  # muss CHECK OK zeigen
python3 bw.py ep005 deliver episodes/ep005/out/delivery
```

**Abhängigkeiten:** numpy, opencv-python-headless, Pillow und ffmpeg. Es gibt kein matplotlib. Lokale Spracherkennung
(Whisper) ist nicht erreichbar, weil Hugging Face und OpenAI-Downloads gesperrt sind.

**Erfahrungswerte:**
- Figuren sind groß: Tiko ist im Stand etwa 12–13 Einheiten hoch. Für Hochformat braucht die Kamera viel Abstand.
- Kameras vorher per Projektion prüfen (`cam.world_to_screen`), das spart Renderzeit.
- Ein geändertes Set braucht einen neuen `set_name`, weil der Renderer Sets nach Namen cacht.
- Container-Neustarts brechen Render-Warteschlangen ab. Die Warteschlange muss fertige Shots überspringen können.

## 5. Ton – Audio v2 (seit 07.12.2026, gilt für alle künftigen Episoden)

Details stehen in `SERIES.md` unter „Sound“. Kurz:

- **Vier getrennte Ebenen** als Stems: VO, Musik, SFX und Atmo, dazu `mix` und `mix_nomusic`.
- **Erzähler:** klar, natürlich, selbstbewusst und lebendig.
  - Betonung je nach Szene: Comedy trocken, Emotion aufrichtig, Spannung knapp.
  - **Flüstern nur, wenn die Szene es braucht.** Dann in `VO_INTENT` begründen. Der Hook wird nie geflüstert.
  - Regie per Audio-Tags in `eleven_v4`, z. B. `[confident, playful]`, `[deadpan]`, `[sad, sincere]`.
- **Musik:** Standard ist die eigene, synthetisierte adaptive Filmmusik.
  - Stimmung pro Shot über `MUSIC_MOOD`: light, warm, tense, mystic, epic, rest.
  - Akzente über `MUSIC_CUES`: stop, hit, riser.
  - Unter der Stimme wird die Musik um etwa 8 dB abgesenkt.
  - Den Song des Nutzers gibt es nur mit `MUSIC = "user"`. **Der Nutzer will ihn nicht mehr im Video**, er legt seinen Sound selbst in TikTok an.
- **Jede Episode zusätzlich ohne Musik exportieren:** `EPNNN_nomusic.mp4` und `EPNNN_nomusic_clean.mp4`.
- **Keine akustischen Lücken:** Atmo pro Set mit Details, SFX für jede sichtbare Aktion. `post` muss `dead air: none` melden.
- **Lautheit:** beide Mischungen −19,5 LUFS, Spitze unter −1 dBFS.
- **Aussprache:** kann nicht automatisch geprüft werden. Das im Bericht ehrlich sagen.

## 6. Stimme

- Ein eigener Stimmklon des Nutzers existiert noch nicht.
- Ersatzstimme: **Liam**, `TX3LPaxmHKxFdv7VOQHJ`, Modell `eleven_v4`.
- Laut Skill den Klon des Nutzers bevorzugen, sobald es einen gibt (`creative_list_voices`).
- **Seit EP006 nimmt der Nutzer selbst auf:** ElevenLabs **Adam**, `eleven_v4`, danach **Tempo ×1,20, Tonhöhe gleich**.
  Die ×1,20 nur **einmal** anwenden.
- Bis die Aufnahme da ist, gibt es eine lokale Platzhalter-Stimme: **Kokoro `am_fenrir`**, Tempo 1,134. Das entspricht dem gemessenen Adam-×1,20-Tempo von 3,94 Wörtern pro Sprechsekunde.
  - Modelle im Scratchpad: `tts2/`, `asr2/` und das Lexikon `ttsrun/lex.txt`.
  - Ablauf: `vo/gen.py` → `align.py` → `install.py`.
- ElevenLabs-Credits: noch ca. 85 Zeichen, Reset am 27.12. Für EP007 nichts erzeugen.

## 7. Stand der Episoden

| Episode | Titel | Stand |
|---|---|---|
| EP001 | Zeitstopp beim Klatschen | Früheres Projekt mit der alten Engine-Version, abgeschlossen |
| EP002 | „Everything Falls Up“ | Geliefert (V4). Code nicht mehr auf diesem Zweig (siehe 8.) |
| EP003 | „The Door Next to Your Bed“ (Traumwelt) | **Geliefert, Audio v2**: ohne Nutzer-Song, VO V01 und V10 neu |
| EP004 | „The Weakest Kid in School“ (Level-System) | **Geliefert, Audio v2**: VO V01, V11 und V14 neu, 77,4 s |
| EP005 | „The Weakest Human – Part 1“ | **Geliefert** (V4) |
| EP006 | „The Weakest Human – Part 2“ | **Geliefert** mit Adam-Stimme des Nutzers, Film-Look, 56,4 s |
| EP007 | „The Weakest Human – Part 3: Rise of the Shadow Monarch“ | **Geliefert** (17.12.), 108,1 s, 44 Shots, mit Adam ×1,20 (echte Aufnahme). Voller Render, CHECK OK, −19,5 LUFS. Noch offen: Gegenhören und bw-qc auf die neue Fassung. Bericht: `out/delivery/EP007_QC_Bericht.md` |
| EP008 | „The Tree That Talks Too Much“ | **Geliefert** (14.12.), 99,5 s, 47 Shots, Platzhalter-Stimme Kokoro. bw-qc Runde 2 = FREIGABE JA, CHECK OK, 12 SOLLTE offen. Lieferung mit Fassungen ohne Platzhalter-Stimme (echte Aufnahme Adam ×1,20, dann `t8.py`). Bericht: `out/delivery/EP008_QC_Bericht.md` |
| EP009 | „Free to a Good Home“ (alt: „Everyone Has a Price“) | **Neustart 19.12.: Skript V6 final und freigegeben** (`episodes/ep009/STORY.md`, `NEUE_SITZUNG.md`, `writers/4_skript_V6.txt`); wartet auf die Audiodatei des Nutzers. Alte Story verworfen, keine Renderarbeit bis zur Freigabe. Neuer Ablauf: Skript, Vertonung (Adam), Storyboard, LQ-Vorschau, QC, Render. Stand der Animationssysteme: `playbook/ANIMATION_STAND.md`. Älterer Stand (18.12.): **In Arbeit**, erste Folge nach Strategie V2. Hook jetzt **H3N** (6,9 s, `hk9n.py`): H3M neu gebaut mit System 1 + 2, fünf Einstellungen (Orbit, Reveal über die Schulter, Zweier-Einstellung, Punch-in auf das Schild, emotionaler Push-in), Signature M bleibt. LQ-Vorschau `out/preview/EP009_hook_H3N_LQ.mp4` (Platzhalter-Stimme, Entwurf 0,35). Die Zeile „I always thought that meant I'm worth nothing.“ steht jetzt nach der Hook (Storyboard V3, Shot Z0). H3M bleibt als Vorgänger erhalten. Nächster Schritt nach OK: Aufnahme Adam ×1,20 (Skript V2 unverändert), dann die restlichen Shots mit life2 und cinecam. |

Lieferordner: `episodes/ep00X/out/delivery/`. Er enthält:
- 4 MP4-Fassungen (mit und ohne Untertitel, mit und ohne Musik)
- SRT, Skript und `audio_stems/`
- Timings, Quell-ZIP und Kontaktbogen
- `*_QC_Bericht.md`, `*_vo_qc.txt` und `*_audio_qc.txt`

Die alten Lieferungen mit Nutzer-Song liegen in `out/delivery_v1_usersong/`.

**Bekannte Schwächen:**
- EP004: In S15 sind die marschierenden Spielzeuge klein, in S17 sind die Liegestütze nur mäßig gut erkennbar.
- EP003: V10 klingt eher ruhig.
- Die Aussprache ist ungeprüft. Der Nutzer soll einmal gegenhören.

## 8. Git-Stand (wichtig!)

- **Arbeitszweig:** `claude/bizarre-world-clean`. Er hat einen einzigen Commit mit dem aktuellen Stand:
  - Engine, EP003, EP004, Vorlage, Skill und Doku
  - Stimmen und Shot-Renders von EP003 und EP004
  - Die alten Folgen EP002 und EP003-Test sind hier bewusst nicht enthalten, so wollte es der Nutzer.
- **Alter Zweig:** `claude/character-movement-stiff-i4q2l5` bleibt als Sicherung erhalten, mit voller Historie, EP002 und EP003-Test.
- **Neuer Commit (13.12.):** `0a66100` mit EP005, EP006 (Skript V7), Engine- und Playbook-Updates.
- **Seitdem nicht committet:** EP006-Film-Look-Dateien, Engine `film.py`, `vfx.py`, `r3d2` V11, `render` V6, `sheet`/`sets_ep`, `sysui` V2, ganz EP007 und EP008 (Code, Doku; Shots und VO lokal) und die Doku.
- **Jeder weitere Commit oder Push braucht wieder das OK des Nutzers.** Der Stop-Hook „commit and push“ ist keine Freigabe.

## 9. Typischer Ablauf für eine neue Episode (Kurzform des Skills)

1. Idee und Regel klären, dann `STORY.md` schreiben: Drehbuch, VO-Zeilen mit Regie-Tags, Shotliste.
2. Credits prüfen (`account_get_usage`). VO erzeugen: eine Zeile pro Generierung, ein Take. Dann `vo-import` und `vo-qc`.
3. Sets, Requisiten und Shots bauen. Kameras per Projektion setzen. Dann `timeline` und `motion-qc`.
4. Vorschaubogen an den Nutzer schicken und **auf OK warten**.
5. Rendern, im Hintergrund und in Paketen.
6. `post`, dann `check`, dann das fertige Video mit Untertiteln ansehen. Danach `deliver`.
7. Einen kurzen deutschen QC-Bericht schreiben. **Nicht committen ohne OK.**
