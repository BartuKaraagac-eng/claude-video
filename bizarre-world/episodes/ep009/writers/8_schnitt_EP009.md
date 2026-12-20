# EP009 Schnitt-Prüfung (Studio 08), 18.12.2026
Basis: H3R-Vorschau (Frames 4,6–5,6 s in 1/10 s gezogen), hk9r.py, 4_skript.txt, STORYBOARD.md, Platzhalter-VO (lines.json). Bericht "mit Bild" nur für den Hook; Rest nur Papier (keine Vorschau der Folge). Nichts gerendert.

## 1. H3R

**$20-Rätsel, geklärt:** Es ist Tikos eigenes Schild, kein fremdes. `hk9r.py` Zeile ~303 (`tag_text`): zwischen T_ROLL0 4,78 und T_ROLL1 5,30 wird ein Wert aus einer 16er-Liste im 30-fps-Takt gewählt. Die Liste endet zufällig mit "$20, $0.01". Bei `int((t-4,78)*30) % 16 == 14` (ca. 5,25–5,28 s) landet "$20" als vorletzter Frame vor dem Snap auf "$0". In den Frames sieht man die Folge $5, $80, $45,000, $2,000,000, $0.50, $0.10, dann $0. Das ist keine Absicht, sondern Zufall der Liste.
Logik: Das Schild rattert bei "threw a million dollars at me" hoch und springt bei "Mine" auf $0. Das passt nicht zu "Mine STILL says zero", denn "still" heißt: es hat sich nie bewegt.
**Empfehlung (Hook, 4,78–5,30 s, `tag_text`/`T_ROLL`):** Das Rattern ist erzählerisch Nutzen "hoch", wenn es gelesen wird (Geld versucht, die Null zu knacken). Dann so inszenieren:
- Liste streichen, kein Zufall. Das Schild zeigt nur "$0" mit Mini-Zucken (±1 px, Schüttel-Bob bleibt, `shake`), dazu 2 kurze Geisterziffern "$1" / "$5" mit alpha 0,35, die sofort zurückfedern. Der Snap-Pop bei 5,30 bleibt. So lautet das Bild: "versucht sich zu ändern, bleibt Null". Das deckt sich mit "still".
- Alternative (billiger): Roll komplett streichen, bei 4,78 nur Schüttel + Snap-Pop. Dann ist die Zeile "still" wörtlich wahr. Ich empfehle die erste Variante, aber ohne jeden Wert über $9.
- In jedem Fall: Das letzte Roll-Bild vor 5,30 muss "$0" sein, nie eine andere Zahl.

**Weitere Beobachtungen aus den Frames:**
- Frame 4,6–5,0: Tiko grinst mit Sternaugen, VO sagt "[stunned]". Mimik widerspricht dem Ton (Freude statt Schock). Stern-/Grinsen-Ausdruck erst nach "me" brechen: ab 4,6 Augen weit, Mund klein offen, Stern erst bei Bedarf.
- Untertitel liegen auf Brust/Bauch, nicht über dem Gesicht: in Ordnung. Im ersten Frame (Zweier-Einstellung C) überlappen "$1,000,000" und "$100,000" und das Milliardärsschild: Zahlen entzerren (Abstand der Pops, `POPS`-Positionen in `overlays`: (640,1010)/(640,640)/(600,470) → klarer gestaffelt), Lesbarkeit "mittel".

**Kritikpunkte des Creative Directors, je ein Regie-Vorschlag**
1. 0–0,75 s Handlung unklar. Vorschlag: Frame 0 zeigt den Schein-Strom schon sichtbar auf Tiko (Bläser-Spitze als Silhouette links im Bild, Scheine treffen seine Brust), Tikos Blick auf den Strom statt neutral. Nutzen hoch (K3/S12, erstes Bild = ungewöhnliches Ereignis). Keine neue Bewegung nötig, nur Blickrichtung und Bildausschnitt.
2. 1,5–3 s Weltregel, wenig Veränderung. Vorschlag: Bei "everyone has a price tag" (~1,7 s) Schnitt/Schwenk auf 2 Passanten mit sichtbaren Schildern ("$40" ist schon da) und Tikos Schild im selben Bild (Vergleichsbild), statt langsamer Orbit auf dasselbe. Schnitt früher auf B (Reveal) von 2,30 auf ca. 2,10 ziehen, "A billionaire" beginnt bei ~2,2 s. Impuls alle 3 s gesichert.
3. 3–4,5 s Rücken zur Kamera, Milliardär ausdruckslos. Vorschlag: Reveal-Shot B so ändern, dass Milliardär frontal in 3/4 zur Kamera steht, Tiko nur Schulter-Anschnitt. Milliardär bekommt EINE klare Pose: Kopf in den Nacken, Mund offen lachend, Bläser auf Hüfte (Pose + Mimik, kein Extra-Zappeln). Tikos Reaktionsschuss gehört in C (3,55+), nicht in B.
4. 4,5–5,25 s Geld dynamisch, Figuren nicht. Vorschlag: Das Geld dort nicht mehr steigern. Die Figuren führen: Tiko mit Staunen-Pose (Blick folgt dem Strom, Kinn runter), Milliardär mit Kopfnicken "gleich zahlt es sich aus". Beim Rattern des Schilds (siehe $20-Lösung) einen Schnitt auf Tikos Gesicht (D, Punch-in). Eine Reaktion, ein Beat, nichts zusätzlich.

**Hook-Bewertung:** Verständlichkeit mittel-hoch (Regel, Problem, Pointe in 6,9 s), Redundanz gering (Geld erscheint in A, C, D immer auf demselben Inhalt: Zahlen in C kosten die Szene nichts, aber "$1,000,000" soll nur einmal groß stehen). Neugier hoch (Warum bleibt die Null?).

## 2. Skript und Storyboard

**Bild zu Text stimmt nicht / ist unsicher**
- V09 "The only other zero I know is Grandma's music box": G01 zeigt Spieluhr mit $0. Okay. **Aber:** im Skript sagt V09/V10 "priceless" ("She says it's priceless"), das Schild zeigt "$0". Das ist die Saat und gleichzeitig der Widerspruch ($0 vs. priceless). Der Gag funktioniert, aber die Saat ist zu leise. Vorschlag: In G02 beim Wort "priceless" Spieluhr in Nahaufnahme, das $0-Schild leuchtet kurz warm auf (ein Impuls, 0,5 s), kein Text. Tiko verdreht die Augen bei "weird".
- V11 "Then a billionaire moved in": B01 zeigt Villa/Umzugswagen, Text passt. Schild "läuft aus dem Bild" gut (visuell erklärt "Milliardär").
- V12 "bought my teacher, the cops, and Dad": Storyboard hat Lehrerin, Polizist, aber **Papa fehlt** als Bild (B05 fehlt in der Tabelle, Dopplung B06). Papa muss gezeigt werden, 0,7 s, Rasenmäher: sonst ist das spätere "Dad's tag dropped to zero" (V20) unbegründet. Doppelte Zeile B06 im Storyboard streichen.
- V13: Storyboard teilt "Then the mayor" / "Our park..." sauber. V13 und V12 liefern drei Käufe + Bürgermeister, danach Park: Reihenfolge klar.
- V14: "Zero? A freebie!" Bild P02 korrekt.
- V15 "So he got the money blower": Rückkehr zum Hook. Die Hook-Szene kam ohne Vorgeschichte (Zuschauer kennt den Bläser schon), also hier nur 1,1 s und **nicht** noch einmal die gleichen Bilder. Nur Bläser-Nahaufnahme von hinten, Blick des Milliardärs. Redundanz.
- V16 "The zero didn't move": Schild bleibt $0, ein Schein prallt ab. Das ist die Wiederholung von H3R 4,8–5,3 s. Entscheidung: Wenn der Hook das Rattern behält, ist V16 doppelt. **Empfehlung:** Hook zeigt NUR Schock und Null ("still says zero"), die ausführliche "es bewegt sich nicht"-Szene gehört in V16 mit dem Schild im Vordergrund (Slot-Rattern, Geisterziffern). Das ist die Pointe/Saat und gewinnt dort.
- V17/V18: Tikos "Aha": Schnitt Spieluhr (Einblendung, Weiche) dann Tiko aufstehend. V18 ist Kernlogik: "no number is big enough". Logiklücke: Warum bleibt die Null? Erklärt durch Spieluhr nur, wenn vorher "priceless" im Bild einen Preis-Gegensatz zeigt (siehe oben). Mit der Leuchten-Idee schließt die Lücke.
- V19 "I sat on my swing and said no": Tiko sagt nichts im Bild, "said no" = Haltung. Kopfschütteln deutlich zeigen (Pose, Arme verschränkt). Okay.
- V20: Papa (Schild $49.99 SOLD fällt auf $0), Baggerfahrer, Totale. Drei Beats in 3,6 s ist Maximum: jede Reaktion braucht 1 Pose, keine Extra-Gesten.
- V21: "His tag? Three dollars": Ende vollständig. Pointe landet nur, wenn das $3 im Bild kommt, wenn "dollars" gesprochen wird, nicht davor. Schnitt auf Schild bei "Three" (letzter Impuls), Stille 0,4 s danach, Blip.

**Redundanzen**
- Hook-Zeile "I always thought that meant I'm worth nothing" (V04) wird mit Z0 (Haltestelle) bebildert. Gut. Aber Z0 (1,8 s) + R01 (2,0 s) + S01 (4,7 s) + S02 (3,4 s) = vier Erklärszenen. Sister (V06/V07) und Schule (V08) zeigen beide "der Preis macht dich nützlich/begehrt". V08 sagt das Gleiche aus Tikos Sicht: behalten, aber S01 auf V06+V07 straffen (nur ein Gag: Rucksack).
- Gesamt gilt: Erst die Regel (R01), dann was sie für Tiko bedeutet (S02), dann Oma. S01 trägt nur Comedy, kein Plot: Nutzen "mittel". Wenn Zeit knapp wird, ist S01 der erste Kürzungskandidat (V06/V07 zu einem Satz).

**Comedy-Beats, gezielt zu inszenieren**
1. V07 "kid's backpack" (Pointe der Schwester): Bild des Riesenrucksacks erst bei "backpack" einblenden, Timing: VO-Wort + 0 s. Schwester ist lächelnd stolz.
2. V08 "Free stuff's usually broken": Zitat-Zeile, Kind zeigt Daumen runter ZUM Wort "broken"; Tiko Reaktion 0,4 s Schweigen.
3. V10 "Grandma's weird": Oma zwinkert, Pause 0,3 s, Tiko Kopfdrehung.
4. V14 "A freebie!": Lacher-SFX, Milliardär zeigt aufs Schild; Tiko bleibt starr (Kontrast).
5. V21 "Three dollars": Pointe. Nichts anderes bewegt sich im Bild.

## 3. Ziel-Timeline (Platzhalter-VO + 0,2 s Atem, 49,6 s gesamt)

| Shot | von–bis | VO | Anmerkung / Impuls |
|---|---|---|---|
| H3R (A–E) | 0,0–6,9 | V01–V03 | Impuls alle ≤2 s (Schnitt 2,1 / 3,55 / 4,72 / 5,62), Signature 0,5 |
| Z0 Haltestelle | 6,9–8,7 | V04 | Impuls: Erwachsene wenden den Blick ab, Tiko schaut ihnen nach. Nutzen hoch (Problem bis 8,7: Grenze 8 s knapp, V04 nach vorn ziehen, Hook 0,2 kürzen) |
| R01 Regel | 8,9–10,9 | V05 | SOLD-Stempel bei "yours" |
| S01 Schwester | 11,1–15,2 | V06+V07 | Saft, SOLD (11,1), Rucksack (13,2), Pointe-Reaktion 14,5 |
| S02 Schulhof | 15,4–18,5 | V08 | Daumen runter auf "broken" |
| G01 Spieluhr | 18,7–21,5 | V09 | Nahfahrt, $0 leuchtet bei 20,5 |
| G02 Oma | 21,7–23,8 | V10 | "priceless" = Leuchten, Zwinkern |
| B01+B02 Milliardär | 24,0–26,4 | V11 | Einzug 24,0, "Buying people" = Geldfächer 25,2 |
| B03/B04/B05 Montage | 26,6–28,7 | V12 | Lehrerin 26,6 / Cop 27,3 / Papa 27,9, je 0,7 s |
| B06 Bürgermeister + P01 Park | 28,9–31,3 | V13 | Mayor 28,9–29,7, Bagger 29,7–31,3 |
| P02 Freebie | 31,5–33,5 | V14 | Lachen auf "A freebie" 32,6 |
| P03 Bläser | 33,7–34,9 | V15 | Nur Bläser-Nahaufnahme, keine Hook-Wiederholung |
| P04a Null | 35,1–36,1 | V16 | Schild-Nahaufnahme, Rattern/Geisterziffern, Schein prallt ab |
| P04b Spieluhr | 36,3–38,0 | V17 | Weiche auf Spieluhr (Leuchten), Aha-Blick |
| P06 Aufstehen | 38,2–41,1 | V18 | Untersicht, warmes Licht, hit auf "big enough" 40,2 |
| P07 Schaukel | 41,3–42,9 | V19 | Arme verschränkt, Bagger bremst bei "no" |
| P08 Kaskade | 43,1–46,7 | V20 | Papa 43,1 / Fahrer 44,6 / Totale 45,6 |
| E01 Ende | 46,9–49,4 | V21 | $3 bei "Three" 48,6, danach 0,4 s Stille + Blip |

Gesamt 49,6 s (Ziel 45–55 s, K-Regel 40–60 s ok). Längste Strecke ohne Impuls: S01 (4,1 s) und P08 intern, dort Zwischenschnitt bei 13,2 und 14,5 einbauen. Kürzungskandidat bei echter Aufnahme (VO ×1,20 kann ±1 s ändern): S01.

## Offene Punkte
- Hook V04 nach vorn: Tikos Problem endet bei 8,7 s, Vorgabe bis 8 s. Hook um 0,2 s kürzen oder Atem vor V04 auf 0 setzen.
- Keine Prüfung der Mimik im Rest der Folge möglich (keine Folgenvorschau).
