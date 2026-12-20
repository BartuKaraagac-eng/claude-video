# Bild – Shot für Shot (Ergänzung zur Storytelling-Kategorie)

Grundlage: 1-fps-Bögen von R01, R04 und R12, die ersten 4 s aller 15 Videos und die Schnittmessung aller 15 Videos.

| Regel | Referenz | EP003/EP004 |
|---|---|---|
| **Schnitt etwa alle 2 s** (Median 2,1 s, nie über 4 s ohne Kamerabewegung) | 34–83 Schnitte pro Video | 19 Shots in 77 s, also ≈ 4 s |
| **Jedes Substantiv bekommt ein Bild.** „glass bunker“ → Kuppel, „bunker 7, mansion, pool“ → Pool mit einer großen 7 | wörtliche Bebilderung | das Bild läuft neben dem Text her |
| **Frame 0 = Totale der Stadt** mit bereits fahrender Kamera | 15 von 15 | – |
| **Zahlen als Objekte im Bild** ($10-Anzeige, Etagennummer, Kalender, Uhr) | häufig | selten |
| **Emotion = Großaufnahme des Gesichts** (Tränen, große Augen, Schweißtropfen) | an jedem Gefühlsbeat | Halbtotale |
| **Licht erzählt mit:** Tag bei der Regel, Sonnenuntergang oder Rot bei der Störung, Blau oder Nacht im Geheimnis, Sepia für Rückblicke | durchgehend | einzelne Sets |
| **Kamera ist nie still:** langsamer Push-in oder Kamerafahrt | durchgehend | oft statisch |
| **Detail-Inserts:** Gegenstände aus der Saat (Uhr, Pfannkuchen, Spiegel, Foto) groß zeigen, damit die Auszahlung später sitzt | R12, R13, R01 | – |
| **Untertitel:** ein Wort, groß, gelb mit dunkler Kontur, Bildmitte. Schlüsselwörter größer und farbig („MINE“) | 15 von 15 | ein Wort, weiß |

## Kamera und Perspektive (gemessen mit optischem Fluss, `cv2.calcOpticalFlowFarneback`)

| Wert | Referenzen | EP003 / EP004 |
|---|---|---|
| Anteil der Zeit mit bewegter Kamera | **51 %** (15–78 %) | 35 % / 18 % |
| Kamera-Geschwindigkeit (Bildbreiten pro Sekunde, Median) | 0,031 | 0,019 / 0,014 |
| Einstellungsgröße (aus den Bildbögen von R01, R04, R12 und dem Bogen von EP004) | meist **weit**: Luftaufnahme der Stadt, Figur klein in großem Raum, die Welt aus dem Text ist das Bild | meist **nah**: Kopf und Oberkörper einer Figur füllen etwa 70 % der Bildhöhe, vom Set sieht man wenig |
| Blickwinkel | sehr wechselnd: Vogelperspektive, Untersicht, Schnitt auf Großaufnahme nur für Emotion | fast durchgehend Augenhöhe, 15° versetzt (SERIES.md „Kamera“) |

- Beim Zählen der EP004-Shots stehen etwa 14 von 19 in Nahaufnahme. In den Referenzen trägt die **Welt** (Schnecke, Zug,
  Stadt) die Geschichte, die Figur ist die Randnotiz. Bei uns ist es umgekehrt.
- Das passt zu „viel Text ohne Bild“: Wenn der Satz „Hundert Türen“ sagt, zeigt unser Bild einen Kopf.
- **Folgerung:** Pro Folge mindestens jeder dritte Shot eine Totale oder Luftaufnahme, die genannte Orte und Zahlen zeigt.
  Nahaufnahmen nur für Gefühl und Pointe. Kamera in mindestens der Hälfte der Shots bewegt (Schwenk, Fahrt, Push-in).
  Einzel-Figur-Regel „70 % Bildhöhe“ nur für diese Gefühls-Shots.

## Konsequenz für unsere Engine (Renderzeit beachten)

- Mehr kurze Shots statt weniger langer: Inserts (Objekt, Zahl, Gesicht) sind billig, weil sie kleine Sets mit wenigen Frames brauchen.
- Pro VO-Satz ein Shot oder ein Kamerawechsel. Die `timeline` muss das zeigen.
- Kurze Gesichts-Shots in Großaufnahme für Gefühlsbeats einplanen (`kit.fig_plan` mit nur einer Figur, sehr nah).
- Hervorgehobene Untertitelwörter: Zahlen und Schlüsselwörter (→ Erweiterung von `post.py`, optional).

## Meme-Gesichter (engine/faces_meme.py)

`bruh` (Seitenblick) · `sus` (ein Auge zu) · `troll` · `lol` (Lachtränen) · `sob` (Tränen-Wasserfall) · `dizzy` (Spiralaugen) ·
`ko` (X-Augen, Zunge) · `starstruck` · `money` ($-Augen) · `awkward` (Schweißtropfen) · `empty` (leer, Gloom-Linien) ·
`rage` (Wut-Ader) · `shy` (rot).
Einsatz: kurze Großaufnahme (≤ 1,5 s) direkt auf die Pointe, etwa 1 pro 15–20 s. Nicht in ernsten Gefühlsmomenten. Dort gelten die
normalen Gesichter (`sad`, `terror`, `gasp`). Übergang wie gewohnt mit `face2`/`fw`.
