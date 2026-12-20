# EP008 „Mit 80 wird man ein Baum“ – Hook, 0–10 s (bw-hook, 14.12.2026)

**Grundlage:**
- `playbook/REGELN.md` B, `playbook/hook/HOOK.md`
- `writers/1_idee.md` Nr. 9, `1_wahl.md`, `2_story.md`: Beats 1–2 und Weltlogik sind gesetzt.
- `playbook/check_script.py` (Regex für Marker und Einsatz).

## Rahmen

- **Tempo:**
  - Adam ×1,20, also ≈ 3,9 Wörter pro Sprechsekunde, 0,15 s zwischen den Sätzen.
  - Damit passen 30–36 Wörter in 10 s. Zeile 1 (11 Wörter) ist bei ≈ 2,8 s fertig.
  - Zum Vergleich steht bei jeder Variante die Dauer bei 160 Wörtern/min. Dort wären alle drei Varianten zu lang (siehe Kurzfassung unter „Empfehlung“).
- **Inhalt aus 2_story, Beat 2:**
  - Mitternacht, es tut nicht weh, ein Gegenstand bleibt.
  - Rätsel: „Warum flüstern manche Bäume nachts?“, gelöst in B10c.
  - Die Varianten unterscheiden sich in Ton, Preis und Bildfolge, nicht im Inhalt.
- **Vermieden:**
  - „One night“, „one day“, „that day“: Diese Wörter sind die Marker für die Störung in `check_script`.
  - „I noticed“, „I realized“.
  - „Except“: Das Wort gehört zu Beat 4.
  - „bizarre“, Level, Status-Fenster.
- **B3 [auto]:** Im VO-Prompt „80“ als Ziffer schreiben, dann greift die Regex `\d`. Variante C enthält zusätzlich „never“.
- **Folge für Beat 3:**
  - Alle Varianten enden bei 9,2–9,5 s statt bei 8,0 s.
  - Beat 3 verschiebt sich um 1,2–1,5 s. Das gleicht bw-erzaehltext in den Gags aus (Reserve vorhanden), der Korridor von 90–98 s bleibt.

## Gemeinsame Basis Frame 0 (aus 2_story, für alle drei Varianten)

- **Ort und Licht:**
  - Mitternachtsfest im Park, Licht warm-gold.
  - Lichterketten nur als `vfx.glow`.
  - 4–6 Punktlichter: Kerzen, Wirbel, 2 Laternen.
- **Halbnah bei 0,0 s, auf dem Handy lesbar (B5):**
  - Der alte Nachbar (weißes Haar) steht hinter einem Tisch mit Torte und dicken Zahlkerzen **„8“ „0“**.
  - Die Kerzen sind ≥ 10 % der Bildhöhe, in der oberen Bildmitte, leuchtend.
  - An seinen Schultern sprießen schon Zweige (Requisit mit `owner` = Figur, nicht in `mfig`).
  - Der Blätterwirbel (grün-gold, `vfx.particles` swirl/`emit_disk`) läuft schon auf Hüfthöhe. Das Gesicht ist bei Frame 0 noch frei.
- **Tiko:**
  - Steht vorn links an der Tischecke in **derselben Tiefe wie die Torte** (≤ 3 Einheiten Unterschied), damit „80“ trotz Schärfe auf Tiko scharf bleibt (J9).
  - Steht zu ¾ zur Kamera (J2), die Arme am Körper, er klatscht nicht.
  - Die Schwester neben ihm klatscht.
- **Hintergrund:**
  - 2–3 Personen-Bäume mit Messingschild „· 80“.
  - Im Geäst hängen nur starre Gegenstände: Hut, Brille, Stock, Koffer. **Keine Schals** (Engine-Punkt 13; 2_story B1 nennt Schals, die bitte streichen).
  - Statisten klatschen, jede Figur mit eigenem Namen und eigener Lebendigkeit (J3). Die Sichtlinie Kamera → Tiko/Torte bleibt während der ganzen Fahrt frei (J4).
- **Kamera:**
  - 0,0–2,5 s Kranfahrt hoch und zurück in die Totale, etwa 40° von oben, keine Draufsicht.
  - Der Wirbel steht dann als Säule in der Bildmitte, rundherum Reihen runder Kronen mit glänzenden Schildern und Gegenständen.
  - Nicht zu weit fahren (Fehler im 19-s-Test): Figuren ≥ 120 px, der neue Baum klar lesbar.
- **Verwandlung:**
  - Bei ≈ 2,2 s ist der Wirbel am dichtesten. Die Figur wird geschnitten.
  - Auf das Wort „tree“ (≈ 2,6–2,8 s) wächst der Baum von 0,2 auf 1,0. Holz-Knarren mit weichem Aufsetzen, Musik-Cue `hit`.
  - Blätter statt Rauch, Wachstum statt Leere: kein POOF.
- **Ton:**
  - Das erste Wort fällt bei 0,0 s (B2).
  - Fest-Atmo mit Klatschen und Murmeln ab Frame 0, dazu ein steigendes Blätterrauschen.

---

## Variante A – „Sachlich mit Hut“ (nah am Platzhalter in 2_story, trocken)

| Zeile | Text (EN) | Wörter | Zeit @3,9 W/s |
|---|---|---|---|
| 1 Regel | In this town, when you turn 80, you become a tree. | 11 | 0,00–2,82 |
| 2 Mechanik + Zahl | At midnight. It doesn't hurt, and you keep one thing. He kept his hat. | 14 | 2,97–6,86 |
| 3 Rätsel | But nobody knows why some trees whisper at night. | 9 | 7,01–9,32 |

**Summe:** 34 Wörter, ≈ 9,3 s bei 3,9 W/s. Bei 160 Wörtern/min wären es ≈ 13,4 s.

**Bild:**
- **F0 (0,00–2,95):** Basis, gerade Kranfahrt hoch und zurück.
- **S2 (2,95–5,80), „At midnight. It doesn't hurt, and you keep one thing.“:**
  - Insert Parkuhr am Laternenmast, Zeiger auf **12**, Glockenschlag auf „midnight“. Die Zeiger sind Stäbe, Helfer wie die Wanduhr im Archiv.
  - Danach schwenkt die Kamera hinab: Die neue Krone wiegt sanft (Sinus), die Frau des Nachbarn legt lächelnd die Hand an den Stamm, die Menge klatscht.
- **S3 (5,80–6,95), „He kept his hat.“:**
  - Nah: Der Hut fällt aus den letzten Blättern auf einen Ast und wippt.
  - Darunter schraubt eine Hand das Schild **„WALTER · 80“** an. Der Name ist ein Platzhalter und steht nur auf dem Requisit.
- **S4 (6,95–9,35), Zeile 3:**
  - Nacht-Allee, kühles Licht, langsame Fahrt nach vorn.
  - Eine Krone zittert und schimmert: Sinus mit eigener Phase, einzelne Blätter lösen sich, leichter **goldweißer** Glow. Kein Lila, das gehört nur Oma.
  - Die anderen Bäume stehen still.
  - Ein Hundebesitzer bleibt stehen und horcht mit schiefem Kopf.
  - Klein auf der Bank darunter, von hinten: eine lila Gestalt mit Thermoskanne (Oma, unkommentiert). SFX `whisper_leaves`.

**Prüffragen:**
1. ✔ Regel nach 2,8 s nacherzählbar, ein einziges Bild: 80 → Baum.
2. ✔ 80, Uhr 12, „one thing“, Schild „· 80“. **Aber:** Der Preis bleibt weich. „It doesn't hurt“ nimmt den Einsatz eher heraus.
3. ✔ Das Flüster-Rätsel wird in B10c gelöst („Somebody sits with them.“).
4. ✔ Zahlkerzen 80, Zweige und Wirbel lesen sich stumm. Bedingung: Das Gesicht ist bei Frame 0 frei, Torte und Tiko sind scharf.

---

## Variante B – „Wir feiern das“ (Ironie, Lautwort)

| Zeile | Text (EN) | Wörter | Zeit @3,9 W/s |
|---|---|---|---|
| 1 Regel | In this town, when you turn 80, you become a tree. | 11 | 0,00–2,82 |
| 2 Mechanik + Zahl | We throw a party. At midnight, whoosh. No pain, and you keep one thing. | 14 | 2,97–6,86 |
| 3 Rätsel | And some trees whisper at night. Nobody knows why. | 9 | 7,01–9,47 |

**Summe:** 34 Wörter, ≈ 9,5 s bei 3,9 W/s. Bei 160 Wörtern/min wären es ≈ 13,5 s.

**Bild:**
- **F0 (0,00–2,95):** Basis, aber der Start ist enger: Zahlkerzen „8“ „0“ groß, davor klatschende Hände. Tikos stille Hände sind am Rand zu sehen. Dann Kranfahrt.
- **S2 (2,95–4,05), „We throw a party.“:**
  - Halbtotale aus der Menge, leichte Untersicht.
  - Die Gäste jubeln dem neuen Baum zu und heben Becher. Konfetti als Partikel. Papa und die Schwester klatschen.
- **S3 (4,05–5,05), „At midnight, whoosh.“:**
  - Großaufnahme Tiko, Ziel y 8,7–9,8 (J1).
  - Die letzten Blätter fegen von rechts nach links an seinem Gesicht vorbei. SFX whoosh genau auf das Wort.
  - Unscharf dahinter: die Parkuhr auf 12. Tiko verzieht keine Miene.
- **S4 (5,05–6,95), „No pain, and you keep one thing.“:** Hut auf dem Ast, Schild „WALTER · 80“ wird angeschraubt, die Krone wiegt sanft.
- **S5 (6,95–9,50), Zeile 3:** Nacht-Allee wie A/S4. Auf „Nobody knows why“ zuckt der Hundebesitzer mit den Schultern.

**Prüffragen:**
1. ✔ wie A.
2. ✔ 80, „one thing“, Uhr 12, Lautwort (C4). Der Preis bleibt weich, die Ironie trägt.
3. ✔ wie A.
4. ✔ wie A. Risiko: Der enge Start betont die Hände mehr als den Nachbarn, die Zweige müssen trotzdem im Bild sein.

**Schwäche:** „Party“ nimmt Beat 4 vorweg („Everybody says it's an honor.“). Dieselbe Ironie käme zweimal.

---

## Variante C – „Du kommst nie mehr heim“ (echter Preis, Echo zum Ende)

| Zeile | Text (EN) | Wörter | Zeit @3,9 W/s |
|---|---|---|---|
| 1 Regel | In this town, when you turn 80, you become a tree. | 11 | 0,00–2,82 |
| 2 Preis + Zahl | At midnight. It doesn't hurt. You keep one thing, but you never come home. | 14 | 2,97–6,86 |
| 3 Rätsel | Some trees whisper at night. Nobody knows why. | 8 | 7,01–9,21 |

**Summe:** 33 Wörter, ≈ 9,2 s bei 3,9 W/s. Bei 160 Wörtern/min wären es ≈ 13,1 s.

**Bild:**
- **F0 (0,00–2,95):** Basis, Gewicht auf Tiko. Er ist groß im linken Vordergrund (≥ 25 % der Bildhöhe), still, die Arme am Körper (G4). Daneben klatscht die Schwester. Dann Kranfahrt.
- **S2 (2,95–4,50), „At midnight. It doesn't hurt.“:**
  - Eine Einstellung mit Bewegung: Die Kamera kippt von der Parkuhr (**12**, Glockenschlag auf „midnight“) hinab auf den neuen Baum.
  - Die Krone wiegt sanft, die Frau des Nachbarn lächelt und hat die Hand am Stamm. Warmes Licht.
- **S3a (4,50–5,60), „You keep one thing,“:** Nah: Der Hut fällt auf den Ast, Schild **„WALTER · 80“** wird angeschraubt.
- **S3b (5,60–6,95), „but you never come home.“:**
  - Der Blick des Baums: Im Vordergrund seitlich der Stamm mit dem Hut, kein Kopf (J10).
  - Hinten am Parktor geht die Familie des Nachbarn.
  - Die Frau trägt den leeren Tortenteller, die Kerzen „8“ „0“ rauchen.
  - Tiko an Papas Hand dreht den Kopf zurück zum Baum, also zur Kamera (J2), und sinkt leicht ein (G4 Trauer). Schärfe auf Tiko.
- **S4 (6,95–9,25), Zeile 3:** Nacht-Allee wie A/S4. Langsame Fahrt nach vorn auf die zitternde Krone, Oma klein und unkommentiert auf der Bank. Schnitt auf „why“ in Beat 3.

**Prüffragen:**
1. ✔ wie A.
2. ✔ 80, Uhr 12, „one thing“ und **„never come home“**: ein echter Preis, zugleich ein Einsatz-Wort für die Regex.
3. ✔ Zweimal ausgezahlt:
   - Flüstern → B10c „Somebody sits with them.“
   - „never come home“ → „Every night, I visit.“
4. ✔ wie A, dazu Tiko groß als Außenseiter-Bild schon in Frame 0.

---

## Empfehlung: Variante C

**Begründung:**
- **Einsatz:** Nur C hat in Zeile 2 einen echten Preis. HOOK.md verbietet einen Hook ohne Einsatz, und „It doesn't hurt“ allein (A/B) entschärft die Regel.
- **Kein Vorgriff:** C liefert den Grund für Tikos „Except me.“ in Beat 4, nimmt die Ironie aber nicht vorweg. Bei B käme sie doppelt.
- **Ende:** „You never come home.“ spiegelt sich im Ende („Every night, I visit.“), dazu kommt das Flüster-Rätsel. So hängen Tränen-Twist und Wärme schon an den ersten 10 s.
- **Ton:** Der Ton bleibt kindgerecht. „It doesn't hurt“ steht vor dem Preis, Bilder warm, kein Tod und kein POOF.
- **Lautwort optional aus B:** Das whoosh nur als SFX auf dem Wirbel in F0, nicht als Wort. So bleibt C bei 33 Wörtern.

**Kurzfassung bei langsamerer Stimme** (≈ 3,0 W/s oder 160 Wörter/min, REGELN I2), 25 Wörter, ≈ 9,8 s bei 160 Wörtern/min:

> In this town, when you turn 80, you become a tree. It doesn't hurt. But you never come home. Nobody knows why some trees whisper.

- „Midnight“ und „one thing“ wandern dann in Beat 3.
- Die Bilder bleiben: Uhr und Hut in S2/S3a, nur gezeigt.

**Hinweise für bw-erzaehltext und die Shots:**
- Im VO-Prompt „80“ als Ziffer schreiben (B3 [auto]).
- Hook-Regie: `[confident, matter-of-fact]`. Ab „but you never come home“ `[sincere]`, ohne Pause. Nicht flüstern, auch nicht bei „whisper“.
- **Keine Schals im Geäst,** Frame-0-Beschreibung in 2_story anpassen.
- **Lila nur für Oma:** Der Glow von Opas Krone in der Allee ist goldweiß.
- **Kein Pausen-Budget im Hook:** Die zwei bewussten Pausen (I4) bleiben B9a und B10b vorbehalten.
