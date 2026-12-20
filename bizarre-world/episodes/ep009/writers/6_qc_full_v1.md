# EP009 „Everyone Has a Price“ – Unabhängige QC der ersten vollen Vorschau (Studio 09, 18.12.2026)

Geprüft: `out/preview/EP009_full_LQ.mp4` (49,6 s, 1080×1920, 30 fps, Entwurf 0,35, Platzhalter-Stimme Kokoro).
Maßstab: professionelle Animations-Shorts, nicht frühere Fassungen.

**Was ich angesehen habe:**
- Übersicht der ganzen Folge mit 4 Bildern/s (8 Bögen).
- Dichte Folgen mit 10 Bildern/s: Hook 1,1–2,1 und 4,6–6,9, Z0, S02b, G02a/b, P02a–c, P03–P04b, P07a/b, P08a/b, E01a/b.
- Einzelbilder in voller Größe bei 42,6 und 49,3.

**Ton:** Nicht gehört. Gemessen mit ebur128: −19,5 LUFS integriert, LRA 1,5 LU. silencedetect (−50 dB, 0,4 s) meldet keine Stille.
Sprache, Aussprache und Untertitel-Sync zur Stimme sind **nicht prüfbar**. Ich sehe nur, dass die Wort-Hervorhebung fortlaufend wechselt.

**Referenzabgleich (REGELN H):**
- Nur eingeschränkt möglich. Die Referenz-MP4s im Scratchpad sind tote Symlinks, `ref_sheets.sh` lief deshalb nicht.
- Verglichen habe ich mit den vorhandenen Schnittlisten `R*_cuts.txt` und dem älteren Hook-Bogen `ref/hooks.jpg`.
  - Schnitte: Die Referenzen schneiden etwa alle 2–2,5 s (R12 etwa alle 1,2 s). EP009 hat rund 36 Schnitte in 49,6 s, also etwa alle 1,4 s.
  - Hook-Bild: Die Referenzen öffnen fast immer mit einer großen Welt- bzw. Spektakel-Totale. EP009 öffnet figurennah.

## 1. Gesamturteil
Die Folge erzählt eine verständliche, vollständige Geschichte mit Regel, Saat (Spieluhr), Wendung und Pointe. Schnittrhythmus
und Preisschild-Logik halten weitgehend. Das Schauspiel ist aber an fast allen emotionalen Schlüsselstellen falsch oder leer:
- Tiko lächelt bei „worth nothing“ und bei „Free stuff's usually broken“.
- „Then it clicked“ zeigt keine Erkenntnis.
- „said no“ hat weder Kopfschütteln noch einen bremsenden Bagger.
- Die Schlusspointe zeigt fast nur Haare, und der Untertitel liegt auf den Augen.

Als Rohschnitt brauchbar, als Short nicht konkurrenzfähig.

## 2. Noten (1–10)

**QC-Raster**

| Bereich | Note |
|---|---|
| Hook und Originalität | 6 |
| Story-Logik | 6 |
| Character Acting | 4 |
| Animationsqualität | 4 |
| Gesichter | 4 |
| Kamera | 6 |
| Bildaufbau | 5 |
| Tempo und Bindungsrisiko | 7 |
| Ton-Sync | nicht prüfbar |
| Technische Fehler | 5 |
| generischer KI-Look | 5 |

**Kategorien des Creative Directors**

| Kategorie | Note | Begründung |
|---|---|---|
| BIZARRE-Inszenierung | 6 | Signature M sitzt (0,5–1,1 s). Die Schilder-Welt ist überall lesbar. Die Übertreibung nach dem Hook bleibt brav. |
| Hook | 6 | Ereignis in Frame 0 (Geldregen, $0). Bläser und Milliardär erscheinen erst bei 2,25. Die Mimik widerspricht dem Text (siehe M1). |
| Mikroanimation | 4 | Viele Einstellungen sind praktisch Standbilder: G01 (2,9 s), P06, P08b, E01a. |
| Character Acting | 4 | Absicht selten lesbar. Zuhörer reagieren kaum (Tiko in M3, Papa in P08a schaut Tiko nicht an). |
| Dialog | 4 | Bills „Zero?“ (P02b) ohne Gier. Kaum lesbare Mundarbeit. |
| Laufen | – | Keine Gehszene im Bild, entfällt. |
| Emotion | 3 | Z0, S02b, P04b und P07b tragen das Gefühl nicht. Das ist das Kernproblem. |
| Kamera | 6 | Schnitte auf Beat-Wechsel, keine Dauerrotation, gute Größenwechsel. E01b-Punch-in und Z0-Kadrage misslungen. |
| Bildkomposition | 5 | Mehrfach Gesicht in der Untertitelzone (Z0, E01b). P01, S01b und die Spieluhr in P04b schlecht lesbar. |
| Comedy | 4 | „Grandma's weird“ (Augenrollen 23,5–23,9) funktioniert. Rucksack-Reveal, Daumen runter und „freebie“-Kontrast zünden nicht. |
| menschlicher Gesamteindruck | 4 | Wirkt wie korrekt aufgestellte Figuren, nicht wie ein Junge mit einem Problem. |

## 3. Mängelliste

### KRITISCH
Keiner. Keine Szene ist völlig zerstört.

### MUSS

**M1 – Hook: Mimik widerspricht dem Text** (Hook H3R, 1,1–2,0 / 4,7–5,2 / 6,1–6,3 s)
- **Befund:**
  - 1,1–2,0 („world, everyone“): Tiko fletscht die Zähne.
  - 4,7–5,2 („[stunned] threw a million dollars at me“): Sterne-Augen und breites Grinsen mit Zähnen.
  - 6,1: Zähne beim Blinzeln. 6,2: wütende Brauen auf „zero“, erst ab etwa 6,4 traurig.
  - Diese Punkte waren schon in `6_qc_H3R.md` offen und sind unverändert.
- **Fix:**
  - 1,1–2,0: geschlossener Schockmund statt Zähnen.
  - 4,7–5,2: weit offene Augen und kleiner „o“-Mund statt Grinsen.
  - Ab „Mine“: direkt Brauen innen hoch, Mund zu. Keine Zähne, keine Wut.
- **Zuständig:** bw-animation

**M2 – Z0: Tiko lächelt, Gesicht rutscht in die Untertitel** (Z0, 6,9–8,9 s)
- **Befund:**
  - 6,9–7,8 („I always thought…“): Tiko lächelt leicht, im Profil nach links.
  - Ab 8,2 senkt er den Kopf. Augen und Mund liegen bei etwa 60–70 % der Bildhöhe, „WORTH NOTHING.“ steht über dem Mund.
  - Kein sichtbares Abwenden der Erwachsenen.
- **Fix:**
  - Mund ab Frame 0 geschlossen und neutral bis traurig. Brauen innen hoch, dann Blick senken.
  - Aim um etwa 0,1 Bildhöhe tiefer setzen, damit das Gesicht auch mit gesenktem Kopf bei ≤ 0,55 bleibt.
  - Einen Erwachsenen im Hintergrund sich sichtbar abwenden lassen.
- **Zuständig:** bw-animation (Mimik), bw-director (Kadrage)

**M3 – S02b: Tiko lächelt, Daumen runter fehlt** (S02b, 17,0–18,7 s)
- **Befund:**
  - Tiko lächelt durchgehend, auch bei „broken“. Erst 18,5 kommt ein schiefer Blick.
  - Der Daumen des Kindes ist die ganze Zeit oben. Das Daumen-runter bei „broken“ ist nicht zu sehen.
  - Die Comedy- und Kränkungs-Pointe fehlt damit.
- **Fix:**
  - Daumen bei 17,6 in 0,15 s nach unten drehen, vollständig im Bild.
  - Tiko: Mund zu, 0,4 s Stillstand, dann langsames Blinzeln. Kein Lächeln.
- **Zuständig:** bw-animation

**M4 – G02a: $0-Schild wirkt wie Omas eigener Preis** (G02a, 21,7–23,0 s)
- **Befund:** Das $0-Schild schwebt an Omas rechter Schulter, nicht über der Spieluhr. Damit wirkt Oma selbst wie eine „Null“. Das widerspricht „The only other zero I know is Grandma's music box“.
- **Fix:** Schild direkt über dem Deckel der Spieluhr verankern, wie in G01. Oma bekommt ein eigenes, normales Schild oder keines im Bild.
- **Zuständig:** bw-director

**M5 – P04b: keine Erkenntnis, Oma mit Zähnen** (P04b, 36,3–38,1 s)
- **Befund:**
  - Bei „Then it clicked“ (36,5–37,0) bleibt Tikos Gesicht flach. Nur die Brauen ändern sich minimal, die Augen weiten sich nicht, kein „o“.
  - In der Rückblende 37,3–38,1 zwinkert Oma mit sichtbaren Zähnen. In G02a zwinkerte sie ohne Zähne, also gibt es keinen Grund dafür.
  - Die Spieluhr ist in der Rückblende ein brauner Block mit weißer Leuchtscheibe und als Spieluhr nicht erkennbar.
- **Fix:**
  - Tiko: Augen weit, Pupillen hoch, kleiner „o“-Mund, Kopf hebt sich 5°. 0,3 s halten.
  - Rückblende: Omas Zwinker-Mimik aus G02a übernehmen (Mund geschlossen). Spieluhr in Form und Kamera wie G01/G02a zeigen, damit der Match lesbar ist.
- **Zuständig:** bw-animation, bw-director

**M6 – P07a/b: „sat … and said no“ ohne Handlung** (P07a/b, 41,3–43,0 s)
- **Befund:**
  - P07a zeigt Tiko von hinten stehend. Das Hinsetzen und das Ausschwingen der Schaukel sind nicht zu sehen.
  - P07b: kein Kopfschütteln bei „no“ (Kopf steht 42,3–43,0 still). Die „verschränkten Arme“ lesen sich als aneinandergelegte Hände.
  - Das rot-weiße Sitzbrett liegt vor den Oberschenkeln, die Beine wirken weiß.
  - Kein bremsender Bagger, nur grüner Hintergrund.
- **Fix:**
  - P07a in der Seitenansicht: sichtbares Hinsetzen mit einem Pendelausschlag.
  - P07b: Arme klar verschränkt (Unterarme quer, Hände unter den Oberarmen), ein langsames Kopfschütteln bei 42,7.
  - Sitz unter die Hüfte statt vor die Beine.
  - Bagger mit Nicken der Schaufel unscharf im Hintergrund.
- **Zuständig:** bw-animation, bw-director, bw-engine (Sitz/Clipping)

**M7 – E01b: Pointe zeigt Haare, Untertitel auf den Augen** (E01b, 48,3–49,6 s)
- **Befund:**
  - Ab dem Punch-in (48,8) zeigt das Bild fast nur Bills weißes Haar und die Kopfseite.
  - Augen und Brauen liegen bei etwa 66 % Bildhöhe, genau unter „THREE DOLLARS.“ (Einzelbild 49,3).
  - Das $3-Schild ist lesbar, die Reaktion nicht.
- **Fix:**
  - Kamera mehr von vorn (3/4, Azimut etwa −40 statt −25), Aim auf die Augen.
  - Punch-in so begrenzen, dass das Gesicht bei 0,35–0,45 liegt und Schild und Gesicht in einem Bild stehen.
  - Ein kleiner Augenblick zum Schild hoch, dann 0,4 s stillhalten.
- **Zuständig:** bw-director, bw-animation

**M8 – S01b: Rucksack-Pointe nicht lesbar** (S01b, 13,2–15,2 s)
- **Befund:**
  - Der „Rucksack“ ist eine große blaue Fläche am linken Rand, ohne erkennbare Gurte.
  - Wem er gehört, sieht man nicht. „1 JUICE BOX“ ist oben links angeschnitten.
  - Die Pointe auf „backpack“ (13,45) kommt nicht an.
- **Fix:**
  - Rucksack in Halbtotale von hinten mit sichtbaren Gurten und Schwester darunter, Bildmitte, und Kniewackeln.
  - Das Kind mit leerem Rücken daneben.
  - Schild ganz im Bild.
- **Zuständig:** bw-director, bw-animation

### SOLLTE

1. **Hook 0,0–0,4:** Tiko hält die Fäuste wie eine Boxdeckung, Bläser und Bill erst ab 2,25.
   - Fix: Geldstrahl bzw. Bläser-Mündung von links schon in Frame 0, offene Abwehrhände.
   - Zuständig: bw-director, bw-animation
2. **P01, 29,7–31,4:** Bagger winzig und kaum bewegt, Schild „PARKING“ angeschnitten und unlesbar. „parking lot“ ist bildlich nicht belegt.
   - Fix: Bagger größer und fahrend, Schild lesbar ins Bild.
   - Zuständig: bw-director
3. **P02b, 32,4–32,9:** Bill bei „Zero?“ neutral, erst bei 32,7 ein Grinsen, keine Gier.
   - Fix: Brauen hoch, „o“-Mund, dann Grinsen.
   - Zuständig: bw-animation
4. **P06, 38,2–41,1:** Die Kernaussage läuft als 2,9 s fast statische Halbnahe.
   - Kaum Acting: kleines Kopfschütteln nicht erkennbar, kein Blick zu Bill.
   - Weiße Sitzblöcke vor den Beinen bei 38,25–38,5.
   - Fix: Schlüsselposen laut Plan (Kinn hoch 0,3, Kopfschütteln 0,8, Blick 1,5), Sitz-Clipping beheben.
   - Zuständig: bw-animation
5. **P08a/b, 43,1–45,8:** Die Kaskade hat keinen sichtbaren Grund.
   - Papa und Baggerfahrer schauen Tiko nicht an.
   - SOLD-Sticker verdeckt die Ziffern etwa 1 s lang.
   - Werte sind konsistent: Papa ≈ $37 → $0 (≤ $49.99 aus M3), Fahrer $33 → $7 → $0. Kein Widerspruch, kein „$3“ beim Fahrer.
   - Fix: Blick zu Tiko vor dem Fall der Zahl, Sticker kleiner bzw. seitlich.
   - Zuständig: bw-animation, bw-director
6. **M3, 27,8–28,9:** Tiko zeigt keine Reaktion auf den Verkauf von Papa (neutral statt Hand vor dem Mund).
   - Zuständig: bw-animation
7. **G01, 18,7–21,6:** 2,9 s Regal ohne Figur, kaum Bewegung. Die Spieluhr liest sich eher als Werkzeugkiste.
   - Fix: kürzen auf etwa 1,8 s, Deckel leicht offen mit Walze bzw. Kamm sichtbar.
   - Zuständig: bw-director, bw-editing
8. **E01a, 46,9–48,3:** „that night“ als goldener Sonnenuntergang. Bill in der Kabine kaum sichtbar.
   - Fix: blauere Dämmerung bzw. Nacht, Kabinenlicht stärker.
   - Zuständig: bw-director
9. **S01a/b, 11–15:** Die Schwester trägt eine lila Hose. Das verstößt gegen die Shotplan-Regel „kein Lila außer Oma“.
   - Fix: Hose in Rosa oder Blau.
   - Zuständig: bw-director
10. **Ton:** Sync, Aussprache und Comedy-Pausen sind nur mit echter Aufnahme prüfbar. SFX außerhalb des Hooks fehlen laut Auftrag noch.
    - Nach der Adam-Aufnahme neu prüfen.
    - Zuständig: bw-audio

## 4. Logik-Prüfung Preisschilder

| Stelle | Zeit (s) | Befund |
|---|---|---|
| Hook | 5,4–6,9 | $0 ok |
| Busfahrer | 10,2 | $15 SOLD |
| Lehrerin | 27,2 | $300 SOLD |
| Cop | 28,0 | $500 SOLD |
| Papa | 28,5 | $49.99 SOLD |
| Mayor | 29,4 | $2,000,000 SOLD |
| Bill | – | durchgehend $9,999,999,999, in E01b bei „Three“ (48,8) direkt $3 |
| Papa in P08a | – | fällt unter $49.99 auf $0 |
| Fahrer in P08b | – | endet bei $0 |
| P08c | – | Welle endet bei 46,9 bei $0 für alle außer Bill |

Einziger Logikfehler bei den Schildern: Omas Schild in G02a (M4).

**Saat und Wendung:** Spieluhr mit $0 und „priceless“ ist gesetzt (G01, G02a) und wird in P04b aufgegriffen. Das ist logisch, im
Bild aber schwach (M5). Das Ende ist vollständig, ohne Cliffhanger.

**Regel und Problem bis 8 s:** Die Regel steht bei 2,7, „Mine still says zero“ bei 6,4. Das Gefühl „worth nothing“ erst bei 8,3 bis 8,8, knapp über K5.

## 5. A/B
Kein A/B-Test im Auftrag.

URTEIL: REJECT
