# EP005 "The Weakest Human" Teil 1 – Hook (0–10 s), Hook-Agent

Grundlage: 0_idee.md, 1_beats.md, REGELN B/E/G. Tempo 160 Wörter/min = 2,67 Wörter/s.
Nicht geprüft: `check_script.py` und Render sind für diesen Entwurf nicht gelaufen.

## VO (Tiko, 25 Wörter, ca. 9,4 s, erstes Wort bei 0,0 s, nicht geflüstert)
| Zeile | Zeit | Text | Funktion |
|---|---|---|---|
| V01 | 0,0–3,3 | "In this town, everyone is born with a level." (9 Wörter) | Regel |
| V02 | 3,3–6,6 | "It only goes down. Hit zero, and you vanish." (9) | Preis mit Zahl |
| V03 | 6,6–9,5 | "Mine is level one. Guess who's next?" (7) | Gefahr + Rätsel (Tiko = einziger Lv.1 der Stadt) |

Logik (G1): Der Mann im Hook war der bisherige Schwächste (Lv.1). Nach seinem Verschwinden ist Tiko (Lv.1) der Schwächste der Stadt.
Das trägt den Titel und V04 im Beat 2.
Regie-Tags später: V01 [confident, matter-of-fact], V02 [deadpan], V03 [dry, a little scared].

## Shots

Format: ID, Dauer, Bühne, Aktion, Kamera, Overlay/UI, Sound. Untertitelzone = unteres Drittel (ab y ≈ 1280 px), dort nichts Wichtiges.

**H01 | 0,0–0,9 s (V01 beginnt)**
- Bühne: Stadtstraße, Bürgersteig mit Bordsteinkante, Tag. Set neu (eigener `set_name`).
- Aktion: Frame 0 läuft schon. Ein Mann (Hut, Aktentasche, Blick aufs Handy) ist mitten im Schritt, der Fuß schwingt auf die Kante zu. Bei 0,6 s trifft die Zehe die Kante, Oberkörper kippt, Hand zuckt zum Fuß.
- Kamera: halbnah, leicht von unten, 3/4 von vorn. Mann ca. 45 % der Bildhöhe, Füße bei ca. 60 % (über der Untertitelzone). Langsamer Push-in.
- Overlay: riesige Zahl "1" in Badge über dem Kopf, Höhe ≥ 22 % der Bildhöhe (ca. 420 px), weiß auf dunklem Badge. Badge zittert beim Aufprall (0,6 s). Nichts über dem Gesicht.
- Sound: Schritte, Straßenatmo schon bei 0,0 s, dumpfes "tock" beim Aufprall, kurzes Musik-Stinger-Tick.

**H02 | 0,9–1,8 s**
- Bühne: wie H01.
- Aktion: Er hüpft einen Hüpfer auf einem Bein, Gesicht verzieht sich. Zahl flippt 1 → 0, rot. Er erstarrt, Zerfall in Partikel von den Füßen nach oben, Körperfarben als Partikelfarben. Der Hut fällt, bleibt auf der Kante liegen (G1).
- Kamera: bleibt nah, beginnt bei 1,5 s mit dem Kranhub nach oben.
- Overlay: "0" rot, kurzer Flash-Ring, Badge löst sich mit dem Körper auf.
- Sound: kleiner Glasklang-"Ping" beim Flip, weiches Rauschen/Glitzern beim Zerfall, Musik fällt auf einen Ton ab (stop-Cue).

**H03 | 1,8–4,2 s (V01 endet, V02 beginnt)**
- Bühne: Straße, dann Stadtplatz aus der Höhe. Rathausturm im Hintergrund (ohne Uhr-Zeit, siehe Antwort 6).
- Aktion: Der Hut liegt unten im Bild, Partikel steigen. Die Kamera hebt sich zur Totale, 2,4 s Ziel erreicht. Dutzende Menschen gehen unbeeindruckt weiter, jede Figur eigenhandelnd (G3). Tiko steht klein im Gedränge, sein Badge "1" hat einen leichten Pulsring.
- Kamera: Kranfahrt aufwärts mit sanftem Ease, Totale bei 2,4 s, danach langsames Driften. Nur so weit, dass die ca. 12 Vordergrund-Badges ≥ 44 px bleiben. Rest als kleine Punkte.
- Overlay: Zahlen über allen Köpfen (z. B. 12, 34, 50, 61, 80, 7, 3). Die einzige "1" gehört Tiko (Pulsring).
- Sound: Atmo der Stadt öffnet sich (Verkehr, Stimmen), Riser unter dem Hub, Musik "light-mystic".

**H04 | 4,2–6,6 s (V02 "Hit zero, and you vanish")**
- Bühne: Bürgersteig, Mittelaufnahme am Hut.
- Aktion: Passanten reagieren knapp: eine Frau zieht ihr Kind weiter, ein Mann zeigt und flüstert, ein Straßenfeger (Lv.2) kehrt den Hut mit dem Besen auf eine Schaufel, als wäre das Alltag. Ein Kind (Lv.3) sieht dem Hut hinterher.
- Kamera: Schwenk von der Kante zur Kehrschaufel, leichte Bewegung, Mittelaufnahme.
- Overlay: Zahlen über den Köpfen bleiben, kein neues Fenster.
- Sound: Besenkratzen, Hut-"plop" in die Schaufel, Murmeln, trockener Musik-Akzent bei "vanish".

**H05 | 6,6–8,3 s (V03 "Mine is level one.")**
- Bühne: Gehweg, Tiko von vorn.
- Aktion: Tiko steht still, schluckt, Schultern hoch, Arme an den Körper (Angst, G4). Blick auf die Kante vor seinen Füßen.
- Kamera: Großaufnahme, Push-in auf Gesicht und Oberkörper.
- Overlay: sein Badge "1" ≥ 20 % Bildhöhe über dem Kopf, zittert leicht.
- Sound: Atmo gedämpft, Herzschlag-Puls, Musik "tense".

**H06 | 8,3–10,0 s ("Guess who's next?")**
- Bühne: Gehweg, dieselbe Kante, Bodenperspektive.
- Aktion: Tiko hebt den Fuß übertrieben hoch über die Kante, balanciert auf den Zehenspitzen und kommt sicher drüben an. Badge zittert, bleibt "1". Erleichterter Atemzug. Hartschnitt auf Beat 2 (Bürgermeister, Jubel).
- Kamera: tiefe Totale-Halbnahe von der Seite, leichter Dolly.
- Overlay: Badge "1" bleibt im Bild, kein UI im unteren Drittel.
- Sound: Schuhsohle, angehaltener Atem, "Phew"-Atem, Musik hellt auf (Brücke zu Beat 2).

Durchschnitt: 6 Shots in 10 s = 1,67 s. Kein Bild über 4 s still (E1). Totale/Luft: H03 (und H06 teils), Kamera bewegt in jedem Shot (E4).

## Prüffragen (HOOK-Logik, REGELN B)
- B1 Satz 1 beginnt mit "In this town,", 9 Wörter, kein "bizarre": ✔ (auto-Check nicht gelaufen)
- B2 Erstes Wort bei 0,0 s, keine Stille, kein Titel: ✔
- B3 Zahl in den ersten 15 %: Bild ✔ ("1" ab Frame 0, "0" bei 1,2 s), Text ✘ unsicher: erste Zahl im Text ("zero") fällt bei ca. 4,5 s. Falls der auto-Check Textzahlen verlangt: V01 zu "In this town, everyone is born with a level. His was one." (12 Wörter, 4,5 s) und V03 zu "Mine is one, too. Guess who's next?" ändern.
- B4 Regel (V01), Preis (V02), offene Frage (V03) bis 10 s: ✔
- B5 Frame 0 lesbar: Figur und "1" groß, Aktion läuft, Tiko ohne Erklärung, Totale bei 2,4 s: ✔ (Vorschaubogen steht aus)
- G1 Logik: Zahl "0" = Auflösung, Hut bleibt: ✔
- G8 UI ≥ 44 px, nie im unteren Drittel: ✔ (im Layout geplant)

## Antworten auf die 6 offenen Fragen
1. **Satz mit Zahl?** Der Satz bleibt ohne Zahl ("...born with a level.", 9 Wörter). Die Zahl steht im Bild ab 0,0 s und im Text in V02/V03 ("zero", "one"). Falls der automatische B3-Check eine Textzahl in den ersten 15 % verlangt, nimmt man die Ausweichfassung (V01 + "His was one."), siehe oben.
2. **Hook-Opfer.** Zeh an der Bordsteinkante bleibt, aber übertrieben gespielt: Aufprall bei 0,6 s, Einbeinhüpfer, Gesicht verzieht sich. Das ist in 1,2 s lesbar und passt zur Regel, dass jeder Treffer zählt (Axel-Schubser im Beat 3). Banane wurde verworfen: Klischee und braucht eine aufwendige Sturzanimation.
3. **Tiko in Frame 0?** Nein. Frame 0 gehört nur dem Mann und der "1", sonst wird er zu klein. Tiko erscheint in H03 (Totale, Pulsring um seine einzige "1") und danach in H05. So entsteht der Bezug ohne Frame-0-Überladung.
4. **Gemälde-Saat.** Ein 1-s-Hintergrundblick ist zu schwach. Im Beat 2 den Schwenk von der jubelnden Menge zum Bürgermeister so führen, dass das Gemälde 1,5 s scharf neben ihm im Bild steht (Schattengestalt, Augen dunkel), ohne Kommentar. Nicht im Hook, G6: nur eine neue Info pro Shot.
5. **Systemmeldung Beat 6.** Entwurf ist nahe dran, "YOU ARE NOT STAYING HERE" ist unklar. Vorschlag (eigene Worte, offene Schuld): "TIME IS UP. YOUR DEBT IS DUE. WE ARE COLLECTING." In drei Zeilen, ≥ 44 px, rot. Alternative: "NO ANSWER. THE DEBT IS DUE. HOLD STILL." Kein "Quest failed" und kein "Penalty".
6. **Uhr 23:59 im Beat 1?** Nein. Eine Rathausuhr, die tagsüber 23:59 zeigt, widerspricht der Logik (G1), und der Hook trägt schon Regel, Preis und Rätsel. Die Uhr wird erst im Beat 4 (Frist im Fenster) und im Beat 5 (Wanduhr) gezeigt. Optional im Hook: Rathausturm ohne lesbare Zeit als Orientierung.

## Empfehlung
Diese Fassung (Zeh, Totale bei 2,4 s, Tiko als nächster Lv.1) verwenden. Sie trägt Titel, Regel und Cliffhanger-Echo (Hut aus H02 wird zu Tikos Cap in Beat 6).

## Was die Engine neu bauen muss
- Großes Zahl-Badge (≥ 420 px Ziffernhöhe), Flip-Animation 1 → 0 mit rotem Flash, Zittern bei Treffer, Pulsring, framegenau als 2D-Overlay.
- Partikel-Auflösung einer Figur von unten nach oben mit ihren Körperfarben (EP003-Partikelcode anpassen), Hut als bleibendes Requisit.
- Neues Straßen-Set (Bordsteinkante, Platz, Rathausturm) mit neuem `set_name`.
- Kranfahrt mit Easing von Nahaufnahme zur Totale, Prüfung der Badge-Größen per `cam.world_to_screen` (Mindestgröße 44 px, Rest als Punkte).
- Menge mit Zahlen: wenige Vordergrund-Figuren, Rest als Gruppen-Instanzen, jede mit eigener Handlung.
- Neue Gesten/Personas: Zeh-Stoß und Einbeinhüpfer, Straßenfeger mit Besen und Schaufel (Requisit), Zehenspitzen-Schritt über die Kante, Angst-Haltung.
- Untertitel-Zone für SILENT_CAPTIONS: Hook-Zeilen im unteren Drittel, UI darüber halten.
