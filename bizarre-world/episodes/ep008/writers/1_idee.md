# EP008 – Ideen (bw-ideen, 14.12.2026)

Grundlage: `playbook/REGELN.md` Teil A, `playbook/ideen/IDEEN.md`, `playbook/storytelling/STORYTELLING.md`,
`playbook/referenzen/ANALYSE.md` (R01–R15), alle `episodes/*/STORY.md` und `writers/0_idee.md`.

**Schon vergeben, deshalb ausgeschlossen:** EP001 Zeitstopp beim Klatschen, EP002 alles fällt nach oben, EP003 Traum-Tür,
EP004–EP007 Level-System, Quests, Status-Fenster, Schattenwesen, Verschwinden bei Lv.0. Außerdem die 15 Referenz-Regeln
(Schnecke, Fußspuren, Regen, Bunker, Bildschirmzeit, Name = $1, Monster im Dunkeln, reich = hoch, Eiswagen, Zug, Eis-Meer,
ein Tag zurück, Schutzengel, Boden = $10, Lüge = Stein).

**Bewusst anders als die Trilogie:**
- Zahlen erscheinen als **Gegenstände** (Ziegel, Tage, Uhr), nie als UI-Fenster.
- Der Bürgermeister ist nur dort Profiteur, wo es nicht anders geht (Idee 10). Sonst ist es jemand Neues.
- Kein „Verschwinden“ als Strafe, das war der Preis in EP005–EP007.

**Vorgaben des Auftrags:**
- Laufzeit 85–100 s. Die Vorgabe des Nutzers geht vor REGELN D1 (110–140 s).
- Hook in den ersten 3 s.
- Englisch, Tiko als Ich-Erzähler, Familie dabei (Oma, Papa, kleine Schwester).

**Zur Websuche:** Für jede Idee lief eine Suche „in this town <Kernbegriff>“. TikTok-Videos sind darüber kaum auffindbar.
„Keine Dublette gefunden“ heißt deshalb nur: kein Treffer im Web-Index.

Regel-Test (IDEEN.md):
1. Ein Satz mit 5–14 Wörtern
2. Sofort sichtbar
3. Preis mit Zahl
4. Rätsel
5. Ungleichheit
6. Außenseiter-Ich
7. Baubar

---

## 1. Ziegel für jedes Geheimnis

- **Regel:** "In this town, every secret you keep adds a brick to your back." (13 Wörter)
- **Preis/Gefahr:**
  - "Fifty bricks, and you can't get up. Ever."
  - Der Mann auf der Parkbank hat 50 Ziegel. Er sitzt dort seit 3 Jahren.
  - Papa hat 47 Ziegel, und die Miete (500 $) ist am Freitag fällig.
- **Rätsel:** Niemand weiß, woher die Ziegel kommen ("They just go *clack*.").
  - Auf der Unterseite jedes Ziegels steht das Geheimnis.
  - Den eigenen Rücken kann aber niemand lesen.
- **Wer profitiert:** der reichste Mann der Stadt, der Bankchef.
  - Er hat **null** Ziegel. Seine Plakate sagen: „ZERO BRICKS. VOTE HONEST.“
  - In Wahrheit bezahlt er arme Leute mit 100 $ pro Ziegel, damit sie seine Geheimnisse tragen.
- **Tikos Außenseiter-Rolle:** "Everyone thinks my dad is the biggest liar in town." Die Kinder lachen über Papas Turm.
  - Tiko selbst hat genau einen Ziegel und sagt nie, welches Geheimnis es ist.
  - Oma hat null Ziegel, in 80 Jahren. "Nobody believes that."
- **Wendung und Ende:**
  - Tiko kriecht unter Papas Turm und liest die Unterseiten: Keins der Geheimnisse gehört Papa.
  - Papa hat unterschrieben, dass er schweigt. Tiko hat nichts unterschrieben: Lücke im Wortlaut, dazu verborgene Güte.
  - Auf der Kundgebung erzählt Tiko zuerst sein eigenes Geheimnis ("I still sleep with Grandma's old sweater."). *Clack*, der Ziegel fällt.
  - Dann liest er Papas Ziegel vor. Die Ziegel fallen in der ganzen Stadt.
  - Ende: Die Miete ist plötzlich bezahlt, niemand weiß, von wem. Oma macht *clack*, ihr erster Ziegel. Sie zwinkert.
- **Test:**
  - 1 ✔ 2 ✔ 3 ✔ 4 ✔ 5 ✔ 6 ✔ 7 ✔
- **Engine:**
  - Ziegelstapel aus `sets3.brick` als Requisit am Rücken (owner = Figur), Vorbeugen per `G.FWD`.
  - Fallende Ziegel auf geskripteten Bahnen, dazu Staub-Partikel aus `vfx.particles`.
  - Schrift auf den Unterseiten per `print_text`. Wenig neuer Code.
- **Websuche:** "in this town" every secret brick on your back: keine Dublette, nur Songtexte und Ortsartikel.

## 2. Schnee für Einsame

- **Regel:** "In this town, it snows on anyone who's lonely." (9)
- **Preis/Gefahr:** Wer 100 Tage am Stück Schnee hat, friert fest.
  - Der Mann an der Bushaltestelle hatte Tag 100. Er steht immer noch dort.
- **Rätsel:** Niemand weiß, woher die kleinen Wolken kommen. Oma geht nie ohne Schirm aus dem Haus, auch bei Sonne.
- **Wer profitiert:** die Besitzerin von „Friends for Rent“ (20 $ pro Stunde).
  - Sie verdient daran, dass niemand weiß, wie man die Wolke wirklich loswird.
- **Tikos Außenseiter-Rolle:** Seit sein bester Freund weggezogen ist, hat er eine Wolke. "Day 87."
- **Wendung und Ende:**
  - Familie hat ein Geheimnis: Unter Omas Schirm schneit es seit Opas Tod. Ihr Tag 96.
  - Wenn zwei Wolken sich berühren, wird daraus Sonne.
  - Ende: Erlösung, Tränen-nah.
- **Test:**
  - 1 ✔ 2 ✔ 3 ✔ 4 ✔ 5 ✔ 6 ✔ 7 ✔
- **Engine:**
  - Wolke als Requisit aus Kugeln und Klötzen über dem Kopf, Schnee per `vfx.particles` (`emit_disk`).
  - Einfrieren über `tint_mask` in Blau plus Frost-Partikel, Sonnenstrahl über Punktlicht und `film`.
- **Websuche:**
  - "in this town" snows on lonely people cloud: keine Dublette.
  - Aber die „Personal Raincloud“ ist ein bekanntes Cartoon-Motiv (TV Tropes). Die Neuheit ist deshalb nur mittel.

## 3. Wer zu spät kommt, verliert sein Haus

- **Regel:** "In this town, if you're late, your house leaves without you." (11)
- **Preis/Gefahr:** Um 22:00 Uhr gleiten alle Häuser los. Ein Nachbar kam 3 Minuten zu spät, das war vor 7 Jahren.
- **Rätsel:** Niemand hat je gesehen, wohin die Häuser fahren. Morgens steht jedes woanders.
- **Wer profitiert:** der Bauunternehmer. Er verkauft Haus-Anker für 5.000 $.
  - Die Villen stehen still, die armen Familien suchen jeden Morgen ihr Haus.
- **Tikos Außenseiter-Rolle:** "Every house comes back by morning. Except ours." Die Familie nimmt morgens den Bus zum eigenen Haus.
- **Wendung und Ende:**
  - Papa macht Überstunden, die Schwester ist allein im Haus, Tiko jagt es durch die Nacht.
  - Das Haus fährt jede Nacht zu Opas Bank auf dem Hügel. Es folgt Oma, die heimlich dorthin geht.
  - Familie hat ein Geheimnis. Ende: Erlösung plus Gag.
- **Test:**
  - 1 ✔ 2 ✔ 3 ✔ 4 ✔ 5 ✔ 6 ✔ 7 ✔
  - Bei 7 ist der Aufwand mittel.
- **Engine:**
  - Häuser als bewegliche owner-Objekte (`sets3.house`) statt als gecachtes Set, Staub beim Gleiten, Nachtlicht.
  - **Ohne Beine**, damit das Bild nicht an bekannte wandelnde Häuser aus Märchen und Anime erinnert.
- **Websuche:**
  - "in this town" houses walk away at night: keine Dublette.
  - Ähnlich ist eine Kurzgeschichte, in der nachts Häuserblöcke wandern (Vol.1 Brooklyn, „City“).

## 4. Rot ist verboten

- **Regel:** "In this town, the color red is against the law." (10)
- **Preis/Gefahr:** 100 $ pro rotem Ding. Wer dreimal erwischt wird, wird grau gestrichen, für immer.
- **Rätsel:** Das Gesetz ist 50 Jahre alt, und niemand weiß, warum es gilt.
- **Wer profitiert:** der Besitzer der Farbenfabrik. Er verkauft graue Farbe für 50 $ die Dose und trägt heimlich rote Socken.
- **Tikos Außenseiter-Rolle:** Sein Hoodie ist rot. Das gesperrte Design liefert die Rolle gratis: "Everyone is grey. Except me."
- **Wendung und Ende:**
  - Verborgene Güte: Oma strickt seit 50 Jahren heimlich in Rot.
  - Die Stadt holt ihre versteckten roten Dinge hervor. Ende: Erlösung plus Gag.
- **Test:**
  - 1 ✔ 2 ✔ 3 ✔ 4 ✔ 5 ✔ 6 ✔ 7 ✔
- **Engine:**
  - Graue Set-Varianten (neuer `set_name`) und graue Statisten über Farbparameter, ohne neue Formen.
  - Das Übermalen per `tint_mask`. Viel Umfärben, aber wenig neuer Code.
- **Websuche:**
  - "in this town" the color red is illegal: keine Dublette, nur echte Farbverbote.
  - Aber R02 nutzt Rot schon als Angstfarbe, und das Bild „graue Welt, ein rotes Ding“ kennt man aus bekannten Filmen.

## 5. Nur ein Nein pro Jahr

- **Regel:** "In this town, you can only say no once a year." (11)
- **Preis/Gefahr:** Danach musst du zu allem Ja sagen, auch wenn jemand dein Haus will.
  - Die Schwester hat ihr Nein am 2. Januar für Brokkoli verbraucht.
- **Rätsel:** Niemand weiß, wer mitzählt. Ein verbrauchtes Nein klingt wie ein Glöckchen.
- **Wer profitiert:** der Vermieter. Er fragt nur Leute, deren Nein schon weg ist ("Can I raise your rent?" "Yes.").
- **Tikos Außenseiter-Rolle:** Sein Nein ist seit dem 1. Januar weg, verbraucht für Omas Pullover. Das ist seine Schuld.
- **Wendung und Ende:**
  - Verborgene Güte: Oma hat ihr Nein 70 Jahre lang gespart.
  - Sie sagt 70-mal NO. Ende: Gag.
- **Test:**
  - 1 ✔ 3 ✔ 4 ✔ 5 ✔ 6 ✔ 7 ✔
  - 2 ✘: Die Regel lebt im Dialog und ist nicht in einem stummen Bild zu sehen.
- **Engine:** rote NO-Karte als Requisit (`print_text`), Verbrennen per Glow und Partikel, Omas Korb mit 70 Karten. Leicht, aber bildarm.
- **Websuche:** "in this town" you can only say no once a year: keine Dublette.

## 6. Sonnenschein kostet

- **Regel:** "In this town, sunshine costs one dollar a minute." (9)
- **Preis/Gefahr:** 1.440 $ pro Tag.
  - Papa arbeitet nachts, um der Schwester zum Geburtstag eine Stunde Sonne zu kaufen (60 $).
  - Omas Tomaten sind seit 2 Jahren grün.
- **Rätsel:** Niemand hat die Sonne je ohne die Wolkendecke gesehen.
- **Wer profitiert:** die Sonnenfirma auf dem Hügel. Ihr Chef sitzt den ganzen Tag gratis im Licht.
- **Tikos Außenseiter-Rolle:** "I've never been in the sun. Not one minute."
- **Wendung und Ende:**
  - Die Wolkendecke ist eine Maschine: Der Wächter ist schuld.
  - Das ist das Kontrollraum-Muster aus EP006 und EP007, also eine Wiederholung.
- **Test:**
  - 1 ✔ 2 ✔ 3 ✔ 4 ✔ 5 ✔ 6 ✔ 7 ✔
  - Bei 7 gibt es ein Risiko beim Lichtkegel.
- **Engine:**
  - Sonnenkegel pro Person als Lichtschacht aus `film.py` und Punktlicht, Münzautomaten an Laternen.
  - Ohne Transparenz im Renderer wirkt ein Kegel nur über Glow und Grade. Riskant.
- **Websuche:** "in this town" sunshine costs money: keine Dublette. Die Bezahl-Logik liegt aber nah an R14 und R08.

## 7. Gebrochene Versprechen machen klein

- **Regel:** "In this town, every broken promise makes you one inch smaller." (11)
- **Preis/Gefahr:** Ein Zoll pro gebrochenem Versprechen.
  - Papa ist nur noch 4 Zoll groß, wegen zu vielen „next weekend, promise“.
  - Unter 3 Zoll kommst du in die Puppenhaus-Station.
- **Rätsel:** Niemand weiß, wer zählt. Und warum zählen Versprechen an Kinder doppelt?
- **Wer profitiert:** der Pressesprecher, der für andere verspricht. Er ist schon so klein wie ein Daumen. Sein Chef dagegen verspricht nie etwas.
- **Tikos Außenseiter-Rolle:** Er ist der Kleinste der Klasse. Er hat Oma versprochen, sie zu besuchen, und ist nie gekommen.
- **Wendung und Ende:** verborgene Güte, Ende: Erlösung.
- **Test:**
  - 1 ✔ 2 ✔ 3 ✔ 4 ✔ 5 ✔ 6 ✔ 7 ✔
- **Engine:** Schrumpfen über die gleichmäßige `.scale` der Figur, wie beim jüngeren Tiko in Rückblenden. Möbel dienen als Größenvergleich.
- **Websuche:**
  - "in this town" broken promise makes you smaller: keine Dublette.
  - Aber nah an R15 (Lüge = Stein) und am bekannten Motiv der wachsenden Nase.

## 8. Eine Kopie zum zehnten Geburtstag

- **Regel:** "In this town, on your tenth birthday, you get a copy." (11)
- **Preis/Gefahr:** Nach 30 Tagen darf nur einer bleiben. Der andere steigt in den 6-Uhr-Bus, und keiner kommt zurück.
- **Rätsel:** Wohin fährt der Bus?
- **Wer profitiert:** der Schulleiter. Von den besten Schülern behält er beide.
- **Tikos Außenseiter-Rolle:** Seine Kopie ist besser: Sie räumt auf und mag Brokkoli. Sogar Oma lacht über ihre Witze.
- **Wendung und Ende:** Der Erzähler ist die Kopie. Tränen-Twist.
  - Das ist dasselbe Muster wie R12 und R13 und sehr dunkel für die Zielgruppe.
- **Test:**
  - 1 ✔ 2 ✔ 3 ✔ 4 ✔ 5 ✔ 6 ✔ 7 ✔
- **Engine:**
  - `copy.copy(TIKO)` mit eigenem Namen (J3), Bus aus Klötzen. Sehr leicht.
  - Die Kopien sind aber nur über Position und Requisit zu unterscheiden.
- **Websuche:** "in this town" every kid gets a copy of themselves: keine Dublette. Das Klon-Motiv ist allgemein bekannt.

## 9. Mit 80 wird man ein Baum

- **Regel:** "In this town, when you turn 80, you become a tree." (11)
- **Preis/Gefahr:** Es passiert am 80. Geburtstag um Mitternacht. Oma wird in 7 Tagen 80.
- **Rätsel:** Niemand weiß, warum gerade mit 80. Und warum flüstern manche Bäume im Park nachts?
- **Wer profitiert:** der reichste Mann der Stadt. Er ist 112 und kein Baum.
  - Er kauft sich jedes Jahr eine jüngere Geburtsurkunde für 10.000 $.
- **Tikos Außenseiter-Rolle:** "Everyone says it's an honor. Except me."
- **Wendung und Ende:**
  - Familie hat ein Geheimnis: Oma ist längst 84. Sie hat ihr Alter selbst gefälscht, um bei Tiko zu bleiben.
  - Ende: Tränen-Twist.
- **Test:**
  - 1 ✔ 2 ✔ 3 ✔ 4 ✔ 5 ✔ 6 ✔ 7 ✔
- **Engine:**
  - Partikelwirbel um die Figur, die Figur wird ausgeblendet, `sets3.tree` wächst per Skalierung.
  - Namensschilder per `print_text`, der Park ist ein neues Set.
- **Websuche:** "in this town" when you turn 80 you turn into a tree: keine Dublette.

## 10. Niemand darf größer sein als der Bürgermeister

- **Regel:** "In this town, nobody may grow taller than the mayor." (10)
- **Preis/Gefahr:** Wer über 1,60 m wächst, muss mit seiner Familie in die Unterstadt unter der Brücke ziehen.
- **Rätsel:** Niemand hat den Bürgermeister je ohne lange Hose gesehen.
- **Wer profitiert:** der Bürgermeister. Er trägt heimlich Plateauschuhe mit 30 cm.
- **Tikos Außenseiter-Rolle:** Er wächst am schnellsten in der Klasse. Bis zur Grenze fehlen noch 2 cm, gemessen wird jeden Montag.
- **Wendung und Ende:**
  - Der Wächter ist schuld, wieder der Bürgermeister wie in der Trilogie.
  - Ende: Alle richten sich gleichzeitig auf, ein starkes Massenbild. Erlösung plus Gag.
- **Test:**
  - 1 ✔ 2 ✔ 3 ✔ 4 ✔ 5 ✔ 6 ✔ 7 ✔
- **Engine:** Größe über `.scale` (1,0–1,25), Messlatte am Rathaus mit Zahl, gebückte Haltung per `G.FWD`, Plateauschuhe als Requisit.
- **Websuche:** "in this town" nobody can be taller than the mayor: keine Dublette.

## 11. Worte schweben einen Tag lang

- **Regel:** "In this town, every word you say floats above you for a day." (13)
- **Preis/Gefahr:** Was du sagst, kann 24 Stunden lang jeder lesen.
  - Ein Satz hängt seit 3 Jahren über Tikos Haus: "I wish I had no sister."
- **Rätsel:** Manche Sätze verschwinden nie. Niemand weiß, warum.
- **Wer profitiert:** der Schirmhändler mit „Wort-Schirmen“ für 99 $. Die Reichen verdecken damit, was sie sagen.
- **Tikos Außenseiter-Rolle:** Er spricht kaum noch, weil sein Satz von damals nicht verschwindet.
- **Wendung und Ende:** Die Schwester liest den Satz endlich. Erlösung.
- **Test:**
  - 1 ✔ 2 ✔ 3 ✔ 4 ✔ 5 ✔ 6 ✔ 7 ✔
  - Bei 7 gibt es ein Risiko.
- **Engine:**
  - 3D-Schrift per `print_text` über den Köpfen.
  - Sie kollidiert mit Untertiteln und Lesbarkeit (G8), dazu kommt sehr viel Text im Bild.
- **Websuche:** "in this town" your words float above your head: keine Dublette.

## 12. Schlaf verkaufen (aus der Ideenbank)

- **Regel:** "In this town, you can sell your sleep at the bank." (11)
- **Preis/Gefahr:** Eine Nacht bringt 50 $. Wer 30 Nächte verkauft, schläft im Stehen ein, egal wo.
  - Papa hat 8 Stunden pro Nacht verkauft, für Tikos Turnschuhe.
- **Rätsel:** Was macht die Bank mit dem Schlaf?
- **Wer profitiert:** die Reichen. Sie kaufen Schlaf und sind nie müde.
- **Tikos Außenseiter-Rolle:** Kinder dürfen nicht verkaufen, und er kann Papa nicht helfen.
- **Wendung und Ende:** verborgene Güte, Ende: Erlösung.
- **Test:**
  - 1 ✔ 3 ✔ 4 ✔ 5 ✔ 6 ✔ 7 ✔
  - 2 ✘: Müdigkeit ist an Minifig-Gesichtern kaum sichtbar, die leuchtenden Gläser sind nur ein Symbol.
- **Engine:** leuchtende Gläser als Requisit mit Glow, das Set `bank_street` gibt es schon.
- **Websuche:** "in this town" you can sell your sleep: keine Dublette.

**Verworfen vor der Ausarbeitung:**

| Idee | Grund |
|---|---|
| „Jede Nacht verschwindet eine Straße“ | Ähnliche Fiktion gefunden: Vol.1 Brooklyn „City“, Reedsy „The Street That Wasn't There“. Zudem wieder Verschwinden |
| „Traurig sein ist verboten“ | Zu nah an einem bekannten Spiel mit Pflicht-Glück |
| „Lügen lassen die Nase wachsen“ | Fremde bekannte Figur |
| „Schatten gehen nachts weg“ | Nähe zur Schatten-Trilogie |
| „Schwerkraft aus um 15 Uhr“ | Nähe zu EP002 |

---

## Bewertung

Skala 1–5, 5 ist am besten. Beim Engine-Aufwand heißt 5: wenig Aufwand, wenig Risiko.

| # | Idee | Hook | Bild 1080×1920 | Engine-Aufwand | Emotion/Ende | Neuheit | Summe | Test 1–7 |
|---|---|---|---|---|---|---|---|---|
| 1 | Ziegel für jedes Geheimnis | 5 | 5 | 5 | 4 | 4 | **23** | 7/7 |
| 2 | Schnee für Einsame | 4 | 5 | 4 | 5 | 3 | 21 | 7/7 |
| 9 | Mit 80 wird man ein Baum | 4 | 4 | 4 | 5 | 4 | 21 | 7/7 |
| 3 | Zu spät = Haus weg | 5 | 5 | 3 | 4 | 3 | 20 | 7/7 |
| 8 | Kopie zum 10. Geburtstag | 4 | 3 | 5 | 4 | 3 | 19 | 7/7 |
| 10 | Nicht größer als der Bürgermeister | 4 | 4 | 4 | 3 | 4 | 19 | 7/7 |
| 4 | Rot ist verboten | 5 | 5 | 3 | 3 | 2 | 18 | 7/7 |
| 5 | Ein Nein pro Jahr | 4 | 2 | 4 | 4 | 4 | 18 | 6/7 |
| 7 | Versprechen machen klein | 4 | 4 | 4 | 4 | 2 | 18 | 7/7 |
| 6 | Sonnenschein kostet | 4 | 4 | 3 | 3 | 3 | 17 | 7/7 |
| 11 | Worte schweben | 4 | 3 | 3 | 4 | 3 | 17 | 7/7 |
| 12 | Schlaf verkaufen | 3 | 2 | 4 | 4 | 3 | 16 | 6/7 |

## Empfehlung: Nr. 1 „Ziegel für jedes Geheimnis“

**Begründung:**
- Die Regel ist im stummen Frame 0 lesbar: Ein Ziegel klackt auf einen Turm am Rücken eines Mannes.
- Die Zahlen sind echte Gegenstände, wie es E2 verlangt, und kein Status-Fenster. So hat die Folge klar Abstand zur Trilogie.
- Die hohen Ziegeltürme sind wie gemacht für das Hochformat und passen zum Minifig-Stil.
- Die Engine braucht dafür fast nur Requisiten, die es schon gibt.
- Die Ungerechtigkeit ist sofort verständlich: Der Mann mit „ZERO BRICKS“ lässt die Armen seine Geheimnisse tragen.
- Die Familie hängt mit einer Uhr daran: Papa hat 49 von 50 Ziegeln, und die Miete ist am Freitag fällig.
- Die Wendung nutzt nur Gepflanztes: Lücke im Wortlaut und verborgene Güte. Das ist eine andere Wendungsart als in EP007.
- Das Ende ist Erlösung mit offener Oma-Pointe, anders als das reflektierende Ende von EP007.

**Titelvorschläge:** "Everyone Thinks My Dad Is a Liar" / "The Man With Zero Bricks"

**Beat-Skizze (ca. 92 s, Sprechanteil 90–95 %, rund 240–260 Wörter):**

| Zeit | Beat |
|---|---|
| 0–3 s | **Hook.** Frame 0: Ein Mann mit hohem Ziegelturm, ein Ziegel klackt drauf. "In this town, every secret you keep adds a brick to your back." Bis 2,5 s fährt die Kamera in die Totale der Straße voller Türme. |
| 3–9 s | **Preis und Rätsel.** "Fifty bricks, and you can't get up. Ever." Der Mann auf der Bank, Tauben. "Nobody knows where they come from. They just go *clack*." |
| 9–18 s | **Gags:** die Schwester mit 1 Ziegel (Keksteig), die Lehrerin mit 12, ein Paar, das gleichzeitig je einen Ziegel bekommt (Überraschungsparty), der Hund mit 1 (Wurst). Das Plakat „ZERO BRICKS. VOTE HONEST.“ |
| 16–24 s | **Ich.** "Everyone thinks my dad is the biggest liar in town." Papa mit 47 Ziegeln, Kinder lachen. Tiko: "Me? One brick. I'll never tell." Oma: null. "Nobody believes that." |
| ca. 20–35 % | **Saaten:** Die Schrift auf den Unterseiten ist am eigenen Rücken unlesbar. Der Bankchef besucht Papa nachts. Die Miete von 500 $ ist am Freitag fällig. |
| ca. 30–40 % | **Störung.** "One night, Dad came home with two more." Papa hat jetzt 49. |
| ca. 40–60 % | **Eskalation:** Papa geht fast in die Knie. Der Bankchef bietet ihm den 50. Ziegel für die Miete an. |
| ca. 60 % | **Entdeckung.** "Then I noticed the writing under Dad's bricks." Auf den Unterseiten steht "I CAN'T SWIM", "I'M AFRAID OF DUCKS", "THE BANK IS EMPTY". "None of them were Dad's." |
| ca. 65–80 % | **Wendung.** Papa trägt für 100 $ pro Stück und hat Schweigen unterschrieben. "Dad signed. I didn't." Auf der Kundgebung erzählt Tiko zuerst sein eigenes Geheimnis, *clack*, sein Ziegel fällt mit der Schrift nach oben. Dann liest er die Ziegel vor. Überall in der Stadt fallen Ziegel, die Menge liest sie. |
| ca. 80–100 % | **Auszahlung.** Papa richtet sich auf, das Licht wird warm (J12). Freitag: Die Miete ist bezahlt, niemand weiß, von wem. Oma macht *clack*, ihr erster Ziegel, sie zwinkert. Letzter Satz (8 Wörter): "Grandma just got her first brick. She winked." |

**Offene Punkte:**
- **Logik (G1):** Ein ausgesprochenes Geheimnis heißt immer, dass der Ziegel fällt und mit der Schrift nach oben landet. Nie fliegt er zum Besitzer zurück.
- **Figur Bankchef:** Er wird aus vorhandenen Teilen gebaut, ohne neue Körperform.
- **Recht:** Das Wort „brick“ ist frei verwendbar, eine Marke wird nicht genannt.

## Quellen (Websuche 14.12.2026)

- [TV Tropes – Personal Raincloud](https://tvtropes.org/pmwiki/pmwiki.php/Main/PersonalRaincloud) (Idee 2)
- [Vol.1 Brooklyn – Sunday Stories: „City“](https://vol1brooklyn.com/2016/11/20/sunday-stories-city/) (Idee 3 und die verworfene Straßen-Idee)
- [Reedsy – „The Street That Wasn't There“](https://reedsy.com/short-story/auvqih/) (verworfene Straßen-Idee)
- [Listverse – 10 times governments banned colors](https://listverse.com/2025/05/18/10-times-governments-banned-colors-for-bizarre-reasons/) (Idee 4, echte Farbverbote, keine Dublette)
