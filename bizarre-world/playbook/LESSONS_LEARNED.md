# Lessons Learned (alle Agenten lesen das, was ihre Rolle betrifft)

Belegt heißt: gemessen oder im Bild gesehen. Die Quelle steht jeweils dabei.

## Animation
- **Die Arme steckten bis EP009 im Oberkörper.** Gemessen 0,5–0,9 Einheiten in der alten Engine bei 0–7° Abspreizung.
  life2 V1 setzte die Abspreizung zusätzlich auf etwa 0. Behoben mit `acting.arm_clearance`, Standard 28° (18.12., Bildtest).
- **`body_lean` > 0 kippt nach hinten.** life2 V1 hatte das vertauscht: Slump kippte nach hinten weg, Bill lehnte nach
  vorn. Behoben in life2 V2 (18.12.).
- Eine erzwungene Mindestbewegung (5-Frame-Regel) macht Figuren nicht lebendig, nur zappelig. Natürlichkeit geht vor (Nutzer, 18.12.).
- Prozedurales Rauschen ersetzt kein Schauspiel. Der Nutzer bewertete life2 als „Verbesserung, aber nicht professionell“.
  Daraus entstand acting.py (18.12.).
- Ein Teilausdruck „shock 0,3“ sieht in der Nahaufnahme wie ein Grinsen aus (Zähne). Für Trauer: Brauen zuerst, Mund
  geschlossen (L4-Test 18.12.).
- Hochgerissene Arme gehen von vorn durch das Gesicht: Arme als Y nach außen (L5-Test 18.12.).
- Ein Winken auf der kameraabgewandten Seite sieht man nicht. Die Hand wählen, die zur Kamera zeigt (L3-Test 18.12.).

## Kamera
- Eine Dauerrotation wirkt billig. Die Kamera folgt dem dramatischen Gewicht und schneidet bei einem Beat-Wechsel (Nutzer, 18.12.).
- Mit seitlichem Blick dreht sich das Gesicht aus dem Bild: Cheat zur Kamera, höchstens 55° (L2-Test 18.12.).

## Prozess
- A/B-Vergleiche nur mit identischer Kamera, identischem Licht und Set. Sonst lässt sich die Verbesserung nicht zuordnen (Nutzer, 18.12.).
- Neue Funktionen sind kein Erfolg. Es zählt nur das sichtbare Ergebnis (Nutzer, 18.12.).
- Nie behaupten, etwas sei angesehen oder angehört worden, wenn es nicht passiert ist. Standbilder sind keine Bewegungsprüfung.
- Ein Container-Neustart bricht Render-Warteschlangen ab. Warteschlangen müssen fertige Shots überspringen können.
- Ein neuer Chat kennt nur den Zweig `claude/bizarre-world-clean`. Ohne Push hat er nichts.

## Ton
- Adam ×1,20 nur einmal anwenden. Platzhalter-Tempo 1,134 entspricht 3,94 Wörtern pro Sekunde.
- ElevenLabs-Credits (Free-Tier) sind knapp: Nie nachgenerieren.
