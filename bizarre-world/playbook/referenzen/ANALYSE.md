# Referenz-Analyse „In this town“ (07.12.2026)

**Quellen:**
- 15 Referenzvideos des Nutzers (R01–R15), alle von TikTok, 576×1024, 90–160 s.
- Die Transkripte entstanden lokal mit Whisper small.en und VAD. Die Schnitte wurden mit ffmpeg gemessen (Szenenwechsel > 0,28).
- Vergleich mit EP003 und EP004 (`vo/words.json`) und mit dem Leitfaden von ViewGum (30 Transkripte, CC BY 4.0, github.com/viewgum/in-this-town-story-skill).

**Grenzen der Analyse:**
- **Reichweite (Angabe des Nutzers, 07.12.2026):** Alle 15 Referenzen haben **über 1 Mio. Aufrufe**, einige mehrere 100.000 Likes. Genaue Zahlen je Video fehlen.
- **Eigene Folgen:** YouTube Shorts im Schnitt **1.300–1.800 Aufrufe, 12–20 Likes** (Like-Quote ≈ 1 %). TikTok (die letzten beiden Folgen): **≈ 200 Aufrufe, ≈ 21 Likes** (Quote ≈ 10 %, sehr kleine Stichprobe).
- Die „Flop“-Seite sind deshalb **die eigenen 3 veröffentlichten Folgen** (EP002–EP004) und die Fehlerbilder aus den Leitfäden.
- **TikTok Studio, ein eigenes Video (#animation #lego #storytime, Screenshot 07.12. 17:07):** 981 Aufrufe in den ersten 3 Stunden, 356 „Engaged Views“, **38,0 % bis zum Ende angesehen, 62,0 % weggewischt**, 0 neue Follower, 0 Hype-Punkte. Bindungskurve noch nicht verfügbar (bis zu 2 Tage). Laufzeit und Folge nicht angegeben.
- **Grenze:** Es sind nur Gewinner-Videos ausgewertet (Survivorship Bias). Die Merkmale sind bei allen Gewinnern vorhanden, aber nicht bewiesen als Ursache. Zwischen den 15 lässt sich nichts ranken, weil alle über 1 Mio. liegen. Kontoalter, Followerzahl, Posting-Rhythmus und Titel sind nicht erfasst.
- Die vollen Transkripte liegen lokal in `referenzen/transkripte/`. Sie sind nicht im Git, weil es fremde Texte sind.

## 1. Messwerte

| Video | Länge s | Wörter | Wörter/min | Sprechanteil % | Ø Shot s | Schnitte in den ersten 10 s | Erster Satz |
|---|---|---|---|---|---|---|---|
| R01 | 160 | 414 | 159 | 83 | 2,4 | 3 | In this town, we can never stop moving. |
| R02 | 142 | 373 | 162 | 85 | 4,1 | 5 | In this town, everyone's footprints glow at night. |
| R03 | 131 | 320 | 152 | 84 | 2,5 | 0 | In this world, it rains something different every day. |
| R04 | 128 | 294 | 143 | 83 | 1,9 | 6 | In this town, everyone has a bunker. Except me. |
| R05 | 127 | 316 | 154 | 90 | 2,7 | 3 | In this town, your screen time controls the weather. Yes, you, up there! |
| R06 | 90 | 232 | 162 | 91 | 1,8 | 5 | In this town, every time someone says your name, you get one dollar. |
| R07 | 136 | 332 | 150 | 81 | 2,3 | 4 | In this town, there's a monster that can only move in the dark. |
| R08 | 124 | 329 | 165 | 88 | 2,2 | 3 | In this town, the richer you are, the higher your house is. |
| R09 | 152 | 382 | 156 | 80 | 2,4 | 4 | In this town, the ice cream truck only comes at midnight. |
| R10 | 135 | 361 | 168 | 81 | 2,2 | 3 | In this world, everyone lives on a train that never stops. |
| R11 | 142 | 361 | 156 | 88 | 2,7 | 1 | In this town, the ocean has been frozen for over 100 years! |
| R12 | 124 | 406 | 208 | 88 | 1,6 | 10 | In this town, when someone dies, they get one more day. |
| R13 | 139 | 458 | 210 | 82 | 1,7 | 7 | In this town, everyone has a guardian angel. |
| R14 | 149 | 373 | 155 | 86 | 2,1 | 5 | In this town, touching the ground costs $10. |
| R15 | 140 | 373 | 166 | 83 | 2,1 | 5 | In this town, if you tell a lie, you turn into stone. |
| **Median Referenzen** | **138** | **361** | **159** | **84** | **2,1** | **4** | erstes Wort bei 0,0–0,1 s |
| EP003 (eigene) | 73 | 135 | 111 | 70 | ≈3,8 | – | In this bizarre world, you can walk into other people's dreams. |
| EP004 (eigene) | 77 | 108 | 84 | 62 | ≈4,1 | – | In this bizarre world, life has a level system. |

**Satzlänge:** Der Median liegt bei den Referenzen bei 6 Wörtern (4–9), bei EP004 bei 3 Wörtern. Das wirkt abgehackt, mit Pausen zwischen den Satzfetzen.

## 2. Die entscheidenden Unterschiede (Referenz gegenüber eigenen Folgen)

| # | Referenzen (funktionieren) | EP003/EP004 (Flop) |
|---|---|---|
| 1 | **Durchgehend Sprache:** 84 % der Laufzeit, die längste Pause meist unter 2 s | 62–70 %, viele Löcher ohne Text: Leute scrollen weg |
| 2 | **Etwa 160 Wörter pro Minute,** bei etwa 360 Wörtern pro Folge | 84–111 Wörter pro Minute, 108–135 Wörter. Etwa zwei Drittel weniger Geschichte |
| 3 | **Regel plus Einsatz in den ersten 5 s:** „never stop moving … giant immortal snail … if it catches us … dead“ | „life has a level system“: abstrakt, ohne Gefahr, ohne Preis |
| 4 | „In this town/world,“ ohne „bizarre“, denn die Regel selbst ist bizarr | „In this bizarre world“ behauptet die Seltsamkeit, statt sie zu zeigen |
| 5 | **Geheimnis wird früh gesät:** „Nobody knows why …“, „one color everyone is terrified of“ | kein offenes Rätsel, also kein Grund zu bleiben |
| 6 | **Hohe Fallhöhe:** Tod, Verschwinden, Geld, Familie, Freiheit | niedrige Fallhöhe: „clean your room“, Geburtstag |
| 7 | **Entdeckung bei etwa 60 %:** „Then I noticed something strange.“ Danach kommt die Wahrheit hinter der Regel | Pointe ohne Ermittlung, die Lösung kommt von außen (Oma) |
| 8 | **Wendung deutet die Regel neu:** Bürgermeister-Deal, die Reichen lügen, der Erzähler ist der Tote | Gag statt Wendung |
| 9 | **Starkes Ende:** Cliffhanger mit neuer Bedrohung (8 von 15), Tränen-Twist (2) oder Erlösung plus Gag (5) | leiser Schlussgag |
| 10 | **Schnitt etwa alle 2 s,** jedes Substantiv wird bebildert | etwa 4 s pro Shot, das Bild wiederholt den Text nicht |

## 3. Kurzanalyse je Video (Beats, Wendung, Ende)

- **R01 Schnecke:** Regel → Leben auf Rädern (Gags: Schule = Bus, Pool auf dem Highway) → Anekdote „last week a guy …“ → Bus bleibt liegen (20 %) → Schnecke kriecht vorbei, „It wasn't chasing me“ (55 %) → Foto beim Bürgermeister (64 %) → Bürgermeister hat einen Deal gemacht → Stadt hält an, Bürgermeister zerfällt zu Staub → Gag: „bus driver still refuses to park.“ *Wendung: Der Wächter ist der Schuldige. Ende: Erlösung plus Gag.*
- **R02 Fußspuren:** Farbcode der Spuren (Mensch, Tier, Geister) → „one color everyone is terrified of. Red“ → Eltern gehen jede Nacht weg → rote Spuren vor dem Haus → Eltern verwandeln sich → „sweetheart, you're not supposed to see this.“ *Cliffhanger.*
- **R03 Regen:** Wochentage (Bonbons, Geld, Spielzeug) → Donnerstag Schlüssel → Junge hat Nr. 47 → Tür, Kontrollraum → Knopf „Friday“ → „Monster Rain“. *Cliffhanger. Achtung: in der 3. Person erzählt, sonst fast immer „I“.*
- **R04 Bunker:** „everyone has a bunker. Except me“ → Bunker-Katalog mit Nummern (1 Glas, 7 Villa, 12 Stille, 66 hundert Türen) → Zombies greifen ihn nicht an → Bunker 100 → „Subject zero“: Er ist der Ursprung → Countdown „10, 9, 8 … 2“. *Wendung: Der Held ist die Ursache. Cliffhanger.*
- **R05 Bildschirmzeit:** Spricht den Zuschauer direkt an („Yes, you, up there!“). Aufrufe bedeuten Sonne, Kommentare Feuerwerk, mit der Aufforderung „comment Huss“. Meta-Schluss: „What if you're living in an In-This-Town story too?“ *Interaktiv, holt Kommentare.*
- **R06 Name = $1:** Huss-Meme-Parodie. Running Gags mit Namen (OK, Like, Bro, Wow) → „My name is Huss. Nobody ever says it.“ → alle trainieren, „huss huss“ → Millionär. *Meme-Anschluss, 90 s, schnellste Gags.*
- **R07 Monster im Dunkeln:** Regel plus Zahlen (6 Strahler, 12 Wachen, 3 Jahre) → Vater ist Sicherheitschef → 2:13 Uhr „BOOM“ → Kettenreaktion von Ausfällen → eigener Fehler (Taschenlampe) → Monster hält eine Wache → „if those lights go out again …“. *Cliffhanger, Zeitdruck.*
- **R08 Reich = hoch:** Höhen-Hierarchie bis zum Weltall → „This is my house“ an der Müllkippe → Freund auf Etage 200, Rauswurf → Erdbeben, Goldvilla fällt herunter → Schlüssel, „New owner identified“ → „The previous owner did not fall. He was pushed.“ *Cliffhanger.*
- **R09 Eiswagen:** Drei Regeln, nummeriert → „last night, I broke all three“ → Anruf vom Freund → endloser Laden voller gefangener Kinder → Musik ist der Bann (61 %) → Spieluhr zerstört → Zettel „Who's going to free me?“ *Rätsel-Regeln, Rettung, Cliffhanger.*
- **R10 Zug:** Klassen nach Waggons → Mama hungert → Wartungstunnel → Kamera zeigt grüne Welt (64 %) → Notbremse → Mama berührt eine Blume. *Wendung: Die Mächtigen lügen. Ende: emotionale Erlösung.*
- **R11 Gefrorenes Meer:** Dinge im Eis (Haie, ein Mann mit Kaffee) → Regel der Ahnen → Schiff, Logbuch → Kreatur unter dem Eis, das Auge öffnet sich → Eis taut. *Cliffhanger.*
- **R12 Ein Tag zurück:** Regeln des „Visit“ (keine Spiegel, Spuren schmelzen) → Schwester Lily starb am Teich → alle Details als Saat (Spiegel, Pfannkuchen, Papa merkt sich ein Gesicht) → nur eine Spur im Schnee → „It was never Lily's visit. It was mine.“ *Wendung: Der Erzähler ist der Tote. Alle Saaten zahlen sich aus. Tränen-Ende.* Mit 208 Wörtern pro Minute am dichtesten.
- **R13 Schutzengel:** Federn im Glas (11) → Alltag mit Lily → Szene am Gleis → „I always knew it was you“ → Rückblick: Alle Details beweisen, dass der Erzähler tot ist (Mama antwortet nie, ein Kind auf jedem Selfie, der Hund sieht ihn). *Gleicher Twist wie R12. Saaten-Kette.* 210 Wörter pro Minute.
- **R14 Boden = $10:** Zahlenkomik (−$10 pro Schritt, $80 bis zur Küche) → Erfindungen (Stelzen, Bürostühle) → Raketenschuhe → Flugsteuer $1.000 → Bürgermeister läuft gratis → roter Knopf → Ende: „breathing $1 per second“. *Gag-Cliffhanger.*
- **R15 Lüge = Stein:** Drei schnelle Beispiel-Gags (Hund frisst Hausaufgaben, „Delicious!“, Polizei, Bürgermeister) → Papa lügt und bleibt Mensch → Wald, Statuen, Mama ist Stein → Serum → Familie wieder vereint. *Ende: Erlösung.*

## 4. Wiederkehrende Werkzeuge (Häufigkeit in 15 Videos)

- „In this town/world,“ als erste Wörter bei 0,0 s: 15 von 15. Der Begriff „bizarre“ fällt nie.
- Die zweite Zeile erklärt sofort Preis oder Mechanik („You see, …“, „Here's the catch.“, „But …“): 15 von 15.
- 3–5 Beispiel-Gags mit Rollen und Zahlen (der Bürgermeister, ein Typ, der Lehrer): 13 von 15.
- „And me?“ oder „Except me.“: Der Erzähler ist der Außenseiter der Regel, 9 von 15.
- Zahlen und Uhrzeiten (100 years, 2:13 a.m., $10, floor 200, key 47): 15 von 15.
- „Last night / One morning / Last week“ als Störung: 12 von 15.
- „Then I noticed something strange.“ als Entdeckung: 9 von 15.
- Eine Autorität hat ein Geheimnis (Bürgermeister, Regierung, Reiche, Eltern, Wissenschaftler): 10 von 15.
- Lautwörter und Ausrufe („BOOM!“, „Stop right there!“): 10 von 15.
- Kurze, wörtlich zitierte Rufe, gelesen vom Erzähler: 14 von 15.
- Cliffhanger oder offenes letztes Bild: 8 von 15. Ein „part 2“ wird nie angekündigt.

## 5. Bildvergleich R01–R15 gegen EP005 V2 (11.12.2026, Kontaktbögen 1 Bild / 2 s, `ref_sheets.sh`)

Was **alle oder fast alle** Referenzen im Bild haben und EP005 noch fehlt oder schwächer ist:

| # | Referenzen | EP005 V2 | Maßnahme |
|---|---|---|---|
| 1 | **Welt ist voll:** Skyline oder Berge im Hintergrund, Himmel mit Wolken, Fassaden in vielen Farben mit Fenstern, Schildern, Markisen, Bäume, Laternen, Autos (R01, R05, R08, R14, R15) | Straße mit gleichförmigen hellen Wänden, leerer Himmel, wenig Tiefe | Hintergrund-Skyline, bunte Fassaden mit Details, Laternen, Wolken |
| 2 | **Innenräume bewohnt:** Lampen mit warmem Licht, Regale, Teppiche, Bilder, Fenster mit Außenwelt (R02, R12, R13) | Zimmer und Flur geometrisch, eine Lichtfarbe | Lampe mit Lichtkegel, Regal, Teppich, Fensterblick, mehr Materialien |
| 3 | **Licht erzählt:** Tag bei der Regel, Abendrot oder Orange bei der Störung (R01 ab 54 s, R12, R15), blaue Nacht im Geheimnis, Rot bei Gefahr (R04, R02) | Tag, dann Nacht-Blau und Rot; Heimweg im gleichen Mittagslicht | Heimweg im Abendlicht, Übergang Tag → Abend → Nacht |
| 4 | **Untertitel:** genau **ein Wort**, gelb, dicke dunkle Kontur, Bildmitte, Schlüsselwörter größer (15 von 15) | 2–3 Wörter, weiß, Farbwörter | ein Wort, gelb, Schlüsselwörter größer und farbig |
| 5 | **Inserts groß:** Uhr, Handy-Kontostand, Kalender, Schlüssel, Buchseite füllen das Bild (R02, R07, R09, R11, R12, R14) | Uhr 23:59 klein auf dem Nachttisch | Inserts bildfüllend (Uhr 23:59 → 00:00, Quest-Fenster) |
| 6 | **Gefühl = Gesicht bildfüllend,** oft mit Tränen, großen Augen, Schweiß; Reaktionen über Blicke, nicht über Arme (R04, R11, R12, R13) | Gefühl oft in der Halbtotale mit Armgeste | Großaufnahmen an Gefühlsbeats, Arme ruhig, Augen spielen |
| 7 | **Kamera fliegt:** Luftaufnahmen, Untersicht auf Monster und Autoritäten, schnelle Fahrten (alle) | besser seit V2, Monster-Szene kurz | Monster länger, Untersicht |
| 8 | **Ende:** letztes Bild steht kurz, oft Texttafel (R03 „FRIDAY: MONSTER RAIN.“) | harter Schluss | Blende in eine Texttafel (Nutzerwunsch: „Part 2“) |
| 9 | **Körpersprache zurückhaltend:** Figuren stehen meist ruhig, die Welt bewegt sich; große Gesten nur bei Pointen | viele ausgeprägte Armposen | Gesten halbieren, Blicke und Kopf statt Arme |

Gleich gut wie die Referenzen: Schnittrhythmus (Ø 2,3 s), Zahlen als Objekte (Lv-Abzeichen), System-Fenster als Texttafel, Cliffhanger.
