# EP009 Paket A (Straße): Acting- und Bau-Notizen (bw-animation, 18.12.2026)

Datei: `episodes/ep009/act9a.py` mit `SHOTS = [Z0, R01a, R01b, S01a, S01b, M1, M2, M3, E01a, E01b]`. Requisiten
`P_mower` (+ `MOWER_GRIP`, Hilfe `mower_for(fig, pose)`) und `P_van` (+ `VAN_SEAT`, `van_seat_world`) sind exportiert.
Keine Änderung an engine/, hk9*.py, w9.py oder shots.py. Kein Lila (Lehrerin Senf, Fahrer Blau).
Die Dauern enthalten den Atem bis zum nächsten Shot. Die VO-Zeiten kommen aus der Platzhalter-Stimme `ep9full/lines.json`.
Nach der Adam-Aufnahme muss alles neu getaktet werden.

| Shot | Dauer | Absicht (Pose-to-Pose) | Kamera |
|---|---|---|---|
| Z0 | 2,00 | Tiko hofft und schaut zum Passanten. Der dreht Oberkörper und Kopf weg (Füße bleiben stehen). Tiko merkt es (Brauen hoch, Luft anhalten). Bei „worth“ sinkt der Blick, bei „nothing“ fallen Brust, Schultern und Kopf, dazu ein Blinzeln und ein bewegter Halt | Push-in fov 28, azim −15, dist 14, push 0,12 |
| R01a | 1,00 | Die Frau zahlt ohne Zögern: Sie zieht den Arm kurz zurück, greift bei „price“ vor, lässt los und hebt das Kinn. Der Fahrer ist an der Tür ausgestiegen, nimmt das Geld, schaut darauf und nickt einmal | statisch, fov 36, azim −118, dist 27 |
| R01b | 1,20 | H1-Totale: SOLD bei „yours“ (0,36), der Bus beginnt bei 0,50 die Wende. Die Frau lacht und winkt hoch und seitlich (`wave_high`) | fest wie H1 |
| S01a | 2,10 | Erst höfliches Lächeln, dann leuchten die Augen. Sie schnappt sich die Schachtel (0,14 s auf „sold“), zieht sie an die Brust und nickt stolz, sobald ihr Schild erscheint. Bei SOLD steigt sie auf die Zehen, dann der erste Schluck. Vom Kind sieht man nur Ärmel und Hand | statisch, fov 34, azim −20, dist 19 |
| S01b | 2,20 | b1: Großaufnahme, selig mit dem Saft an der Brust, kurzes Wanken mit einer Anstrengung in den Brauen. b2: Schnitt auf „backpack“, schräg von hinten und tief: Riesenrucksack mit Nachwackeln, Knie gebeugt. Ab „all afternoon“ goldenes Licht, sie saugt die leere Schachtel aus, schaut grinsend über die Schulter und reckt einen Arm. Das Kind liest auf der Bank | b1 fov 30, dist 13,5 / b2 fov 42, azim 112, elev −4 |
| M1 | 1,20 | Über Bills Schulter: Die Lehrerin nimmt das Bündel, nach SOLD richtet sie sich auf, beugt sich dienstbeflissen vor und fächelt ihm mit dem Geldbündel Luft zu (drei ungleiche Schläge auf Brusthöhe). Der Ordner aus dem Plan wurde gestrichen, weil er hinter ihr verschwand | statisch, fov 36, azim −58, dist 15 |
| M2 | 0,55 | Polizist: SOLD, kurz in die Knie (Antizipation), Hacken zusammen, dann Gruß im Minifig-Stil mit dem Arm neben der Mütze. Blick starr. Die Limo steht hinter ihm | Untersicht, fov 34, azim 202, elev −6 |
| M3 | 0,55 | Papa steht stramm hinter dem Mäher und lächelt gezwungen mit weichen Brauen, SOLD bei 0,05. Tiko erschrickt im Mittelgrund (`_wide`, ohne Hand vor dem Mund). Bill steht am linken Rand | Aufsicht, fov 40, azim −25, elev 22 |
| E01a | 1,40 | Abenddämmerung: Der Umzugswagen fährt an und verlässt das Bild rechts. Bill sitzt in der Kabine und senkt bei „night“ den Blick | statisch, fov 44, azim 30, dist 46 |
| E01b | 1,30 | Bill in der Kabine, Kamera fährt mit. Leerer Blick, Mundwinkel unten. Das Schild springt bei „Three“ (0,45) ohne Zwischenwerte auf $3, dazu ein Punch-in (Zoom 0,70, 0,14 s), danach Ruhe | 3/4 von vorn links durchs Seitenfenster |

Eigene Gesichter (nur Parametermix, Mund zu, keine Zähne): `_hope`, `_hurt`, `_beam`, `_eager`, `_forced`, `_empty`,
`_stiff`, `_proud`. Wer ein Requisit hält, hat einen per Key gesetzten Arm (`lock_*`). Die Übergaben sind numerisch
gelöst, die Hände treffen sich (R01a 0,58 / S01a 0,50 / M1 0,22).

## Messwerte (acting.clearance_report / hold_report / pop_report, cinecam.qc)
- Clearance min: −0,07 (alle Figuren, alle Shots), M1 Bill −0,01. Arme mit Requisit sind gesperrt und werden nicht geprüft.
- Hold max: Kind S01a 0,40 / S01b 0,43 (Absicht: es liest bzw. ist kaum im Bild), Passant Z0 0,23, sonst ≤ 0,20.
- Größter Sprung pro Frame:
  - M2 Polizist ra 28°: Grußschnapp in 0,28 s, gewollt schnell.
  - S01a ra 21,6°: das Schnappen der Schachtel.
  - R01b ra 19,8° (`wave_high`).
  - S01b ra 17,4°.
  - Kopf-hy nirgends über 8°, nur S01b Kind 20,8° genau am Schnitt (dort unsichtbar).
- `cinecam.qc`: alle Kameras ok (statisch bzw. Push-in 0,01°/s).

## Kontrollbilder (Entwurf 0,35, angesehen)
`/tmp/claude-0/s/441296776654/scratchpad/a9/s1.jpg` … `s5.jpg`. Entwurfsrender: `out/shots_draft/` (Log `render_a9.log`).

## Ehrliche Schwächen
- Z0: Die Großaufnahme ist sehr eng. Der Passant ist nur halb am linken Rand zu sehen, den zweiten Erwachsenen habe ich gestrichen, weil er hinter Tiko verschwand.
  Das Wegdrehen liest sich deshalb nur am Rand.
- R01a: Der Fahrer steht zur Übergabe draußen, in R01b sitzt er sofort am Steuer (kleiner Anschlussfehler, nur 1 s).
- S01b b2: Der Rucksack wirkt aus diesem Winkel eher neben als auf ihr. Der gereckte Arm am Ende ist kaum zu sehen.
  Der Lichtwechsel ins Goldene ist schwach.
- M2: Den Militärgruß gibt es mit Minifig-Armen nicht (die Hand erreicht die Schläfe nicht). Er wirkt eher wie ein erhobener Arm neben der Mütze.
  Von der Limo sieht man fast nichts, Bäume dominieren.
- E01a: Bill ist in der Totalen sehr klein, sein gesenkter Blick ist nicht lesbar.
- Bewegung habe ich nur als Standbilder und Messwerte geprüft. Den Entwurf als Video habe ich nicht angesehen. Freigabe durch bw-qc steht aus.

## Runde 2 (19.12.2026, Korrektur nach `6_qc_full_v1.md` und `8_schnitt_full_v1.md`)

Backup vorher: `/tmp/claude-0/s/441296776654/scratchpad/bak_r3/act9a_v1.py`, alte Entwurfsrender: `.../bak_r3/shots_draft_v1/`.
Geändert nur `act9a.py` (Z0, S01b, M1, M2, E01b). R01a/b, S01a, M3 und E01a sind unverändert, weil keine MUSS-Punkte offen waren.

| Shot | Absicht | Änderung |
|---|---|---|
| Z0 (M2-QC) | Er wartet leer, merkt das Abwenden, der Blick sinkt, dann wird er traurig. Kein Lächeln | Gesichter `_blank` (Mund zu, neutral), dann `_wide` 0,45, dann `_low` (Lider halb, Brauen innen hoch), dann `sad` 0,8. `_hope` (Lächeln) gestrichen. Aim von WY+8,25 auf 7,45: Der Mund liegt am Ende bei etwa 0,58 der Bildhöhe (vorher 0,69). Das $0-Schild sitzt tiefer (lift 0,05) und bleibt im Bild |
| S01b b2 (M8) | Der Riesenrucksack drückt sie runter, sie bleibt glücklich | Rucksack sitzt jetzt am Torso (folgt Lean und Twist), Tasche zeigt nach außen, Skala 1,75, zwei Schultergurte über die Schulter und vorn herunter, Schnallen, Tragegriff. Kamera im Profil (azim 80, elev 10, dist 24), Schwester yaw 168. Das Kind sitzt klein auf der Bank dahinter (ohne Rucksack). Schild ganz im Bild. „chew“ (Zähne) ersetzt durch `_sip` (Mund zu). Blick über die Schulter zur Kamera |
| M1 / M2 (Schnitt) | Polizist soll lesbar sein | M1 1,20 auf 0,933 s (28 Frames), M2 0,55 auf 0,80 s (24 Frames). M3 bleibt 0,55, die Summe bleibt 68 Frames. Die VO V12 bleibt am M1-Start. Der Schnitt M1/M2 liegt jetzt bei w0,93 in „teacher,“ (endet w1,16, Bild und Untertitel stehen ab w0,68). Lehrerin: Fächeln auf 0,44–0,93 verdichtet. Polizist: Antizipation 0,10, Hacken 0,24, Gruß bis 0,46, Overshoot 0,53, danach steifer Halt bis 0,80 |
| E01b (M7) | Er schaut einsam aus dem Seitenfenster und liest sein eigenes Schild: leeres, kleines Erschrecken | 1,30 auf 1,70 s (+0,4 s Endhalt). Blick aus dem Fenster, Kopf 3/4 zur Kamera. Gesicht lesbar, Augen bei etwa 0,45–0,5, Mund bei etwa 0,58. Punch-in nur noch 12 % (vorher 30 %), Aim steigt mit, damit $3 und Gesicht im selben Bild bleiben. Bei Three+0,2 gehen Augen und Kopf zum Schild hoch, Gesicht `_hollow` (Mund zu), danach Ruhe. Der Zwischen-Key `_empty` bei 0,18 ist gestrichen: Er senkte die Lider genau auf $3, das wirkte misstrauisch |

Messwerte:
- `acting.clearance_report`: Z0 Tiko −0,07, Passant −0,07; S01b Schwester −0,07; M1 Bill −0,01; M2 und E01b ohne ungesperrte Arme.
- `acting.hold_report`: alle ≤ 0,03, außer Passant Z0 0,23 und Kind S01b 0,43. Beides ist Absicht: Er hat sich abgewandt, es liest.

Kontrollbilder (Entwurf, angesehen): `/tmp/claude-0/s/441296776654/scratchpad/r3b/` (`z0_new2.jpg`, `s01b_c.jpg`, `m_new.jpg`, `e01b_f.jpg`; vorher `../r3/old_*.jpg`).

Schwächen:
- Z0: `_low` wirkt im Profil eher müde als traurig. Der Passant ist weiter nur am Rand.
- S01b: Der Rucksack-Wobble beim Reveal kippt stark (gewollt, aber groß). Der gereckte Arm am Ende ist auf der abgewandten Seite nicht zu sehen.
- E01b: In einem Frame um 0,67 liegt ein natürliches Blinzeln. Die Augen liegen bei etwa 0,45–0,5, nicht ganz bei 0,35–0,45.
- M1/M2: Der Schnitt liegt 0,2 s vor dem Ende von „teacher,“. Nach der Adam-Aufnahme neu takten.
- Entwurf neu gerendert (`--draft 0.35`): Z0, S01b, M1 mit 28 Frames, M2 mit 24 und E01b mit 51. Aus den MP4s habe ich Bildfolgen mit 6 Bildern/s angesehen (Z0, S01b, E01b). Die Voll-Vorschau `fullprev9.py` habe ich nicht neu gebaut, den Ton nicht gehört.
