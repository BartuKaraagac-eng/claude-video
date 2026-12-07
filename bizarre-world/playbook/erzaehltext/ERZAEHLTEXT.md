# Erzähltext – wie Tiko spricht

Zuständig ist der Agent `bw-erzaehltext`. Er schreibt die VO-Zeilen (Englisch) mit Regie-Tags auf Basis der Beat-Liste.
Prüfung mit `python3 playbook/check_script.py script.txt --seconds <Ziel>`.

## Zahlen (Median aus 15 Referenzen)

| Wert | Referenz | EP003/EP004 | Ziel |
|---|---|---|---|
| Laufzeit | 138 s (90–160) | 73–77 s | **110–140 s** |
| Wörter | 361 (232–458) | 108–135 | **300–400** |
| Wörter pro Minute (über die Laufzeit) | 159 (143–210) | 84–111 | **≥ 150** |
| Sprechanteil an der Laufzeit | 84 % (80–91) | 62–70 % | **≥ 82 %** |
| Längste Pause | meist < 2 s | mehrere Sekunden | **≤ 1,2 s**, nur an 1–2 bewussten Stellen |
| Satzlänge (Median) | 6 Wörter | 3 | **5–8** |

## Stil

- **Ich-Erzähler Tiko,** Vergangenheit für die Geschichte („Last week, …“) und Gegenwart für die Regel.
- **Ein Bild pro Satz.** Jeder Satz nennt etwas, das man zeigen kann (Ding, Zahl, Handlung). Keine Meta-Sätze.
- **Zahlen überall:** Jahre, Preise, Uhrzeiten, Etagen, Nummern („key number 47“, „2:13 a.m.“).
- **Menschen als Rollen:** „the mayor“, „a guy“, „my teacher“. Höchstens 1–2 Namen.
- **Kurze Zitate,** vom Erzähler mitgesprochen: „The snail is coming!“, „Stop right there!“ Davon 2–5 pro Folge.
- **Lautwörter:** „BOOM!“, „Click.“, „Minus $10.“ An Höhepunkten wird laut gezählt („10 … 9 … 8“).
- **Satzanfänge, die vorwärts ziehen:** „But …“, „Until …“, „Then …“, „Suddenly, …“, „And that's when …“.
- **Rhetorische Fragen und „And me?“:** Sie holen den Zuschauer in Tikos Lage.

## Bausteine (Muster, nicht kopieren)

- Regel → „You see, …“ / „Here's the catch.“ / „But …“
- Weltbeispiele: „Last week, a guy …“ · „Even our <X> …“ · „One guy even …“
- Ich: „And me? …“ · „Except me.“ · „Nobody ever …“
- Störung: „Until one night, …“ · „Everything changed one morning.“ · „Last night, I broke all three.“
- Entdeckung: „Then I noticed something strange.“ · „That's when I realized …“
- Wahrheit: „He finally confessed.“ · „It was never <X>. It was <Y>.“
- Ende: neue Normalität mit Gag („… still refuses to park.“) oder Cliffhanger („Who's going to free me?“)

## Regie für ElevenLabs (eleven_v4)

- Grundton: `[confident, lively]`, zügig. **Keine Punkte oder „…“ mitten im Satz,** denn sie erzeugen Löcher.
- Humor `[deadpan]`, Gefahr `[tense, fast]`, Entdeckung `[shocked]`, Gefühl `[sad, sincere]`, Ruf `[shouting]`.
- **Credits sparen:** Lieber 6–10 längere Zeilen (je 2–4 Sätze, 20–40 Wörter) als 17 kurze Fetzen. Das spart Overhead und
  fließt natürlicher. Vorher Zeichen zählen (≈ 2.000 Zeichen pro Folge) und `account_get_usage` prüfen.

## Verboten

- Lange Stille zwischen Zeilen (der Hauptgrund fürs Wegscrollen)
- Abgehackte Ein- bis Drei-Wort-Sätze am Stück
- Moral, „and that's when I learned …“, Traum-Auflösung, „part 2“, „follow for more“
