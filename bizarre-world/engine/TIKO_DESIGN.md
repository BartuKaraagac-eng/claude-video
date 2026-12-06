# Tiko: verbindliche Charakterdefinition (Design Lock, ab V8)

Quelle der Wahrheit: `TIKO` in `mfig.py`. Nichts davon wird ohne ausdrückliche Anweisung geändert.

## Wiedererkennungsmerkmal (Stil `capsimple`, Stand V9)
- Schwarze, glänzende Cap, immer rückwärts getragen, klein und eng am Kopf.
  Kompakter, dicker Schirm nach hinten. Vorne sichtbar: Verschlussriemen, drei Lochmarken, Metallknopf.
- Cap, Schirm und Haare bilden EINE starre Einheit am Kopf (folgt nur der Kopfdrehung `hy`, nie eigenständig).

## Haare
- Dunkelbraun (#3A1D0E). Hinten EINE glatte, geschlossene Haarschale, keine Strähnenstrukturen.
- Wenige größere Locken an den Seiten (je 3, über Ohren und Schläfen). Sonst nichts.
- Gleiche Form aus allen sechs Ansichten, keine Lücken, keine losen Teile.

## Körper
- Gelber Kopf und Hände, Gesicht unverändert, Proportionen unverändert (Minifigur-Standard, Hals kompakt: `NECK_H = 1.90`).
- Rote Kapuzenjacke mit weißem Mittelstreifen und Kordeln, schwarze Hose, rot-weiße Schuhe.
- Arme 20° vom Rumpf abgespreizt (`splay=20`), in Ruhepose immer sichtbarer Spalt.

## Bewegung (gilt für jede Animation)
- Echte Minifigur-Gelenke: Hüfte, Schulter, Handgelenk, Nackendrehung. Kein Ellbogen.
- Arme gegenläufig zu den Beinen (`WALK_ARM = 0.6`), Schwungbein wird in der Hüfte angehoben (`WALK_LIFT`), dezente Gewichtsverlagerung (`WALK_ROLL = 2.2`).
- Bodenkontakt wird gemessen (`tools/ground_check.py`): kein Einsinken, kein Schweben, Gleiten ≤ 0,06 pro Frame.
