# EP009 Paket C – Park (Studio 05, 18.12.2026), Entwurf

Datei: `episodes/ep009/act9c.py` (13 Shots, `SHOTS = [...]`, wird von `shots.py` automatisch geladen).
Set: `Park9(w8.Park)`, `night = False`, `set_name = "ep9_park_day_v1"`. Es nutzt die EP008-Parkgeometrie ohne die Namensschilder
der Personenbäume (andere Welt) und ohne Uhr. In der Mitte bleibt eine freie Schneise für den Bulldozer. Dazu kommen Sandfläche,
Schaukelgestell und das Schild „PARKING – PRIVATE“. Bei x=600 und z=600 liegt eine geschlossene Erinnerungsecke für die
Einblendung in P04b. Film-Look: `looks8._DAY` (über `film.LOOK`).
Neue Requisiten in act9c: `P_swing` (Gestell, leerer Sitz), `P_seat` (Tikos Sitz, die Ketten laufen durch seine Hände),
`P_dozer` (Bulldozer mit Schild vorn und offener Kabine; der VO sagt „bulldozer guy“, deshalb ein Schild statt einer Schaufel),
`park_sign`, `falling_bills`, `glow`, `falling_tag` (Preis läuft auf $0, der SOLD-Stempel löst sich und fällt).
`P_mower` (act9a) und `P_musicbox` (act9b) werden erst in der Funktion importiert. Fehlen Datei oder Funktion, greift ein Platzhalter.
Beim Entwurfs-Render gab es beide Funktionen schon, es wurden also die echten Requisiten verwendet. Die Platzhalter liefen nur in den
ersten Testbögen.

Kameras: Sie sind von Hand gesetzt (`Fix`, `close()`). Jede Position wurde per `cam.world_to_screen` und Rastersuche geprüft.
Gesichtsmitte = Ursprung der Kopfmatrix (Hm), gemessen. Tiko sitzend y≈7,75, stehend 7,8. Drehraten: P01 driftet etwa 0,6°/s,
P03 etwa 0,3°/s, P04b und P06 nur Dolly (Push 0,12 bzw. 0,2), sonst statisch.

## Shots, Dauern (Platzhalter-VO, Atempause hinten angehängt) und Absicht

| Shot | s | VO lokal | Absicht / Pose-to-Pose |
|---|---|---|---|
| P01 | 1,80 | „park“ 0,06, „lot“ 1,45 | Tiko: „Was will der hier?“ Totale von hinten, Gestell groß, Bulldozer kommt die Schneise herunter, Schild rechts. Tiko richtet sich auf. Die Schaukel macht einen kleinen Reflexruck (gedämpfter Pendelausschlag). |
| P02a | 0,90 | „tag“ 0,70 | Über Bills Schulter. Bill: Kopf zur Schaukel, entdeckt das Schild, Brauen hoch, lehnt sich leicht vor. Tiko still, leicht verwundert. |
| P02b | 0,50 | „Zero?“ 0,06 | Bill nah: erst Staunen (`_wide`, Mund zu), dann gierig (`smug`, Kopf geneigt, Kinn runter). |
| P02c | 0,80 | „A freebie“ 0,01 | Pointe aus Tikos Rücken, Tiko regungslos (calm). Bill atmet ein (Antizipation), Kopf in den Nacken, eine Hand am Bauch. Die andere zeigt seitlich auf Tiko, neben seinem Gesicht, nicht davor. |
| P03 | 1,40 | „blower“ 0,78 | Untersicht von vorn rechts. Bill hebt den Bläser von der Seite in beide Hände, grinst und stemmt sich ein. Bei 0,78 zuckt die Düse, die ersten Scheine fliegen. Keine Hook-Wiederholung. |
| P04a | 1,20 | „zero“ 0,17, „move“ 0,75 | Nah, Gesicht und $0. Scheine treffen Brust und Schultern und prallen ab. Tiko kneift die Augen zu (Reflex) und hält die Ketten fest. Geisterziffern „$1“ und „$5“ (Alpha 0,35) springen und fallen zurück, vor 0,75 steht wieder $0. Blick zum Schild, dann zu Bill. |
| P04b | 1,90 | „clicked“ 0,33, „Grandma's“ 0,76 | Nah mit Push-in. Leerer Blick, dann bei „clicked“ Augen weit (`_wide`), Blick nach oben links, Kopf etwas hoch, Luft anhalten (calm). Ab 0,76 Weiche (0,4 s) auf die Spieluhr (`P_musicbox`, glow 1) mit Oma unscharf dahinter, zwinkernd. |
| P06 | 3,10 | „worthless“ 0,82, „no number“ 1,76, „enough“ 2,47 | Untersicht nah, wärmer gegradet. Erst Kopf gesenkt, dann Kinn hoch, Vorlage (Antizipation). Aufstehen 0,38–1,00, die Hände lösen sich von den Ketten, Settle. Kurzes Kopfschütteln ab 1,02. Ab 1,6 Blick und Kopf zu Bill. Ab 2,3 ruhig (calm). Das Schild pulsiert bei 2,47 einmal warm. |
| P07a | 1,00 | „sat“ 0,20 | Von hinten: der Junge gegen die Maschine, der Bulldozer kommt oben im Bild. Blick nach unten zum Sitz, er lässt sich fallen, die Schaukel schwingt einmal. Ab 0,50 verschränkt er die Arme, schneller Weg, harter Stopp. |
| P07b | 0,80 | „no“ 0,44 | Blick aus der Fahrerkabine. Die Kamera bremst mit dem Bulldozer und nickt mit. Tiko mit verschränkten Armen, Blick hoch zum Fahrer, ein langsames Kopfschütteln. Staubwolke. |
| P08a | 1,45 | „dropped“ 0,68, „zero“ 1,19 | Papa am Mäher, verkrampftes Lächeln. Der Preis $49.99 läuft auf $0, SOLD fällt ab. Blinzeln, die Schultern sinken, die Hände lassen den Griff los (Motor aus), Blick zu Tiko, ein Nicken. |
| P08b | 1,25 | „guy's“ 0,94 | Fahrer in der offenen Kabine. Er greift zum Schlüssel und zieht ihn ab. $80 SOLD läuft bis 1,10 auf $0, er sinkt zurück und schaut zu Tiko. |
| P08c | 1,10 | „everyone's“ 0,26 | Hohe Totale über den Bulldozer. Die Schilder fallen als Welle von hinten nach vorn auf $0 (0,12–0,52). Tiko mittig mit verschränkten Armen. Bill allein vorn mit Bläser, sein Schild bleibt. Zuhörer atmen zeitversetzt aus und schauen zu Tiko. |

## Messwerte (`acting.clearance_report`, `hold_report`, `pop_report`, Endstand)
- Clearance: Minimum −0,07 (Erwachsene im P08c, Papa, Fahrer), Bill −0,03 bis −0,05, Tiko im P06 0. Kein Wert unter −0,10.
  **Einschränkung:** Tikos Arme sind in den Sitz-Shots per `lock` gesetzt (Griff an den Ketten, verschränkte Arme). Der Report
  zählt gesperrte Arme nicht mit. Dort gilt nur die Bildprüfung: In den Bögen steckt kein Arm im Körper.
- Hold (max): Tiko 0,43 s (P03, im Hintergrund), 0,4 s (P04b, P07b, beabsichtigtes Anhalten), sonst ≤ 0,3 s.
- Pop (größter Sprung pro Frame): Bill rbend 14,9° (P02c, Zeigen auf die Pointe), Tiko lbend 15,3° (P07a, Arme verschränken, gewollt
  hart), Tiko hpitch 7,2° (P04a, Treffer), Papa hy 6,9°. Behoben: Bill hy 20,9° (P02a, Cheat-Logik bei Rückenansicht → `cheat=False`),
  Tiko hy 59,8° (P07a, Blick nach hinten → Blick nach unten vorn), Tiko rsplay 24° (P06, Lock-Wechsel → Arme durchgehend autorisiert).

## Prüfbilder (angesehen)
`/tmp/claude-0/s/441296776654/scratchpad/c9_r1a–e.jpg`, `c9_s1–s6.jpg`, Armtest `c9_arms1/2.jpg`. Entwurfs-Render (0,35):
`out/shots_draft/` (Log `render_c.log`).

## Ehrliche Schwächen
- **P03:** Tiko ist nicht im Bild. Im 9:16-Format passen Bill im Profil und Tiko in der Tiefe nicht zusammen (geprüft per Rastersuche).
  Jetzt Untersicht von vorn rechts: Grinsen und Bläser sind gut lesbar, die Düse zeigt aus dem Bild.
- **P07a** ist von hinten (Gesicht nicht sichtbar), **P07b** aus der Fahrerkabine statt frontal. Ein Bulldozer 1 m vor Tiko passt
  nicht mit einer frontalen Nahaufnahme ins Hochformat. Bremsen und Nicken zeigt deshalb die Kamerafahrt. Die Schaufel ist nicht im Bild.
- **Arme verschränken** ist eine Minifig-Näherung: Unterarme überlappen vor der Brust (Armtest Variante 2).
- **P08c:** Viele Schilder überlappen oben. Die Welle ist lesbar, das Bild aber unruhig. Der Bulldozer nimmt das untere Drittel ein.
- **P08b:** Kein Helm zum Abnehmen (WORKER-Design ohne Helm, Design gesperrt). Der Griff zum Schlüssel ist kaum sichtbar, das
  Armaturenbrett liegt unter dem Bildrand.
- **P04b:** Der Zwinker-Ausdruck von Oma zeigt eine Zahnreihe (Mund aus `wink`, schon auf 55 % reduziert).
- **P02a:** Bills Haar ist als Vordergrund-Fleck sehr groß.
- **P04b:** Der Blickwechsel bei „clicked“ ist in der Nahaufnahme schwach. Die Augen bleiben fast mittig.
- Der Ausdruck `determined` in P06 liest sich teils als skeptisch-schief, nicht als ruhige Würde.
- Entwurfs-Render 0,35 aller 13 Shots fertig (`out/shots_draft/P*.mp4`, 537 Frames, keine Fehler im Log). Daraus nur Bildstreifen
  angesehen (P01, P02c, P04b, P06, P07a, P08c, `scratchpad/c9_v_*.jpg`), kein Abspielen und kein Ton. Freigabe durch bw-qc steht aus.
- P04b: Die Erinnerung wird pro Frame neu gerendert. Omas Zwinkern wirkt im Streifen nicht ganz konstant, Ursache ungeklärt.

## Runde 2 (19.12.2026, Studio 05) – Korrektur nach `6_qc_full_v1.md` (M5, M6, SOLLTE 2) und `8_schnitt_full_v1.md` (P01)
Backup: `/tmp/claude-0/s/441296776654/scratchpad/bak_r3/act9c_v1.py`. Dauern unverändert. Neu gerendert (Entwurf 0,35): P01, P04b, P07a, P07b, P08c
(P08c nur, weil die gemeinsame Pose `CROSS` geändert ist).

| Shot | Absicht | Änderung |
|---|---|---|
| P01 | Der Zuschauer liest „Parkplatz“. | Kamera statisch (3.3, 7, 50) → (−1.2, 9.5, −30), fov 36: Schild „PARKING / PRIVATE“ ganz im Bild, frei von Pfosten und Kette (ein Drift schob den Pfosten aufs Schild). Bagger startet näher (z −64 + 6t). |
| P04b | Tiko begreift etwas und atmet auf. | Vier Stufen: 0–0,14 leerer Blick (Kopf tief), 0,16–0,30 Stutzen (Kopf zuckt zurück, der Lidschlag liegt genau hier), 0,33 Augen weit/Brauen hoch (`_wide9`, Mund zu), 0,46 Blick hoch links weg, 0,64 Aufatmen (`_relief`, Schultern sinken). Blink-Schwelle beachtet: kein zweiter Lidschlag auf „clicked“ oder beim Aufatmen. Nahe weiter (hvis 9), Mütze und Schild ganz im Bild. Einblendung 0,84–1,14: das echte G02a-Bild (Oma hält die Spieluhr, $0 leuchtet, Zwinkern **ohne Zähne**), langsamer Push-in, warmer Erinnerungston. Der alte Nachbau (Zähne, brauner Block) ist raus. |
| P07a | Er setzt sich mit Absicht hin. | Dreiviertel von vorn (Azimut 156), ganze Figur, Gesicht frei von den Ketten. Blick zum Sitz, kleiner Hüpfer auf den Sitz (Hüfte hoch, Beine nach vorn, Landungs-Squash), Arme verschränken 0,48–0,74 mit hartem Stopp. Ellbogen führen, damit die Hände nicht durch den Bauch gehen. |
| P07b | „Nein.“ – ruhig, aber endgültig. | Kamera fährt vorn auf dem Bagger direkt hinter dem Schild (gelbe Schildkante unten im Bild), bremst und nickt, Schild leicht angehoben. Tiko frontal, Blick hoch zum Fahrer, Kopfschütteln ±16° um „no“. Kamera mittig (Ketten nicht vor dem Gesicht), Höhe 7,3 (tiefer gab einen Himmelsreflex im linken Auge). |
| alle | Verschränkte Arme lesbar | `CROSS` neu: Unterarme waagerecht übereinander, Hände unter den Oberarmen (Armtest `r2c/arms2.jpg` Var. 2). |

Messwerte: `clearance_report` leer für P01/P04b/P07a/P07b (Tikos Arme sind dort gelockt und werden nicht gezählt, nur Bildprüfung).
`hold_report` Tiko max 0,4 s (P04b, beabsichtigtes Aufatmen vor der Weiche), sonst ≤ 0,1 s.
Prüfbilder (angesehen): `scratchpad/r2c/before.jpg`, `p04b_a/b.jpg`, `p07_a.jpg`, `c.jpg`, `d.jpg`, `e.jpg`, `f.jpg`, `g2.jpg`, `g3.jpg`.

Ehrlich offen:
- P07a/P07b: Die Fußsohlen (weiß-rot) zeigen beim Sitzen frontal in die Kamera und lesen sich als weiße Blöcke. Das ist die Minifig-Sitzpose, kein Brett. In P07b deckt die Schildkante sie teilweise.
- P07b: Staub ist kaum sichtbar (liegt hinter dem Schild). Das Bremsen erzählt vor allem die Kamera (Fahrt bremst, Nicken).
- P07a: Kein Bagger im Bild (aus Dreiviertel-Front steht er hinter der Kamera).
- P04b: Das Aufatmen ist klein (Mund nur leicht weicher). Die Einblendung ist ein Re-Use von G02a (gewollt als Match). Bei 30 fps wird G02a pro Frame mitgerendert, was den Render verlangsamt.
- P01: Der Bagger ist weiter klein, das Schild ist lesbar, aber nicht groß.
- P08c (SOLLTE „überladen“) nicht entrümpelt, nur wegen `CROSS` neu gerendert.
- Freigabe durch bw-qc steht aus.
