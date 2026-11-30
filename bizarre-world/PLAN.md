# „In this bizarre world“ – Neustart im Lego-Movie-Stil

Ziel: **1.000 Follower in 7 Tagen**. Ich gehe davon aus, dass mit „1.000“ Follower gemeint sind.
1.000 € in einer Woche sind mit einem neuen Account nicht realistisch: TikTok zahlt über das Creator-Rewards-Programm erst ab 10.000 Followern, YouTube erst ab 1.000 Abonnenten plus 10 Mio. Shorts-Aufrufen.

---

## 1. Wo du stehst: **ca. 25 %**

| Bereich | Gewicht | Stand | Begründung |
|---|---|---|---|
| Technik-Pipeline (Renderer, Rig, QC, Sound, Schnitt) | 15 % | **75 %** | Sehr solide: deterministisch, viele QC-Tools, Ton synchron. Fehlt: Shot-Vorlagen für schnelle Produktion. |
| Story / Format | 15 % | **55 %** | Die Prämisse (Oma stoppt die Zeit, Twist mit der Schwester, offene Frage am Ende) passt sehr gut. Ein Short reicht aber nicht als Serie. |
| Look „Lego Movie“ | 15 % | **25 %** | Sauberes CG-Plastik, wirkt eher wie ein Spiel als wie gefilmte Steine. Fehlt: Abnutzung, Makro-Optik, Effekte aus Steinen. |
| Animation / Bewegung | 10 % | **30 %** | Wird auf jedem Frame (Einsen) flüssig interpoliert, wirkt dadurch „Pixar-glatt“. Der Lego-Movie-Look braucht dagegen gestepptes Timing. |
| Kamera | 10 % | **30 %** | Viele frontale Nah- und Halbnahaufnahmen auf Augenhöhe, fast keine Bewegung. Kaum Untersicht, POV oder Draufsicht. |
| Mimik | 10 % | **35 % → 60 %** | Vorher sechs eher neutrale Gesichter. Mit dem neuen Modul gibt es 30 Ausdrücke, siehe unten. |
| Voice-over | 10 % | **0 %** | `vo/` ist leer. Ohne Stimme funktioniert das Storytime-Format nicht. |
| Account / Veröffentlichung | 15 % | **0 %** | Noch nichts gepostet, kein Posting-Rhythmus. |

Gewichteter Gesamtstand: **≈ 25 %**. Die Technik ist dein stärkster Teil. Die Follower kommen aber über Rhythmus, Hook und Wiedererkennung, und dort stehst du bei null.

---

## 2. Was die zwei Referenzvideos richtig machen (gemessen)

| | Video A (Briefträger) | Video B (Eiswagen) |
|---|---|---|
| Länge | 75 s | 152 s |
| Schnitte | 42 → **Ø 1,8 s pro Einstellung** | 63 → **Ø 2,4 s** |
| Untertitel | Ein Wort pro Einblendung, gelb mit schwarzem Rand, Bildmitte | gleich |
| Erzählform | Ich-Erzähler, Alltag mit einer seltsamen Regel | Mystery mit Twist und offener Frage („who's going to free me?“) |

**Kameratypen, die in beiden Videos ständig vorkommen** (alle fehlen bei EP001 oder sind dort selten):
1. **Totale zum Einstieg** (Straße, Auto fährt ins Bild)
2. **Untersicht als Heldenaufnahme** (Papa und Briefträger von unten, wirken riesig)
3. **Extreme Nahaufnahme**: das Gesicht füllt das ganze Bild, Bart und Schnurrbart als eigene Einstellung
4. **POV**: durch das Fenster, durchs Fernglas (schwarze Maske), über die Schulter
5. **Draufsicht** (Trampolin, Wiese)
6. **Inserts**: Briefkasten, Vermisstenplakat, Uhr „1:59 PM“, Brief. Jedes Schlüsselwort bekommt ein eigenes Bild.
7. **Fahrt nach vorn** durch einen Gang (Fluchtpunkt), schräge Kamera bei der Verfolgung

Die Erkenntnis daraus: Beide Accounts haben **einfache, klotzige Figuren mit sehr simpler Animation**. Sie gewinnen über **Tempo, Kameravielfalt, Wort-Untertitel und Story**. Dein Renderer ist technisch deutlich besser als ihrer, setzt das aber nicht in Tempo und Kamera um.

---

## 3. Lego Movie – Stilanalyse

Quellen sind Making-of-Interviews (siehe unten). Den Film selbst konnte ich hier nicht abspielen. Was nicht belegt ist, steht als „Beobachtung“ in der Tabelle.

| Regel | Was der Film macht | Umsetzung bei uns |
|---|---|---|
| **Stop-Motion-Gesetze** | Der Film ist komplett CG, das Team sollte aber den Gesetzen von Stop-Motion folgen (Animal Logic nennt das „emulated stop-motion“). | `on_twos()`: Die Figuren springen auf Zweiern, die Kamera läuft auf Einsen. |
| **Keine Bewegungsunschärfe** | Gerendert ohne Motion Blur, stattdessen „Brick Blur“: Zwischenposen aus echten Steinen. | Kein Motion Blur. Für schnelle Bewegungen 1–2 „Smear-Frames“ mit Kopien der Gliedmaßen. |
| **Schnelle Action auf 3/4** | Schnelle Szenen auf jedem 3. oder 4. Frame animiert, damit es ruckiger wirkt. | `on_threes()` / `stepped(t, 4)` für Klatschen, Sprint und Schock. |
| **Alles ist Lego** | Fast alles ist aus Lego gebaut, auch Wasser, Rauch, Feuer und Explosionen. | Zeitstopp-Welle, Staub und Funken als 1×1-Rundplatten und Fliesen statt 2D-Ringen. |
| **Echte Teile** | Modelliert nach realen Steinen. | Rig ist schon korrekt: nur echte Gelenke (Hüfte, Schulter, Handgelenk, Hals). |
| **Imperfektion** | Das Team hat bewusst Unperfektes eingebaut. *Beobachtung:* Kratzer, Fingerabdrücke, Grat an den Formnähten, abgenutzter Druck, Staub. | Nächster Schritt im Renderer: Glanz-Rauschen pro Bauteil plus Kratzer-Textur (siehe Phase 2). |
| **Vorbilder** | Fan-Brickfilme und Robot Chicken. | Wackelnde Handkamera und Makro-Schärfentiefe: `handheld()`, kleine Blende im Nahbereich. |
| **Gehen** *(Beobachtung)* | Steife Beine scheren vor und zurück, die Hüfte kippt seitlich, kleine Hüpfer. Rennen = schnelles Scheren plus Auf und Ab. Drehungen in 2–3 harten Posen. | Gang auf Zweier stellen, `WALK_ROLL` erhöhen, Drehungen als 3 Halteposen statt weicher Kurve. |
| **Gesicht trägt die Emotion** *(Beobachtung)* | Der Körper kann wenig, das Gesicht dafür sehr viel: große Augenbrauen, Mundformen beim Sprechen, Ausdrücke wechseln hart wie ein ausgetauschter Kopf. | Neues Gesichtsmodul: harte Wechsel bei w=0,5, 30 Ausdrücke nach deinem Mimik-Sheet. |
| **Kamera** *(Beobachtung)* | Kamera auf Minifigur-Höhe, Makro-Objektiv mit geringer Schärfentiefe, Schärfeverlagerungen, schnelle Reißschwenks, Handkamera. | `SHOT_GRAMMAR` in `lm_style.py` (8 Einstellungstypen). |

Wichtig für die Rechte: **„LEGO“ nicht im Accountnamen, in Titeln oder auf Noppen verwenden**, und keine Filmfiguren (Emmet usw.) nachbauen. Den Stil darfst du nehmen, die Marke nicht.

---

## 4. Neue Figuren (gebaut, bitte freigeben)

`lm_style.py` erweitert dein bestehendes Rig, ohne `mfig.py` zu verändern.

- **Besetzung** (`CAST`), jede Figur mit eigener Silhouette und eigenem Gesichtsdruck:
  - **Tiko**: Senf-Hoodie, wellige Haare, Sommersprossen
  - **Oma**: Petrol-Strickjacke, weißer Dutt, runde Brille, Tränensäcke
  - **Papa**: Hemd mit Krawatte, Bartstoppeln, müde Augen
  - **Schwester**: kurze Beine, Zöpfe, Zahnspange, Grübchen
  - **Rüpel**: Kappe, Narbe
- **30 Gesichtsausdrücke** nach deinem Mimik-Sheet:
  - Zähne-Familie: `grit_*`
  - Offene Münder: `yay_lines`, `shock_open`, `yell` usw.
  - Lachen: `big_laugh`, `heart_eyes`, `knocked_out`
  - Kleine Münder und Zunge: `embarrassed`, `unimpressed`, `tongue_smirk`, `raspberry`
  - Extras: Schweißtropfen, Tränen, Zahnspange, Rot-Schraffur, Ausdrucksstriche
- **Sheets**: `out/faces_tiko.png` (alle Ausdrücke) und `out/cast_lineup.png` (Besetzung, frontal und 35°)

Nach deiner Freigabe gilt **Design Lock**: Die Besetzung wird nie wieder verändert. Wiedererkennung ist der Follower-Treiber Nr. 1.

---

## 5. Der 10/10-Plan (7 Tage bis zum Ziel, plus 3 Tage Vorlauf)

**Vorlauf: Tag −3 bis 0 – Produktion so umbauen, dass 1 Episode pro Tag möglich ist**
1. **Design Lock**: Besetzung und Mimik-Sheet freigeben.
2. **Lego-Movie-Look im Renderer**:
   - Imperfektion: pro Bauteil deterministisches Glanz-Rauschen, Kratzer- und Fingerabdruck-Maske, Formnaht an den Kanten
   - Makro-Schärfentiefe
   - Figuren auf Zweiern
   - Effekte aus Steinen
3. **Shot-Bibliothek**: 12 wiederverwendbare Vorlagen aus `SHOT_GRAMMAR` × 3 Sets (Zuhause, Straße, Schule). Eine Episode wird dann aus Vorlagen zusammengesetzt, statt jeden Shot von Hand zu bauen. Ziel: Episode in ≤ 3 h inklusive Rendern (aktuell ~1 h Rendern plus Tage Handarbeit).
4. **Stimme**: eine feste Erzählerstimme für Tiko (ElevenLabs ist verbunden, dort kann ich die Stimme designen). Englisch, ~2,6 Wörter/s, wie im Drehbuch.

**Woche: Tag 1–7**

5. **Format-Formel für jede Episode**: 45–75 s, Einstellung alle 1,5–2,2 s, Wort-Untertitel.
   - Satz 1 = „In this bizarre world, …“ plus die Regel, Bild 1 = das Bizarrste zuerst
   - Mitte: 3 Eskalationen
   - Twist
   - Offene Frage oder „Part 2?“
6. **Posting-Rhythmus**:
   - 2 Videos pro Tag auf TikTok, YouTube Shorts und Instagram Reels (gleiches Video, 3 Plattformen)
   - Uhrzeit 17–20 Uhr
   - Tag 1: zusätzlich 3 Videos zum Start (EP001 neu, EP002, EP003)
7. **Serienlogik**: Jede Episode endet mit einer Frage. Die besten Kommentare werden zur nächsten Episode („What should my sister freeze first?“ → EP002 „My sister froze the school“). Kommentar-Antworten als Video bringen auf TikTok am meisten Follower.
8. **Hook-Tests**: Pro Episode 2 Varianten des ersten Bildes (0–1,5 s) testen und die stärkere weiterführen. Kennzahl: Zuschauer, die nach 3 s noch da sind, mindestens 65 %.
9. **Wiedererkennung**:
   - Profilbild = Omas Gesicht (`smirk_teeth`)
   - Zeitstopp-Sound als Marken-Sound
   - Titelkarte immer im gleichen Layout
   - Name ohne „LEGO“, z. B. „bizarre.brick.world“
10. **Tägliche Auswertung** (vidIQ ist verbunden):
    - Zuschauerbindung und Abbruchstelle je Video
    - Was funktioniert, wird in der nächsten Episode verdoppelt; was nicht funktioniert, fliegt raus
    - Ziel-Kurve: Tag 3 ≈ 150, Tag 5 ≈ 500, Tag 7 ≈ 1.000

**Realistische Einordnung:** 1.000 Follower in 7 Tagen sind mit 14–20 Videos und einem klaren Serienformat machbar, garantiert sind sie nicht. Entscheidend ist ein Video, das 50–100k Aufrufe erreicht. Deshalb: Menge plus Hook-Tests, nicht ein perfektes Video.

---

## 6. Dateien

| Datei | Inhalt |
|---|---|
| `lm_style.py` | Gesichtsausdrücke, Druck-Details, Besetzung, Stop-Motion-Timing, Handkamera, Kamera-Grammatik |
| `lm_hair.py` | Gegossene Haarteile (eine Schale mit Strähnen statt Kugeln): `lm_tousled`, `lm_swept`, `lm_updo` (mit Dutt), `lm_bob`, `lm_long` |
| `patches/r3d2_smooth_mesh.patch` | Renderer-Erweiterung für glatt schattierte Haarteile, vorher anwenden: `patch -p1 < patches/r3d2_smooth_mesh.patch` im Code-Ordner |
| `out/hair_turnaround.png` | Haare von vorn, 50°, 130°, hinten |
| `sheets.py` | Rendert die Freigabe-Sheets: `python3 sheets.py <EP001_V5_2_code> faces tiko` oder `... cast` |
| `out/faces_tiko.png` | 30 Ausdrücke |
| `out/cast_lineup.png` | Neue Besetzung |

Quellen:
- [fxguide – Brick-by-brick: how Animal Logic crafted The LEGO Movie](https://www.fxguide.com/fxfeatured/brick-by-brick-how-animal-logic-crafted-the-lego-movie/)
- [MPA – How The Lego Movie Got Its Stop-Motion Look](https://www.motionpictures.org/2014/02/how-the-lego-movie-got-its-stop-motion-look/)
- [VFX Voice – The building blocks behind The LEGO Movie 2](https://vfxvoice.com/the-building-blocks-behind-the-lego-movie-2/)
- [Animal Logic – The LEGO Movie](https://animallogic.com/portfolio/projects/tlm/)
- [LEGO.com – Was The LEGO Movie stop motion?](https://www.lego.com/categories/adults-welcome/article/was-the-lego-movie-stop-motion)
