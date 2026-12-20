# EP005 Teil 1 "The Weakest Human" – Prüfung vor der VO (REGELN A–D)

Geprüft: 0_idee.md, 1_beats.md, 2_hook.md, 4_skript.txt, 4_check.txt, playbook/REGELN.md, ideen/IDEEN.md, storytelling/STORYTELLING.md.
Wirklich gelaufen: `check_script.py 4_skript.txt --seconds 75 / 80 / 85` (selbst ausgeführt, Ergebnis unten).
Nicht gelaufen und nicht behauptet: Websuche (A4), VO, Render, Vorschaubogen. Zeichen: ✔ erfüllt, ✘ nicht erfüllt, – vor der VO nicht prüfbar oder bewusste Ausnahme.

Automatik-Lauf: 75 s = 8 PASS, 80 s = 8 PASS (148 wpm), 85 s = 1 FAIL (139 wpm). Das Skript hat 197 Wörter. Der Check bewertet ab 140 wpm als PASS, REGELN C1 verlangt 150.

## A. Idee
- A1 ✔ Regel-Test 1, 2, 3, 5, 6 erfüllt: ein Satz mit 9 Wörtern, Zahlen über den Köpfen, Preis Verschwinden, Bürgermeister Lv.80 profitiert, Tiko Lv.1. Test 4 (Rätsel) ist schwach, siehe A3. Test 7 (baubar) ist aufwendig: Menge, Partikel, Hund und Portal sind Neubau.
- A2 ✔ Preis ist Verschwinden bei Level 0, im Hook mit Zahl und Bild gezeigt, am Ende mit Frist 00:00.
- A3 ✘ Wer profitiert, ist klar (hohe Level sind beliebt). Ein Rätsel steht aber nirgends im Text: Es wird nie gesagt oder gefragt, warum Level sinken. Nur "Guess who's next?" ist offen. Vorschlag: eine Zeile wie "Nobody knows what makes it drop." (V02 oder V04, +6 Wörter, anderswo eine Zeile kürzen). Zuständig: bw-ideen, Umsetzung bw-erzaehltext.
- A4 – Es gibt keine Belege für eine Websuche in den Dateien, und ich habe selbst keine gemacht. Zahl über dem Kopf und Level-Regel sind außerdem ein bekanntes Muster, auch die Quest-Zahlen stehen nah an einem fremden Werk (siehe Rechts-Hinweis unten). Zuständig: bw-ideen (kurze Suche nachholen und Ergebnis in 0_idee.md notieren).

## B. Hook
- B1 ✔ "In this town, everyone is born with a level." Das sind 9 Wörter, ohne "bizarre". Auto-Check PASS.
- B2 ✔ Auf Skriptebene beginnt V01 beim ersten Wort, laut 2_hook.md bei 0,0 s, ohne Titel und ohne Stille. Der Zeitpunkt im Audio ist erst nach der VO prüfbar.
- B3 ✔ "zero" und "one" stehen in den ersten 15 % (Auto-Check PASS), die Zahl "1" im Bild ab Frame 0.
- B4 ✔ Regel (V01), Preis (V02), offene Frage (V03 "Guess who's next?") liegen bis ca. 9,5 s.
- B5 ✔ (nur Plan) Frame 0 mit Mann und "1" (≥ 22 % der Bildhöhe) und Totale bei 2,4 s sind geplant. Gerendert und am Handy geprüft ist nichts. Vorschaubogen steht aus.
- Zusatz Ohne Ton: Der Hook ist ohne Ton lesbar (Zeh, 1 zu 0, Zerfall, Hut). "Es geht nur nach unten" ist im Bild nicht zu sehen. Vorschlag: roter Pfeil nach unten am Flip oder SILENT_CAPTION "ONLY DOWN". Zuständig: Hauptsession/Shots.

## C. Erzähltext
- C1 ✘ Bei 80 s sind es 148 wpm, REGELN verlangt ≥ 150. Bei 85 s sind es 139 wpm, der Check meldet FAIL. Bei 75 bis 78 s passt es (158 bis 152). Vorschlag: Zielzeit auf 75 bis 78 s setzen (siehe Längenanalyse) oder +5 bis 8 Wörter. Zuständig: bw-erzaehltext.
- C2 – Sprechanteil ist vor der VO nicht prüfbar. Rechnung: 197 Wörter bei 2,7 Wörtern/s sind 73 s Sprechzeit, das sind 91 % von 80 s, ohne Luft für Cliffhanger-Pause und SFX-Momente ("Slam!"). Bei 2,4 Wörtern/s (bisheriger Wert) wären es 82 s reine Sprechzeit. Das sprengt 85 s.
- C3 ✔ Median 5 Wörter, der längste Satz hat 11 Wörter (Auto-Check PASS).
- C4 ✔ Vier Zitate ("Bless you!", Quest-Fenster, "Nice level, loser.", rote Meldung) plus Lautwörter (Thud, Splash, Slam) und Zahlen.
- C5 ✘ Ich-Erzähler und Rollen (mayor, sister, dog) passen. "Axel" ist ein Name, aber von der Vorgabe so gewollt, daher kein Fehler. Zwei Sätze tragen kein eigenes Bild: V07 "Me? The weakest human in town." wiederholt V03 "Mine is level one." fast wörtlich (G6: eine Info einmal erzählen), und "He knows it." braucht das Hundegesicht als Bild. Vorschlag: V07 streichen oder zur Pointe umbauen, z. B. "Me? Level one. Dead last." Das spart auch Zeit. Zuständig: bw-erzaehltext.
- C6 ✔ (mit Auflage) Der Hook wird nicht geflüstert. V11 trägt das Tag "[hushed but clear]". Das ist im Spind begründet, muss aber in VO_INTENT stehen. Kein "…" im Text.
- C7 – Stimme und Tempo sind vor der VO nicht prüfbar. Risiko: Das Ziel 3 Wörter/s ist nötig, damit 197 Wörter in 80 s passen. Das Ziel-Tempo muss beim Generieren gesetzt werden.

## D. Storytelling
- D1 – Die Regel verlangt 110 bis 140 s, die Nutzervorgabe 75 bis 85 s. Das ist eine dokumentierte Ausnahme (1_beats.md nennt sie). Siehe Längenanalyse.
- D2 ✔ Gags in den ersten ca. 20 %: Niesen mit "Bless you!", Hund "He knows it.", Schwester Lv.27 (Zunge im Bild), Tiko "weakest human". Im Text stehen nur 2 Gags, die weiteren (Ampel, Hund auf Tikos Platz, Tür) sind nur in der Gagliste. Die Shots müssen mindestens 3 sichtbar umsetzen. Zuständig: Hauptsession/Shots.
- D3 ✔ "Mine is level one." und "Me? The weakest human in town." machen Tiko zum Außenseiter.
- D4 ✔ (mit Auflage) Auto-Check PASS bei 39 %, getroffen wird "That day" (Axel startet das Mobbing). Der Treffer ist ein Keyword-Treffer. In 1_beats.md heißt die Quest "Störung" und Axel "Mobber". Die Beschriftung ist uneinheitlich. Vorschlag: In 1_beats.md Axel als Störung, Quest als Entdeckung benennen. Zuständig: bw-story.
- D5 ✔ "I noticed a blue glow" bei 58 % (Auto-Check meldet 56 %, der Wert liegt im Fenster 50 bis 85 %).
- D6 ✘ Mehrere Saaten tragen nicht oder widersprechen sich:
  1. Logikloch, Ursache des Levelverlusts: Ein Zeh-Stoß reicht, um Lv.1 auf 0 zu setzen. Axel schubst, übergießt und sperrt Tiko (Lv.1) ein, ohne dass sich etwas ändert, und der Text sagt nie, warum. Das bricht G1 (gleiche Ursache, gleiche Wirkung). Vorschlag: eine Ursache festlegen. Variante A: Das Level sinkt nur durch "Pech", nie durch Schläge ("Hits don't count. Bad luck does."). Das passt aber nicht zu einem Zeh-Stoß. Variante B: Der Hook-Mann stolpert nicht, er gibt auf, und Tiko hält durch. Variante C: Die Ursache bleibt absichtlich unbekannt ("Nobody knows what makes it drop") und Tikos Badge zittert bei jedem Treffer, hält aber (bleibt auf "1"). Das liefert zugleich das Rätsel aus A3. Zuständig: bw-story.
  2. Tikos Cap ist als Saat nicht gepflanzt. Die Beats bringen sie erst im Beat 6 als Echo zum Hut. Außerdem trägt ein Kind im Bett keine Cap. Vorschlag: den Controller nehmen. Er wird bei "I had games to play." gezeigt und bleibt auf der Matratze liegen. Alternativ Cap früh zeigen (H03, H05). Zuständig: bw-story, Shots.
  3. Das Gemälde (Beat 2, 1,5 s, ohne Wort) zahlt im 0,5-s-Insert mit leuchtenden Augen aus. Das ist als Saat für Teil 3 akzeptabel, aber nur lesbar, wenn Beat 2 es scharf zeigt und es in der Totale identisch aussieht. Zuständig: Shots.
  4. Der Hund ist sauber gepflanzt (Lv.12 selbstgefällig, winselt, beißt in den Hoodie). Eine Unstimmigkeit: Die Beats schreiben, die Schwester sieht das Fenster nicht. Das steht im Text nicht. Wenn der Hund es sieht, ist "nur für mich" falsch. V11 sagt zum Glück nur "a blue glow". Ob der Hund es sieht, ist ein Rätsel für Teil 2 und kein Fehler.
  5. Widerspruch am Ende: Das Badge zeigt "?", der letzte Satz sagt aber "exactly one level left", also eine genau bekannte Zahl. Das hebt den Cliffhanger auf. Vorschlag (≤ 10 Wörter): "My level? A question mark. And I was still falling." (10 Wörter) oder "Level one had become a question." Zuständig: bw-erzaehltext (und Abgleich mit bw-story).
  6. Wendung "Level kann nur sinken": Der Text sagt "It only goes down" und beweist es per "?". Die Quest impliziert Aufstieg (Teil 2). Das ist kein Bruch, solange Teil 1 "Aufstieg" nicht ausspricht. ✔.
- D7 ✔ Wendung (Lücke im Wortlaut plus Held ist die Ursache) und Ende-Typ (Cliffhanger mit neuer Bedrohung) sind benannt. Beide Begriffe stehen in STORYTELLING.md, und EP004 endete anders (Erlösung plus Gag).
- D8 ✔ Kein verbotenes Ende, der letzte Satz hat 6 Wörter (Auto-Check PASS). Kein "part 2", kein "follow".

## Längenanalyse 75 bis 85 s
- 197 Wörter: bei 3,0 Wörtern/s sind es 66 s Sprechzeit (Gesamt ca. 74 bis 76 s), bei 2,7 sind es 73 s (Gesamt ca. 80 s), bei 2,4 (EP003/EP004-Niveau) sind es 82 s Sprechzeit, also ca. 90 bis 95 s Gesamt und damit zu lang.
- Ergebnis: Das Skript passt für 75 bis 85 s nur bei Tempo ≥ 2,6 Wörtern/s. Das ist nach der VO neu zu messen. Falls die VO langsamer wird, zuerst V07 und V15 straffen (je 5 bis 8 Wörter). Kürzen auf ca. 185 Wörter schafft Reserve für Cliffhanger-Pause und SFX-Slots.
- ElevenLabs-Restguthaben (laut HANDOFF/Vorgabe ca. 85 Zeichen) reicht für keine VO. Der Text hat ca. 1000 Zeichen. Die Stimme ist bis 27.12. nicht erzeugbar. Das ist kein Regelverstoß, nur Terminrisiko. Entwurf mit SILENT_CAPTIONS, wie in der Vorgabe.

## Eigenständigkeit gegenüber fremden Werken
- Meldungstext ✔ "TIME IS UP. YOUR DEBT IS DUE. WE ARE COLLECTING." ist eigener Wortlaut. Keine Übernahme von "Daily Quest failed / Penalty initiated".
- Strafzone ✔ Es gibt eine Schuld und ein Portal, keine benannte Strafzone, keine Begriffe der Vorlage ("Arise", "Shadow Monarch" fehlen).
- Hinweis (kein Verstoß, aber Risiko): Das blaue Fenster mit Tagesaufgabe (100 Sit-ups, 100 Liegestütze, Lauf) liegt sehr nah an der bekannten Vorlage. Die Zahlen stammen aus der Nutzervorgabe. Wenn wir weiter abrücken wollen, ändern wir eine Zahl oder die Übung, z. B. "100 sit-ups, 100 push-ups, 5 km" auf "50 sit-ups, 50 push-ups, 3 km" oder eine andere Übung (Seilspringen). Entscheidung beim Nutzer, Vorschlag an bw-story.

## Zählung
✔: A1, A2, B1, B2, B3, B4, B5, C3, C4, C6, D2, D3, D4, D5, D7, D8 = 16
✘: A3, C1, C5, D6 = 4
– (nicht prüfbar oder Ausnahme): A4, C2, C7, D1 = 4

## Zuständigkeit der ✘
- A3: bw-ideen (Rätsel-Zeile), bw-erzaehltext (Einbau).
- C1: bw-erzaehltext (Zielzeit oder Wortzahl).
- C5: bw-erzaehltext (V07 streichen oder umbauen).
- D6: bw-story (Ursache des Levelverlusts, Saat Controller statt Cap), bw-erzaehltext (letzter Satz), Hauptsession/Shots (Gemälde, Saat sichtbar).

TEXT-FREIGABE: NEIN
