# Engine-Änderungsprotokoll

Neueste Einträge oben. Gesperrt bleiben `engine/mfig.py`, `engine/arm_motion.py` und `TIKO_DESIGN.md`: Figuren-Designs werden nicht verändert.
Backups des Engine-Stands vor EP007 liegen in `episodes/ep007/out/engine_backup_ep006/` (lokal, nicht im Git).

## EP008 (Dezember 2026)

### r3d2.py – Textur-Index-Fix
- Bei `v = 0` lag der Zeilenindex einer Textur bei `th` (eins zu hoch) und der Render brach mit IndexError ab. Zeilen- und Spaltenindex werden jetzt auf `th − 1` bzw. `tw − 1` begrenzt.
- Wirkt nur auf Pixel genau am Texturrand; alle anderen Pixel bleiben bitgenau gleich.
- Backup: `episodes/ep008/out/backup/r3d2_before_texfix.py` (lokal).

### r3d2.py – Tiefentest für Textur-Flächen
- Textur-Flächen (`sc.tex`) wurden bisher ohne Tiefentest zuletzt über alles gemalt. Folge: Uhrzeiger vor einem Zifferblatt verschwanden, und ein Schild hinter einer Figur lag sichtbar über ihr.
- Jetzt laufen sie pro Pixel durch denselben Tiefentest wie die Flächen, von hinten nach vorn, mit 0,04 Einheiten Toleranz, damit ein Aufdruck weiter über seiner Karte, Platte oder seinem Zifferblatt liegt.
- Bisher nutzte nur `episodes/ep006/kehr.py` Texturen. Ein Neu-Render dort ändert sich nur, wo etwas vor der Textur steht, also nur an Stellen, die vorher falsch waren.
- Backup: `episodes/ep008/out/backup/r3d2_before_texdepth.py` (lokal).

### Episodenmodule EP008 (keine Engine-Dateien)
- `episodes/ep008/w8.py`: Welt (Park mit Personen-Bäumen und Messingschildern, Ortsrand, Villa, Rathaus, Archiv, Küche), Textur-Helfer (Schilder, Notizen, Urkunde, Uhr), Torten, Blätterwirbel.
- `episodes/ep008/looks8.py`: Film-Looks je Set.

## EP007 (Dezember 2026)

### r3d2.py V11 – dynamische Punktlichter
- `Light.points = [(pos, rgb 0..1, intensity, range), …]`: Lambert plus Blinn-Phong mit Fresnel, quadratischer Abfall mit weichem Fenster bis `range`, leicht „gewrappt“ (weiche Strahler), mit AO gedämpft.
- Keine Schattenkarte pro Punktlicht (Kosten); harte Schatten kommen weiter vom Hauptlicht.
- Leere Liste = altes Verhalten, bitgenau. Alte Folgen rendern also unverändert.
- Genutzt für: Portal-Licht über dem Platz, violette Straßenlaternen, Energietanks und Bildschirmwand im Tresor, Bildschirmlicht im Kontrollraum, das Quest-Fenster im Zimmer, den Schockring in M07.
- Helfer in der Folge: `w7.with_points(base_light, pts)` (kopiert ein Licht und hängt Punktlichter an; Lichter mit Intensität ≈ 0 fallen weg).

### render.py V6 – Render in Chunks, wiederaufnehmbar
- Ein Shot wird in kleine Chunks zu `BW_CHUNK` Bildern (Standard 6) geteilt. Alle Chunks laufen in einem gemeinsamen Prozess-Pool, das verteilt die Last besser als ein langer Block pro Prozess.
- Fertige Chunks bleiben in `out/tmp/<ID>/` (Entwurf: `out/tmp/draft_<ID>/`), bis der Shot zusammengefügt ist. Ein Chunk auf der Platte ist immer vollständig (`.part.mp4` wird erst nach der Bildzählung umbenannt).
- **Wiederaufnahme:** Bricht ein Render ab (Container-Neustart, Kill), startet man denselben Befehl einfach neu. Chunks mit derselben Code-Signatur werden übernommen.
- **Signatur:** SHA-1 über Shot-ID, Bildzahl, Draft-Faktor, `BW_FILM`, `BW_SSAA` und alle `.py`-Dateien der Folge, der Engine und der eingebundenen Folgen-Ordner. Ändert sich der Code, werden alte Chunks verworfen, nie gemischt.
- Das Zusammenfügen ist atomar wie in V5: `out/shots/<ID>.mp4` ist entweder der alte oder der vollständige neue Shot.

### film.py – Film-Look als Engine-Modul
- Aus EP006 `film6.py` verallgemeinert: Voreinstellungen pro Set in `LOOK`, Überschreiben pro Shot über das Klassen-Attribut `film = {...}` oder `film_at(t)`.
- Lichtstrahlen können von einem Punktlicht kommen (`ray_point`: Index in `Light.points`), nicht nur vom Hauptlicht.
- Inhalt: Luftperspektive (Tiefennebel), Lichtstrahlen, Halation, Tiefenschärfe auf Tiko, Farbkorrektur (Lift/Gain, Split-Toning, S-Kurve), leichte Randfarbsäume, deterministisches Korn.
- Läuft auf dem rohen Render, vor den UI-Overlays (Abzeichen, Fenster, Untertitel bleiben scharf). `BW_FILM=0` schaltet ihn für Vergleiche ab.
- `film.install(shots, exclude=…)`: Erinnerungs-Einschübe (fertiges Material aus Part 1/2) werden ausgenommen. Versteckte Unter-Shots (z. B. EP007 H01b) bekommen den Look über die Modul-Liste `HIDDEN`.

- **V2 (14.12., Fehlerbehebung aus dem EP007-Entwurf):** Die Schärfe-Ebene richtet sich nur noch nach Figuren, die **im Bild** sind
  (Kopf, Brust oder Füße auf dem Schirm). Vorher zog ein Tiko hinter der Kamera die Schärfe auf 2 Einheiten, der Bürgermeister vor
  der Linse war unscharf (O01, O02, X04). Neu: Look-Schlüssel `focus` (z. B. `film = dict(focus="mayor")`) für Über-die-Schulter-
  Shots. Gemessen wird am Kopf statt an den Füßen, Gesichter in Großaufnahmen sind damit schärfer.

### vfx.py V1 – deterministische, tiefengetestete Effekte
- Jede Funktion ist rein in (Bild, Kamera, t, Parameter): gleiche Eingabe gibt gleiche Pixel. Deshalb funktionieren paralleler Render und Wiederaufnahme.
- Welt-Effekte werden mit der Shot-Kamera projiziert und gegen den Tiefenpuffer verdeckt (`r3d2.render.keep_depth`): ein Gebäude vor dem Portal verdeckt es, Staub hinter einer Figur verschwindet hinter ihr.
- Bestandteile:
  - `particles()`: analytische Partikelsysteme (Lebenszyklus, Geschwindigkeit, Wirbel um eine Achse, Turbulenz, Auftrieb, Größe und Alpha über die Lebenszeit, Farbrampe, Bewegungsunschärfe), additiv oder dunkel (Rauch).
  - Emitter: `emit_sphere`, `emit_disk`, `emit_box`, `emit_points`.
  - `portal()`: Wirbel auf einer 3D-Ebene, drei Ebenen in verschiedenen Tiefen (Parallaxe), dunkle Leere mit Blick in die Schattenwelt, heißer Rand. `arcs()`: kriechende Blitzbögen.
  - `aura()`: dunkle Schattenflammen und violetter Rand um eine Figurenmaske (`r3d2.render.mask_owners`).
  - `glow()`, `eyes()` (tiefengetestet), `ring()` (Schockwelle), `chroma_glitch()`, `tint_mask()`, `mask()`, `scene_depth()`.
- **Bekannte Grenze:** `portal()` überspringt eine Ebene, wenn eine Ecke hinter der Kamera liegt. Sehr nahe Kameras unter dem Portal sehen dann nur die übrigen Ebenen.
- **V1.1 (14.12., Fehlerbehebung aus dem EP007-Entwurf):** Neu `in_front(m, H, W, margin=1.0)`: Maske aller Pixel, die näher an der
  Kamera liegen als die Figur in `m` (Median-Tiefe minus Abstand). `aura(..., occ=)` nimmt diese Maske und malt Flammen und Leuchten
  dort nicht. Vorher lag Tikos Aura über dem Bürgermeister, der vor ihm stand (M06).
- `episodes/ep007/e7c.py`: `crowd(..., cam=, keep=)` lässt Wesen weg, die die Sichtlinie zu Tiko oder zu extra Punkten (`keep`,
  z. B. Gesicht des Bürgermeisters) schneiden – auch während sie gleiten. `cam` darf eine Liste sein (`Sq.cams()`: Anfang, Mitte, Ende).

### sysui.py V2 (14.12.)
- `window()`: Eine Zeile, die breiter als das Fenster ist, wird schrittweise kleiner gesetzt (×0,94, bis sie passt, mindestens 10 px).
  Anlass: „DISCOVER THE TRUTH: DONE“ in EP007 D02 lief über den Rand (bw-qc Runde 1). Fenster mit kurzen Zeilen bleiben unverändert.
  Sicherung: `episodes/ep007/out/engine_backups/sysui_v1.py.txt`.

### sheet.py, sets_ep.py
- `sheet.py`: `BW_CELL` (Zellenbreite) und `BW_PER_ROW` (Zellen pro Zeile) für Prüfbögen.
- `sets_ep.py`: Glyphen W und V für die Pixel-Schrift (Schild „TOWN HALL“).

### Folgen-Ebene (nicht Engine, aber wiederverwendbar)
- `episodes/ep007/w7.py`:
  - `shade(..., bow=)`: Schattenwesen verbeugen sich. Der Oberkörper kippt um die Hüfte, die Beine bleiben stehen, alle Wesen aus EP006 sind möglich.
  - `Square`: Platz bei Nacht mit Portal, violetten Laternen, `more()`-Hook für Requisiten. Neu (14.12.): `portal_glow(t)` trennt das
    Portal-Licht vom sichtbaren Portal (Szene 7: Portal noch offen, beleuchtet den Platz aber kaum noch).
  - `file_window`: Zeilen passen sich der Fensterbreite an (14.12.).
  - `Vault`: Tresorraum mit Tanks, Bildschirmwand und Steintafel.
  - `file_window`: Akten-Fenster, in dem sich ein Foto in einen Schatten auflöst.
  - `portrait()`: Figuren-Porträts aus dem eigenen Renderer.
- `episodes/ep007/e7c.py`: exakter Sichtlinien-Test für Massenszenen (`in_view`). Er arbeitet mit Bounding-Boxen der gebauten Körper, auch Flügel und Hörner. Wesen, die eine Sichtlinie zu Tiko oder zum Kameraziel schneiden, werden für den ganzen Shot weggelassen, damit nichts aufpoppt.
- `episodes/ep007/snd7.py`: eigene Geräusche (Bildschirme aus, Tanks bersten, Portal, Level-Ticks, Verwandlung, Schockring, Jubel) und Atmo-Betten (`vault`, `night_sq`), alles synthetisiert.
- `episodes/ep007/t7.py`: Schnitt aus den Wortzeiten der Stimme. Kommt die echte Aufnahme, rechnen sich alle Shot-Längen und Anker neu.

## EP006 und früher
Siehe `PROGRESS.md`. Die wichtigsten Stände:
- `r3d2` bis V10 (AO, weiche Schatten, Materialien)
- `render.py` V5.2 (atomares Zusammenfügen, BrokenProcessPool statt Hängen)
- Audio v2 (`audio2.py`)
- `motion_qc` und `vo_qc`

## 18.12.2026 – System 1 `life2.py` (Continuous Life) und System 2 `cinecam.py` (Kino-Kamera)
- **`engine/life2.py` V1:** eine additive Schicht, die zuschaltbar ist (`life2 = dict(...)` an der Shot-Klasse, `life2.install(SHOTS)`). Sie enthält:
  - Atmung mit eigener Rate und Phase je Figur (goldener Schnitt)
  - Gewichtsverlagerung: `pelvis_x` über festen Füßen, Becken-Höhe per IK neu berechnet
  - Torso- und Schulterdrift, asymmetrische Handbewegungen
  - unregelmäßiges Blinzeln (Gamma-Intervalle, 15 % Doppelblinzeln, Blinzeln bei Reaktionen). Es ersetzt den periodischen Engine-Blinzler über ein neutrales `face_acting`. Mund und Brauen bleiben dabei identisch, `mfig.py` ist unverändert.
  - Blickziele (Figur, Punkt oder Funktion): Die Augen führen, der Kopf folgt zu 72 % und ist auf ±55° begrenzt.
  - Mikro-Sakkaden
  - Reaktionen (startle, notice, flinch, laugh, slump, lift) mit eigener Reaktionszeit je Figur
  - Körpersprache je Figur (`NAMED`, z. B. „bill“: breit, Brust raus, Kinn hoch)
  - eine Bewegungsuntergrenze: Kopf-Ellipse 1,2° × 0,8° bei 0,3 Hz
  - Prüfungen: `freeze_report` (5-Frame-Regel) und `sync_report`

  Schutz: `_gait`, `hold_*`/`lock_*` und `still` bleiben unangetastet.
- **`engine/cinecam.py` V1:** Kamera aus Segmenten. Modi:
  - ESTABLISHING, SLOW_ORBIT, MICRO_DRIFT, DYNAMIC_TRACKING (zustandslos gedämpft, mit Vorlauf)
  - EMOTIONAL_PUSH_IN, EMOTIONAL_LOCK
  - COMEDIC_PUNCH_IN (Objektiv-Snap mit Überschwinger, Ziel schwenkt zum Gag)
  - DRAMATIC_REVEAL (Bogen in die Endeinstellung, Zielschwenk von der Vordergrundfigur)
  - STATIC

  Weitere Teile:
  - Drehraten je Modus begrenzt; der Orbit beschleunigt und bremst weich
  - harte Schnitte oder weiche Blenden
  - `dist_for` (Bildanteil zu Abstand), Kollisionsboxen und Boden
  - `choose(beat)`
  - `qc`: Orbit um das Motiv, Schwenk, Objektiv, Jerk, Richtungsumkehr
- Neu im Labor: `episodes/lab_life/` (5 Szenen, alt und neu). Erster Einsatz in der Produktion: EP009 `hk9n.py` (H3N).
- Nachträge V1.1 aus dem Labor (am selben Abend):
  - Kopfanteil des Blicks von 0,72 auf 0,55 gesenkt, die Augen übernehmen den Rest.
  - **Cheat zur Kamera:** Ein Blickziel dreht das Gesicht höchstens 55° von der Kamera weg (`CHEAT`, pro Shot `cheat_deg` / `cheat=False`).
  - Neigungs-Grenze beim Blick nach unten: +7°.
  - slump schwächer (pull 3,5): Das Gesicht bleibt in der Nahaufnahme sichtbar.
  - `cinecam.qc`:
    - Der Orbit wird um das Motiv gemessen, ein Zielschwenk zählt als Pan.
    - Eine Richtungsumkehr zählt nur, wenn sie innerhalb von 0,5 s erfolgt.
    - Während einer Blende gilt das Band des vorigen Segments.

## 18.12.2026 abends – System 3: Character Acting (`engine/acting.py`) und life2 V2
- **Neu `acting.py`:**
  - Figurenprofile (Körpersprache).
  - Bewegungsbausteine mit Anticipation, Overshoot und Settle, abgespielt über eine monotone Hermite-Kurve (Slow-in/Slow-out).
  - Overlapping und Follow-through.
  - Gesichtsübergänge pro Merkmal (Brauen, Augen, Mund) mit Teilausdrücken.
  - Zuhörer-Generator.
  - Gewichtsverlagerung als Ereignis.
  - Intensitätsstufen.
  - Arm-Abstandsprüfung (`arm_clearance`).
  - QC: `clearance_report` und `hold_report`.
- **Fund:** Die Arme steckten in allen bisherigen Folgen 0,5–0,9 Einheiten im Oberkörper.
  - In der alten Engine lag die Abspreizung um 0–7°.
  - life2 V1 setzte sie zusätzlich auf etwa 0 zurück, wenn kein Wert vorhanden war.
- **life2 V2:**
  - Vorzeichen der Oberkörperneigung korrigiert (`body_lean` > 0 ist **hinten**). Vorher sackte „slump“ nach hinten weg, und der Milliardär lehnte nach vorn statt die Brust herauszustrecken.
  - Die Abspreizung startet am Figurenwert.
  - Neue Regler `drift` und `floor`. Mit Acting gibt es keine erzwungene Mindestbewegung mehr.
  - **Wirkung auf H3N:** Die bisherige Vorschau ist mit V1 gerendert. Ein neuer Render sieht anders aus: Bill lehnt jetzt zurück.
