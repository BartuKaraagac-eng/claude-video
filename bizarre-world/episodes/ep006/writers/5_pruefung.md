# EP006 "The Weakest Human" Teil 2 - Prüfung vor der VO (REGELN A-D)

Stand 12.12.2026. Geprüft: 0_idee.md, 1_beats.md, 2_hook.md, 4_skript.txt, 4_check.txt.
Wirklich gelaufen: `python3 playbook/check_script.py episodes/ep006/writers/4_skript.txt --seconds 82` (erneut ausgeführt, 0 FAIL, 0 WARN, 8 PASS, wie in 4_check.txt).
Nicht gelaufen und nicht prüfbar vor der VO: echte VO-Dauer, F0, Aussprache, Pausen, Frame 0 im Bild, Websuche zu A4.
Vorgaben des Nutzers: Laufzeit 70-85 s (D1 gilt nicht), Cliffhanger "They have found you." (Ausnahme bei D7).
Ich habe 4_skript.txt nicht verändert.

## A. Idee
- ✔ A1 Regel-Test: Regel ist aus EP005 übernommen und unverändert ("levels only go down", Zero = vanish). Im Skript ist der Satz kürzer ("In this town, levels only go down."), keine Fachbegriffe.
- ✔ A2 Preis mit Zahl: "Hit zero, and you vanish." (Zahl 0, Verschwinden). Dazu 100/100/5 km und die Frist Mitternacht.
- ✔ A3 Rätsel und Profiteur: "Why is mine going up?" ist das Rätsel. Axel (50), Hund (12) und Bürgermeister (80) profitieren von der Regel, Tiko bricht sie über das Draufzahlen.
- ✔ A4 Nicht schon vorhanden: geerbt von EP005, die Regel ist dieselbe. In dieser Runde lief keine neue Websuche (kein Netz-Check durchgeführt).

## B. Hook
- ✔ B1 [auto] "In this town, levels only go down." hat 7 Wörter, kein "bizarre". Check PASS.
- ✔ B2 Das Skript beginnt mit der ersten VO-Zeile. Dass das erste Wort wirklich bei 0,0 s fällt, ist erst nach dem Zuschneiden der Adam-Spur prüfbar (Vorlauf entfernen).
- ✔ B3 [auto] Zahl und Gefahr in den ersten 15 % ("one", "zero", "vanish"). Check PASS.
- ✔ B4 Bis ca. 7 s (mit x1.25 ca. 6 s) stehen Regel, Preis und die offene Frage "So why is mine going up?".
- ✔ B5 Plan in 2_hook.md Variante B: Close Tiko, Abzeichen groß, Zahl rollt 79 -> 81, Kranfahrt bis 2,5 s. Lesbarkeit auf dem Handy erst am Vorschaubogen prüfbar.

## C. Erzähltext
- ✔ C1 [auto] 240 Wörter in 82 s = 176 wpm. PASS.
- ✔ C2 [auto] Sprechanteil geschätzt 88-90 %, aber nur geschätzt (Tempo Adam x1.25 unbekannt). Siehe Risiko Länge unten.
- ✔ C3 [auto] Median 5 Wörter. Der längste Satz hat 12 Wörter ("At sunrise, the ground spat me out next to his hat.").
- ✔ C4 [auto] 4 Zitate ("Pay your debt. Or stay.", "Overpaid. Plus nine.", "Your number moved!", "They have found you."). Zahlen reichlich. Lautwörter nur als SFX, das ist so gewollt.
- ✘ C5 Ich-Erzähler und ein Bild pro Satz sind erfüllt. Aber "Axel" ist ein Name, die Regel will Rollen. Außerdem verweisen "the same shove" und "Same milk" auf Teil 1 (siehe Z4). Zuständig: bw-erzaehltext.
- ✔ C6 Kein Flüstern, kein "..." im Satz, kein Gedankenstrich-Gestotter. Hook-Zeilen sind nicht geflüstert.
- ✘ C7 Stimme Adam ist eine tiefe Erwachsenenstimme, F0 deutlich unter 180-220 Hz. x1.25 hebt vermutlich das Tempo, nicht die Tonhöhe. Tempo (ca. 3 W/s) wird erreicht, "hell" kaum. Das ist Nutzervorgabe, also nur als bekanntes Risiko vermerken. Nach der VO messen. Zuständig: Hauptsession (Nutzer entscheidet über die Stimme).

## D. Storytelling
- D1 entfällt (Nutzervorgabe 70-85 s).
- ✘ D2 3-5 Beispiel-Gags zur Regel in den ersten 20 % (bis ca. 16 s): Der Text bringt keinen einzigen. Die Regel in Aktion (Rempler -> Zahl fällt) kommt erst bei Axel (ca. 55 s). Die Kehrseite-Gags stehen nur im Bild. Vorschlag: den roten Minus-Rempler aus Hook-Variante C (Mann stößt sich am Pfahl, 34 -> 33) in Frame 0 übernehmen (steht schon als Option in 2_hook.md) und zusätzlich 1-2 Kehrseite-Gags (EXIT/PAY FIRST, Schlange der grauen Figuren) fest im Bild einplanen. Zuständig: bw-hook (Bild-Gag im Hook), bw-story (Gag-Liste fest einplanen).
- ✔ D3 Außenseiter: "Mine was one." und "Me? Twenty-five." Tiko ist die Ausnahme der Regel.
- ✔ D4 [auto] Störung "Then one red window appeared." bei 22 %. PASS.
- ✔ D5 [auto] Entdeckung "Then I noticed something strange." bei 71 %. PASS.
- ✘ D6 Saaten: Hut, Axel, Hund, Schwester, Uhr und Frist zahlen aus. Aber (a) "?" wird im Text nie eingeführt, "My question mark became a ten" kommt aus dem Nichts, (b) die Schatten am Horizont und die sinkende "1" stehen nur im Bild, das "They" des Cliffhangers hat im Text keine Saat, (c) der Mechanismus "neue Tagesaufgabe in der Schule" (Liegestütze in der Kantine) wird nicht gesagt. Vorschläge unter "Änderungen". Zuständig: bw-erzaehltext (Text), bw-story (Beats).
- ✔ D7 Wendungsart benannt: "Schwäche wird Werkzeug" (1_beats.md), anders als Teil 1 ("Lücke im Wortlaut / Held ist die Ursache"). Ende-Typ: Cliffhanger wie Teil 1, bewusste Ausnahme auf Nutzervorgabe, im Ablauf als Triumph -> Kipp gebaut. Im QC-Bericht so vermerken.
- ✔ D8 [auto] Letzter Satz "They have found you." hat 4 Wörter, kein "part 2", kein "follow", kein Traum, keine Moral. PASS.

## Zusatzpunkte (Auftrag der Hauptsession)
- ✔ Z1 Zahlen-Konsistenz Hook <-> Skript: Hook-Bild 79 -> 80 -> 81, Text V18 "Fifty. Eighty-one. Past the mayor.", Bürgermeister 80, 99 bei "11:59". Das passt zusammen. Rechnung Fenster: 1 + 9 = 10, 10 + 15 = 25, 25 + 74 = 99. Axel 50 -> 49 (gleiche Ursache wie im Hook von Teil 1: Stoß = minus 1). Aufstieg ?->10->25->(50)->81->99 ist in Reihenfolge, Ursache und Zahl schlüssig. Das "?" steht im Skript für "Level 1 wurde zur Frage", siehe D6a.
- ✘ Z2 1_beats.md ist veraltet und widerspricht dem Skript: Beat 1 sagt 25 -> 26 -> 27, Beat 9 sagt "Abzeichen 50, 80", Beat 2 sagt Abzeichen "27". Das Skript und 2_hook.md sagen 79-81. Wer nach 1_beats.md Shots baut, baut falsche Zahlen. Zuständig: bw-story (Beat 1, 2, 9 und Saat 3 auf 79/80/81 angleichen, Fenster "+74" bleibt).
- ✔ Z3 Logik der Mechanik: "Pay extra" erklärt das Steigen, "Nobody else can see my windows -> nobody pays extra" erklärt, warum es in der Stadt nur nach unten geht. Das trägt. Kleine Lücke: Warum Level überhaupt fallen (Stoß, Sturz) wird nicht gesagt, ist aber aus Axel (Slip -> 49) ableitbar. Reicht.
- ✘ Z4 Verständlichkeit für neue Zuschauer, mehrere Stellen setzen Teil 1 voraus:
  1. V15 "tried the same shove" und "Same milk": ohne Teil 1 unklar. 
  2. V12 "next to his hat": "his" ist Zeilen zuvor ("No hat") und ohne Rückbezug. 
  3. V11 "question mark": nie eingeführt. 
  4. V15 "Axel": Name ohne Vorstellung. 
  5. V07/V08 "Or stay": unklar, was "stay" heißt. 
  6. "The man who vanished" (V05): neue Zuschauer haben ihn nur im Hook-Bild (Hut) gesehen.
  Zuständig: bw-erzaehltext.
- ✔ Z5 Sprechbarkeit: kurze Sätze, keine schweren Wörter, Kommas nur an Atempunkten. Zeitraster passt zu den Beat-Fenstern (Hook ca. 7 s, Kehrseite endet ca. 19 s, Mechanik ca. 38 s, Rückkehr ca. 48 s, Axel ca. 59 s, Entdeckung ca. 66 s, Aufstieg ca. 77 s). Das ist gerechnet mit 2,93 W/s effektiv, nicht gemessen. Risiko: sehr dicht, Beat 8 hat 21 Wörter in ca. 6 s und Beat 10 hat 13 Wörter in 5-6 s, wo der Glockenschlag und die Stille vor "They have found you." Luft brauchen. Wenn Adam bei x1.25 nur 2,9 W/s schafft, werden es ca. 83 s plus Pausen, also über 85 s. Vorschlag: auf ca. 225 Wörter kürzen (siehe unten). Credits: ca. 1.340 Zeichen Text plus Tags. Die Folge wird vom Nutzer selbst erzeugt, Hinweis nur zur Info.
- ✔ Z6 Keine Begriffe der Vorlage ("Shadow Monarch", "Solo Leveling", "Daily Quest", "Penalty Zone", "Arise") und kein "bizarre" im Text (gesucht, 0 Treffer).

## Zählung
✔ 23, ✘ 6 (C5, C7, D2, D6, Z2, Z4). D1 entfällt. Die ✘ bei C7 ist ein bekanntes Risiko der Nutzervorgabe (Stimme), kein Fehler im Text.

## Konkrete Änderungsvorschläge (Wortlaut für bw-erzaehltext, ohne Anspruch auf Endfassung)
Ziel: Teil-1-Bezüge lösen, "?" und "They" säen, auf ca. 225 Wörter bleiben.

1. V01 Hook: "Mine was one." -> "Mine was level one." (+1 Wort, "one" allein kann auch "einer von ihnen" heißen).
2. V04 vorn: "Last night, my level turned into a question mark." (neu, 9 Wörter) direkt vor "Then my floor swallowed me." Dafür streichen: "Lost levels rained down like coins." (-6, bleibt als reiner Bild-Gag) und "Gray." in V05 ("Level zero. No hat." reicht, -1).
3. Saat "They": nach V05 oder in V04 ein Satz, 4-5 Wörter, z. B. "Dark shapes watched from far away." Oder rein im Bild lassen, dann aber im Beat-Plan als Pflicht-Shot (1 s Horizont, 2 Mal wiederholen: bei Kehrseite und bei der sinkenden "1" in Beat 7). Sonst hat der Cliffhanger kein Fundament für neue Zuschauer.
4. V07/V08: "Pay your debt. Or stay." -> "Pay your debt, or stay here." (+1).
5. V12: "next to his hat" -> "next to the vanished man's hat." (+2).
6. V15 Axel entkoppeln: "At school, the bully, level fifty, shoved me. I didn't move." und "He threw milk, but I was already down, doing push-ups." Dann braucht kein Satz Teil 1. Das Wort "Axel" bleibt im Bild und in den Untertiteln aus dem Spiel, wenn gewünscht (C5).
7. Tagesaufgabe in der Schule: "A new window: more push-ups." (5) vor der Milch, oder im Bild fest zeigen (Zähler 1600/100). Ohne das wirkt die +15 wie Zufall.
8. V17 straffen (Beat 8 ist zu dicht): "Then I noticed something strange. Nobody else could see my windows. So nobody pays extra. That's why it only goes down." -> "Then I noticed something strange. Nobody else sees my windows. So nobody pays extra." (-6) Die Schlussfolgerung "only goes down" ist schon in V11 gesagt und kann im Bild als Zeigeschwenk (Schulhof, fallende Zahlen) stehen. Alternative: "That's why it only goes down." behalten und dafür in V18 "on purpose" streichen.
9. V20: "At 11:59, I hit ninety-nine." -> "One minute to midnight. Ninety-nine." (7 Wörter, ElevenLabs liest "11:59" sonst ggf. als Uhrzeit oder Zahl unsicher). V22 bleibt "Then the clock struck midnight."
10. Beat 10 Luft: mindestens 0,6 s Stille nach V22 und vor V23, Glockenschlag als SFX. Nach "They have found you." Schnitt auf Schwarz ohne Nachhall.
11. V14: Tag "imitating a little girl" mit Adam vermutlich nicht stimmig. Besser "[excited, high-pitched]" oder das Zitat ohne Imitation lesen und nur im Bild/Untertitel der Schwester zuordnen.
12. 1_beats.md angleichen (Z2): Beat 1 und 2 auf 79 -> 80 -> 81 und Bürgermeister 80, Beat 9 auf 50, 81, 99.
13. D2: im Hook-Bild Frame 0 den roten Rempler (Variante C) übernehmen, damit die Regel schon im ersten Bild als Gag erscheint.

Summe der Wortänderungen: ca. -6 -1 -6 +9 +1 +2 +5 -6 +2 ≈ 0 bis +5, also mit Kürzungen in V13 ("my sister dropped her spoon", zeigbar) und V18 ("my dog beside me, my sister counting" -> "dog beside me") rund 225-230 Wörter. Danach `check_script.py` erneut ausführen.

## Offene Punkte nach der VO
- Echte Dauer messen. Muss 70-85 s einhalten, Sprechanteil und Pausen (C2) per `vo-qc`.
- F0 und Tempo (C7) messen.
- Aussprache (Sit-ups, Eighty-one, Overpaid) ungeprüft.
