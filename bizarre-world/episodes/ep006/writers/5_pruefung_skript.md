# EP006 Teil 2 "The Weakest Human" – Prüfung Skript vor VO (REGELN A–D)

Geprüft: `0_idee.md`, `1_beats.md`, `2_hook.md`, `4_skript.txt` (V3).
Gelaufen: `python3 playbook/check_script.py episodes/ep006/writers/4_skript.txt --seconds 72` -> 0 FAIL, 0 WARN, 8 PASS (208 Wörter, 173 wpm, Median 4, 3 Zitate, Störung 25 %, Entdeckung 82 %, letzter Satz 7 Wörter).
Zusätzlich gelaufen: Wortzählung per Skript (Satzmedian, Längster Satz 9) und Suche nach verbotenen Begriffen (Solo Leveling, Shadow Monarch, Daily Quest, Penalty Zone, Arise, quest, Markennamen, bizarre, Flüstern, "..."): kein Treffer im VO-Text.
Nicht gelaufen: E–F, Render-Abgleich, Aufnahme, Websuche (A4), Sichtung der gerenderten E01–E04 (B5).

## A. Idee
- ✔ A1 Regel (Teil 1, unverändert): ein Satz, 9 Wörter, sofort sichtbar, Preis, Rätsel, Profiteur, Außenseiter und baubar sind aus Teil 1 übernommen und im Skript wieder da.
- ✔ A2 "hit level zero and you vanish": Verschwinden bei Null, Zahl im Satz.
- ✔ A3 Rätsel "Nobody comes back to say where." und der Bürgermeister (Lv.80), der als Verwalter die Zahlen setzt.
- – A4 Nicht geprüft (keine Websuche gelaufen). Teil 2 einer eigenen Reihe, Risiko gering, aber ungeprüft.

## B. Hook
- ✔ B1 Erster Satz "In this town, hit level zero and you vanish." 9 Wörter, kein "bizarre" (check_script PASS).
- ✔ B2 V01 ist auf 0,0 s geplant, kein Titel. Nur Textplan geprüft, die Aufnahme gibt es noch nicht.
- ✔ B3 "zero", "vanish", "level zero" in der ersten Zeile (check_script PASS).
- ✔ B4 Bis 9,8 s: Regel (V01), Rätsel (V02), Frage "So what am I?" (V04).
- – B5 Nicht geprüft: E01–E04 habe ich nicht angesehen. Der Plan (Fall aus dem Riss, Abzeichen flackert, Kranfahrt) passt zur Regel.

## C. Erzähltext
- ✔ C1 173 wpm bei 72 s (check_script).
- ✘ C2 Sprechanteil: 208 Wörter in 72,5 s bei ca. 3 Wörtern pro Sprechsekunde sind ca. 96 % Sprechen, ohne Luft. Rechnet man gegen die Fenster aus `1_beats.md`, laufen Tag 2 bis Tag 5 über: 30 Wörter (ca. 10 s) in 7,7 s (31–38,7 s). Die Montage ist kaum zu halten, ohne dass die Stimme die Bilder überholt. Zuständig: bw-erzaehltext.
  - Fix: Kürzen wie in der Fassung unter C3 (ca. 202 Wörter), außerdem nach der Aufnahme die Fenster der Montage an die gemessene VO anpassen (Hauptsession/Shots).
- ✘ C3 Satzmedian ist 4 Wörter. REGELN C3 verlangt 5–8. check_script lässt ab 4 durch ("under 4 sounds choppy"), die Regel nicht. 18 von 49 Sätzen haben höchstens 3 Wörter. Zuständig: bw-erzaehltext.
  - Fix (Satzmedian 5,0, 202 Wörter), Wortlaut:
    - "Well, it's here, and it's crowded."
    - "But I wasn't zero, so what am I?"
    - "All badges: zero. I ran."
    - "I tripped and my cap flew off."
    - "I landed by my controller, and one blue window came back."
    - "Day three: rain, puddle, five." (statt "Day three, I slipped in a puddle. Five.")
    - "Day five, I couldn't lift a spoon, so my sister fed me for "one dollar.""
    - streichen: "Still two." und "The dog held my feet." (beide sind im Bild zu sehen)
    - "One red line said "Anomaly." It had my name on it."
    - alle anderen Zeilen unverändert.
- ✔ C4 Drei Zitate ("One dollar.", "Bless you.", "Anomaly."), viele Zahlen. Lautwörter laufen laut Beats bewusst nur als SFX.
- ✔ C5 Ich-Erzähler, ein Bild pro Satz. "Axel" ist ein Name, steht aber so schon in Teil 1.
- ✔ C6 Kein Flüstern, kein "..." im Satz. "low" in V15/V16 meint tief, nicht geflüstert.
- ✘ C7 Zwei Probleme. (1) Das Skript braucht fast genau 3,0 Wörter pro Sprechsekunde im Mittel, ohne Reserve. Adam x1,25 ist ungeprüft. (2) Adam ist tief (REGELN: hell, F0 um 180–220 Hz). Das ist eine Vorgabe des Nutzers, nicht änderbar. Zuständig: Hauptsession.
  - Fix: Ein Probesatz (V01, ca. 9 Wörter) mit Adam x1,25 messen, Ziel unter 3,0 s. Dann erst alles aufnehmen. Wenn die Tempo-Messung ≥3,3 Wörter pro Sekunde ergibt, V15/V16 straffen.

## D. Storytelling
- ✔ D1 Laufzeit 72 s ist die Nutzervorgabe (65–75 s), bewusste Abweichung von 110–140 s.
- ✘ D2 In den ersten 20 % (bis 14 s) gibt es keine Beispiel-Gags zur Regel. Es gibt nur zwei trockene Zeilen ("And it's crowded.", "I said thanks. To a monster."). Die Gags liegen in der Montage ab 43 %. Die Regel selbst wurde in Teil 1 gezeigt. Zuständig: bw-story. Nach Nutzerbrief vertretbar.
  - Fix: nichts ändern. Im QC-Bericht als bewusste Abweichung stehen lassen. Alternativ in V01-Bild E01 nichts anfassen, der Rest ist gerendert.
- ✔ D3 "But I wasn't zero" und "dead last": Tiko ist der Außenseiter der Regel.
- ✔ D4 Störung bei 25 % (check_script). Der eigentliche Bruch "Levels don't go up here" liegt bei ca. 39 %, auch im Fenster 20–45 %.
- ✔ D5 "Then I noticed ..." bei 82 % (check_script), unter 85 %.
- ✘ D6 Saat "Null-Abzeichen": V05 sagt nur "All zeros." Das Wort "badge" fehlt, und die Null-Overlays sind in den fertigen E03/E04 laut Beats noch nicht drin. Ohne sie versteht niemand "zeros", und der Schluss "65 -> 0" zahlt nichts aus. Zuständig: bw-erzaehltext (Wortlaut), Hauptsession/Shots (Overlay).
  - Fix Wortlaut: "All badges: zero. I ran." (statt "All zeros. I ran.").
  - Fix Bild: Null-Overlay (grau, gesprungen) in E03/E04 oder 1,2-s-Insert vor dem Sprint einbauen, Schrift ≥ 44 px.
  - Übrige Saaten bezahlt: Controller, blaues Fenster, Hund, Schwester, Axel, Niesen ohne "Bless you".
  - Hinweis: Tag 7 mit 13 und Tag 12 mit 28 weichen von den Zahlen im Nutzerbrief (12, 27) ab, damit der Überholmoment stimmt (Hund 12, Schwester 27). Das ist logisch richtig, dem Nutzer aber sagen.
- ✘ D7 Wendungsart ist benannt ("Der Wächter ist schuld", anders als Teil 1). Der Ende-Typ ist aber wieder ein Cliffhanger mit neuer Bedrohung wie in Teil 1, die Regel verlangt "anders als in der letzten Folge". Die Beats vermerken das selbst ("Triumph kippt"). Zuständig: bw-story. Nutzervorgabe.
  - Fix: nicht änderbar. Im QC-Bericht ehrlich als Abweichung nach Nutzerbrief führen.
- ✔ D8 Kein Traum, keine Moral, kein "part 2", kein "follow". Letzter Satz "He only had to change one number." hat 7 Wörter.

## Ergebnis
- ✔ 16 | ✘ 6 | – 2 (nicht geprüft: A4, B5)
- ✘: C2, C3, C7, D2, D6, D7. D2 und D7 sind Nutzervorgaben, C7 teils (Stimme Adam).
- Erst nach Fix von C2/C3/D6 aufnehmen. Den Probesatz (C7) zuerst messen.
