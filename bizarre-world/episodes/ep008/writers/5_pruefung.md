# EP008 – Prüfung vor der VO (A–D, I, G1 am Text), 14.12.2026

Geprüft: `1_idee.md` (Nr. 9), `1_wahl.md`, `2_story.md`, `3_hook.md` (Variante C), `4_skript.txt`, `4_vo_zeilen.md`, Transkript R15.
Gelaufen: `python3 playbook/check_script.py episodes/ep008/writers/4_skript.txt --seconds 95` = 0 FAIL, 0 WARN, 8 PASS.
Nicht gelaufen, weil vor der VO nicht möglich: `vo_luecken.py`, Render, Bild- und Tonprüfung. Zeichen „○“ = vor VO nicht messbar, zählt nicht.
Zeiten sind meine Rechnung aus 342 Wörtern bei 3,94 W/s, nicht gemessen.

## A. Idee
- ✔ A1 Regel-Test: 1_idee.md vermerkt 7 von 7 Punkten. Ich habe die Punkte nicht einzeln neu bewertet.
- ✔ A2 Zahl und Preis: „80“, Mitternacht, „you never come home“. Der Preis ist hart, aber bildlich kindgerecht.
- ✔ A3 Rätsel („why some trees whisper“) und Profiteur (reichster Mann, 112, Papier „79“, kauft jedes Jahr jüngere Urkunden) sind da.
- ✔ A4 Websuche steht in 1_idee.md („keine Dublette“). Ich habe sie nicht wiederholt.

## B. Hook
- ✔ B1 [auto] „In this town, when you turn 80, you become a tree.“ 11 Wörter, ohne „bizarre“.
- ✔ B2 V01 steht als erste Zeile, Plan 0,0 s. Nur auf dem Papier, Ton und Bild sind nicht prüfbar.
- ✔ B3 [auto] Zahl „80“ im ersten Satz, Preis bei ca. 3–7 s.
- ✔ B4 Bis ca. 9,2 s sind Regel (V01), Preis (V02) und offene Frage (V03 „Nobody knows why“) gesagt.
- ✔ B5 Plan in 3_hook.md stimmt (Torte „80“ ≥ 10 % Bildhöhe, Tiko vorn, Wirbel läuft, Kranfahrt bis 2,5 s, Figuren ≥ 120 px). Bewertet nur als Plan, das echte Frame 0 prüft der Prüfbogen.

## C. Erzähltext
- ✔ C1 [auto] 216 W/min bei 95 s (Median Referenz 155).
- ○ C2 Sprechanteil erst nach `post` messbar. Meine Rechnung: ca. 86,8 s Sprache plus ca. 7,2–9,9 s Satzabstände und 1,8 s Pausen = 89,8–92 %. Grenzwertig. Satzabstand hart bei 0,1 s halten, sonst rutscht es unter 90 %.
- ✔ C3 [auto] Median 6 Wörter. Der längste Satz ist V18 mit 16 Wörtern.
- ✔ C4 [auto] 5 Zitate (Obergrenze), dazu „Click“, „Bong“, „Whoosh“ und viele Zahlen.
- ✔ C5 Tiko erzählt, in den Sätzen stehen nur Rollen („Grandma“, „the richest man in town“). Namen stehen nur auf Requisiten.
- ✔ C6 Kein „…“ im Satz, Flüstern ausdrücklich ausgeschlossen (auch bei „whisper“).
- ✘ C7 3,9 W/s statt ≈ 3,0. Das ist die Nutzer-Vorgabe (Adam ×1,20, nach HANDOFF gemessen 3,94). Zuständig: keiner, bewusste Abweichung. Bei der Aufnahme das echte Tempo messen.

## D. Storytelling
- ✘ D1 95 s statt 110–140 s. Nutzer-Vorgabe 85–100 s geht vor, in 2_story und 4_vo_zeilen offen genannt. Zuständig: keiner.
- ✔ D2 Gags V04–V06 plus Profiteur V07–V09, alles bis ca. 24 s (25 %). Die Gags selbst enden bei ca. 20 s.
- ✔ D3 V10 „Except me.“ bei ca. 25 s.
- ✔ D4 [auto] Störung (V16 „One evening …“) bei 42 %.
- ✔ D5 [auto] Entdeckung (V23 „Then I noticed …“) bei 62 %.
- ✔ D6 Jede Saat wird gezeigt und zahlt sich aus: Tinte, Kerzen, Kinderbild, Opas Baum, Profiteur, „you keep one thing“ → Goldstock/Brille. Die Tabelle in 4_vo_zeilen stimmt. Ein Loch bei G1 unten.
- ✔ D7 Wendung (Familiengeheimnis mit verborgener Güte, Nebenstrang „Regel gegen sich selbst“) und Ende (Tränen-Twist, warm) sind benannt und anders als EP007.
- ✔ D8 [auto] Letzter Satz „She still talks too much.“ (5 Wörter). Keine Moral, kein Traum, kein „part 2“.

## G1 Weltlogik (nur am Text)
- ✔ Wendung stimmt rechnerisch. Echt 1942, Papier 1946 (lila „6“ über „2“). Vor vier Jahren (2022) hätte sie nach Papier 80 werden sollen, Tiko war 6. Heute 83 → am Sonntag 84, auf dem Papier 79 → 80. V11, V24, V25, V31 und V34 passen zusammen.
- ✔ Der Reiche ist logisch. Sein Papier sagt 79, die Regel wirkt um Mitternacht, er tauscht sonst kurz davor (V09). Weil er Omas Urkunde als Druckmittel hält, vergisst er seine (V29). Tiko warnt ihn (V28).
- ✘ **Loch 1 (Papier):** In V31 nimmt Tiko Omas Urkunde mit. Wenn die Regel das Papier im Archiv liest, müsste das etwas ändern. Wenn nicht, ist unklar, warum der Reiche sie als Druckmittel nimmt. Der Zuschauer fragt „warum nicht einfach das Papier behalten oder ändern?“. Dass der Reiche den Zettel nimmt, wird im Text nie begründet (V26–V27 nur „snatched her papers“, „She's just like me.“). Lösung z. B. eine Halbzeile („He wanted her secret, for money.“) und V31 Tiko legt die Urkunde zurück in die Schublade, statt sie mitzunehmen, damit V33 „You said ten.“ eine freie Entscheidung ist. **Zuständig: bw-story (Logik), dann bw-erzaehltext.**
- ✔ Klar für Neulinge: Regel V01, Preis V02, Papier-Trick V09, Alter V11, Motiv V14. Zwei kleine Stellen sind weich: V16 „brass plate“ (nur im Bild als Baumschild erklärt, Hook zeigt es in V02) und V32 „Change it again“ (ohne „papers“, kommt aus V21/V23). Beides verständlich, wenn das Bild trägt. Kein ✘.

## I. Tempo und Abdeckung
- ○ I1 Messung erst nach `post`. Siehe C2.
- ✘ I2 342 Wörter, 3,9 W/s statt 2,8–3,2. Gleiche Nutzer-Vorgabe wie C7. Zuständig: keiner. Die 3,2 W/s des Plans sind nicht erreichbar, solange Adam ×1,20 gilt.
- ○ I3 Die VO-Zeitleiste ist nur geschätzt. Echte Wortzeiten kommen erst mit `words.json`.
- ✔ I4 Genau zwei bewusste Pausen (nach V24, 0,8 s; nach V34, 1,0 s), beide im Skript mit Grund markiert.
- ✔ I5 Fast jede Zeile bringt etwas Neues. Dichte Folge, keine Füllsätze.
- ✔ I6 Der Text bringt Witz, Gedanken und Vorgeschichte (V08, V11, V14, V15, V25, V31). Reines Beschreiben steht nur in V30 („Whoosh, a tree“), kurz.
- ✔ I7 Anschlüsse: „So“, „Six days left“, „Two days left“, „Then“, „At home“, „On Sunday“. Keine Szene beginnt mit Stille.
- ✔ I8 Keine klassische Montage. Der Countdown 7 → 6 → 2 hat je eine eigene Zeile.
- ✔ I9 Zeitplan Shot/VO liegt in 4_vo_zeilen.md (geschätzt). Die Timing-Vorschau mit echter Stimme kommt später.

## Kindgerechtheit
- ✔ Baum werden ist kein Tod: „It doesn't hurt“, Schild, Fest, Oma flüstert weiter. Der Reiche wird nur zum Baum und bekommt keine Gewalt. Tiko bestechen/einbrechen ist ein kleiner Nachahmungspunkt, aber er scheitert und wird nicht belohnt. Trauer bleibt mild („teary“).

## Nähe zu R15 (Lüge = Stein)
- Gemeinsam: gleiche Satzform „In this town, …“, eine Regel verwandelt Menschen in Material, ein Gag-Katalog mit „Boom“-artigen Lautwörtern, eine Autorität wird von der eigenen Regel erwischt (R15 Bürgermeister, hier der Reiche), eine Person täuscht die Regel (R15 Papa, hier Oma und der Reiche).
- Anders: Auslöser ist ein Papier statt einer Lüge. Der Täter ist Oma, aus Liebe und nicht aus Geheimprojekt. Es gibt keinen Wissenschaftler und keine Heilung. Das Ende ist Verlust mit Wärme statt Wiedersehen. Die Auflösung (Oma nimmt die 4 Jahre, die Tiko sich gewünscht hat) hat kein Gegenstück in R15.
- Urteil: Die Nähe liegt im Rezept, das ist gewollt, aber nicht im Inhalt. Ein Zuschauer von R15 erkennt die Form wieder, nicht die Geschichte. Kein ✘. Eine Vorsicht: die Gag-Bilder „Boom, Statue“ dürfen nicht 1:1 wie R15 klingen (V05 „He made it to the sign.“ ist eigenständig).

## Zeigbar mit der Minifig-Engine (am Text, ohne Render)
- Vorhanden: `P_dog`, `P_cake` (Kerzen), `sets3.tree`, Auto (`yard3.car`), Partikel (`vfx`), Schilder und Inserts als Text.
- Aufwand, aber machbar: Kind schaukelt am Ast (V06), 84 kleine Kerzen lesbar (V34), Hand über Hand mit Stift (V33, G2-Abstand), Baum wächst im Innenraum (V30, Deckenhöhe J14), neues Park- und Archiv-Set. Die Limousine ist nur ein Auto mit Farbe.
- Kein Satz ist nicht zeigbar. Kein ✘, aber die 84 Kerzen und V06 als Risiko für den Prüfbogen (J8) vormerken.

## Zählung
- ✔ 32 (27 Regelpunkte A–D und I, dazu G1-Teilpunkte, Kindgerechtheit, Zeigbarkeit), ✘ 4, ○ 3.
- ✘ = C7, D1, I2 (drei beauftragte Abweichungen durch Nutzer-Vorgabe) und G1 (Loch 1, echter Mangel).
- ○ = C2, I1, I3 (vor der VO nicht messbar).

## Aufträge
1. **bw-story, danach bw-erzaehltext:** Loch 1 beheben (Warum nimmt der Reiche die Urkunde, und was ändert Tikos Mitnahme). Wortzahl danach neu mit `check_script.py` messen.
2. **Hauptsession/VO:** nach der Aufnahme `vo_luecken.py` laufen lassen (C2/I1/I3). Satzabstand 0,1 s.

## Nachtrag Koordinator (14.12.2026): G1 behoben
- V27 jetzt „She's just like me. I'll report her.“ Das ist das Motiv des Reichen: Er droht, die Fälschung zu melden. Dann würde das Papier berichtigt und Oma sofort ein Baum.
- In 9d (Bild) legt Tiko die Urkunde unverändert zurück in die Schublade „ROSE“, statt sie mitzunehmen. Die Regel liest das Archiv, und „Change it again.“ (V32) bleibt Omas freie Entscheidung.
- Geändert: `4_skript.txt`, `4_vo_zeilen.md`, `2_story.md` (Backups in `out/backup/`). check_script danach: siehe PROGRESS.
- ✘ C7, D1 und I2 sind Abweichungen, die der Nutzer selbst beauftragt hat (eigene Stimme Adam ×1,20, Laufzeit 85–100 s). Sie bleiben so.

