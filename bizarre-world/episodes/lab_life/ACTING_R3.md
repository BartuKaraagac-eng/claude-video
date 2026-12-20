# Acting Runde 3 (18.12.2026, bw-animation) – Pose-to-Pose

Kamera, Licht und Set unverändert (nur Acting-Blöcke von L1A–L5A und `engine/acting.py`). Prüfung nur mit Frame-Bögen
(BW_DRAFT 0,35) und Messungen, kein Video-Render. Freigabe durch bw-qc steht aus.

## Engine (`engine/acting.py`, VERSION 2)
- Neuer Baustein `pose`: Folge benannter Schlüsselposen (`POSES`) oder Dicts mit Haltezeit (bewegter Halt mit `drift`).
  Jeder Key ist eine volle Pose (nicht genannte Kanäle = Ruhe), Körper/Kopf skalieren mit der Intensität, Armwinkel nicht.
  Überlappung (Hüfte führt) kommt aus den vorhandenen Delays. Autorisierte Zeiten (kein Tempo-Faktor).
- Neuer Baustein `gait_body`: Gang mit Vorlage, Schultergegenrotation gegen den Schritt, Torso-Roll über dem Standbein,
  Kopf bleibt waagerecht (phasengekoppelt an `walk_pose`). Nur aktiv, wenn eine Szene ihn setzt.
- Neuer Baustein `wave_high`: Arm gerade hoch, Hand neben der Mütze (A/B-Bild mit 5 Varianten), Unterarm schwingt seitlich;
  Heben 0,46 s, Senken 0,36 s.
- `laugh`: optionaler Parameter `bend` (Standard unverändert 95).
- Ausdruck `_wide` (nur Parametermix: Augen weit, Brauen hoch, Mund zu) – Teilwerte von shock/scared zeigten Zähne.
- Profil tiko: Oberarm-Rollen innen (rroll 16, lroll 14) statt 6/−3 → Hände näher an den Oberschenkeln (Bildtest 3 Varianten).
  Der Ruhe-Splay bleibt 28° (geometrisch nötig, sonst Arme im Körper).

## Szenen
- **L1** Absicht: Tiko wartet auf einen verspäteten Freund. Eine Pose-Folge: Hüfte antizipiert, Gewicht auf rechts +
  „Spähen“ die Straße runter (Vorlage, Brust zur Straße), bewegter Halt; Hupe = Reflex ohne Antizipation; „nicht er“ –
  Seufzer (Kopf sinkt, Blick kurz nach unten); Gewicht zurück, ungeduldige Kopfneigung, Blick wieder die Straße runter.
  Schreckgesicht jetzt `_wide` (keine Zähne mehr).
- **L2** Tiko: Hüfte/Torso drehen zur Schwester, Arm folgt; Blick kurz hoch beim Aufbau, zurück zur Pointe; Pointe mit
  Kinn runter und Vorlage; danach Brust raus, Kinn hoch, `smug` (stolz). Schwester: Kopfneigen (Interesse), lehnt sich vor
  der Pointe vor, lacht (Hand an die Wange statt ans Kinn, `bend` 62), dann eigene Geste („du!“-Zeigen auf Tiko);
  Blickwechsel beim Lachen weg und zurück.
- **L3** Tiko mit `gait_body` (sichtbare Vorlage im Gang). Winken früher (0,24–1,28 s, Blick zu ihr ab 0,20 s) und hoch neben der
  Mütze statt vor dem Körper; actcam: Hand oben 0,7–1,0 s, bei 1,2–1,35 s schon auf Brusthöhe der Schwester, Gesicht frei.
  (Getestet und verworfen: Arm seitlich/innen absenken – beides kreuzte in actcam ihr Gesicht.) Schwester winkt zurück (hoch, seitlich),
  lehnt sich zu ihm. Passant: echtes Nicken (Kopf 10°, Vorlage).
- **L4** Drei Stufen: Verwirrung (Kopf kippt 7°, `confused`, Blick kurz weg und zurück) → Erkenntnis (Stillstand, leicht
  aufgerichtet, Luft anhalten, `_wide`, calm-Fenster) → Enttäuschung (Ausatmen über 0,8 s, Schultern/Kopf sinken, sinkt
  bis 3,0 s weiter). Blick zurück zum Sprecher (2,40/2,66) und Kopfschütteln gestrichen → Ruck 2,57–2,83 s weg.
- **L5** Eine Pointe: Geld landet neben Tiko → Reflexhüpfer zurück, Hände an die Brust, erstarrt (Halt bis 3,0 s).
  Zeitversetzt und je Figur anders: Passant Doppelblick 1,30, Schwester 1,42 freudiges Doppel-Hüpfen mit Lächeln,
  Milliardär 1,50 unbeeindruckt (Kinn hoch), 1,95 leises Lachen. Keine Y-Arme, keine Jubelpose.

## Messwerte (acting.clearance_report / hold_report / pop_report)
| Szene | Clearance (min) | Hold (max s) | größter Sprung/Frame |
|---|---|---|---|
| L1_act | tiko −0,07 | 0,03 | hy 17,0° @1,60 (Reflexblick zur Hupe) |
| L2_act | tiko −0,08, sister −0,07 | 0,03 | sister la 21,5° @1,57 (Hand zum Mund), tiko hy 9,0° |
| L3_act | alle −0,07 | passer 0,17 | sister ra 19,7° @1,30, tiko ra 18,8° @0,67 (Arm hebt sich, über ~14 Frames) |
| L4_act | tiko −0,07 | 0,17 | hpitch 2,2° (vorher Ruck 2,57–2,83 s) |
| L5_act | alle −0,07 | bill 0,10, passer 0,17 | tiko lbend 24,6° @1,40 (Reflexhüpfer), passer hy 16,4° (Doppelblick-Snap) |

Kontrollbilder: `/tmp/claude-0/s/441296776654/scratchpad/r3/` (n1–n11, l5a–c, arm1–3, w1–w2).

## Offen / schwach
- L3: Heben/Senken des Winkarms erreicht 19–20°/Frame (kein 1-Frame-Pop, aber schnell); die Gegenwinke der
  Schwester liegt in actcam teils hinter Tiko. In L3_act verdeckt der gehobene Arm bei
  ca. 1,0 s kurz Tikos eigenes Profil (Kamerawinkel, Director).
- L5: Die Schwester steht zur Hälfte hinter Tiko (Kamera/Blocking), ihr Hüpfen ist klein im Bild; der Passant steht
  hinter dem Milliardär.
- L1: Die Hände stehen weiter sichtbar seitlich (28° sind für Arme außerhalb des Körpers nötig); nur die Unterarme sind
  nach innen gedreht.
- Mikro-Leben (life2 + kit.simple) läuft weiter unter allen Posen (hold 0,03 s); ob das „Idle“-Gefühl weg ist, zeigt erst
  das bewegte Bild (nicht angesehen).
